# Dole plc only: project note and draft protocol

Kinley Tenzin | **FROZEN — 2026-12-25 20:36:18 CT (8:36:18 PM CT)**

Scope: Dole plc (NYSE: `DOLE`, SEC CIK `0001857475`) and the February 2024 voluntary recall of select salad kits by its wholly owned subsidiary Dole Fresh Vegetables, Inc. following the Rizo-Lopez Foods dairy *Listeria monocytogenes* recall. No other company's returns are analyzed. **Strict blinding rule: File B (`2023-12-27` to `2024-02-29`) has not been downloaded or inspected; only File A (`2023-01-12` to `2023-12-26`, covering estimation days `-250` [`2023-02-10`] to `-31` [`2023-12-26`], strictly prior to `2024-01-11`) has been pulled.** All numbers reported here come from saved files in `data/` and `outputs/`. Chronology links and search records are in `DOLE-Timeline-and-News-Log.xlsx`.

## Where the case stands

**Recommendation: review the finalized blinded diagnostics and decision rules below before freezing; report the event-window conclusion strictly under the pre-specified primary decision rule, qualified by untimed `dole.com` posting and simultaneous category-wide salad-kit recalls.**

| Question in the roadmap | Finding | Status |
|---|---|---|
| What was `t_incident` (initial upstream notice)? | Thursday, January 11, 2024 (`Day -20`, untimed FDA/company notice). Rizo-Lopez Foods recalled **344 cases of one retail SKU** (*Rizo Bros Aged Cotija* 8 oz puck, Batch `4DW-23318`) after Hawaii DOH testing. Did not cover bulk cheese or salad-kit co-pack lines. | Verified on opened FDA page |
| What was `t_scope` (expansion bringing Dole into scope)? | **Monday, February 5, 2024, 8:56 PM ET** (`Day -4` after close, PR Newswire); FDA outbreak & recall pages posted Tuesday, February 6 (`26` illnesses, `23` hospitalizations, `2` deaths). Recalled **all** Rizo-Lopez dairy products made in Modesto, CA. First session able to react: **Tuesday, February 6, 2024 (`Day -3`)**. | Verified on opened PR Newswire (`20:56 ET`) & FDA pages (`cdc.gov` returned `HTTP 403`) |
| Were there earlier public links to Dole between Jan 11 and Feb 8? | **Not found** across opened FDA recall and outbreak pages, opened CFIA recall alert, opened SEC EDGAR indices (`CIK 0001857475` and `CIK 0001047340`), and Google web searches (`commissaries.com`, `ALFOODACT`, *Food Safety News*). Subscription news terminals and social media were not checked. | Not found in sources checked |
| When did Dole announce (`t_link` / `t_own_recall`)? | **Business Wire (`20240208760695`) on Thursday, February 8, 2024 (`Day -1`) at 8:16 PM ET**, after the 4:00 PM ET NYSE close (confirmed on a saved Nasdaq copy, `"Dole recall press release - Nasdaq copy.pdf"`, page 1, captured `2026-12-25 8:10 PM CT`). Dole's `dole.com/press` page is dated `February 8, 2024` with **no posting time**. **FDA and CFIA published on Friday, February 9, 2024 (`Day 0`)**; *Food Safety News* published Feb 9 at `5:35 PM ET` (after Friday's close -> `Mon Feb 12`, `Day +1`). | Confirmed on saved Nasdaq copy (`"Dole recall press release - Nasdaq copy.pdf"`, page 1, captured `2026-12-25 8:10 PM CT`); `dole.com`, FDA, CFIA & FSN opened directly (`businesswire.com` returned `HTTP 403`) |
| What was the exact exposure pathway? | **Supplier-related cross-contamination risk.** Dole recalled a limited number of Dole, *Marketside*, and *President's Choice* salad kits because third-party cheese masterpacks were processed on the same line as recalled Rizo-Lopez cheese (not proven contamination of every recalled kit; zero illnesses reported for Dole products on the opened notice). | Verified on opened `dole.com` & FDA pages |
| What is primary `Day 0`? | **Friday, February 9, 2024.** Primary `CAR[0,+1]` sums abnormal returns on **Friday, Feb 9 (`Day 0`) and Monday, Feb 12 (`Day +1`)**, following the 8:16 PM ET after-hours Business Wire release and aligning with the Feb 9 FDA/CFIA postings. Pre-specified **1-session backward shift to `Day 0 = Thursday, February 8, 2024` (`Feb 8–9`)** as secondary because `dole.com/press` shows no posting time. | Pre-specified |
| Did Dole plc still own Dole Fresh Vegetables Inc. in Feb 2024? | **Yes (100% wholly owned).** The Jan 30, 2023 agreement to sell Fresh Vegetables to Fresh Express (Chiquita) was terminated March 27–28, 2024 after DOJ antitrust opposition. The division was held-for-sale / discontinued operations in Feb 2024. | Verified on opened `2024-03-28` Form 6-K & FY 2023 Form 20-F |
| Any competing Dole plc SEC filings in Feb 1–14, 2024 (`Days -6` to `+3`)? | **Zero filings on opened SEC EDGAR list** between `2024-01-08` (`Day -23`, passive 13G) and `2024-02-28` (`Day +12`, Progressive Produce sale `6-K`); FY 2023 Q4 earnings fell on `2024-02-29` (`Day +13`). Dole plc is an Irish **Foreign Private Issuer** (`Form 20-F`/`6-K`) exempt from Section 16 Form 4 filings in 2023–2024 (`0` Form 3/4/5 filings on EDGAR). Non-EDGAR Dole news in Feb 1–14 was **not found** in Google web searches (terminals not checked). | EDGAR verified; non-EDGAR news not found in web search |

