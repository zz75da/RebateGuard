# RebateGuard: is a supplier discount threshold worth chasing?

**Question.** A buyer splits yearly volumes between manufacturers, and some give a discount above a yearly amount. Is it worth paying for an optimisation tool, or is a simple rule enough?

**Answer.** On these purchases, keep the simple rule. Even knowing the volumes in advance, the optimiser would have saved only **0.63%** in 2009-2012 (US$3.75 million out of 593.6 million, SIMULATED). I had set the limit at 1% before calculating, so I stopped the project there and did not run the final test.

**What to do instead.** Check the contracts close to a threshold, and ask for prices again before committing volumes. The Excel simulator helps with the first point.

| Excel simulator (in French, invented example) | Power BI report (in French, invented data) |
|---|---|
| ![Decision sheet of the Excel simulator, invented example](docs/images/simulateur_decision.png) | ![Summary page of the Power BI report, invented data](docs/images/powerbi_synthese.png) |

**Limits**
- **The discounts are assumed.** The data contain no contract. With discounts 1.3 to 1.4 times larger, the result would reach 1%.
- **The gain is unstable.** An optimiser that does not know the volumes saves 0.59%, but its gain turns negative without one of two products or one of two manufacturers.
- **Some prices are estimated.** With large errors, the 0.63% could be anywhere from -0.1% to 1.3%.
- **This is not a general law.** It covers four years and one type of purchase.

More: [5 slides with speaker notes](slides/rebateguard.pptx) · [decision log](docs/decisions.md) (in French)

## Résumé en français

**Question :** faut-il payer un outil d'optimisation pour répartir ses achats entre fabricants et atteindre des paliers de remise ?

**Réponse :** pas sur ces achats. Avec des remises **supposées** de 2 à 5 %, l'optimisation n'aurait rapporté que 0,63 % de plus que la règle simple sur 2009-2012, sous le seuil de 1 % fixé à l'avance. Le test final sur 2013-2014 n'a pas été lancé. Mieux vaut vérifier à la main les contrats proches d'un seuil et redemander les prix avant d'engager les volumes.

Pour comprendre sans vocabulaire technique : [page pour un directeur des achats](docs/explique_directeur_achats.md).

## Run the demo

You need Windows and Python 3.12. The demo uses invented data only: no real data, Excel or Power BI needed.

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt -e .
.venv\Scripts\python -m rebateguard.demo
```

It prints the simulator's answer for one invented contract, then an invented price, volume and mix analysis.

## What is real, what is simulated

| | Content |
|---|---|
| **Real** | Deliveries, quantities, prices and manufacturers from the public [USAID SCMS Delivery History](https://www.kaggle.com/datasets/apoorvwatsky/supply-chain-shipment-pricing-data). The study uses 2006 to 2012. The data file is not in this repository. |
| **Assumed** | Contracts, discount tiers (2, 3 and 5%), thresholds and supply limits. Every saving depends on them, so it is labelled SIMULATED. |
| **Estimated** | The price of a manufacturer that sold nothing that year. |
| **Invented** | Everything in [demo/](demo), including the workbook example and the Power BI screenshots. |

- **2013 and 2014 were kept for one final test, which was never run.** Some descriptive figures and a few lines from those years were seen early in the project; no strategy was tested on them. The [decision log](docs/decisions.md) gives the details.
- **The data show deliveries, not contracts.** Lines shipped from a warehouse are not direct purchases from the manufacturer.

## Excel simulator

[demo/simulateur_renouvellement.xlsx](demo/simulateur_renouvellement.xlsx) answers one question: should you move volume to reach a discount tier? The workbook is in French.

1. In the `Paramètres` sheet, fill in the yellow cells: suppliers, prices, volumes and tiers.
2. For each price, choose `Ferme` if you have a quote, or `Estimé` if not.
3. Choose the tier you are aiming for, then your probabilities. Each total must be 100%.
4. Read the `Décision` sheet: the answer, the reason, the average gain and the minimum discount to negotiate.
5. If the answer is `On ne peut pas conclure` (no conclusion possible), ask for a quote, enter it as a firm price and read the answer again.

Do not commit a workbook that contains real figures. Git ignores every other Excel file.

## Power BI report

[powerbi/RebateGuard.pbip](powerbi/RebateGuard.pbip) contains the model and [three pages](docs/pages_powerbi.md): summary, contracts and tiers, risk. The study figures on the public risk page are invented; the real result is the 0.63% above.

1. Create a shortcut to this folder, so that no personal path is saved in the report:

   ```powershell
   New-Item -ItemType Junction -Path C:\RebateGuard -Target (Get-Location)
   ```

2. Open the file in Power BI Desktop. Keep the parameters `DossierProjet` = `C:\RebateGuard` and `SourceDonnees` = `Démonstration`.
3. Refresh the data.

The `Pays` role shows only the purchases of the user's country and hides tiers and study results. Product and manufacturer names stay visible, without amounts.

## Tests

```powershell
.venv\Scripts\python -m pytest --ignore=tests/test_classeur.py --ignore=tests/test_powerbi.py
```

Tests that need the real data are skipped when it is missing. The two ignored files need Excel, PowerShell 7 or Power BI Desktop, so they run only on a Windows PC that has them. The Power BI test opens its own window on a copy, then closes it.

**Rerunning the real study** also needs the manufacturer matching tables, which are not in this repository. The demo is the only part that runs from a fresh copy.

## Documents (in French)

- [Decision log](docs/decisions.md) · [Test protocol](docs/protocole_test.md) · [Checks and results](docs/plan_controles.md) · [Independent review by a second AI agent](docs/relecture_independante.md)
- [Explanations of each result](docs/explications.md) · [Published methods used](docs/methodes.md) · [Interview questions](docs/fiche_entretien.md)
- [Data dictionary](docs/dictionnaire_donnees.md) · [External data considered](docs/donnees_externes.md)
- [Plan of phases 3 to 5](docs/phases_3_a_5.md) · [Power BI pages](docs/pages_powerbi.md) · [Ideas for a version 2](docs/v2.md)
