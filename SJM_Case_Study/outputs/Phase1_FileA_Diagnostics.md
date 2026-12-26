# Phase 1 (Blinded File A) Baseline & Residual Diagnostics Report — The J.M. Smucker Company (`NYSE: SJM`)

**Author:** Kinley Tenzin  
**Entity:** The J. M. Smucker Company (`NYSE: SJM`, SEC CIK `0000091419`, SIC `2033`)  
**Blinding Status:** **STRICTLY BLINDED (File A only)** — Hard cutoff enforced at `2022-04-07` (`0` post-`2022-04-07` observations downloaded or inspected; File B `2022-04-08` to `2022-05-31` locked until `"Freeze approved"`)  
**Estimation Window:** `2021-05-26` (Day `-250`) through `2022-04-07` (Day `-31`), `N = 220` NYSE trading sessions relative to primary `Day 0 = 2022-05-23` (plus `2021-05-25` close `$135.29` for first return; `2022-04-07` close `$137.34`)  
**Generated (UTC):** `2026-12-26T22:17:07Z`

---

## 1. Fitted OLS Models, 2-Day and 5-Day Cutoffs, and 80%-Power MDEs (`N = 220`)

All return series are in **decimal daily simple total-return units** (`R_SJM = (P_t + Div_t)/P_{t-1} - 1`; Kenneth French `R_mkt = (Mkt-RF + RF)/100` and value-weighted 48-Industry Food Products `R_food = Food/100`). Every figure below comes from `outputs/phase1_file_a_models_and_diagnostics.csv`, `outputs/phase1_file_a_garch_diagnostics.csv`, and `outputs/phase1_file_a_summary.json`.

- **File A Sample Means (`N = 220`):** `mean(R_SJM) = +0.000256` (`+0.0256%`), `mean(R_mkt) = +0.000259` (`+0.0259%`), `mean(R_food) = +0.000270` (`+0.0270%`).
- **Frozen Auxiliary Food Orthogonalization (`R_food = gamma_0 + gamma_1 * R_mkt + R_food_orth` on File A, `N = 220`):** `gamma_0 = +0.000202`, `gamma_1 = 0.2621` (`t = 5.15`), `R² = 0.1083`.

| Model | N (`df`) | `alpha` | Primary `beta` (`t`) | Secondary Coef (`t`) | `R²` (`Adj R²`) | Residual SD `s` | 2-Day `SE` | **2-Day 5% Cutoff** | **2-Day 80% MDE** | 5-Day `SE` | **5-Day 5% Cutoff** | **5-Day 80% MDE** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| (a) Main OLS Market Model | `220` (`218`) | `+0.000264` | `-0.0283` (`-0.33`) | — | `0.0005` (`-0.0041`) | `1.309%` | `1.86%` | **`±3.67%`** | **`±5.23%`** | `2.96%` | **`±5.84%`** | **`±8.33%`** |
| (b1) Food-Sector Benchmark (1-Factor) | `220` (`218`) | `-0.000038` | `+1.0925` (`13.91`) | — | `0.4703` (`0.4679`) | `0.953%` | `1.35%` | **`±2.67%`** | **`±3.81%`** | `2.16%` | **`±4.25%`** | **`±6.07%`** |
| (b2) 2-Factor (Market + Orth. Food) | `220` (`217`) | `+0.000264` | `-0.0283` (`-0.48`) | `+1.2383` (`15.93`) | `0.5393` (`0.5350`) | `0.891%` | `1.27%` | **`±2.49%`** | **`±3.56%`** | `2.01%` | **`±3.97%`** | **`±5.67%`** |
| (c) Market Model + Shared Earnings Dummy | `220` (`217`) | `+0.000357` | `-0.0344` (`-0.40`) | `-0.0050` (`-0.76`) | `0.0031` (`-0.0061`) | `1.311%` | `1.86%` | **`±3.67%`** | **`±5.24%`** | `2.96%` | **`±5.84%`** | **`±8.34%`** |
| (c2) Market Model + 4 Separate Earnings Indicators | `220` (`214`) | `+0.000373` | `-0.0756` (`-0.98`) | 4 separate indicators | `0.2191` (`0.2008`) | `1.168%` | `1.66%` | **`±3.27%`** | **`±4.67%`** | `2.64%` | **`±5.21%`** | **`±7.44%`** |

