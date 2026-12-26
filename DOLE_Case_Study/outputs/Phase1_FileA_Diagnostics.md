# Phase 1 (Blinded) File A Baseline & Residual Diagnostics Report — Dole plc (`NYSE: DOLE`)

**Author:** Kinley Tenzin  
**Entity:** Dole plc (`NYSE: DOLE`, SEC CIK `0001857475`; Foreign Private Issuer filing Form 20-F and Form 6-K)  
**Blinding Status:** **STRICTLY BLINDED (File A only)** — Hard cutoff enforced at `2023-12-26` (`< 2024-01-11` by 11 NYSE sessions; File B starts `2023-12-27`; `0` post-`2023-12-26` observations downloaded or inspected)  
**Estimation Window:** `2023-02-10` (Day `-250`) through `2023-12-26` (Day `-31`), `N = 220` NYSE trading sessions relative to primary `Day 0 = 2024-02-09`  
**Generated (UTC):** `2026-12-26T02:22:55Z`

---

## 1. Fitted Baseline & Pre-Specified Secondary Models (`N = 220`)

All return series are in **decimal daily simple total-return units** (`R_DOLE = (P_t + Div_t)/P_{t-1} - 1`; Kenneth French `R_mkt = (Mkt-RF + RF)/100` and value-weighted 48-Industry Food Products `R_food = Food/100`). Every number below comes from `outputs/phase1_file_a_models_and_diagnostics.csv` and `outputs/phase1_file_a_summary.json`.

- **File A Sample Means (`N = 220`):** `mean(R_DOLE) = +0.000696` (`+0.0696%`), `mean(R_mkt) = +0.000816` (`+0.0816%`), `mean(R_food) = -0.000154` (`-0.0154%`).
- **Frozen Auxiliary Food Orthogonalization (`R_food = gamma_0 + gamma_1 * R_mkt + R_food_orth` on File A, `N = 220`):** `gamma_0 = -0.000479`, `gamma_1 = 0.3986` (`t = 6.82`), `R² = 0.1757`.

