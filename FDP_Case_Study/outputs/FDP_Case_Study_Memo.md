# Case Study Memo: Fresh Del Monte Produce Inc. and the May 2022 Jif-Related Recall

**Author:** Kinley Tenzin  
**Date:** 25 December 2026  
**Entity:** Fresh Del Monte Produce Inc. (NYSE: `FDP` in 2022; renamed Del Monte Corporation, NYSE: `DMC`, June 2026; SEC CIK `0001047340`)  
**Protocol Status:** Models, primary window, and decision rules were set on pre-event data before event-window returns were downloaded (`FDP-Project-Note-and-Draft-Protocol.md`; timing in Section 2)

---

## 1. Research Question and Disclosure Chronology

Did Fresh Del Monte Produce Inc. experience an abnormal equity return when it voluntarily recalled select ready-to-eat fresh-cut fruit and vegetable snack packs containing J.M. Smucker's recalled Jif peanut butter dip in May 2022?

Because Fresh Del Monte was a **downstream ingredient customer** rather than the contaminated manufacturer, market exposure unfolded across distinct stages between Friday, May 20 and Thursday, May 26, 2022 (all timestamps Eastern Time):

| Date & Time (ET) | Relative Session | Disclosure / Market Event | Analytical Role |
|---|---|---|---|
| **Fri May 20, 2022, 9:40 PM** | After close (`Day -3`); first tradable session **Mon May 23 (`Day -2`)** | J.M. Smucker announces voluntary Jif peanut butter recall (Lexington, KY facility, potential *Salmonella*). Does not name Fresh Del Monte. | Upstream shock; two sessions before `Day 0`. |
| **Mon May 23, 2022, 7:46 PM** | Tradable **Tue May 24 (`Day -1`)** | Giant Eagle recalls GetGo apple-and-peanut-butter packs (UPC `30034 93770 6`, later appearing on FDP's list), without naming a manufacturer in contemporary news coverage. | Non-public product link at the time of trading. |
| **Tue May 24, 2022, 6:28 AM** | Pre-open **Tue May 24 (`Day -1`)** | Direct fresh-produce competitor **Dole plc** reports Q1 2022 results, including the financial cost of its own packaged-salad recall. | Direct peer confound on `Day -1`; contaminates a `Day 0 = May 24` test. |
| **Tue May 24, 2022 (no timestamp)** | **Tue May 24 (`Day -1`)** or **Wed May 25 (`Day 0`)** | Defense Commissary Agency (DeCA) posts a Del Monte recall notice citing a May 24 DoD food-recall message (page timestamp is a noon placeholder). | Unresolved intra-day timing; motivates secondary `CAR[-1,0]` check. |
| **Tue May 24, 2022, 6:00 PM** | After close; first tradable session **Wed May 25 (`Day 0`)** | **Focal Event:** Fresh Del Monte announces voluntary recall of select Jif-containing snack packs via Business Wire, describing the scope as `"very limited"`. | **Primary `Day 0 = May 25, 2022`** (`CAR[0,+1]` covers May 25–26). |
| **Wed May 25, 2022 (untimed)** | **Wed May 25 (`Day 0`)** | FDA posts Fresh Del Monte's recall release on `fda.gov`; Federal Reserve releases May FOMC minutes at 2:00 PM ET; FDA lists eight firms' Jif-linked recalls across May 24–25. | FDA posting aligns with `Day 0 = May 25`; FOMC handled by market benchmark. |
| **Thu May 26, 2022** | **Thu May 26 (`Day +1`)** | CDC updates outbreak total from 14 to 16 cases. **Chairman & CEO Mohammad Abu-Ghazaleh purchases `19,361` FDP shares in the open market** (not public until Form 4 on May 31 at 2:31 PM ET). | Direct buy-side order-flow confound on `Day +1` only. |

---

## 2. Frozen Specification, Data Validation, and Blinded Diagnostics

To prevent specification shopping, all data were partitioned into **File A** (`2021-05-01` to `2022-04-11`, covering the 220-session estimation window `Days -250` to `-31`, `2021-05-28` to `2022-04-11`) and **File B** (`2022-04-12` to `2022-06-03`, `Days -30` to `+6`). File B was not downloaded until all models and diagnostic rules were frozen on File A: the Phase 1 diagnostics, with all four fitted models, the GARCH rule, and the detection thresholds, were saved at 5:46 PM CT on 25 December 2026, and File B was downloaded at 5:57 PM. The protocol note was last edited at 6:00 PM, after that download but before any abnormal return was calculated.

- **Data & total-return verification:** Following Fresh Del Monte's June 2026 corporate rename to Del Monte Corporation (`CIK 0001047340`), continuous NYSE price, volume, and distribution records trade under `DMC` on Yahoo Finance (`v8/finance/chart/DMC`). All quarterly cash dividends—including the inferred `$0.15` ex-dividend date on **Tuesday, May 17, 2022 (`Day -6`)** (SEC Form 8-K filed May 4, 2022: record date May 18, payable June 10)—were cross-verified 1-for-1 against SEC EDGAR filings, with zero stock splits and zero missing sessions. Daily simple total returns `R_{FDP,t} = (P_t + Div_t)/P_{t-1} - 1` match decimal Kenneth French market (`R_mkt = (Mkt-RF + RF)/100`) and value-weighted 48-Industry Food Products (`R_food = Food/100`) returns.
- **Frozen File A models (`N = 220`, never refitted on File B):**
  - **(a) Main OLS Market Model (`df = 218`):** `R_{FDP,t} = -0.000892 + 0.5065 * R_{mkt,t} + e_t` (`R² = 0.0758`, residual SD `s = 1.835%`).
  - **(b1) Food-Sector 1-Factor Benchmark (`df = 218`):** `R_{FDP,t} = -0.001176 + 1.1105 * R_{food,t} + e_t` (`R² = 0.2293`, `s = 1.676%`).
  - **(b2) 2-Factor Market + Orthogonalized Food (`df = 217`):** Using frozen File A orthogonalization `R_{food,orth,t} = R_{food,t} - (0.000283 + 0.2576 * R_{mkt,t})`, `R_{FDP,t} = -0.000892 + 0.5065 * R_{mkt,t} + 1.0096 * R_{food,orth,t} + e_t` (`R² = 0.2453`, `s = 1.662%`).
  - **(c) Market Model + Quarterly Earnings Dummy (`df = 217`):** Including `D_earn = 1` on pre-market EDGAR earnings dates (`2021-08-04`, `2021-11-03`, `2022-02-23`), `R_{FDP,t} = +0.000114 + 0.4564 * R_{mkt,t} - 0.0733 * D_{earn,t} + e_t` (`R² = 0.2753`, `s = 1.628%`; `D_earn = 0` on May 24–26 since Q1 2022 earnings fell on May 4, `Day -15`).
- **Diagnostics:** On File A, Engle's ARCH-LM test found no detectable volatility clustering (`p(1) = 0.7949`, `p(5) = 0.9980`), so the pre-specified `ARCH-LM p < 0.10` GARCH(1,1) rule was **not triggered**. Residual tails are much heavier than normal in three of the four models: excess kurtosis (normal = 0) is `+10.29` for Main OLS, **`+18.99`** for the food 1-factor model, and **`+19.62`** for the 2-factor model, against `+2.22` for the earnings-dummy model. The largest residuals in those three models fall on two earnings dates, 3 November 2021 and 23 February 2022. Parametric forecast intervals, `Var(CAR) = s² [2 + x(X'X)⁻¹x']`, are therefore paired with the descriptive distribution of `M = 110` non-overlapping 2-day File A residual blocks (Main OLS `[q_{0.025}, q_{0.975}] = [-5.53%, +4.44%]`).
- **Two different thresholds:**
  - **5% significance cutoff** (the smallest observed `|CAR[0,+1]|` that gives `p < 0.05`): for Main OLS, **`±5.14%`** at average market returns, as frozen on File A (`±4.56%` to `±4.69%` across secondary models), and **`±5.20%`** at the actual May 25–26 market returns, which were well above average and widen the forecast error slightly.
  - **80%-power minimum detectable effect (MDE): `7.34%`.** This is how large the *true* effect would have to be for the test to find it 80% of the time. It describes the test's sensitivity and is not a cutoff for the observed `CAR`.

