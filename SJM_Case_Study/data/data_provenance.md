# Case 3 (Step 1 — Zero-Price Pre-Specification) Data Provenance & Exposure Log — The J.M. Smucker Company (`NYSE: SJM`)

- **Author:** Kinley Tenzin
- **Case:** Case 3 — The J.M. Smucker Company (`NYSE: SJM`, SEC CIK `0000091419`) and its May 2022 Jif peanut butter *Salmonella* recall
- **Stage:** **Step 2 — Pre-File-A Protocol Lock & Blinded File A Pull (`2021-05-26` to `2022-04-07`, `220` sessions, plus `2021-05-25` prior close only)**
- **Created (CT / UTC):** `2026-12-26 15:48 CT` / `2026-12-26T21:48Z`
- **Pre-File-A Protocol Lock (`backups/SJM_Protocol_pre_FileA.md`, recorded BEFORE any price download):**
  - **Locked Timestamp:** `2026-12-26 16:01:27 CST` (`2026-12-26T22:01:27Z`)
  - **SHA-256 (`backups/SJM_Protocol_pre_FileA.md`):** `5e55c7cfab7a7d4c169bd2e5838d67bc149f9e4229b1d19daf5b286d975a472f`
- **Pre-Specified Windows (for Subsequent Steps):**
  - **Primary `Day 0 = Monday, 2022-05-23`** (`CAR[0,+1]` = `Mon 2022-05-23` and `Tue 2022-05-24`), following Smucker's PR Newswire recall release (`301552366`) on **Friday, `2022-05-20` at `9:40 PM ET` (`21:40 ET`)**, after the 4:00 PM ET NYSE close.
  - **Secondary Check 1 (Backward Shift):** `CAR[-1,0]` = `Fri 2022-05-20` and `Mon 2022-05-23`, because the directly opened `fda.gov` outbreak and recall entries carry date `May 20, 2022` with no posting clock time.
  - **Secondary Check 2 (Extended Window):** `CAR[0,+4]` = `Mon 2022-05-23` through `Fri 2022-05-27` (`5` NYSE sessions), because a large manufacturer recall may take longer than two days to price in.
  - **File A Estimation Window:** `Days -250` to `-31` = **`2021-05-26` to `2022-04-07` (`220` NYSE trading sessions, plus only the earlier close needed for the first return)**.
  - **File B Window (not to be downloaded until `"Freeze approved"`):** **`2022-04-08` to `2022-05-31` only (`Day -30` to `Day +5`); nothing after `2022-05-31` may be downloaded**.

---

## 1. Corporate Identity, Benchmark Overlap, and Reporting Regime (`CIK 0000091419`)

All attributes below were verified by directly opening SEC EDGAR `CIK0000091419.json`, Smucker's 2021–2022 Form 8-K and Form 10-K/10-Q filings, and the Kenneth French 48-Industry SIC definition file (`Siccodes48.zip`, metadata text only — zero return files downloaded):

| Attribute | Value from Opened Primary Sources | Opened Source |
|---|---|---|
| SEC CIK | `0000091419` | `data.sec.gov/submissions/CIK0000091419.json` |
| Legal Name | `The J. M. Smucker Company` (EDGAR index title `J M SMUCKER Co`; incorporated in Ohio; headquarters in Orrville, OH) | FY 2022 Form 10-K (`0000091419-22-000049`) |
| Exchange & Ticker | New York Stock Exchange (`NYSE`), `SJM` (Common shares, no par value) | `CIK0000091419.json` & Form 8-K cover pages |
| Fiscal Year-End | `0430` (April 30) | `CIK0000091419.json` & FY 2022 Form 10-K |
| SIC Code & Benchmark Overlap | **`2033`** — *Canned, Fruits, Veg, Preserves, Jams & Jellies*. Kenneth French 48-Industry Portfolio `2` (`Food` — *Food Products*) includes **SIC `2030–2039`** (*Canned & preserved fruits & vegetables*), confirming that **SJM is itself a constituent of the value-weighted Food Products benchmark (`R_food`)**, which slightly attenuates SJM abnormal returns in secondary models `(b1)` and `(b2)`. | `CIK0000091419.json` & `Siccodes48.zip` |
| SEC Filer Regime | Domestic U.S. Large Accelerated Filer (`Form 10-K`, `10-Q`, `8-K`, and Section 16 `Form 3/4/5` insider reporting applies). | FY 2022 Form 10-K |

---

## 2. Exposure Log (Post-May 20, 2022 Stock-Price & Market-Reaction Blinding Audit)

