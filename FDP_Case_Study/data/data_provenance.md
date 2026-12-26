# Phase 1 (Blinded) File A Data Provenance & Validation Log

- **Case:** Case 1 — Fresh Del Monte Produce Inc. (2022 NYSE: `FDP`; renamed Del Monte Corporation, NYSE: `DMC`; SEC CIK `0001047340`)
- **Pull Script:** `scripts/00_pull_file_a_data.py`
- **UTC Download Timestamp:** `2026-12-25T23:45:01Z`
- **Blinding Boundary Enforced:** **File A ONLY (`2021-05-01` through `2022-04-11`)**. Hard assertions in `scripts/00_pull_file_a_data.py` and HTTP query bounds (`period1=1619827200`, `period2=1649721600` = `2022-04-11 20:00:00 EDT`) guarantee that **zero** observations from File B (`2022-04-12` through `2022-06-03`) were requested, inspected, or written to disk.

---

## 1. Security Identity & Ticker Transition Verification (`FDP` -> `DMC`)

Verified directly against SEC EDGAR (`https://data.sec.gov/submissions/CIK0001047340.json` and 2026 Form 8-K filings):

| Attribute | Verified Value | Source |
|---|---|---|
| SEC CIK | `0001047340` | SEC EDGAR Submissions API |
| Current Legal Name | `DEL MONTE CORP` (`Del Monte Corporation`) | SEC EDGAR (`CIK0001047340.json`; Form 8-K filed `2026-07-21`: *"Del Monte Corporation (f/k/a Fresh Del Monte Produce Inc.)"*) |
| Historical Legal Name (1999–2026) | `FRESH DEL MONTE PRODUCE INC` (`1999-02-10` to `2026-06-04`) | SEC EDGAR `formerNames` |
| Exchange & Security Class | New York Stock Exchange (`NYSE` / Yahoo `NYQ`), Ordinary Shares, `$0.01` Par Value Per Share | SEC Form 8-K cover pages (`2021`–`2026`) |
| Current NYSE Ticker | `DMC` (re-indexed continuous equity history of `FDP`) | SEC EDGAR `tickers` & Yahoo Finance `v8/finance/chart/DMC` |
| Historical 2022 NYSE Ticker | `FDP` (retired following June–July 2026 rebrand) | SEC Form 10-K (`2022-02-23`) & Form 8-K (`2026-06-04`) |
| SIC Code | `0100` — *Agricultural Production-Crops* | SEC EDGAR |
| Disambiguation | **Not** Del Monte Foods Inc. (separate private packaged-foods entity) | Verified via CIK `0001047340` and Coral Gables, FL headquarters in 8-K exhibits |

---

## 2. Public & Institutional Data Source Evaluation

1. **Yahoo Finance v8 Chart JSON API (Selected Primary Public Source for File A Equity Series):**
   - **Exact Endpoint & Parameters:** `GET https://query1.finance.yahoo.com/v8/finance/chart/DMC?period1=1619827200&period2=1649721600&interval=1d&events=div%2Csplits`
   - **Ticker Behavior:** Querying `DMC` returns `HTTP 200` with complete daily `open`, `high`, `low`, `close`, `adjclose`, `volume`, `dividends`, and `splits` for `NYQ: DMC` (`Del Monte Corporation`, `USD`) across all `239` NYSE trading days from `2021-05-03` to `2022-04-11`. Querying legacy ticker `FDP` returns `HTTP 400 ("Data doesn't exist for startDate = 1619827200, endDate = 1649721600")` because Yahoo Finance migrated the full historical series under `DMC`.
   - **Client Library Note:** Local `yfinance 0.2.50` fails cookie/User-Agent negotiation on both `FDP` and `DMC`, whereas direct HTTPS requests to the official Yahoo v8 chart JSON endpoint succeed cleanly and allow strict Unix-timestamp query bounding prior to `2022-04-12` market open.