---

## 3. Event-Window Empirical Results

### 3.1 Daily Return Arithmetic Across the Event Screen (May 23–27, 2022)

No dividends or splits occurred during event week (`Div = $0.00`). Raw NYSE closes, trading volumes, benchmark returns, and Main OLS abnormal returns (`AR_t = R_{FDP,t} - [-0.0892% + 0.5065 * R_{mkt,t}]`):

| Session Date | Rel. Day | `Prev Close` → `Close` | Raw `R_FDP` | `R_mkt` | `R_food` | Main OLS Pred. | Main OLS `AR_t` (`t`-stat) | Food 1F `AR_t` | 2-Factor `AR_t` | Volume (vs. File A Mean) |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `2022-05-23` | `Day -2` | `$23.54` → `$23.74` | `+0.85%` | `+1.75%` | `+1.41%` | `+0.80%` | `+0.05%` (`+0.03`) | `-0.60%` | `-0.89%` | `249,300` (`1.73x`) |
| `2022-05-24` | `Day -1` | `$23.74` → `$23.73` | `-0.04%` | `-1.21%` | `+1.41%` | `-0.70%` | `+0.66%` (`+0.36`) | `-1.49%` | `-1.05%` | `239,500` (`1.66x`) |
| **`2022-05-25`** | **`Day 0`** | **`$23.73` → `$24.67`** | **`+3.96%`** | **`+1.21%`** | **`+0.23%`** | **`+0.52%`** | **`+3.44%` (`+1.86`)** | **`+3.82%`** | **`+3.55%`** | **`215,000` (`1.49x`)** |
| **`2022-05-26`** | **`Day +1`** | **`$24.67` → `$25.27`** | **`+2.43%`** | **`+2.18%`** | **`-0.44%`** | **`+1.01%`** | **`+1.42%` (`+0.76`)** | **`+3.04%`** | **`+2.46%`** | **`113,200` (`0.79x`)** |
| `2022-05-27` | `Day +2` | `$25.27` → `$25.36` | `+0.36%` | `+2.58%` | `+1.15%` | `+1.22%` | `-0.86%` (`-0.46`) | `-0.80%` | `-1.32%` | `149,500` (`1.04x`) |

