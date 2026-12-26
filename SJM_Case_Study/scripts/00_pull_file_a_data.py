"""
Case 3, Step 2 (BLINDED File A Only) Data Pull & Validation — The J.M. Smucker Company (NYSE: SJM, SEC CIK 0000091419)
May 2022 Jif Peanut Butter Salmonella Recall

STRICT BLINDING RULE:
- Primary Day 0 = Monday, 2022-05-23 (following PR Newswire 301552366 on Fri 2022-05-20 at 9:40 PM ET, after close).
- Pre-File-A draft protocol locked at `backups/SJM_Protocol_pre_FileA.md`
  (SHA-256: `5e55c7cfab7a7d4c169bd2e5838d67bc149f9e4229b1d19daf5b286d975a472f`).
- Permitted File A window:
    * Estimation sessions: `2021-05-26` (Day -250) through `2022-04-07` (Day -31), exact 220 NYSE sessions.
    * Earlier close needed for first return: `2021-05-25` (Day -251) ONLY (1 prior close).
- This script REFUSES and aborts immediately if any date > `2022-04-07` appears in any downloaded or processed dataset.
- File B (`2022-04-08` to `2022-05-31` only, Day -30 to Day +5; nothing later) is strictly untouched until `"Freeze approved"`.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import io
import json
import os
import pathlib
import zipfile
from zoneinfo import ZoneInfo

import openpyxl
import pandas as pd
import requests

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
EXCEL_PATH = ROOT / "SJM-Timeline-and-News-Log.xlsx"
PRE_FILEA_BACKUP = ROOT / "backups" / "SJM_Protocol_pre_FileA.md"
EXPECTED_PRE_FILEA_SHA256 = "5e55c7cfab7a7d4c169bd2e5838d67bc149f9e4229b1d19daf5b286d975a472f"

PRIOR_CLOSE_DATE = "2021-05-25"  # Single earlier close needed for 2021-05-26 return (Day -251)
EST_START_DATE = "2021-05-26"    # Day -250
MAX_BLINDED_DATE = "2022-04-07"  # Day -31 (hard File A cutoff)

# Strict Unix bounds for Yahoo Finance v8 chart query:
# 2021-05-25 00:00:00 UTC (= 2021-05-24 20:00:00 EDT, after May 24 close, before May 25 open) -> 1621900800
# 2022-04-08 00:00:00 UTC (= 2022-04-07 20:00:00 EDT, 4h after Apr 7 close and 13.5h before Apr 8 open) -> 1649376000
YF_PERIOD1 = int(dt.datetime(2021, 5, 25, 0, 0, 0, tzinfo=dt.timezone.utc).timestamp())
YF_PERIOD2 = int(dt.datetime(2022, 4, 8, 0, 0, 0, tzinfo=dt.timezone.utc).timestamp())
assert YF_PERIOD1 == 1621900800 and YF_PERIOD2 == 1649376000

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


def assert_blinded(dates: pd.Series | list[str], source_label: str) -> None:
    s = pd.Series(dates).astype(str)
    bad_after = s[s > MAX_BLINDED_DATE].tolist()
    bad_before = s[s < PRIOR_CLOSE_DATE].tolist()
    if bad_after:
        raise RuntimeError(
            f"BLINDING VIOLATION in {source_label}: dates after {MAX_BLINDED_DATE} detected and refused: {bad_after[:5]}"
        )
    if bad_before:
        raise RuntimeError(
            f"WINDOW VIOLATION in {source_label}: dates earlier than required prior close {PRIOR_CLOSE_DATE}: {bad_before[:5]}"
        )


def verify_pre_filea_lock() -> None:
    if not PRE_FILEA_BACKUP.exists():
        raise RuntimeError(f"Missing pre-FileA protocol backup: {PRE_FILEA_BACKUP}")
    actual = sha256_file(PRE_FILEA_BACKUP)
    if actual != EXPECTED_PRE_FILEA_SHA256:
        raise RuntimeError(
            f"Pre-FileA SHA-256 mismatch! Expected {EXPECTED_PRE_FILEA_SHA256}, got {actual}"
        )


def load_sessions_from_workbook(xlsx_path: pathlib.Path) -> pd.DataFrame:
    """Evaluate the `Sessions` tab from its anchor cells (A5, H4 Day 0 = 2022-05-23, and H13:H23 NYSE holidays)."""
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
        if d_str == PRIOR_CLOSE_DATE:
            role = "Prior close for first return"
        elif -250 <= rel <= -31:
            role = "Estimation"
        else:
            continue
        rows.append({"date": d_str, "relative_day": rel, "role": role})

    df = pd.DataFrame(rows)
    assert_blinded(df["date"], "Workbook Sessions File A")
    return df


def pull_sec_edgar_sjm_metadata_and_8k_earnings() -> tuple[dict, pd.DataFrame]:
    url = "https://data.sec.gov/submissions/CIK0000091419.json"
    resp = requests.get(url, headers=SEC_UA, timeout=30)
    resp.raise_for_status()
    sec = resp.json()

    cik_str = str(sec.get("cik")).zfill(10)
    if cik_str != "0000091419":
        raise ValueError(f"Unexpected CIK: {cik_str}")

    recent = pd.DataFrame(sec["filings"]["recent"])
    # Check if older archive files exist and append if needed to cover 2021-05-25..2022-04-07
    frames = [recent]
    for fmeta in sec.get("filings", {}).get("files", []):
        furl = f"https://data.sec.gov/submissions/{fmeta['name']}"
        r2 = requests.get(furl, headers=SEC_UA, timeout=30)
        r2.raise_for_status()
        df_arch = pd.DataFrame(r2.json())
        if not df_arch.empty:
            frames.append(df_arch.dropna(axis=1, how="all"))
    all_filings = pd.concat([f.dropna(axis=1, how="all") for f in frames if not f.empty], ignore_index=True)

    mask = (
        (all_filings["filingDate"] >= EST_START_DATE)
        & (all_filings["filingDate"] <= MAX_BLINDED_DATE)
        & (all_filings["form"] == "8-K")
        & (all_filings["items"].astype(str).str.contains("2.02", na=False))
    )
    earn = all_filings.loc[
        mask,
        [
            "form",
            "filingDate",
            "acceptanceDateTime",
            "reportDate",
            "accessionNumber",
            "items",
            "primaryDocument",
        ],
    ].copy()
    earn = earn.sort_values("filingDate").reset_index(drop=True)

    acc_utc = pd.to_datetime(earn["acceptanceDateTime"], utc=True)
    acc_et = acc_utc.dt.tz_convert("America/New_York")
    earn["acceptance_et"] = acc_et.dt.strftime("%Y-%m-%d %H:%M:%S %Z")

    quarter_map = {
        "2021-06-03": "FY 2021 Q4",
        "2021-08-26": "FY 2022 Q1",
        "2021-11-23": "FY 2022 Q2",
        "2022-03-01": "FY 2022 Q3",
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
            raise ValueError(f"Non-pre-open 8-K Item 2.02 earnings release requires shift verification: {t_et}")
        reaction_dates.append(rdate)
        periods.append(quarter_map.get(fdate, "Unknown"))
        in_est.append(EST_START_DATE <= rdate <= MAX_BLINDED_DATE)

    earn["reaction_session"] = reaction_dates
    earn["fiscal_period"] = periods
    earn["in_estimation_window"] = in_est
    assert_blinded(earn["reaction_session"], "SEC EDGAR Form 8-K Item 2.02 earnings filings")

    meta_info = {
        "cik": cik_str,
        "name": sec.get("name"),
        "tickers": sec.get("tickers"),
        "exchanges": sec.get("exchanges"),
        "sic": sec.get("sic"),
        "sicDescription": sec.get("sicDescription"),
        "fiscalYearEnd": sec.get("fiscalYearEnd"),
    }
    return meta_info, earn


def pull_yahoo_sjm_file_a() -> tuple[pd.DataFrame, dict]:
    url = "https://query1.finance.yahoo.com/v8/finance/chart/SJM"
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
    assert_blinded(dates, "Yahoo Finance SJM v8 chart timestamps")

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
    if div_map:
        assert_blinded(list(div_map.keys()), "Yahoo Finance SJM dividend dates")
    if split_map:
        assert_blinded(list(split_map.keys()), "Yahoo Finance SJM split dates")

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
    df = df.sort_values("date").reset_index(drop=True)
    assert_blinded(df["date"], "Yahoo Finance SJM DataFrame")

    df["dividend"] = df["date"].map(div_map).fillna(0.0)
    df["split_factor"] = df["date"].map(split_map).fillna(1.0)
    df["ret_total"] = (df["close"] * df["split_factor"] + df["dividend"]) / df["close"].shift(1) - 1.0
    df["ret_adjclose_yf"] = df["adj_close"] / df["adj_close"].shift(1) - 1.0

    yf_info = {
        "symbol": meta.get("symbol"),
        "exchangeName": meta.get("exchangeName"),
        "longName": meta.get("longName"),
        "currency": meta.get("currency"),
        "dividends_in_file_a": dict(sorted(div_map.items())),
        "splits_in_file_a": dict(sorted(split_map.items())),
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
            if EST_START_DATE <= d_fmt <= MAX_BLINDED_DATE:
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
                if EST_START_DATE <= d_fmt <= MAX_BLINDED_DATE:
                    val_pct = float(parts[food_idx])
                    if val_pct <= -99.0:
                        raise ValueError(f"Missing sentinel {val_pct} on {d_fmt}")
                    rows.append({"date": d_fmt, "food_vw_pct": val_pct})

    df = pd.DataFrame(rows).sort_values("date").reset_index(drop=True)
    assert_blinded(df["date"], "Kenneth French 48_Industry_Portfolios_daily (Food VW)")
    df["r_food"] = df["food_vw_pct"] / 100.0
    return df


def main() -> None:
    verify_pre_filea_lock()
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    now_utc = dt.datetime.now(dt.timezone.utc)
    pull_ts_utc = now_utc.strftime("%Y-%m-%dT%H:%M:%SZ")
    pull_ts_ct = now_utc.astimezone(ZoneInfo("America/Chicago")).strftime("%Y-%m-%d %H:%M:%S %Z")

    xl_file_a = load_sessions_from_workbook(EXCEL_PATH)
    sec_meta, earn_df = pull_sec_edgar_sjm_metadata_and_8k_earnings()
    yf_df, yf_info = pull_yahoo_sjm_file_a()
    ff_df = pull_kenneth_french_factors_file_a()
    food_df = pull_kenneth_french_food_file_a()

    earn_map = dict(
        zip(
            earn_df.loc[earn_df["in_estimation_window"], "reaction_session"],
            earn_df.loc[earn_df["in_estimation_window"], "fiscal_period"],
        )
    )

    merged_prices = xl_file_a.merge(yf_df, on="date", how="outer", validate="one_to_one").sort_values("date").reset_index(drop=True)
    assert_blinded(merged_prices["date"], "Merged SJM File A prices (221 rows: 2021-05-25..2022-04-07)")
    assert len(merged_prices) == 221, f"Expected 221 price rows (1 prior close + 220 sessions), got {len(merged_prices)}"
    assert merged_prices["date"].iloc[0] == PRIOR_CLOSE_DATE and int(merged_prices["relative_day"].iloc[0]) == -251

    merged_prices["d_earn"] = merged_prices["date"].isin(earn_map.keys()).astype(int)
    merged_prices["earnings_period"] = merged_prices["date"].map(earn_map).fillna("")

    est_220 = (
        merged_prices[merged_prices["role"] == "Estimation"]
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
    assert_blinded(est_220["date"], "Merged SJM File A 220 estimation sessions")

    xl_est_dates = xl_file_a.loc[xl_file_a["role"] == "Estimation", "date"].tolist()
    assert len(est_220) == 220, f"Expected 220 estimation sessions, got {len(est_220)}"
    assert est_220["date"].tolist() == xl_est_dates, "Estimation dates do not match Sessions tab 1-for-1"
    assert est_220["date"].iloc[0] == EST_START_DATE and int(est_220["relative_day"].iloc[0]) == -250
    assert est_220["date"].iloc[-1] == MAX_BLINDED_DATE and int(est_220["relative_day"].iloc[-1]) == -31
    assert est_220["date"].duplicated().sum() == 0, "Duplicate dates found"
    assert est_220[["open", "high", "low", "close", "adj_close", "ret_total", "r_mkt", "r_food", "volume"]].isna().sum().sum() == 0, "Missing values found"
    assert (est_220["volume"] <= 0).sum() == 0, "Non-positive volume found"
    assert int(est_220["d_earn"].sum()) == 4, f"Expected 4 File A Form 8-K Item 2.02 earnings sessions, got {est_220['d_earn'].sum()}"
    expected_divs = {
        "2021-08-12": 0.99,
        "2021-11-10": 0.99,
        "2022-02-10": 0.99,
    }
    assert yf_info["dividends_in_file_a"] == expected_divs, f"Unexpected File A dividends: {yf_info['dividends_in_file_a']}"
    assert yf_info["splits_in_file_a"] == {}, f"Unexpected stock split in File A: {yf_info['splits_in_file_a']}"

    for col in ["ret_total", "r_mkt", "r_food"]:
        sd = float(est_220[col].std(ddof=1))
        assert 0.003 < sd < 0.05, f"Unit mismatch suspected in {col}: std={sd}"

    est_with_prev = merged_prices.copy()
    est_with_prev["prev_close"] = est_with_prev["close"].shift(1)
    zero_ret_rows = est_with_prev[(est_with_prev["role"] == "Estimation") & (est_with_prev["ret_total"] == 0.0)][
        ["date", "relative_day", "open", "high", "low", "prev_close", "close", "volume"]
    ]

    p_stock = DATA_DIR / "file_a_sjm_prices_may25_2021_apr07_2022.csv"
    p_ff = DATA_DIR / "file_a_ff_factors_daily_may26_2021_apr07_2022.csv"
    p_food = DATA_DIR / "file_a_ff_48ind_food_daily_may26_2021_apr07_2022.csv"
    p_est = DATA_DIR / "file_a_estimation_220_merged.csv"
    p_earn = DATA_DIR / "file_a_edgar_8k_earnings_filings.csv"
    p_meta = DATA_DIR / "file_a_pull_summary.json"

    merged_prices[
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
        "pull_timestamp_ct": pull_ts_ct,
        "pull_timestamp_utc": pull_ts_utc,
        "pre_filea_protocol_sha256": EXPECTED_PRE_FILEA_SHA256,
        "primary_day_0": "2022-05-23",
        "prior_close_date": PRIOR_CLOSE_DATE,
        "estimation_start": EST_START_DATE,
        "blinding_cutoff": MAX_BLINDED_DATE,
        "file_b_window_locked_until_freeze": "2022-04-08 to 2022-05-31 only (Day -30 to Day +5)",
        "max_date_in_saved_files": str(merged_prices["date"].max()),
        "total_price_rows_including_prior_close": int(len(merged_prices)),
        "estimation_sessions": int(len(est_220)),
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

    print("=== Case 3, Step 2 Blinded File A Data Pull & Validation Complete (SJM) ===")
    print(f"Pull Timestamp: {pull_ts_ct} ({pull_ts_utc})")
    print(f"Verified Pre-FileA Protocol SHA-256: {EXPECTED_PRE_FILEA_SHA256}")
    print(f"Strict Max Date Across All Saved Files: {merged_prices['date'].max()} (Cutoff = {MAX_BLINDED_DATE})")
    print(f"Price Rows: {len(merged_prices)} (1 prior close on {merged_prices['date'].iloc[0]} + {len(est_220)} estimation sessions {est_220['date'].iloc[0]}..{est_220['date'].iloc[-1]})")
    print(f"Dividends in File A: {yf_info['dividends_in_file_a']}")
    print(f"Splits in File A: {yf_info['splits_in_file_a']}")
    print(f"Max |ret_total - ret_adjclose_yf|: {max_ret_diff:.3e} (non-div days: {non_div_diff:.3e})")
    print(f"Unchanged-close (0.0% return) sessions in estimation window: {len(zero_ret_rows)}")


if __name__ == "__main__":
    main()
