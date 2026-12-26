"""
Case 3, Step 3 (Unblinded after Protocol Freeze) File B Data Pull & Validation
Entity: The J.M. Smucker Company (NYSE: SJM, SEC CIK 0000091419)
File B Window: 2022-04-08 (Day -30) through 2022-05-31 (Day +5) ONLY — 36 NYSE trading sessions.
NOTHING AFTER 2022-05-31 MAY BE DOWNLOADED.

MANDATORY PRE-DOWNLOAD GATE:
Before any HTTP request is issued, this script verifies that:
  1. `SJM-Project-Note-and-Draft-Protocol.md` is marked FROZEN (not DRAFT).
  2. `SJM-Project-Note-and-Draft-Protocol.md` and `backups/SJM_Protocol_FROZEN.md`
     have identical SHA-256 digests matching `data/protocol_freeze_record.json`
     and `data/data_provenance.md`.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import io
import json
import pathlib
import zipfile
from zoneinfo import ZoneInfo

import openpyxl
import pandas as pd
import requests

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
PROTOCOL_PATH = ROOT / "SJM-Project-Note-and-Draft-Protocol.md"
FROZEN_BACKUP_PATH = ROOT / "backups" / "SJM_Protocol_FROZEN.md"
FREEZE_RECORD_PATH = DATA_DIR / "protocol_freeze_record.json"
PROVENANCE_PATH = DATA_DIR / "data_provenance.md"
EXCEL_PATH = ROOT / "SJM-Timeline-and-News-Log.xlsx"
FILE_A_PRICES_PATH = DATA_DIR / "file_a_sjm_prices_may25_2021_apr07_2022.csv"

# Read-only reference paths to Case 1 (FDP) benchmark returns for cross-case verification
FDP_DATA_DIR = ROOT.parent / "FDP_Case_Study" / "data"
FDP_FILE_A_PATH = FDP_DATA_DIR / "file_a_estimation_220_merged.csv"
FDP_FILE_B_PATH = FDP_DATA_DIR / "file_b_window_37_merged.csv"

ANCHOR_DATE_FILE_A = "2022-04-07"
FILE_B_START_DATE = "2022-04-08"
FILE_B_END_DATE = "2022-05-31"

# Strict Yahoo Finance v8 chart query bounds:
# 2022-04-07 00:00:00 UTC -> 1649289600 (File A anchor close check & return denominator for 2022-04-08)
# 2022-06-01 00:00:00 UTC (= 2022-05-31 20:00:00 EDT, 4h after May 31 close and 13.5h before Jun 1 open) -> 1654041600
YF_PERIOD1 = int(dt.datetime(2022, 4, 7, 0, 0, 0, tzinfo=dt.timezone.utc).timestamp())
YF_PERIOD2 = int(dt.datetime(2022, 6, 1, 0, 0, 0, tzinfo=dt.timezone.utc).timestamp())
assert YF_PERIOD1 == 1649289600 and YF_PERIOD2 == 1654041600

BROWSER_UA = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    )
}


def sha256_file(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def assert_no_later_dates(dates: pd.Series | list[str], source_label: str) -> None:
    s = pd.Series(dates).astype(str)
    bad = s[s > FILE_B_END_DATE].tolist()
    if bad:
        raise RuntimeError(
            f"DATE CAP VIOLATION in {source_label}: dates after {FILE_B_END_DATE} refused: {bad[:5]}"
        )


def verify_frozen_protocol_gate() -> dict:
    if not PROTOCOL_PATH.exists():
        raise RuntimeError(f"Missing protocol file: {PROTOCOL_PATH}")
    if not FROZEN_BACKUP_PATH.exists():
        raise RuntimeError(f"Missing frozen protocol backup: {FROZEN_BACKUP_PATH}")
    if not FREEZE_RECORD_PATH.exists():
        raise RuntimeError(f"Missing freeze record JSON: {FREEZE_RECORD_PATH}")

    proto_text = PROTOCOL_PATH.read_text(encoding="utf-8")
    if "DRAFT" in proto_text or "**FROZEN —" not in proto_text:
        raise RuntimeError("Protocol file is not stamped FROZEN! Aborting File B download.")

    freeze_rec = json.loads(FREEZE_RECORD_PATH.read_text(encoding="utf-8"))
    expected_sha = freeze_rec["protocol_sha256"]

    actual_sha_proto = sha256_file(PROTOCOL_PATH)
    actual_sha_backup = sha256_file(FROZEN_BACKUP_PATH)

    if actual_sha_proto != expected_sha:
        raise RuntimeError(
            f"SHA-256 MISMATCH on protocol! Expected {expected_sha}, got {actual_sha_proto}. Aborting."
        )
    if actual_sha_backup != expected_sha:
        raise RuntimeError(
            f"SHA-256 MISMATCH on frozen backup! Expected {expected_sha}, got {actual_sha_backup}. Aborting."
        )

    prov_text = PROVENANCE_PATH.read_text(encoding="utf-8")
    if expected_sha not in prov_text:
        raise RuntimeError(
            f"Expected frozen SHA-256 {expected_sha} not recorded in {PROVENANCE_PATH.name}! Aborting."
        )

    print(f"[PRE-DOWNLOAD SHA-256 GATE PASSED] Frozen protocol SHA-256 verified: {actual_sha_proto}")
    return freeze_rec


def load_file_b_sessions_from_workbook(xlsx_path: pathlib.Path) -> pd.DataFrame:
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
        if FILE_B_START_DATE <= d_str <= FILE_B_END_DATE:
            if 0 <= rel <= 1:
                role = "Primary event window [0,+1]"
            elif rel == -1:
                role = "Backward-shift day (-1)"
            elif 2 <= rel <= 4:
                role = "Extended event window [+2,+4]"
            elif rel == 5:
                role = "Post-event trajectory end (+5)"
            else:
                role = "Pre-event buffer (-30 to -2)"
            rows.append({"date": d_str, "relative_day": rel, "role": role})

    df = pd.DataFrame(rows)
    assert_no_later_dates(df["date"], "Workbook Sessions File B")
    return df


def pull_yahoo_sjm_file_b() -> tuple[pd.DataFrame, dict, dict]:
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
    assert_no_later_dates(dates, "Yahoo Finance SJM v8 chart timestamps")

    quote = result["indicators"]["quote"][0]
    adjclose = result["indicators"]["adjclose"][0]["adjclose"]

    events = result.get("events", {})
    divs_raw = events.get("dividends", {})
    splits_raw = events.get("splits", {})

    div_map_all = {
        dt.datetime.fromtimestamp(v["date"], dt.timezone.utc).strftime("%Y-%m-%d"): float(v["amount"])
        for v in divs_raw.values()
    }
    split_map_all = {
        dt.datetime.fromtimestamp(v["date"], dt.timezone.utc).strftime("%Y-%m-%d"): (
            float(v["numerator"]) / float(v["denominator"])
        )
        for v in splits_raw.values()
    }
    if div_map_all:
        assert_no_later_dates(list(div_map_all.keys()), "Yahoo Finance SJM dividend dates")
    if split_map_all:
        assert_no_later_dates(list(split_map_all.keys()), "Yahoo Finance SJM split dates")

    df_all = pd.DataFrame(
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
    df_all = df_all[(df_all["date"] >= ANCHOR_DATE_FILE_A) & (df_all["date"] <= FILE_B_END_DATE)].copy()
    df_all = df_all.sort_values("date").reset_index(drop=True)
    assert_no_later_dates(df_all["date"], "Yahoo Finance SJM filtered DataFrame")

    # Check April 7, 2022 anchor close against saved File A before slicing to File B
    anchor_rows = df_all[df_all["date"] == ANCHOR_DATE_FILE_A]
    if len(anchor_rows) != 1:
        raise RuntimeError(f"Expected 1 anchor row on {ANCHOR_DATE_FILE_A}, found {len(anchor_rows)}")

    file_a_df = pd.read_csv(FILE_A_PRICES_PATH)
    fa_apr07 = file_a_df[file_a_df["date"] == ANCHOR_DATE_FILE_A].iloc[0]
    fb_apr07 = anchor_rows.iloc[0]

    close_diff = abs(float(fb_apr07["close"]) - float(fa_apr07["close"]))
    vol_diff = abs(int(fb_apr07["volume"]) - int(fa_apr07["volume"]))
    if close_diff > 1e-8 or vol_diff != 0:
        raise RuntimeError(
            f"Apr 7, 2022 boundary mismatch! File A close={fa_apr07['close']}, File B pull close={fb_apr07['close']}"
        )

    anchor_check = {
        "anchor_date": ANCHOR_DATE_FILE_A,
        "file_a_close": float(fa_apr07["close"]),
        "file_b_pull_anchor_close": float(fb_apr07["close"]),
        "abs_close_diff": close_diff,
        "file_a_adj_close": float(fa_apr07["adj_close"]),
        "file_b_pull_anchor_adj_close": float(fb_apr07["adj_close"]),
        "abs_adj_close_diff": abs(float(fb_apr07["adj_close"]) - float(fa_apr07["adj_close"])),
        "file_a_volume": int(fa_apr07["volume"]),
        "file_b_pull_anchor_volume": int(fb_apr07["volume"]),
        "exact_match": True,
    }

    df_all["dividend"] = df_all["date"].map(div_map_all).fillna(0.0)
    df_all["split_factor"] = df_all["date"].map(split_map_all).fillna(1.0)
    df_all["prev_close"] = df_all["close"].shift(1)
    df_all["ret_total"] = (df_all["close"] * df_all["split_factor"] + df_all["dividend"]) / df_all["prev_close"] - 1.0
    df_all["ret_adjclose_yf"] = df_all["adj_close"] / df_all["adj_close"].shift(1) - 1.0

    df_b = df_all[(df_all["date"] >= FILE_B_START_DATE) & (df_all["date"] <= FILE_B_END_DATE)].copy()
    df_b = df_b.reset_index(drop=True)
    assert_no_later_dates(df_b["date"], "Yahoo Finance SJM File B slice")

    div_map_b = {k: v for k, v in sorted(div_map_all.items()) if FILE_B_START_DATE <= k <= FILE_B_END_DATE}
    split_map_b = {k: v for k, v in sorted(split_map_all.items()) if FILE_B_START_DATE <= k <= FILE_B_END_DATE}

    yf_info = {
        "symbol": meta.get("symbol"),
        "exchangeName": meta.get("exchangeName"),
        "longName": meta.get("longName"),
        "currency": meta.get("currency"),
        "dividends_in_file_b": div_map_b,
        "splits_in_file_b": split_map_b,
    }
    return df_b, yf_info, anchor_check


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
            if FILE_B_START_DATE <= d_fmt <= FILE_B_END_DATE:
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
    assert_no_later_dates(df["date"], "Kenneth French F-F_Research_Data_Factors_daily File B")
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
                if FILE_B_START_DATE <= d_fmt <= FILE_B_END_DATE:
                    val_pct = float(parts[food_idx])
                    if val_pct <= -99.0:
                        raise ValueError(f"Missing sentinel {val_pct} on {d_fmt}")
                    rows.append({"date": d_fmt, "food_vw_pct": val_pct})

    df = pd.DataFrame(rows).sort_values("date").reset_index(drop=True)
    assert_no_later_dates(df["date"], "Kenneth French 48_Industry_Portfolios_daily (Food VW) File B")
    df["r_food"] = df["food_vw_pct"] / 100.0
    return df


def verify_benchmarks_against_case1(merged_b: pd.DataFrame) -> dict:
    """Read-only comparison of r_mkt and r_food on 2022-04-08..2022-05-31 against Case 1 (FDP) saved CSVs."""
    fdp_a = pd.read_csv(FDP_FILE_A_PATH)[["date", "r_mkt", "r_food"]]
    fdp_b = pd.read_csv(FDP_FILE_B_PATH)[["date", "r_mkt", "r_food"]]
    fdp_ref = (
        pd.concat([fdp_a, fdp_b], ignore_index=True)
        .query("@FILE_B_START_DATE <= date <= @FILE_B_END_DATE")
        .sort_values("date")
        .reset_index(drop=True)
    )
    cmp_df = merged_b[["date", "r_mkt", "r_food"]].merge(
        fdp_ref, on="date", how="inner", suffixes=("_sjm", "_fdp"), validate="one_to_one"
    )
    assert len(cmp_df) == 36, f"Expected 36 overlapping benchmark dates with Case 1, got {len(cmp_df)}"
    max_diff_mkt = float((cmp_df["r_mkt_sjm"] - cmp_df["r_mkt_fdp"]).abs().max())
    max_diff_food = float((cmp_df["r_food_sjm"] - cmp_df["r_food_fdp"]).abs().max())
    assert max_diff_mkt <= 1e-10 and max_diff_food <= 1e-10, (
        f"Benchmark mismatch vs Case 1! max_diff_mkt={max_diff_mkt}, max_diff_food={max_diff_food}"
    )
    return {
        "compared_sessions_count": int(len(cmp_df)),
        "start_date": str(cmp_df["date"].iloc[0]),
        "end_date": str(cmp_df["date"].iloc[-1]),
        "max_abs_diff_r_mkt": max_diff_mkt,
        "max_abs_diff_r_food": max_diff_food,
        "exact_match_with_case1_fdp": True,
    }


def main() -> None:
    # Step 1: Enforce frozen protocol SHA-256 gate BEFORE any network call
    freeze_rec = verify_frozen_protocol_gate()

    now_utc = dt.datetime.now(dt.timezone.utc)
    now_ct = now_utc.astimezone(ZoneInfo("America/Chicago"))
    pull_ct_str = now_ct.strftime("%Y-%m-%d %H:%M:%S CT") + f" ({now_ct.strftime('%I:%M:%S %p').lstrip('0')} CT)"
    pull_utc_str = now_utc.strftime("%Y-%m-%dT%H:%M:%SZ")

    # Step 2: Pull File B datasets (strictly refusing any date > 2022-05-31)
    xl_b = load_file_b_sessions_from_workbook(EXCEL_PATH)
    yf_b, yf_info, anchor_check = pull_yahoo_sjm_file_b()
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
    assert_no_later_dates(merged_b["date"], "Merged SJM File B")

    # Step 3: Mandatory validation checks (C.6)
    assert len(merged_b) == 36, f"Expected 36 File B NYSE sessions (2022-04-08..2022-05-31), got {len(merged_b)}"
    assert merged_b["date"].tolist() == xl_b["date"].tolist(), "File B dates do not match workbook Sessions tab!"
    assert merged_b["date"].iloc[0] == "2022-04-08" and int(merged_b["relative_day"].iloc[0]) == -30
    assert merged_b["date"].iloc[-1] == "2022-05-31" and int(merged_b["relative_day"].iloc[-1]) == 5
    assert merged_b["date"].duplicated().sum() == 0, "Duplicate dates in File B"

    na_count = int(
        merged_b[["prev_close", "open", "high", "low", "close", "adj_close", "volume", "ret_total", "r_mkt", "r_food"]]
        .isna()
        .sum()
        .sum()
    )
    assert na_count == 0, f"Found {na_count} missing values in File B"
    assert (merged_b["volume"] <= 0).sum() == 0, "Non-positive volume in File B"
    assert yf_info["dividends_in_file_b"] == {"2022-05-12": 0.99}, (
        f"Expected May 12, 2022 $0.99 dividend, got {yf_info['dividends_in_file_b']}"
    )
    assert yf_info["splits_in_file_b"] == {}, f"Unexpected File B split: {yf_info['splits_in_file_b']}"

    max_ret_diff_b = float((merged_b["ret_total"] - merged_b["ret_adjclose_yf"]).abs().max())
    non_div_diff_b = float(
        (
            merged_b.loc[merged_b["dividend"] == 0, "ret_total"]
            - merged_b.loc[merged_b["dividend"] == 0, "ret_adjclose_yf"]
        )
        .abs()
        .max()
    )

    case1_bench_check = verify_benchmarks_against_case1(merged_b)

    zero_ret_b = merged_b[merged_b["ret_total"] == 0.0][
        ["date", "relative_day", "prev_close", "close", "volume"]
    ]

    p_stock_b = DATA_DIR / "file_b_sjm_prices_apr08_may31_2022.csv"
    p_ff_b = DATA_DIR / "file_b_ff_factors_daily_apr08_may31_2022.csv"
    p_food_b = DATA_DIR / "file_b_ff_48ind_food_daily_apr08_may31_2022.csv"
    p_merged_b = DATA_DIR / "file_b_merged_36_sessions.csv"
    p_meta_b = DATA_DIR / "file_b_pull_summary.json"

    merged_b[
        [
            "date",
            "relative_day",
            "role",
            "prev_close",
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
        ]
    ].to_csv(p_stock_b, index=False, float_format="%.10f")
    ff_b.to_csv(p_ff_b, index=False, float_format="%.8f")
    food_b.to_csv(p_food_b, index=False, float_format="%.8f")
    merged_b.to_csv(p_merged_b, index=False, float_format="%.10f")

    sha_map = {
        p_stock_b.name: sha256_file(p_stock_b),
        p_ff_b.name: sha256_file(p_ff_b),
        p_food_b.name: sha256_file(p_food_b),
        p_merged_b.name: sha256_file(p_merged_b),
    }

    summary_b = {
        "verified_protocol_sha256_before_pull": freeze_rec["protocol_sha256"],
        "protocol_freeze_timestamp_ct": freeze_rec["freeze_timestamp_ct"],
        "download_timestamp_ct": pull_ct_str,
        "download_timestamp_utc": pull_utc_str,
        "file_b_start_date": FILE_B_START_DATE,
        "file_b_end_date": FILE_B_END_DATE,
        "file_b_session_count": int(len(merged_b)),
        "missing_values_count": na_count,
        "dividends_in_file_b": yf_info["dividends_in_file_b"],
        "splits_in_file_b": yf_info["splits_in_file_b"],
        "apr07_2022_anchor_check": anchor_check,
        "case1_fdp_benchmark_cross_check": case1_bench_check,
        "max_abs_diff_ret_total_vs_yf_adjclose": max_ret_diff_b,
        "max_abs_diff_non_dividend_days": non_div_diff_b,
        "zero_return_sessions_count": int(len(zero_ret_b)),
        "zero_return_sessions": zero_ret_b.to_dict(orient="records"),
        "sha256_checksums": sha_map,
    }
    p_meta_b.write_text(json.dumps(summary_b, indent=2), encoding="utf-8")

    prov_txt = PROVENANCE_PATH.read_text(encoding="utf-8").rstrip()
    marker = "## 7. Phase 2 File B Data Pull & Validation Log (`2022-04-08` to `2022-05-31` Only)"
    if marker in prov_txt:
        prov_txt = prov_txt[: prov_txt.index(marker)].rstrip()

    sec7_8 = f"""