### 3.2 Two-Day Cumulative Abnormal Returns: Primary `CAR[0,+1]` and Secondary `CAR[-1,0]`

| Specification (`N = 220` Frozen File A Fit) | `df` | Primary `CAR[0,+1]` (May 25–26) | Forecast `SE` | `t`-stat (`p`-val) | **95% Confidence Interval** | File A 2-Day Blocks: Percentile (Share at Least as Large in Absolute Value) | Secondary `CAR[-1,0]` (May 24–25) | `CAR[-1,0]` `t`-stat (`p`-val) | `CAR[-1,0]` 95% CI |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **(a) Main OLS Market Model** | `218` | **`+4.85%`** | `2.64%` | `+1.84` (`0.067`) | **`[-0.34%, +10.05%]`** | `98.2%` (`5.5%`) | `+4.10%` | `+1.57` (`0.117`) | `[-1.04%, +9.23%]` |
| **(b1) Food-Sector Benchmark (1-Factor)** | `218` | **`+6.86%`** | `2.38%` | `+2.88` (`0.004`) | **`[+2.17%, +11.55%]`** | `100.0%` (`0.9%`) | `+2.33%` | `+0.98` (`0.330`) | `[-2.38%, +7.04%]` |
| **(b2) 2-Factor (Market + Orth. Food)** | `217` | **`+6.01%`** | `2.39%` | `+2.51` (`0.013`) | **`[+1.29%, +10.73%]`** | `100.0%` (`1.8%`) | `+2.50%` | `+1.05` (`0.293`) | `[-2.18%, +7.17%]` |
| **(c) Market Model + `D_earn` Dummy** | `217` | **`+4.82%`** | `2.34%` | `+2.06` (`0.041`) | **`[+0.21%, +9.44%]`** | `98.2%` (`4.5%`) | `+3.90%` | `+1.68` (`0.094`) | `[-0.66%, +8.46%]` |