### Rule A2 Residual Correlations with Model `(a)` (`0.99` Cutoff Fixed Pre-Download)

| Check Model | Rule A2 Rule | File A Residual Correlation with `(a)` | Below `0.99`? | **Counts Under Decision Rule?** |
|---|---|---:|---|---|
| `(b1)` Food-Sector 1-Factor | Always counts | `0.7204` | Yes | **YES (counted)** |
| `(b2)` 2-Factor (Market + Orth. Food) | Counts if `r < 0.99` | **`0.6789`** | **Yes (`< 0.99`)** | **YES (counted)** |
| `(c)` Market + Shared `D_earn` | Counts if `r < 0.99` | **`0.9987`** | **No (`>= 0.99`)** | **NO (not counted)** |
| `(c2)` Market + 4 Separate Earnings Indicators | Always counts | `0.8839` | Yes | **YES (counted)** |

- **Counted check models under Rule A2:** **`(b1)`, `(b2)`, and `(c2)`**. Unlike Dole (where `beta_food_orth` was near zero and `(b2)` correlated `0.9979` with `(a)`), Smucker loads strongly on orthogonalized Food Products (`beta_food_orth = +1.2383`, `t = 15.93`), giving `corr(e_a, e_b2) = 0.6789 < 0.99`, so `(b2)` counts. By contrast, Smucker's four File A earnings moves have opposite signs (`+1.39%`, `-2.68%`, `+5.66%`, `-6.33%`) that cancel out in `(c)` (`delta_earn = -0.0050`, `t = -0.76`), leaving `corr(e_a, e_c) = 0.9987 >= 0.99`, so `(c)` does not count.
- **Dividend-formula cross-check:** Re-fitting Main OLS with Yahoo `Adj Close` ratios gives `beta_mkt = -0.0282`, `s = 1.309%`, and 2-day 5% cutoff `±3.67%` (difference `0.0002%`).

### File A Form 8-K Quarterly/Annual Earnings Sessions

| Session Date | Relative Day | Fiscal Period | Raw `R_SJM` | `R_mkt` | `R_food` | Main OLS Residual `e_t` | `(c2)` Day Indicator | Share Volume |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| `2021-06-03` | `-245` | FY 2021 Q4 | `+1.43%` | `-0.53%` | `-0.11%` | `+1.39%` | `+1.36%` | `1,535,200` |
| `2021-08-26` | `-186` | FY 2022 Q1 | `-2.64%` | `-0.65%` | `-1.10%` | `-2.68%` | `-2.73%` | `1,991,900` |
| `2021-11-23` | `-124` | FY 2022 Q2 | `+5.69%` | `-0.01%` | `+0.70%` | `+5.66%` | `+5.65%` | `2,006,600` |
| `2022-03-01` | `-58` | FY 2022 Q3 | `-6.26%` | `-1.55%` | `-0.41%` | `-6.33%` | `-6.41%` | `1,865,300` |

## 2. Residual Diagnostics & GARCH(1,1) Trigger Evaluation (`N = 220` Across All Five Models)

