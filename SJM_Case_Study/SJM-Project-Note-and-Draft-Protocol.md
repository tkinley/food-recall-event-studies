# The J.M. Smucker Company only: project note and draft protocol

Kinley Tenzin | **FROZEN — 2026-12-26 16:19:48 CT (4:19:48 PM CT)**

Scope: The J.M. Smucker Company (NYSE: `SJM`, SEC CIK `0000091419`) and its May 20, 2022 voluntary recall of select Jif peanut butter products manufactured at its Lexington, Kentucky facility due to *Salmonella* Senftenberg contamination. No other company's returns are analyzed. **Blinding rule: File A covers `2021-05-26` to `2022-04-07` (`220` estimation sessions, plus only the earlier close needed for the first return), and File B covers `2022-04-08` to `2022-05-31` only (`Day -30` to `Day +5`)—nothing after `2022-05-31` may be downloaded, and no File B prices may be downloaded until `"Freeze approved"`.** Because the May 2022 Jif recall was a widely reported national event, true blinding to its prominence and qualitative history is limited; **Dole plc's frozen model set and diagnostic rules are reused**, with two pre-File-B adaptations: (i) adding a five-day secondary window (`CAR[0,+4]`, May 23–27, 2022) because a large manufacturer recall may take longer to price in, and (ii) sharing the headline test on `CAR[0,+1]` between market model `(a)` and food-stock model `(b1)` after File A showed `(a)` explains `0.05%` of `SJM`'s daily returns versus `47%` for `(b1)` (see *"Departure from Dole's rules"* below). Chronology links and search logs are in `SJM-Timeline-and-News-Log.xlsx`, and the blinding/exposure audit is in `data/data_provenance.md`.

## Where the case stands

**Recommendation: apply the frozen File A models, unconditional-variance secondary GARCH(1,1) checks, and co-headline `(a)` & `(b1)` decision rule below to File B (`2022-04-08` to `2022-05-31`) without refitting.**

| Question in the roadmap | Finding | Status |
|---|---|---|
| Verified issuer identity & SIC benchmark overlap? | **The J. M. Smucker Company** (`NYSE: SJM`, `CIK 0000091419`, Ohio corporation, April 30 fiscal year-end, **SIC `2033`**: *Canned, Fruits, Veg, Preserves, Jams & Jellies*). Kenneth French 48-Industry `"Food Products"` (`Food`) includes **SIC `2030–2039`**, so Smucker is itself part of the value-weighted Food Products benchmark, which would slightly hide any effect in `(b1)` and `(b2)`. | Verified on opened SEC EDGAR JSON & `Siccodes48.zip` |
| Were there earlier public links between Jif and the outbreak before May 20, 2022? | **Not found** across the opened FDA outbreak page (earliest entry dated `May 20, 2022`), opened FDA recall page (`May 20, 2022`), opened *Food Safety News* May 21 report, opened SEC EDGAR `CIK 0000091419` filings, and Google web searches (`May 13–19, 2022`). Subscription archives and social media were not checked. | Not found in sources checked |
| When did Smucker, FDA, and CDC first announce? | **FDA's initial outbreak and recall entries are dated Friday, `May 20, 2022` with no posting clock time** (WGS matched a `2010` Lexington environmental sample). **Smucker's PR Newswire release (`301552366`) went out on Friday, May 20, 2022 at `9:40 PM ET` (`21:40 ET`)**, after the 4:00 PM ET NYSE close, recalling ~50 Jif SKUs (lot codes `1274425–2140425`, first 7 digits ending `425`, Lexington, KY plant) and suspending Lexington Jif production. **CDC's first posting is dated Saturday, `May 21, 2022`, naming Jif, with no clock time** (`14` illnesses, `2` hospitalizations across `12` states; `4` of `5` interviewed patients named Jif, verified on `archive.cdc.gov/www_cdc_gov/salmonella/senftenberg-05-22/details.html`). *Food Safety News* published Sat May 21 (`1:22 PM ET`); CFIA published Canada's recall Sun May 22. | PRN (`9:40 PM ET`), FDA (`May 20`, untimed), CDC archive (`May 21`, untimed), FSN & CFIA verified on opened pages |
| What is primary `Day 0` and what are the secondary windows? | **Primary `Day 0` = Monday, May 23, 2022** (`CAR[0,+1]` = **Mon May 23 and Tue May 24**). **Secondary Check 1:** **`May 20` and `May 23` (`CAR[-1,0]`)**, in case FDA news became public before Friday's 4:00 PM ET close. **Secondary Check 2:** **`CAR[0,+4]` (`Mon May 23` to `Fri May 27`, 5 sessions)**, because a large recall may take longer to price in (**Cases 1 and 2 did not have this check**). | Pre-specified |
| What happened in later updates and the next earnings release (through June 10)? | FDA's master table lists **19 downstream ingredient-customer recalls between May 21 and June 8** (`20` through June 21), and FDA/CDC updated the outbreak on **May 26 (`Day +3`)** (`16` cases; `9` of `9` naming a brand ate Jif). Smucker filed **0 Form 8-Ks in May 2022**. Its **next earnings release (FY22 Q4 Form 8-K, Tue June 7 at `7:15 AM ET`, `Day +10`)** recorded a **`$52.3 million` FY22 recall reserve** (`$49.8 million` insurance receivable in the June 16 Form 10-K) and guided to a **`~2%` net sales and `$0.90` adjusted EPS headwind in FY23** (`~$125.0 million` pre-tax net impact in the 10-K). On **Fri June 10 (`4:11 PM ET` after close, `Day +13`)**, an Item 7.01 Form 8-K announced immediate restart of Lexington Jif production and reaffirmed June 7 guidance. | Verified on opened FDA pages & opened SEC Form 8-K / 10-K filings |
| Competing news, dividends, and Form 4 trades (`May 16–31, 2022`)? | **0 Smucker corporate SEC filings** (`Mar 4`–`Jun 6, 2022`) and **0 insider Form 4 trades dated May 20–27, 2022** (verified across all 2022–2023 Form 3/4/5 XMLs; pre-earnings blackout ahead of June 7). Quarterly `$0.99/share` dividend rate (verified in opened Q1 FY23 Form 10-Q) had record date **Fri May 13 (`Day -6`)** and payment date **Wed June 1 (`Day +6`)** per `investors.jmsmucker.com` metadata and search snippet (`nasdaq.com` copy left unopened to avoid stock quotes; implied NYSE T+2 ex-date **Thu May 12, `Day -7`**, outside May 16–31, to verify on price pull). Packaged-food peers **Hormel (`HRL`)**, Campbell (`CPB`), Conagra (`CAG`), and General Mills (`GIS`) had **0 corporate SEC filings** in May 16–31 (`Kraft Heinz` and `TreeHouse` routine filings only). Macro events: Walmart/Target retail margin selloff (`May 17–18`, `Days -4, -3`), FOMC minutes (`May 25, 2:00 PM ET`, `Day +2`), U.S. GDP/PCE (`May 26–27, 8:30 AM ET`, `Days +3, +4`), Memorial Day closure (`Mon May 30`). | EDGAR filings verified; dividend ex-date pending price pull; non-EDGAR news not found in regulatory/web screen |