Per Case 3 Standing Rules:
1. **Price downloads:** File A ONLY (`2021-05-26` to `2022-04-07`, `220` estimation sessions, plus the single required prior close on `2021-05-25`) was downloaded at `2026-12-26 16:03:43 CST` (`2026-12-26T22:03:43Z`), strictly after locking `backups/SJM_Protocol_pre_FileA.md` (`SHA-256: 5e55c7cfab7a7d4c169bd2e5838d67bc149f9e4229b1d19daf5b286d975a472f` at `2026-12-26 16:01:27 CST`). `0` observations after `2022-04-07` have been downloaded or inspected; File B (`2022-04-08` to `2022-05-31` only, `Day -30` to `Day +5`) remains untouched until `"Freeze approved"`.
2. **Search discipline:** No web searches or page fetches were run for Smucker's stock price, share reaction, analyst commentary, or market reaction from May 20, 2022 onward; queries were restricted to regulatory (`fda.gov`, `cdc.gov`, `recalls-rappels.canada.ca`), wire/company (`prnewswire.com`, `jmsmucker.com`), food-safety (`foodsafetynews.com`), and SEC EDGAR (`sec.gov`) primary sources.
3. **Prior background knowledge disclosure:** Because the May 2022 Jif peanut butter recall was a major, widely reported national food-safety event, blinding to its qualitative prominence is inherently limited; for that reason, Dole plc's frozen econometric specification, diagnostic triggers, and decision rule are reused unchanged (with only the pre-specified `CAR[0,+4]` secondary check added upfront).
4. **Incidental SEC filing exposure entry (logged per Standing Rule 2):**

| UTC Timestamp | Source Opened & Why | What Was Seen Incidentally | What Was NOT Seen |
|---|---|---|---|
| `2026-12-26T21:45:53Z` | Opened SJM Q1 FY23 Form 10-Q (`0000091419-22-000096`, filed `2022-08-23`) on SEC EDGAR and searched terms `"0.99"`, `"June 1, 2022"`, and `"May 13, 2022"` to verify the `$0.99/share` dividend record/payment dates. | Search matched Part II, Item 2 (*Issuer Purchases of Equity Securities*, tax-withholding/repurchase table), printing monthly average prices paid: `May 1–31, 2022`: `463` shares at `$136.51` avg; `June 1–30, 2022`: `61,112` shares at `$126.06` avg; `July 1–31, 2022`: `118` shares at `$132.16` avg. | Zero daily closing prices, zero May 20–27 event-window prices or returns, zero trading volumes, and zero market or analyst commentary. |

---

## 3. Verified File A Quarterly/Annual Earnings Releases (`2021-05-26` to `2022-04-07`)

All four File A earnings announcements were verified by directly opening each Form 8-K (`Item 2.02`) and Exhibit 99.1 earnings press release on SEC EDGAR (`CIK 0000091419`):

| Fiscal Period | Form | Filing Date | EDGAR Acceptance (UTC) | EDGAR Acceptance (Eastern) | First Tradable Session (`Rel. Day` vs. `2022-05-23`) | In 220-Day File A (`2021-05-26` to `2022-04-07`)? |
|---|---|---|---|---|---|---|
| **FY 2021 Q4** (ended `2021-04-30`) | `8-K` (`0000091419-21-000036`) | `2021-06-03` | `2021-06-03T11:15:10.000Z` | `2021-06-03 07:15:10 EDT` (pre-open) | **`2021-06-03` (`Day -245`)** | **Yes (`D_earn = 1`)** |
| **FY 2022 Q1** (ended `2021-07-31`) | `8-K` (`0000091419-21-000080`) | `2021-08-26` | `2021-08-26T11:15:50.000Z` | `2021-08-26 07:15:50 EDT` (pre-open) | **`2021-08-26` (`Day -186`)** | **Yes (`D_earn = 1`)** |
| **FY 2022 Q2** (ended `2021-10-31`) | `8-K` (`0000091419-21-000105`) | `2021-11-23` | `2021-11-23T12:15:30.000Z` | `2021-11-23 07:15:30 EST` (pre-open) | **`2021-11-23` (`Day -124`)** | **Yes (`D_earn = 1`)** |
| **FY 2022 Q3** (ended `2022-01-31`) | `8-K` (`0000091419-22-000015`) | `2022-03-01` | `2022-03-01T12:16:16.000Z` | `2022-03-01 07:16:16 EST` (pre-open) | **`2022-03-01` (`Day -58`)** | **Yes (`D_earn = 1`)** |

*(Next earnings release: **FY 2022 Q4** on `2022-06-07` at `07:15:22 EDT` pre-open [`0000091419-22-000034`, `Day +10`], outside all three event windows.)*

---

