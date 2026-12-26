# Fresh Del Monte only: project note and draft protocol

Prepared for Kinley Tenzin | **FROZEN — 25 December 2026 (Kinley Tenzin)**

Scope: Fresh Del Monte Produce Inc. (NYSE: FDP in 2022; now Del Monte Corp, NYSE: DMC, CIK 1047340) and its May 2022 Jif-related recall. No other company's returns are analyzed. File A (May 2021 to April 11, 2022, estimation days -250 to -31) was used to lock all baseline specifications, diagnostics, and detection thresholds before unblinding File B (April 12 to June 3, 2022). Evidence and links are in `FDP-Timeline-and-News-Log.xlsx`.

## Where the case stands

**Recommendation: go on to the data stage, and report the result as qualified.** The company's announcement can now be timed precisely. Two facts limit how cleanly any price move can be read: a possible earlier official notice on the same day, and a purchase by the CEO inside the event window.

| Question in the roadmap | Finding | Status |
|---|---|---|
| When was the upstream recall public? | Friday, May 20, 2022, 9:40 PM ET. First session able to react: Monday, May 23. | Verified |
| When did Fresh Del Monte announce? | Tuesday, May 24, 2022, 6:00 PM ET, after the close. | Verified on Business Wire |
| When did the FDA post the recall notice? | Wednesday, May 25, 2022 (repost of company release; no timestamp on FDA page). | Verified; aligns with Day 0 = May 25 |
| What is day 0? | **Wednesday, May 25, 2022.** Both the May 24 (6:00 PM ET) Business Wire release and the May 25 FDA posting map to Day 0 = May 25. The event window is May 25-26. | Follows from the roadmap's rule |
| Was the upstream news public in an earlier session? | Yes. May 23 is two sessions before day 0, with May 24 in between. | Verified |
| Was there an earlier official link to the company? | Possibly. The Defense Commissary Agency posted a Del Monte recall notice dated May 24, with no time. | **Open** |
| Was there an earlier product-level clue? | Giant Eagle recalled GetGo apple packs by the evening of May 23. The UPC matches one on Fresh Del Monte's list. The two reports read did not name the maker. | Verified match; not a public link |
| Any competing company filings? | No 8-K between the May 4 results and the June 3 annual-meeting filing. | Verified on EDGAR |

## What could blur the result

1. **CEO purchase on day +1.** Chairman and CEO Mohammad Abu-Ghazaleh bought 19,361 shares on May 26. This was not public until May 31, but the buying itself could have supported the price.
2. **Dole results on May 24.** Dole reported before the open, and its results included the cost of its own salad recall. This falls one day before the main window. It would contaminate a test that uses May 24 as day 0.
3. **Market and outbreak news.** Federal Reserve minutes came out at 2:00 PM on May 25. A CDC update dated May 26 raised the case count from 14 to 16. The benchmark handles the first; the memo should disclose the second.
4. **Small expected effect.** The company called the recall "very limited", and its next quarterly report does not mention Jif. An undetectable response is a realistic outcome and should be reported as such.

## Proposed specification

| Choice | Proposed setting |
|---|---|
| Outcome | FDP daily simple total return (`(P_t + Div_t) / P_{t-1} - 1`, cross-checked against split/dividend-adjusted close ratios) |
| Primary benchmark | Broad U.S. market daily value-weighted total return (`R_mkt = (Mkt-RF + RF) / 100` from Kenneth French `F-F_Research_Data_Factors_daily`, decimal units verified) |
| Secondary sector benchmark | Kenneth French 48-Industry "Food Products" (`Food`) daily value-weighted total return (`R_food = Food / 100`), tested as a 1-factor sector model and in an orthogonalized 2-factor model |
| Day 0 | May 25, 2022 (Fresh Del Monte's May 24, 6:00 PM ET after-hours release and FDA's May 25 posting both map to Day 0 = May 25, 2022) |
| Main result | `CAR[0,+1]`: abnormal returns on May 25 and May 26, summed |
| Estimation period | Days -250 to -31: May 28, 2021 to April 11, 2022, 220 sessions (File A) |
| Main model | Ordinary least squares: `R_{FDP,t} = alpha + beta_mkt * R_{mkt,t} + e_t` |
| Test direction | Two-sided |
| Earnings days in the baseline | Retained without a dummy in the main baseline (Q1 2022 earnings fell on May 4, Day -15, outside the event window); paired with pre-specified Robustness 2 adding an earnings-date indicator `D_earn` |
| Missing returns | Reported, never filled with zero |