## Study limits to state upfront

1. **Company-caused and financially large (cause and size cannot be separated).** Unlike Cases 1 and 2—which were limited-scope downstream recalls caused by outside suppliers—Smucker's Jif recall originated inside Smucker's own Lexington, Kentucky facility and halted shipments on a flagship brand (`$52.3 million` FY22 reserve and `~$125.0 million` / `$0.90` adjusted EPS estimated FY23 impact). Because **this recall is both company-caused and large, the case cannot separate cause from size**.
2. **Limited blinding on a widely reported event.** Because the May 2022 Jif recall is well known, blinding to the event's prominence is limited (an explicit `Exposure log` is maintained in `data/data_provenance.md`). To limit specification discretion, **Dole's frozen model set and diagnostic rules were locked before any price download** (`backups/SJM_Protocol_pre_FileA.md`), and the post-File-A, pre-File-B change to share the headline between `(a)` and `(b1)` (while also reporting `(a)` with Dole's wording for cross-case comparison) is disclosed under *"Departure from Dole's rules"*.
3. **Smucker is a constituent of the Food Products benchmark (`SIC 2033`).** Because Smucker (`SIC 2033`) belongs to Kenneth French's value-weighted 48-Industry `"Food Products"` (`SIC 2030–2039`) portfolio, `R_food` partially includes Smucker's own return, slightly attenuating any abnormal return in `(b1)` and `(b2)`. Co-headline model `(a)` uses the broad U.S. market (`R_mkt`), where Smucker's weight is negligible, whereas co-headline model `(b1)` and check model `(b2)` are subject to this slight constituent attenuation.
4. **Untimed May 20 FDA entries and single-vendor / open-web constraints.** FDA's May 20 outbreak and recall entries show no posting clock time (whereas CDC's first posting on `archive.cdc.gov` is dated Saturday, May 21, 2022, also with no clock time), motivating Secondary Check 1 (`May 20` and `May 23`). As in Cases 1 and 2, equity prices and volume come from Yahoo Finance v8 JSON only (with dividends cross-checked against SEC filings), and news checks lack Factiva, LexisNexis, and Bloomberg.

## Specification and decision rule

