# Twenty lines you can check by hand

Everything here is made up. I wrote 20 deliveries small enough to work out with a calculator, then checked that the code finds the same answers. They go through the same loading code as the real file.

- [deliveries.csv](deliveries.csv): the 20 lines, in the 33-column format of the original file.
- [expected.csv](expected.csv): the 23 answers I worked out by hand, with the arithmetic.
- [fournisseurs.csv](fournisseurs.csv) and [sites.csv](sites.csv): made-up supplier and factory matching tables.

To compare them: `python -m rebateguard.demo`, part 3.

## The lines

| Line | Delivered | Route | Product | Maker | Packs | Price ($) | Value ($) | What's odd about it |
|---|---|---|---|---|---|---|---|---|
| 1 | 15-Feb-10 | Direct Drop | A | North | 100 | 10 | 1,000 |  |
| 2 | 20-Apr-10 | From RDC | A | North | 50 | 10 | 500 |  |
| 3 | 9-Sep-10 | Direct Drop | A | North | 50 | 10 | 500 |  |
| 4 | 3-Mar-10 | Direct Drop | A | South | 100 | 8 | 800 |  |
| 5 | 12-Oct-10 | From RDC | A | South | 100 | 8 | 800 |  |
| 6 | 18-May-10 | Direct Drop | B | North | 100 | 20 | 2,000 |  |
| 7 | 22-Jun-10 | Direct Drop | B | South | 100 | 20 | 2,000 |  |
| 8 | 8-Jul-10 | Direct Drop | C | South | 50 | 40 | 2,000 | Not bought again in 2011 |
| 9 | 10-Feb-11 | Direct Drop | A | North | 200 | 9 | 1,800 |  |
| 10 | 14-Apr-11 | From RDC | A | North | 100 | 9 | 900 | Freight is text, not a number |
| 11 | 21-Mar-11 | Direct Drop | A | South | 200 | 7.5 | 1,500 |  |
| 12 | 21-Mar-11 | Direct Drop | A | South | 200 | 7.5 | 1,500 | Same as the line above: possible duplicate |
| 13 | 16-Aug-11 | Direct Drop | A | South | 200 | 7.5 | 1,500 |  |
| 14 | 5-May-11 | Direct Drop | B | North | 100 | 22 | 2,200 | Order date is missing |
| 15 | 19-Sep-11 | From RDC | B | North | 50 | 22 | 1,100 |  |
| 16 | 7-Jun-11 | Direct Drop | B | South | 100 | 22 | 2,200 | Ordered after it was delivered |
| 17 | 25-Oct-11 | Direct Drop | B | South | 50 | 22 | 1,100 |  |
| 18 | 30-Nov-11 | Direct Drop | D | South | 10 | 30 | 300 | First bought in 2011 |
| 19 | 6-Dec-11 | Direct Drop | A | South | 50 | 0.01 | 0.5 | Token price: probably a donation |
| 20 | 1-Mar-13 | Direct Drop | A | North | 100 | 9 | 900 | Closed year: must be dropped |

## What to look at

- **Purchases go up by $4,500.50.** Volume adds $7,600. Lower prices, a cheaper mix and a stopped product take most of the rest back.
- **North lands exactly on its top threshold** ($6,000) and gets 5%.
- **South misses its top threshold by $299.50** and gets 3% instead of 5%. This is the kind of contract I'd check by hand before year end.
- **Odd lines are flagged, never deleted.** Only line 20 goes, because 2013 is closed.

The thresholds are 1, 1.2 and 1.5 times the previous year's purchases, with discounts of 2, 3 and 5%. Those are the study's assumptions, not real contracts.