2. **Google Finance (Tested — Unsuitable for Automated Total-Return Event Study):**
   - Legacy historical CSV endpoint (`https://finance.google.com/finance/historical?q=NYSE:DMC&startdate=May+1,+2021&enddate=Apr+11,+2022&output=csv`) redirects (`HTTP 301`) to a generic HTML landing page (`text/html`, retired API). Furthermore, Google Sheets `GOOGLEFINANCE()` returns price-only closes without cash dividend distributions, omitting ex-dividend total-return adjustments.
3. **Stooq (Tested — Blocked by Proof-of-Work Anti-Bot Gate):**
   - Programmatic CSV requests to `https://stooq.com/q/d/l/?s=dmc.us&d1=20210501&d2=20220411&i=d` (and `fdp.us`) returned an HTML/JavaScript client-side SHA-256 proof-of-work anti-bot challenge (`/__verify`). Per compliance rules, testing on Stooq was halted immediately without attempting to compute, solve, or bypass the challenge.
4. **Kenneth French Data Library (Official Benchmark Source):**
   - **Market Factor & Risk-Free Rate:** `https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Research_Data_Factors_daily_CSV.zip` (built from `202610 CRSP database`; parsed in memory and immediately truncated to `2021-05-01 <= date <= 2022-04-11`).
   - **48-Industry Food Products Benchmark:** `https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/48_Industry_Portfolios_daily_CSV.zip` (`Average Value Weighted Returns -- Daily` table, `Food` column; parser stops immediately before the equal-weighted table and truncates in memory to `2021-05-01 <= date <= 2022-04-11`).
5. **SEC EDGAR (`CIK 0001047340` — Official Corporate Actions & Earnings Source):**
   - Submissions metadata: `https://data.sec.gov/submissions/CIK0001047340.json`
   - Quarterly/annual earnings Form 8-K (Item 2.02) exhibits cross-checked to verify exact earnings announcement timestamps and every quarterly cash dividend declaration in File A.

---

## 3. Dividend, Split, Calendar, and Total-Return Formula Verification

### 3.1 Cash Dividends & Stock Splits (`2021-05-01` to `2022-04-11`)

Every dividend event in Yahoo Finance `DMC` matches Fresh Del Monte's SEC EDGAR Form 8-K Exhibit 99.1 declarations 1-for-1 under the NYSE T+2 settlement rule in effect during 2021–2022 (ex-dividend date = 1 business day prior to record date):

| SEC Form 8-K Filing Date | Dividend / Share | SEC Record Date | SEC Payable Date | Implied NYSE T+2 Ex-Date | Yahoo `DMC` Ex-Date & Amount | Window Role |
|---|---:|---|---|---|---|---|
| `2021-05-05` (`0001047340-21-000133`) | `$0.10` | Wed `2021-05-19` | `2021-06-11` | Tue `2021-05-18` | `2021-05-18`: `$0.10` | Pre-estimation buffer (`Day -258`) |
| `2021-08-04` (`0001047340-21-000236`) | `$0.15` | Wed `2021-08-18` | `2021-09-10` | Tue `2021-08-17` | `2021-08-17`: `$0.15` | Estimation (`Day -195`) |
| `2021-11-03` (`0001047340-21-000305`) | `$0.15` | Wed `2021-11-17` | `2021-12-10` | Tue `2021-11-16` | `2021-11-16`: `$0.15` | Estimation (`Day -131`) |
| `2022-02-23` (`0001047340-22-000020`) | `$0.15` | Wed `2022-03-09` | `2022-04-01` | Tue `2022-03-08` | `2022-03-08`: `$0.15` | Estimation (`Day -55`) |

- **Stock Splits:** `0` splits in `2021-05-01` to `2022-04-11` (`split_factor = 1.0` on all 239 sessions).

### 3.2 CRSP Simple Total Return vs. Yahoo `Adj Close` Ratio

- **Primary Outcome (`ret_total`, CRSP standard):**
  `R_{FDP,t} = (Close_t * split_factor_t + Dividend_t) / Close_{t-1} - 1`
- **Cross-Check (`ret_adjclose_yf`, Yahoo `Adj Close` ratio):**
  `AdjClose_t / AdjClose_{t-1} - 1`