| Choice | Pre-specified setting |
|---|---|
| Outcome | `SJM` daily simple total return (`R_{SJM,t} = (P_t * split_t + Div_t) / P_{t-1} - 1`), cross-checked against Yahoo `Adj Close` ratios and SEC dividend disclosures |
| Co-headline benchmark 1 (`(a)`) | Broad U.S. market daily value-weighted total return (`R_mkt = (Mkt-RF + RF) / 100` from Kenneth French `F-F_Research_Data_Factors_daily`) |
| Co-headline benchmark 2 (`(b1)`) | Kenneth French 48-Industry `"Food Products"` (`Food`) daily value-weighted total return (`R_food = Food / 100`; includes `SIC 2033`) |
| Primary `Day 0` & main window | **Monday, May 23, 2022**; primary outcome **`CAR[0,+1]`** summed over **Mon May 23 (`Day 0`) and Tue May 24, 2022 (`Day +1`)** |
| Secondary check 1 (backward shift) | **`CAR[-1,0]` over Fri May 20 (`Day -1`) and Mon May 23, 2022 (`Day 0`)**, in case news was public before Friday's 4:00 PM ET close |
| Secondary check 2 (5-day window) | **`CAR[0,+4]` over Mon May 23 through Fri May 27, 2022 (`Days 0` to `+4`, 5 sessions)**, because a large recall may take longer to price in (**Cases 1 and 2 did not have this check**) |
| Estimation period (File A) | `Days -250` to `-31` relative to `2022-05-23`: **`2021-05-26` to `2022-04-07`, exact `220` NYSE sessions** (**File B = `2022-04-08` to `2022-05-31` only**, `Day -30` to `Day +5`; nothing later may be downloaded) |
| Co-headline OLS models `(a)` & `(b1)` | Ordinary least squares (`N = 220`, `df = 218`): `(a)` `R_{SJM,t} = alpha + beta_mkt * R_{mkt,t} + e_t` and `(b1)` `R_{SJM,t} = alpha + beta_food * R_{food,t} + e_t` |
| Test direction & null wording | Two-sided (`alpha = 0.05`). If neither `(a)` nor `(b1)` is significant, the result is worded **`"no detectable effect"`** and reported with both **80%-power MDEs**. |
| File A earnings dates (`D_earn`) | All four File A Form 8-K (`Item 2.02`) earnings sessions verified on EDGAR (`2021-06-03`, `2021-08-26`, `2021-11-23`, `2022-03-01`; all ~`7:15–7:16 AM ET` pre-open): kept in `(a)` and `(b1)`, shared dummy `D_earn` in `(c)` (`df = 217`), and four separate single-day indicators in `(c2)` (`df = 214`) |
| Missing returns | Reported, never filled with zero (`0` missing returns, `0` splits, and `0` zero-return sessions in File A; all three `$0.99/share` dividends verified against opened SEC Form 10-Q filings) |

> **Decision rule:**
> "Two tests share the headline, both on CAR[0,+1], May 23 and 24, two-sided 5%: model (a), the market model, and model (b1), the food-stock model.
> - Both significant, same sign: 'detectable loss' or 'detectable gain'.
> - Neither significant: 'no detectable effect', with both MDEs.
> - Only (b1) significant: 'mixed: SJM moved differently from food stocks, but the market-model test finds no detectable effect'.
> - Only (a) significant: 'mixed: the market-model test finds an effect, but SJM did not move detectably differently from food stocks'.
> - Both significant, opposite signs: 'mixed: the two tests disagree on direction'.
> If both are significant with the same sign but (b2) or (c2) is not, add 'but not robust'. All other models, windows and GARCH checks are secondary and cannot change the conclusion. For the comparison with Cases 1 and 2, model (a) is also reported with Dole's wording."

### Departure from Dole's rules

The decision rule was changed after seeing File A and before downloading any File B price, because on File A model `(a)` explains `0.05%` (`R² = 0.0005`) of `SJM`'s daily returns and `(b1)` explains `47%` (`R² = 0.4703`). Benchmark returns for May 23–24, 2022 were already known from Case 1 (market `+1.75%`, `-1.21%`; food `+1.41%`, `+1.41%`), so `(b1)`'s `CAR[0,+1]` will be about `3.0` percentage points below `(a)`'s whatever `SJM` did. That is why neither test decides alone.

### Forecast variance, 5% significance cutoff, and 80%-power MDE

For an `L`-day event window (`L = 2` for `CAR[0,+1]` and `CAR[-1,0]`; `L = 5` for `CAR[0,+4]`) with summed regressor vector `x_L = sum_{t=1}^{L} x_t`, File A design matrix `X` (`220 x k`), residual degrees of freedom `df = 220 - k`, and File A residual variance `s²`:

`Var(CAR_L) = s² × [L + x_L (X'X)⁻¹ x_L']`, with `SE(CAR_L) = √Var(CAR_L)`.

