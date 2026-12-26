# The J.M. Smucker Company (NYSE: SJM) — 2022 Jif Recall

Author: Kinley Tenzin  
Date: 26 December 2026

## 1. Main Finding

The evidence on Smucker's May 2022 Jif recall is mixed. Over May 23 and 24, 2022, the first two trading days after the announcement, the stock did about as well as the market model predicted (+0.07%, 95% CI -3.60% to +3.74%, p = 0.97). But food stocks rose over those two days, and Smucker returned 2.96% less than the food-stock model predicted (95% CI -5.67% to -0.26%, p = 0.032).

The rule, set before any event-period prices were downloaded, was to claim a loss only if both tests showed one. They do not, so this study does not claim a detectable loss. It does not show that the recall was harmless either.

Why two tests: In the earlier data, the market model explains 0.05% of Smucker's daily moves and the food-stock model 47%, so the market model alone is a weak yardstick. The rule was changed after seeing that data and before any event-period prices. Market and food-stock returns for May 23 and 24 were already known from the Fresh Del Monte case, so a gap of about 3 points between the tests was known in advance.

In dollars: Smucker was worth about $13.6 billion at the May 20 close ($125.31 a share and 108,458,394 shares, from the Form 10-Q filed March 1, 2022). On that value, the 2.96% shortfall is about $403 million, with a 95% range of $36 million to $770 million.

Cautions: If the 5% were split between the two tests, the cutoff would be 0.025, and p = 0.032 would miss it. The models also assume the event days were as calm as the earlier data; if they were not, p = 0.032 looks stronger than it is. The tests reliably detect only true moves of about 5.2% (market) and 3.9% (food stocks). On May 18, before the recall, Smucker fell 10.49% and food stocks fell 6.79%. That drop is not part of the test.

## 2. Chronology and Design

Smucker's PR Newswire release (301552366) went out May 20, 2022 at 9:40 PM Eastern Time (ET), after the close, recalling select Jif peanut butter for *Salmonella* Senftenberg. U.S. Food and Drug Administration (FDA) May 20 notices (untimed) named Smucker's Lexington, Kentucky plant; Centers for Disease Control and Prevention (CDC) posted May 21 and Canadian Food Inspection Agency (CFIA) May 22. Day 0 is May 23.

How the test works: Ordinary least squares (OLS) models on 220 New York Stock Exchange (NYSE) days (2021-05-26–2022-04-07, File A) relate SJM to the U.S. market (a) or food stocks (b1). The abnormal return (AR) is the actual return minus the predicted return, and the cumulative abnormal return (CAR) adds them up. SE is the standard error, df the degrees of freedom, and MDE the smallest true effect the test would detect 80% of the time. Confidence intervals (CI) are 95%; checks: (b2) two-factor, (c) shared earnings indicator, (c2) four separate indicators.

### Table 1 — Chronology and Competing News

