# Independent review

**Also taken out:** one manufacturer's name, marked "[name removed before publication]".

**Also taken out:** four 2009 threshold figures for two manufacturers. Each gap says "[threshold removed before publication]".

**Exploratory, after the verdict.** A sub-agent (another AI) that hadn't written the code was given the protocol, the code and the data up to 2012. Its full report is below, translated from French. It isn't word for word: I changed the heading levels, removed a personal folder name from one path, and took out six average prices of one product. Each gap says "[price removed before publication]". One of the six also showed up rounded earlier in the report, so there are seven gaps. Nothing else changed.

**Caveat:** it was supposed to know nothing of our conclusions, but the context it was launched with included some of the project's messages. So this wasn't a blind review.

## Our answers, one by one

| No. | How serious, in its view | Answer | What we did |
|---|---|---|---|
| 1 | Blocking for the interpretation | **Accepted.** The "ceiling" isn't a maximum: B beats it in 2009 and 2012. Stopping follows the written rule, but that figure doesn't show that no strategy would reach 1%. | Wording fixed everywhere; verdict unchanged |
| 2 | Major | **Accepted.** At decision prices, the reading goes above 1% when the "ceiling" gets the same leeway as A. Its version (b) only raises capacity in its first line; ours also raises the maximum share, hence 0.75% instead of 0.67%. | The readings are shown together |
| 3 | Major | **Accepted.** We'd missed something § 5 of the protocol asks for. | Value at decision prices (0.98%) and share of estimated prices added to the exploratory analyses |
| 4 | Major | **Partly accepted.** Correcting the average bias does raise the "ceiling" saving. But estimated prices also work in its favour in 2009: see the explanations. | Effects worked out both ways |
| 5 | Major | **Accepted.** Same explanation as ours for 2011. | Included in the explanations |
| 6 | Major | **Accepted.** | Variants (a) and (b) |
| 7 | Major | **Accepted, a real gap in our tests.** Four errors in the "ceiling" calculation went unnoticed. | Test added; those errors are now caught |
| 8 | Major | **Accepted.** That's how the protocol defines C and D. Effect on their savings: unexplained. | Limitation shown, nothing retuned |
| 9 | Major | **Accepted.** The protocol mentions the medians and says the cap hardly changed anything. It didn't give the gap between real and planned volumes. | Shown next to the C and D results |
| 10 | Major | **Accepted.** Confirmed by our own test on 36 combinations of constants. | Shown |
| 11 | Major | **Accepted.** | Explained year by year |
| 12 | Minor | **Accepted.** | Both percentages are given |
| 13 | Minor | **Accepted.** The protocol wanted it that way. | Flagged |
| 14 | Minor | **Accepted.** An approximation, effect not measured. | Flagged |
| 15 | Minor | **Accepted.** The filters weren't written down. | Written in the explanations |
| 16 | Minor | **Accepted.** The "ceiling" has since been recalculated by us and by the reviewer; C and D haven't. | Flagged |
| 17 | Minor | **No change.** Two different pack types stay separate. | None |
| 18 | Minor | **Accepted.** In line with the protocol, effect not measured. | Flagged |

## The reviewer's report

**A caveat on my independence.** My launch context contained a copy of the user's messages to the coordinator. So before starting I had seen: 0.63%, $593.6M, $21.4M, the 2.05% bias, the 6.6-point gap and check 8 failing. All my figures come from my own runs, but I wasn't blind to the conclusions.

**Conditions**
- `docs/parametres.json` is missing from the copy. I used the protocol's values: last year, spread 2, cap, 50 scenarios, seed 0.
- The project code wasn't modified. My scripts are in `<temporary folder>/relecture/rev/` (s1 to s5, s3b, mut.py).
- C and D weren't run on real data.

**In short**
- The "ceiling 1" calculation follows the protocol and I get the same: A $593.566M, "ceiling" $589.817M, saving $3.749M, or 0.632%.
- Its definition is poor: it isn't a maximum. Whether it falls below 1% depends on the price table and on how overruns are handled.

### Criticisms, from most to least serious

**1. BLOCKING for the interpretation: "ceiling 1" doesn't bound anything, and B beats it two years out of four.**
- Where: `etude.py` 83-103, protocol § 9 and § 13.
- Finding: the "ceiling" picks its shares at decision prices, then is judged at evaluation prices. It's optimal for a different cost from the one being measured.
- Evidence (calculated, central grid, $M):