1. **Two-sided 5% significance cutoff (`± t_{0.975, df} × SE(CAR_L)`):** Minimum observed `abs(CAR_L)` required for `p < 0.05` (two-sided), reported both ex-ante at File A mean benchmark return and ex-post at actual event-day benchmark returns.
2. **80%-power MDE (`± [t_{0.975, df} + t_{0.80, df}] × SE(CAR_L) ≈ ± 2.81 × SE(CAR_L)`):** Smallest true `L`-day effect the test would detect 80% of the time at two-sided 5% significance. Any null finding is worded **`"no detectable effect"`** and paired with this 80%-power MDE.

### Co-headline food model, robustness models, diagnostics, and empirical block checks

1. **Food-sector models (co-headline `(b1)` and robustness check `(b2)`; subject to `SIC 2033` constituent attenuation):**
   - *(b1) Direct Food-sector benchmark (`N = 220`, `df = 218`, co-headline test with `(a)`):* `R_{SJM,t} = alpha + beta_food * R_{food,t} + e_t`.
   - *(b2) Two-factor market + File-A-orthogonalized food model (`N = 220`, `df = 217`, secondary robustness check):* Freeze File A auxiliary OLS `R_{food,t} = +0.000202 + 0.2621 * R_{mkt,t} + R_{food,orth,t}` (`t = 5.15`, `R² = 0.1083`, never refitted on File B) and fit `R_{SJM,t} = alpha + beta_mkt * R_{mkt,t} + beta_{food,orth} * R_{food,orth,t} + e_t`.
2. **Robustness 2 — Earnings-announcement treatments `(c)` and `(c2)` (secondary):**
   - *(c) Shared earnings-dummy model (`N = 220`, `df = 217`):* Adds one shared `D_earn = 1` indicator across the four verified File A pre-open Form 8-K earnings days (`2021-06-03` [`Day -245`], `2021-08-26` [`Day -186`], `2021-11-23` [`Day -124`], `2022-03-01` [`Day -58`]; `0` during May 20–27, 2022).
   - *(c2) Four separate single-day earnings indicators (`N = 220`, `df = 214`):* Includes `D_{2021-06-03}`, `D_{2021-08-26}`, `D_{2021-11-23}`, and `D_{2022-03-01}` separately so opposite-signed quarterly earnings surprises cannot cancel out while preserving contiguous calendar lags across all `220` sessions (disclosing the row-deleted `N = 216` `ARCH-LM p(1)` alongside it, as in Dole).
   - *Residual correlations and robustness checks:* Under the decision rule, `(a)` and `(b1)` share the headline, `(b2)` (`corr = 0.6789 < 0.99`) and `(c2)` (`corr = 0.8839 < 0.99`) are the two robustness check models evaluated when `(a)` and `(b1)` are both significant with the same sign, and `(c)` (`corr = 0.9987 >= 0.99`) nearly duplicates `(a)` and is reported as a secondary model only.
3. **Robustness 3 — File A residual diagnostics, GARCH(1,1) trigger, and empirical blocks:**
   - Report Ljung-Box (`lags 1, 5, 10`), Engle's ARCH-LM (`lags 1, 5`), Jarque-Bera, skewness, and excess kurtosis across all five models on File A, plus a table of the **five largest Main OLS residuals** and **five highest-volume days** in File A with primary-source news checks.
   - **GARCH(1,1) trigger rule:** Fit a GARCH(1,1) conditional-variance check alongside OLS if and only if `ARCH-LM p < 0.10` on File A. **GARCH checks use the File A unconditional variance for all event windows and do not update variance with File B data.** All GARCH checks are secondary and cannot change the conclusion.
   - **Two-day empirical blocks (for `CAR[0,+1]` and `CAR[-1,0]`):** Same as Dole—use **all overlapping two-day File A residual pairs (`219` pairs; `211` earnings-free pairs for `(c2)` after omitting any pair containing an earnings day)** as the descriptive reference, and report **both non-overlapping pairings** beside it (`110`/`106` and `109`/`105`), giving one-sided and two-sided (`abs(S_k) >= abs(CAR)`) tail counts in Phase 2.
   - **Five-day overlapping empirical blocks (for `CAR[0,+4]`):** Sum contiguous five-session File A residual blocks `S_{5,i} = sum_{j=0}^{4} e_{i+j}` across **all overlapping five-day blocks (`216` blocks; `196` earnings-free blocks for `(c2)` after omitting any five-day block containing one of the four File A earnings sessions)**, reporting File A `2.5%` / `97.5%` quantiles, `95%` `abs(S_{5,i})` cutoffs, and Phase 2 one-sided and two-sided tail counts.

---

## Blinded File A baseline diagnostics summary (`2021-05-26` to `2022-04-07`)

All figures below come from `data/file_a_pull_summary.json`, `outputs/phase1_file_a_models_and_diagnostics.csv`, `outputs/phase1_file_a_garch_diagnostics.csv`, `outputs/phase1_file_a_top5_residuals_and_volume.csv`, and `outputs/phase1_file_a_summary.json`.

