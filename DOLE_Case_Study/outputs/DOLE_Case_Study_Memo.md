# Dole plc (NYSE: DOLE) and the February 2024 Salad-Kit Recall

Author: Kinley Tenzin  
Date: 26 December 2026

## 1. Main Finding

Dole's February 2024 salad-kit recall had no detectable effect on its stock price. Over February 9 and 12, 2024, the first two trading days after the announcement, the stock returned 1.32% more than the market model predicted (95% CI -3.08% to +5.71%, p = 0.56). A move of 4.40% was needed for statistical significance. All secondary models and the February 8-9 check agree.

This does not prove the recall had no effect. The range includes a loss of up to about 3%, or about $32 million, based on 94,929,179 shares (FY 2023 Form 20-F) and the $11.00 close on February 8. The test reliably detects only true effects of about 6.3% or more.

## 2. Chronology and Event Design

Rizo-Lopez Foods recalled 344 cases of Cotija cheese on January 11, 2024 (Day -20) and expanded the recall to all Modesto dairy items on February 5 at 8:56 PM ET, after the close (FDA reported 26 illnesses, 23 hospitalizations, and 2 deaths on February 6). Dole Fresh Vegetables issued Business Wire release 20240208760695 on February 8 at 8:16 PM ET, after the close (page 1 of `Dole recall press release - Nasdaq copy.pdf`), recalling select salad kits for supplier cheese cross-contamination risk (0 Dole illnesses). Primary Day 0 is February 9 (window February 9 and 12); Table 4 checks February 8–9 because dole.com has no posting time.

How the test works: The market model estimates how Dole's stock normally moves with the U.S. market, using 220 trading days from February 10 to December 26, 2023 (called File A), before the first cheese recall. The abnormal return (AR) is the actual return minus the predicted return. Adding the abnormal returns for February 9 and 12 gives the cumulative abnormal return (CAR). Model (a) is the main test, and it alone decides the conclusion. The other four models are checks: (b1) uses food stocks instead of the whole market, (b2) uses both, (c) adds one shared adjustment for the four 2023 earnings days, and (c2) gives each of those days its own adjustment. SE is the standard error. MDE is the smallest true effect the test would detect 80% of the time.

### Table 1 — Disclosure Chronology and Competing-News Screen

| Date (Time ET) | First Reacting Session (Rel. Day) | Public Event / Screen Item | Names Dole? | Verification Status & Primary Source |
|---|---|---|---|---|
| 2024-01-11 (untimed) | 2024-01-11 (Day -20) | Rizo-Lopez Foods recalls 344 cases of one 8 oz retail Cotija batch (4DW-23318). File A ends 2023-12-26, 11 sessions earlier. | No | Verified on opened FDA recall notice |
| 2024-02-05 (8:56 PM) / 2024-02-06 | 2024-02-06 (Day -3) | Cheese maker Rizo-Lopez expands recall to all Modesto dairy products; FDA posts outbreak notice (26 illnesses, 23 hospitalizations, 2 deaths). | No | Verified on opened PR Newswire (8:56 PM ET) & FDA pages (CDC page could not be opened) |
| 2024-01-11 to 2024-02-08 | Days -20 to -1 | Pre-announcement public link naming Dole before Dole's February 8 release. | — | **Not found** across opened FDA, CFIA, and EDGAR pages & Google web search |
| 2024-02-07 to 2024-02-14 | Days -2 to +3 | Category-wide Rizo-Lopez recall wave: **17 other recalls plus Dole** on FDA's master table (salad rivals Ready Pac, BrightFarms, and Fresh Express on Feb 8; Braga Fresh and Taylor Farms on Feb 9). | Peers (17) + Dole (1) | Verified on opened FDA master Rizo-Lopez recall table |
| 2024-02-08 (untimed) | 2024-02-08 or 02-09 (Day -1 / 0) | Dole Fresh Vegetables posts voluntary salad-kit recall on dole.com/press (dated Feb 8, no clock time shown). | Yes | Verified on opened dole.com page (tested via Feb 8–9 backward shift) |
| **2024-02-08 (8:16 PM)** | **2024-02-09 (Day 0)** | **Focal wire release:** Dole Fresh Vegetables recall sent on Business Wire (20240208760695) after NYSE close. | **Yes** | **Confirmed on saved Nasdaq copy (`Dole recall press release - Nasdaq copy.pdf`, page 1, captured 2026-12-25 8:10 PM CT)** |
| **2024-02-09** (FDA & CFIA untimed; CFIA update 6:00 PM; FSN 5:35 PM) | **2024-02-09 (Day 0) & 02-12 (Day +1)** | FDA and CFIA published on Feb 9 with no original posting time found; 6:00 PM ET is the time of CFIA's update, after the close, and Food Safety News published at 5:35 PM ET (-> Day +1). | **Yes** | Verified on opened FDA, CFIA, and Food Safety News pages |
| 2024-02-01 to 2024-02-14 | Days -6 to +3 | Competing Dole SEC filings & news check (CIK 0001857475; U.S. Jan CPI released 2024-02-13 at 8:30 AM ET, Day +2). | 0 Dole EDGAR filings | Verified 0 Dole EDGAR filings Jan 9–Feb 27 (0 Form 4s in 2023–2024); non-EDGAR Dole news **not found** in web search |