- **Exact Reconciliation:**
  - Across all **217 non-dividend estimation sessions**, `max |ret_total - ret_adjclose_yf| = 3.204e-07` (pure single-precision float rounding).
  - On the **3 estimation-window ex-dividend dates**, the difference is `0.73` to `1.30` bps (`max = 1.304e-04` on `2022-03-08`: `-0.023143` vs `-0.023273`) because Yahoo's backward multiplier sets `AdjClose_{t-1} = Close_{t-1} * (1 - Div_t / Close_{t-1}) = Close_{t-1} - Div_t`, yielding `Close_t / (Close_{t-1} - Div_t) - 1` rather than the CRSP definition `(Close_t + Div_t) / Close_{t-1} - 1`. Using explicit `ret_total` enforces exact CRSP simple total-return conventions.

### 3.3 Calendar, Completeness, and Unit Checks

- **Calendar Alignment:** Exact 1-to-1 match across all `220` estimation sessions (`2021-05-28` [Day `-250`] through `2022-04-11` [Day `-31`]) against the `Sessions` tab in `FDP-Timeline-and-News-Log.xlsx`.
- **Duplicates & Missing Values:** `0` duplicate dates; `0` missing (`NaN`) returns or volumes; `0` sentinel values (`-99.99` / `-999`) in Kenneth French series.
- **Zero-Return Audit:** Exactly `2` estimation sessions have `ret_total == 0.0` (`2022-02-07`: close `$27.49` unchanged from prior close `$27.49`, intraday range `$27.20–$27.57`, volume `73,900`; `2022-04-11`: close `$26.21` unchanged from prior close `$26.21`, intraday range `$26.14–$26.74`, volume `124,100`). Both are genuine active NYSE sessions with unchanged closing prices, not zero-filled missing observations.
- **Unit Alignment:** All regression variables (`ret_total`, `r_mkt = (Mkt-RF + RF)/100`, `r_food = Food/100`) are verified in decimal return units (daily sample standard deviations `0.95%` to `1.88%`).

---

## 4. Quarterly Earnings Announcement Dates (`D_earn`) via SEC EDGAR

All Form 8-K (Item 2.02) filings between `2021-05-01` and `2022-04-11` for CIK `0001047340`:

| Fiscal Period | Form | Filing Date | EDGAR Acceptance (UTC) | EDGAR Acceptance (Eastern) | First Tradable Session | In 220-Day Estimation Window? |
|---|---|---|---|---|---|---|
| Q1 2021 | `8-K` (`2.02`) | `2021-05-05` | `2021-05-05T10:08:19.000Z` | `2021-05-05 06:08:19 EDT` (pre-open) | `2021-05-05` (`Day -267`) | No (pre-estimation buffer) |
| **Q2 2021** | `8-K` (`2.02`) | `2021-08-04` | `2021-08-04T10:31:26.000Z` | `2021-08-04 06:31:26 EDT` (pre-open) | **`2021-08-04` (`Day -204`)** | **Yes (`D_earn = 1`)** |
| **Q3 2021** | `8-K` (`2.02`) | `2021-11-03` | `2021-11-03T10:07:36.000Z` | `2021-11-03 06:07:36 EDT` (pre-open) | **`2021-11-03` (`Day -140`)** | **Yes (`D_earn = 1`)** |
| **Q4 / FY 2021** | `8-K` (`2.02`) | `2022-02-23` | `2022-02-23T11:05:45.000Z` | `2022-02-23 06:05:45 EST` (pre-open) | **`2022-02-23` (`Day -64`)** | **Yes (`D_earn = 1`)** |

*(Note: Q1 2022 results were released `2022-05-04` [`Day -15`], outside both File A and the May 25–26 event window.)*

---

## 5. Saved File Inventory & Field Definitions (`data/`)

