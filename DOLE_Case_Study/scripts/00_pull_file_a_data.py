"""
Phase 1 (BLINDED) Data Pull & Validation — Dole plc (NYSE: DOLE, SEC CIK 0001857475)
Case 2: February 2024 Rizo-Lopez Foods Listeria-related salad-kit recall

STRICT BLINDING RULE:
- Primary Day 0 = Friday, 2024-02-09 (following Business Wire 20240208760695 on Thu 2024-02-08 at 8:16 PM ET, after close;
  1-session backward shift to 2024-02-08 because dole.com shows no posting time).
- Permitted File A window: 2023-01-12 through 2023-12-26 ONLY
  (covering estimation days -250 [2023-02-10] to -31 [2023-12-26], exact 220 sessions).
- File B starts 2023-12-27. File A ends 11 NYSE trading sessions strictly before t_incident = 2024-01-11.
- Zero DOLE stock prices, returns, or volume after 2023-12-26 may be requested, inspected, or saved.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import io
import json
import os
import pathlib
import zipfile

import openpyxl
import pandas as pd
import requests

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
EXCEL_PATH = ROOT / "DOLE-Timeline-and-News-Log.xlsx"

MIN_PULL_DATE = "2023-01-12"
EST_START_DATE = "2023-02-10"
MAX_BLINDED_DATE = "2023-12-26"
T_INCIDENT_DATE = "2024-01-11"

# Strict Unix bounds for Yahoo Finance v8 chart query:
# 2023-01-12 00:00:00 UTC -> 1673481600
# 2023-12-27 00:00:00 UTC (= 2023-12-26 19:00:00 EST, 3h after Dec 26 close and 14.5h before Dec 27 open) -> 1703635200
YF_PERIOD1 = 1673481600
YF_PERIOD2 = 1703635200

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
    bad_cutoff = s[s > MAX_BLINDED_DATE].tolist()
    bad_incident = s[s >= T_INCIDENT_DATE].tolist()
    if bad_cutoff or bad_incident:
        raise RuntimeError(
            f"BLINDING VIOLATION in {source_label}: dates > {MAX_BLINDED_DATE}: {bad_cutoff[:5]}"
        )


def sha256_file(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_sessions_from_workbook(xlsx_path: pathlib.Path) -> pd.DataFrame:
    """Evaluate the `Sessions` tab directly from its anchor cells (A5, H4 Day 0 = 2024-02-09, and H13:H24 NYSE holidays)."""
    wb = openpyxl.load_workbook(xlsx_path, data_only=False)
    ws = wb["Sessions"]

    start_val = ws["A5"].value
    day0_val = ws["H4"].value
    if isinstance(start_val, dt.datetime):
        start_val = start_val.date()
    if isinstance(day0_val, dt.datetime):
        day0_val = day0_val.date()

    holidays: set[dt.date] = set()
    for r_i in range(13, 25):
        hv = ws.cell(r_i, 8).value
        if isinstance(hv, dt.datetime):
            holidays.add(hv.date())
        elif isinstance(hv, dt.date):
            holidays.add(hv)

    sess_dates: list[dt.date] = [start_val]
    cur = start_val
    while len(sess_dates) < 301:
        cur = cur + dt.timedelta(days=1)
        if cur.weekday() < 5 and cur not in holidays:
            sess_dates.append(cur)

    day0_idx = sess_dates.index(day0_val)
    rows = []
    for idx, d in enumerate(sess_dates):
        rel = idx - day0_idx
        d_str = d.strftime("%Y-%m-%d")
        if -250 <= rel <= -31:
            role = "Estimation"
        elif 0 <= rel <= 1:
            role = "Event window"
        else:
            role = "Pre-estimation buffer"
        if d_str <= MAX_BLINDED_DATE:
            rows.append({"date": d_str, "relative_day": rel, "role": role})

    df = pd.DataFrame(rows)
    assert_blinded(df["date"], "Workbook Sessions File A")
    return df


def pull_sec_edgar_dole_metadata_and_6k_earnings() -> tuple[dict, pd.DataFrame]:
    url = "https://data.sec.gov/submissions/CIK0001857475.json"
    resp = requests.get(url, headers=SEC_UA, timeout=30)
    resp.raise_for_status()
    sec = resp.json()

    cik_str = str(sec.get("cik")).zfill(10)
    if cik_str != "0001857475":
        raise ValueError(f"Unexpected CIK: {cik_str}")

    recent = pd.DataFrame(sec["filings"]["recent"])
    mask = (
        (recent["filingDate"] >= MIN_PULL_DATE)
        & (recent["filingDate"] <= MAX_BLINDED_DATE)
        & (recent["form"] == "6-K")
        & (recent["primaryDocument"].str.contains("pressrelease|pressrelea", case=False, na=False))
    )
    earn = recent.loc[
        mask,
        [
            "form",
            "filingDate",
            "acceptanceDateTime",
            "reportDate",
            "accessionNumber",
            "primaryDocument",
        ],
    ].copy()
    earn = earn.sort_values("filingDate").reset_index(drop=True)

    acc_utc = pd.to_datetime(earn["acceptanceDateTime"], utc=True)
    acc_et = acc_utc.dt.tz_convert("America/New_York")
    earn["acceptance_et"] = acc_et.dt.strftime("%Y-%m-%d %H:%M:%S %Z")

    quarter_map = {
        "2023-03-07": "Q4 / FY 2022",
        "2023-05-18": "Q1 2023",
        "2023-08-17": "Q2 2023",
        "2023-11-16": "Q3 2023",
    }
    reaction_dates = []
    periods = []
    in_est = []
    for idx, row in earn.iterrows():
        t_et = acc_et.iloc[idx]
        fdate = row["filingDate"]
        if t_et.hour < 9 or (t_et.hour == 9 and t_et.minute < 30):
            rdate = fdate
        else:
            raise ValueError(f"Non-pre-open 6-K earnings release requires shift verification: {t_et}")
        reaction_dates.append(rdate)
        periods.append(quarter_map.get(fdate, "Unknown"))
        in_est.append(EST_START_DATE <= rdate <= MAX_BLINDED_DATE)

    earn["reaction_session"] = reaction_dates
    earn["fiscal_period"] = periods
    earn["in_estimation_window"] = in_est
    assert_blinded(earn["reaction_session"], "SEC EDGAR Form 6-K earnings filings")

    form4_23_24 = recent[
        (recent["form"].isin(["3", "4", "4/A", "5"]))
        & (recent["filingDate"] >= "2023-01-01")
        & (recent["filingDate"] <= "2024-12-31")
    ]

    meta_info = {
        "cik": cik_str,
        "name": sec.get("name"),
        "tickers": sec.get("tickers"),
        "exchanges": sec.get("exchanges"),
        "sic": sec.get("sic"),
        "sicDescription": sec.get("sicDescription"),
        "issuer_regime": "Foreign Private Issuer (Ireland; Form 20-F and Form 6-K filer; Section 16 exempt in 2023-2024)",
        "form_3_4_5_count_in_2023_2024": int(len(form4_23_24)),
    }
    return meta_info, earn


def pull_yahoo_dole_file_a() -> tuple[pd.DataFrame, dict]:
    url = "https://query1.finance.yahoo.com/v8/finance/chart/DOLE"
    params = {
        "period1": YF_PERIOD1,
        "period2": YF_PERIOD2,
        "interval": "1d",
        "events": "div,splits",
    }
    resp = requests.get(url, params=params, headers=BROWSER_UA, timeout=30)
    resp.raise_for_status()
    result = resp.json()["chart"]["result"][0]
    meta = result["meta"]

    dates = [
        dt.datetime.fromtimestamp(ts, dt.timezone.utc).strftime("%Y-%m-%d")
        for ts in result["timestamp"]
    ]
    assert_blinded(dates, "Yahoo Finance DOLE v8 chart")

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
    assert_blinded(df["date"], "Yahoo Finance DOLE filtered DataFrame")

    df["dividend"] = df["date"].map(div_map).fillna(0.0)
    df["split_factor"] = df["date"].map(split_map).fillna(1.0)
    df["ret_total"] = (df["close"] * df["split_factor"] + df["dividend"]) / df["close"].shift(1) - 1.0
    df["ret_adjclose_yf"] = df["adj_close"] / df["adj_close"].shift(1) - 1.0

    yf_info = {
        "symbol": meta.get("symbol"),
        "exchangeName": meta.get("exchangeName"),
        "longName": meta.get("longName"),
        "currency": meta.get("currency"),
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


def pull_kenneth_french_food_file_a() -> pd.DataFrame:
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
                if MIN_PULL_DATE <= d_fmt <= MAX_BLINDED_DATE:
                    val_pct = float(parts[food_idx])
                    if val_pct <= -99.0:
                        raise ValueError(f"Missing sentinel {val_pct} on {d_fmt}")
                    rows.append({"date": d_fmt, "food_vw_pct": val_pct})

    df = pd.DataFrame(rows).sort_values("date").reset_index(drop=True)
    assert_blinded(df["date"], "Kenneth French 48_Industry_Portfolios_daily (Food VW)")
    df["r_food"] = df["food_vw_pct"] / 100.0
    return df


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    # Remove any old dec22 File A CSVs so no stale extracts remain
    for old_f in DATA_DIR.glob("*dec22_2023.csv"):
        old_f.unlink()

    pull_ts_utc = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    xl_file_a = load_sessions_from_workbook(EXCEL_PATH)
    sec_meta, earn_df = pull_sec_edgar_dole_metadata_and_6k_earnings()
    yf_df, yf_info = pull_yahoo_dole_file_a()
    ff_df = pull_kenneth_french_factors_file_a()
    food_df = pull_kenneth_french_food_file_a()

    earn_map = dict(
        zip(
            earn_df.loc[earn_df["in_estimation_window"], "reaction_session"],
            earn_df.loc[earn_df["in_estimation_window"], "fiscal_period"],
        )
    )

    merged_all = (
        xl_file_a.merge(yf_df, on="date", how="outer", validate="one_to_one")
        .merge(
            ff_df[["date", "mkt_rf_pct", "rf_pct", "mkt_rf", "rf", "r_mkt"]],
            on="date",
            how="outer",
            validate="one_to_one",
        )
        .merge(food_df[["date", "food_vw_pct", "r_food"]], on="date", how="outer", validate="one_to_one")
        .sort_values("date")
        .reset_index(drop=True)
    )
    assert_blinded(merged_all["date"], "Merged DOLE File A")

    merged_all["d_earn"] = merged_all["date"].isin(earn_map.keys()).astype(int)
    merged_all["earnings_period"] = merged_all["date"].map(earn_map).fillna("")

    est_220 = merged_all[merged_all["role"] == "Estimation"].copy().reset_index(drop=True)
    xl_est_dates = xl_file_a.loc[xl_file_a["role"] == "Estimation", "date"].tolist()

    assert len(est_220) == 220, f"Expected 220 estimation sessions, got {len(est_220)}"
    assert est_220["date"].tolist() == xl_est_dates, "Estimation dates do not match Sessions tab 1-for-1"
    assert est_220["date"].iloc[0] == "2023-02-10" and int(est_220["relative_day"].iloc[0]) == -250
    assert est_220["date"].iloc[-1] == "2023-12-26" and int(est_220["relative_day"].iloc[-1]) == -31
    assert str(est_220["date"].max()) < T_INCIDENT_DATE
    assert est_220["date"].duplicated().sum() == 0, "Duplicate dates found"
    assert est_220[["ret_total", "r_mkt", "r_food", "volume"]].isna().sum().sum() == 0, "Missing values found"
    assert (est_220["volume"] <= 0).sum() == 0, "Non-positive volume found"
    assert int(est_220["d_earn"].sum()) == 4, f"Expected 4 File A Form 6-K earnings sessions, got {est_220['d_earn'].sum()}"

    expected_divs = {
        "2023-03-30": 0.08,
        "2023-06-15": 0.08,
        "2023-09-13": 0.08,
        "2023-12-13": 0.08,
    }
    assert yf_info["dividends_in_file_a"] == expected_divs
    assert yf_info["splits_in_file_a"] == {}

    for col in ["ret_total", "r_mkt", "r_food"]:
        sd = float(est_220[col].std(ddof=1))
        assert 0.003 < sd < 0.05, f"Unit mismatch suspected in {col}: std={sd}"

    est_with_prev = merged_all.copy()
    est_with_prev["prev_close"] = est_with_prev["close"].shift(1)
    zero_ret_rows = est_with_prev[(est_with_prev["role"] == "Estimation") & (est_with_prev["ret_total"] == 0.0)][
        ["date", "relative_day", "open", "high", "low", "prev_close", "close", "volume"]
    ]

    p_stock = DATA_DIR / "file_a_dole_prices_jan12_dec26_2023.csv"
    p_ff = DATA_DIR / "file_a_ff_factors_daily_jan12_dec26_2023.csv"
    p_food = DATA_DIR / "file_a_ff_48ind_food_daily_jan12_dec26_2023.csv"
    p_est = DATA_DIR / "file_a_estimation_220_merged.csv"
    p_earn = DATA_DIR / "file_a_edgar_6k_earnings_filings.csv"
    p_meta = DATA_DIR / "file_a_pull_summary.json"

    merged_all[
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
    ].to_csv(p_stock, index=False, float_format="%.10f")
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
        "primary_day_0": "2024-02-09",
        "blinding_cutoff": MAX_BLINDED_DATE,
        "file_b_start_date": "2023-12-27",
        "t_incident_date": T_INCIDENT_DATE,
        "max_date_in_saved_files": str(merged_all["date"].max()),
        "strictly_before_t_incident": bool(str(merged_all["date"].max()) < T_INCIDENT_DATE),
        "total_file_a_sessions": int(len(merged_all)),
        "estimation_sessions": int(len(est_220)),
        "estimation_start": str(est_220["date"].iloc[0]),
        "estimation_end": str(est_220["date"].iloc[-1]),
        "sec_edgar_entity": sec_meta,
        "yahoo_finance_meta": yf_info,
        "max_abs_diff_ret_total_vs_yf_adjclose": max_ret_diff,
        "max_abs_diff_non_dividend_days": non_div_diff,
        "zero_return_sessions_in_estimation_count": int(len(zero_ret_rows)),
        "zero_return_sessions_in_estimation": zero_ret_rows.to_dict(orient="records"),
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

    print("=== Phase 1 Blinded File A Data Pull & Validation Complete (DOLE, Updated Day 0 = 2024-02-09) ===")
    print(f"UTC Pull Timestamp: {pull_ts_utc}")
    print(f"Strict Max Date Across All Outputs: {merged_all['date'].max()} (< {T_INCIDENT_DATE}: {merged_all['date'].max() < T_INCIDENT_DATE})")
    print(f"File A Total Sessions (2023-01-12 to 2023-12-26): {len(merged_all)}")
    print(f"Estimation Window Sessions (-250 to -31): {len(est_220)} ({est_220['date'].iloc[0]} to {est_220['date'].iloc[-1]})")
    print(f"Unchanged-close (0.0% return) sessions in estimation window: {len(zero_ret_rows)}")


if __name__ == "__main__":
    main()
