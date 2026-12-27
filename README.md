# Do food recalls move stock prices? Three case studies

By Kinley Tenzin

When a food company announces a recall, does its stock fall more than ordinary market moves can explain? I tested three U.S.-listed companies.

**Short answer:** none of the three shows a detectable loss when compared with the whole U.S. market. Compared with food stocks, the answers split. The choice of comparison can change the conclusion.

![Compared with the U.S. market, all three stocks stayed within their normal range. Compared with food stocks, Fresh Del Monte did better than expected, Dole stayed within its normal range, and J.M. Smucker did worse.](comparison_chart.svg)

| Recall | Compared with the U.S. market | Compared with food stocks |
|---|---|---|
| [Fresh Del Monte](FDP_Case_Study/outputs/FDP_Case_Study_Memo.md), May 2022 | +4.85% (p = 0.067) | +6.86% (p = 0.004) |
| [Dole](DOLE_Case_Study/outputs/DOLE_Case_Study_Memo.md), February 2024 | +1.32% (p = 0.556) | +1.84% (p = 0.422) |
| [J.M. Smucker](SJM_Case_Study/outputs/SJM_Case_Study_Memo.md) (Jif), May 2022 | +0.07% (p = 0.969) | -2.96% (p = 0.032) |

Each number is the stock's return over the first two trading days after the announcement, minus what a model predicted. Start with the [three-case comparison](Case_Comparison/Three_Case_Comparison_Memo.md).

## Method

1. Use 220 earlier trading days to estimate how each stock normally moves with the market and with food stocks.
2. Find when each recall was announced. All three came after the market closed, so the test starts the next trading day.
3. Predict the next two days, and compare with what happened.
4. Report the smallest move each test could reliably detect.

For Dole and Smucker, I locked the written protocol with a SHA-256 code before downloading event-period prices. The locks were made on my own computer, so this is not public pre-registration. Fresh Del Monte was not locked.

## Limits

- There are only three cases, not chosen at random. Fresh Del Monte and Smucker share one outbreak and one trading week.
- The market tests reliably detect only moves of about 5% to 7%. No detectable loss does not mean no loss.
- Smucker's recall was already well known, so blinding was limited. Its p = 0.032 would miss a stricter cutoff that allows for two tests.
- Fresh Del Monte's CEO bought shares on the second test day.
- These cases cannot show whether causing a recall hurts a stock more than being caught up in one.

## Run it

```
pip install -r requirements.txt
python verify_results.py
```

This checks the lock codes and headline numbers without downloading anything.

Prices are not included, because they come from Yahoo Finance and are not mine to republish. To rebuild everything, work in a copy, set `SEC_CONTACT_EMAIL` to your email address, and run each `scripts` folder in number order: Fresh Del Monte, then Dole, then Smucker. Run `verify_results.py` again to compare. Files ending in `_public.csv` leave out closing prices and volumes.

## Related work

Pozo and Schroeder (2016), [*Food Policy* 59, 66–77](https://doi.org/10.1016/j.foodpol.2015.12.007), studied meat and poultry recalls and found an average loss of about 1.15% within five days for serious hazards. That is smaller than these tests can reliably detect.

## AI use

I chose the cases and made the final decisions. AI tools wrote and ran much of the code and helped with design, research, drafting and checking.

Code is under the MIT License. Not investment advice.
