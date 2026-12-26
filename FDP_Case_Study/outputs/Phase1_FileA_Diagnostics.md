# Phase 1 (Blinded) File A Baseline & Residual Diagnostics Report

**Entity:** Fresh Del Monte Produce Inc. (NYSE: `FDP` in 2022; renamed Del Monte Corporation, NYSE: `DMC` on June 4, 2026; SEC CIK `0001047340`)  
**Blinding Status:** **STRICTLY BLINDED (File A only)** — Hard cutoff enforced at `2022-04-11` (`0` observations after April 11, 2022 downloaded or inspected)  
**Estimation Window:** `2021-05-28` (Day `-250`) through `2022-04-11` (Day `-31`), `N = 220` NYSE trading sessions  
**Generated (UTC):** `2026-12-25T23:46:08Z`

---

## 1. Summary of Fitted Baseline & Pre-Specified Secondary Models (`N = 220`)

All return series are in **decimal daily simple total-return units** (`R_FDP = (P_t + Div_t)/P_{t-1} - 1`; Kenneth French `R_mkt = (Mkt-RF + RF)/100` and value-weighted 48-Industry Food Products `R_food = Food/100`).

- **File A Sample Means (`N = 220`):** `mean(R_FDP) = -0.000822` (`-0.0822%`), `mean(R_mkt) = +0.000138` (`+0.0138%`), `mean(R_food) = +0.000319` (`+0.0319%`).
- **Auxiliary Food Orthogonalization (`R_food = gamma_0 + gamma_1 * R_mkt + R_food_orth` on File A):** `gamma_0 = +0.000283`, `gamma_1 = 0.2576` (`t = 5.07`), `R² = 0.1054`.

| Specification | `df` | `alpha` (daily) | Primary `beta` (`t`-stat) | Secondary Coef (`t`-stat) | `R²` (`Adj R²`) | Residual SD `s` | 2-Day `SE(CAR)` | **95% CAR Half-Width** (`± t·SE`) | 80%-Power MDE |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| (a) Main OLS Market Model | 218 | `-0.000892` | `0.5065` (`4.23`) | — | `0.0758` (`0.0716`) | `0.01835` (`1.83%`) | `0.02607` (`2.61%`) | **`±5.14%`** (`±0.05137`) | `±7.34%` |
| (b1) Food-Sector Benchmark (1-Factor) | 218 | `-0.001176` | `1.1105` (`8.05`) | — | `0.2293` (`0.2257`) | `0.01676` (`1.68%`) | `0.02380` (`2.38%`) | **`±4.69%`** (`±0.04691`) | `±6.70%` |
| (b2) 2-Factor (Market + Orthogonalized Food) | 217 | `-0.000892` | `0.5065` (`4.67`) | `+1.0096` (`6.98`) | `0.2453` (`0.2384`) | `0.01662` (`1.66%`) | `0.02361` (`2.36%`) | **`±4.65%`** (`±0.04653`) | `±6.64%` |
| (c) Market Model + Earnings Dummy (D_earn) | 217 | `+0.000114` | `0.4564` (`4.29`) | `-0.0733` (`-7.73`) | `0.2753` (`0.2687`) | `0.01628` (`1.63%`) | `0.02314` (`2.31%`) | **`±4.56%`** (`±0.04560`) | `±6.51%` |

### Detailed Interpretation of Minimum Detectable Effect (MDE) & Variance Decomposition

- **Exact 2-day CAR prediction variance at average market return (`x = (2, 2·mean(R_mkt))`):**  In the Main OLS Market Model (`df = 218`), `x (X'X)⁻¹ x' = 4 / 220 = 0.018182`, so `SE(CAR[0,+1]) = s × sqrt(2 + 4/220) = 0.018348 × 1.420627 = 0.026066` (`2.607%`).
- **Critical 95% Interval Half-Width (Minimum Statistically Detectable Observed `|CAR[0,+1]|` at two-sided `alpha = 0.05`):**  With `t_0.975(218) = 1.9709`, an observed two-day `|CAR[0,+1]|` must reach at least **`5.14%`** (`0.05137`, equivalent to roughly **`$1.35` per share** on the April 11, 2022 close of `$26.21`) to reject zero abnormal performance at the 5% significance level.
- **80%-Power Ex-Ante True-Effect MDE:**  For an underlying true abnormal effect to be detected with 80% statistical power at two-sided `alpha = 0.05`, the true 2-day `|CAR[0,+1]|` would need to be **`7.34%`** (`0.07335`). Across the secondary specifications, the 95% half-width ranges from **`±4.56%`** to **`±5.14%`**.
- **Dividend-Adjustment Formula Sensitivity Check:**  Re-fitting Main OLS with Yahoo Finance `Adj Close` ratios (`P_t / (P_{t-1} - Div_t) - 1`) instead of explicit CRSP simple total returns (`(P_t + Div_t) / P_{t-1} - 1`) yields `beta_mkt = 0.5065`, `s = 0.01835`, and 95% CAR half-width `±5.14%` (`|Δ half-width| = 0.0004%`).

### Quarterly Earnings Sessions in File A (`D_earn = 1` Verification)

All three quarterly/annual earnings announcements inside the 220-session estimation window were filed via SEC EDGAR Form 8-K (Item 2.02) between `06:05 AM` and `06:32 AM ET` (pre-market), mapping cleanly to the same-day NYSE session:

| Session Date | Relative Day | Fiscal Period | Raw Total Return `R_FDP` | Market Return `R_mkt` | Main OLS Residual `e_t` | Share Volume |
|---|---:|---|---:|---:|---:|---:|
| `2021-08-04` | `-204` | Q2 2021 | `-1.28%` | `-0.39%` | `-0.99%` | `139,600` |
| `2021-11-03` | `-140` | Q3 2021 | `-11.80%` | `+0.79%` | `-12.12%` | `548,200` |
| `2022-02-23` | `-64` | Q4 / FY 2021 | `-9.59%` | `-1.96%` | `-8.51%` | `264,900` |

## 2. Baseline Residual Diagnostics & Robustness 3 Trigger Evaluation

| Model | Ljung-Box `p(1)` | Ljung-Box `p(5)` | Ljung-Box `p(10)` | ARCH-LM `p(1)` | ARCH-LM `p(5)` | Jarque-Bera `JB` (`p`) | Skewness | Excess Kurtosis | **GARCH(1,1) Triggered (`ARCH p < 0.10`)?** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| (a) Main OLS Market Model | `0.1557` | `0.0816` | `0.0606` | `0.7949` | `0.9980` | `1079.62` (`<0.0001`) | `-1.726` | `+10.289` | **NO** |
| (b1) Food-Sector Benchmark (1-Factor) | `0.4955` | `0.4977` | `0.7669` | `0.7641` | `0.9977` | `3592.43` (`<0.0001`) | `-2.796` | `+18.990` | **NO** |
| (b2) 2-Factor (Market + Orthogonalized Food) | `0.4084` | `0.4432` | `0.6365` | `0.8333` | `0.9990` | `3820.57` (`<0.0001`) | `-2.824` | `+19.619` | **NO** |
| (c) Market Model + Earnings Dummy (D_earn) | `0.4677` | `0.7039` | `0.6774` | `0.9214` | `0.9775` | `45.27` (`<0.0001`) | `+0.049` | `+2.220` | **NO** |

### GARCH(1,1) Conditional-Variance Rule: **NOT TRIGGERED**

Engle's ARCH-LM p-values on the Main OLS Market Model are `p(1) = 0.7949` and `p(5) = 0.9980` (and `>= 0.10` across all secondary specifications), showing no statistically detectable ARCH conditional heteroskedasticity on File A. Per the pre-specified `ARCH-LM p < 0.10` decision rule, **GARCH(1,1) is not triggered**.

### Descriptive Non-Parametric 2-Session Empirical-Quantile Distribution (`M = 110` Non-Overlapping Blocks)

Partitioning the 220 File A Main OLS residuals chronologically into `110` non-overlapping 2-session sums (`e_{2k-1} + e_{2k}`) provides a distribution-free descriptive benchmark (important whenever Jarque-Bera rejects Gaussian tails):

| Statistic (`M = 110` Non-Overlapping 2-Day Residual Sums) | Value (Decimal) | Value (%) |
|---|---:|---:|
| Minimum | `-0.15444` | `-15.44%` |
| **2.5th Empirical Percentile (`q_0.025`)** | **`-0.05527`** | **`-5.53%`** |
| 5.0th Empirical Percentile (`q_0.050`) | `-0.04198` | `-4.20%` |
| 25.0th Percentile (`Q1`) | `-0.01246` | `-1.25%` |
| Median (`q_0.500`) | `+0.00358` | `+0.36%` |
| 75.0th Percentile (`Q3`) | `+0.01528` | `+1.53%` |
| 95.0th Empirical Percentile (`q_0.950`) | `+0.03203` | `+3.20%` |
| **97.5th Empirical Percentile (`q_0.975`)** | **`+0.04440`** | **`+4.44%`** |
| Maximum | `+0.05899` | `+5.90%` |
| Sample Std Dev (`ddof = 1`) | `0.02824` | `2.82%` |

> **Protocol note:** Per Robustness 3, this empirical quantile distribution (`[q_0.025, q_0.975]` = `[-5.53%, +4.44%]`) is pre-specified as **descriptive** context alongside parametric OLS inference unless formal SQ exchangeability conditions are separately verified.

## 3. Pre-Event Share Volume & CEO Day +1 Purchase Confound (`19,361` Shares)

On Day `+1` (`2022-05-26`), Chairman & CEO Mohammad Abu-Ghazaleh purchased **`19,361` shares** in the open market (disclosed via SEC Form 4 on `2022-05-31`). Evaluating that trade size strictly against blinded pre-event File A trading volume quantifies its potential price-support footprint:

| Volume Metric | Estimation Window (`N = 220`, `2021-05-28` to `2022-04-11`) | Full File A (`N = 239`, `2021-05-03` to `2022-04-11`) |
|---|---:|---:|
| **Mean (Average) Daily Volume** | **`143,922` shares** | `149,914` shares |
| **Median Daily Volume** | **`122,550` shares** | `125,000` shares |
| Standard Deviation | `97,180` shares | `99,307` shares |
| Interquartile Range (`25th` – `75th` pct) | `98,375` – `152,050` shares | `101,650` – `162,900` shares |
| Minimum – Maximum Daily Volume | `58,800` – `915,700` shares | `58,800` – `915,700` shares |
| **CEO Day +1 Purchase (`19,361` sh) / Average Daily Volume** | **`0.1345` (`13.45%`)** | `0.1291` (`12.91%`) |
| **CEO Day +1 Purchase (`19,361` sh) / Median Daily Volume** | **`0.1580` (`15.80%`)** | `0.1549` (`15.49%`) |
| CEO Day +1 Purchase (`19,361` sh) / Minimum Daily Volume | `0.3293` (`32.93%`) | `0.3293` (`32.93%`) |