## What could blur the result

1. **Untimed `dole.com` page alongside the 8:16 PM ET Business Wire release.** Business Wire (`20240208760695`) went out at `8:16 PM ET` on Thursday, February 8 (after the close), fixing primary `Day 0 = Friday, February 9, 2024` (`CAR[0,+1]` = Feb 9 and Mon Feb 12). Because `dole.com/press` displays `February 8, 2024` with no posting clock time, an earlier pre-close website posting on February 8 cannot be ruled out from `dole.com` alone; the secondary 1-session **backward** shift (`Feb 8–9`) checks that window.
2. **Simultaneous industry-wide crowd recalls (`17 others plus Dole`).** FDA's opened master Rizo-Lopez recall table lists **17 others plus Dole** across February 7–14, 2024, including direct packaged-salad competitors **Ready Pac (Bonduelle)**, **BrightFarms**, and **Fresh Express** on February 8 (`Day -1`) and **Braga Fresh** and **Taylor Farms** on February 9 (`Day 0`). Investors observed a category-wide dairy-supplier issue rather than a Dole plant failure. *(Macro note: U.S. January 2024 CPI came out at 8:30 AM ET on Tuesday, February 13 [`Day +2`], one session after primary `CAR[0,+1]`.)*
3. **Unobservable insider trades (Foreign Private Issuer Section 16 exemption) and held-for-sale status.** Because Dole plc was exempt from Section 16 Form 4 reporting in 2024 under Rule 3a12-3(b), open-market insider trades during February 8–12 cannot be checked on EDGAR. Moreover, investors in February 2024 knew Fresh Vegetables was under contract for a `$293 million` divestiture to Fresh Express (prior to the March 28, 2024 termination), potentially muting equity sensitivity to recall expenses in that segment.
4. **Low expected financial materiality.** The recall addressed supplier cheese-masterpack cross-contamination risk across a limited set of salad-kit lots, and Dole plc's opened FY 2023 Form 20-F (filed March 28, 2024) makes no mention of the February 2024 recall (unlike its explicit disclosures of the 2021–2022 Dole facility *Listeria* recalls).

## Proposed specification and decision rule