| Year | A | B | "Ceiling" 1 |
|---|---|---|---|
| 2009 | 79.87 | **78.24** | 78.81 |
| 2010 | 128.94 | 129.08 | 127.69 |
| 2011 | 182.58 | 182.46 | 182.41 |
| 2012 | 202.18 | **200.29** | 200.91 |

- B's total saving: 0.59%, against 0.63% for the "ceiling".
- The protocol allows only one exception, going over capacity. The price gap is a second cause, not announced.
- Effect: "ceiling < 1%" doesn't demonstrate that no strategy would reach 1%. Stopping still follows the written rule, but the logic behind it is weak.

**2. MAJOR: the result lands on one side of the limit or the other depending on legitimate reading choices.**
- Where: `etude.py` 97-103.
- Evidence (calculated, 2009-2012 total, central grid):

| Reading | Saving |
|---|---|
| Official | 0.632% |
| (a) A carried out with the "ceiling" capacities, evaluation prices | 0.442% |
| (b) "Ceiling" allowed A's overruns (capacity and share), evaluation prices | 0.674% |
| Official, but everything at decision prices | 0.981% |
| (a) at decision prices | 0.941% |
| (b) at decision prices, capacity overrun only | **1.106%** |
| (b) at decision prices, capacity and share | **1.398%** |

- Only the readings at identical prices isolate the value of knowing the volumes. The last one, with identical prices and leeway, is above 1%. It's generous to the "ceiling": the raised maximum share (up to 0.96 in 2010) applies to every product.
- In that reading, the "ceiling" costs no more than A each year: 86.80 / 88.29; 142.37 / 144.43; 186.05 / 188.27; 216.67 / 219.86. That's consistent.
- Direction: the official definition understates the value of volumes compared with a reading at identical prices. That doesn't change the rule fixed in advance.

**3. MAJOR: the "mandatory second reading" at decision prices is missing for the stopping criterion.**
- Where: `etude.py` 98-103, against protocol § 5.
- Finding: `plafonds()` gives neither the result at decision prices nor the share of estimated prices. `mesurer()` does it for A, B, C and D.
- Evidence: reading the code. The missing values are 0.981%, and $34.5M valued with an estimated price for the "ceiling", against $10.8M for A.
- Effect: the reader can't see that, depending on prices, the result nearly doubles its distance to the limit.

**4. MAJOR: the way prices are estimated works against the "ceiling" and the optimisations.**
- Where: `preparation.py` 84-91, 282-284.
- Finding: the "ceiling" moves away from the manufacturers actually chosen, so it's more often judged on estimated prices, which are too high on average.
- Evidence: `prix_caches` gives a weighted bias of +2.05% overall, -2.33% for the "chosen" manufacturers (lowest decision price) and +4.23% for the others. In 2009, it's +7.98%.
- Effect measured, decisions unchanged, multiplying only the estimated prices:

| Factor | 0.90 | 0.95 | 1/1.0423 | 1/1.0205 | 1 | 1.05 |
|---|---|---|---|---|---|---|
| Saving | 0.956% | 0.807% | 0.772% | 0.695% | 0.632% | 0.445% |

- Direction: correcting the bias raises the saving, without reaching 1%, even at -10%.
- Limitation: the bias is measured on observed pairs. Nothing shows it's the same for pairs never observed.

**5. MAJOR: the "ceiling" aims for thresholds to the last dollar, then misses them when prices fall.**
- Where: `etude.py` 95, `preparation.py` 72-81.
- Finding: prices fall every year, but the decision keeps the last known price with no trend. For A, the ratio of evaluation price to decision price is 0.879, 0.850, 0.960 and 0.883.
- Evidence: planned total divided by target threshold is exactly 1.000 for one manufacturer in 2009 and another in 2011 ([name removed before publication]). Both miss the tier they aimed for. In 2012, two manufacturers miss it too.
- Probably the same cause for the negative "ceilings" of 2011 (low grid -$1.52M, high grid -$2.87M): the discount there is smaller than A's, by 0.74 and $2.10M. At decision prices, both cases are positive (+1.08 and +$3.15M).
- Instability: aiming for thresholds with a 2, 5 or 10% margin gives 0.638, 0.913 and 0.513%. It doesn't move steadily, so the result depends on whether a few thresholds are crossed.

**6. MAJOR: A's overruns are free.**
- Where: `modele.py` 358-361, `evaluation.py` 10-18, protocol § 3.
- Evidence: in 2010, $21.41M stay with their manufacturer beyond capacity, with no penalty. The maximum share achieved goes up to 0.96. The 2010 "ceiling" respects capacities raised by 20%. With that same increase, A has $2.49M left unplaced and costs $127.80M instead of 128.94.
- Direction: so giving A the "ceiling" capacities lowers the saving (0.442%). Letting the "ceiling" have A's overruns raises it (0.674%).

