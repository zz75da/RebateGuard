# Plan for phases 3 to 5

**Where things stand:** phase 3 built on 2026-12-29 ([discount_simulator.xlsx](../demo/discount_simulator.xlsx)). Phase 4 built the same day: model, measures, tests and [three pages](powerbi_pages.md). Phase 5, step 1: [5 slides](../slides/rebateguard.pptx), README and interview questions reviewed. Step 2: [quality page](quality.md), [20-line extract](../demo/extract/README.md), property tests and GitHub Actions file written, waiting for my review. Nothing published yet.

The example in this plan uses the range measured on real deliveries; the public workbook uses ± 20%, SIMULATED. The workbook also differs from the plan in three ways: `INDEX` and `MATCH` instead of `XLOOKUP`, "firm price" instead of "observed price", and a stricter answer rule, written in the Decision sheet.

The project no longer tries to sell an optimiser. It shows how to estimate, before investing, what a renewal tool could bring in. The 0.63% verdict stays visible everywhere and 2013-2014 stay closed.

## Rules shared by Excel, Power BI and the slides

### Where each figure comes from

Every figure shown carries a label, in an "Origin" column or right next to it. A result that mixes several origins takes the weakest one.

| Rank | Label | Meaning | Examples |
|---|---|---|---|
| 1, the weakest | **SIMULATED** | Depends on an assumed discount, contract, capacity or probability | The 0.63% saving, the whole Alpha/Beta example |
| 2 | **PREDICTED** | Estimated for a value that wasn't observed | Planned volume, estimated price |
| 3 | **EXTERNAL** | Comes from another source | FDA approvals |
| 4 | **CALCULATED** | Worked out from observed values only | Median delay, yearly purchases |
| 5 | **OBSERVED** | Read as is in the data | Price and date of a delivered line |

- **One table, `provenance`,** lists each figure, its label and the figures it depends on.
- **In Excel:** the buyer picks the origin of each input from a list. A result takes the lowest rank among its inputs: `=INDEX(Labels,MIN(Input_ranks))`.
- **Test 1:** work out each label again from what it depends on. Any gap fails.
- **Test 2:** any figure that depends on a simulated value, even remotely, must be SIMULATED, never OBSERVED.
- **Test 3:** read the finished files. A figure with no label, or missing from the table, fails.
- **Test 4:** put OBSERVED on a simulated figure on purpose. The tests have to catch it.

### Estimated prices: a range, not a single figure

Shown as: "between $7.97 and $11.58 (PREDICTED, 145 observations)".

- **Calculation:** the estimated price is multiplied by 0.821, then by 1.194. These bounds cover 90% of the errors in check 7, where 145 known prices were hidden then estimated. *Source: `methode_bornes.csv`, P5-P95 line.*
- **How far it goes:** the 145 observations come from 21 products and 7 manufacturers, so they aren't independent. It's no 90% guarantee for a new price.
- **Blind spot:** for a manufacturer that has never delivered the product, the real error is unknown.
- **Known bias:** the estimate is 2.3% too low for the manufacturer that looks cheapest, 4.2% too high for the others. The range isn't corrected for that, and it'll say so.

## Phase 3: Excel, "is this tier worth aiming for?"

A buyer fills in one sheet and reads the answer in the Decision sheet. The workbook runs without Python and the example in it is made up.

**The idea:** aiming for a tier costs something, because you have to move volume away from a cheaper competitor. The workbook compares that extra cost with the discount earned, in 9 combinations of volume and price.

### Sheets and columns

| Sheet | Columns or cells |
|---|---|
| **Inputs** (to fill in) | Supplier; price; competitor's price; **for each price: observed or estimated, low, high, number of observations**; planned volume without the effort; volume moved to reach the tier; table of tiers (threshold, rate, first threshold at 0); tier aimed for; low, central and high volume with probabilities; low, stable and high price change with probabilities; **origin of each input** |
| **Contracts** (inputs and calculation) | Supplier; year; past purchases; next threshold; amount short; amount short in %; current rate; next rate; status (far, close, reached); **origin** |
| **Scenarios** (calculation, 9 rows) | Volume; price; probability; purchases without the effort; rate; net cost without the effort; purchases with the effort; rate; net cost with the effort; gain; tier reached (0 or 1); **origin** |
| **Decision** (result) | Average net cost with and without the effort; average gain; probability of reaching the tier; worst case; break-even discount; **average gain at the low and high price**; **origin of each result**; one-sentence answer |
| **Checks** | Excel value; Python value; gap; status. Also: probabilities add up to 100%, thresholds go up, no cell in error, **no figure without an origin** |