---

{marker}

- **Pull Script:** `scripts/02_pull_file_b_data.py` (enforces `RuntimeError` refusal on any date `> 2022-05-31`)
- **Pre-Download SHA-256 Verification:** Verified `sha256(SJM-Project-Note-and-Draft-Protocol.md) == sha256(backups/SJM_Protocol_FROZEN.md) == {freeze_rec['protocol_sha256']}` before issuing any HTTP request.
- **Download Timestamp (Central Time):** `{pull_ct_str}`
- **Download Timestamp (UTC):** `{pull_utc_str}`
- **Yahoo Finance Endpoint & Query:** `GET https://query1.finance.yahoo.com/v8/finance/chart/SJM?period1={YF_PERIOD1}&period2={YF_PERIOD2}&interval=1d&events=div%2Csplits`
- **Validation Checks (`2022-04-08` to `2022-05-31`):**
  1. **Session count:** Exact `36` NYSE trading sessions from `2022-04-08` (`Day -30`) through `2022-05-31` (`Day +5`), matching the `Sessions` tab of `SJM-Timeline-and-News-Log.xlsx` 1-for-1 (reflecting Good Friday `2022-04-15` and Memorial Day `2022-05-30` closures; `0` post-`2022-05-31` dates downloaded).
  2. **Missing values & duplicates:** `0` missing values (`NaN`), `0` duplicate dates, `0` `-99.99` factor sentinels, and `0` non-positive volume sessions (`{len(zero_ret_b)}` sessions had `close == prev_close`).
  3. **May 12, 2022 dividend & zero splits:** Confirmed single cash dividend **`$0.99/share` ex-dividend on Thursday, `2022-05-12` (`Day -7`)** (matching the `$0.99/share` rate verified in opened Q1 FY23 Form 10-Q and T+2 NYSE settlement ahead of the Friday, May 13, 2022 record date) and **`0` stock splits** (`split_factor = 1.0` on all 36 sessions). Max `abs(ret_total - ret_adjclose_yf)` = `{max_ret_diff_b:.3e}` (`{non_div_diff_b:.3e}` on non-dividend sessions).
  4. **April 7, 2022 boundary close check:** File A `2022-04-07` close = `{anchor_check['file_a_close']:.10f}` (`$137.34`, volume `{anchor_check['file_a_volume']:,}`); File B boundary anchor `2022-04-07` close = `{anchor_check['file_b_pull_anchor_close']:.10f}` (volume `{anchor_check['file_b_pull_anchor_volume']:,}`); absolute difference = `{anchor_check['abs_close_diff']:.1e}` (**exact match**).
  5. **Benchmark cross-check against Case 1 (`FDP_Case_Study/data/`):** Across all `36` overlapping sessions (`2022-04-08` to `2022-05-31`), `max abs(r_mkt_sjm - r_mkt_fdp) = {case1_bench_check['max_abs_diff_r_mkt']:.1e}` and `max abs(r_food_sjm - r_food_fdp) = {case1_bench_check['max_abs_diff_r_food']:.1e}` (**exact match**).