**Reading the `p`-values:** The Gaussian `p`-values for the two food-sector models (`0.004` and `0.013`) are less reliable than the main model's, because their File A residuals have excess kurtosis of `+18.99` and `+19.62`, about twice the main model's `+10.29`. The main model's residuals are not normal either, so its `p = 0.067` is also approximate. The block percentiles in the table do not assume normality, but they are descriptive only.

Key empirical patterns:
1. **Sign and magnitude:** Across every model, `CAR[0,+1]` is **positive**, ranging from **`+4.82%`** to **`+6.86%`**. On the primary Main OLS specification, `CAR[0,+1] = +4.85%` (`t = +1.84`, `p = 0.067`), with a 95% confidence interval of **`[-0.34%, +10.05%]`**. This falls just short of the 5% significance cutoff, both at average market returns (`±5.14%`) and on the actual event days (`±5.20%`). It does exceed the **File A empirical 95% upper bound of `+4.44%`**: only **2 of 110** pre-event two-day blocks were higher. Counting moves in either direction, 6 of 110 blocks (`5.5%`) were at least as large, in line with the borderline `p`-value.
2. **Why sector adjustment raises `CAR[0,+1]`:** On May 25–26, the broad U.S. equity market rose `+1.21%` and `+2.18%`, whereas the defensive Kenneth French Food Products portfolio returned `+0.23%` and `-0.44%` (`-0.21%` cumulative). Relative to Food Products peers—or controlling for both market and orthogonalized food-sector movements—Fresh Del Monte outperformed by `+6.86%` (`p = 0.004`) and `+6.01%` (`p = 0.013`).
3. **Timing sensitivity (`Day 0 = May 24`):** Shifting `Day 0` back to May 24 yields smaller, statistically insignificant two-day abnormal returns across all models (`+2.33%` to `+4.10%`, all `p >= 0.094`), driven mainly by May 25 (`+3.40%` to `+3.82%`). On May 24 itself, FDP moved `-1` cent (`-0.04%`, `AR = +0.66%` Market / `-1.49%` Food), so there was no detectable adverse move even if the undated DeCA commissary notice appeared before the 4:00 PM close.

![Event-window CAR and volume trajectory](fdp_car_plot.png)

---

## 4. Trading Volume and the CEO Day +1 Purchase Qualification

Pre-event File A (`N = 220`) daily trading volume averaged **`143,922` shares** (median **`122,550` shares**). Actual event-week trading volume shows a critical contrast between `Day 0` and `Day +1`:

- **May 25 (`Day 0`):** Volume reached **`215,000` shares** (`1.49x` File A mean; `1.75x` File A median) as FDP gained `+3.96%` (`AR_main = +3.44%`).
- **May 26 (`Day +1`):** Consolidated NYSE volume fell nearly in half to **`113,200` shares** (`0.79x` File A mean; `0.92x` File A median) while FDP gained another `+2.43%` (`AR_main = +1.42%`, `AR_food = +3.04%`).
- **Order-flow footprint of insider buying:** SEC Form 4 (filed May 31, 2022 at 2:31 PM ET) discloses that Chairman and CEO Mohammad Abu-Ghazaleh bought **`19,361` shares** on May 26 at a weighted-average price of **`$25.27`**, equal to that day's close (his fills ranged from `$24.92` to `$25.43`, within a session range of `$24.80` to `$25.43`). He bought a further `639` shares on May 27. The May 26 purchase equaled `13.45%` of pre-event average daily volume and **`17.10%` of that session's actual volume** (more than **1 in every 6 shares traded**), or `5.90%` of combined May 25–26 volume. Because the filing did not become public until May 31, the market could not have been reacting to news of the purchase on May 26, but the buying itself could have supported the price that day.
- **What the purchase cannot explain:** A May 26 purchase **cannot explain May 25**, which contributed **`+3.44%` of the `+4.85%`** two-day `CAR` (about 71%). At most, it bears on the remaining `+1.42%` earned on `Day +1` (components are rounded).