**Uncertainty interval.** For the two event days, let `x = (2, sum of the two market returns)` (extended appropriately for multi-regressor secondary models), let `X` be the estimation-period regressor matrix, and let `s²` be the residual variance. Then

`Var(CAR) = s² × [2 + x (X'X)⁻¹ x']`

The 95% interval is `CAR ± t(df) × √Var(CAR)` with `df = 218` for 1-factor OLS on 220 observations (`df = 217` for 2-regressor secondary specifications). It includes estimation error and the covariance between the two predictions. It assumes stable, uncorrelated, roughly normal residuals, so these assumptions are tested on File A before unblinding File B.

### Pre-specified robustness and diagnostic checks

1. **Robustness 1 — Food-sector benchmark and 2-factor orthogonalized model:**
   Using the Kenneth French 48-Industry Portfolios daily value-weighted total return series ("Food Products", `R_food = Food / 100`, from the Kenneth French Data Library):
   - *Direct sector benchmark (1-factor):* `R_{FDP,t} = alpha + beta_food * R_{food,t} + e_t`.
   - *Two-factor market + orthogonalized food-sector model:* Regress `R_{food,t} = gamma_0 + gamma_1 * R_{mkt,t} + u_t` on the 220 File A estimation sessions and define `R_{food,orth,t} = R_{food,t} - (hat_gamma_0 + hat_gamma_1 * R_{mkt,t})` using the File A estimates `(hat_gamma_0, hat_gamma_1)`. Fit `R_{FDP,t} = alpha + beta_mkt * R_{mkt,t} + beta_{food,orth} * R_{food,orth,t} + e_t`. Orthogonalizing on File A preserves the broad market beta while isolating food-industry co-movement orthogonal to the market.

