# Test protocol

**Version 1, 2026-12-29. Status: approved with changes. Written before any saving was calculated.**

*This is a translation. The original, in French, is frozen under the Git tag `protocole-v1`. No rule and no figure has changed.*

**Fixes made on 2026-12-29, decided without having seen any saving:** scenarios re-centred (§ 7), order of rule A (§ 4), number of scenarios and stability criterion (§ 4 and 7). They came from looking at volumes, capacities and run times up to 2012.

The question: once the real volumes are known, does an optimisation that allows for uncertain volumes do better than a simple rule?

## 1. What's real, what's assumed

| Real | Assumed |
|---|---|
| Deliveries, volumes, prices, manufacturers, countries | Yearly contracts, tiers, discount rates, capacities |

- **Contract (modelling assumption):** central buyer × manufacturer group × calendar year.
- **Limitation to show with every result:** the data shows deliveries out of a warehouse, not purchases from the manufacturer. Those lines have no order date.
- **Every saving depends on the simulated tiers.**

## 2. Scope and periods

| Item | Rule |
|---|---|
| Main case | `Direct Drop` + `From RDC`, at the level of the real manufacturer (`Manufacturing Site`) |
| Product open to choice in N | At least two manufacturers delivered it before N. Excludes Determine, brands, accessories and prices ≤ $0.01 |
| Contracts for year N | Manufacturers that had already delivered at least one product open to choice before N |
| Yearly total | The manufacturer's full value, including products not open to choice |
| History | Volumes and prices from 2007. 2006 is incomplete and only used to show that a past delivery took place |
| Tuning | Decisions for 2009, 2010, 2011 and 2012 |
| Final test | Decisions for 2013 and 2014, **run once only** |

**Why 2009:** with the wider scope, 54% of 2009's value is already open to choice, against 50 to 66% depending on the year between 2008 and 2012. Its weak spot: only one past transition (2007 to 2008) to estimate uncertainty from.

2013-2014 is a period "not used for tuning", not a blind test: see [decisions.md](decisions.md).

## 3. Decision and constraints

The decision is a **share per product and per manufacturer**, between 0 and 70%. For each product, the shares add up to 100%. Committed volume = share × planned volume. Planned volume is the chosen forecast (§ 7), and the scenarios have the same mean. There's no penalty for falling short on volume, other than the lost discount.

| Constraint | Value | Reason |
|---|---|---|
| Maximum share per manufacturer and product | 70% | Close to the median share seen for the leading manufacturer (68%) |
| Capacity: maximum yearly increase in a manufacturer's total | × 1.6 | Close to the third quartile of the increases seen (× 1.57; 27 cases, 2008-2012) |
| Minimum capacity for a small manufacturer | 5% of planned spend open to choice | Gives a newcomer a chance |

- Capacity is measured in value at constant prices (decision prices), because different packs can't be added up. A past increase reflects the demand received, not real capacity: it's an approximation.
- Capacity applies to the planned total, including products not open to choice. If those already exceed it, the manufacturer gets no volume from the choice.

**Same rules for A, B, C and D:**

| Situation | Rule |
|---|---|
| Real demand differs from the plan | The chosen shares apply to the real volume. No new decision during the year |
| At the real volume, a manufacturer exceeds its capacity | The excess is taken off its products open to choice, pro rata, then given to the other eligible manufacturers, from cheapest to most expensive at the decision price, within their capacity. The 70% share can then be exceeded |
| Nobody can take the excess | It stays with the original manufacturer, and the amount is published |
| No decision meets the constraints | All capacities are raised in steps of 10%, until A and the optimisation both have a solution. The increase is shared by all four strategies and shown next to that year's result |

## 4. Strategies

They all get the same prices, the same eligible manufacturers and the same constraints.

| | Strategy | Rule |
|---|---|---|
| **A** | Simple rule | One product at a time, starting with those that have the fewest eligible manufacturers, then from biggest to smallest: 70% to the best listed discounted price, the rest to the next one. The listed price assumes the highest tier. If capacity is reached, move on to the next. |
| **B** | Average volume | Minimises net cost for the average of the scenarios |
| **C** | Scenarios | Minimises average net cost over all scenarios |
| **D** | Cautious scenarios | Minimises 50% of the average cost + 50% of the 90% CVaR (average of the 10% worst scenarios) |