- **File A validation (`2021-05-26` to `2022-04-07`, `N = 220` estimation sessions + `2021-05-25` prior close `$135.29`; `2022-04-07` close `$137.34`):** `0` post-`2022-04-07` rows downloaded; `0` missing values; `0` duplicate dates; `0` zero-return sessions; `0` stock splits; and all three File A `$0.99/share` dividends (`2021-08-12`, `2021-11-10`, `2022-02-10`) verified against opened SEC Form 10-Q equity statements (`0000091419-21-000083`, `0000091419-21-000107`, `0000091419-22-000017`) and opened declaration releases (`2021-07-08` Smucker IR, `2021-10-22` PR Newswire `301406890`, `2022-01-21` PR Newswire `301466001`).
- **Pre-event `SJM` daily share volume (`N = 220`):** Mean = **`807,043` shares**, median = **`722,700` shares** (`SD = 318,884`; IQR `586,950`–`924,175`; range `326,700`–`2,006,600`).

### 1. OLS Parameters, 2-Day and 5-Day 5% Cutoffs, and 80%-Power MDEs (at File A Mean Returns)

| Model | N (`df`) | `alpha` | Primary `beta` (`t`) | Secondary Coef (`t`) | `R²` (`Adj R²`) | Residual SD `s` | 2-Day `SE` | **2-Day 5% Cutoff** | **2-Day 80% MDE** | 5-Day `SE` | **5-Day 5% Cutoff** | **5-Day 80% MDE** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| (a) Main OLS Market Model | `220` (`218`) | `+0.000264` | `-0.0283` (`-0.33`) | — | `0.0005` (`-0.0041`) | `1.309%` | `1.86%` | **`±3.67%`** | **`±5.23%`** | `2.96%` | **`±5.84%`** | **`±8.33%`** |
| (b1) Food-Sector Benchmark (1-Factor) | `220` (`218`) | `-0.000038` | `+1.0925` (`13.91`) | — | `0.4703` (`0.4679`) | `0.953%` | `1.35%` | **`±2.67%`** | **`±3.81%`** | `2.16%` | **`±4.25%`** | **`±6.07%`** |
| (b2) 2-Factor (Market + Orth. Food) | `220` (`217`) | `+0.000264` | `-0.0283` (`-0.48`) | `+1.2383` (`15.93`) | `0.5393` (`0.5350`) | `0.891%` | `1.27%` | **`±2.49%`** | **`±3.56%`** | `2.01%` | **`±3.97%`** | **`±5.67%`** |
| (c) Market Model + Shared Earnings Dummy | `220` (`217`) | `+0.000357` | `-0.0344` (`-0.40`) | `-0.0050` (`-0.76`) | `0.0031` (`-0.0061`) | `1.311%` | `1.86%` | **`±3.67%`** | **`±5.24%`** | `2.96%` | **`±5.84%`** | **`±8.34%`** |
| (c2) Market + 4 Separate Earnings Indicators | `220` (`214`) | `+0.000373` | `-0.0756` (`-0.98`) | 4 separate indicators | `0.2191` (`0.2008`) | `1.168%` | `1.66%` | **`±3.27%`** | **`±4.67%`** | `2.64%` | **`±5.21%`** | **`±7.44%`** |

*(Note on `(c2)`: the four single-day earnings indicators equal `+1.36%` on `2021-06-03`, `-2.73%` on `2021-08-26`, `+5.65%` on `2021-11-23`, and `-6.41%` on `2022-03-01`; within the `216` non-earnings sessions, `R_mkt` alone explains `R² = 0.0045`.)*

### 2. File A Residual Correlations with Model `(a)` and Role in the Decision Rule

| Model | File A Residual Correlation with `(a)` | Below `0.99`? | **Role Under Frozen Decision Rule** |
|---|---:|---|---|
| `(b1)` Food-Sector 1-Factor | `0.7204` | Yes | **Co-headline test (with `(a)`)** |
| `(b2)` 2-Factor (Market + Orth. Food) | **`0.6789`** | **Yes (`< 0.99`)** | **Robustness check (when `(a)` & `(b1)` agree)** |
| `(c)` Market + Shared `D_earn` | **`0.9987`** | **No (`>= 0.99`)** | **Secondary only (near-duplicate of `(a)`)** |
| `(c2)` Market + 4 Separate Earnings Indicators | `0.8839` | Yes | **Robustness check (when `(a)` & `(b1)` agree)** |

- **Role summary:** `(a)` and `(b1)` share the headline conclusion on `CAR[0,+1]`; `(b2)` and `(c2)` serve as the `"but not robust"` check when `(a)` and `(b1)` are both significant with the same sign; `(c)` is secondary only (`corr(e_a, e_c) = 0.9987 >= 0.99` because opposite-signed quarterly earnings surprises cancel out).