## 4. Opened vs. Unopened Chronology & Competing-News Sources (`May 13` to `June 10, 2022`)

- **Directly opened (`HTTP 200`):**
  - SEC EDGAR `CIK0000091419.json`, all four File A earnings Form 8-K + Exhibit 99.1 filings, `2022-03-03` Form 8-K, `2022-06-07` FY22 Q4 Form 8-K + Exhibit 99.1, `2022-06-10` Item 7.01 Form 8-K, `2022-06-16` FY22 Form 10-K, `2022-08-23` Q1 FY23 Form 10-Q, and all Form 3/4/5 XMLs filed from April 20, 2022 through August 15, 2023 (`0` insider transactions dated May 20–27, 2022).
  - Peer SEC EDGAR submission indices (`2022-05-16` to `2022-05-31`) for Hormel Foods (`0000048465`), Campbell Soup (`0000016732`), Conagra Brands (`0000023217`), General Mills (`0000040704`), Kraft Heinz (`0001637459`), and TreeHouse Foods (`0001320695`).
  - Kenneth French `Siccodes48.zip` industry SIC mapping text.
  - Smucker's May 20, 2022 PR Newswire recall release (`301552366`, verified `May 20, 2022, 21:40 ET`).
  - `investors.jmsmucker.com/stock-info/dividend-history/default.aspx` (client-rendered wrapper; metadata timestamp `2022-05-13T04:00:00.000Z`).
  - FDA Jif recall notice (`j-m-smucker-co-issues-voluntary-recall-select-jifr-products-sold-us-potential-salmonella`), FDA *Salmonella* Peanut Butter outbreak investigation page (`outbreak-investigation-salmonella-peanut-butter-may-2022`), and FDA master 2022 Jif downstream recall table (`2022-recalls-food-products-associated-peanut-butter-jm-smucker-company-due-potential-risk-salmonella`).
  - CDC archived outbreak investigation details page (`archive.cdc.gov/www_cdc_gov/salmonella/senftenberg-05-22/details.html`), verifying CDC's first posting is dated **Saturday, `May 21, 2022`** (naming Jif, no clock time; `14` cases, `2` hospitalizations, `12` states) and second posting is dated **`May 26, 2022`** (`16` cases).
  - CFIA national Jif recall alert (`recalls-rappels.canada.ca/en/alert-recall/certain-jif-brand-peanut-butters-recalled-due-salmonella`, dated `2022-05-22`).
  - *Food Safety News* May 21, 2022 outbreak report (`1:22 PM ET`, updated `May 26, 2022, 3:42 PM ET`).
- **Not opened directly from this environment:**
  - Live `www.cdc.gov/salmonella/outbreaks/senftenberg-05-22/index.html` returned `HTTP 403` (resolved via opened `archive.cdc.gov/www_cdc_gov/salmonella/senftenberg-05-22/details.html`, `HTTP 200`).
  - `nasdaq.com` copy of Smucker's April 21, 2022 dividend declaration was intentionally not opened to avoid any stock-quote banner (`$0.99/share` dividend rate verified in opened Q1 FY23 Form 10-Q; exact May 2022 ex-dividend date to be verified against the dividend event feed once File B is approved).
  - Paywalled news terminals (Factiva, LexisNexis, Bloomberg), social media, `spglobal.com` / `msci.com` index-review pages (cited as web-search summaries only for File A volume days `2021-09-17` and `2021-11-30`), and post-May-20 financial/analyst commentary (excluded under blinding rules).

---

## 5. Blinded File A Data Pull, Validation, and SEC Dividend/Split Cross-Checks (`<= 2022-04-07`)

- **Download Timestamp:** `2026-12-26 16:03:43 CST` (`2026-12-26T22:03:43Z`) via `scripts/00_pull_file_a_data.py` (which first verified `backups/SJM_Protocol_pre_FileA.md` SHA-256 `5e55c7cfab7a7d4c169bd2e5838d67bc149f9e4229b1d19daf5b286d975a472f` and enforces an immediate `RuntimeError` refusal on any date `> 2022-04-07`).
- **Endpoints & Query Bounds:**
  1. **Yahoo Finance v8 chart JSON (`SJM`):** `https://query1.finance.yahoo.com/v8/finance/chart/SJM?period1=1621900800&period2=1649376000&interval=1d&events=div,splits` (`1621900800 = 2021-05-25T00:00:00Z`; `1649376000 = 2022-04-08T00:00:00Z = 2022-04-07 20:00 EDT`, 4h after Apr 7 close and 13.5h before Apr 8 open). Returned exact `221` NYSE trading rows (`2021-05-25` prior close `$135.29` + `220` estimation sessions `2021-05-26` to `2022-04-07`, ending close `$137.34`), `0` missing values, `0` duplicate dates, `0` zero-return sessions, and `0` stock splits. *(Note: Yahoo Finance is the sole source for closing prices, share volume, and split events.)*
  2. **Kenneth French Data Library:** `F-F_Research_Data_Factors_daily_CSV.zip` (`R_mkt = (Mkt-RF + RF) / 100`) and `48_Industry_Portfolios_daily_CSV.zip` (value-weighted `Food / 100`), filtered strictly to `2021-05-26` through `2022-04-07` (`220` rows, `0` missing values).