| Model | Ljung-Box `p(1, 5, 10)` | ARCH-LM `p(1)` | ARCH-LM `p(5)` | Jarque-Bera `JB` (`p`) | Skewness | **Excess Kurtosis** | **GARCH(1,1) Triggered (`ARCH p < 0.10`)?** |
|---|---|---:|---:|---:|---:|---:|---|
| (a) Main OLS Market Model | `0.5330`, `0.5522`, `0.6142` | `0.0096` | `0.1224` | `91.24` (`<0.0001`) | `-0.212` | **`+3.126`** | **YES** |
| (b1) Food-Sector Benchmark (1-Factor) | `0.5057`, `0.5789`, `0.5255` | `0.3053` | `0.6586` | `650.86` (`<0.0001`) | `-0.229` | **`+8.414`** | **NO** |
| (b2) 2-Factor (Market + Orth. Food) | `0.1676`, `0.2300`, `0.4304` | `0.0871` | `0.6246` | `1848.51` (`<0.0001`) | `-0.756` | **`+14.120`** | **YES** |
| (c) Market Model + Shared Earnings Dummy | `0.5991`, `0.4934`, `0.5947` | `0.0185` | `0.1849` | `87.15` (`<0.0001`) | `+0.013` | **`+3.083`** | **YES** |
| (c2) Market Model + 4 Separate Earnings Indicators | `0.4669`, `0.6311`, `0.5803` | `0.3566` | `0.0166` | `0.40` (`0.8172`) | `-0.076` | **`+0.144`** | **YES** |

**GARCH(1,1) Trigger Outcome — TRIGGERED ON `(a)`, `(b2)`, `(c)`, AND `(c2)` (NOT ON `(b1)`):** Engle's ARCH-LM test falls below `0.10` at lag 1 on `(a)` (`p = 0.0096`), `(b2)` (`p = 0.0871`), and `(c)` (`p = 0.0185`), and at lag 5 on `(c2)` (`p(1) = 0.3566`, `p(5) = 0.0166`; row-deleted `N = 216` gives `ARCH-LM p(1) = 0.0798`, `p(5) = 0.0486`). Triggered GARCH(1,1) checks use the File A unconditional variance for all event windows (without updating on File B) and are secondary checks that cannot change the headline conclusion (which rests on OLS models `(a)` and `(b1)`).

### Triggered Secondary GARCH(1,1) Baseline Fits on File A (`N = 220`, Gaussian QML)

| Triggered Spec | Mean `alpha` | Primary `beta` | Secondary Coef | `omega` (`%^2`) | `alpha_1` | `beta_1` | Uncond. SD | Std-Resid `ARCH p(1, 5)` | Ex-Ante 2-Day `5% Cutoff` (`80% MDE`) | Ex-Ante 5-Day `5% Cutoff` (`80% MDE`) |
|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| (a) Main OLS Market Model — GARCH(1,1) | `+0.000601` | `-0.0493` | — | `0.5185` | `0.2451` | `0.4667` | `1.341%` | `0.612`, `0.940` | `±3.73%` (`±5.33%`) | `±5.93%` (`±8.48%`) |
| (b2) 2-Factor (Market + Orth. Food) — GARCH(1,1) | `+0.000366` | `-0.0498` | `+1.2039` | `0.7134` | `0.0888` | `0.0000` | `0.885%` | `0.952`, `0.993` | `±2.46%` (`±3.52%`) | `±3.92%` (`±5.60%`) |
| (c) Market Model + Shared Earnings Dummy — GARCH(1,1) | `+0.000602` | `-0.0491` | `-0.0014` | `0.5318` | `0.2485` | `0.4558` | `1.341%` | `0.624`, `0.932` | `±3.73%` (`±5.33%`) | `±5.93%` (`±8.48%`) |
| (c2) Market Model + 4 Separate Earnings Indicators — GARCH(1,1) | `+0.000281` | `-0.0628` | 4 separate indicators | `0.0822` | `0.0274` | `0.9120` | `1.165%` | `0.838`, `0.157` | `±3.25%` (`±4.64%`) | `±5.17%` (`±7.38%`) |

## 3. File A Descriptive Empirical Block Cutoffs (2-Day and 5-Day Windows)

### 3.1 Two-Day Empirical Block Cutoffs (`CAR[0,+1]` and `CAR[-1,0]`)

