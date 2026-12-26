"""
Phase 1 (BLINDED) Data Pull and Validation — Fresh Del Monte Produce Inc. (NYSE: FDP in 2022; now Del Monte Corp, NYSE: DMC, CIK 0001047340)

STRICT BLINDING RULE:
- Permitted window (File A): 2021-05-01 through 2022-04-11 ONLY (covering estimation days -250 [2021-05-28] to -31 [2022-04-11]).
- Prohibited window (File B): 2022-04-12 through 2022-06-03. Zero stock price, return, or volume observations after 2022-04-11 may be requested, inspected, or saved.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import io
import json
import os
import pathlib
import zipfile

import numpy as np
import pandas as pd
import requests

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
EXCEL_PATH = ROOT / "FDP-Timeline-and-News-Log.xlsx"

MIN_PULL_DATE = "2021-05-01"
EST_START_DATE = "2021-05-28"
MAX_BLINDED_DATE = "2022-04-11"

# Unix timestamps strictly bounding Yahoo Finance v8 chart query:
# 2021-05-01 00:00:00 UTC -> 1619827200
# 2022-04-12 00:00:00 UTC (= 2022-04-11 20:00:00 EDT, 13.5h before 2022-04-12 NYSE open) -> 1649721600
YF_PERIOD1 = 1619827200
YF_PERIOD2 = 1649721600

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


def assert_blinded(dates: pd.Series | list[str], source_label: str) -> None:
    s = pd.Series(dates).astype(str)
    violations = s[s > MAX_BLINDED_DATE].tolist()
    if violations:
        raise RuntimeError(
            f"BLINDING VIOLATION in {source_label}: found dates > {MAX_BLINDED_DATE}: {violations[:5]}"
        )


def sha256_file(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pull_sec_edgar_metadata_and_earnings() -> tuple[dict, pd.DataFrame]:
    url = "https://data.sec.gov/submissions/CIK0001047340.json"
    resp = requests.get(url, headers=SEC_UA, timeout=30)
    resp.raise_for_status()
    sec = resp.json()

    cik_str = str(sec.get("cik")).zfill(10)
    if cik_str != "0001047340":
        raise ValueError(f"Unexpected CIK: {cik_str}")

    recent = pd.DataFrame(sec["filings"]["recent"])
    mask = (
        (recent["filingDate"] >= MIN_PULL_DATE)
        & (recent["filingDate"] <= MAX_BLINDED_DATE)
        & (recent["items"].fillna("").str.contains("2.02"))
    )
    earn = recent.loc[
        mask,
        [
            "form",
            "filingDate",
            "acceptanceDateTime",
            "reportDate",
            "items",
            "accessionNumber",
            "primaryDocument",
        ],
    ].copy()
    earn = earn.sort_values("filingDate").reset_index(drop=True)

    # Convert acceptanceDateTime (UTC) to America/New_York to determine exact first tradable NYSE session
    acc_utc = pd.to_datetime(earn["acceptanceDateTime"], utc=True)
    acc_et = acc_utc.dt.tz_convert("America/New_York")
    earn["acceptance_et"] = acc_et.dt.strftime("%Y-%m-%d %H:%M:%S %Z")

    # Pre-market (< 09:30 ET) maps to same filingDate; after-close (>= 16:00 ET) would map to next trading day
    reaction_dates = []
    quarters = []
    in_est_window = []
    quarter_map = {
        "2021-05-05": "Q1 2021",
        "2021-08-04": "Q2 2021",
        "2021-11-03": "Q3 2021",
        "2022-02-23": "Q4 / FY 2021",
    }
    for idx, row in earn.iterrows():
        t_et = acc_et.iloc[idx]
        fdate = row["filingDate"]
        if t_et.hour < 9 or (t_et.hour == 9 and t_et.minute < 30):
            rdate = fdate
        else:
            raise ValueError(f"Non-pre-market earnings timestamp requires calendar shift check: {t_et}")
        reaction_dates.append(rdate)
        quarters.append(quarter_map.get(fdate, "Unknown"))
        in_est_window.append(EST_START_DATE <= rdate <= MAX_BLINDED_DATE)

    earn["reaction_session"] = reaction_dates
    earn["fiscal_period"] = quarters
    earn["in_estimation_window"] = in_est_window
    assert_blinded(earn["reaction_session"], "SEC EDGAR earnings filings")

    meta_info = {
        "cik": cik_str,
        "current_name": sec.get("name"),
        "tickers": sec.get("tickers"),
        "exchanges": sec.get("exchanges"),
        "sic": sec.get("sic"),
        "sicDescription": sec.get("sicDescription"),
        "formerNames": sec.get("formerNames"),
    }
    return meta_info, earn


def pull_yahoo_dmc_file_a() -> tuple[pd.DataFrame, dict]:
    url = "https://query1.finance.yahoo.com/v8/finance/chart/DMC"
    params = {
        "period1": YF_PERIOD1,
        "period2": YF_PERIOD2,
        "interval": "1d",
        "events": "div,splits",
    }
    resp = requests.get(url, params=params, headers=BROWSER_UA, timeout=30)
    resp.raise_for_status()
    payload = resp.json()
    result = payload["chart"]["result"][0]
    meta = result["meta"]

    timestamps = result["timestamp"]
    dates = [
        dt.datetime.fromtimestamp(ts, dt.timezone.utc).strftime("%Y-%m-%d")
        for ts in timestamps
    ]
    assert_blinded(dates, "Yahoo Finance DMC v8 chart")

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
    )
    df = df[(df["date"] >= MIN_PULL_DATE) & (df["date"] <= MAX_BLINDED_DATE)].copy()
    df = df.sort_values("date").reset_index(drop=True)
    assert_blinded(df["date"], "Yahoo Finance DMC filtered DataFrame")

    df["dividend"] = df["date"].map(div_map).fillna(0.0)
    df["split_factor"] = df["date"].map(split_map).fillna(1.0)

    # CRSP-standard simple daily total return: (P_t * split_factor_t + Div_t) / P_{t-1} - 1
    df["ret_total"] = (df["close"] * df["split_factor"] + df["dividend"]) / df["close"].shift(1) - 1.0
    # Yahoo backward-adjusted close simple return: AdjClose_t / AdjClose_{t-1} - 1
    df["ret_adjclose_yf"] = df["adj_close"] / df["adj_close"].shift(1) - 1.0

    # Also check legacy ticker FDP response code for provenance
    fdp_resp = requests.get(
        "https://query1.finance.yahoo.com/v8/finance/chart/FDP",
        params=params,
        headers=BROWSER_UA,
        timeout=20,
    )

    yf_info = {
        "symbol": meta.get("symbol"),
        "exchangeName": meta.get("exchangeName"),
        "longName": meta.get("longName"),
        "currency": meta.get("currency"),
        "fdp_legacy_http_status": fdp_resp.status_code,
        "fdp_legacy_message": fdp_resp.text[:200],
        "dividends_in_file_a": div_map,
        "splits_in_file_a": split_map,
    }
    return df, yf_info


def pull_kenneth_french_factors_file_a() -> pd.DataFrame:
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
            if MIN_PULL_DATE <= d_fmt <= MAX_BLINDED_DATE:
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
    assert_blinded(df["date"], "Kenneth French F-F_Research_Data_Factors_daily")

    df["mkt_rf"] = df["mkt_rf_pct"] / 100.0
    df["smb"] = df["smb_pct"] / 100.0
    df["hml"] = df["hml_pct"] / 100.0
    df["rf"] = df["rf_pct"] / 100.0
    df["r_mkt"] = (df["mkt_rf_pct"] + df["rf_pct"]) / 100.0
    return df


def pull_kenneth_french_food_industry_file_a() -> pd.DataFrame:
    url = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/48_Industry_Portfolios_daily_CSV.zip"
    resp = requests.get(url, headers=BROWSER_UA, timeout=30)
    resp.raise_for_status()
    with zipfile.ZipFile(io.BytesIO(resp.content)) as zf:
        raw_lines = zf.read(zf.namelist()[0]).decode("latin1").splitlines()

    in_vw_section = False
    header_cols = None
    food_idx = None
    rows = []

    for line in raw_lines:
        stripped = line.strip()
        if "Average Value Weighted Returns -- Daily" in stripped:
            in_vw_section = True
            continue
        if in_vw_section and "Average Equal Weighted Returns -- Daily" in stripped:
            # Stop immediately before Equal Weighted table
            break
        if not in_vw_section:
            continue
        if header_cols is None and stripped.startswith(","):
            header_cols = [c.strip() for c in line.split(",")]
            food_idx = header_cols.index("Food")
            continue
        if header_cols is not None:
            parts = [p.strip() for p in line.split(",")]
            if len(parts) == len(header_cols) and len(parts[0]) == 8 and parts[0].isdigit():
                d_fmt = f"{parts[0][:4]}-{parts[0][4:6]}-{parts[0][6:8]}"
                if MIN_PULL_DATE <= d_fmt <= MAX_BLINDED_DATE:
                    val_pct = float(parts[food_idx])
                    if val_pct <= -99.0:
                        raise ValueError(f"Missing sentinel {val_pct} in Food industry return on {d_fmt}")
                    rows.append({"date": d_fmt, "food_vw_pct": val_pct})

    df = pd.DataFrame(rows).sort_values("date").reset_index(drop=True)
    assert_blinded(df["date"], "Kenneth French 48_Industry_Portfolios_daily (Food VW)")
    df["r_food"] = df["food_vw_pct"] / 100.0
    return df


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    pull_ts_utc = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    # 1. Load Excel Sessions calendar (strictly <= 2022-04-11)
    xl = pd.read_excel(EXCEL_PATH, sheet_name="Sessions", header=3)
    xl["date"] = pd.to_datetime(xl["Session date"]).dt.strftime("%Y-%m-%d")
    xl_file_a = xl[xl["date"] <= MAX_BLINDED_DATE][["date", "Relative day", "Role"]].copy()
    xl_file_a = xl_file_a.rename(columns={"Relative day": "relative_day", "Role": "role"})
    xl_file_a["relative_day"] = xl_file_a["relative_day"].astype(int)
    xl_file_a["role"] = xl_file_a["role"].fillna("Pre-estimation buffer")
    assert_blinded(xl_file_a["date"], "Excel Sessions File A")

    # 2. Pull SEC EDGAR identity & earnings announcements
    sec_meta, earn_df = pull_sec_edgar_metadata_and_earnings()

    # 3. Pull Yahoo Finance DMC File A prices, dividends, splits, volume
    yf_df, yf_info = pull_yahoo_dmc_file_a()

    # 4. Pull Kenneth French Factors & 48-Industry Food Products (Value-Weighted)
    ff_df = pull_kenneth_french_factors_file_a()
    food_df = pull_kenneth_french_food_industry_file_a()

    # 5. Merge and validate File A (all 239 sessions from 2021-05-03 to 2022-04-11)
    earn_map = dict(
        zip(
            earn_df.loc[earn_df["in_estimation_window"], "reaction_session"],
            earn_df.loc[earn_df["in_estimation_window"], "fiscal_period"],
        )
    )
    merged_all = (
        xl_file_a.merge(yf_df, on="date", how="outer", validate="one_to_one")
        .merge(ff_df[["date", "mkt_rf_pct", "rf_pct", "mkt_rf", "rf", "r_mkt"]], on="date", how="outer", validate="one_to_one")
        .merge(food_df[["date", "food_vw_pct", "r_food"]], on="date", how="outer", validate="one_to_one")
        .sort_values("date")
        .reset_index(drop=True)
    )
    assert_blinded(merged_all["date"], "Merged File A")

    merged_all["d_earn"] = merged_all["date"].isin(earn_map.keys()).astype(int)
    merged_all["earnings_period"] = merged_all["date"].map(earn_map).fillna("")

    # Subset to exact 220 estimation sessions (days -250 to -31: 2021-05-28 to 2022-04-11)
    est_220 = merged_all[merged_all["role"] == "Estimation"].copy().reset_index(drop=True)
    xl_est_dates = xl_file_a.loc[xl_file_a["role"] == "Estimation", "date"].tolist()

    # Strict validation checks
    assert len(est_220) == 220, f"Expected 220 estimation sessions, got {len(est_220)}"
    assert est_220["date"].tolist() == xl_est_dates, "Estimation dates do not match Excel Sessions tab 1-for-1"
    assert est_220["date"].iloc[0] == "2021-05-28" and int(est_220["relative_day"].iloc[0]) == -250
    assert est_220["date"].iloc[-1] == "2022-04-11" and int(est_220["relative_day"].iloc[-1]) == -31
    assert est_220["date"].duplicated().sum() == 0, "Duplicate dates found"
    assert est_220[["ret_total", "r_mkt", "r_food", "volume"]].isna().sum().sum() == 0, "Missing values found in estimation window"
    assert (est_220["volume"] <= 0).sum() == 0, "Non-positive volume found"
    assert int(est_220["d_earn"].sum()) == 3, f"Expected 3 estimation-window earnings dates, got {est_220['d_earn'].sum()}"

    # Unit sanity checks (decimal daily returns should have std around 0.005 - 0.03, not 0.5 - 3.0)
    for col in ["ret_total", "r_mkt", "r_food"]:
        sd = float(est_220[col].std(ddof=1))
        assert 0.003 < sd < 0.05, f"Unit mismatch suspected in {col}: std={sd}"

    # Save CSV files
    p_stock = DATA_DIR / "file_a_fdp_prices_may2021_apr11_2022.csv"
    p_ff = DATA_DIR / "file_a_ff_factors_daily_may2021_apr11_2022.csv"
    p_food = DATA_DIR / "file_a_ff_48ind_food_daily_may2021_apr11_2022.csv"
    p_est = DATA_DIR / "file_a_estimation_220_merged.csv"
    p_earn = DATA_DIR / "file_a_edgar_earnings_filings.csv"
    p_meta = DATA_DIR / "file_a_pull_summary.json"

    yf_out = merged_all[
        [
            "date",
            "relative_day",
            "role",
            "open",
            "high",
            "low",
            "close",
            "adj_close",
            "volume",
            "dividend",
            "split_factor",
            "ret_total",
            "ret_adjclose_yf",
            "d_earn",
            "earnings_period",
        ]
    ]
    yf_out.to_csv(p_stock, index=False, float_format="%.10f")
    ff_df.to_csv(p_ff, index=False, float_format="%.8f")
    food_df.to_csv(p_food, index=False, float_format="%.8f")
    est_220.to_csv(p_est, index=False, float_format="%.10f")
    earn_df.to_csv(p_earn, index=False)

    max_ret_diff = float((est_220["ret_total"] - est_220["ret_adjclose_yf"]).abs().max())
    non_div_diff = float(
        (
            est_220.loc[est_220["dividend"] == 0, "ret_total"]
            - est_220.loc[est_220["dividend"] == 0, "ret_adjclose_yf"]
        )
        .abs()
        .max()
    )

    summary = {
        "pull_timestamp_utc": pull_ts_utc,
        "blinding_cutoff": MAX_BLINDED_DATE,
        "max_date_in_saved_files": str(merged_all["date"].max()),
        "total_file_a_sessions": int(len(merged_all)),
        "estimation_sessions": int(len(est_220)),
        "estimation_start": str(est_220["date"].iloc[0]),
        "estimation_end": str(est_220["date"].iloc[-1]),
        "sec_edgar_entity": sec_meta,
        "yahoo_finance_meta": yf_info,
        "max_abs_diff_ret_total_vs_yf_adjclose": max_ret_diff,
        "max_abs_diff_non_dividend_days": non_div_diff,
        "estimation_earnings_sessions": earn_map,
        "sha256_checksums": {
            p_stock.name: sha256_file(p_stock),
            p_ff.name: sha256_file(p_ff),
            p_food.name: sha256_file(p_food),
            p_est.name: sha256_file(p_est),
            p_earn.name: sha256_file(p_earn),
        },
    }
    p_meta.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print("=== Phase 1 Blinded File A Data Pull & Validation Complete ===")
    print(f"UTC Pull Timestamp: {pull_ts_utc}")
    print(f"Strict Max Date Across All Outputs: {merged_all['date'].max()} (Blinding Cutoff: {MAX_BLINDED_DATE})")
    print(f"File A Total Sessions (2021-05-03 to 2022-04-11): {len(merged_all)}")
    print(f"Estimation Window Sessions (-250 to -31): {len(est_220)} (100% match with Excel Sessions tab)")
    print(f"Max |CRSP total return - YF AdjClose return| on 217 non-dividend sessions: {non_div_diff:.3e}")
    print(f"Max |CRSP total return - YF AdjClose return| on 3 dividend ex-dates: {max_ret_diff:.3e}")
    print(f"Estimation-window earnings sessions (D_earn=1): {earn_map}")


if __name__ == "__main__":
    main()