### 3. Residual Diagnostics and Triggered Secondary GARCH(1,1) Baseline Fits

| Model (`N = 220`) | Ljung-Box `p(1, 5, 10)` | ARCH-LM `p(1)` | ARCH-LM `p(5)` | Jarque-Bera `JB` (`p`) | Skewness | Excess Kurtosis | GARCH Triggered (`p < 0.10`)? |
|---|---|---:|---:|---:|---:|---:|---|
| (a) Main OLS Market | `0.5330`, `0.5522`, `0.6142` | `0.0096` | `0.1224` | `91.24` (`<0.0001`) | `-0.212` | `+3.126` | **YES** |
| (b1) Food-Sector 1F | `0.5057`, `0.5789`, `0.5255` | `0.3053` | `0.6586` | `650.86` (`<0.0001`) | `-0.229` | `+8.414` | **NO** |
| (b2) 2-Factor Mkt+Food | `0.1676`, `0.2300`, `0.4304` | `0.0871` | `0.6246` | `1848.51` (`<0.0001`) | `-0.756` | `+14.120` | **YES** |
| (c) Market + Shared `D_earn` | `0.5991`, `0.4934`, `0.5947` | `0.0185` | `0.1849` | `87.15` (`<0.0001`) | `+0.013` | `+3.083` | **YES** |
| (c2) Market + 4 Separate Indicators | `0.4669`, `0.6311`, `0.5803` | `0.3566` | `0.0166` | `0.40` (`0.8172`) | `-0.076` | `+0.144` | **YES** |

- **GARCH(1,1) outcome:** `ARCH-LM` falls below `0.10` on `(a)` (`p(1) = 0.0096`), `(b2)` (`p(1) = 0.0871`), `(c)` (`p(1) = 0.0185`), and `(c2)` (`p(5) = 0.0166`; row-deleted `N = 216` gives `p(1) = 0.0798`, `p(5) = 0.0486`), and does **not** trigger on `(b1)` (`p(1) = 0.3053`, `p(5) = 0.6586`). Triggered GARCH(1,1) specifications use the **File A unconditional variance** for all event windows (without updating on File B) and are reported as secondary checks only:

| Triggered Secondary GARCH(1,1) Spec (`N = 220`) | Mean `alpha` | Primary `beta` | Secondary Coef | `omega` (`%^2`) | `alpha_1` | `beta_1` | Uncond. SD | Std-Resid `ARCH p(1, 5)` | Uncond.-Var. 2-Day `5% Cutoff` (`80% MDE`) | Uncond.-Var. 5-Day `5% Cutoff` (`80% MDE`) |
|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| (a) Main Market — GARCH(1,1) | `+0.000601` | `-0.0493` | — | `0.5185` | `0.2451` | `0.4667` | `1.341%` | `0.612`, `0.940` | `±3.73%` (`±5.33%`) | `±5.93%` (`±8.48%`) |
| (b2) 2-Factor Mkt+Food — GARCH(1,1) | `+0.000366` | `-0.0498` | `+1.2039` | `0.7134` | `0.0888` | `0.0000` | `0.885%` | `0.952`, `0.993` | `±2.46%` (`±3.52%`) | `±3.92%` (`±5.60%`) |
| (c) Market + Shared `D_earn` — GARCH(1,1) | `+0.000602` | `-0.0491` | `-0.0014` | `0.5318` | `0.2485` | `0.4558` | `1.341%` | `0.624`, `0.932` | `±3.73%` (`±5.33%`) | `±5.93%` (`±8.48%`) |
| (c2) Market + 4 Indicators — GARCH(1,1) | `+0.000281` | `-0.0628` | 4 separate indicators | `0.0822` | `0.0274` | `0.9120` | `1.165%` | `0.838`, `0.157` | `±3.25%` (`±4.64%`) | `±5.17%` (`±7.38%`) |

### 4. Descriptive Empirical Block Cutoffs (2-Day and 5-Day Windows)

