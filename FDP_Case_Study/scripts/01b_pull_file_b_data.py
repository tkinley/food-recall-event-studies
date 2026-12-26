"""
Phase 2 File B Data Pull & Verification (`2022-04-12` through `2022-06-03`)
Fresh Del Monte Produce Inc. (NYSE: FDP in 2022; now Del Monte Corp, NYSE: DMC, CIK 1047340)

Pulls:
  1. Yahoo Finance v8 chart JSON (`DMC`) covering `2022-04-11` (anchor close for 2022-04-12 return, verified against File A) through `2022-06-03`.
  2. Kenneth French `F-F_Research_Data_Factors_daily` (`R_mkt = (Mkt-RF + RF)/100`) for `2022-04-12` to `2022-06-03`.
  3. Kenneth French `48_Industry_Portfolios_daily` (`Food` value-weighted column / 100) for `2022-04-12` to `2022-06-03`.
  4. SEC EDGAR Q1 2022 Form 8-K (`2022-05-04`) dividend declaration text to cross-verify the May 2022 `$0.15` ex-dividend date (`2022-05-17`).
"""

from __future__ import annotations

import datetime as dt
import hashlib
import io
import json
import os
import pathlib
import re
import zipfile

import pandas as pd
import requests

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
EXCEL_PATH = ROOT / "FDP-Timeline-and-News-Log.xlsx"

ANCHOR_DATE = "2022-04-11"
FILE_B_START = "2022-04-12"
FILE_B_END = "2022-06-03"

# 2022-04-11 00:00:00 UTC -> 1649635200
# 2022-06-04 00:00:00 UTC (= 2022-06-03 20:00:00 EDT) -> 1654300800
YF_B_PERIOD1 = 1649635200
YF_B_PERIOD2 = 1654300800

BROWSER_UA = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    )
}
# SEC EDGAR asks automated downloads to identify themselves with a contact email.
SEC_CONTACT_EMAIL = os.environ.get("SEC_CONTACT_EMAIL", "").strip()
if not SEC_CONTACT_EMAIL:
    raise SystemExit("Set the SEC_CONTACT_EMAIL environment variable to your own email address first.")
SEC_UA = {
    "User-Agent": f"food-recall-event-studies {SEC_CONTACT_EMAIL}"
}


