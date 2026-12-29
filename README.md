# RebateGuard: is that supplier discount worth chasing?

**Author:** Zobir Zeghoud

Buy enough from one supplier in a year and you get a discount on everything. So should you pay for a tool that splits your purchases to hit those thresholds, or is a simple rule good enough?

**Short answer: on these purchases, stick with the simple rule.** Even knowing the volumes in advance, the optimiser would have saved just **0.63%** over 2009-2012 (US$3.75 million out of 593.6 million, SIMULATED). I'd said beforehand that anything under 1% wasn't worth it, so I stopped there and never ran the final test.

**What I'd do instead:** keep an eye on contracts that will end the year close to a threshold, and ask for prices again before committing volumes. I built an Excel simulator for the first part.

| Excel simulator (made-up example) | Power BI report (in French, made-up data) |
|---|---|
| ![Decision sheet of the Excel simulator, made-up example](docs/images/simulator_decision.png) | ![Summary page of the Power BI report, made-up data](docs/images/powerbi_synthese.png) |

**Before you quote that number**
- **The discounts are my assumption.** There are no contracts in the data. If discounts were 1.3 to 1.4 times bigger, the result would reach 1%.
- **The gain is shaky.** An optimiser that doesn't know the volumes saves 0.59%, but take out one of two products or one of two manufacturers and it turns negative.
- **Some prices are estimates.** With large errors, that 0.63% could be anywhere from -0.1% to 1.3%.
- **It's four years and one type of purchase.** Don't read it as a general rule.

Want more? Here are the [5 slides with speaker notes](slides/rebateguard.pptx), a [plain-language version for a purchasing director](docs/for_purchasing_directors.md) and the [decision log](docs/decisions.md).

## Run the demo

You'll need Windows and Python 3.12. The demo runs on made-up data, so you don't need the real data, Excel or Power BI.

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt -e .
.venv\Scripts\python -m rebateguard.demo
```

You'll get the simulator's answer for one invented contract, a price-volume-mix breakdown of invented purchases, and [20 invented lines](demo/extract/README.md) worked out by hand next to the code's answers.

## What's real and what isn't

| | |
|---|---|
| **Real** | Deliveries, quantities, prices and manufacturers, from the public [USAID SCMS Delivery History](https://www.kaggle.com/datasets/apoorvwatsky/supply-chain-shipment-pricing-data). I used 2006 to 2012. The file itself isn't in this repo. |
| **Assumed** | Contracts, discount tiers (2, 3 and 5%), thresholds and supply limits. Every saving depends on them, which is why it's labelled SIMULATED. |
| **Estimated** | A manufacturer's price in a year when it sold nothing. |
| **Made up** | Everything in [demo/](demo), including the workbook example and the Power BI screenshots. |

- **2013 and 2014 were set aside for one final test, which never ran.** A few descriptive figures and a few lines from those years were seen early on. No strategy was tested on them. Details are in the [decision log](docs/decisions.md).
- **The data shows deliveries, not contracts.** Lines shipped from a warehouse aren't direct purchases from the manufacturer.

## Data source and licence

**Credit:** the data comes from USAID and the partner that ran its Supply Chain Management System project, the [Partnership for Supply Chain Management](https://msh.org/projects/scms/). USAID's record says "a partner" without naming it. I downloaded the file from [Kaggle](https://www.kaggle.com/datasets/apoorvwatsky/supply-chain-shipment-pricing-data), which says "Data files © Original Authors".

**The official record contradicts itself about the licence:**

- Its licence field points to **CC BY-ND 4.0**, which means no derivatives: `http://creativecommons.org/licenses/by-nd/4.0/legalcode`
- Its rights text says **CC BY**: "Under the terms of an agreement with USAID, a partner owns data it collects. Under the authority of the license partners grant to USAID, USAID posts the data with a CC-BY license providing attribution to the partner."

Both quotes are from [a copy of the record on AmeriGEOSS](https://data.amerigeoss.org/dataset/supply-chain-shipment-pricing-data), not USAID's own page. On 29 December 2026 that site was down for maintenance and USAID's data site no longer answered, so I read the copy's text through a search engine.

**What I share:** the figures here are my own calculations from that data. No delivery line from the file is in this repo. I haven't found anything that settles which of the two licences applies.

**The code** is under the [MIT licence](LICENSE). That covers the code only, not the source data.

## Excel simulator

[demo/discount_simulator.xlsx](demo/discount_simulator.xlsx) answers one question: is it worth moving volume to reach a discount tier?

1. In the `Inputs` sheet, fill in the yellow cells: suppliers, prices, volumes and tiers.
2. For each price, pick `Firm` if you have a quote, `Estimated` if you don't.
3. Pick the tier you're aiming for, then your probabilities. Each set has to add up to 100%.
4. Go to the `Decision` sheet for the answer, the reason, the average gain and the minimum discount to negotiate.
5. If it says `Not enough to decide: get a quote`, do just that, enter the price as firm and look again.

Don't commit a workbook with real figures in it. Git ignores every other Excel file.

## Power BI report

[powerbi/RebateGuard.pbip](powerbi/RebateGuard.pbip) has the model and [three pages](docs/powerbi_pages.md): summary, contracts and tiers, risk. The report is in French. The study figures on the public risk page are made up; the real result is the 0.63% above.

1. Create a shortcut to this folder, so no personal path ends up in the report:

   ```powershell
   New-Item -ItemType Junction -Path C:\RebateGuard -Target (Get-Location)
   ```

2. Open the file in Power BI Desktop. Keep `DossierProjet` = `C:\RebateGuard` and `SourceDonnees` = `Démonstration`.
3. Refresh.

The `Pays` role only shows purchases for the user's own country, and hides tiers and study results. Product and manufacturer names stay visible, without amounts.

## Tests

```powershell
.venv\Scripts\python -m pytest --ignore=tests/test_classeur.py --ignore=tests/test_powerbi.py
```

Tests that need the real data are skipped if it isn't there. The two files left out need Excel, PowerShell 7 or Power BI Desktop, so they only run on a Windows PC that has them, never on GitHub. The Power BI test opens its own window on a copy, then closes it.

**Why you'll see fewer tests than I do.** A fresh copy runs 76 tests: 59 pass and 17 are skipped. My PC runs 181. Counted on 29 December 2026:

| Group | Tests | Fresh copy | My PC |
|---|---|---|---|
| Demo, invented data and privacy | 59 | Run | Run |
| Real data, real results or private lists | 17 | Skipped, they aren't here | Run |
| Excel workbook | 68 | Left out | Run |
| Power BI report | 37 | Left out | Run |
| **Total** | **181** | **59 run, 17 skipped** | **181 run** |

One more test reads 2013 and later, so it's switched off everywhere.

**You can't rerun the real study from this repo alone:** it also needs the manufacturer matching tables, which aren't included. Only the demo runs from a fresh copy.

## Going deeper

- **How it was tested:** [quality page, failures first](docs/quality.md), [test protocol](docs/test_protocol.md), [checks, including the ones that failed](docs/checks.md), [code review by a separate AI agent](docs/independent_review.md)
- **Why the numbers look like this:** [explanations](docs/explanations.md), [published methods](docs/methods.md)
- **Data:** [data dictionary](docs/data_dictionary.md), [external sources considered](docs/external_data.md)
- **Plan and ideas:** [phases 3 to 5](docs/plan_phases_3_to_5.md), [Power BI pages](docs/powerbi_pages.md), [version 2](docs/version_2.md)

Code and result files keep their French names.
