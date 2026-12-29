# The three Power BI pages

The report itself is in French. These screenshots use the demo data, so every figure in them is **made up (SIMULATED)**. Project file: [RebateGuard.pbip](../powerbi/RebateGuard.pbip).

## What the pages have in common

- **Title:** a conclusion written by a measure. It changes with the filters and the data source. "(sélection filtrée)", meaning filtered selection, is added when a filter is on.
- **Where the figures come from:** top right, then in square brackets in each visual's title. SIMULÉ = simulated, CALCULÉ = calculated, OBSERVÉ = observed.
- **Year:** "Dernière année" (latest year) by default, which is 2024 for the demo and 2012 for the real data.
- **Colours:** blue for up, orange for down, grey for a total. They come from a palette designed for colour-blind readers (Okabe-Ito). The values are always written out.
- **Number of data visuals:** 4, 3 and 4. Titles, filters and notes don't count.

## 1. Summary (Synthèse)

![Summary page, demo data](images/powerbi_synthese.png)

**Question:** how much do we buy, from whom, and why did the amount change?

The title names the biggest effect in the direction of the change. "Malgré" (despite) names the biggest effect the other way, if it's at least 10% of the first.

### One definition of price-volume-mix

It's the phase 2A one (decision 11), in Python, in Power BI, in the documents and in any slide that uses it. The Excel workbook doesn't have one.

| Effect | Calculation, for products delivered in both years |
|---|---|
| Price | This year's quantity × change in average price for the same pack |
| Volume | Last year's value × change in the total number of packs, by sub-class |
| Mix | How packs are spread between products, at last year's prices. Positive: demand is moving to more expensive products |
| New, stopped, token prices | Shown separately |

**A change worth flagging:** the first mock-ups (decision 47, cancelled) split things differently. Year 2012, real data, in $M:

| Effect | Phase 2A, the valid one | Mock-up, cancelled |
|---|---|---|
| Price | -35.2 | -30.3 |
| Change of manufacturer | included in price | -4.8 |
| Volume | -8.5 | +47.0, mix included |
| Mix | +55.5 | |
| New | +3.8 | +3.8 |
| Stopped | -4.7 | -4.7 |
| **Total** | **+10.9** | **+10.9** |

- **Price:** buying the same product from a cheaper manufacturer is part of the price effect. The page says so in a note, without adding it on top.
- **Volume and mix:** they pull in opposite directions in 2012. Putting them together made it look as if volumes had gone up.

## 2. Contracts and tiers (Contrats et paliers)

![Contracts and tiers page, demo data](images/powerbi_contrats.png)

**Question:** which contracts are close to a threshold, and which manufacturer delivers late?

- **"Close" is an assumption.** You can set it on the page from 5 to 30%; the default is 15%.
- **No contract close:** the title says so, and the table still shows them all.
- **Late deliveries:** every year loaded, even if one is selected. The number of lines and the median sit next to the share delivered late. No ranking and no conclusion under 30 lines.

## 3. Risk (Risque)

![Risk page, demo data](images/powerbi_risque.png)

**Question:** who do we depend on, what are prices doing, and what is optimising really worth?

- **Demo:** made-up study results, with the note "Résultat réel : voir le README" (real result: see the README).
- **Real data:** 0.63% and its limits, never in the report's public files.

## Limitations

- **Visible names:** a user restricted to one country can see every product and manufacturer name, without amounts. Accepted.
- **For a single country:** the contracts table and the study table are empty. Their titles explain why.
- **Assumed tiers:** the data has no contracts.
- **An effect describes the change,** it doesn't give the cause.
- **View by country:** the figures were tested with the real role. The display was checked with files cut down to one country, not with the "View as" button.