| Model | 2-Day Overlapping `q_2.5%` to `q_97.5%` (`M`) | **2-Day Ov. 95% `abs(S_k)`** | 2-Day Non-Ov. 1 `95% abs(S_k)` (`M`) | 2-Day Non-Ov. 2 `95% abs(S_k)` (`M`) | 5-Day Overlapping `q_2.5%` to `q_97.5%` (`M`) | **5-Day Ov. 95% `abs(S_5,k)`** |
|---|---|---:|---:|---:|---|---:|
| (a) Main OLS Market | `-3.36%` to `+2.94%` (`219`) | **`±3.20%`** | `±3.11%` (`110`) | `±3.25%` (`109`) | `-5.52%` to `+4.40%` (`216`) | **`±4.75%`** |
| (b1) Food-Sector 1F | `-2.15%` to `+2.76%` (`219`) | **`±2.59%`** | `±2.09%` (`110`) | `±2.77%` (`109`) | `-3.96%` to `+3.77%` (`216`) | **`±3.92%`** |
| (b2) 2-Factor Mkt+Food | `-2.20%` to `+2.16%` (`219`) | **`±2.24%`** | `±2.09%` (`110`) | `±2.39%` (`109`) | `-3.49%` to `+3.54%` (`216`) | **`±3.58%`** |
| (c) Market + Shared `D_earn` | `-3.38%` to `+2.96%` (`219`) | **`±3.33%`** | `±3.23%` (`110`) | `±3.31%` (`109`) | `-5.50%` to `+4.43%` (`216`) | **`±4.90%`** |
| (c2) Market + 4 Indicators | `-3.32%` to `+2.70%` (`211`) | **`±3.00%`** | `±2.93%` (`106`) | `±2.99%` (`105`) | `-4.71%` to `+4.24%` (`196`) | **`±4.31%`** |

### 5. Five Largest Main OLS Residuals and Five Highest-Volume Days in File A

#### Five Largest Main OLS Residuals (Ranked by `abs(e_t)`)

| Rank | Date | Rel. Day | Raw `R_SJM` | `R_mkt` | `R_food` | Main OLS Residual `e_t` | Volume | News / Primary-Source Check |
|---:|---|---:|---:|---:|---:|---:|---:|---|
| `1` | `2022-03-01` | `-58` | `-6.26%` | `-1.55%` | `-0.41%` | **`-6.33%`** | `1,865,300` | FY 2022 Q3 results furnished pre-open (`07:16 EST`) on Form 8-K (`0000091419-22-000015`) and Q3 Form 10-Q (`0000091419-22-000017`), verified on opened SEC EDGAR filings. |
| `2` | `2021-11-23` | `-124` | `+5.69%` | `-0.01%` | `+0.70%` | **`+5.66%`** | `2,006,600` | FY 2022 Q2 results furnished pre-open (`07:15 EST`) on Form 8-K (`0000091419-21-000105`) and Q2 Form 10-Q (`0000091419-21-000107`), verified on opened SEC EDGAR filings. |
| `3` | `2022-03-02` | `-57` | `+3.47%` | `+1.82%` | `+1.13%` | **`+3.49%`** | `1,692,900` | One session after FY 2022 Q3 results (`2022-03-01` Form 8-K) and one session before Smucker's `2022-03-03` Item 8.01 Form 8-K (`0000091419-22-000019`, opened on EDGAR) announcing a planned `2,000,000`-share Rule 10b-18 repurchase program for March 3–31, 2022; standalone March 2 Smucker news **not found** (checked EDGAR and Google web search). |
| `4` | `2021-12-16` | `-108` | `+3.10%` | `-1.19%` | `+1.56%` | **`+3.04%`** | `837,000` | Packaged-food sector advance against a declining broad market (`R_food = +1.56%` vs. `R_mkt = -1.19%`; Model `(b1)` residual = `+1.40%`); standalone December 16 Smucker news **not found** (checked EDGAR and Google web search). |
| `5` | `2021-08-04` | `-202` | `-3.00%` | `-0.39%` | `-2.33%` | **`-3.03%`** | `700,800` | Packaged-food sector decline (`R_food = -2.33%` vs. `R_mkt = -0.39%`; Model `(b1)` residual = `-0.45%`); standalone August 4 Smucker news **not found** (checked EDGAR and Google web search). |

#### Five Highest-Volume Days in File A

| Rank | Date | Rel. Day | Volume | vs. File A Mean (`807,043`) | Raw `R_SJM` | Main OLS Residual `e_t` | News / Primary-Source Check |
|---:|---|---:|---:|---:|---:|---:|---|
| `1` | `2021-11-23` | `-124` | **`2,006,600`** | `2.49x` | `+5.69%` | `+5.66%` | FY 2022 Q2 financial results furnished pre-open (`07:15 EST`) on Form 8-K (`0000091419-21-000105`) and Q2 Form 10-Q (`0000091419-21-000107`), verified on opened SEC EDGAR filings. |
| `2` | `2021-08-26` | `-186` | **`1,991,900`** | `2.47x` | `-2.64%` | `-2.68%` | FY 2022 Q1 financial results furnished pre-open (`07:16 EDT`) on Form 8-K (`0000091419-21-000080`) and Q1 Form 10-Q (`0000091419-21-000083`), verified on opened SEC EDGAR filings. |
| `3` | `2022-03-01` | `-58` | **`1,865,300`** | `2.31x` | `-6.26%` | `-6.33%` | FY 2022 Q3 financial results furnished pre-open (`07:16 EST`) on Form 8-K (`0000091419-22-000015`) and Q3 Form 10-Q (`0000091419-22-000017`), verified on opened SEC EDGAR filings. |
| `4` | `2021-09-17` | `-171` | **`1,779,300`** | `2.20x` | `+0.25%` | `+0.21%` | Third Friday of September 2021 (quarterly U.S. derivatives expiration and S&P index rebalance date per web search summary; `spglobal.com` not opened directly); standalone September 17 Smucker news **not found** (checked EDGAR and Google web search). |
| `5` | `2021-11-30` | `-120` | **`1,724,500`** | `2.14x` | `-2.24%` | `-2.32%` | Month-end close coinciding with MSCI November 2021 Semi-Annual Index Review implementation date (search summary only; `msci.com` not opened directly) and one day before closing the private-label dry pet food sale on December 1, 2021 (verified in opened Q3 FY22 Form 10-Q Note 4); standalone November 30 Smucker filing **not found** on EDGAR. |