| Date (Time ET) | First Reacting Session (Rel. Day) | Public Event / Screen Item | Names Smucker / Jif? | Verification Status & Primary Source |
|---|---|---|---|---|
| 2022-05-12 / 2022-05-13 | 2022-05-12 (Day -7) | $0.99 per share quarterly dividend ex-dividend date May 12 (record date May 13, payable June 1). | Yes (corporate) | Verified in opened first-quarter (Q1) fiscal year (FY) 2023 Form 10-Q & File B dividend feed |
| 2022-05-13 to 2022-05-19 | Days -6 to -2 | Pre-May 20 public link naming Jif or Smucker in the outbreak. | — | **Not found** across opened FDA, CDC archive, Food Safety News, and U.S. Securities and Exchange Commission (SEC) Electronic Data Gathering, Analysis, and Retrieval (EDGAR) pages & web search |
| 2022-05-20 (untimed) | 2022-05-20 or 05-23 (Day -1 / 0) | FDA outbreak and recall pages dated May 20 with no posting clock time; FDA's May 20 outbreak update identifies Smucker's Lexington, Kentucky facility (whole-genome sequencing matched a 2010 Lexington plant sample). | Yes | Verified on opened FDA outbreak and recall pages (checked via May 20 & 23 window) |
| **2022-05-20 (9:40 PM)** | **2022-05-23 (Day 0)** | **Focal wire release:** Smucker recalls select Jif products sold in the U.S. via PR Newswire (301552366) after NYSE close. | **Yes** | **Verified on opened PR Newswire release (21:40 ET)** |
| 2022-05-21 & 2022-05-22 | 2022-05-23 (Day 0) | CDC posts initial outbreak alert (Sat May 21, untimed, naming Jif; 14 illnesses, 2 hospitalizations, 12 states); Food Safety News reports (May 21, 1:22 PM); CFIA recalls Jif in Canada (Sun May 22). | Yes | Verified on opened CDC archive, Food Safety News, and CFIA pages |
| 2022-05-21 to 2022-06-08 | Days 0 to +11 | 19 downstream recalls of Jif-containing products on FDA's master table; FDA and CDC update outbreak on May 26 (Day +3, 16 illnesses). | Yes (supplier) | Verified on opened FDA master recall table & FDA/CDC outbreak pages |
| 2022-05-16 to 2022-05-31 | Days -5 to +5 | Competing-news screen (Central Index Key [CIK] 0000091419): 0 Smucker corporate SEC filings (Mar 4–Jun 6), 0 insider Form 4 trades (May 20–27), and 0 filings by Hormel, Campbell, Conagra, or General Mills; Federal Reserve minutes May 25 (2:00 PM), U.S. gross domestic product (GDP) May 26 and personal consumption expenditures (PCE) May 27 (8:30 AM). | 0 SJM SEC filings | Verified on opened SEC EDGAR indices; non-EDGAR Smucker news **not found** in web search |
| 2022-06-07 (7:15 AM) & 06-10 (4:11 PM) | 2022-06-07 (Day +10) & 06-13 | FY 2022 fourth-quarter (Q4) Form 8-K records $52.3 million recall reserve ($49.8 million insurance receivable in Form 10-K) and guides to $0.90 FY 2023 adjusted earnings-per-share impact (~$125.0 million pre-tax in 10-K); June 10 Form 8-K announces restart of Lexington Jif production and shipments. | Yes | Verified on opened June 7 and June 10 Form 8-K & FY 2022 Form 10-K filings |

## 3. Results

![Figure 1 — The J.M. Smucker Company Event-Window Trajectory](sjm_car_plot.png)

*Figure 1: Cumulative abnormal returns (%) and volume (thousands), May 16–31, 2022 (`sjm_car_plot.png`); lines start Day -5, (c) under (a).*

May 23 volume was 1,519,100 shares (mean 807,043, median 722,700; AR -2.04%, p = 0.123 in (a); -3.60%, p < 0.001 in (b1)); May 24 was 1,258,200 (+2.12%, p = 0.110; +0.64%, p = 0.507). Secondary windows leave the conclusion unchanged: May 20–23 (-4.78%, p < 0.001 in (b1); -2.90%, p = 0.121 in (a)) and May 23–27 (-3.83%, p = 0.079; +0.31%, p = 0.919). No cause is given for any single day's move.

### Table 2 — Daily Returns and Volume