## 3. Event-Window Results

![Figure 1 — Dole plc Event-Window Trajectory](dole_car_plot.png)

*Figure 1: Cumulative abnormal returns (%) and daily volume (thousands) from Day -5 (February 2, 2024) to Day +5 (February 16, 2024) in `dole_car_plot.png`. The lines start at Day -5, before Dole's announcement, and line (c) lies under line (a).*

Model (a) abnormal returns were -1.19% (p = 0.45) on February 9 on 297,200 shares (File A mean 565,926; median 429,350) and +2.51% (p = 0.11) on February 12 on 516,200 shares; no cause is given for the February 12 rise. February 6 (-0.18%, p = 0.91) is upstream context only. February 7 (-2.77%, p = 0.08) and February 13 (-2.96%, p = 0.06) are outside the test window and not significant, with no causes suggested.

### Table 2 — Daily Returns and Volume (Day -3 to Day +2)

| Session Date | Rel. Day | Prev Close | Close | Div | R_DOLE | R_mkt | R_food | R_food_orth | Pred (a) | **AR (a)** (SE, t, p) | AR (b1) | AR (b2) | AR (c) | AR (c2) | Volume (vs. Mean / Med) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|
| 2024-02-06* | -3 | $11.16 | $11.16 | $0.00 | 0.00% | +0.29% | +0.11% | +0.04% | +0.18% | **-0.18%** (1.57%, -0.11, 0.9104) | -0.11% | -0.18% | -0.17% | -0.16% | 306,200 (0.54x / 0.71x) |
| 2024-02-07 | -2 | $11.16 | $10.90 | $0.00 | -2.33% | +0.79% | -0.92% | -1.19% | +0.44% | **-2.77%** (1.58%, -1.76, 0.0805) | -2.09% | -2.60% | -2.76% | -2.72% | 411,600 (0.73x / 0.96x) |
| 2024-02-08 | -1 | $10.90 | $11.00 | $0.00 | +0.92% | +0.22% | +0.47% | +0.43% | +0.14% | **+0.78%** (1.57%, +0.49, 0.6220) | +0.68% | +0.72% | +0.78% | +0.79% | 380,600 (0.67x / 0.89x) |
| **2024-02-09** | **0** | $11.00 | $10.91 | $0.00 | -0.82% | +0.67% | -1.63% | -1.85% | +0.37% | **-1.19%** (1.57%, -0.76, 0.4499) | -0.33% | -0.93% | -1.19% | -1.15% | 297,200 (0.53x / 0.69x) |
| **2024-02-12** | **+1** | $10.91 | $11.19 | $0.00 | +2.57% | +0.06% | +0.94% | +0.96% | +0.06% | **+2.51%** (1.57%, +1.59, 0.1122) | +2.17% | +2.37% | +2.51% | +2.51% | 516,200 (0.91x / 1.20x) |
| 2024-02-13 | +2 | $11.19 | $10.77 | $0.00 | -3.75% | -1.58% | -1.32% | -0.64% | -0.79% | **-2.96%** (1.59%, -1.87, 0.0631) | -3.37% | -2.87% | -2.95% | -3.05% | 514,500 (0.91x / 1.20x) |

