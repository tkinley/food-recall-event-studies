# Phase 1 (Blinded) File A Data Provenance & Validation Log — Dole plc (`NYSE: DOLE`)

- **Author:** Kinley Tenzin
- **Case:** Case 2 — Dole plc (`NYSE: DOLE`, SEC CIK `0001857475`) and its February 2024 Rizo-Lopez Foods *Listeria*-related salad-kit recall
- **Pull Script:** `scripts/00_pull_file_a_data.py`
- **UTC Download Timestamp:** `2026-12-26T01:59:48Z` (saved in `data/file_a_pull_summary.json`)
- **Primary `Day 0` & Blinding Boundary:**
  - **Primary `Day 0 = Friday, 2024-02-09`** (`CAR[0,+1]` = `2024-02-09` and `2024-02-12`), following Dole Fresh Vegetables' Business Wire release (`20240208760695`) on **Thursday, `2024-02-08` at `8:16 PM ET`** (after the 4:00 PM ET NYSE close; confirmed on a saved Nasdaq copy, `"Dole recall press release - Nasdaq copy.pdf"`, page 1, captured `2026-12-25 8:10 PM CT`). Because the directly opened `dole.com/press` copy carries date `February 8, 2024` with no posting time, a 1-session **backward** shift to `Day 0 = 2024-02-08` (`2024-02-08` and `2024-02-09`) is pre-specified.
  - **File A ONLY (`2023-01-12` through `2023-12-26`):** Bounded at the HTTP query level (`period1 = 1673481600`, `period2 = 1703635200` = `2023-12-26 19:00:00 EST`) so zero post-`2023-12-26` observations are requested, inspected, or saved. `max(File A date) = 2023-12-26`, which is **11 NYSE sessions strictly before** `t_incident = 2024-01-11` (`Day -20`) and **31 sessions before** primary `Day 0 = 2024-02-09` (`Day -31`). **File B starts `2023-12-27` (`Day -30`).**

---

## 1. Corporate Identity, Subsidiary Ownership, and Reporting Regime (`CIK 0001857475`)

All entries below were verified by directly opening SEC EDGAR `CIK0001857475.json`, FY 2023 Form 20-F (`2024-03-28`), and Form 6-K filings:

| Attribute | Value from Opened SEC EDGAR Filings | Opened Primary Source |
|---|---|---|
| SEC CIK | `0001857475` | `data.sec.gov/submissions/CIK0001857475.json` |
| Legal Name | `Dole plc` (incorporated in Ireland; headquarters in Dublin) | FY 2023 Form 20-F (`0001857475-24-000021`) |
| Exchange & Ticker | New York Stock Exchange (`NYSE` / Yahoo `NYQ`), `DOLE` (Ordinary Shares, `$0.01` par value) | FY 2023 Form 20-F |
| SIC Code | `0100` — *Agricultural Production-Crops* | `CIK0001857475.json` |
| SEC Filer Regime | **Foreign Private Issuer (FPI):** files annual **Form 20-F** and current reports on **Form 6-K** (not 10-K/10-Q/8-K). Exempt from Section 16 insider reporting (**Form 3/4/5**) in 2023–2024 under Rule 3a12-3(b) (`0` Form 3/4/5 filings in 2023–2024 on opened EDGAR submission list). | FY 2023 Form 20-F & `CIK0001857475.json` |
| Recalling Subsidiary Ownership | **Dole Fresh Vegetables, Inc.** remained **100% wholly owned** by Dole plc throughout February 2024. The Jan 30, 2023 agreement to sell Fresh Vegetables to Fresh Express (Chiquita) was mutually terminated on March 27–28, 2024 following DOJ antitrust opposition. | FY 2023 Form 20-F & `2024-03-28` Form 6-K (`0001857475-24-000019`) |

---

## 2. Data Sources and Verification Limits