| Model | Overlapping `q_2.5%` to `q_97.5%` (`M`) | **Overlapping 95% `abs(S_k)`** | Non-Overlap 1 `q_2.5%` to `q_97.5%` (`M`) | **Non-Overlap 1 95% `abs(S_k)`** | Non-Overlap 2 `q_2.5%` to `q_97.5%` (`M`) | **Non-Overlap 2 95% `abs(S_k)`** |
|---|---|---|---|---|---|---|
| (a) Main OLS Market Model | `-3.36%` to `+2.94%` (`219`) | **`±3.20%`** | `-3.36%` to `+2.95%` (`110`) | **`±3.11%`** | `-3.38%` to `+2.84%` (`109`) | **`±3.25%`** |
| (b1) Food-Sector Benchmark (1-Factor) | `-2.15%` to `+2.76%` (`219`) | **`±2.59%`** | `-2.06%` to `+2.10%` (`110`) | **`±2.09%`** | `-2.21%` to `+2.87%` (`109`) | **`±2.77%`** |
| (b2) 2-Factor (Market + Orth. Food) | `-2.20%` to `+2.16%` (`219`) | **`±2.24%`** | `-2.16%` to `+1.65%` (`110`) | **`±2.09%`** | `-2.08%` to `+2.64%` (`109`) | **`±2.39%`** |
| (c) Market Model + Shared Earnings Dummy | `-3.38%` to `+2.96%` (`219`) | **`±3.33%`** | `-3.38%` to `+2.92%` (`110`) | **`±3.23%`** | `-3.39%` to `+3.03%` (`109`) | **`±3.31%`** |
| (c2) Market Model + 4 Separate Earnings Indicators | `-3.32%` to `+2.70%` (`211`) | **`±3.00%`** | `-3.36%` to `+2.44%` (`106`) | **`±2.93%`** | `-3.14%` to `+2.73%` (`105`) | **`±2.99%`** |

### 3.2 Five-Day Overlapping Empirical Block Cutoffs (`CAR[0,+4]`)

| Model | Overlapping 5-Day Blocks (`M`) | `q_2.5%` to `q_97.5%` | **Overlapping 5-Day 95% `abs(S_5,k)` Cutoff** |
|---|---:|---|---:|
| (a) Main OLS Market Model | `216` | `-5.52%` to `+4.40%` | **`±4.75%`** |
| (b1) Food-Sector Benchmark (1-Factor) | `216` | `-3.96%` to `+3.77%` | **`±3.92%`** |
| (b2) 2-Factor (Market + Orth. Food) | `216` | `-3.49%` to `+3.54%` | **`±3.58%`** |
| (c) Market Model + Shared Earnings Dummy | `216` | `-5.50%` to `+4.43%` | **`±4.90%`** |
| (c2) Market Model + 4 Separate Earnings Indicators | `196` | `-4.71%` to `+4.24%` | **`±4.31%`** |

## 4. Five Largest Main OLS Residuals and Five Highest-Volume Days in File A

### 4.1 Five Largest Main OLS Residuals (Ranked by `abs(e_t)`)

