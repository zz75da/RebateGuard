# The project, explained to a purchasing director

**The short version.** Some suppliers give a discount once you've bought enough in a year. I wanted to know if software would split those purchases better than a simple rule. With the discounts I assumed, a calculation that knows the real quantities in advance saves only 0.63%, or about 0.9 million dollars a year. I'd set the limit at 1% before starting, so I didn't run the final test.

## The question

Every year, a buyer splits volumes between several manufacturers. Some of them give a discount above a yearly amount. Do you need to invest in a tool, or will a simple rule do?

## What's real and what's assumed

- **Real:** deliveries of HIV medicines to countries receiving aid, with quantities, prices and manufacturers. 2006 to 2008 is the history. The comparison covers 2009 to 2012. There's data for 2013 and 2014 too, but it was set aside for the final test and never used for the analysis.
- **Assumed: the discounts.** The data has no contracts in it. I imagined discounts of 2, 3 or 5%, earned when the year's purchases reach 1 time, 1.2 times or 1.5 times last year's. A 50% jump is a lot, but these purchases were growing fast: about one case in four did that well or better between 2008 and 2012.
- **Also assumed: how much each manufacturer can deliver.** I capped it at 1.6 times last year's sales. Nobody declared that figure.

## What I compared

- **The simple rule:** for each product, plan most of the volume with the manufacturer that's cheapest after discount, and the rest with the next one. No manufacturer gets more than 70% of the plan: that limit is my assumption. I also assumed the same discount rates for everyone, so the cheapest after discount is simply the lowest price. If real demand is more than everyone can deliver, the extra stays with its manufacturer, with no penalty.
- **The well-informed calculation:** it knows the year's real quantities in advance, but not the year's prices. It looks for the best balance between low prices and discounts. No tool on the market can do that. It's a benchmark.

## What came out

| Comparison | Saving |
|---|---|
| **Official result** | **0.63%**, or 3.75 million out of the 593.6 million the simple rule costs over four years |
| The simple rule has to respect the same delivery limits as the calculation | 0.46% |
| The calculation may go over the limits, like the simple rule does | 0.75% |

**Most of that saving comes from doing the maths, not from knowing the quantities.** A calculation that only has last year's figures already gets to 0.59%. But that gain is fragile: take out just one of certain products or manufacturers and it's gone.

All three results in the table are below 1%. The decision to stop rests on the first line alone. The other two were worked out afterwards and don't change it.

**Why 1%?** It was a judgement call, not a calculation. Below that, I reckoned the saving would get lost in the uncertainty on prices. With the real cost of a tool in hand, your limit could be different.

**The saving isn't steady either:** 1.3% in 2009, 1.0% in 2010, 0.1% in 2011 and 0.6% in 2012.

## The biggest caveat

**The uncertainty on prices is as big as the saving.** When a manufacturer sold nothing in a given year, its price is an estimate. That's about 7% of the purchases the calculation allocates, with errors of several percent. When I simulate those errors, the saving mostly lands between 0 and 1.1%.

## Why so little?

**The calculation finds savings on paper, then prices move.** With the same rules on both sides, here's what happens over four years, in millions of dollars:

| Step | Amount |
|---|---|
| Advantage of the calculation, at the prices known on decision day | 9.1 (about 1.4%) |
| Lost because prices changed between the decision and the purchase | -4.7 |
| **Saving actually made** | **4.4 (0.75%)** |

That 1.4% is above the limit, but nobody pocketed it: it only exists at prices that didn't last.

**How can a calculation beat a rule that already picks the cheapest after discount?** The rule goes product by product. Once the cheapest manufacturer is full, the next products fall back on a more expensive one. The calculation looks at all the products together, and groups enough purchases to trigger more discounts.

**An example.** In 2011, the calculation aims for about 77 million with one manufacturer, just enough for the best discount. Prices then drop by about 2.4%, and the purchases are only worth about 75 million. The discount falls from 5% to 3% on the whole year. The bill still goes down a little, by 0.3 million [amounts removed before publication]. But had the threshold been reached, it would have gone down by another 1.5 million.

## What I'd suggest to a buyer

**Keep the simple rule, and look separately at contracts close to a threshold.** Fancier methods, which simulate many levels of demand, did no better than a simple calculation on this data and with these discounts.

1. **Start by working out what a tool could save on your own contracts.** You'll need your thresholds, rates and volumes.
2. **Find the contracts where you'll end up near a threshold.** Check what a price drop would do to the discount. My example isn't enough to recommend a specific safety margin.
3. **Don't lock in prices.** For the same product and manufacturer, the price went down 86% of the time from one year to the next, by 4.5% in the middle case (2009 to 2012). With a fixed price, you'd mostly have ended up paying above the market. Go for a **price review clause** instead, and **ask for prices again just before committing volumes**.
4. **Talk about thresholds in units rather than in dollars.** A price drop would no longer cost you a discount tier. It's an idea, I haven't tested it.

## What this result doesn't say

- **It doesn't say optimisation tools are useless.** Discounts about 1.3 to 1.4 times larger would have been enough to reach 1%. So the conclusion depends a lot on the discounts I assumed.
- **The well-informed calculation isn't the best possible decision.** It doesn't know the year's prices. A less informed one even beat it in 2009 and 2012.
- **It doesn't apply to every kind of purchase.** These are generic medicines, with few manufacturers and fast-growing volumes.
- **We see deliveries, not orders.** Some purchases may have been decided the year before and counted in the wrong year.