**7. MAJOR: the blocking check on the "ceiling" doesn't exist, and the tests don't protect it.**
- Where: `phase2b.py` 29-31 and 50-58, `etude.py` 170-190, `tests/test_etude.py` 38-41.
- Finding: the `plafond` command gives the stopping figure without running check 8. Check 8a builds a different "perfect decision" and never checks "ceilings" 1 and 2.
- `test_plafond_un_utilise_les_prix_de_decision_et_les_vrais_volumes` doesn't test what its name says. It only checks that "ceilings" 1 and 2 are there, and the solver gap.
- Evidence: I planted 4 errors in a copy of `etude.py`. `test_etude.py` passes each time (7 out of 7):
- "ceiling 1" decided at evaluation prices;
- "ceiling" decided with planned volumes;
- "ceiling" capacities multiplied by 100;
- wrong % saving formula, multiplied by 3.
- `outils/mutations.py` has no error in `etude.py` or `evaluation.py`.
- Effect: none on the current figure, which I recalculated separately. But check 5 gives more reassurance than it should.

**8. MAJOR: C and D optimise a different cost from the one they're judged on.**
- Where: `modele.py` 109-110 (capacity met on average only), 68-72; `etude.py` 66.
- Finding: in the scenarios, the excess is neither moved nor blocked. In the evaluation, it is. The "expected saving" and the "worst cases" ignore that rule too.
- Evidence, with A's shares over 500 fresh scenarios: capacity is exceeded in 66, 47, 78 and 78% of cases (2009 to 2012). Average cost changes little: 74.37 / 74.34; 76.57 / 76.82; 128.90 / 128.67; $179.20M / $181.02M.
- Effect: a distorted promise, by up to 1% in 2012 for A. For C and D, a disadvantage is a **suspicion**, not calculated.

**9. MAJOR: the scenarios don't describe total volumes well.**
- Where: `preparation.py` 189-197, protocol § 7.
- Evidence (500 draws, at decision prices):

| Year | Median / forecast | Actual / forecast |
|---|---|---|
| 2009 | 0.95 | 1.04 |
| 2010 | 0.76 | **1.69** |
| 2011 | 0.91 | 1.42 |
| 2012 | 0.89 | 1.06 |

- The protocol admits it for 2010 and 2012. It doesn't say that its fix failed to solve the problem it was meant for, nor that actual volumes in 2010 and 2011 are far above the forecast.
- Likely direction: C and D are pushed to prepare for low volumes (**suspicion**).

**10. MAJOR: the criterion has no margin and depends on chosen constants.**
- Where: protocol § 13, `preparation.py` 10-11.
- Evidence, maximum capacity increase changed, A and "ceiling" decided again:

| Maximum increase | 1.4 | 1.5 | **1.6** | 1.7 | 2.0 | 3.0 |
|---|---|---|---|---|---|---|
| Saving | 0.588% | 0.524% | **0.632%** | 0.340% | 0.564% | 0.332% |

- The "below 1%" conclusion holds for this constant. But a looser constraint sometimes gives a smaller saving, which confirms criticism 1.
- High grid: 1.100%. Low: -0.051%. So the result depends mostly on the assumed discounts.

**11. MAJOR: the no-discount control is negative every year.**
- Evidence: -0.093, -0.157, -0.648 and -$0.266M, or -0.190% in total. At decision prices: +0.124, -0.196, +0.162 and +$1.036M, or +0.169%.
- Reading: prices changing explains the sign in 2009, 2011 and 2012. In 2010, the control is still negative at decision prices; there the cause is capacity, because A goes over its own.
- Under the protocol's wording rule, that -0.19% comes from prices and constraints, not from tiers.

**12. MINOR: diluted denominator.**
- Where: `evaluation.py` 14-16, protocol § 9.
- Finding: the $593.6M is A's net cost for all contracts, including purchases not open to choice ($144.9M before discount). That choice follows the protocol.
- Evidence: the value A really allocates is $466.8M at evaluation prices, before discount. Set against that, the saving is 0.80%. The conclusion doesn't change.

**13. MINOR: A imposes a capacity increase on everyone.**
- Where: `modele.py` 328-334.
- Evidence: in 2009, the 10% increase only comes from rule A. A solution exists without it. In 2010, the "ceiling" needs the 20%, with or without A.
- In line with the protocol; effect not measured.