| Choice | Proposed setting |
|---|---|
| Outcome | `DOLE` daily simple total return (`R_{DOLE,t} = (P_t * split_t + Div_t) / P_{t-1} - 1`), cross-checked against Yahoo `Adj Close` ratios and opened SEC Form 6-K dividends |
| Primary benchmark | Broad U.S. market daily value-weighted total return (`R_mkt = (Mkt-RF + RF) / 100` from Kenneth French `F-F_Research_Data_Factors_daily`) |
| Secondary sector benchmark | Kenneth French 48-Industry "Food Products" (`Food`) daily value-weighted total return (`R_food = Food / 100`) |
| Primary `Day 0` & window | **Friday, February 9, 2024**; primary outcome `CAR[0,+1]` summed over **Fri Feb 9 (`Day 0`) and Mon Feb 12 (`Day +1`)** |
| Secondary timing shift | **1-session backward shift to `Day 0 = Thursday, February 8, 2024`** (`CAR[-1,0]` = **Thu Feb 8 and Fri Feb 9**), because `dole.com/press` shows no posting time |
| Upstream `t_scope` context | Single-day abnormal return on **Tuesday, February 6, 2024 (`Day -3`)**—first session after Rizo-Lopez's Feb 5 (`8:56 PM ET`) dairy recall expansion—reported **as context only, not a test of the Dole recall** |
| Estimation period (File A) | `Days -250` to `-31` relative to `2024-02-09`: **`2023-02-10` to `2023-12-26`, exact `220` NYSE sessions** (`< 2024-01-11` by 11 sessions; **File B starts `2023-12-27`**) |
| Primary model `(a)` | Ordinary least squares (`N = 220`, `df = 218`): `R_{DOLE,t} = alpha + beta_mkt * R_{mkt,t} + e_t` |
| Test direction & null wording | Two-sided (`alpha = 0.05`). A null result will be worded **`"no detectable effect"`** and reported with the **80%-power MDE**. |
| Earnings days treatment | Kept in `(a)`; secondary checks `(c)` shared dummy `D_earn` (`N = 220`, `df = 217`) and **`(c2)` four separate single-day earnings indicators (`N = 220`, `df = 214`)** because opposite-signed earnings surprises cancel out in `(c)` |
| Missing returns | Reported, never filled with zero (`0` missing returns in File A) |

> **Decision rule:** "The conclusion rests on model (a), CAR[0,+1] on Feb 9 and Feb 12, two-sided 5%. All other models and the Feb 8-9 window are secondary: reported in full, but they cannot change the main conclusion. If only secondary results are significant, write 'no detectable effect in the main test; secondary results differ'. If (a) is significant but (b1) or (c2) is not, write 'significant in the main test, but not robust'. Models (b2) and (c) are not counted because they nearly duplicate (a)."

### Forecast variance, 5% significance cutoff, and 80%-power MDE

For a 2-day event window with summed regressor vector `x`, File A design matrix `X` (`220 x k`), residual degrees of freedom `df = 220 - k`, and File A residual variance `s²`:

`Var(CAR) = s² × [2 + x (X'X)⁻¹ x']`, with `SE(CAR) = √Var(CAR)`.

1. **Two-sided 5% significance cutoff (`± t_{0.975, df} × SE(CAR)`):** Minimum observed 2-day `abs(CAR)` required for `p < 0.05` (two-sided), reported both ex-ante at File A mean benchmark return and ex-post at actual event-day benchmark returns.
2. **80%-power ex-ante MDE (`± [t_{0.975, df} + t_{0.80, df}] × SE(CAR) ≈ ± 2.81 × SE(CAR)`):** True 2-day abnormal return magnitude required for an 80% probability of two-sided 5% detection. Any null finding is worded **`"no detectable effect"`** and paired with this 80%-power MDE.

### Pre-specified secondary models, collinearity caveat, and diagnostics

1. **Robustness 1 — Food-sector models (secondary):**
   - *(b1) Direct Food-sector benchmark (`N = 220`, `df = 218`):* `R_{DOLE,t} = alpha + beta_food * R_{food,t} + e_t`.
   - *(b2) Two-factor market + File-A-orthogonalized food model (`N = 220`, `df = 217`):* Freeze File A auxiliary OLS `R_{food,t} = -0.000479 + 0.3986 * R_{mkt,t} + R_{food,orth,t}` (`R² = 0.1757`) and fit `R_{DOLE,t} = alpha + beta_mkt * R_{mkt,t} + beta_{food,orth} * R_{food,orth,t} + e_t`.
