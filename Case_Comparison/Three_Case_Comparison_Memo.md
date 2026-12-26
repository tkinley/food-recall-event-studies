# Three-Case Comparison: Fresh Del Monte, Dole plc, and J.M. Smucker Food Recalls

Author: Kinley Tenzin  
Date: 26 December 2026

## 1. Main Finding

None of the three cases shows a detectable loss in the market-model test. Against food stocks, they point in different directions: Fresh Del Monte did better than expected (+6.86%, p = 0.004), Dole showed no detectable difference (+1.84%, p = 0.422), and Smucker, whose own plant made the recalled product, did worse (-2.96%, p = 0.032). Under the rule set for Smucker in advance, its result is mixed, not a detectable loss.

This pattern is worth testing in more cases. It is not evidence that causing a recall hurts a stock more than being caught up in one. There are only three cases, two come from the same event, and Smucker's recall was also far larger.

## 2. Results and Model Fit Across the Three Cases

Each study compares a stock's return with what a model predicted, using 220 earlier trading days to set the model. The gap is the abnormal return (AR), and adding up the first two trading days after the announcement gives the cumulative abnormal return (CAR). Model (a) predicts from the overall U.S. market and model (b1) from food stocks. The other three are checks: (b2) uses both, (c) adds one shared adjustment for earnings days, and (c2) adjusts for each earnings day separately. CI is the confidence interval, and MDE is the smallest true move the test would detect 80% of the time. All figures come from the three case memos: [Fresh Del Monte](../FDP_Case_Study/outputs/FDP_Case_Study_Memo.md), [Dole](../DOLE_Case_Study/outputs/DOLE_Case_Study_Memo.md) and [Smucker](../SJM_Case_Study/outputs/SJM_Case_Study_Memo.md).

### Table 1 — Event-Window Results Side by Side

| Study Dimension | Case 1: Fresh Del Monte (NYSE: FDP / DMC) | Case 2: Dole plc (NYSE: DOLE) | Case 3: The J.M. Smucker Company (NYSE: SJM) |
|---|---|---|---|
| Who caused the recall | Upstream supplier (Smucker's Jif peanut butter dip in select "very limited" snack packs; *Salmonella* risk) | Upstream supplier (Rizo-Lopez Foods cheese masterpacks in select salad kits; *Listeria* cross-contamination risk; 0 Dole illnesses) | Company's own plant (Lexington, Kentucky facility per U.S. Food and Drug Administration (FDA) May 20 outbreak update; select Jif peanut butter; *Salmonella* Senftenberg) |
| Announcement time (ET) | Tue May 24, 2022, 6:00 PM ET on Business Wire (after close; FDA posted May 25; undated May 24 Defense Commissary Agency (DeCA) notice) | Thu Feb 8, 2024, 8:16 PM ET on Business Wire (after close; FDA and Canadian Food Inspection Agency (CFIA) published Feb 9; untimed Feb 8 dole.com page) | Fri May 20, 2022, 9:40 PM ET on PR Newswire (after close; untimed May 20 FDA pages; Sat May 21 Centers for Disease Control and Prevention (CDC); Sun May 22 CFIA) |
| Primary test days (CAR[0,+1]) | Wed May 25 and Thu May 26, 2022 (File A: 2021-05-28 to 2022-04-11, 220 days) | Fri Feb 9 and Mon Feb 12, 2024 (File A: 2023-02-10 to 2023-12-26, 220 days) | Mon May 23 and Tue May 24, 2022 (File A: 2021-05-26 to 2022-04-07, 220 days) |
| **Model (a) market CAR[0,+1]** | **+4.85%** | **+1.32%** | **+0.07%** |
| Model (a) 95% CI | [-0.34%, +10.05%] | [-3.08%, +5.71%] | [-3.60%, +3.74%] |
| Model (a) two-sided p-value | 0.067 | 0.556 | 0.969 |
| Model (a) 80%-power MDE (at average market returns) | 7.34% | 6.27% | 5.23% |
| **Model (b1) food-stock CAR[0,+1]** | **+6.86%** | **+1.84%** | **-2.96%** |
| Model (b1) 95% CI | [+2.17%, +11.55%] | [-2.66%, +6.33%] | [-5.67%, -0.26%] |
| Model (b1) two-sided p-value | 0.004 | 0.422 | 0.032 |
| Model (b1) 80%-power MDE (at average market returns) | 6.70% | 6.41% | 3.81% |
| Model (b2) two-factor CAR (p-value) | +6.01% (p = 0.013) | +1.44% (p = 0.520) | -3.20% (p = 0.013) |
| Model (c) shared earnings indicator CAR (p-value) | +4.82% (p = 0.041) | +1.33% (p = 0.553) | +0.06% (p = 0.976) |
| Model (c2) separate earnings indicators CAR (p-value) | Not used in Case 1 | +1.36% (p = 0.492) | +0.08% (p = 0.964) |
| Day 0 volume vs. File A average | 215,000 shares vs. 143,922 mean (1.49x) | 297,200 shares vs. 565,926 mean (0.53x) | 1,519,100 shares vs. 807,043 mean (1.88x) |

Each case with a small food-model p-value carries a caution in its own memo. In Fresh Del Monte, the food-stock model's p = 0.004 (and p = 0.013 in model (b2)) rests on heavy-tailed pre-event residuals with excess kurtosis 18.99 (19.62 in (b2), roughly twice the market model's 10.29, whereas the earnings-dummy model has excess kurtosis 2.22 and p = 0.041), making normal-theory p-values less reliable. In Smucker, p = 0.032 would miss a 0.025 cutoff if the 5% significance level were split between its two headline tests, and the p-value looks stronger than it is if event-week trading was less calm than File A (where food-model excess kurtosis is 8.414). Dole's food-model p-value is 0.422 (File A excess kurtosis 5.901).