1. **Yahoo Finance v8 Chart JSON API (Sole Equity Price, Dividend, Split, and Volume Feed):**
   - **Exact Endpoint & Query:** `GET https://query1.finance.yahoo.com/v8/finance/chart/DOLE?period1=1673481600&period2=1703635200&interval=1d&events=div%2Csplits`
   - **Single-Vendor Limitation:** Yahoo Finance is the sole daily price and volume source in this local workflow (Google Finance provides no historical dividend-adjusted CSV endpoint; Stooq's CSV endpoint returned a client-side proof-of-work challenge that was not bypassed; institutional WRDS/CRSP and Bloomberg terminals were not available). Identity (`CIK 0001857475`), split count (`0`), and all four 2023 `$0.08/share` dividends were cross-checked against opened SEC Form 6-K filings.
2. **Kenneth French Data Library (Benchmarks):**
   - `F-F_Research_Data_Factors_daily_CSV.zip` (`r_mkt = (Mkt-RF + RF) / 100`) and `48_Industry_Portfolios_daily_CSV.zip` (`Average Value Weighted Returns -- Daily` table, `r_food = Food / 100`), both opened directly (`HTTP 200`) and truncated in memory to `2023-01-12 <= date <= 2023-12-26`.
3. **News & Disclosure Verification Scope (Opened vs. Unopened Sources):**
   - **Directly opened (`HTTP 200` / local saved capture):** Saved Nasdaq copy `"Dole recall press release - Nasdaq copy.pdf"` (`page 1` only, captured `2026-12-25 8:10 PM CT`, confirming `"Published: Feb 8, 2024 8:16pm EST"` and Business Wire link `20240208760695`; page 1 shows no stock price), SEC EDGAR (`CIK 0001857475` and peer `CIK 0001047340`), Rizo-Lopez Feb 5 PR Newswire release (`20:56 ET`), FDA individual recall notices (Jan 11 Rizo-Lopez, Feb 6 Rizo-Lopez, Feb 9 Dole), FDA outbreak page and master Rizo-Lopez downstream recall table (**17 others plus Dole**), `dole.com/press` Feb 8 recall page and `sitemap.xml`, CFIA Feb 9 recall page, *Food Safety News* (Feb 9, `5:35 PM ET`), *Boston 25 News* (Feb 13, `7:20 AM ET`), and LSEG / FTSE Russell 2023 Reconstitution schedule (`2023-06-23`).
   - **Not opened directly from this environment:** `businesswire.com/news/home/20240208760695/en/...` returned `HTTP 403` (MarketScreener copy and pages 2–5 of the saved Nasdaq PDF were not opened during blinded Phase 1); `cdc.gov` outbreak page returned `HTTP 403`; `commissaries.com` redirect resolved to a paginated newsroom listing rather than the individual Feb 12 DeCA notice; `msci.com` May 2023 review page was read via search summary only; subscription archives (Factiva, LexisNexis, Bloomberg) and social media feeds were not checked.

---

## 3. Dividend, Split, Calendar, and Return Verification (`File A`)

### 3.1 Cash Dividends & Stock Splits (`2023-01-12` to `2023-12-26`)

Every cash dividend in Yahoo Finance `DOLE` matches Dole plc's opened SEC Form 6-K earnings releases 1-for-1 under NYSE T+2 settlement (relative days indexed to `Day 0 = 2024-02-09`):

| SEC Form 6-K Filing Date & Accession | Fiscal Period | Dividend / Share | SEC Record Date | SEC Payable Date | Implied NYSE T+2 Ex-Date | Yahoo `DOLE` Ex-Date & Amount | Window Role |
|---|---|---:|---|---|---|---|---|
| `2023-03-07` (`0001857475-23-000007`) | Q4 2022 | `$0.08` | Fri `2023-03-31` | `2023-04-21` | Thu `2023-03-30` | `2023-03-30`: `$0.08` | Estimation (`Day -217`) |
| `2023-05-18` (`0001628280-23-018827`) | Q1 2023 | `$0.08` | Fri `2023-06-16` | `2023-07-06` | Thu `2023-06-15` | `2023-06-15`: `$0.08` | Estimation (`Day -164`) |
| `2023-08-17` (`0001857475-23-000026`) | Q2 2023 | `$0.08` | Thu `2023-09-14` | `2023-10-05` | Wed `2023-09-13` | `2023-09-13`: `$0.08` | Estimation (`Day -103`) |
| `2023-11-16` (`0001857475-23-000035`) | Q3 2023 | `$0.08` | Thu `2023-12-14` | `2024-01-04` | Wed `2023-12-13` | `2023-12-13`: `$0.08` | Estimation (`Day -39`) |

- **Stock Splits:** `0` stock splits in `2023-01-12` to `2023-12-26` (`split_factor = 1.0` on all `240` rows).

### 3.2 CRSP Simple Total Return vs. Yahoo `Adj Close` Ratio

- **Primary Outcome (`ret_total`):** `R_{DOLE,t} = (Close_t * split_factor_t + Dividend_t) / Close_{t-1} - 1`.
- **Reconciliation (from `data/file_a_pull_summary.json`):** Across all `216` non-dividend estimation sessions, `max abs(ret_total - ret_adjclose_yf) = 3.270e-07`. Across the `4` ex-dividend dates, the maximum difference is `2.822e-04` (`2.82 bps`), reflecting Yahoo's `Close_t / (Close_{t-1} - Div_t) - 1` denominator convention.

### 3.3 Calendar, Zero-Return Audit, and Unit Verification

- **Calendar Alignment:** Exact `220` NYSE estimation sessions from `2023-02-10` (`Day -250`) to `2023-12-26` (`Day -31`), matching the `Sessions` tab in `DOLE-Timeline-and-News-Log.xlsx` 1-for-1 (`0` duplicates, `0` `NaN` values, `0` `-99.99` sentinels).
- **Zero-Return Audit:** Seven estimation sessions (`2023-03-20` [`Day -225`], `2023-05-03` [`Day -194`], `2023-05-10` [`Day -189`], `2023-06-02` [`Day -173`], `2023-07-07` [`Day -150`], `2023-08-04` [`Day -130`], `2023-10-18` [`Day -78`]) have `ret_total == 0.0`; each is an active NYSE trading day (`229,200` to `669,400` shares traded) where `close == prev_close`.

---

## 4. File A Quarterly Earnings Sessions (`D_earn = 1`) via Opened SEC Form 6-K Filings

| Fiscal Period | Form | Filing Date | EDGAR Acceptance (UTC) | EDGAR Acceptance (Eastern) | First Tradable Session | In 220-Day Estimation Window? |
|---|---|---|---|---|---|---|
| **Q4 / FY 2022** | `6-K` | `2023-03-07` | `2023-03-07T11:04:55.000Z` | `2023-03-07 06:04:55 EST` (pre-open) | **`2023-03-07` (`Day -234`)** | **Yes (`D_earn = 1`)** |
| **Q1 2023** | `6-K` | `2023-05-18` | `2023-05-18T10:02:10.000Z` | `2023-05-18 06:02:10 EDT` (pre-open) | **`2023-05-18` (`Day -183`)** | **Yes (`D_earn = 1`)** |
| **Q2 2023** | `6-K` | `2023-08-17` | `2023-08-17T10:01:47.000Z` | `2023-08-17 06:01:47 EDT` (pre-open) | **`2023-08-17` (`Day -121`)** | **Yes (`D_earn = 1`)** |
| **Q3 2023** | `6-K` | `2023-11-16` | `2023-11-16T11:02:15.000Z` | `2023-11-16 06:02:15 EST` (pre-open) | **`2023-11-16` (`Day -57`)** | **Yes (`D_earn = 1`)** |

---

## 5. Saved File A Inventory (`data/`)

| File | Rows | Date Span | SHA-256 Checksum | Description |
|---|---:|---|---|---|
| `file_a_dole_prices_jan12_dec26_2023.csv` | `240` | `2023-01-12` – `2023-12-26` | `44f02bdf36a9cf72923a8da2bd21f04a5d47238a7985bc1e9557515d7f7a7336` | Daily `DOLE` OHLC, `adj_close`, `volume`, `dividend`, `split_factor`, `ret_total`, `ret_adjclose_yf`, `d_earn`, `earnings_period` |
| `file_a_ff_factors_daily_jan12_dec26_2023.csv` | `240` | `2023-01-12` – `2023-12-26` | `8fa5c722e8307cce0e3f4b0328dbefbccadb177dc9dca2c931c7e944bfa2ca66` | Kenneth French daily factors (`%` and decimal) + `r_mkt = (Mkt-RF + RF)/100` |
| `file_a_ff_48ind_food_daily_jan12_dec26_2023.csv` | `240` | `2023-01-12` – `2023-12-26` | `28d9f790ce751c49ee7dce7a71ed8699d5110d3c59750c994f951066cd920384` | Kenneth French 48-Industry Value-Weighted `Food` daily return (`food_vw_pct` and `r_food`) |
| `file_a_estimation_220_merged.csv` | `220` | `2023-02-10` – `2023-12-26` | `a8bedfdd1b2a9287ea7ebd763ef1582dff6457bc5547a997ec4aee8f8ef2fd89` | Merged 220-session estimation dataset (`Days -250` to `-31`) |
| `file_a_edgar_6k_earnings_filings.csv` | `4` | `2023-03-07` – `2023-11-16` | `1969ed33c5ad3d06b1c7cf8ab749520909c73f8ea1c47c155f7df61e8c45ae08` | SEC EDGAR Form 6-K earnings timestamps and session mapping |
| `file_a_pull_summary.json` | — | — | — | Machine-readable File A audit summary and SHA-256 digest |

---

## 6. Protocol Freeze Record (Executed Prior to Any File B Download)

- **Freeze Status:** `FROZEN` (no subsequent edits permitted to `DOLE-Project-Note-and-Draft-Protocol.md`; any post-freeze change is logged in a separate **Deviations** list with a reason)
- **Freeze Timestamp (Central Time):** `2026-12-25 20:36:18 CT (8:36:18 PM CT)`
- **Freeze Timestamp (UTC):** `2026-12-26T02:36:18Z`
- **Frozen Protocol File:** `DOLE-Project-Note-and-Draft-Protocol.md` (`24,402` bytes)
- **Frozen Backup Copy:** `backups/DOLE_Protocol_FROZEN.md` (`24,402` bytes)
- **Frozen Protocol SHA-256:** `38eb78ae63d9597ebf5d053e551c8c6ca4282c12e63e1d575fee1765769b354e`

---

## 7. Phase 2 File B Data Pull & Validation Log (`2023-12-27` to `2024-02-29`)

- **Pull Script:** `scripts/02_pull_file_b_data.py`
- **Pre-Download SHA-256 Verification:** Verified `sha256(DOLE-Project-Note-and-Draft-Protocol.md) == sha256(backups/DOLE_Protocol_FROZEN.md) == 38eb78ae63d9597ebf5d053e551c8c6ca4282c12e63e1d575fee1765769b354e` before issuing any HTTP request.
- **Download Timestamp (Central Time):** `2026-12-25 20:40:30 CT (8:40:30 PM CT)`
- **Download Timestamp (UTC):** `2026-12-26T02:40:30Z`
- **Yahoo Finance Endpoint & Query:** `GET https://query1.finance.yahoo.com/v8/finance/chart/DOLE?period1=1703548800&period2=1709251200&interval=1d&events=div%2Csplits`
- **Validation Checks:**
  1. **Session count:** Exact `44` NYSE trading sessions from `2023-12-27` (`Day -30`) through `2024-02-29` (`Day +13`), matching the `Sessions` tab of `DOLE-Timeline-and-News-Log.xlsx` 1-for-1 (reflecting New Year's Day `2024-01-01`, MLK Day `2024-01-15`, Presidents' Day `2024-02-19`, and leap-year session `2024-02-29`).
  2. **Missing values & duplicates:** `0` missing values (`NaN`), `0` duplicate dates, `0` `-99.99` factor sentinels, and `0` non-positive volume sessions (`4` active sessions had `close == prev_close`, giving `ret_total == 0.0`).
  3. **Cash dividends & splits in File B (`2023-12-27` to `2024-02-29`):** `0` ex-dividend dates (`$0.00` across all 44 sessions, consistent with Q3 2023 ex-date `2023-12-13` and Q4 2023 declaration on `2024-02-29` with March 2024 record/ex-date) and `0` stock splits (`split_factor = 1.0` on all 44 sessions). Maximum difference `abs(ret_total - ret_adjclose_yf)` across all 44 sessions = `2.424e-07`.
  4. **December 26, 2023 boundary close check:** File A `2023-12-26` close = `12.3199996948` (`$12.32`, volume `328,100`); File B boundary anchor `2023-12-26` close = `12.3199996948` (volume `328,100`); absolute difference = `2.4e-11` (**exact match**).

### Saved File B Inventory (`data/`)

| File | Rows | Date Span | SHA-256 Checksum | Description |
|---|---:|---|---|---|
| `file_b_dole_prices_dec27_2023_feb29_2024.csv` | `44` | `2023-12-27` – `2024-02-29` | `cacf07c21a988051458eb741b642e66874011a4af4889e61caebbd6ca45c7cd8` | Daily `DOLE` `prev_close`, OHLC, `adj_close`, `volume`, `dividend`, `split_factor`, `ret_total`, `ret_adjclose_yf` |
| `file_b_ff_factors_daily_dec27_2023_feb29_2024.csv` | `44` | `2023-12-27` – `2024-02-29` | `77708455b95359eb5b96e0685080a8ed15c98cf08a178f7af2ba5bf5d5bbbe1d` | Kenneth French daily factors (`%` and decimal) + `r_mkt = (Mkt-RF + RF)/100` |
| `file_b_ff_48ind_food_daily_dec27_2023_feb29_2024.csv` | `44` | `2023-12-27` – `2024-02-29` | `8e452b1a4d0125642368b780fc7ff3102e672444a76e686275a89ac0586ae69c` | Kenneth French 48-Industry Value-Weighted `Food` daily return (`food_vw_pct` and `r_food`) |
| `file_b_merged_44_sessions.csv` | `44` | `2023-12-27` – `2024-02-29` | `cb5e6084b66b0cf1a383f3f1202ef6ccb2ff4919a54ef23ae99309af17cca1ef` | Merged 44-session File B dataset (`Days -30` to `+13`) |
| `file_b_pull_summary.json` | — | — | — | Machine-readable File B validation summary, timestamps, and SHA-256 digest |

---

## 8. Deviations

The frozen protocol file (`DOLE-Project-Note-and-Draft-Protocol.md`) and its frozen backup (`backups/DOLE_Protocol_FROZEN.md`) have **not** been edited since the `2026-12-25 20:36:18 CT` freeze (`SHA-256: 38eb78ae63d9597ebf5d053e551c8c6ca4282c12e63e1d575fee1765769b354e`). No model, estimation window, event window, statistical test, or downloaded CSV dataset was altered after the freeze. All post-freeze script and presentation edits are logged below:

| Timestamp (CT) | File(s) Touched | What Changed | Reason & Impact Check |
|---|---|---|---|
| `2026-12-25 20:43:02 CT` | `scripts/02_pull_file_b_data.py` (line 434) & `data/data_provenance.md` (line 113) | Corrected a single Markdown backtick placement typo (`($`0.00` -> `(`$0.00``) in the Section 7 provenance prose string ~2.5 minutes after the `20:40:30 CT` File B download completed. | Prevented unescaped `$` from triggering Markdown math rendering in `data_provenance.md`. `02_pull_file_b_data.py` was **not** re-run; all four File B CSVs (`mtime 20:40:32 CT`) and their SHA-256 checksums remained untouched. |
| `2026-12-25 20:43–20:44:54 CT` | `scripts/03_dole_event_analysis.py` | During initial Step 3 script execution, aligned Phase 1 CSV index lookup key (`a_main_ols` -> `a_main_mkt` to match `phase1_file_a_models_and_diagnostics.csv`), replaced `ax2.legend(..., zorder=6)` with `leg2.set_zorder(6)`, and docked the top-panel legend above `ax1` so callouts did not overlap the legend. | Script bugfix and plot legibility during initial Step 3 generation; zero change to any pre-specified model, window, or formula. |
| `2026-12-26 05:06 CT` | `scripts/03_dole_event_analysis.py`, `outputs/dole_car_plot.png`, & `outputs/dole_valuation_and_chronology_inputs.csv` | Per Step 4 instructions, updated chart display labels and caption text only (`"t_scope"` -> `"cheese maker expands recall"`, `"BW"` -> `"Business Wire"`, removed `"(near-dup)"` from legend labels, and added caption notes that line `(c)` lies under line `(a)` and lines start at `Day -5` before Dole's announcement); also exported `dole_valuation_and_chronology_inputs.csv` recording the opened FY 2023 Form 20-F share count (`94,929,179`) and deterministic Feb 8 (`$11.00`) dollar conversion of the `-3.08%` CI bound. | Plain-English figure labeling and CSV provenance for every number in `outputs/DOLE_Case_Study_Memo.md`; verified `outputs/dole_event_results.csv` SHA-256 (`b9f683b34bb236651a10a45b1c5be46608f0347df9bd264575b3c263e3a15480`) is unchanged byte-for-byte. |