2. **Robustness 2 — Earnings-announcement treatments `(c)` and `(c2)` (secondary):**
   - *(c) Shared earnings-dummy model (`N = 220`, `df = 217`):* Adds one shared `D_earn = 1` indicator across the four pre-open Form 6-K earnings days (`2023-03-07`, `2023-05-18`, `2023-08-17`, `2023-11-16`).
   - *(c2) Four separate single-day earnings indicators (`N = 220`, `df = 214`):* Includes four separate single-day indicators (`D_{2023-03-07}`, `D_{2023-05-18}`, `D_{2023-08-17}`, `D_{2023-11-16}`, all `0` during Feb 2024). **Why `(c2)` is required:** File A's four earnings moves have opposite signs (`+7.75%` on `2023-05-18` and `+2.38%` on `2023-08-17` vs. `-1.44%` on `2023-03-07` and `-7.34%` on `2023-11-16`), so one shared dummy cancels out (`delta_earn = +0.0034`, `t = 0.43`) and leaves the large earnings jumps inside `s`, whereas four separate single-day indicators absorb each jump while preserving contiguous calendar lags across all `N = 220` sessions.
3. **Lack of independence among `(a)`, `(b2)`, and `(c)`:**
   Because `beta_food_orth` (`+0.1408`, `t = 0.95`) and `delta_earn` (`+0.0034`, `t = 0.43`) are near zero, **models `(a)`, `(b2)`, and `(c)` are nearly identical** (File A residual correlations with `(a)` are `0.9979` for `(b2)` and `0.9996` for `(c)`). **Agreement among `(a)`, `(b2)`, and `(c)` is therefore not independent evidence**; genuine secondary contrast comes from `(b1)` and `(c2)`.
4. **Robustness 3 — Diagnostics across all models, GARCH(1,1) rule, and two-day empirical blocks:**
   - Report Ljung-Box (`lags 1, 5, 10`), Engle's ARCH-LM (`lags 1, 5`), Jarque-Bera, skewness, and excess kurtosis across all five models. Trigger GARCH(1,1) alongside OLS only if `ARCH-LM p < 0.10`.
   - *Descriptive two-day empirical blocks:* Use **all overlapping 2-day residual pairs (`219` pairs; `211` pairs for `(c2)` after omitting any pair containing an earnings day)** as the descriptive reference, and display **both non-overlapping pairings** beside it—Pairing 1 (`(1,2), (3,4), ...`; `110` pairs; `106` for `(c2)`) and Pairing 2 (`(2,3), (4,5), ...`; `109` pairs; `105` for `(c2)`). Report one-sided and two-sided (`abs(S_k) >= abs(CAR)`) tail counts for all three pairings in Phase 2.
5. **Secondary timing and upstream context checks:**
   - *Backward timing shift (`Day 0 = Thursday, Feb 8, 2024`, `Feb 8–9`):* Secondary 2-day window checking for pre-close visibility on untimed `dole.com/press`.
   - *Upstream `t_scope` context (`Tuesday, Feb 6, 2024`, `Day -3`):* Report the single-day `Day -3` abnormal return **as context only, not a test of the Dole recall**.

---

## Blinded File A baseline diagnostics summary (`2023-02-10` to `2023-12-26`)

All figures below come from `outputs/phase1_file_a_models_and_diagnostics.csv`, `outputs/phase1_file_a_top5_residuals_and_volume.csv`, and `outputs/phase1_file_a_summary.json` (`2023-12-26` close = `$12.32`; File A `N = 220` mean volume = `565,926` shares, median = `429,350` shares).

### 1. Parameters, 5% Significance Cutoffs, and 80%-Power MDEs

| Model | N (`df`) | `alpha` | Primary `beta` (`t`) | Secondary Coef (`t`) | `R²` (`Adj R²`) | Residual SD `s` | 2-Day `SE(CAR)` | **5% Significance Cutoff** | **80%-Power MDE** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| (a) Main OLS Market Model | `220` (`218`) | `+0.000274` | `0.5167` (`4.06`) | — | `0.0702` (`0.0659`) | `1.569%` | `2.229%` | **`±4.39%`** (`±$0.54/sh`) | **`±6.27%`** |
| (b1) Food-Sector Benchmark (1-Factor) | `220` (`218`) | `+0.000749` | `0.3437` (`2.51`) | — | `0.0281` (`0.0236`) | `1.604%` | `2.279%` | **`±4.49%`** | **`±6.41%`** |
| (b2) 2-Factor (Market + Orth. Food) | `220` (`217`) | `+0.000274` | `0.5167` (`4.06`) | `+0.1408` (`0.95`) | `0.0741` (`0.0655`) | `1.569%` | `2.229%` | **`±4.39%`** | **`±6.27%`** |
| (c) Market + Shared Earnings Dummy | `220` (`217`) | `+0.000208` | `0.5205` (`4.07`) | `+0.0034` (`0.43`) | `0.0710` (`0.0624`) | `1.572%` | `2.233%` | **`±4.40%`** | **`±6.28%`** |
| (c2) Market + 4 Separate Earnings Indicators | `220` (`214`) | `+0.000263` | `0.4596` (`4.01`) | 4 day indicators | `0.2820` (`0.2652`) | **`1.392%`** | `1.977%` | **`±3.90%`** | **`±5.56%`** |

