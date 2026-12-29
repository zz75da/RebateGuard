# What explains the results

**House rule:** an explanation counts as "shown" if a calculation anyone can rerun demonstrates it on our data. If not, it's a "hypothesis" or it's "unexplained". "Shown" is about a calculation, never a general law.

**Verdict, final:** stopping rule reached, 0.63%. The 2013-2014 final test isn't run. Apart from the official "ceiling", everything below is **exploratory, after the verdict**. No analysis here read 2013-2014.

Results are in `outputs/phase2b/` (the `exploratoire/` folder for most of it), not in Git. Amounts are in millions of dollars ($M).

**Who's who:** A is the simple rule. B optimises for the average volume, C over many volume scenarios, D does the same more cautiously. The "ceiling" (*plafond* in the files) knows the real volumes in advance.

## 1. What's unexplained, or only a guess

| Point | What we know | Status |
|---|---|---|
| Why C ends up behind B with the central grid (0.42%, fragile, against 0.59%, which itself changes sign without certain products or manufacturers) | In the model, C had next to nothing to gain over B: -0.02 to +0.06% depending on the year (shown, `methode_information.csv`). The gap we see, $1.0M, is close to the solver's precision. One lead: luck in the real volumes and prices | **Hypothesis** for the sign of the gap |
| Effect on C and D of the capacity overruns their scenarios ignore | Raised by the reviewer | **Unexplained** |
| Why prices fall between the decision and the purchase | We can measure the drop, not its cause: -4.5% a year at the median for the same product and manufacturer, -11.4% when weighted by purchases, 2009-2012 (`evolution_prix.csv`) | **Unexplained** |
| Why taking out Rwanda or Haiti wipes out the saving | We see -0.16% and -0.07% | **Unexplained** |
| Real prices of manufacturers that were never chosen | No observations. Bounds are the best we can do | **Unexplained** |
| Whether discounts like these exist in this market | No contracts in the data | Starting **hypothesis** |

## 2. The official result and its two variants

**What the 0.63% measures:** mostly the effect of optimising instead of using the simple rule. B, an optimisation that knows nothing in advance, already saves 0.59%. Knowing the volumes only adds **0.04 points**.

**That 0.59% isn't stable.** Without efavirenz, nevirapine, Hetero or Strides, it turns negative (from -0.07 to -0.60%). None of the 39 countries, taken out on its own, flips the sign. *Check 9a applied to B: `controle_9a_B.csv`.*

**The idea we started with:** deciding with volume scenarios should do better. It's **not confirmed** on this data and with these discounts: C saves 0.42% (fragile), less than B. That doesn't mean it's wrong in general.

| Comparison, central grid, 2009-2012 | Saving against A | |
|---|---|---|
| **Official** | **0.63%** | $3.75M |
| (a) A respects the same capacities as the "ceiling" | 0.46% | $2.71M |
| (b) The "ceiling" may go over by as much as A | 0.75% | $4.43M |

All three are below 1%. The verdict comes from the first line and doesn't depend on the other two.

**Check:** with the same prices, volumes and constraints, the "ceiling" never costs more than A, in all 16 cases (4 years × 4 grids) and for three versions of the test. *Shown: `exploratoire.py`, function `equite`, file `equite.csv`.*

**Careful with the word "ceiling":** it isn't a maximum. That decision knows the volumes, but not the prices. B, which knows neither, does better in 2009 and 2012. So check 8, as it applied to the "ceiling", is marked **failed**.

### Variant (b) in two steps

| $M | 2009 | 2010 | 2011 | 2012 | Total |
|---|---|---|---|---|---|
| Advantage of the "ceiling", at decision prices | 1.49 | 2.21 | 2.22 | 3.19 | **9.11** |
| Effect of prices changing | -0.43 | -0.11 | -1.78 | -2.35 | **-4.68** |
| **Saving achieved** | 1.06 | 2.10 | 0.44 | 0.84 | **4.43** |
| Advantage at decision prices, in % | 1.69 | 1.53 | 1.18 | 1.45 | **1.42** |
| Saving achieved, in % | 1.32 | 1.63 | 0.24 | 0.41 | **0.75** |