*\*2024-02-06 (Day -3) is context only, not a test of the Dole recall.*

### Table 3 — Primary Test (CAR[0,+1], Feb 9 & 12, 2024)

| Frozen File A Model (N = 220) | df | File A beta (s) | AR(0) (Feb 9) | AR(+1) (Feb 12) | **CAR[0,+1]** | SE(CAR) | Actual 5% Cutoff | Actual 80% MDE | 95% CI | t-stat | Two-Sided p |
|---|---:|---|---:|---:|---:|---:|---:|---:|---|---:|---:|
| **(a) Main OLS Market [Primary]** | 218 | 0.5167 (1.569%) | -1.19% | +2.51% | **+1.32%** | 2.23% | ±4.40% | ±6.28% | [-3.08%, +5.71%] | +0.59 | **0.5556** |
| (b1) Food-Sector 1-Factor | 218 | 0.3437 (1.604%) | -0.33% | +2.17% | **+1.84%** | 2.28% | ±4.49% | ±6.42% | [-2.66%, +6.33%] | +0.80 | 0.4217 |
| (b2) 2-Factor (Market + Orth. Food) | 217 | 0.5167 (1.569%) | -0.93% | +2.37% | **+1.44%** | 2.23% | ±4.40% | ±6.29% | [-2.96%, +5.84%] | +0.64 | 0.5197 |
| (c) Market + Shared D_earn | 217 | 0.5205 (1.572%) | -1.19% | +2.51% | **+1.33%** | 2.23% | ±4.40% | ±6.29% | [-3.08%, +5.73%] | +0.59 | 0.5533 |
| (c2) Market + 4 Earnings Indicators | 214 | 0.4596 (1.392%) | -1.15% | +2.51% | **+1.36%** | 1.98% | ±3.90% | ±5.57% | [-2.54%, +5.26%] | +0.69 | 0.4924 |

## 4. Limits

1. **Other recalls:** FDA lists 17 other firms plus Dole in the same week, including salad rivals Ready Pac, BrightFarms, Fresh Express, Braga Fresh, and Taylor Farms. The recall wave was industry-wide, so any price move cannot be tied to Dole alone.
2. **Insider trades:** As an Irish Foreign Private Issuer, Dole plc was exempt from Section 16 Form 4 filings (0 Form 3, 4, or 5 filings in 2023–2024), so insider trades are not visible on SEC EDGAR.
3. **Price source:** Only the four 2023 quarterly dividends ($0.08 per share) were checked against SEC filings. The $12.32 close on December 26, 2023 was compared between two Yahoo downloads, and closing prices, volume, and splits have no second source.
4. **News archives:** Searches used SEC EDGAR, FDA, CFIA, PR Newswire, dole.com, Food Safety News, Boston 25 News, `Dole recall press release - Nasdaq copy.pdf`, and Google search, without Factiva, Nexis, or Bloomberg.
5. **Website time:** Because dole.com shows February 8, 2024 with no posting time, Table 4 checks February 8–9 (-0.42%, p = 0.85).
6. **Pending sale:** Wholly owned Dole Fresh Vegetables was under contract to be sold to Fresh Express for $293 million until March 27–28, 2024, and the FY 2023 Form 20-F does not mention this recall.
7. **Low power:** With 1.57% daily residual volatility, two-day detection needs 4.40% for 5% significance and 6.28% for 80% power (5.57% in model (c2)).

## 5. Sources