*(Note on `(c2)`: the four single-day earnings indicators equal `-1.52%`, `+7.81%`, `+2.33%`, and `-7.35%`; within the 216 non-earnings sessions, `R_mkt` alone explains `R² = 0.0700`.)*

### 2. Residual Diagnostics and GARCH(1,1) Trigger Evaluation

| Model (`N = 220`) | Ljung-Box `p(1, 5, 10)` | ARCH-LM `p(1, 5)` | Jarque-Bera `JB` (`p`) | Skewness | Excess Kurtosis | GARCH Triggered (`p < 0.10`)? |
|---|---|---|---:|---:|---:|---|
| (a) Main OLS Market | `0.566`, `0.377`, `0.511` | `0.542`, `0.674` | `270.51` (`<0.0001`) | `-0.040` | `+5.432` | **NO** |
| (b1) Food-Sector 1F | `0.399`, `0.212`, `0.438` | `0.846`, `0.694` | `319.23` (`<0.0001`) | `-0.006` | `+5.901` | **NO** |
| (b2) 2-Factor Mkt+Food | `0.483`, `0.373`, `0.529` | `0.575`, `0.738` | `295.84` (`<0.0001`) | `-0.037` | `+5.681` | **NO** |
| (c) Market + Shared `D_earn` | `0.613`, `0.370`, `0.508` | `0.631`, `0.639` | `270.55` (`<0.0001`) | `-0.178` | `+5.421` | **NO** |
| (c2) Market + 4 Separate Indicators | `0.789`, `0.505`, `0.735` | `0.152`, `0.738` | `69.66` (`<0.0001`) | `-0.195` | `+2.729` | **NO** |

- **GARCH(1,1) outcome:** `ARCH-LM` p-values exceed `0.10` on every specification—including `(c2)` (`p(1) = 0.1524`, `p(5) = 0.7379`)—so **GARCH(1,1) is not triggered** and no GARCH model is estimated. *(Disclosure: physically deleting the four earnings rows to create a stitched 216-row vector across omitted calendar dates instead yields `ARCH-LM p(1) = 0.0955` and `p(5) = 0.6430`.)*

### 3. Descriptive Two-Day Empirical Block Cutoffs (Overlapping Reference + Both Non-Overlapping Pairings)

| Model | Overlapping Reference `q_2.5%` to `q_97.5%` (`M`) | **Overlapping 95% `abs(S_k)` Cutoff** | Non-Overlap 1 `q_2.5%` to `q_97.5%` (`M`) | **Non-Overlap 1 95% `abs(S_k)` Cutoff** | Non-Overlap 2 `q_2.5%` to `q_97.5%` (`M`) | **Non-Overlap 2 95% `abs(S_k)` Cutoff** |
|---|---|---|---|---|---|---|
| (a) Main OLS Market | `-4.33%` to `+3.92%` (`219`) | **`±4.08%`** | `-3.31%` to `+3.69%` (`110`) | **`±3.58%`** | `-4.47%` to `+4.03%` (`109`) | **`±4.34%`** |
| (b1) Food-Sector 1F | `-4.35%` to `+3.72%` (`219`) | **`±3.99%`** | `-3.55%` to `+3.19%` (`110`) | **`±3.35%`** | `-4.68%` to `+3.80%` (`109`) | **`±4.07%`** |
| (b2) 2-Factor Mkt+Food | `-4.35%` to `+3.93%` (`219`) | **`±4.07%`** | `-3.22%` to `+3.61%` (`110`) | **`±3.50%`** | `-4.59%` to `+4.01%` (`109`) | **`±4.40%`** |
| (c) Market + Shared `D_earn` | `-4.31%` to `+3.94%` (`219`) | **`±4.09%`** | `-3.29%` to `+3.71%` (`110`) | **`±3.58%`** | `-4.56%` to `+4.04%` (`109`) | **`±4.32%`** |
| (c2) Market + 4 Indicators | `-3.59%` to `+3.77%` (`211`) | **`±3.76%`** | `-3.04%` to `+3.40%` (`106`) | **`±3.30%`** | `-3.98%` to `+3.88%` (`105`) | **`±3.98%`** |