### Table 2 — How Well Each Model Fits Pre-Event Daily Returns (File A R-Squared, 220 Days)

| Pre-Event Benchmark Model | Case 1: Fresh Del Monte | Case 2: Dole plc | Case 3: The J.M. Smucker Company |
|---|---:|---:|---:|
| (a) Market model File A R-squared | 7.6% | 7.0% | 0.05% |
| (b1) Food-stock model File A R-squared | 22.9% | 2.8% | 47.0% |

In the pre-event data, the food-stock index explains nearly half of Smucker's daily moves (47.0%) and nearly a quarter of Fresh Del Monte's (22.9%), while the broad market explains almost none of Smucker's moves (0.05%) yet fits Dole slightly better than the food index does (7.0% versus 2.8%). Because the best yardstick differs by company, the same model is not equally reliable for all three.

## 3. Differences in Study Design and Context

### Table 3 — Design Rules, Freeze Records, Windows, and Known Confounds

| Design Feature | Case 1: Fresh Del Monte | Case 2: Dole plc | Case 3: The J.M. Smucker Company |
|---|---|---|---|
| Decision rule | No written verdict rule; memo evaluated model (a) at two-sided 5% alongside secondary models | Model (a) alone decided the conclusion at two-sided 5%; all other models and windows were secondary | Models (a) and (b1) shared the headline at two-sided 5%, changed after File A and before File B because (a) had 0.05% R-squared and (b1) had 47.0% (Dole's rule on (a) alone reads "no detectable effect in the main test; secondary results differ") |
| Freeze record (Secure Hash Algorithm 256-bit, SHA-256) | File A models and cutoffs saved (5:46 PM CT, Dec 25, 2026) before File B download (5:57 PM CT); protocol note last edited after download (6:00 PM CT); no SHA-256 lock | Protocol locked with a SHA-256 before the download (code in the case memo) | Pre-File-A draft and frozen protocol locked with a SHA-256 before the download (code in the case memo) |
| Event-date check (CAR[-1,0]) | May 24–25 for undated May 24 DeCA notice: +4.10% (p = 0.117) on (a); +2.33% (p = 0.330) on (b1) | Feb 8–9 for untimed dole.com page: -0.42% (p = 0.852) on (a); +0.35% (p = 0.879) on (b1) | May 20 and 23 for untimed May 20 FDA pages: -2.90% (p = 0.121) on (a); -4.78% (p < 0.001) on (b1) |
| Extra window | None | None | 5-day CAR[0,+4] (May 23–27): +0.31% (p = 0.919) on (a); -3.83% (p = 0.079) on (b1) |
| Known confounds | Chief executive officer (CEO) bought 19,361 shares on May 26 (Day +1, 17.10% of Day +1 volume), confounding Day +1 (+1.42%) though not Day 0 (+3.44%); Dole first-quarter earnings fell May 24 (Day -1); 1 of 8 Jif-linked recalls on May 24–25 | 17 other recalls plus Dole in the same week (including salad rivals); Fresh Vegetables unit under $293 million sale contract (terminated March 2024); Foreign Private Issuer insider trades not visible on EDGAR | Stock fell 10.49% on May 18 (Day -3, before the recall; food stocks -6.79%, food-model AR -3.07%); Smucker (Standard Industrial Classification, SIC 2033) is inside the Food Products benchmark; well-known event limited blinding ($52.3 million fiscal year 2022 reserve; ~$125.0 million guided fiscal year 2023 impact) |

## 4. What This Cannot Show

No detectable loss does not mean no loss. The market-model tests reliably detect only true moves of about 5% to 7%, so a smaller loss could have been missed.

First, cause and size are mixed together in Smucker: its recall came from its own plant and carried large direct costs, whereas Fresh Del Monte and Dole recalled limited lots made by upstream suppliers with no material recall charge reported, so fault cannot be separated from financial scale. Second, Fresh Del Monte and Smucker are not independent: they share one outbreak, one trading week and the same benchmark returns. Third, the three cases were not chosen at random and rely on Yahoo Finance prices and open-web news archives. Fourth, the gaps between companies were not tested: placing separate event studies side by side does not test whether one stock's abnormal return differs statistically from another's.

## 5. What Would Help Next

Future work would benefit from studying more company-caused recalls of different sizes—including small, contained plant recalls—alongside supplier-caused recalls that were large and costly. Drawing cases across separate outbreaks, time periods, and food categories would let recall origin vary independently of financial size without relying on overlapping event weeks.