| Rank | Date | Rel. Day | Raw `R_SJM` | `R_mkt` | `R_food` | Main OLS Residual `e_t` | Share Volume | News / Primary-Source Check |
|---:|---|---:|---:|---:|---:|---:|---:|---|
| `1` | `2022-03-01` | `-58` | `-6.26%` | `-1.55%` | `-0.41%` | **`-6.33%`** | `1,865,300` | FY 2022 Q3 financial results furnished pre-open (07:16 EST) on Form 8-K (0000091419-22-000015) and Q3 Form 10-Q (0000091419-22-000017), both verified on opened SEC EDGAR filings. |
| `2` | `2021-11-23` | `-124` | `+5.69%` | `-0.01%` | `+0.70%` | **`+5.66%`** | `2,006,600` | FY 2022 Q2 financial results furnished pre-open (07:15 EST) on Form 8-K (0000091419-21-000105) and Q2 Form 10-Q (0000091419-21-000107), both verified on opened SEC EDGAR filings. |
| `3` | `2022-03-02` | `-57` | `+3.47%` | `+1.82%` | `+1.13%` | **`+3.49%`** | `1,692,900` | One session after FY 2022 Q3 results (2022-03-01 Form 8-K, opened on EDGAR) and one session before Smucker's 2022-03-03 Item 8.01 Form 8-K (0000091419-22-000019, opened on EDGAR) announcing a planned 2,000,000-share Rule 10b-18 repurchase program for March 3-31, 2022; standalone March 2 Smucker news not found (checked SEC EDGAR CIK 0000091419 and Google web search). |
| `4` | `2021-12-16` | `-108` | `+3.10%` | `-1.19%` | `+1.56%` | **`+3.04%`** | `837,000` | Packaged-food sector advance against a declining broad market (R_food = +1.56% vs. R_mkt = -1.19%; Model (b1) residual = +1.40%); standalone December 16 Smucker news not found (checked SEC EDGAR CIK 0000091419 and Google web search). |
| `5` | `2021-08-04` | `-202` | `-3.00%` | `-0.39%` | `-2.33%` | **`-3.03%`** | `700,800` | Packaged-food sector decline (R_food = -2.33% vs. R_mkt = -0.39%; Model (b1) residual = -0.45%); standalone August 4 Smucker news not found (checked SEC EDGAR CIK 0000091419 and Google web search). |

### 4.2 Five Highest-Volume Sessions in File A

| Rank | Date | Rel. Day | Share Volume | vs. File A Mean (`807,043`) | Raw `R_SJM` | Main OLS Residual `e_t` | News / Primary-Source Check |
|---:|---|---:|---:|---:|---:|---:|---|
| `1` | `2021-11-23` | `-124` | **`2,006,600`** | `2.49x` | `+5.69%` | `+5.66%` | FY 2022 Q2 financial results furnished pre-open (07:15 EST) on Form 8-K (0000091419-21-000105) and Q2 Form 10-Q (0000091419-21-000107), both verified on opened SEC EDGAR filings. |
| `2` | `2021-08-26` | `-186` | **`1,991,900`** | `2.47x` | `-2.64%` | `-2.68%` | FY 2022 Q1 financial results furnished pre-open (07:16 EDT) on Form 8-K (0000091419-21-000080) and Q1 Form 10-Q (0000091419-21-000083), both verified on opened SEC EDGAR filings. |
| `3` | `2022-03-01` | `-58` | **`1,865,300`** | `2.31x` | `-6.26%` | `-6.33%` | FY 2022 Q3 financial results furnished pre-open (07:16 EST) on Form 8-K (0000091419-22-000015) and Q3 Form 10-Q (0000091419-22-000017), both verified on opened SEC EDGAR filings. |
| `4` | `2021-09-17` | `-171` | **`1,779,300`** | `2.20x` | `+0.25%` | `+0.21%` | Third Friday of September 2021 (quarterly U.S. derivatives expiration and S&P index rebalance date per web search summary; spglobal.com not opened directly); standalone September 17 Smucker news not found (checked SEC EDGAR CIK 0000091419 and Google web search). |
| `5` | `2021-11-30` | `-120` | **`1,724,500`** | `2.14x` | `-2.24%` | `-2.32%` | Month-end close coinciding with MSCI November 2021 Semi-Annual Index Review implementation date (search summary only; msci.com not opened directly) and one day before closing the private-label dry pet food sale on December 1, 2021 (verified in opened Q3 FY22 Form 10-Q Note 4); standalone November 30 Smucker filing not found on SEC EDGAR CIK 0000091419. |

## 5. Pre-Event `SJM` Share Volume Baseline (`N = 220`, `2021-05-26` to `2022-04-07`)

| Volume Metric | Estimation Window (`N = 220`) |
|---|---:|
| **Mean (Average) Daily Volume** | **`807,043` shares** |
| **Median Daily Volume** | **`722,700` shares** |
| Standard Deviation | `318,884` shares |
| Interquartile Range (`25th` – `75th` pct) | `586,950` – `924,175` shares |
| Minimum – Maximum Daily Volume | `326,700` – `2,006,600` shares |