### 4. Five Largest Main OLS Residuals and Five Highest-Volume Days in File A

#### Five Largest Main OLS Residuals (Ranked by `abs(e_t)`)

| Rank | Date | Rel. Day | Raw `R_DOLE` | `R_mkt` | Main OLS Residual `e_t` | Volume | News / Primary-Source Check |
|---:|---|---:|---:|---:|---:|---:|---|
| `1` | `2023-05-18` | `-183` | `+8.30%` | `+1.01%` | **`+7.75%`** | `1,790,000` | Q1 2023 results furnished pre-open (`06:02 EDT`) on Form 6-K (`0001628280-23-018827`, opened on EDGAR). |
| `2` | `2023-11-16` | `-57` | `-7.36%` | `-0.09%` | **`-7.34%`** | `1,470,400` | Q3 2023 results furnished pre-open (`06:02 EST`) on Form 6-K (`0001857475-23-000035`, opened on EDGAR). |
| `3` | `2023-08-18` | `-120` | `-6.92%` | `+0.06%` | **`-6.98%`** | `1,676,800` | One session after Q2 2023 results (`2023-08-17` Form 6-K); SC 13G/A (`0001193125-23-219108`, filed `2023-08-23` by Bruce C. Taylor / Taylor Fresh Foods, opened on EDGAR) has event date `August 18, 2023` and reports `4.4%` ownership, does not say when shares were sold, and shows no link to the price drop. |
| `4` | `2023-10-23` | `-75` | `+3.96%` | `-0.21%` | **`+4.04%`** | `478,300` | Company-specific news **not found** (checked SEC EDGAR `CIK 0001857475` and Google web news for Oct 20–23, 2023). |
| `5` | `2023-03-09` | `-232` | `+2.69%` | `-2.00%` | **`+3.70%`** | `429,400` | Two sessions after Q4 2022 results (`2023-03-07` Form 6-K, opened on EDGAR) on a `-2.00%` bank-selloff market day; standalone Mar 9 Dole news **not found** (checked EDGAR and Google web news). |

#### Five Highest-Volume Days in File A

| Rank | Date | Rel. Day | Volume | vs. File A Mean (`565,926`) | Raw `R_DOLE` | Main OLS Residual `e_t` | News / Primary-Source Check |
|---:|---|---:|---:|---:|---:|---:|---|
| `1` | `2023-06-23` | `-159` | **`10,957,000`** | `19.36x` | `-2.13%` | `-1.74%` | **2023 FTSE Russell US Indexes annual reconstitution** effective at market close on Fri Jun 23, 2023 (verified on opened LSEG/FTSE Russell schedule release; zero Dole EDGAR filings). |
| `2` | `2023-12-13` | `-39` | **`1,954,900`** | `3.45x` | `+4.06%` | `+3.23%` | Dole `$0.08/sh` Q3 2023 **ex-dividend date** (verified on opened `2023-11-16` Form 6-K and Yahoo record) on Dec 2023 FOMC day (`R_mkt = +1.56%`). |
| `3` | `2023-05-18` | `-183` | **`1,790,000`** | `3.16x` | `+8.30%` | `+7.75%` | Q1 2023 financial results on Form 6-K (`0001628280-23-018827`, opened on EDGAR). |
| `4` | `2023-08-18` | `-120` | **`1,676,800`** | `2.96x` | `-6.92%` | `-6.98%` | Day after Q2 2023 results (`2023-08-17`); SC 13G/A (`0001193125-23-219108`, opened on EDGAR) has event date `August 18, 2023` and reports `4.4%` ownership by Bruce C. Taylor / Taylor Fresh Foods, does not say when shares were sold, and shows no link to the price drop. |
| `5` | `2023-05-31` | `-175` | **`1,625,400`** | `2.87x` | `+0.07%` | `+0.35%` | Month-end close coinciding with MSCI May 2023 Index Review effective date (search summary only; `msci.com` not opened directly; Dole-specific news **not found** on EDGAR or Google web search). |

---

