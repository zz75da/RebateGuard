# Checks against mistakes

Planned on 2026-12-29, before the `protocole-v1` tag and before any saving on real volumes. The aim is to try to prove our own results wrong. A check is never dropped or loosened because it fails. None of them reads 2013-2014. The original French plan is under that same tag.

**Status:** passed, failed, or inconclusive (too few observations to tell).

**What blocks:** if check 2, 3, 4 or 8 fails, everything stops. If another one fails, it's shown next to the result, with its effect in figures. After the tag, only a code error demonstrated by a test gets fixed, with the results before and after.

## A. Before the tag

| No. | Check | Looking for | Expected | Alert | If it fails |
|---|---|---|---|---|---|
| 1a | Lines, value and quantities before and after each match and each split | A join that duplicates or loses rows | Same totals | Any gap | Fix |
| 1b | One dosage, one form and one pack size per product | Prices in different units | A single combination | Any gap | Fix |
| 1c | Scope open to choice without possible duplicates, then without odd prices | A result driven by anomalies | Little effect | More than 1% of a year | Show the effect |
| 2a | Data from N onwards heavily modified | Leak from the future | Same decision | Any difference | **Block** |
| 2b | Same test one by one: prices, eligibility, thresholds, capacities, scenarios | A leak in a single element | Same element | Any difference | **Block** |
| 3a | All scenarios equal to the forecast | B and C calculated differently | Same cost | Gap > solver gap | **Block** |
| 3b | No discount and no binding capacity | Same | Same expected cost | Gap > solver gap | **Block** |
| 3c | Discounts raised, then constraints relaxed | Badly built model | Best cost never higher | Increase > solver gap | **Block** |
| 3d | Synthetic case with a trap near a threshold | C adding nothing where it should | C cheaper than B on fresh draws | Saving ≤ 0 | **Block** |
| 3e | Stable synthetic case | C winning for no reason | C's saving close to zero | More than 0.1% | **Block** |
| 4a | Cost rewritten separately, without the main code | Error in the cost calculation | Same cost | Gap > 0.01% | **Block** |
| 4b | Solver solution recalculated | Broken constraint, wrong reported cost | Constraints met, same cost | Gap > 0.01% | **Block** |
| 5 | At least 6 errors planted one by one | Tests that are too weak | Every error makes a test fail | An error goes unnoticed | Add the test |
| 6a | Bias and error: total, product, country. P10-P90 coverage: total and product | Wrong forecast or scenarios | Low bias, coverage close to 80% | Bias > 10%, coverage outside 70-90% | Show |
| 6b | Dependence between products: history against scenarios | Shared risks underestimated | Similar average correlations | Gap > 0.2 | Show |
| 7a | Known prices hidden then estimated, 2009-2012 | Biased evaluation prices | Low bias | Bias > 2% | Show |
| 7b | Price error of chosen against non-chosen manufacturers | Winner's curse | Similar errors | Gap > 2 points | Show |

**Notes:**
- 5: errors are planted in a temporary copy of the code, never in the project folder. `git diff` then confirms that nothing changed.
- 6a: the scenarios describe volumes per product, all countries together. So coverage by country isn't defined; only the bias and the error are.
- 6: the observations cover four decision years. That's not enough to validate a calibration in detail.

**Results before the tag (data up to 2012, no saving):**

| No. | Result | Status |
|---|---|---|
| 1a | No gap on 12 totals | Passed |
| 1b | A single combination per product | Passed |
| 1c | At most 0.72% of a year: one possible duplicate of $1.12M in 2012 | Passed |
| 2a, 2b | A and B decisions identical, as well as every input to the calculation, from 2009 to 2012 | Passed |
| 3a to 3e | All the known cases come out right | Passed |
| 4a, 4b | Gap below 0.0001% from 2009 to 2012 | Passed |
| 5 | 11 errors out of 11 caught before the tag, then 16 out of 16 after the review, which found 4 that got past the tests on the "ceiling". On the first pass, two weren't caught (duplicated join, wrong pack size): a test was added | Passed after the addition |
| 6a | Total bias of -4 to -41% depending on the year, coverage of 72% | Failed on bias, within the 70-90% zone for coverage |
| 6b | Correlation gap of 0.07 at most | Passed |
| 7a | Weighted bias of +2.05% on 145 hidden prices | **Failed**, narrowly |
| 7b | -2.3% for the cheapest manufacturer, +4.2% for the others, so 6.6 points | **Failed** |

**What 7 means:** a manufacturer that looks cheapest is really a bit less cheap than expected. So a strategy that hunts for low prices can look better than it is. The share of cost evaluated with an estimated price and the ± 5% sensitivity should be read with that in mind.

**2a, 2b:** for C and D, the solver gets exactly the same inputs in both cases. The decision wasn't recalculated, for lack of time, since it depends only on those inputs.

## B. After the tag, with the 2009-2012 savings