| File | Rows | Date Span | SHA-256 Checksum | Description |
|---|---:|---|---|---|
| `file_a_fdp_prices_may2021_apr11_2022.csv` | `239` | `2021-05-03` – `2022-04-11` | `87bceae3c028581fba7be69ba3e7dcac87abb2965ddc9c04b1bd076edf439690` | Daily OHLC, `adj_close`, `volume`, `dividend`, `split_factor`, `ret_total` (CRSP decimal), `ret_adjclose_yf`, `d_earn`, `earnings_period` |
| `file_a_ff_factors_daily_may2021_apr11_2022.csv` | `239` | `2021-05-03` – `2022-04-11` | `de8af948faac24316c28445fed2f5a291aacb470f96b8fb2c4b0baa44663ab89` | Kenneth French daily `Mkt-RF`, `SMB`, `HML`, `RF` (both raw `%` and decimal) + `r_mkt = (Mkt-RF + RF)/100` |
| `file_a_ff_48ind_food_daily_may2021_apr11_2022.csv` | `239` | `2021-05-03` – `2022-04-11` | `39b08aa8e1d7241084404f5701f60a47b238e8d61cee88a2d1147c8978360517` | Kenneth French 48-Industry Value-Weighted `Food` daily return (`food_vw_pct` in `%` and `r_food` in decimal) |
| `file_a_estimation_220_merged.csv` | `220` | `2021-05-28` – `2022-04-11` | `3e61057e246558ea790212d947c51c4d105944d8cae13580e4c62f07098ac8e6` | Analysis-ready 220-session estimation dataset (`Days -250` to `-31`) merging FDP returns/volume, `r_mkt`, `r_food`, and `d_earn` |
| `file_a_edgar_earnings_filings.csv` | `4` | `2021-05-05` – `2022-02-23` | `364692d7e17528aacf5eb68dc654a8455471c52d07f5caa5ea066fcfa36a032e` | SEC EDGAR Item 2.02 8-K metadata, UTC/ET timestamps, and reaction-session mapping |
| `file_a_pull_summary.json` | — | — | — | Machine-readable pull audit metadata and SHA-256 verification digest |

### Key Field Definitions (`file_a_estimation_220_merged.csv`)
- `date`: Trading session date (`YYYY-MM-DD`, NYSE calendar).
- `relative_day`: Trading-day offset relative to `Day 0 = 2022-05-25` (`-250` to `-31`).
- `open`, `high`, `low`, `close`: Raw unadjusted NYSE daily prices in USD.
- `adj_close`: Yahoo Finance backward dividend-adjusted close in USD.
- `volume`: Daily consolidated NYSE share volume (shares).
- `dividend`: Cash dividend per share going ex-dividend on `date` in USD (`0.0` otherwise).
- `split_factor`: Stock split multiplier on `date` (`1.0` on all rows).
- `ret_total`: Simple daily total return in decimal, `(close * split_factor + dividend) / prev_close - 1`.
- `ret_adjclose_yf`: Simple daily return from Yahoo `adj_close` ratio in decimal.
- `r_mkt`: Kenneth French broad U.S. market daily simple total return in decimal, `(Mkt-RF + RF) / 100`.
- `r_food`: Kenneth French 48-Industry Value-Weighted "Food Products" (`Food`) daily simple total return in decimal, `Food / 100`.
- `d_earn`: Indicator equal to `1` on pre-market quarterly/annual earnings release sessions (`2021-08-04`, `2021-11-03`, `2022-02-23`) and `0` otherwise.

---

## 6. Phase 2 File B Data Provenance & Verification (`2022-04-12` to `2022-06-03`)