- [FDA recall page](https://www.fda.gov/safety/recalls-market-withdrawals-safety-alerts/dole-fresh-vegetables-inc-announces-voluntary-recall-limited-number-salad-kits-due-possible-health)
- [FDA master table](https://www.fda.gov/safety/major-product-recalls/2024-recalls-food-products-associated-dairy-products-rizo-lopez-foods-inc-due-potential-risk)
- [CFIA notice](https://recalls-rappels.canada.ca/en/alert-recall/dole-brand-and-president-s-choice-brand-salad-kits-recalled-due-listeria-monocytogenes)
- [Rizo-Lopez release](https://www.prnewswire.com/news-releases/rizo-lopez-foods-inc-voluntarily-recalls-dairy-products-because-of-possible-health-risk-302053958.html)
- [Business Wire release 20240208760695](https://www.businesswire.com/news/home/20240208760695/en/Dole-Fresh-Vegetables-Inc.-Announces-Voluntary-Recall-of-Limited-Number-of-Salad-Kits-Due-to-Possible-Health-Risk-from-Listeria-monocytogenes). The saved Nasdaq copy (PDF) is not included in this repository.
- [dole.com page](https://www.dole.com/press/2024/02082024-dole-fresh-vegetables-inc-announces-voluntary-recall)
- [FY 2023 Form 20-F](https://www.sec.gov/Archives/edgar/data/1857475/000185747524000021/dole-20231231.htm)
- [March 28, 2024 Form 6-K](https://www.sec.gov/Archives/edgar/data/1857475/000185747524000019/a6-kxterminationofmaterial.htm)
- [Yahoo Finance](https://finance.yahoo.com/quote/DOLE/history/)
- [Kenneth French data library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html)

---

## Appendix

**Diagnostics:** On File A (220 sessions, 2023-02-10 to 2023-12-26, Days -250 to -31), model (a) has excess kurtosis of 5.4 (+5.432; skewness -0.040, Jarque-Bera 270.51, p < 0.0001); model (c2) lowers excess kurtosis to +2.729 and volatility from 1.569% to 1.392%. Ljung-Box p-values (0.5664, 0.3774, 0.5105) and ARCH-LM p-values (0.5418, 0.6742 for (a); 0.1524 for (c2), or 0.0955 if earnings rows are deleted) exceed 0.10, so GARCH(1,1) was not triggered. Models (a), (b2), and (c) are nearly identical (residual correlations 0.9979 and 0.9996).

**Freeze record:** Before the freeze, and before any event-period prices were downloaded, the event date was corrected from February 8 to February 9 and model (c2) was added. The protocol (`DOLE-Project-Note-and-Draft-Protocol.md` and `backups/DOLE_Protocol_FROZEN.md`) was frozen at 2026-12-25 20:36:18 CT with SHA-256 `38eb78ae63d9597ebf5d053e551c8c6ca4282c12e63e1d575fee1765769b354e`, and File B (44 sessions, December 27, 2023 to February 29, 2024) was downloaded at 2026-12-25 20:40:30 CT after SHA-256 verification. Minor script and label edits after the freeze changed no result; they are logged in `data_provenance.md`.

### Table 4 — Secondary Window (CAR[-1,0], Feb 8 & 9, 2024)

| Frozen File A Model (N = 220) | df | AR(-1) (Feb 8) | AR(0) (Feb 9) | **CAR[-1,0]** | SE(CAR) | Actual 5% Cutoff | Actual 80% MDE | 95% CI | t-stat | Two-Sided p |
|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| (a) Main OLS Market | 218 | +0.78% | -1.19% | **-0.42%** | 2.23% | ±4.40% | ±6.28% | [-4.81%, +3.98%] | -0.19 | 0.8525 |
| (b1) Food-Sector 1-Factor | 218 | +0.68% | -0.33% | **+0.35%** | 2.28% | ±4.50% | ±6.43% | [-4.15%, +4.85%] | +0.15 | 0.8790 |
| (b2) 2-Factor (Market + Orth. Food) | 217 | +0.72% | -0.93% | **-0.22%** | 2.24% | ±4.42% | ±6.31% | [-4.63%, +4.20%] | -0.10 | 0.9234 |
| (c) Market + Shared D_earn | 217 | +0.78% | -1.19% | **-0.41%** | 2.24% | ±4.41% | ±6.29% | [-4.81%, +4.00%] | -0.18 | 0.8561 |
| (c2) Market + 4 Earnings Indicators | 214 | +0.79% | -1.15% | **-0.36%** | 1.98% | ±3.90% | ±5.57% | [-4.26%, +3.54%] | -0.18 | 0.8549 |

### Table 5 — Two-Day Empirical Block Tail Counts

| Window & Model | CAR | Overlapping (219; 211 for c2): S <= CAR / S >= CAR / **abs(S) >= abs(CAR)** | Non-Overlap 1 (110; 106 for c2): S <= CAR / S >= CAR / **abs(S) >= abs(CAR)** | Non-Overlap 2 (109; 105 for c2): S <= CAR / S >= CAR / **abs(S) >= abs(CAR)** |
|---|---:|---|---|---|
| **CAR[0,+1] — (a) Main OLS** | +1.32% | 170 (77.6%) / 49 (22.4%) / **96 (43.8%)** | 86 (78.2%) / 24 (21.8%) / **47 (42.7%)** | 84 (77.1%) / 25 (22.9%) / **49 (45.0%)** |
| CAR[0,+1] — (b1) Food 1F | +1.84% | 188 (85.8%) / 31 (14.2%) / **64 (29.2%)** | 96 (87.3%) / 14 (12.7%) / **30 (27.3%)** | 92 (84.4%) / 17 (15.6%) / **34 (31.2%)** |
| CAR[0,+1] — (b2) 2-Factor | +1.44% | 172 (78.5%) / 47 (21.5%) / **91 (41.6%)** | 86 (78.2%) / 24 (21.8%) / **45 (40.9%)** | 86 (78.9%) / 23 (21.1%) / **46 (42.2%)** |
| CAR[0,+1] — (c) Shared D_earn | +1.33% | 170 (77.6%) / 49 (22.4%) / **97 (44.3%)** | 86 (78.2%) / 24 (21.8%) / **48 (43.6%)** | 84 (77.1%) / 25 (22.9%) / **49 (45.0%)** |
| CAR[0,+1] — (c2) 4 Indicators | +1.36% | 165 (78.2%) / 46 (21.8%) / **85 (40.3%)** | 83 (78.3%) / 23 (21.7%) / **42 (39.6%)** | 82 (78.1%) / 23 (21.9%) / **43 (41.0%)** |
| **CAR[-1,0] — (a) Main OLS** | -0.42% | 83 (37.9%) / 136 (62.1%) / **166 (75.8%)** | 41 (37.3%) / 69 (62.7%) / **84 (76.4%)** | 42 (38.5%) / 67 (61.5%) / **82 (75.2%)** |
| CAR[-1,0] — (b1) Food 1F | +0.35% | 122 (55.7%) / 97 (44.3%) / **181 (82.6%)** | 58 (52.7%) / 52 (47.3%) / **93 (84.5%)** | 64 (58.7%) / 45 (41.3%) / **88 (80.7%)** |
| CAR[-1,0] — (b2) 2-Factor | -0.22% | 92 (42.0%) / 127 (58.0%) / **190 (86.8%)** | 43 (39.1%) / 67 (60.9%) / **94 (85.5%)** | 49 (45.0%) / 60 (55.0%) / **96 (88.1%)** |
| CAR[-1,0] — (c) Shared D_earn | -0.41% | 82 (37.4%) / 137 (62.6%) / **166 (75.8%)** | 41 (37.3%) / 69 (62.7%) / **84 (76.4%)** | 41 (37.6%) / 68 (62.4%) / **82 (75.2%)** |
| CAR[-1,0] — (c2) 4 Indicators | -0.36% | 79 (37.4%) / 132 (62.6%) / **159 (75.4%)** | 39 (36.8%) / 67 (63.2%) / **80 (75.5%)** | 40 (38.1%) / 65 (61.9%) / **79 (75.2%)** |