| No. | Check | Looking for | Expected | Alert | If it fails |
|---|---|---|---|---|---|
| 8a | Perfect decision against A, B, C, D and the historical benchmark | Error in the optimisation or evaluation | The perfect one is never more expensive | More expensive beyond the solver gap | **Block** |
| 8b | Sum of savings by product (base price) and by manufacturer (discount) | Wrong breakdown | Equal to the total saving | Gap > 0.01% of cost | **Block** |
| 9a | Remove a country, a manufacturer, each of the 10 biggest products | A result that hangs on a single case | Stable sign | Sign flips or half the saving is lost | Show |
| 9b | Resample countries, 2,000 draws, 90% interval | A result that depends on a few countries | Interval all on one side of zero | Interval contains zero | Show |
| 10 | Too good to be true | Hidden error | Nothing triggered | Saving > 5%, saving > maximum discount, C winning everywhere, or more than half the saving coming from one product, one manufacturer or estimated prices | Look into it by hand |
| 11 | Count of every comparison | Cherry-picking | All published | One missing | Add it |

**Notes:**
- 8a: the comparison uses the same evaluation prices and the same tiers. Once carried out at the real volume, a strategy can go over 70% or over its capacity (§ 3 of the protocol). For this check only, the perfect decision then gets the same leeway. The historical benchmark respects none of these constraints and can use a manufacturer that isn't eligible: it's there for information and doesn't block.
- 9a: for a country or a product, the chosen shares are kept; volumes, totals and thresholds are recalculated without it. For a manufacturer, the decisions are redone without it, because its volumes have to go somewhere else.
- 9b: decisions fixed, same draws for every strategy, thresholds and tiers recalculated for each draw. A country that's drawn is drawn for all four years. **This interval describes the variation between countries, not between years.** No result will be called "statistically significant".
- 11: only the main measure decides the verdict.

**Results after the tag (exploratory, after the verdict):**

| No. | Result | Status |
|---|---|---|
| 8 | The official "ceiling" isn't a maximum: A goes over its capacities in 2010, and B does better than it in 2009 and 2012 | **Failed** |
| 8, same rules | With the same prices, volumes and constraints, the "ceiling" never costs more than A | Passed |
| 8a | The perfect decision is never more expensive than A, B, C or D (16 cases) | Passed |
| 8b | Sum equal to the total, nothing left over | Passed |
| 9a, C against A | Sign flips without efavirenz (-0.28%), nevirapine (-0.14%) or Strides (-0.84%). None of the 39 countries flips the sign, but without Nigeria, Rwanda or Côte d'Ivoire, more than half the saving goes | **Failed** |
| 9a, B against A | Sign flips without efavirenz (-0.07%), nevirapine (-0.10%), Hetero (-0.07%) or Strides (-0.60%) | **Failed** |
| 9b, **C against A**, decisions fixed (2,000 draws). Not the same measure as the "ceiling" test, which gives -0.23 to 2.32% ([methods](methods.md)) | Median 0.37%, 90% of draws between -0.23 and 2.12% | **Inconclusive** |
| 9b, C against B | 90% of draws between -0.19 and 0.46% | **Inconclusive** |
| 10 | One trigger: $3.82M of discounts with a single manufacturer, Cipla. Looked into in the [explanations](explanations.md): no error found, but it does depend on estimated prices | Triggered, explained |
| 11 | Every comparison calculated is in the result files, including the unfavourable ones. The verdict uses just one | Passed |

**Where we departed from the plan:** a failure on 8 was supposed to block. By then the 1% criterion had already ended the project. The same-rules comparison was then requested and checked before going on, for description only.

## C. Independent review

A sub-agent that didn't write the code gets the protocol, the code and the data up to 2012, without our conclusions. Its job is to find mistakes. Its criticisms are reported as they are, with an answer to each one.

## D. What the GitHub tests don't run

Measured on 2026-12-29. No file is left out to make the number look better.

**How much of the code the GitHub tests run: 42%.** For the nine modules the demo loads, it's 75%. What they miss:

| Not run by the GitHub tests | Tested on my PC? |
|---|---|
| The simulator's maths (`simulateur.calculer`, `neuf_cas`, `remise_nulle`, `prix_equilibre`) | Yes, against Excel. The demo also runs it on GitHub, but only prints the result |
| The Power BI figures (`powerbi.demo`, `_assembler`) | Yes, against the real engine |
| Writing the workbook and the slides (`classeur.construire`, `slides.construire`) | The finished files are tested, not the code that writes them |
| The study's other side results (`etude.sensibilites`, `robustesse`, `methodes`, and most of `exploratoire`) | **No automated test** |
| The one-off final test (`test_final.executer`) | Never run, on purpose |

**Added on 2026-12-29, on made-up data, and run on GitHub too:**

- **Fair comparison:** the four effects add up to the gain, and the simple rule never beats the "ceiling" at equal prices, volumes and limits.
- **Hidden prices:** triple a real price, and the estimate for that maker doesn't move. The check isn't looking at the answer.
- **Removals:** taking out a country or a product gives the same gain as deleting its lines. Taking out a maker leaves no trace of it in the new decision.

I planted 12 errors in the code these three tests cover, in a copy, and all 12 were caught.

The official 0.63% doesn't rest on the untested functions: its calculation is tested, and the reviewer got the same figure with separate code.

**Pillow exception, how it was checked on 2026-12-29:** `ImageMath` is mentioned nowhere in the project's code or in any installed package other than Pillow itself, and it isn't loaded after importing every module of the project (except the locked final test), python-pptx and matplotlib.