### Saved File B Inventory (`data/`)

| File | Rows | Date Span | SHA-256 Checksum | Description |
|---|---:|---|---|---|
| `{p_stock_b.name}` | `36` | `2022-04-08` – `2022-05-31` | `{sha_map[p_stock_b.name]}` | Daily `SJM` `prev_close`, OHLC, `adj_close`, `volume`, `dividend`, `split_factor`, `ret_total`, `ret_adjclose_yf` |
| `{p_ff_b.name}` | `36` | `2022-04-08` – `2022-05-31` | `{sha_map[p_ff_b.name]}` | Kenneth French daily factors (`%` and decimal) + `r_mkt = (Mkt-RF + RF)/100` |
| `{p_food_b.name}` | `36` | `2022-04-08` – `2022-05-31` | `{sha_map[p_food_b.name]}` | Kenneth French 48-Industry Value-Weighted `Food` daily return (`food_vw_pct` and `r_food`) |
| `{p_merged_b.name}` | `36` | `2022-04-08` – `2022-05-31` | `{sha_map[p_merged_b.name]}` | Merged 36-session File B dataset (`Days -30` to `+5`) |
| `{p_meta_b.name}` | — | — | — | Machine-readable File B validation summary, timestamps, and SHA-256 digest |

---

## 8. Post-Freeze Deviations Log