- **File A Dividends Cross-Checked Against Opened SEC Filings & Declaration Releases:**
  - `2021-08-12` (`$0.99/share`): `$0.99/share` (`$106.9M`) verified in opened Q1 FY22 Form 10-Q (`0000091419-21-000083`) and opened July 8, 2021 Smucker IR release (record date `Fri 2021-08-13`, payable `Wed 2021-09-01` -> NYSE T+2 ex-date `Thu 2021-08-12`).
  - `2021-11-10` (`$0.99/share`): `$0.99/share` (`$106.9M`) verified in opened Q2 FY22 Form 10-Q (`0000091419-21-000107`) and opened October 22, 2021 PR Newswire release (`301406890`; record date `Fri 2021-11-12`, payable `Wed 2021-12-01` -> NYSE T+2 ex-date `Wed 2021-11-10` due to Thu Nov 11 Veterans Day bank/settlement holiday).
  - `2022-02-10` (`$0.99/share`): `$0.99/share` (`$107.0M`) verified in opened Q3 FY22 Form 10-Q (`0000091419-22-000017`) and opened January 21, 2022 PR Newswire release (`301466001`; record date `Fri 2022-02-11`, payable `Tue 2022-03-01` -> NYSE T+2 ex-date `Thu 2022-02-10`).
  - Max `abs(ret_total - ret_adjclose_yf)` across the `220` sessions = `1.056e-4` (`3.612e-7` on non-dividend days).
- **Saved File A SHA-256 Checksums (`data/`):**
  - `file_a_sjm_prices_may25_2021_apr07_2022.csv`: `b3bde1b8737b0a8471a55345b291d7b49ea5bbd463e9e3dcb9cdfc119034f2c1`
  - `file_a_ff_factors_daily_may26_2021_apr07_2022.csv`: `a638aa801b2d21cc3c2417b7e848d5358b826b2178411290bfbec995c4a5f26c`
  - `file_a_ff_48ind_food_daily_may26_2021_apr07_2022.csv`: `902b33af2833c42d91ace7d4613aa5786f45fdd69dfa9a3478ce376bdc948af5`
  - `file_a_estimation_220_merged.csv`: `cf713557a60473795b32f1c4bcbc8c6830ba602a4d6c3039446ac3003b025326`
  - `file_a_edgar_8k_earnings_filings.csv`: `23d4f63036dd5ae43840d753c8e5053863f6e7e0fd665d8dc54e4ef4881ee949`

---

## 6. Protocol Freeze Record (Locked Before Any File B Download)

- **Frozen Protocol File:** `SJM-Project-Note-and-Draft-Protocol.md` (exact copy saved at `backups/SJM_Protocol_FROZEN.md`)
- **Freeze Timestamp (Central Time):** `2026-12-26 16:19:48 CT (4:19:48 PM CT)`
- **Freeze Timestamp (UTC):** `2026-12-26T22:19:48Z`
- **Frozen Protocol SHA-256:** `a4e24c40937de4bf07d0716833d7c4daa04757c05ab9a296adacf57fda581532`
- **File B Files Present at Freeze:** `0` (`SJM-Project-Note-and-Draft-Protocol.md` is locked and will not be edited again; any subsequent change is logged under *Deviations* below).

---

## 7. Phase 2 File B Data Pull & Validation Log (`2022-04-08` to `2022-05-31` Only)