| Specification | N (`df`) | `alpha` (daily) | Primary `beta` (`t`-stat) | Secondary Coef (`t`-stat) | `R²` (`Adj R²`) | Residual SD `s` | 2-Day `SE(CAR)` | **Two-Sided 5% Significance Cutoff** (`± t_0.975·SE`) | **80%-Power MDE** (`~ ±2.81·SE`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| (a) Main OLS Market Model | `220` (`218`) | `+0.000274` | `0.5167` (`4.06`) | — | `0.0702` (`0.0659`) | `0.01569` (`1.57%`) | `0.02229` (`2.23%`) | **`±4.39%`** (`±0.04393`) | **`±6.27%`** (`±0.06272`) |
| (b1) Food-Sector Benchmark (1-Factor) | `220` (`218`) | `+0.000749` | `0.3437` (`2.51`) | — | `0.0281` (`0.0236`) | `0.01604` (`1.60%`) | `0.02279` (`2.28%`) | **`±4.49%`** (`±0.04491`) | **`±6.41%`** (`±0.06413`) |
| (b2) 2-Factor (Market + Orth. Food) | `220` (`217`) | `+0.000274` | `0.5167` (`4.06`) | `+0.1408` (`0.95`) | `0.0741` (`0.0655`) | `0.01569` (`1.57%`) | `0.02229` (`2.23%`) | **`±4.39%`** (`±0.04394`) | **`±6.27%`** (`±0.06274`) |
| (c) Market Model + Shared Earnings Dummy | `220` (`217`) | `+0.000208` | `0.5205` (`4.07`) | `+0.0034` (`0.43`) | `0.0710` (`0.0624`) | `0.01572` (`1.57%`) | `0.02233` (`2.23%`) | **`±4.40%`** (`±0.04402`) | **`±6.28%`** (`±0.06285`) |
| (c2) Market Model + 4 Separate Earnings Indicators | `220` (`214`) | `+0.000263` | `0.4596` (`4.01`) | 4 separate indicators | `0.2820` (`0.2652`) | `0.01392` (`1.39%`) | `0.01977` (`1.98%`) | **`±3.90%`** (`±0.03897`) | **`±5.56%`** (`±0.05564`) |

### Notes on Decision Hierarchy, Cutoffs, Model `(c2)`, and Near-Identity

1. **Primary test, 5% significance cutoff, and 80%-power MDE:** The main conclusion rests exclusively on Model `(a)` (`CAR[0,+1]` on `2024-02-09` and `2024-02-12`, two-sided `5%`). At average File A market return, Model `(a)` has a **two-sided 5% significance cutoff** of **`±4.39%`** (`±$0.54/share` on the `2023-12-26` close of `$12.32`) and an **80%-power ex-ante MDE** of **`±6.27%`**. A null main result is worded **"no detectable effect"** and reported with its 80%-power MDE.
2. **Why Model `(c2)` uses four separate single-day earnings indicators (`N = 220`, `df = 214`):** The four 2023 Form 6-K earnings days have opposite-signed residuals (`+7.75%` on `2023-05-18` and `+2.38%` on `2023-08-17` vs. `-1.44%` on `2023-03-07` and `-7.34%` on `2023-11-16`), so one shared dummy in `(c)` cancels out (`delta_earn = +0.0034`, `t = 0.43`). Assigning four separate single-day indicators in `(c2)` (`-1.52%`, `+7.81%`, `+2.33%`, `-7.35%`; full-model `R² = 0.2820`, non-earnings market `R² = 0.0700`) yields the exact non-earnings slope `beta_mkt = 0.4596`, cuts `s` to **`1.392%`**, lowers the 5% significance cutoff to **`±3.90%`** (`80%-power MDE = ±5.56%`), and preserves contiguous calendar-day spacing for time-series lag tests.
3. **Models `(a)`, `(b2)`, and `(c)` are nearly identical (not independent evidence):** Their File A residuals correlate with Model `(a)` at **`r = 0.9979`** (`(b2)`) and **`r = 0.9996`** (`(c)`), so agreement among `(a)`, `(b2)`, and `(c)` is not independent evidence.
4. **Dividend-formula cross-check:** Re-fitting Main OLS with Yahoo `Adj Close` ratios gives `beta_mkt = 0.5170`, `s = 1.569%`, and 5% cutoff `±4.39%` (difference `0.0010%`).

### File A Form 6-K Quarterly Earnings Sessions

| Session Date | Relative Day | Fiscal Period | Raw Total Return `R_DOLE` | Market Return `R_mkt` | Main OLS Residual `e_t` | `(c2)` Day Indicator | Share Volume |
|---|---:|---|---:|---:|---:|---:|---:|
| `2023-03-07` | `-234` | Q4 / FY 2022 | `-2.15%` | `-1.43%` | `-1.44%` | `-1.52%` | `757,000` |
| `2023-05-18` | `-183` | Q1 2023 | `+8.30%` | `+1.01%` | `+7.75%` | `+7.81%` | `1,790,000` |
| `2023-08-17` | `-121` | Q2 2023 | `+1.97%` | `-0.84%` | `+2.38%` | `+2.33%` | `1,596,300` |
| `2023-11-16` | `-57` | Q3 2023 | `-7.36%` | `-0.09%` | `-7.34%` | `-7.35%` | `1,470,400` |

## 2. Residual Diagnostics & GARCH(1,1) Trigger Evaluation (`N = 220` Across All Models)

| Model | Ljung-Box `p(1)` | Ljung-Box `p(5)` | Ljung-Box `p(10)` | ARCH-LM `p(1)` | ARCH-LM `p(5)` | Jarque-Bera `JB` (`p`) | Skewness | **Excess Kurtosis** | **GARCH(1,1) Triggered (`ARCH p < 0.10`)?** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| (a) Main OLS Market Model | `0.5664` | `0.3774` | `0.5105` | `0.5418` | `0.6742` | `270.51` (`<0.0001`) | `-0.040` | **`+5.432`** | **NO** |
| (b1) Food-Sector Benchmark (1-Factor) | `0.3987` | `0.2122` | `0.4378` | `0.8456` | `0.6942` | `319.23` (`<0.0001`) | `-0.006` | **`+5.901`** | **NO** |
| (b2) 2-Factor (Market + Orth. Food) | `0.4829` | `0.3728` | `0.5290` | `0.5747` | `0.7381` | `295.84` (`<0.0001`) | `-0.037` | **`+5.681`** | **NO** |
| (c) Market Model + Shared Earnings Dummy | `0.6133` | `0.3703` | `0.5079` | `0.6309` | `0.6387` | `270.55` (`<0.0001`) | `-0.178` | **`+5.421`** | **NO** |
| (c2) Market Model + 4 Separate Earnings Indicators | `0.7889` | `0.5045` | `0.7349` | `0.1524` | `0.7379` | `69.66` (`<0.0001`) | `-0.195` | **`+2.729`** | **NO** |

**GARCH(1,1) Trigger Outcome — NOT TRIGGERED:** Engle's ARCH-LM p-values exceed `0.10` across all five models—including Model `(c2)` (`ARCH-LM p(1) = 0.1524`, `p(5) = 0.7379`), so **GARCH(1,1) is not triggered** and no GARCH model is estimated. *(Disclosure: physically deleting the four earnings rows to form a stitched `N = 216` vector across omitted calendar dates instead yields `ARCH-LM p(1) = 0.0955` and `p(5) = 0.6430`.)*

## 3. File A Descriptive 2-Day Empirical Bounds (All Overlapping Pairs Reference + Both Non-Overlapping Pairings)

All overlapping adjacent 2-day residual sums (`219` pairs; `211` earnings-free pairs for `(c2)`) serve as the descriptive reference, shown alongside Non-Overlapping Pairing 1 (`(1,2), (3,4), ...`; `110` pairs; `106` for `(c2)`) and Non-Overlapping Pairing 2 (`(2,3), (4,5), ...`; `109` pairs; `105` for `(c2)`). For `(c2)`, any pair containing one of the four earnings days is omitted. Phase 2 reports one-sided and two-sided tail counts across all three pairings.

| Model | Overlapping Pairs `q_2.5%` to `q_97.5%` (`M`) | **Overlapping 95% `abs(S_k)` Cutoff** | Non-Overlap 1 `q_2.5%` to `q_97.5%` (`M`) | **Non-Overlap 1 95% `abs(S_k)` Cutoff** | Non-Overlap 2 `q_2.5%` to `q_97.5%` (`M`) | **Non-Overlap 2 95% `abs(S_k)` Cutoff** |
|---|---|---|---|---|---|---|
| (a) Main OLS Market Model | `-4.33%` to `+3.92%` (`219`) | **`±4.08%`** | `-3.31%` to `+3.69%` (`110`) | **`±3.58%`** | `-4.47%` to `+4.03%` (`109`) | **`±4.34%`** |
| (b1) Food-Sector Benchmark (1-Factor) | `-4.35%` to `+3.72%` (`219`) | **`±3.99%`** | `-3.55%` to `+3.19%` (`110`) | **`±3.35%`** | `-4.68%` to `+3.80%` (`109`) | **`±4.07%`** |
| (b2) 2-Factor (Market + Orth. Food) | `-4.35%` to `+3.93%` (`219`) | **`±4.07%`** | `-3.22%` to `+3.61%` (`110`) | **`±3.50%`** | `-4.59%` to `+4.01%` (`109`) | **`±4.40%`** |
| (c) Market Model + Shared Earnings Dummy | `-4.31%` to `+3.94%` (`219`) | **`±4.09%`** | `-3.29%` to `+3.71%` (`110`) | **`±3.58%`** | `-4.56%` to `+4.04%` (`109`) | **`±4.32%`** |
| (c2) Market Model + 4 Separate Earnings Indicators | `-3.59%` to `+3.77%` (`211`) | **`±3.76%`** | `-3.04%` to `+3.40%` (`106`) | **`±3.30%`** | `-3.98%` to `+3.88%` (`105`) | **`±3.98%`** |

## 4. Five Largest Main OLS Residuals and Five Highest-Volume Days in File A

### 4.1 Five Largest Main OLS Residuals (Ranked by `abs(e_t)`)

| Rank | Session Date | Rel. Day | Raw `R_DOLE` | `R_mkt` | Main OLS Residual `e_t` | Share Volume | News / Primary-Source Check |
|---:|---|---:|---:|---:|---:|---:|---|
| `1` | `2023-05-18` | `-183` | `+8.30%` | `+1.01%` | **`+7.75%`** | `1,790,000` | Q1 2023 financial results furnished pre-market (06:02 EDT) on Form 6-K (0001628280-23-018827, opened on EDGAR). |
| `2` | `2023-11-16` | `-57` | `-7.36%` | `-0.09%` | **`-7.34%`** | `1,470,400` | Q3 2023 financial results furnished pre-market (06:02 EST) on Form 6-K (0001857475-23-000035, opened on EDGAR). |
| `3` | `2023-08-18` | `-120` | `-6.92%` | `+0.06%` | **`-6.98%`** | `1,676,800` | One session after Q2 2023 results (2023-08-17 Form 6-K); SC 13G/A (0001193125-23-219108, filed 2023-08-23 by Bruce C. Taylor / Taylor Fresh Foods, opened on EDGAR) has event date August 18, 2023 and reports 4.4% ownership, does not say when shares were sold, and shows no link to the price drop. |
| `4` | `2023-10-23` | `-75` | `+3.96%` | `-0.21%` | **`+4.04%`** | `478,300` | Company-specific news not found (checked SEC EDGAR CIK 0001857475 filings and Google web news for Oct 20-23, 2023). |
| `5` | `2023-03-09` | `-232` | `+2.69%` | `-2.00%` | **`+3.70%`** | `429,400` | Two sessions after Q4 2022 results (2023-03-07 Form 6-K, opened on EDGAR) on a -2.00% broad-market bank-selloff day; standalone Mar 9 Dole news not found (checked EDGAR and Google web news). |

### 4.2 Five Highest-Volume Sessions in File A

| Rank | Session Date | Rel. Day | Share Volume | vs. File A Mean (`ADTV`) | Raw `R_DOLE` | Main OLS Residual `e_t` | News / Primary-Source Check |
|---:|---|---:|---:|---:|---:|---:|---|
| `1` | `2023-06-23` | `-159` | **`10,957,000`** | `19.36x` | `-2.13%` | `-1.74%` | 2023 FTSE Russell US Indexes annual reconstitution effective at market close on Fri Jun 23, 2023 (verified on opened LSEG/FTSE Russell schedule press release; zero Dole EDGAR filings). |
| `2` | `2023-12-13` | `-39` | **`1,954,900`** | `3.45x` | `+4.06%` | `+3.23%` | Dole $0.08/sh Q3 2023 ex-dividend date (verified on opened 2023-11-16 Form 6-K and Yahoo distribution record) on Dec 2023 FOMC day (R_mkt = +1.56%); no other Dole EDGAR filing. |
| `3` | `2023-05-18` | `-183` | **`1,790,000`** | `3.16x` | `+8.30%` | `+7.75%` | Q1 2023 financial results furnished pre-market (06:02 EDT) on Form 6-K (0001628280-23-018827, opened on EDGAR). |
| `4` | `2023-08-18` | `-120` | **`1,676,800`** | `2.96x` | `-6.92%` | `-6.98%` | One session after Q2 2023 results (2023-08-17 Form 6-K); SC 13G/A (0001193125-23-219108, filed 2023-08-23 by Bruce C. Taylor / Taylor Fresh Foods, opened on EDGAR) has event date August 18, 2023 and reports 4.4% ownership, does not say when shares were sold, and shows no link to the price drop. |
| `5` | `2023-05-31` | `-175` | **`1,625,400`** | `2.87x` | `+0.07%` | `+0.35%` | Month-end close coinciding with MSCI May 2023 Index Review effective date (search summary only; msci.com not opened directly; Dole-specific news not found on EDGAR or Google web search). |

## 5. Pre-Event `DOLE` Share Volume Baselines

| Volume Metric | Estimation Window (`N = 220`, `2023-02-10` to `2023-12-26`) | Full File A (`N = 240`, `2023-01-12` to `2023-12-26`) |
|---|---:|---:|
| **Mean (Average) Daily Volume** | **`565,926` shares** | `556,662` shares |
| **Median Daily Volume** | **`429,350` shares** | `425,750` shares |
| Standard Deviation | `768,463` shares | `739,687` shares |
| Interquartile Range (`25th` – `75th` pct) | `321,250` – `601,775` shares | `321,250` – `591,100` shares |
| Minimum – Maximum Daily Volume | `173,800` – `10,957,000` shares | `173,800` – `10,957,000` shares |