**14. MINOR: capacity said to be "at constant prices", but partly calculated at current prices.**
- Where: `preparation.py` 184 and 277, `phase2a.py` 62-67, protocol § 3.
- Finding: the reference increase is a ratio of current values, despite the comment on line 62. The real base not open to choice is at N prices. Read only, effect not measured.

**15. MINOR: calibration filter not written down.**
- Evidence: I only get "27 cases; 1.04 / 1.21 / 1.57" by keeping manufacturers with at least $1M in N-1. Without a filter: 30 cases; 0.98 / 1.19 / 1.58. The 68% median share assumes at least two manufacturers delivered; otherwise it's 73%.
- Small effect, but these filters should be written in the protocol.

**16. MINOR: the "independent rewrite" doesn't cover everything.**
- Where: `verification.py`, `test_controles.py` 154-172.
- Finding: it checks the cost of A and B, not the "ceiling", the total savings, or C and D. It also gets the scope (`libre`), the manufacturers and the capacity increase from the main code.

**17. MINOR: identical products kept apart by their label.**
- Where: `donnees.py` 26 and 57.
- Evidence: abacavir, lamivudine, nevirapine and zidovudine in solution exist "with syringe" and without. These variants are worth about $4.8M over 2009-2012. Negligible effect. There's a case for keeping them apart.

**18. MINOR: old manufacturers are always eligible.**
- Where: `preparation.py` 108-117.
- Evidence: eligible pairs whose last price dates from before N-1: 3 out of 31, 7 out of 39, 6 out of 51 and 9 out of 63. Example: Cipla, abacavir 300 mg, 2009 decision at [price removed before publication] based on a 2007 price, with no observation in 2009.
- In line with the protocol. An old, low price can wrongly attract A and the optimisation (**suspicion**).

### Checked and found correct

- **Prices of one product**, recalculated from the CSV: abacavir 300 mg, 2009 decision. Aurobindo [price removed before publication] then [price removed before publication]; Mylan [price removed before publication] then [price removed before publication]; Cipla estimated [price removed before publication] then [price removed before publication].
- **Thresholds**: Aurobindo 2009 at [threshold removed before publication] / [threshold removed before publication] / [threshold removed before publication], which is × 1.0 / 1.2 / 1.5 as expected. The 1% floor applies to Ranbaxy ([threshold removed before publication]).
- **Cost of A in 2009**, rewritten without the project code: $79.873M, identical. For all four years, `verification.py` gives the same cost too (79.873 / 128.937 / 182.579 / 202.177).
- **"Ceiling" 1**, rewritten with a different integer programme: 78.815 / 127.687 / 182.409 / $200.906M, identical in all four years. For 2010, I used the code's 20% increase.
- **"Ceiling" 2** (real prices and volumes): 2.641% with the central grid, positive every year and with every grid.
- **Discount**: applied to the whole total, exact threshold included. As specified.
- **Leaks from the future**: none found. The perturbation test on real data passes for all four years.
- **Contracts**: the code's list matches the protocol every year. 2006 doesn't change any decision price.
- **Protocol figures found again**: 53.6% open to choice in 2009, 50 to 66% over 2008-2012, -0.12% when the line doubles, volumes × 0.73 to × 2.38.
- **Warehouse against direct prices**, for the same product, manufacturer and year: median ratio 1.011 over 156 cases. No major bias.
- **Tests**: 55 passed, 1 disabled (it reads 2013 and later).

### Is the stopping criterion well defined and well calculated?

- **Calculation: yes.** It follows the protocol and was reproduced separately.
- **Definition: no, if it's presented as a maximum.** It's the saving of a decision that knows the volumes but gets the prices wrong, against a rule A that can go over its capacities.
- **Wording that holds up:** "with these assumed discounts and these decision prices, knowing the volumes would have saved 0.63%, below the limit set in advance". Next to it, show 0.98% (decision prices) and 1.40% (identical prices and leeway).

### Not checked

- Savings, stability (0.11%) and solver gaps of C and D on real data.
- Choice of forecast and spread, 72% coverage.
- Checks 9a and 9b, sensitivities (FDA, WHO, same country, 6-month shift): code read, not run on real data.
- `outils/mutations.py`: read, not run.
- `decisions.md` (mentioned but missing from the copy), Git history, the `protocole-v1` tag and the actual order of decisions.
- Accuracy of the external sources (Waning, WHO, FDA page) and of the site-manufacturer matching.