| Session Date | Rel. Day | Prev Close | Close | Div | R_SJM | R_mkt | R_food | R_food_orth | **AR (a)** (SE, t, p) | **AR (b1)** (SE, t, p) | AR (b2) | AR (c) | AR (c2) | Volume (vs. Mean / Med) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---:|---:|---:|---:|
| 2022-05-18* | -3 | $143.41 | $128.36 | $0.00 | -10.49% | -4.06% | -6.79% | -5.75% | **-10.64%** (1.36%, -7.83, <0.001) | **-3.07%** (1.10%, -2.81, 0.005) | -3.52% | -10.67% | -10.84% | 1,899,600 (2.35x / 2.63x) |
| 2022-05-19 | -2 | $128.36 | $126.36 | $0.00 | -1.56% | -0.35% | -0.77% | -0.70% | **-1.59%** (1.31%, -1.21, 0.226) | **-0.71%** (0.96%, -0.74, 0.457) | -0.73% | -1.61% | -1.62% | 1,264,800 (1.57x / 1.75x) |
| 2022-05-20 | -1 | $126.36 | $125.31 | $0.00 | -0.83% | -0.04% | +0.32% | +0.31% | **-0.86%** (1.31%, -0.65, 0.514) | **-1.18%** (0.96%, -1.23, 0.220) | -1.24% | -0.87% | -0.87% | 1,097,200 (1.36x / 1.52x) |
| **2022-05-23** | **0** | $125.31 | $122.72 | $0.00 | -2.07% | +1.75% | +1.41% | +0.93% | **-2.04%** (1.32%, -1.55, 0.123) | **-3.60%** (0.96%, -3.75, <0.001) | -3.20% | -2.04% | -1.97% | 1,519,100 (1.88x / 2.10x) |
| **2022-05-24** | **+1** | $122.72 | $125.39 | $0.00 | +2.18% | -1.21% | +1.41% | +1.71% | **+2.12%** (1.32%, +1.61, 0.110) | **+0.64%** (0.96%, +0.66, 0.507) | +0.00% | +2.10% | +2.05% | 1,258,200 (1.56x / 1.74x) |
| 2022-05-25 | +2 | $125.39 | $127.23 | $0.00 | +1.47% | +1.21% | +0.23% | -0.11% | **+1.48%** (1.32%, +1.12, 0.264) | **+1.22%** (0.96%, +1.28, 0.203) | +1.61% | +1.47% | +1.52% | 1,100,700 (1.36x / 1.52x) |
| 2022-05-26 | +3 | $127.23 | $125.65 | $0.00 | -1.24% | +2.18% | -0.44% | -1.03% | **-1.21%** (1.33%, -0.91, 0.364) | **-0.76%** (0.96%, -0.79, 0.429) | +0.07% | -1.20% | -1.11% | 983,600 (1.22x / 1.36x) |
| 2022-05-27 | +4 | $125.65 | $125.55 | $0.00 | -0.08% | +2.58% | +1.15% | +0.45% | **-0.03%** (1.33%, -0.02, 0.980) | **-1.33%** (0.96%, -1.39, 0.166) | -0.59% | -0.03% | +0.08% | 1,303,700 (1.62x / 1.80x) |
| 2022-05-31 | +5 | $125.55 | $125.37 | $0.00 | -0.14% | -0.71% | -0.23% | -0.06% | **-0.19%** (1.31%, -0.14, 0.885) | **+0.11%** (0.96%, +0.12, 0.907) | -0.11% | -0.20% | -0.23% | 1,675,600 (2.08x / 2.32x) |

*\*2022-05-18 (Day -3) is pre-recall context.*

### Table 3 — Primary Window (CAR[0,+1], May 23–24, 2022)

| Frozen File A OLS Model (N = 220) | df | File A beta (s) | AR(0) (May 23) | AR(+1) (May 24) | **CAR[0,+1]** | SE(CAR) | Actual 5% Cutoff | Actual 80% MDE | 95% CI | t-stat | Two-Sided p |
|---|---:|---|---:|---:|---:|---:|---:|---:|---|---:|---:|
| **(a) Main OLS Market [Co-headline]** | 218 | -0.0283 (1.309%) | -2.04% | +2.12% | **+0.07%** | 1.86% | ±3.67% | ±5.24% | [-3.60%, +3.74%] | +0.04 | **0.969** |
| **(b1) Food-Sector 1-Factor [Co-headline]** | 218 | +1.0925 (0.953%) | -3.60% | +0.64% | **-2.96%** | 1.37% | ±2.70% | ±3.86% | [-5.67%, -0.26%] | -2.16 | **0.032** |
| (b2) 2-Factor (Market + Orth. Food) | 217 | -0.0283 (0.891%) | -3.20% | +0.00% | **-3.20%** | 1.28% | ±2.53% | ±3.61% | [-5.72%, -0.67%] | -2.49 | 0.013 |
| (c) Market + Shared Earnings Indicator | 217 | -0.0344 (1.311%) | -2.04% | +2.10% | **+0.06%** | 1.86% | ±3.67% | ±5.24% | [-3.62%, +3.73%] | +0.03 | 0.976 |
| (c2) Market + 4 Earnings Indicators | 214 | -0.0756 (1.168%) | -1.97% | +2.05% | **+0.08%** | 1.66% | ±3.27% | ±4.67% | [-3.20%, +3.35%] | +0.05 | 0.964 |