def sha256_file(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_edgar_q1_2022_dividend_and_earnings() -> dict:
    """Verify Q1 2022 Form 8-K (2022-05-04) acceptance timestamp and $0.15 dividend record/payable dates."""
    sub = requests.get(
        "https://data.sec.gov/submissions/CIK0001047340.json", headers=SEC_UA, timeout=30
    ).json()
    rec = pd.DataFrame(sub["filings"]["recent"])
    mask = (
        (rec["filingDate"] >= FILE_B_START)
        & (rec["filingDate"] <= FILE_B_END)
        & (rec["form"].isin(["8-K", "10-Q", "8-K/A"]))
    )
    filings_b = rec.loc[
        mask,
        ["form", "filingDate", "acceptanceDateTime", "reportDate", "items", "accessionNumber", "primaryDocument"],
    ].copy()

    # Read Q1 2022 8-K exhibit for dividend declaration details
    q1_8k = filings_b[filings_b["items"].fillna("").str.contains("2.02")].iloc[0]
    acc = q1_8k["accessionNumber"].replace("-", "")
    idx = requests.get(
        f"https://www.sec.gov/Archives/edgar/data/1047340/{acc}/index.json",
        headers=SEC_UA,
        timeout=20,
    ).json()
    htm_files = [
        it["name"]
        for it in idx["directory"]["item"]
        if it["name"].endswith(".htm") and "index" not in it["name"] and it["name"] != "R1.htm"
    ]
    div_snippet = ""
    for fn in htm_files:
        raw = requests.get(
            f"https://www.sec.gov/Archives/edgar/data/1047340/{acc}/{fn}",
            headers=SEC_UA,
            timeout=20,
        ).text
        txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", raw))
        m = re.search(r".{0,40}declared a quarterly cash dividend.{0,220}", txt, re.IGNORECASE)
        if m:
            div_snippet = m.group(0).strip()
            break

    acc_et = (
        pd.to_datetime(q1_8k["acceptanceDateTime"], utc=True)
        .tz_convert("America/New_York")
        .strftime("%Y-%m-%d %H:%M:%S %Z")
    )
    return {
        "q1_2022_8k_filing_date": str(q1_8k["filingDate"]),
        "q1_2022_8k_accession": str(q1_8k["accessionNumber"]),
        "q1_2022_8k_acceptance_utc": str(q1_8k["acceptanceDateTime"]),
        "q1_2022_8k_acceptance_et": acc_et,
        "q1_2022_dividend_declaration_text": div_snippet,
        "all_sec_8k_10q_in_file_b": filings_b.to_dict(orient="records"),
    }


def pull_yahoo_dmc_file_b(file_a_apr11_close: float) -> tuple[pd.DataFrame, dict]:
    url = "https://query1.finance.yahoo.com/v8/finance/chart/DMC"
    params = {
        "period1": YF_B_PERIOD1,
        "period2": YF_B_PERIOD2,
        "interval": "1d",
        "events": "div,splits",
    }
    resp = requests.get(url, params=params, headers=BROWSER_UA, timeout=30)
    resp.raise_for_status()
    result = resp.json()["chart"]["result"][0]

    dates = [
        dt.datetime.fromtimestamp(ts, dt.timezone.utc).strftime("%Y-%m-%d")
        for ts in result["timestamp"]
    ]
    quote = result["indicators"]["quote"][0]
    adjclose = result["indicators"]["adjclose"][0]["adjclose"]

    events = result.get("events", {})
    divs_raw = events.get("dividends", {})
    splits_raw = events.get("splits", {})

    div_map = {
        dt.datetime.fromtimestamp(v["date"], dt.timezone.utc).strftime("%Y-%m-%d"): float(v["amount"])
        for v in divs_raw.values()
    }
    split_map = {
        dt.datetime.fromtimestamp(v["date"], dt.timezone.utc).strftime("%Y-%m-%d"): (
            float(v["numerator"]) / float(v["denominator"])
        )
        for v in splits_raw.values()
    }

    df = pd.DataFrame(
        {
            "date": dates,
            "open": pd.Series(quote["open"], dtype="float64"),
            "high": pd.Series(quote["high"], dtype="float64"),
            "low": pd.Series(quote["low"], dtype="float64"),
            "close": pd.Series(quote["close"], dtype="float64"),
            "adj_close": pd.Series(adjclose, dtype="float64"),
            "volume": pd.Series(quote["volume"], dtype="int64"),
        }
    ).sort_values("date").reset_index(drop=True)

    df = df[(df["date"] >= ANCHOR_DATE) & (df["date"] <= FILE_B_END)].copy().reset_index(drop=True)

    # Verify anchor date 2022-04-11 matches File A close identically
    assert df["date"].iloc[0] == ANCHOR_DATE, f"Missing anchor date {ANCHOR_DATE}"
    anchor_diff = abs(float(df["close"].iloc[0]) - file_a_apr11_close)
    assert anchor_diff < 1e-6, f"Anchor close mismatch on {ANCHOR_DATE}: {df['close'].iloc[0]} vs {file_a_apr11_close}"

    df["dividend"] = df["date"].map(div_map).fillna(0.0)
    df["split_factor"] = df["date"].map(split_map).fillna(1.0)
    df["prev_close"] = df["close"].shift(1)
    df["ret_total"] = (df["close"] * df["split_factor"] + df["dividend"]) / df["prev_close"] - 1.0
    df["ret_adjclose_yf"] = df["adj_close"] / df["adj_close"].shift(1) - 1.0

    df_b = df[(df["date"] >= FILE_B_START) & (df["date"] <= FILE_B_END)].copy().reset_index(drop=True)
    info = {
        "anchor_2022_04_11_close_diff": anchor_diff,
        "dividends_in_file_b": {k: v for k, v in div_map.items() if FILE_B_START <= k <= FILE_B_END},
        "splits_in_file_b": {k: v for k, v in split_map.items() if FILE_B_START <= k <= FILE_B_END},
    }
    return df_b, info


def pull_kenneth_french_factors_file_b() -> pd.DataFrame:
    url = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Research_Data_Factors_daily_CSV.zip"
    resp = requests.get(url, headers=BROWSER_UA, timeout=30)
    resp.raise_for_status()
    with zipfile.ZipFile(io.BytesIO(resp.content)) as zf:
        raw_lines = zf.read(zf.namelist()[0]).decode("latin1").splitlines()

    rows = []
    for line in raw_lines:
        parts = [p.strip() for p in line.split(",")]
        if len(parts) == 5 and len(parts[0]) == 8 and parts[0].isdigit():
            d_fmt = f"{parts[0][:4]}-{parts[0][4:6]}-{parts[0][6:8]}"
            if FILE_B_START <= d_fmt <= FILE_B_END:
                rows.append(
                    {
                        "date": d_fmt,
                        "mkt_rf_pct": float(parts[1]),
                        "smb_pct": float(parts[2]),
                        "hml_pct": float(parts[3]),
                        "rf_pct": float(parts[4]),
                    }
                )
    df = pd.DataFrame(rows).sort_values("date").reset_index(drop=True)
    df["mkt_rf"] = df["mkt_rf_pct"] / 100.0
    df["smb"] = df["smb_pct"] / 100.0
    df["hml"] = df["hml_pct"] / 100.0
    df["rf"] = df["rf_pct"] / 100.0
    df["r_mkt"] = (df["mkt_rf_pct"] + df["rf_pct"]) / 100.0
    return df


def pull_kenneth_french_food_file_b() -> pd.DataFrame:
    url = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/48_Industry_Portfolios_daily_CSV.zip"
    resp = requests.get(url, headers=BROWSER_UA, timeout=30)
    resp.raise_for_status()
    with zipfile.ZipFile(io.BytesIO(resp.content)) as zf:
        raw_lines = zf.read(zf.namelist()[0]).decode("latin1").splitlines()

    in_vw = False
    header_cols = None
    food_idx = None
    rows = []
    for line in raw_lines:
        stripped = line.strip()
        if "Average Value Weighted Returns -- Daily" in stripped:
            in_vw = True
            continue
        if in_vw and "Average Equal Weighted Returns -- Daily" in stripped:
            break
        if not in_vw:
            continue
        if header_cols is None and stripped.startswith(","):
            header_cols = [c.strip() for c in line.split(",")]
            food_idx = header_cols.index("Food")
            continue
        if header_cols is not None:
            parts = [p.strip() for p in line.split(",")]
            if len(parts) == len(header_cols) and len(parts[0]) == 8 and parts[0].isdigit():
                d_fmt = f"{parts[0][:4]}-{parts[0][4:6]}-{parts[0][6:8]}"
                if FILE_B_START <= d_fmt <= FILE_B_END:
                    val_pct = float(parts[food_idx])
                    if val_pct <= -99.0:
                        raise ValueError(f"Missing sentinel {val_pct} on {d_fmt}")
                    rows.append({"date": d_fmt, "food_vw_pct": val_pct})

    df = pd.DataFrame(rows).sort_values("date").reset_index(drop=True)
    df["r_food"] = df["food_vw_pct"] / 100.0
    return df


def main() -> None:
    pull_ts_utc = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    # Load File A last close (2022-04-11)
    est_a = pd.read_csv(DATA_DIR / "file_a_estimation_220_merged.csv")
    apr11_close = float(est_a.loc[est_a["date"] == ANCHOR_DATE, "close"].iloc[0])

    # Load Excel Sessions calendar for File B (2022-04-12 to 2022-06-03)
    xl = pd.read_excel(EXCEL_PATH, sheet_name="Sessions", header=3)
    xl["date"] = pd.to_datetime(xl["Session date"]).dt.strftime("%Y-%m-%d")
    xl_b = xl[(xl["date"] >= FILE_B_START) & (xl["date"] <= FILE_B_END)][
        ["date", "Relative day", "Role"]
    ].copy()
    xl_b = xl_b.rename(columns={"Relative day": "relative_day", "Role": "role"})
    xl_b["relative_day"] = xl_b["relative_day"].astype(int)
    xl_b["role"] = xl_b["role"].fillna("Post-estimation / event screen")

    edgar_b = verify_edgar_q1_2022_dividend_and_earnings()
    yf_b, yf_b_info = pull_yahoo_dmc_file_b(apr11_close)
    ff_b = pull_kenneth_french_factors_file_b()
    food_b = pull_kenneth_french_food_file_b()

    merged_b = (
        xl_b.merge(yf_b, on="date", how="outer", validate="one_to_one")
        .merge(
            ff_b[["date", "mkt_rf_pct", "rf_pct", "mkt_rf", "rf", "r_mkt"]],
            on="date",
            how="outer",
            validate="one_to_one",
        )
        .merge(food_b[["date", "food_vw_pct", "r_food"]], on="date", how="outer", validate="one_to_one")
        .sort_values("date")
        .reset_index(drop=True)
    )

    # Mark Q1 2022 earnings date (2022-05-04, Day -15; 0 on May 24, 25, 26)
    merged_b["d_earn"] = (merged_b["date"] == "2022-05-04").astype(int)
    merged_b["earnings_period"] = merged_b["date"].map({"2022-05-04": "Q1 2022"}).fillna("")

    # Validations
    assert len(merged_b) == 37, f"Expected 37 sessions in File B, got {len(merged_b)}"
    assert merged_b["date"].tolist() == xl_b["date"].tolist(), "File B dates do not match Excel Sessions tab"
    assert merged_b["date"].duplicated().sum() == 0, "Duplicate dates in File B"
    assert merged_b[["ret_total", "r_mkt", "r_food", "volume"]].isna().sum().sum() == 0, "Missing values in File B"
    assert (merged_b["split_factor"] != 1.0).sum() == 0, "Unexpected stock split in File B"
    assert yf_b_info["dividends_in_file_b"] == {"2022-05-17": 0.15}, (
        f"Expected $0.15 ex-dividend on 2022-05-17, got {yf_b_info['dividends_in_file_b']}"
    )

    p_stock_b = DATA_DIR / "file_b_fdp_prices_apr12_jun03_2022.csv"
    p_ff_b = DATA_DIR / "file_b_ff_factors_daily_apr12_jun03_2022.csv"
    p_food_b = DATA_DIR / "file_b_ff_48ind_food_daily_apr12_jun03_2022.csv"
    p_merged_b = DATA_DIR / "file_b_window_37_merged.csv"
    p_meta_b = DATA_DIR / "file_b_pull_summary.json"

    merged_b[
        [
            "date",
            "relative_day",
            "role",
            "open",
            "high",
            "low",
            "close",
            "prev_close",
            "adj_close",
            "volume",
            "dividend",
            "split_factor",
            "ret_total",
            "ret_adjclose_yf",
            "d_earn",
            "earnings_period",
        ]
    ].to_csv(p_stock_b, index=False, float_format="%.10f")
    ff_b.to_csv(p_ff_b, index=False, float_format="%.8f")
    food_b.to_csv(p_food_b, index=False, float_format="%.8f")
    merged_b.to_csv(p_merged_b, index=False, float_format="%.10f")

    div_row = merged_b[merged_b["dividend"] > 0].iloc[0]
    non_div_diff = float(
        (
            merged_b.loc[merged_b["dividend"] == 0, "ret_total"]
            - merged_b.loc[merged_b["dividend"] == 0, "ret_adjclose_yf"]
        )
        .abs()
        .max()
    )
    max_diff = float((merged_b["ret_total"] - merged_b["ret_adjclose_yf"]).abs().max())

    summary_b = {
        "pull_timestamp_utc": pull_ts_utc,
        "file_b_start": FILE_B_START,
        "file_b_end": FILE_B_END,
        "file_b_sessions": int(len(merged_b)),
        "yahoo_file_b_verification": yf_b_info,
        "may17_dividend_row": {
            "date": str(div_row["date"]),
            "relative_day": int(div_row["relative_day"]),
            "prev_close": float(div_row["prev_close"]),
            "close": float(div_row["close"]),
            "dividend": float(div_row["dividend"]),
            "ret_total_crsp": float(div_row["ret_total"]),
            "ret_adjclose_yf": float(div_row["ret_adjclose_yf"]),
        },
        "max_abs_diff_non_dividend_days": non_div_diff,
        "max_abs_diff_all_days": max_diff,
        "edgar_q1_2022_verification": edgar_b,
        "sha256_checksums": {
            p_stock_b.name: sha256_file(p_stock_b),
            p_ff_b.name: sha256_file(p_ff_b),
            p_food_b.name: sha256_file(p_food_b),
            p_merged_b.name: sha256_file(p_merged_b),
        },
    }
    p_meta_b.write_text(json.dumps(summary_b, indent=2), encoding="utf-8")

    print("=== Phase 2 File B Data Pull & Verification Complete ===")
    print(f"UTC Pull Timestamp: {pull_ts_utc}")
    print(f"File B Span: {merged_b['date'].iloc[0]} (Day {merged_b['relative_day'].iloc[0]}) to {merged_b['date'].iloc[-1]} (Day {merged_b['relative_day'].iloc[-1]}), N={len(merged_b)}")
    print(f"Verified Ex-Dividend Date: {yf_b_info['dividends_in_file_b']} | Splits: {yf_b_info['splits_in_file_b']}")
    print(f"SEC Q1 2022 Dividend Text: {edgar_b['q1_2022_dividend_declaration_text']}")
    print(f"Max |CRSP total return - YF AdjClose return| on 36 non-div sessions: {non_div_diff:.3e}; on May 17 ex-div date: {max_diff:.3e}")


if __name__ == "__main__":
    main()