2. **Robustness 2 — Quarterly earnings-date dummy (`D_earn`):**
   Retain the main baseline without an earnings dummy (noting FDP's Q1 2022 earnings release fell on May 4, 2022, Day -15, outside both File A and the May 25–26 event window, so `D_earn = 0` during the event window). To verify that estimation-window parameters and residual variance are not distorted by quarterly earnings jumps, fit a secondary specification:
   `R_{FDP,t} = alpha + beta_mkt * R_{mkt,t} + delta_earn * D_{earn,t} + e_t`
   where `D_{earn,t} = 1` on the first trading session able to react to each FDP quarterly/annual earnings announcement inside the 220-session estimation window (Q2 2021, Q3 2021, and Q4/FY 2021, verified from SEC EDGAR 8-K/10-Q/10-K timestamps), and `0` otherwise.

3. **Robustness 3 — Baseline residual diagnostics, conditional-variance rule (GARCH), and non-parametric quantile check:**
   - *File A residual diagnostics:* Report (i) Ljung-Box Q-test p-values for serial correlation (lags 1, 5, 10), (ii) Engle's ARCH-LM test p-values for conditional heteroskedasticity (lags 1, 5), and (iii) Jarque-Bera test p-value for normality alongside sample skewness and excess kurtosis.
   - *GARCH(1,1) trigger:* If Engle's ARCH-LM test yields `p < 0.10` on File A (at lag 1 or lag 5), estimate a GARCH(1,1) conditional-variance market model alongside homoskedastic OLS when evaluating `CAR[0,+1]`.
   - *Non-parametric two-session empirical-quantile check:* Compute the 110 **non-overlapping** 2-day residual sums (`e_{2k-1} + e_{2k}`, `k = 1, ..., 110`) from File A and locate `CAR[0,+1]` within their empirical distribution (reporting the 2.5th and 97.5th empirical quantiles on File A). Explicitly label this check **descriptive** unless formal SQ / empirical-quantile exchangeability and regularity conditions are verified.

4. **Timing sensitivity check (Day 0 = May 24):**
   Repeat with Day 0 = May 24, 2022 (`CAR[-1,0]`, May 24–25), using the fitted File A baseline. Report as secondary because Dole plc's Q1 results (including salad-recall costs) fell before the open on May 24 and the two windows share May 25.

## Changes from the 19 October roadmap

| Roadmap | Proposed change | Reason |
|---|---|---|
| Provisional day 0 of May 24 | May 25 | The release came out at 6:00 PM, after the close. |
| Sensitivity shifts one session **forward** | Shift one session **backward** | The company's time is now known. The remaining doubt is about an earlier notice. |
| Compare company date with FDA posting date | Align on Day 0 = May 25 (no separate FDA test) | Fresh Del Monte's after-hours Business Wire release (May 24, 6:00 PM ET) and the FDA posting date (May 25, untimed repost of the company release) both map to Day 0 = May 25, 2022. |

## Getting the data without seeing the result

- **Corporate identity and ticker change (`FDP` -> `DMC`):** Fresh Del Monte Produce Inc. traded on the NYSE as **`FDP`** in 2021–2022 and now files and trades as **Del Monte Corp, NYSE: `DMC`, SEC CIK `0001047340`**. Verify CIK `1047340` across all sources and do not confuse it with Del Monte Foods.
- **Testing free/public total-return sources alongside WRDS/CRSP/Bloomberg:** In addition to institutional sources (WRDS/CRSP via K-State or Bloomberg), test and cross-validate free/public daily price, dividend, split, and volume feeds—specifically **Google Finance, Yahoo Finance, and Stooq**—verifying:
  1. Whether historical 2021–2022 trading history is indexed under `DMC` (`DMC.US`) or legacy `FDP` after the ticker change.
  2. Exact cash dividend ex-dates/amounts and any stock splits against SEC EDGAR 10-Q/10-K filings, computing simple daily total returns both explicitly from raw close + cash dividends (`(P_t + Div_t) / P_{t-1} - 1`) and from vendor dividend/split-adjusted closes (`AdjClose_t / AdjClose_{t-1} - 1`).
  3. Alignment of all 220 File A NYSE sessions (`2021-05-28` to `2022-04-11`) with the `Sessions` tab in `FDP-Timeline-and-News-Log.xlsx`, with decimal units matched to Kenneth French daily market and 48-Industry Food Products returns (`percent / 100`).
- **Two-file blinding split:**
  - **File A (Phase 1 baseline):** May 1, 2021 to April 11, 2022 (`2021-05-28` [Day -250] to `2022-04-11` [Day -31], `N = 220` estimation sessions). Used for baseline model estimation, residual diagnostics, minimum detectable effect (MDE) sizing, and pre-event volume baselines.
  - **File B (Phase 2 out-of-sample evaluation):** April 12, 2022 to June 3, 2022 (`Days -30` to `+6`, `37` sessions). Unblinded only after freezing all specifications and evaluated strictly out-of-sample using the frozen File A parameters.
- **Provenance logging:** Save vendor, exact URL/query method, UTC download timestamp, ticker/CIK verification, field definitions, and dividend/split adjustment checks in `data/data_provenance.md`.

## Frozen protocol decisions

1. **Focal event vs. Defense Commissary Agency notice:** Fresh Del Monte's May 24 (6:00 PM ET) Business Wire release—which aligns with the May 25 FDA posting on **Day 0 = May 25, 2022**—is frozen as the primary focal event (`CAR[0,+1]`, May 25–26). Day 0 = May 24 (`CAR[-1,0]`, May 24–25) is frozen as the secondary timing check, noting Dole plc's pre-market May 24 recall-cost earnings and the unresolved publication time of the May 24 Defense Commissary Agency notice.
2. **Minimum detectable effect (MDE) benchmark:** From File A (`N = 220`), the Main OLS Market Model residual standard deviation is `s = 1.835%`, implying a two-sided 95% confidence interval half-width of `±5.14%` (`±4.56%` to `±4.69%` across secondary models; `±7.34%` for 80% ex-ante statistical power). Event-window moves smaller than this detection threshold are reported as indistinguishable from normal return variation and qualified for the CEO's `19,361`-share Day +1 purchase (`13.45%` of File A mean daily volume).
3. **Roadmap updates and robustness suite:** The three 19 October roadmap updates are frozen alongside Robustness 1 (Kenneth French 48-Industry Food Products 1-factor and File-A-orthogonalized 2-factor models), Robustness 2 (EDGAR-verified quarterly earnings dummy `D_earn`), and Robustness 3 (no GARCH(1,1) estimation since File A `ARCH-LM p = 0.7949 / 0.9980 >= 0.10`; descriptive `M = 110` non-overlapping 2-day empirical quantile check retained).