## 4. Limits

1. **Cause and size:** The recall was company-caused (Lexington plant) and large ($52.3 million FY 2022 reserve; ~$125.0 million FY 2023 impact), so fault and size are inseparable.
2. **Benchmark overlap:** Smucker's Standard Industrial Classification (SIC 2033) is in Kenneth French's Food Products portfolio (SIC 2030–2039), slightly muting (b1) and (b2).
3. **Price source:** Only $0.99 dividends and share counts were checked against SEC filings; the $137.34 April 7 close matched two Yahoo pulls, while closes, volume, and splits have one source.
4. **Archives:** Searches lacked Factiva, Nexis, and Bloomberg.
5. **FDA time:** FDA's May 20 pages lack clock times (CDC's May 21 page is also untimed).
6. **Blinding:** Because the event is well known, blinding was limited; average prices paid for Smucker shares in May to July 2022, seen in a later filing, are logged in `data_provenance.md`.

## 5. Sources

- Releases: [PR Newswire](https://www.prnewswire.com/news-releases/the-j-m-smucker-co-issues-voluntary-recall-of-select-jif-products-sold-in-the-us-for-potential-salmonella-contamination-301552366.html), [Food Safety News](https://www.foodsafetynews.com/2022/05/salmonella-outbreak-linked-to-jif-peanut-butter-prompts-massive-recall/), [Jul 2021 div](https://investors.jmsmucker.com/news/news-details/2021/The-J.M.-Smucker-Co.-Announces-Dividend-Increase-07-08-2021/default.aspx), [Oct 2021 div](https://www.prnewswire.com/news-releases/the-jm-smucker-co-declares-dividend-and-authorizes-additional-shares-for-future-repurchase-301406890.html), [Jan 2022 div](https://www.prnewswire.com/news-releases/the-jm-smucker-co-declares-dividend-301466001.html)
- Agencies: [FDA recall](https://www.fda.gov/safety/recalls-market-withdrawals-safety-alerts/j-m-smucker-co-issues-voluntary-recall-select-jifr-products-sold-us-potential-salmonella), [FDA outbreak](https://www.fda.gov/food/outbreaks-foodborne-illness/outbreak-investigation-salmonella-peanut-butter-may-2022), [FDA table](https://www.fda.gov/safety/major-product-recalls/2022-recalls-food-products-associated-peanut-butter-jm-smucker-company-due-potential-risk-salmonella), [CDC archive](https://archive.cdc.gov/www_cdc_gov/salmonella/senftenberg-05-22/details.html), [CFIA](https://recalls-rappels.canada.ca/en/alert-recall/certain-jif-brand-peanut-butters-recalled-due-salmonella)
- SEC: [Third-quarter (Q3) FY22 10-Q](https://www.sec.gov/Archives/edgar/data/91419/000009141922000017/sjm-20220131.htm), [Q4 FY22 8-K](https://www.sec.gov/Archives/edgar/data/91419/000009141922000034/sjm20220602exhibit991.htm), [Jun 10 8-K](https://www.sec.gov/Archives/edgar/data/91419/000009141922000037/sjm-20220610.htm), [FY22 10-K](https://www.sec.gov/Archives/edgar/data/91419/000009141922000049/sjm-20220430.htm), [Q1 FY23 10-Q](https://www.sec.gov/Archives/edgar/data/91419/000009141922000096/sjm-20220731.htm)
- Data: [Yahoo Finance](https://finance.yahoo.com/quote/SJM/history/), [Kenneth French](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html)

---

## Appendix

**Diagnostics and GARCH:** File A (220 sessions, 2021-05-26–2022-04-07) excess kurtosis is +3.126 (a), +8.414 (b1), +14.120 (b2), +3.083 (c), +0.144 (c2) (Jarque-Bera p < 0.001 except (c2), 0.817; Ljung-Box p > 0.167). Engle's autoregressive conditional heteroskedasticity Lagrange multiplier (ARCH-LM) p < 0.10 on (a) (0.010), (b2) (0.087), (c) (0.018), and (c2) (lag-5 0.017; row-deleted lag-1 0.080), not (b1) (0.305, 0.659). Generalized autoregressive conditional heteroskedasticity (GARCH(1,1)) checks using File A unconditional standard deviations (SD: 1.341%, 0.885%, 1.341%, 1.165%) without File B updates match OLS (Table 4). Correlations with (a): 0.7204 (b1), 0.6789 (b2), 0.8839 (c2), 0.9987 (c).

**Freeze record:** `backups/SJM_Protocol_pre_FileA.md` locked 2026-12-26 16:01:27 Central Time (CT) (Secure Hash Algorithm 256-bit [SHA-256] `5e55c7cfab7a7d4c169bd2e5838d67bc149f9e4229b1d19daf5b286d975a472f`) before File A (16:03:43 CT). `SJM-Project-Note-and-Draft-Protocol.md` (`backups/SJM_Protocol_FROZEN.md`) froze 16:19:48 CT (SHA-256 `a4e24c40937de4bf07d0716833d7c4daa04757c05ab9a296adacf57fda581532`) before File B (36 sessions, April 8–May 31, 2022; 16:21:34 CT; attribution note in `data_provenance.md`). For Cases 1–2 comparison, Dole's rule on (a) reads "no detectable effect in the main test; secondary results differ".

### Table 4 — Secondary Windows and GARCH(1,1) Checks

| Window & Estimator | Model | **CAR** | SE(CAR) | Actual 5% Cutoff | Actual 80% MDE | 95% CI | t / z | Two-Sided p |
|---|---|---:|---:|---:|---:|---|---:|---:|
| **CAR[-1,0] (May 20 & 23) — OLS** | (a) Main OLS Market | **-2.90%** | 1.87% | ±3.68% | ±5.25% | [-6.58%, +0.77%] | -1.56 | 0.121 |
| CAR[-1,0] (May 20 & 23) — OLS | (b1) Food-Sector 1-Factor | **-4.78%** | 1.36% | ±2.68% | ±3.83% | [-7.46%, -2.10%] | -3.51 | <0.001 |
| CAR[-1,0] (May 20 & 23) — OLS | (b2) 2-Factor (Market + Orth. Food) | **-4.44%** | 1.27% | ±2.51% | ±3.58% | [-6.95%, -1.93%] | -3.49 | <0.001 |
| CAR[-1,0] (May 20 & 23) — OLS | (c) Market + Shared Earnings Indicator | **-2.91%** | 1.87% | ±3.68% | ±5.26% | [-6.59%, +0.77%] | -1.56 | 0.121 |
| CAR[-1,0] (May 20 & 23) — OLS | (c2) Market + 4 Earnings Indicators | **-2.84%** | 1.66% | ±3.28% | ±4.68% | [-6.12%, +0.44%] | -1.71 | 0.089 |
| **CAR[0,+4] (May 23–27, 5d) — OLS** | (a) Main OLS Market | **+0.31%** | 3.01% | ±5.94% | ±8.47% | [-5.63%, +6.24%] | +0.10 | 0.919 |
| CAR[0,+4] (May 23–27, 5d) — OLS | (b1) Food-Sector 1-Factor | **-3.83%** | 2.17% | ±4.29% | ±6.12% | [-8.12%, +0.45%] | -1.76 | 0.079 |
| CAR[0,+4] (May 23–27, 5d) — OLS | (b2) 2-Factor (Market + Orth. Food) | **-2.11%** | 2.05% | ±4.05% | ±5.78% | [-6.16%, +1.94%] | -1.03 | 0.305 |
| CAR[0,+4] (May 23–27, 5d) — OLS | (c) Market + Shared Earnings Indicator | **+0.30%** | 3.01% | ±5.94% | ±8.48% | [-5.64%, +6.24%] | +0.10 | 0.921 |
| CAR[0,+4] (May 23–27, 5d) — OLS | (c2) Market + 4 Earnings Indicators | **+0.56%** | 2.69% | ±5.30% | ±7.56% | [-4.74%, +5.86%] | +0.21 | 0.835 |
| **CAR[0,+1] (May 23 & 24) — GARCH** | (a) Market — GARCH(1,1) | **+0.02%** | 1.90% | ±3.73% | ±5.34% | [-3.72%, +3.75%] | +0.01 | 0.994 |
| CAR[0,+1] (May 23 & 24) — GARCH | (b2) 2-Factor — GARCH(1,1) | **-3.11%** | 1.27% | ±2.50% | ±3.57% | [-5.61%, -0.62%] | -2.45 | 0.014 |
| CAR[0,+1] (May 23 & 24) — GARCH | (c) Shared Indicator — GARCH(1,1) | **+0.01%** | 1.90% | ±3.73% | ±5.33% | [-3.72%, +3.75%] | +0.01 | 0.994 |
| CAR[0,+1] (May 23 & 24) — GARCH | (c2) 4 Indicators — GARCH(1,1) | **+0.09%** | 1.66% | ±3.25% | ±4.64% | [-3.16%, +3.33%] | +0.05 | 0.958 |
| **CAR[-1,0] (May 20 & 23) — GARCH** | (a) Market — GARCH(1,1) | **-2.93%** | 1.91% | ±3.74% | ±5.35% | [-6.67%, +0.81%] | -1.54 | 0.124 |
| CAR[-1,0] (May 20 & 23) — GARCH | (b2) 2-Factor — GARCH(1,1) | **-4.38%** | 1.26% | ±2.48% | ±3.54% | [-6.86%, -1.90%] | -3.47 | <0.001 |
| CAR[-1,0] (May 20 & 23) — GARCH | (c) Shared Indicator — GARCH(1,1) | **-2.93%** | 1.91% | ±3.74% | ±5.35% | [-6.68%, +0.81%] | -1.54 | 0.124 |
| CAR[-1,0] (May 20 & 23) — GARCH | (c2) 4 Indicators — GARCH(1,1) | **-2.85%** | 1.66% | ±3.25% | ±4.65% | [-6.10%, +0.41%] | -1.71 | 0.087 |
| **CAR[0,+4] (May 23–27, 5d) — GARCH** | (a) Market — GARCH(1,1) | **+0.28%** | 3.07% | ±6.02% | ±8.61% | [-5.75%, +6.30%] | +0.09 | 0.929 |
| CAR[0,+4] (May 23–27, 5d) — GARCH | (b2) 2-Factor — GARCH(1,1) | **-1.96%** | 2.04% | ±4.00% | ±5.71% | [-5.95%, +2.04%] | -0.96 | 0.338 |
| CAR[0,+4] (May 23–27, 5d) — GARCH | (c) Shared Indicator — GARCH(1,1) | **+0.27%** | 3.07% | ±6.02% | ±8.61% | [-5.75%, +6.30%] | +0.09 | 0.929 |
| CAR[0,+4] (May 23–27, 5d) — GARCH | (c2) 4 Indicators — GARCH(1,1) | **+0.52%** | 2.68% | ±5.26% | ±7.51% | [-4.73%, +5.78%] | +0.20 | 0.845 |

### Table 5 — Empirical Block Tail Counts

| Window & OLS Model | CAR | Overlapping (219 2d / 216 5d; 211 / 196 for c2): S <= CAR / S >= CAR / **abs(S) >= abs(CAR)** | Non-Overlap 1 (110; 106 for c2): S <= CAR / S >= CAR / **abs(S) >= abs(CAR)** | Non-Overlap 2 (109; 105 for c2): S <= CAR / S >= CAR / **abs(S) >= abs(CAR)** |
|---|---:|---|---|---|
| **CAR[0,+1] — (a) Market** | +0.07% | 106 (48.4%) / 113 (51.6%) / **211 (96.3%)** | 49 (44.5%) / 61 (55.5%) / **106 (96.4%)** | 57 (52.3%) / 52 (47.7%) / **105 (96.3%)** |
| **CAR[0,+1] — (b1) Food 1-Factor** | -2.96% | 2 (0.9%) / 217 (99.1%) / **7 (3.2%)** | 1 (0.9%) / 109 (99.1%) / **3 (2.7%)** | 1 (0.9%) / 108 (99.1%) / **4 (3.7%)** |
| CAR[0,+1] — (b2) 2-Factor | -3.20% | 2 (0.9%) / 217 (99.1%) / **5 (2.3%)** | 1 (0.9%) / 109 (99.1%) / **2 (1.8%)** | 1 (0.9%) / 108 (99.1%) / **3 (2.8%)** |
| CAR[0,+1] — (c) Shared Indicator | +0.06% | 105 (47.9%) / 114 (52.1%) / **213 (97.3%)** | 49 (44.5%) / 61 (55.5%) / **106 (96.4%)** | 56 (51.4%) / 53 (48.6%) / **107 (98.2%)** |
| CAR[0,+1] — (c2) 4 Indicators | +0.08% | 103 (48.8%) / 108 (51.2%) / **201 (95.3%)** | 50 (47.2%) / 56 (52.8%) / **98 (92.5%)** | 53 (50.5%) / 52 (49.5%) / **103 (98.1%)** |
| **CAR[-1,0] — (a) Market** | -2.90% | 12 (5.5%) / 207 (94.5%) / **19 (8.7%)** | 6 (5.5%) / 104 (94.5%) / **10 (9.1%)** | 6 (5.5%) / 103 (94.5%) / **9 (8.3%)** |
| **CAR[-1,0] — (b1) Food 1-Factor** | -4.78% | 1 (0.5%) / 218 (99.5%) / **2 (0.9%)** | 0 (0.0%) / 110 (100.0%) / **0 (0.0%)** | 1 (0.9%) / 108 (99.1%) / **2 (1.8%)** |
| CAR[-1,0] — (b2) 2-Factor | -4.44% | 1 (0.5%) / 218 (99.5%) / **2 (0.9%)** | 0 (0.0%) / 110 (100.0%) / **0 (0.0%)** | 1 (0.9%) / 108 (99.1%) / **2 (1.8%)** |
| CAR[-1,0] — (c) Shared Indicator | -2.91% | 11 (5.0%) / 208 (95.0%) / **18 (8.2%)** | 5 (4.5%) / 105 (95.5%) / **8 (7.3%)** | 6 (5.5%) / 103 (94.5%) / **10 (9.2%)** |
| CAR[-1,0] — (c2) 4 Indicators | -2.84% | 10 (4.7%) / 201 (95.3%) / **13 (6.2%)** | 5 (4.7%) / 101 (95.3%) / **6 (5.7%)** | 5 (4.8%) / 100 (95.2%) / **7 (6.7%)** |
| **CAR[0,+4] (5d) — (a) Market** | +0.31% | 107 (49.5%) / 109 (50.5%) / **192 (88.9%)** | — (5-day overlapping only) | — (5-day overlapping only) |
| **CAR[0,+4] (5d) — (b1) Food 1-Factor** | -3.83% | 7 (3.2%) / 209 (96.8%) / **13 (6.0%)** | — (5-day overlapping only) | — (5-day overlapping only) |
| CAR[0,+4] (5d) — (b2) 2-Factor | -2.11% | 20 (9.3%) / 196 (90.7%) / **42 (19.4%)** | — (5-day overlapping only) | — (5-day overlapping only) |
| CAR[0,+4] (5d) — (c) Shared Indicator | +0.30% | 111 (51.4%) / 105 (48.6%) / **189 (87.5%)** | — (5-day overlapping only) | — (5-day overlapping only) |
| CAR[0,+4] (5d) — (c2) 4 Indicators | +0.56% | 114 (58.2%) / 82 (41.8%) / **152 (77.6%)** | — (5-day overlapping only) | — (5-day overlapping only) |