---

## 5. Interpretation and Conclusion

1. **No detectable negative response to the downstream recall:** There is no detectable negative abnormal return around Fresh Del Monte's recall of Jif-containing snack packs. The primary estimate is positive, and the lower bound of its 95% confidence interval is `-0.34%`. This does not prove that the recall cost shareholders nothing: the CEO's buying could have hidden a decline on May 26, though not on May 25. The absence of a detectable loss is consistent with the facts of the event:
   - **Upstream liability and attribution:** Contamination originated in supplier J.M. Smucker's Lexington, Kentucky peanut butter plant, not Fresh Del Monte's produce facilities, and FDP was one of at least eight downstream food companies issuing derivative Jif recalls on May 24–25.
   - **Minimal operational exposure:** Fresh Del Monte explicitly characterized the affected snack-pack SKUs as `"very limited"`, and its subsequent Q2 2022 Form 10-Q (period ended July 1, 2022) recorded no material recall charge or mention of Jif.
2. **Why the positive `CAR[0,+1]` is reported as qualified:** The sector-adjusted and earnings-adjusted specifications give statistically significant positive `CAR[0,+1]` values (`+4.82%` to `+6.86%`), but reading the two-day gain as value created by the recall is unwarranted for three reasons:
   - **The primary result misses the 5% cutoff:** On the pre-specified Main OLS baseline, `+4.85%` (`p = 0.067`) is below the significance cutoff of `±5.14%` at average market returns and `±5.20%` on the actual event days. Separately, the 80%-power MDE of `7.34%` means the test could reliably detect only larger true effects. The food-sector models have smaller `p`-values, but those rest on much heavier-tailed residuals (excess kurtosis of 19–20).
   - **A rebound is possible, but depends on the model:** On Main OLS, FDP lost `-4.71%` in cumulative abnormal terms across May 18–20 (`Days -5` to `-3`, during the U.S. retail/consumer-staples margin selloff), and cumulative abnormal performance over `[-5, +2]` returned to `0.00%`. That pattern fits a bounce-back, but the evidence is weak. The slide is not statistically significant (`p = 0.15`), and the two food-sector models show small gains over the same three days (`+1.16%` and `+1.53%`), because food stocks as a group fell about as much as FDP did. The earnings-dummy model agrees with Main OLS (`-5.23%`, `p = 0.07`).
   - **`Day +1` is confounded by insider order flow:** The CEO bought `17.10%` of all shares traded on May 26, so the `Day +1` abnormal return (`+1.42%` Market; `+3.04%` Food) cannot be separated from his demand. The larger May 25 gain is unaffected by this, and its cause is not identified here.
3. **Scope limits:**
   - **Prices and volume come from Yahoo Finance only.** Dividends were checked against SEC filings, but closing prices and share volume were not cross-checked against CRSP or Bloomberg.
   - **The competing-news search used the open web and SEC filings only.** Factiva and Nexis were not searched, so an analyst rating change, wire brief, or since-removed article could have been missed, including one that might explain May 25.

**Bottom line:** Fresh Del Monte's May 24 after-hours recall of Jif-containing snack packs was followed by **no detectable negative abnormal return** (`Main OLS CAR[0,+1] = +4.85%`, 95% CI `[-0.34%, +10.05%]`, `t = +1.84`, `p = 0.067`). The positive two-day move falls just short of the 5% significance cutoff (`±5.20%` on the actual event days), although only 2 of 110 pre-event two-day blocks were higher. Most of it came on May 25, before the CEO's May 26 purchase, and has no identified cause. The result is best read as no evidence of harm, not as evidence that the recall added value.