**Benchmark outside the verdict: the historical split.** The shares actually observed, with the same prices and the same simulated tiers. It had to deal with constraints we can't see (emergencies, local registrations, tenders): a gap with it doesn't show that the buyers got it wrong.

- **C is the candidate strategy.** B and D are there to understand the result. We won't pick the best of the three afterwards.
- **Solver:** branch and bound on the shares, where each bound is a linear programme solved by HiGHS (`scipy.optimize`). For B and the "ceiling", which have a single scenario, HiGHS solves the integer programme directly. The proven optimality gap is published for each calculation.

| Calculation | Maximum time | Target gap | Accepted gap | Beyond that |
|---|---|---|---|---|
| Main result | 20 minutes | 0.1% | 0.25%, shown | Labelled "fragile" |
| Sensitivities and robustness | 5 minutes | 0.25% | 0.25% | Labelled "fragile" |

- **Stability, measured without the real volumes:** the C decisions obtained with 3 seeds are evaluated on one shared set of 2,000 fresh scenarios, with the central grid. The cost gap between the 3 must be 0.2% at most each year. If not, the number of scenarios goes up. It's fixed before any saving is calculated on real volumes. **Result: 0.11% at most with 50 scenarios, the number kept.**

## 5. Prices

**For deciding:** last average price known at the end of N-1 for each product-manufacturer pair, weighted by quantity.
- Sales through a distributor are set aside if there's another sale the same year. If not, the price is kept and flagged.
- A price older than N-1 is brought up to N-1 using the product's median change at the other manufacturers. If there's nothing to compare with, it stays as is.

**For evaluating:** one single table, the same for every strategy.
- The price actually observed in N, if there is one for that pair.
- If not, the decision price adjusted by the product's median change between N-1 and N at the manufacturers observed. If there's nothing to compare with, it stays as is.

**Mandatory second reading:** the same result at decision prices, to isolate the effect of volumes. The share of cost evaluated with an estimated price is published for each strategy.

**Known bias:** the prices we see are mostly those of the manufacturers chosen at the time. The others are estimated. Incoterms aren't corrected for.

## 6. Simulated tiers

- The discount applies to the manufacturer's whole yearly value as soon as a threshold is reached.
- **Reference:** the manufacturer's **observed historical** total in N-1, with a floor of 1% of the total value of N-1. It's the same for every strategy. It's never the total a strategy would have produced the year before.
- **Thresholds:** 1.0, 1.2 and 1.5 times that reference. They're close to the quartiles of the increases seen (1.04, 1.21 and 1.57). So the middle tier is genuinely uncertain.

| Grid | Below threshold 1 | Threshold 1 | Threshold 2 | Threshold 3 |
|---|---|---|---|---|
| Low | 0% | 1% | 2% | 3% |
| **Central** | 0% | 2% | 3% | 5% |
| High | 0% | 4% | 7% | 10% |
| Control | 0% | 0% | 0% | 0% |

**Where these rates come from:** they're assumptions. They're based on textbook examples from other industries, not on a survey or on the antiretroviral market. **The project tests a decision method. It doesn't claim these discounts existed.**