## Pre-specified Phase 2 deliverables, tables, and figure

Once `"Freeze approved"` is received, this file will be stamped `FROZEN` **before** pulling File B (`2023-12-27` to `2024-02-29`). Phase 2 will produce `outputs/dole_event_results.csv`, `outputs/dole_car_plot.png`, and `outputs/DOLE_Case_Study_Memo.md` containing the following exact tables and figure:

1. **Table 1 — Disclosure Chronology and Competing-News Screen (`Feb 1` to `Feb 14, 2024`):** Timestamp/date verification status, relative-day mapping (`Day -3` Feb 6 `t_scope`; `Day -1` Feb 8 untimed `dole.com` & `8:16 PM ET` Business Wire; `Day 0` Feb 9 FDA/CFIA postings; `Day +1` Mon Feb 12), and category-wide recall crowd (`17 others plus Dole`).
2. **Table 2 — Daily Price, Return, Benchmark, and Volume Arithmetic (`Day -3` [`2024-02-06`] through `Day +2` [`2024-02-13`]):** Auditable daily `Prev Close`, `Close`, `Dividend`, `R_DOLE`, `R_mkt`, `R_food`, `R_food_orth`, predicted return, daily `AR_t` (with 1-day forecast `SE` and `t`-stat across models, reporting `Feb 6` [`Day -3`] as upstream context only, not a test of the Dole recall), and daily share volume vs. File A mean (`565,926`) and median (`429,350`).
3. **Table 3 — Primary Event-Window Inference (`CAR[0,+1]`, `Fri Feb 9` and `Mon Feb 12, 2024`) Across Frozen File A Models `(a)`, `(b1)`, `(b2)`, `(c)`, and `(c2)`:** `CAR[0,+1]`, exact forecast `SE(CAR)`, actual-return two-sided 5% significance cutoff, 80%-power MDE, `t`-stat, two-sided `p`-value, and 95% CI, evaluated under the primary decision rule resting on Model `(a)`.
4. **Table 4 — Secondary Timing-Shift Inference (`Day 0 = Thu Feb 8, 2024`, `CAR[-1,0]` over `Thu Feb 8` and `Fri Feb 9, 2024`) Across All Five Frozen File A Models:** Full parametric inference mirroring Table 3.
5. **Table 5 — Descriptive Two-Day Empirical Block Tail Counts Across All Three Pairings:** One-sided (`S_k <= CAR` and `S_k >= CAR`) and two-sided (`abs(S_k) >= abs(CAR)`) tail counts and proportions for `CAR[0,+1]` and `CAR[-1,0]` across (i) all overlapping pairs (`219`; `211` for `(c2)`), (ii) Non-Overlapping Pairing 1 (`110`; `106` for `(c2)`), and (iii) Non-Overlapping Pairing 2 (`109`; `105` for `(c2)`).
6. **Figure 1 (`outputs/dole_car_plot.png`) — Two-Panel Event-Window Trajectory (`Day -5` [`2024-02-02`] to `Day +5` [`2024-02-16`]):**
   - *Top panel:* Cumulative abnormal returns (`CAR[-5, t]`, %) across the frozen File A specifications with shaded `[0, +1]` primary window (`Feb 9` & `Feb 12`), callout markers for `Feb 5/6` Rizo-Lopez `t_scope` (`Day -3`), `Feb 8` peer recalls / untimed `dole.com` / `8:16 PM ET` Business Wire (`Day -1`), `Feb 9` FDA/CFIA postings (`Day 0`), and `Feb 13` U.S. CPI (`Day +2`), plus a summary box for Model `(a)` `CAR[0,+1]`.
   - *Bottom panel:* Daily `DOLE` NYSE share volume (thousands) across `Day -5` to `Day +5` plotted against File A mean (`565.9k`) and median (`429.4k`) reference lines.

## Data access and blinding rules

- **Blinding cutoff:** File A ends strictly on **`2023-12-26`** (`Day -31`, 11 NYSE sessions before `t_incident = 2024-01-11`). **File B starts `2023-12-27`** and remains untouched until `"Freeze approved"`.
- **Provenance & limitations:** Recorded in `data/data_provenance.md` (Yahoo Finance v8 JSON as sole price/volume vendor cross-checked against opened SEC Form 6-K dividends; web-only news screening without Factiva/LexisNexis/Bloomberg).
