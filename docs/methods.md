# Published methods used to check the conclusion

**Exploratory, after the verdict.** These tests try to contradict "less than 1%". None of them changes the verdict, which comes from the rule written before the calculation.

**How far the reading went:** only the abstracts and listings of these articles were consulted, not the full texts. The methods are adapted to our case, not reproduced to the letter.

| Reference | Idea borrowed | How we adapted it |
|---|---|---|
| [Goossens et al., 2007](https://ideas.repec.org/a/eee/ejores/v178y2007i2p603-626.html), *Eur. J. of Operational Research* | Purchases with a discount on total quantity: a hard problem, solved by branch and bound | Same family of problem and algorithm as our solver |
| [Mak, Morton and Wood, 1999](https://calhoun.nps.edu/bitstream/10945/38421/1/MakMortonWood.pdf), *Operations Research Letters* | Measure the gap between a decision and the best possible one, on fresh draws | 8 batches of 50 scenarios per year |
| [Birge, 1982](https://doi.org/10.1007/bf01585113), *Mathematical Programming* | Separate the value of using scenarios from the value of perfect information | B minus C, then C minus a decision that knows the scenario |
| [Smith and Winkler, 2006](https://ideas.repec.org/a/inm/ormnsc/v52y2006i3p311-322.html), *Management Science* | Picking the option that looks best sets you up for disappointment | Do prices picked because they're low go back up more than the others? |
| [Canay, Romano and Shaikh, 2017](https://www.econometricsociety.org/doi/10.3982/ECTA13081), *Econometrica* | Sign-change test with a fixed number of groups | Distance to the 1% limit, by country and by year |
| [Molinari, after Manski](https://cae.economics.cornell.edu/05-11.pdf) | Give bounds instead of making assumptions about missing data | Estimated prices set at the lowest or highest of the errors measured |
| [Shorrocks, 2013](https://link.springer.com/doi/10.1007/s10888-011-9214-z), *J. of Economic Inequality* | Split a total between several causes, whatever the order | Average over all orders |
| [Steegen et al., 2016](https://doi.org/10.1177/1745691616658637), *Perspectives on Psychological Science* | Redo the analysis with every reasonable choice | 27 combinations × 2 versions × 3 ways of reading prices |

## Results, central grid, 2009-2012

| Test | Result | What it tells us |
|---|---|---|
| Countries drawn at random: **official "ceiling" against A**, decisions redone for each draw (400 draws). Not the same measure as check 9b | 90% of savings between -0.23 and 2.32%. 75% are below 1% | **Inconclusive** beyond our data |
| Remove one country (39 runs) | From -0.16% (without Rwanda) to 0.91% (without South Africa) | Below 1% every time |
| Remove one year | From 0.52 to 0.87% | Below 1% every time |
| Signs, 26 countries | $2.2M short of the limit; less than 0.1% of random cases go as low. Version (b): 8% | Points towards "below 1%". Tiers are fixed here, which understates the uncertainty |
| Signs, 4 years | 19% of random cases go as low. Version (b): 25% | **Inconclusive**: too few years |
| Estimated prices, errors drawn at random (2,000 draws) | 90% of savings between -0.08 and 1.11% | Below 1% in 92 to 95% of cases |
| Estimated prices, P5-P95 bounds | From -0.11 to 1.27% | **Inconclusive** in the extreme case |
| Estimated prices, extreme bounds | From -3.4 to 3.7% | **Inconclusive** |
| Constants changed, at purchase prices | 26 combinations out of 27 below 1%; version (b): 27 out of 27 | Holds at the prices paid |
| Constants changed, at decision prices | 13 combinations out of 27 below 1%; version (b): 2 out of 27 | **Doesn't hold**: the decision to stop depends on prices changing |
| Disappointment on chosen prices | "Ceiling" +0.3%, A -0.4%; chance does as much or more in 35 and 48% of cases | Explanation **not confirmed** |
| Bias in estimated prices | 2.0% (between 0.8 and 3.6%); gap of 6.6 points (between 1.8 and 14.1) | There's a bias, its size is uncertain |
| Remove a product or a manufacturer, B's saving (0.59%) | Negative without efavirenz, nevirapine, Hetero or Strides | **Unstable** |
| Value of using scenarios (C instead of B), in the model | From -0.02 to +0.06% depending on the year | Next to nothing to gain, even in theory |
| Value of perfect information on volumes, against C, in the model | From 0.66 to 0.94% depending on the year (± 0.08 to 0.12) | Below 1% every year, against C and not against A |
| Gap between C and the best possible decision | On average 0.21 to 0.29% of cost depending on the year; 0.31% at most at 95% | **C is "fragile"**: 0.31% is over the protocol's 0.25% limit. This bound adds sampling uncertainty to the solver gap. In the model, a better calculation of C would only gain about 0.3% more, at most. That says nothing about real volumes and prices |

## What these tests let us say

- **Yes:** "on the deliveries observed from 2009 to 2012, at the prices paid and with these assumed discounts, the saving stayed below 1%".
- **No:** "the saving would be below 1% for other countries, other years or other contracts".
- **Worth adding:** the result depends on prices changing between the decision and the purchase, and on a few countries.

*Code: `robustesse.py` and `methodes.py`. Results: `outputs/phase2b/exploratoire/robustesse_*.csv` and `methode_*.csv`.*
