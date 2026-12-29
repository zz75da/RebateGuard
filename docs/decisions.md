# Decision log

Every choice that shaped the project, with the reason behind it.

**Status:** **Approved** means I explicitly said yes. **Default** means the cautious option was picked and can still be changed. **Applied** means a rule written earlier gave the answer. **Cancelled** means I had it reversed.

| No. | Date | Topic | Decision | Why | Status |
|---|---|---|---|---|---|
| 1 | 2026-12-29 | Python | Version 3.12 in `.venv` | The machine's default `python` is too old. | Approved |
| 2 | 2026-12-29 | Year of a purchase | Year of `Delivered to Client Date` | It's the one date field that's always filled in. | Approved |
| 3 | 2026-12-29 | Comparable product | Same description, dosage, form and pack size | The incoterm is flagged separately. | Approved |
| 4 | 2026-12-29 | Real data | `data/` and `outputs/` stay out of Git, along with any CSV, Excel, Parquet or PBIX file, except `demo/*.csv` | Licence still to be confirmed. | Approved |
| 5 | 2026-12-29 | Who the suppliers are | A hand-checked matching table. Never merge a distributor with a manufacturer. Abbott (diagnostics) and AbbVie (drugs) stay separate. Ignore any takeover that came after the decision. When in doubt, keep apart and flag it. | One bad merge throws off the yearly total. | Approved; table to be reviewed |
| 6 | 2026-12-29 | Competition | Judged on the real manufacturer. A product is open to choice in year N if at least two manufacturers had already delivered it before N. Determine is always excluded. Excluded volume still counts towards the total of the supplier who invoices it. Sensitivity: same country. | Several sellers don't make several manufacturers. | Approved |
| 7 | 2026-12-29 | Contract | One supplier group × one calendar year, volume committed per product, tier based on the supplier's total yearly value across all direct products. **This is a modelling assumption: the file contains no contracts.** | That's the level at which a yearly discount works. | Approved |
| 8 | 2026-12-29 | Branded products | Left out of the choice even if two sites make them. The brand is only used to exclude, never to claim there's competition. | Viread from Gilead and Aspen, or Clearview from Chembio and Inverness: one brand, not two rival offers. | Default |
| 9 | 2026-12-29 | Token prices | Pack price ≤ $0.01: keep the line, but leave it out of price comparisons and out of the choice | Donations or nominal prices. | Default |
| 10 | 2026-12-29 | "Comparable products" step | No accessories or token prices, manufacturer identified, product already delivered directly before N | With no history there's no reference price or volume. So 2006 is zero by construction. | Default |
| 11 | 2026-12-29 | Price-volume-mix | Worked out per sub-class, then added up. New products, stopped products and token prices are shown separately. | You can't add a pack of 100 tests to a bottle of 60 tablets. | Approved, the only definition in the project |
| 12 | 2026-12-29 | Standard Diagnostics | Kept separate from Inverness, its majority owner since February 2010 | No effect on the choice: no test is open to it. | Approved |
| 13 | 2026-12-29 | Matching tables | Out of Git until phase 5. The demo data gets its own made-up table. | A clone has to work without the real data. | Approved |
| 14 | 2026-12-29 | Main scope | `Direct Drop` + `From RDC`, at manufacturer level. `Direct Drop` alone as a comparison. **Decided before any test, on data up to 2012.** Replaces the first scope. | `Direct Drop` alone mixes up demand and choice of delivery route. | Approved |
| 15 | 2026-12-29 | Contract (replaces no. 7) | Central buyer × manufacturer group × calendar year, only for manufacturers with at least one product open to choice. Everything else they sell still counts towards the total. **Modelling assumption.** | Follows the new scope. | Approved |
| 16 | 2026-12-29 | External data | FDA as a sensitivity, WHO as what-if scenarios, PEPFAR budgets dropped. See [the review](external_data.md). | Couldn't find when the budgets were published. | Approved |
| 17 | 2026-12-29 | Abbott (diagnostics) | Treated as a reseller of Determine, medium confidence | Determine was sold to Inverness in June 2005. | Approved |
| 18 | 2026-12-29 | Aspen | Real manufacturer read line by line from `Manufacturing Site` | Aspen also resells Janssen and GSK. | Approved |
| 19 | 2026-12-29 | Tuning years | Decisions for 2009 to 2012, history from 2007 | The wider scope covers 2009 well enough. | Default, following the rule already set |
| 20 | 2026-12-29 | 2013-2014 closed | Loading stops at 2012 by default. The benchmark check, which reads every year, is off until phase 2C. | No calculation at all, not even a descriptive one, before the one-off test. | Default |
| 21 | 2026-12-29 | Protocol | [test_protocol.md](test_protocol.md), version 1 | Written before any strategy was calculated. Requested changes went in before the code. | Approved |
| 22 | 2026-12-29 | Discount rates | Grids of 1/2/3, 2/3/5 and 4/7/10%, the same for every manufacturer | Textbook examples from other industries. This tests a method, not whether those discounts existed. | Approved |
| 23 | 2026-12-29 | Aggregated figures in the protocol | Kept in Git locally, to be listed before anything is published | Licence still to be confirmed. | Approved |
| 24 | 2026-12-29 | Pausing phase 2B | Three points of the protocol fixed (nos. 25 to 27). **Found and decided without having seen any saving**: I'd only looked at volumes, capacities, run times and solver gaps, up to 2012. | They couldn't be applied in practice. | Approved |
| 25 | 2026-12-29 | Scenarios re-centred | Ratios divided by their mean, with a check on the median and a cap if needed | On average the scenarios came out at 2.3 to 2.7 times last year's volume. | Approved |
| 26 | 2026-12-29 | Rule A | Start with the products that have the fewest eligible manufacturers, then the biggest. Any capacity increase is shared by A, B, C and D. | In the old order, A got stuck. | Approved |
| 27 | 2026-12-29 | Number of scenarios | Start at 50. Stability measured on 2,000 fresh scenarios, with a cost gap of 0.2% at most. | With 100, the 0.1% gap wasn't reached in 5 to 6 minutes. | Approved |
| 28 | 2026-12-29 | Spread | Take the coverage closest to 80%, rather than the smallest spread that reaches 70% | I'd asked to get closer to 80%. Provisional coverages had been seen, but no savings. | Default |
| 29 | 2026-12-29 | Checks against mistakes | [checks.md](checks.md) | Try to prove ourselves wrong. | Approved |
| 30 | 2026-12-29 | Forecast | Keep "same as last year". Average WAPE per product: 0.46, against 0.49 (two-year average) and 0.59 (trend). Bias of -4% to -41% depending on the year. | Nothing else met the written rule. | Applied |
| 31 | 2026-12-29 | Spread | 2, the widest allowed. P10-P90 coverage: 72%, short of the 80% target. | Closest to 80% out of 1, 1.5 and 2. The scenarios are still too narrow. | Applied |
| 32 | 2026-12-29 | Capping the ratios | Triggered by 2010 (median 0.73) and 2012 (0.89), applied once to every year. **Hardly changed anything**: the medians are still 0.73 and 0.89. | The 95th percentile of the history is 5, which was already the limit. The rule only allows one pass, so nothing else was added. To be shown as a limitation. | Applied |
| 33 | 2026-12-29 | Number of scenarios | 50 confirmed. Cost gap between 3 seeds: 0.11% at most (2012), with 0.2% allowed. Proven solver gap: 0.20% at most. | Fixed before any saving on real volumes. | Applied |
| 34 | 2026-12-29 | Estimated prices | Checks 7a and 7b failed. Method and limits unchanged; the effect is shown next to the results. | The plan says to show it, not to adjust afterwards. | Applied |
| 35 | 2026-12-29 | **Stopping rule reached** | "Ceiling" for 2009-2012 with the central grid: **0.63%** ($3.75M out of $593.6M), under the 1% limit. The final test isn't run. Savings for B, C and D on real volumes hadn't been calculated yet. | The rule was written before the calculation (§ 13 of the protocol). Cost confirmed by the separate calculation. | Approved, final verdict |
| 36 | 2026-12-29 | Finishing 2B, for description only | Savings, checks, sensitivities and tests added, all labelled "exploratory, after the verdict" | Understand the result without touching it | Approved |
| 37 | 2026-12-29 | "Same country" sensitivity | B only. C and D not calculated. | Up to 94 decisions instead of 20: the solver runs out of time. | Default |
| 38 | 2026-12-29 | Published methods | [Eight references](methods.md) applied to the result | I'd asked for a check on the method, the tests and the conclusion | Approved |
| 39 | 2026-12-29 | Scope | Excel, Power BI, 5 slides and a clean repo. No platform, API or digital twin. | Keep it simple. | Approved |
| 40 | 2026-12-29 | Where each figure comes from | Five labels, shown with every figure. A mix takes the weakest one: simulated, predicted, external, calculated, observed | Never pass off a simulated figure as an observed one. | Approved |
| 41 | 2026-12-29 | Showing estimated prices | A range plus the number of observations. P5-P95 bounds from check 7 proposed. | A single figure would hide the error we measured. | Approved |
| 42 | 2026-12-29 | Delivery times | Phase 4, up to 2012, `Direct Drop` and `From RDC` kept apart, no ranking under 30 lines, descriptive only | A late warehouse isn't a late manufacturer. | Approved |
| 43 | 2026-12-29 | Version 2 | GPRM and WHO prequalification [noted down](version_2.md), not built | Out of scope. | Approved |
| 44 | 2026-12-29 | Advice on prices | Price review clause and a fresh quote, not a fixed price | Prices were falling by 4.5% a year at the median, for the same product and manufacturer (2009-2012). | Approved |
| 45 | 2026-12-29 | How the simulator answers | "Yes" if, at every price tested, the average gain is positive and the effort makes the tier more likely. "No" if that's never true. Otherwise, ask for a quote. | Without the second condition, a pricier competitor would give "Yes" even when the tier is out of reach. | Approved |
| 46 | 2026-12-29 | Public workbook | The only Excel file tracked by Git. Made-up example, including the ± 20% range, labelled SIMULATED. | The real coefficients and the number 145 were taken out: no real figure in `demo/`, and a test checks it. | Approved |
| 47 | 2026-12-29 | Mix in Power BI | **Cancelled.** It took manufacturer switches out of the price effect and lumped volume and mix together. Back to decision 11 everywhere. | Two definitions told two different stories about 2012. See [the details](powerbi_pages.md). | Cancelled |
| 48 | 2026-12-29 | Security by country | Tiers and study results hidden from the `Pays` (country) role | A contract threshold or total covers every country and would give away their purchases. | Approved |
| 49 | 2026-12-29 | Power BI source | One parameter switches between demo and real data. Any year after 2012 blocks the refresh. | 2013-2014 stay closed. | Approved |
| 50 | 2026-12-29 | A contract that's "close" | Short by 15% of the year's purchases at most. The setting is visible on the page and labelled as an assumption. | Same rule as the workbook. | Approved |
| 51 | 2026-12-29 | Public risk page | Made-up study results, labelled as simulated, with a note pointing to the README for the real one | No real figure in `demo/`. | Approved |
| 52 | 2026-12-29 | Catalogue names | Every country can see product and manufacturer names, without amounts | Accepted limitation. | Approved |
| 53 | 2026-12-29 | Language | Everything in English, in a plainer, more natural tone, except the Power BI report, which stays in French | The original French wording is still in the Git history. | Approved |
| 54 | 2026-12-29 | Prices shown | Average prices and volumes by manufacturer, product and year taken out of the explanations, and six average prices and two manufacturers' 2009 thresholds out of the independent review. The three worked decisions now use made-up data | The licence of the source data is unclear, so I only keep summary figures. | Approved |
| 55 | 2026-12-29 | Licences | The two contradictory statements on the data are quoted as they are. MIT for the code only | State the facts and leave it there. | Approved |
| 56 | 2026-12-29 | Purchases by manufacturer | Amounts that gave a named manufacturer's purchases, or let you work them out, taken out of the explanations. Simulated gaps and percentages stay | Same reason as no. 54. Two tests stop them from coming back. | Approved |

**A limitation to keep in view everywhere:** the data shows deliveries out of a warehouse, not purchases from the manufacturer, and those lines have no order date.

## What was seen of 2013-2014

Those two years were **not used for tuning**. That doesn't make them **a blind test**:

- descriptive statistics for 2013 and 2014 were seen when the dataset was chosen, before this project started;
- on 2026-12-29, while scoping the project, the AI assistant ran a few counts over every year, 2013 and 2014 included: lines, value, suppliers, products, countries, and the share of value where the product already had one or more suppliers;
- in phase 1, the quality checks covered every year. They showed a few lines from 2013 and 2014: duplicates, zero or odd prices, supplier and site names.

No strategy, forecast or discount was evaluated on those years. The business analysis stops at 2012: the code rejects anything later, and a test makes sure of it.