At decision prices, the advantage is 1.42% of A's cost at those same prices (1.5% if you set it against the $593.6M). That's above 1%, **but nobody actually got that saving**: purchases are paid at the year's prices. *Shown: `robustesse.py`, `effet_prix`, `effet_prix_etapes.csv`.*

**Where do the -$4.68M come from?** Purchases (-5.16) and discounts (+0.48).
- **Three products make up 5.1 of the $5.2M lost on purchases:** efavirenz 600 mg (-2.56), lamivudine/tenofovir 300/300 mg (-1.58), lamivudine/nevirapine/zidovudine (-0.98).
- **On the manufacturer side,** the losses are at Aurobindo (-16.9) and Hetero (-4.6), the gains at Mylan (+13.5) and Strides (+2.1). These offset each other, because volume taken from one goes to another.
- **Estimated prices:** they don't cause the loss. They reduce it by $2.07M, $1.65M of that in 2009. They make up 4% of the price-driven moves in purchases (7% for the official "ceiling"), and 96% come from observed prices. So "changing prices eat into the saving" doesn't rest mainly on estimates. With observed prices only, the loss on purchases would be bigger: -$7.23M. *`part_prix_estimes.csv`.* They account for $27.9M out of the $468.5M allocated by "ceiling" (b), so 6%, and 7% for the official one.

### Why A gets cheaper in 2010 when it's held to its capacities

A picks the lowest prices. **It doesn't aim for the tiers.** Holding it to its capacities moves $20.6M of purchases, with hardly any change to the bill before discount ($134.25M against $134.23M). By luck, that move crosses **two** tiers, at Aurobindo (from 3 to 5%) and at Strides (from 2 to 3%). Discounts go up from 5.31 to $6.37M. *Shown: `exploratoire.py`, `ramener` and `facture`.*

## 3. From A to the official "ceiling", central grid

| $M | 2009 | 2010 | 2011 | 2012 | Total |
|---|---|---|---|---|---|
| **Cost of A** | 79.873 | 128.937 | 182.579 | 202.177 | **593.566** |
| Base prices (+ = saving) | -0.285 | 1.974 | 0.319 | 1.433 | 3.440 |
| Discounts | 1.774 | 0.236 | 1.905 | 1.755 | 5.669 |
| Capacities and maximum share | 0.000 | -2.061 | -0.274 | -0.487 | -2.822 |
| Prices changing | -0.431 | 1.101 | -1.779 | -1.429 | -2.538 |
| **Cost of the "ceiling"** | 78.815 | 127.687 | 182.409 | 200.906 | **589.817** |
| Left over | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |

**Limitation:** how much goes to each effect depends on the order of calculation. Averaging over every order (Shorrocks' method) gives: base prices +4.14, discounts +4.98, prices changing -3.56, capacities -1.81, which makes 3.75. The total and the overall signs don't change. *`methodes.py`, `shapley`.*

## 4. What we can explain

### The denominator: $593.6M or $475.7M

| Step | $M |
|---|---|
| Value open to choice, 2009-2012 | 475.77 |
| Two products with no decision: a single manufacturer in 2009 once token prices are excluded (tenofovir, 7.44), no delivery the year before (co-blister, 0.91) | -8.35 |
| Real value of the products that went through a decision | 467.42 |
| Same volumes, split by A | 466.76 |
| Other purchases from manufacturers under contract | +144.89 |
| Discounts obtained by A | -18.08 |
| **Net cost of A** | **593.57** |

The protocol (§ 9) did set this denominator: "the cost covers all contracts, including volumes not open to choice", because the discount applies to the whole total. **Saving: 0.63% of that cost, or 0.80% of just the purchases A allocates** (0.79% of the $475.8M). Neither reaches 1%. *Shown: `exploratoire.py`, `_reperes`, `denominateurs.csv`.*

### The no-discount control, negative every year

With no discount, the "ceiling" just looks for the lowest prices.

| $M | 2009 | 2010 | 2011 | 2012 | Total |
|---|---|---|---|---|---|
| Better prices, same limits | +0.124 | +2.013 | +0.439 | +1.567 | +4.143 |
| Due to capacities | 0.000 | **-2.208** | -0.277 | -0.532 | -3.017 |
| Due to prices changing | **-0.218** | +0.038 | **-0.810** | **-1.302** | -2.292 |
| **Result** | -0.093 | -0.157 | -0.648 | -0.266 | -1.165 |

In 2010 the cause is capacity, which A exceeds and the "ceiling" doesn't. In the other three years, it's mostly prices. *Shown: `equite.csv`.*

### The negative "ceilings" of 2011

The "ceiling" lands **exactly** on some manufacturers' thresholds. Prices then drop by 1.5 to 3.8%, the amount slips below the threshold, and the discount shrinks on the whole year's purchases.

| Four manufacturers, 2011 [names and amounts removed before publication] | Low and high grids | Central grid |
|---|---|---|
| Aimed right at the threshold, tier lost | 4 | 1 |
| Aimed past the threshold, enough margin | 0 | 2 |
| Tier not aimed for | 0 | 1 |

Four tiers lost with the low and high grids, just one with the central grid: that's why only the central one stays positive. The effect of prices on discounts is -$5.14M with the high grid, -1.72 with the low one and -1.52 with the central one. *Shown: `contrats.csv`.*

**Losing a tier doesn't mean a bigger bill:** with the central grid, the one manufacturer that loses its tier [names and amounts removed before publication] still ends up with a bill $0.3M lower than planned, because prices fell. With the tier, it would have been another $1.5M lower.

### Why C beats the "ceiling" with the high grid (1.38% against 1.10%)

C is $1.6M ahead over four years. All of it comes from 2011, when C costs $4.0M less. That year, C is past its tiers with room to spare and doesn't lose any. The "ceiling", set to the last dollar, loses four. Over the other three years together, C does worse than the "ceiling". *Shown: `exploratoire.py`, `_suivi`, `suivi_paliers.csv`.* **Limitation:** it's a single year, so it doesn't show that C is better.

### Where C's extra discounts come from

Check 10 was triggered: $3.82M of extra discounts come from a single manufacturer, Cipla, which is more than C's total saving ($2.48M). We looked into it: C groups enough purchases at Cipla to reach a high tier every year. A only reaches one in 2010. **Caveat:** in 2009 and 2010, 43 and 58% of those allocated purchases are valued with an estimated price. *Worked out from `etude.evaluer`; discounts by manufacturer in `decomposition.csv`.*

### A's $21.4M overrun in 2010

Real demand, at decision prices, reaches $151.7M. The assumed capacity of all manufacturers together is only $136.3M. So nobody could have placed it all. The protocol leaves the excess with the original manufacturer, at no penalty. Nearly all of it is at Mylan [amounts removed before publication]: demand there went far past the capacity we'd assumed, which is based on the year before. A large part of those purchases wasn't open to choice, so A couldn't move them elsewhere. *Shown: `contrats.csv`.* **Limitation:** capacity is our assumption, not data.

### The forecast bias, from -4 to -41%

The forecast is "same as last year". So its bias is simply volume growth, with the sign flipped.

| $M | 2009 | 2010 | 2011 | 2012 |
|---|---|---|---|---|
| Planned | 78.4 | 73.6 | 116.5 | 179.4 |
| Actual | 81.9 | 124.6 | 165.5 | 190.9 |
| **Bias** | **-4%** | **-41%** | **-30%** | **-6%** |
| Countries and products that are new or back | -4.3 | -4.1 | -6.2 | -35.1 |
| Countries and products that stopped | +20.2 | +1.3 | +7.5 | +45.3 |
| Countries and products that carried on | -19.4 | -48.1 | -50.4 | -21.7 |

In 2010 and 2011, the error comes from existing purchases growing. In 2009 and 2012, large errors cancel out: total bias is small, the error per product isn't. *Shown: `biais_prevision.csv`.*

### The 6.6-point gap on estimated prices

**What it is:** we hid 145 known prices, then estimated them the way the code does. For the manufacturer that looked cheapest, the estimate is 2.3% too low. For the others, it's 4.2% too high. That's a gap of 6.6 points.

| Saving in $M, central grid | Protocol | Average bias of 2.05% corrected | 6.6-point gap corrected |
|---|---|---|---|
| "Ceiling" | 3.75 (0.63%) | 4.13 (0.70%) | 4.54 (0.76%) |
| B, unstable sign | 3.50 (0.59%) | 4.10 (0.69%) | 4.67 (0.79%) |
| C, fragile | 2.48 (0.42%) | 3.07 (0.52%) | 3.61 (0.61%) |
| D | 2.18 (0.37%) | 2.44 (0.41%) | 2.61 (0.44%) |

Correcting it pushes the savings up a little, without reaching 1%. **We got this one wrong at first:** we thought the bias flattered the optimisations. The calculation shows the opposite. *Shown: `biais_prix.csv`.* **Limitation:** the error on prices that were never observed may be different.

## 5. Sensitivities: the sign of the savings isn't stable

Total saving against A, central grid, 2009-2012, one change at a time. *Source: `sensibilites.csv`.*

| Change | B | C | D |
|---|---|---|---|
| **None (central case)** | 0.59%, negative without certain products or manufacturers | 0.42% (fragile) | 0.37% (fragile) |
| Direct Drop only | **-0.29%** | **-0.16%** | 0.14% |
| FDA | **-0.15%** | 0.30% (fragile) | 0.08% (fragile) |
| Warehouse purchase 6 months earlier (2009-2011) | 0.24% | 0.54% | **-1.18%** |
| Thresholds in dollars | 0.26% | 0.21% | 0.11% |
| Estimated prices +5% | 0.34% | 0.17% | 0.30% (fragile) |
| Estimated prices -5% | 0.84% | 0.67% | 0.47% (fragile) |
| No capacity limit | 0.70% | 0.67% | 0.71% |
| WHO 15% | 0.50% | 0.38% (fragile) | 0.13% (fragile) |
| WHO 30% | 0.47% | 0.44% | 0.03% (fragile) |
| Same country | 1.02% | not calculated | not calculated |

- **Sign flipped:** for B with Direct Drop only and FDA, for C with Direct Drop only, for D with the purchase shifted by 6 months. So all three savings should be read as **fragile**.
- **"Fragile" in the table:** the precision of the calculation is worse than 0.25% in at least one year. For C in the central case, that's the 95% bound in `methode_solution.csv` (0.31% in 2012). For the others, it's the solver gap.
- **Same country:** the only case above 1%. It comes from 2011 (4.28%), while 2009 loses 3.65%. C and D go over the time limit.
- **Not calculated:** these changes weren't applied to the 0.63% "ceiling". The verdict doesn't change.

## 6. Two analyses for the business side

### How big do discounts need to be for the "ceiling" to reach 1%?

| Central grid multiplied by | 0.5 | **1** | 1.2 | 1.3 | 1.4 | 1.5 | 2 | 3 |
|---|---|---|---|---|---|---|---|---|
| Discounts | 1/1.5/2.5 | **2/3/5** | 2.4/3.6/6 | 2.6/3.9/6.5 | 2.8/4.2/7 | 3/4.5/7.5 | 4/6/10 | 6/9/15 |
| "Ceiling" saving | 0.30% | **0.63%** | 0.87% | 0.98% | 1.10% | 1.21% | 1.80% | 3.12% |

It reaches 1% somewhere between 1.3 and 1.4 times the central grid. **This is a curve, not a new verdict.** 2011 stays below 1% even at × 3 (0.68%). *`exploratoire.py`, `_rentabilite`, `rentabilite.csv`.*

### Is it better to know the volumes or the prices?

| What the decision knows in advance | Saving against A | Against an optimisation that knows nothing (B) |
|---|---|---|
| Nothing (B) | 0.59% ($3.50M), unstable sign | |
| Volumes (official "ceiling") | 0.63% ($3.75M) | +$0.25M |
| Prices | 1.02% ($6.05M) | +$2.55M |
| Volumes and prices | 2.64% ($15.67M) | +$12.17M |

**Nobody knows future prices, so this is potential, not something you can go and get.** Knowing both is worth far more than the two added up, because hitting a tier takes both the volume and the price.

**Share valued with estimated prices:** 6% of purchases for the decision that knows the prices, 8% when it knows the volumes too, against 2% for A. *`part_prix_information.csv`.* *Shown: `_information`, `information.csv`.*

## 7. The constants

| Constant | Where it comes from | Arbitrary? |
|---|---|---|
| Maximum share 70% | Median share of the leading manufacturer, 68%, for products delivered by at least two manufacturers (73% without that filter) | Close to something observed |
| Capacity × 1.6 | Third quartile of the increases, 1.57, over 27 cases where the manufacturer sold more than $1M (1.58 over 30 cases without that filter) | Close to something observed; it measures past demand, not capacity |
| Thresholds 1.0 / 1.2 / 1.5 | Quartiles of the same increases: 1.04 / 1.21 / 1.57 | Close to something observed |
| Discounts 2 / 3 / 5% | Textbook examples from other industries | **Arbitrary** |
| Spread 2 | Coverage of 72%, the closest to 80% out of 1, 1.5 and 2 | Rule written beforehand; the list of three values is **arbitrary** |
| 50 scenarios | With 100, the solver didn't reach its precision. Gap between seeds: 0.11% at most | A compromise on run time |
| 1% limit | Practical usefulness, no tool cost behind it | **Arbitrary**, set before the calculation |

Across 36 combinations of maximum share, capacity and thresholds, the saving goes from -0.07 to 1.00%. 35 of them are below 1%. *`robustesse_constantes.csv`.*

## 8. Three decisions you can redo by hand

**SIMULATED, on made-up data.** Two invented makers (North, South), two invented products (A, B) and invented prices, all from the [20 demo lines](../demo/extract/README.md). These aren't cases from the study: I picked the splits myself, to show how chasing a tier can win, lose or change nothing.

**The maths:** purchases from a maker = other purchases + packs × price. The rate depends on the threshold reached. Cost = purchases × (1 - rate). Amounts are in dollars.

**What doesn't change:**

- 900 packs of A and 300 packs of B to buy in 2011, from North or South.
- Prices paid: A costs 9 at North and 7.50 at South. B costs 22 at both.
- South also sells $300.50 of other goods. North sells nothing else.

| Maker | 2% from | 3% from | 5% from |
|---|---|---|---|
| North | 4,000 | 4,800 | 6,000 |
| South | 5,600 | 6,720 | 8,400 |

### Chasing the tier wins $48.17

Only product B moves. North keeps 300 packs of A, South 600.

| Maker | B, simple split | Purchases | Rate | Cost | B, tier split | Purchases | Rate | Cost |
|---|---|---|---|---|---|---|---|---|
| North | 150 | 6,000.00 | 5% | 5,700.00 | 136 | 5,692.00 | 3% | 5,521.24 |
| South | 150 | 8,100.50 | 3% | 7,857.49 | 164 | 8,408.50 | 5% | 7,988.08 |
| **Total** | | | | **13,557.49** | | | | **13,509.32** |

**Why:** there isn't enough volume for both makers to reach 5%. South is the bigger contract, so its top tier is worth more than North's.

### Chasing the tier loses $208.91

Only product A moves. North keeps 136 packs of B, South 164. The plan used 2010 prices: A at 10 and 8, B at 20.

| Maker | A, simple split | Purchases | Rate | Cost | A, tier split | Purchases | Rate | Cost |
|---|---|---|---|---|---|---|---|---|
| North | 300 | 5,692.00 | 3% | 5,521.24 | 328 | 5,944.00 | **3%** | 5,765.68 |
| South | 600 | 8,408.50 | 5% | 7,988.08 | 572 | 8,198.50 | 3% | 7,952.55 |
| **Total** | | | | **13,509.32** | | | | **13,718.23** |

**Why:** at 2010 prices, 328 packs put North at exactly 6,000, and the plan promised a $65.68 saving. Then A got cheaper. North ends at 5,944, just under its top tier, and South has lost the packs that took it over 8,400.

### Nearly a draw: $2.64

Only product B moves again. North keeps 300 packs of A, South 600.

| Maker | B, simple split | Purchases | Rate | Cost | B, tier split | Purchases | Rate | Cost |
|---|---|---|---|---|---|---|---|---|
| North | 136 | 5,692.00 | 3% | 5,521.24 | 130 | 5,560.00 | 3% | 5,393.20 |
| South | 164 | 8,408.50 | 5% | 7,988.08 | 170 | 8,540.50 | 5% | 8,113.48 |
| **Total** | | | | **13,509.32** | | | | **13,506.68** |

**Why:** same price at both makers and same tiers either way. Moving packs barely changes the bill.