---

## Pre-specified Phase 2 deliverables, tables, and figure (after File A diagnostics and `"Freeze approved"`)

Following the blinded File A pull and diagnostics on `2021-05-26` to `2022-04-07` (`N = 220`) and `"Freeze approved"`, this protocol will be stamped `FROZEN`, copied to `backups/SJM_Protocol_FROZEN.md`, and locked with a SHA-256 checksum in `data/data_provenance.md` **before** downloading File B (`2022-04-08` to `2022-05-31` only, `Day -30` to `Day +5`; nothing later may be downloaded). Phase 2 will produce `outputs/sjm_event_results.csv`, `outputs/sjm_car_plot.png`, and `outputs/SJM_Case_Study_Memo.md`:

1. **Table 1 — Disclosure Chronology and Competing-News Screen (`May 13` to `June 10, 2022`).**
2. **Table 2 — Daily Price, Return, Benchmark, and Volume Arithmetic (`Day -2` [`2022-05-19`] through `Day +5` [`2022-05-31`]):** Auditable daily prices, dividends, `R_SJM`, `R_mkt`, `R_food`, `R_food_orth`, predicted return, daily `AR_t` (with 1-day `SE`, `t`, `p`), and share volume vs. File A mean and median across `May 20`, `May 23–27`, and `May 31`.
3. **Table 3 — Primary Event-Window Inference (`CAR[0,+1]`, `Mon May 23` and `Tue May 24, 2022`) Across All Five Frozen File A OLS Models (plus Secondary GARCH(1,1) Checks on `(a)`, `(b2)`, `(c)`, and `(c2)`).**
4. **Table 4 — Secondary Window Inference (`CAR[-1,0]` over `May 20` & `May 23`, and `CAR[0,+4]` over `May 23` to `May 27, 2022`) Across All Five Frozen File A OLS Models (plus Triggered Secondary GARCH(1,1) Checks).**
5. **Table 5 — Descriptive Empirical Block Tail Counts:** Two-day tail counts across all three pairings (`219`/`211`, `110`/`106`, `109`/`105`) for `CAR[0,+1]` and `CAR[-1,0]`, plus five-day overlapping block tail counts (`216`/`196`) for `CAR[0,+4]`.
6. **Figure 1 (`outputs/sjm_car_plot.png`) — Two-Panel Event-Window Trajectory (`Day -5` [`2022-05-16`] to `Day +5` [`2022-05-31`]):** Cumulative abnormal returns `CAR[-5, t]` (%) with shaded `[0,+1]` primary window and `[+2,+4]` extended window, plain-English event callouts (`May 20, 9:40 PM ET` PR Newswire recall / untimed FDA notice, `May 21` CDC notice, `May 23` Day 0 open, `May 25` FOMC minutes, `May 26` FDA/CDC outbreak update), and daily NYSE share volume vs. File A mean and median.

## Data access and blinding rules

- **Pre-File-A lock:** Before any File A price download, this protocol is saved as `backups/SJM_Protocol_pre_FileA.md` with its timestamp and SHA-256 logged in `data/data_provenance.md`.
- **File A boundary (`<= 2022-04-07`):** Only `2021-05-26` to `2022-04-07` (`220` estimation sessions, plus the earlier close needed for the first return) may be downloaded before `"Freeze approved"`. The download script refuses any date after `2022-04-07`.
- **File B boundary (`2022-04-08` to `2022-05-31` only):** File B covers **`2022-04-08` to `2022-05-31` only (`Day -30` to `Day +5`)**. Nothing after `2022-05-31` may be downloaded, and File B remains untouched until `"Freeze approved"` and SHA-256 protocol lock.
- **Provenance & Exposure log:** Recorded in `data/data_provenance.md` (documenting opened vs. unopened sources, the deliberate exclusion of post-May-20 stock/analyst reaction pages, and the Exposure log).