### Key formulas

Cell names in plain words.

| Calculation | Formula |
|---|---|
| Purchases without the effort | `=Planned_volume*(volume_factor)*Price*(1+price_change)` |
| Purchases with the effort | `=(Planned_volume*(volume_factor)+Moved_volume)*Price*(1+price_change)` |
| Rate obtained | `=XLOOKUP(Purchases,Thresholds,Rates,0,-1)` |
| Net cost without the effort | `=Purchases_without*(1-Rate_without)+Moved_volume*Competitor_price*(1+price_change)` |
| Net cost with the effort | `=Purchases_with*(1-Rate_with)` |
| Gain for the row | `=Cost_without-Cost_with` |
| Probability of the row | `=Volume_probability*Price_probability` |
| Average gain | `=SUMPRODUCT(Probability,Gain)` |
| Estimated price, low and high | `=Estimated_price*0.821` and `=Estimated_price*1.194` (coefficients read from a cell, not rounded) |
| Answer | If the average gain is positive at both the low and the high price: "yes". If it's negative at both: "no". Otherwise: "can't tell, ask for a quote" |
| Origin of a result | `=INDEX(Labels,MIN(Input_ranks))` |
| Probability of reaching the tier | `=SUMPRODUCT(Probability,--(Purchases_with>=Target_threshold))` |
| Break-even discount | `=Target_rate-Average_gain/(SUMPRODUCT(Probability,Purchases_with,--(Purchases_with>=Target_threshold))-SUMPRODUCT(Probability,Purchases_without,--(Purchases_without>=Target_threshold)))` |

The last formula works when the target is the highest tier. If it isn't, it only covers the rows that fall in that tier. The workbook only shows it if the result stays above the rate of the tier below.

### Worked example, entirely made up

- **Supplier Alpha:** price $10.00, 90,000 units planned. Discount of 2% from $800,000 and 3% from $1,000,000, on the whole year's purchases.
- **The effort:** move 15,000 units from Beta, which sells them at $9.70. The extra cost is $0.30 per unit.

**Central case:**

| | Without the effort | With the effort |
|---|---|---|
| Purchases from Alpha | 90,000 × 10 = $900,000 | 105,000 × 10 = $1,050,000 |
| Discount | 2% = $18,000 | 3% = $31,500 |
| Purchases from Beta | 15,000 × 9.70 = $145,500 | $0 |
| **Net cost** | **$1,027,500** | **$1,018,500** |

The effort brings in **$9,000**: $13,500 of extra discount, minus $4,500 of extra cost.