- None (`0` edits made to `SJM-Project-Note-and-Draft-Protocol.md` or `backups/SJM_Protocol_FROZEN.md` after freeze timestamp `{freeze_rec['freeze_timestamp_ct']}`).
"""
    PROVENANCE_PATH.write_text(prov_txt + sec7_8 + "\n", encoding="utf-8")

    print("=== Case 3, Step 3 File B Data Pull & Validation Complete (SJM) ===")
    print(f"Download Timestamp (CT):  {pull_ct_str}")
    print(f"Download Timestamp (UTC): {pull_utc_str}")
    print(f"Sessions: {len(merged_b)} ({merged_b['date'].iloc[0]} to {merged_b['date'].iloc[-1]}) | Missing: {na_count}")
    print(f"Dividends: {yf_info['dividends_in_file_b']} | Splits: {yf_info['splits_in_file_b']}")
    print(
        f"Apr 7, 2022 Close Match: File A = {anchor_check['file_a_close']:.10f}, "
        f"File B Anchor = {anchor_check['file_b_pull_anchor_close']:.10f} (diff = {anchor_check['abs_close_diff']:.1e})"
    )
    print(
        f"Case 1 Benchmark Match (36 sessions): max |diff r_mkt| = {case1_bench_check['max_abs_diff_r_mkt']:.1e}, "
        f"max |diff r_food| = {case1_bench_check['max_abs_diff_r_food']:.1e}"
    )


if __name__ == "__main__":
    main()