- **Pull Script:** `scripts/02_pull_file_b_data.py` (enforces `RuntimeError` refusal on any date `> 2022-05-31`)
- **Pre-Download SHA-256 Verification:** Verified `sha256(SJM-Project-Note-and-Draft-Protocol.md) == sha256(backups/SJM_Protocol_FROZEN.md) == a4e24c40937de4bf07d0716833d7c4daa04757c05ab9a296adacf57fda581532` before issuing any HTTP request.
- **Download Timestamp (Central Time):** `2026-12-26 16:21:34 CT (4:21:34 PM CT)`
- **Download Timestamp (UTC):** `2026-12-26T22:21:34Z`
- **Yahoo Finance Endpoint & Query:** `GET https://query1.finance.yahoo.com/v8/finance/chart/SJM?period1=1649289600&period2=1654041600&interval=1d&events=div%2Csplits`
- **Validation Checks (`2022-04-08` to `2022-05-31`):**
  1. **Session count:** Exact `36` NYSE trading sessions from `2022-04-08` (`Day -30`) through `2022-05-31` (`Day +5`), matching the `Sessions` tab of `SJM-Timeline-and-News-Log.xlsx` 1-for-1 (reflecting Good Friday `2022-04-15` and Memorial Day `2022-05-30` closures; `0` post-`2022-05-31` dates downloaded).
  2. **Missing values & duplicates:** `0` missing values (`NaN`), `0` duplicate dates, `0` `-99.99` factor sentinels, and `0` non-positive volume sessions (`0` sessions had `close == prev_close`).
  3. **May 12, 2022 dividend & zero splits:** Confirmed single cash dividend **`$0.99/share` ex-dividend on Thursday, `2022-05-12` (`Day -7`)** (matching the `$0.99/share` rate verified in opened Q1 FY23 Form 10-Q and T+2 NYSE settlement ahead of the Friday, May 13, 2022 record date) and **`0` stock splits** (`split_factor = 1.0` on all 36 sessions). Max `abs(ret_total - ret_adjclose_yf)` = `6.095e-05` (`5.031e-07` on non-dividend sessions).
  4. **April 7, 2022 boundary close check:** File A `2022-04-07` close = `137.3399963379` (`$137.34`, volume `725,200`); File B boundary anchor `2022-04-07` close = `137.3399963379` (volume `725,200`); absolute difference = `9.4e-12` (**exact match**).
  5. **Benchmark cross-check against Case 1 (`FDP_Case_Study/data/`):** Across all `36` overlapping sessions (`2022-04-08` to `2022-05-31`), `max abs(r_mkt_sjm - r_mkt_fdp) = 3.5e-18` and `max abs(r_food_sjm - r_food_fdp) = 3.5e-18` (**exact match**).

### Saved File B Inventory (`data/`)

| File | Rows | Date Span | SHA-256 Checksum | Description |
|---|---:|---|---|---|
| `file_b_sjm_prices_apr08_may31_2022.csv` | `36` | `2022-04-08` – `2022-05-31` | `ecf1dac001fd3a2fa2fc9106ab1ccd251c8a114f56a158c408c96901c043840c` | Daily `SJM` `prev_close`, OHLC, `adj_close`, `volume`, `dividend`, `split_factor`, `ret_total`, `ret_adjclose_yf` |
| `file_b_ff_factors_daily_apr08_may31_2022.csv` | `36` | `2022-04-08` – `2022-05-31` | `28c738c5f5d02a0ce4a288731537bbf7e181bd73bab0915d92be9176bc5cc34b` | Kenneth French daily factors (`%` and decimal) + `r_mkt = (Mkt-RF + RF)/100` |
| `file_b_ff_48ind_food_daily_apr08_may31_2022.csv` | `36` | `2022-04-08` – `2022-05-31` | `ac2f255c8c9524d0b34032f940da48616330f7792b073f8150c51689a2f095b0` | Kenneth French 48-Industry Value-Weighted `Food` daily return (`food_vw_pct` and `r_food`) |
| `file_b_merged_36_sessions.csv` | `36` | `2022-04-08` – `2022-05-31` | `41c8370329731bd8ed4a3ffcd1103e814d6b82e29e8821feafce9615924022e8` | Merged 36-session File B dataset (`Days -30` to `+5`) |
| `file_b_pull_summary.json` | — | — | — | Machine-readable File B validation summary, timestamps, and SHA-256 digest |

---

## 8. Post-Freeze Deviations Log

- **Source-attribution correction in memo and workbook (`2026-12-26`, Step 5; frozen protocol untouched):** The frozen protocol (`SJM-Project-Note-and-Draft-Protocol.md`, SHA-256 `a4e24c40937de4bf07d0716833d7c4daa04757c05ab9a296adacf57fda581532`) credits the Lexington, Kentucky plant and a production stop to Smucker's May 20, 2022 PR Newswire release (`301552366`). That is wrong: PR Newswire release `301552366` does not mention Lexington or a production stop (the Lexington facility comes from FDA's May 20, 2022 outbreak update, and the June 10, 2022 Form 8-K is cited for the restart only). This does not affect any model, window, or quantitative result, and it is corrected in `outputs/SJM_Case_Study_Memo.md` and `SJM-Timeline-and-News-Log.xlsx`.