- **Pull Script:** `scripts/01b_pull_file_b_data.py`
- **UTC Download Timestamp:** `2026-12-25T23:57:00Z`
- **Protocol Status at Pull:** `FROZEN — 25 December 2026 (Kinley Tenzin)`
- **Date Span & Session Count:** `2022-04-12` (`Day -30`) through `2022-06-03` (`Day +6`), exact `37` NYSE trading sessions matching the `Sessions` tab in `FDP-Timeline-and-News-Log.xlsx` 1-for-1 (accounting for NYSE holidays on `2022-04-15` [Good Friday] and `2022-05-30` [Memorial Day]).
- **Endpoints Used:**
  - Yahoo Finance v8 chart JSON: `GET https://query1.finance.yahoo.com/v8/finance/chart/DMC?period1=1649635200&period2=1654300800&interval=1d&events=div%2Csplits` (`2022-04-11` anchor close verified equal to File A `2022-04-11` close `$26.21` within `2.73e-11` to compute `2022-04-12` return without discontinuity).
  - Kenneth French Data Library: `F-F_Research_Data_Factors_daily_CSV.zip` (`r_mkt = (Mkt-RF + RF)/100`) and `48_Industry_Portfolios_daily_CSV.zip` (`Average Value Weighted Returns -- Daily`, `r_food = Food/100`), sliced to `2022-04-12 <= date <= 2022-06-03`.
  - SEC EDGAR (`CIK 0001047340`): Verified all filings in `2022-04-12` to `2022-06-03` (only Q1 2022 Form 8-K/10-Q on `2022-05-04` and Annual Meeting Item 5.07 Form 8-K on `2022-06-03`, plus insider Form 4s already logged).

### 6.1 May 2022 Ex-Dividend Date, Splits, and Return Reconciliation

- **May 17, 2022 `$0.15` Ex-Dividend Date Verified (Closes Open Item #4):**
  - SEC Form 8-K (`0001047340-22-000136`, filed `2022-05-04 06:36:27 EDT`, Exhibit 99.1) confirms: *"the Company's Board of Directors declared a quarterly cash dividend of $0.15 per share, payable on June 10, 2022 to shareholders of record on May 18, 2022."*
  - Under NYSE T+2 settlement, record date Wednesday `2022-05-18` corresponds to ex-dividend date **Tuesday, `2022-05-17`** (`Day -6`), matching Yahoo Finance `DMC` distribution record `{"2022-05-17": 0.15}` identically.
  - On `2022-05-17` (`Day -6`, six sessions before `Day 0`), `prev_close = $25.04`, `close = $25.33`, `dividend = $0.15`, yielding `ret_total = (25.33 + 0.15) / 25.04 - 1 = +0.01757184` (`+1.7572%`) vs. Yahoo `Adj Close` ratio `+0.01767785` (`+1.7678%`).
- **Stock Splits & Completeness:** `0` stock splits (`split_factor = 1.0` on all 37 rows); `0` duplicate dates; `0` missing returns or volumes; `max |ret_total - ret_adjclose_yf| = 4.311e-07` across all 36 non-dividend sessions (including `2022-05-24`, `2022-05-25`, and `2022-05-26`, where `dividend = 0.0`).

### 6.2 Saved File B Inventory (`data/`)

| File | Rows | Date Span | SHA-256 Checksum | Description |
|---|---:|---|---|---|
| `file_b_fdp_prices_apr12_jun03_2022.csv` | `37` | `2022-04-12` – `2022-06-03` | `ccd05286204ab7c559da228e49ede564623adca42d35666b1313de71a65c6bfe` | Daily OHLC, `prev_close`, `adj_close`, `volume`, `dividend`, `split_factor`, `ret_total`, `ret_adjclose_yf`, `d_earn`, `earnings_period` |
| `file_b_ff_factors_daily_apr12_jun03_2022.csv` | `37` | `2022-04-12` – `2022-06-03` | `94bac2891e564be6eddb2307191f3d80f5fd130335cfdb1a100c5dcfc6d0c446` | Kenneth French daily factors and `r_mkt = (Mkt-RF + RF)/100` for File B |
| `file_b_ff_48ind_food_daily_apr12_jun03_2022.csv` | `37` | `2022-04-12` – `2022-06-03` | `54500f1a3a8bb8bd9bf1c6558f2066710b197d583a072922827d99343de3d672` | Kenneth French 48-Industry Value-Weighted `Food` daily return (`r_food = Food/100`) for File B |
| `file_b_window_37_merged.csv` | `37` | `2022-04-12` – `2022-06-03` | `ff329967378ed464e41738a6be7ebe0061762f9062e66c3cb954f634e8f9cfa4` | Merged out-of-sample dataset (`Days -30` to `+6`) for event-window analysis |
| `file_b_pull_summary.json` | — | — | — | Machine-readable File B verification metadata and SHA-256 digest |