Two findings even point the other way for this market:
- in our data, for the same product, manufacturer and year, doubling the size of a line only changes the price by -0.1%;
- [Waning et al., 2009](https://pmc.ncbi.nlm.nih.gov/articles/PMC2704041/) find no association between volume and price for 19 out of 24 antiretroviral forms (July 2002 to October 2007). For the other 5, large purchases cost 4 to 21% less. The study looks at individual purchases, not at a yearly total.

The rates are the same for every manufacturer. The thresholds vary, because they depend on each one's total.

## 7. Forecast and scenarios

**Reference forecasts, per product:**
1. last year;
2. average of the last two years;
3. last year × past growth of all products open to choice, kept between 0.8 and 1.5.

Reference 1 is the default. Another one only replaces it if its weighted absolute error (WAPE) is at least 5% lower on average over 2009-2012, and lower in at least 3 years out of 4. No other model will be tried. Volumes not open to choice follow the same method.

**Scenarios: 50 per decision to start with, fixed seed.** For each scenario:
1. draw a past transition (2009 to 2010, for example) known at the end of N-1;
2. draw countries with replacement, keeping all the products of a country together;
3. for each product, work out the ratio of real to planned volume over those countries;
4. apply that ratio to the forecast for year N.

The ratio is kept between 0.2 and 5. If a product has fewer than three countries in the transition drawn, the ratio for all medicines is used. Drawing whole countries keeps the link between products and countries.

**Where the uncertainty comes from:**
- mostly from differences **between countries and products**, and there are plenty of those;
- very little from shocks **between years**: 1 transition for 2009, 4 for 2012, 5 or 6 for the test. A shared shock that's never been seen won't be represented.
- It's very wide: from 2009 to 2012, half of the volumes per product moved outside the × 0.73 to × 2.38 range.

**Re-centring:** each product's ratios are divided by their mean over the scenarios. Ratios and means only use the history available at the end of N-1. Without this, the scenario mean was 2.3 to 2.7 times last year's volume.

**Spread:** the re-centred ratio r becomes 1 + spread × (r - 1), never below zero, and is then re-centred one last time. Possible spreads: 1, 1.5 or 2. We keep the one whose coverage (share of real 2009-2012 volumes between P10 and P90) is closest to 80%.

**Median check:** if the median of total volume falls outside 0.9 to 1.1 times the forecast for even one year, the ratios drawn from history are capped at their 5th and 95th percentiles, all products together, then re-centred. The rule then applies to every year, once only, and the spread is chosen again.

**Settings obtained (2009-2012, without any saving):** "last year" forecast, spread 2, cap applied. Coverage: 72%. The cap hardly changed anything, because the 95th percentile of the ratios is already the limit of 5. The median of total volume is still 0.73 in 2010 and 0.89 in 2012: **the scenarios for those years lean towards low volumes, whereas real volumes came in above the forecast.**

**The only settings allowed:** the reference forecast and the spread. Neither looks at how much the strategies save.

## 8. Special products

| Case | Treatment |
|---|---|
| Product new in N, or not open to choice at the end of N-1 | No decision. The real purchase is copied as is for every strategy, and counts towards the real manufacturer's total |
| Product open to choice with a zero forecast | No decision, same as a new product |
| Discontinued product (zero real volume in N) | The decision stands; volume is zero and the tier can be missed |
| Unknown manufacturer | Outside the choice and outside the total; value published |
| New manufacturer in N on a product open to choice | Not eligible in N; its volume is split according to the strategies |
| Price ≤ $0.01 | Left out of the calculation; quantity published |

## 9. Measures

**Main measure: saving achieved by C against A**, as a % of A's net cost and in $M, over 2013 and 2014 together, central grid. The cost covers all contracts, including volumes not open to choice.

| Measure | Definition |
|---|---|
| Promised saving | Saving against A calculated on decision day, with planned volumes and prices. The average saving expected over 2,000 fresh scenarios is published alongside |
| Achieved saving | The same saving with the real volumes and the evaluation price table |
| **Promise gap** | Promised saving - achieved saving, in points and in $M |
| Tiers aimed for and reached | Tier at planned volume against tier at real volume, per contract |
| Worst cases | Average cost of the 10% worst scenarios, and worst real year |
| Coverage | Share of total value that went through a decision |

Everything is published by year and by grid.

**Explanatory measures, named in advance:**

| Measure | What it shows |
|---|---|
| C against B | What allowing for uncertainty is worth |
| Breakdown of the saving | Saving = difference in cost before discount + difference in discount obtained |
| Control case with no discount | Every strategy redone with zero rates. Whatever is left comes from prices and constraints, not from tiers |
| Small manufacturers | Share of the discount difference coming from manufacturers whose N-1 total is under $5M |
| Estimated prices | Share of cost evaluated with an estimated price |

**Wording rule:** we only say the tiers worked if the discount difference is positive and the saving beats the control case. We only say the scenarios worked if C beats B.

**"Ceiling":** saving against A of a decision that knows the real volumes of N, but decides with the prices known at the end of N-1. A second "ceiling", for information, also knows the evaluation prices. The first one is the stopping criterion.
- The "ceiling" respects the maximum share and the year's capacities. If the real volume makes them impossible to meet, they're raised in steps of 10%, and that increase is shown.
- A strategy carried out at the real volume can go over 70% or over its capacity (§ 3). So the "ceiling" isn't always a strict maximum; check 8a, which is more flexible, covers that.

## 10. Sensitivities

One change at a time, on the central grid, with all four strategies.

| Sensitivity | Rule |
|---|---|
| Direct Drop only | Volumes, totals and history limited to `Direct Drop` |
| Same country | A manufacturer only serves a country if it has already delivered that product there. Volumes for countries with fewer than two eligible manufacturers are copied as is |
| Thresholds in dollars | Same thresholds for everyone: quartiles (25, 50 and 75%) of the N-1 totals of manufacturers under contract |
| Estimated prices ± 5% | Only the estimated evaluation prices are raised, then lowered, by 5%. Decisions don't change |
| FDA | Eligible if the approval, tentative or full, dates from at least 30 days before 31 December N-1. An approved manufacturer that's in the data but never seen on this product gets the product's highest known price |
| Warehouse purchase 6 months before delivery | `From RDC` lines are dated 6 months earlier. The main case uses 0 months |
| No capacity limit | The × 1.6 constraint is removed |
| WHO substitution | 15% then 30% of the **planned** volume moves from replaced treatments to recommended ones, pack for pack, in proportion to the planned volumes of the latter. Adult products only |

**FDA:** the 30 days are a safety margin, because the exact date the information went online isn't known.

**Purchase shifted by 6 months:**
- a delivery in the first half of the following year counts as a purchase of the year;
- for tuning, 2012 is therefore left out, because it would mean reading 2013;
- for the final test, `From RDC` lines from January to June 2015 have to be read, for this sensitivity only;
- the buyer knows what was ordered by the end of N-1, even though we only see it on delivery. So reading those lines isn't a leak, under that assumption.

**WHO:**
- the November 2009 recommendation is used from the 2010 decision: from stavudine to tenofovir or zidovudine;
- the June 2013 one is used from the 2014 decision: towards the tenofovir + lamivudine + efavirenz combination;
- the 15% and 30% rates are **assumptions**, not measurements;
- **only a summary of the 2009 document was read**, as the original couldn't be accessed.

## 11. Checking for leaks

- The decision function receives a table already cut at 31 December N-1. It has no access to anything later.
- **Perturbation test:** changing all the data from N onwards must not change any decision for year N.
- All external data carries a `date_disponibilite` (availability date). A line with no date, or published after 31 December N-1, raises an error.
- Loading stops at 2012 by default.
- **Limitation:** the constants in this protocol (70%, × 1.6, thresholds) were chosen by looking at 2007-2012. So the 2009-2012 results are optimistic, and will be presented as tuning, never as evidence.

## 12. How to read the result, fixed in advance

Over 2013-2014 together, strategy C against A:

| Verdict | Conditions |
|---|---|
| **Useful saving** | Achieved saving of at least 1% with the central grid, **and** positive in each of the two years, **and** positive with the low and high grids |
| **Failure** | Loss of at least 1% with the central grid, **or** a loss in both years |
| **Null result** | Everything else |

- **Can the promise be trusted?** Judged separately: good if C's promise gap is 1 point at most, bad beyond that. B's gap is compared with C's too.
- **Fragility:** if a sensitivity flips the sign of the saving, the verdict is followed by "fragile", with the name of the sensitivity.
- **Why 1%:** it's a practical threshold. Below it, the saving wouldn't justify the effort of putting this in place, and it would get lost in the uncertainty on prices. It isn't a statistical threshold.
- A null result or a failure will be published as such, in the same place and just as visibly.
- Two years allow neither a statistical test nor a general conclusion. No confidence interval will be shown for the saving.

## 13. Check before the final test

- 2009-2012 "ceiling" **below 1%** with the central grid: the final test isn't run and a next step is proposed.
- "Ceiling" **of at least 1%**: the 2009-2012 results are presented as optimistic, because those years were used to make choices.
- No assumption changes once these savings have been read. A corrected code error is recorded with the result before and after.

The checks against mistakes are set out in [checks.md](checks.md), written before any saving was seen.

## 14. Run once

1. At the end of 2B, the code, the settings and this protocol are frozen by the local Git tag `protocole-v1`.
2. The final test needs an explicit option. It writes down the commit number and the data fingerprint, then refuses to run again.
3. **If a code error is found afterwards:** both results, before and after the fix, are published with the explanation. Changing a setting isn't a fix.
4. Until then, no calculation on 2013-2014, not even a descriptive one.