**The 9 combinations** (Beta's price is assumed to move the same way):

| Gain in $ | Price -3% (30%) | Stable price (50%) | Price +2% (20%) |
|---|---|---|---|
| Volume -10% (25%) | 14,259 | **-1,500** | **-1,530** |
| Planned volume (50%) | 8,730 | 9,000 | 9,180 |
| Volume +10% (25%) | 9,603 | 9,900 | 0 |

**How to read it:**
- **Average gain: $7,241.** Probability of reaching the tier: 75%. Worst case: -$1,530.
- **Break-even discount: 2.04%**, against the 3% on offer. Calculation: 3% - 7,240.65 / (805,950 - 50,490).
- **Answer shown:** "Yes, aim for this tier: $7,241 average gain, 3 chances out of 4 of reaching it, loss limited to $1,530."
- **Top-left case:** the target tier isn't reached, but the effort saves the 2% discount, which the price drop would have cost you.

**Limitation to show in the workbook:** the probabilities are typed in by the buyer. The result is only as good as they are.

**Same example, if Beta's price is only an estimate:**

| Beta's price | Central gain | Average gain |
|---|---|---|
| Low: $7.97 | -$16,995 | -$18,625 |
| Estimated: $9.70 | $9,000 | $7,241 |
| High: $11.58 | $37,167 | $35,267 |

- **By hand, low price:** $13,500 of extra discount, minus 15,000 × (10 - 7.967) = $30,495 of extra cost, so -$16,995.
- **Answer shown:** "Can't tell: ask Beta for a quote." The "yes" above only holds if the $9.70 price is firm.
- **Origin:** SIMULATED either way, because the discounts and the probabilities are made up.

### Planned checks

- The 9 rows, the results and the gains at the low and high prices recalculated in Python, maximum gap of $0.01.
- The four origin tests above.
- One case just below the threshold, one exactly on it and one just above.
- Really opened and recalculated in Excel, with no error. If that can't be done, we say so.

## Phase 4: Power BI, 3 pages

**Replaced by the [pages as built](powerbi_pages.md).** The text below is kept for the record, except for the delivery-time rules, which still apply.

1. **Summary:** the verdict, the three readings (0.63%, 0.46%, 0.75%) and the steps from A to the "ceiling".
2. **Contracts:** thresholds aimed for, reached and lost, by manufacturer and by year (SIMULATED); delivery times (CALCULATED), in a separate block.
3. **Fragility:** curve by discount level, effect of prices, removing a country.

### Delivery times, Contracts page

Descriptive only, no new optimisation. Data up to 2012.

- **Gap:** actual delivery date minus planned date, in days. Positive = late.
- **Columns:** route; manufacturer; number of lines; median gap; share of lines delivered late; origin.
- **Two separate tables:** `Direct Drop` and `From RDC`. The second one is titled "Warehouse delays, not to be blamed on the manufacturer".
- **Fewer than 30 lines** on a route: figures and number of lines shown, but no ranking.
- **To write under the tables:**
  - the planned date may have been revised along the way, and the data doesn't say when;
  - even with `Direct Drop`, a delay can come from transport, customs or the client;
  - deliveries planned for late 2012 but received in 2013 are missing, which understates recent delays;
  - several lines can belong to the same shipment.
- **Test:** median, share late and number of lines recalculated separately, and no ranking under 30 lines.

### General choices

- **Removed:** the scenario table and the Risk page based on C and D.
- **Kept:** security by country with a test, totals matched against Python, PBIP format.

## Phase 5: presentation and repo

- **Advice on prices in the slides:** a review clause and a fresh quote before committing volumes. Don't recommend a fixed price, because prices were falling.
- **5 slides in English,** each showing where its figures come from: the recommendation; the problem and the data; the evidence; risks and limits; next steps and the simulator.
- **README in English,** with made-up demo data.
- **Interview questions:** figures compared with the result files by `tests/test_presentation.py`.
- **Before publishing anything:** data licence, list of the aggregated figures visible in `docs/`, and my explicit go-ahead.

### Added to phase 5, built in step 2

1. **`docs/quality.md`, 2 pages at most.** Columns: requirement, risk, test, evidence, status. Failed checks are in there too (7a and 7b on estimated prices, for example). Allowed wording: "Inspired by ISO/IEC 25012". Never "compliant" or "certified".
2. **A demo extract of about 20 lines,** with expected results you can check by hand.
3. **Property tests (Hypothesis) on the tiers:**
   - multiply prices and thresholds by the same factor: cost is multiplied by that factor;
   - higher rates never increase the cost;
   - don't write: "price +10% so cost +10%" or "more volume so higher cost". Both are false when the discount applies to the whole volume.
4. **GitHub Actions, on the demo only:** ruff, pytest with coverage shown, pip-audit, secret scanning. Tests that need Power BI or Excel stay local, and the README will say so.

**Price-volume-mix in the slides:** the definition from decision 11, with volume and mix always kept apart.

## Not planned

No platform, API, database, dbt, MLflow, Streamlit, quality dashboard or digital twin. The scope stays: Excel, Power BI, 5 slides, clean repo. Ideas set aside for now are in [version_2.md](version_2.md).

No new strategy, no new tuning, no final test. A follow-up with real contracts would be another project, with its own protocol.
