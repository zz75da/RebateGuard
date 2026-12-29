# Data and code quality

What could go wrong, how I tested it, and what the tests said, failures first. The headings are inspired by ISO/IEC 25012, a standard list of data quality characteristics. I only covered the ones that matter here, and nobody has audited this.

All figures cover data up to 2012. The full list of checks, with the limits set in advance, is in [checks.md](checks.md).

## What failed

| Requirement | Risk | Test | Evidence | Status |
|---|---|---|---|---|
| **Accuracy:** estimated prices are right on average | Savings look bigger or smaller than they are | Hide 145 known prices, estimate them, compare | 2.05% too high on average. My limit was 2%. | **Failed**, narrowly |
| **Accuracy:** the same error for every manufacturer | The "cheapest" one is just the one I underestimated | Same test, cheapest manufacturer against the others | 2.3% too low for the cheapest, 4.2% too high for the rest: 6.6 points apart. My limit was 2. | **Failed** |
| **Accuracy:** the volume forecast isn't biased | Aiming for tiers you'll never reach, or missing easy ones | Forecast against real purchases, 2009 to 2012 | Too low every year, by 4 to 41%. My limit was 10%. | **Failed** |
| **Credibility:** the best case really is the best | Calling something a ceiling when it isn't one | Compare it with the other strategies | The simple optimiser beats it in 2009 and 2012. It works as a benchmark, not as a maximum. | **Failed** |
| **Credibility:** the gain doesn't hang on one product or supplier | One lucky contract makes the whole result | Take them out one at a time | The optimiser's 0.59% saving turns into a loss without efavirenz, nevirapine, Hetero or Strides. | **Failed** |
| **Security:** no known holes in the packages | Someone exploits an old bug | pip-audit, 2026-12-29 | One, in Pillow 13.0.0 ([CVE-2026-137940](https://osv.dev/vulnerability/GHSA-rr9w-vmjp-9cg9)), with no fix out yet | **Failed**, exception until 31 January 2027 (see below) |

**What I did about it:** I didn't change a limit or drop a check, apart from the Pillow exception. The price errors are why estimated prices are shown as a range. The rest is why I say the gain is shaky, and why I don't recommend buying a tool.

## What I can't tell

| Requirement | Risk | Test | Evidence | Status |
|---|---|---|---|---|
| **Credibility:** the more careful optimiser (C) beats the simple rule | Reading noise as a gain | Redraw the countries 2,000 times | 90% of the draws fall between -0.23% and 2.12%. Zero is in there. | **Inconclusive** |
| **Completeness:** order dates are filled in | Wrong lead times | Count them, direct deliveries only | 271 of 2,768 have no usable order date. I left them empty and didn't guess. | **Known gap** |
| **Completeness:** freight costs are filled in | Undercounting the real cost | Count them | 2,356 of 6,514 lines have text instead of an amount. Freight isn't in any saving. | **Known gap** |

## What passed

| Requirement | Risk | Test | Evidence | Status |
|---|---|---|---|---|
| **Accuracy:** the discount is worked out properly | Wrong tier, wrong saving | 23 answers worked out by hand on [20 made-up lines](../demo/extract/README.md) | All 23 match | Passed |
| **Accuracy:** the tier rules hold for any contract | A bug that only shows up on odd amounts | [Property tests](../tests/test_proprietes.py), 500 random contracts for each rule | Multiply prices and thresholds, and the cost follows. Raise the rates, and the cost never goes up. | Passed |
| **Accuracy:** the cost calculation is right | One bug, repeated everywhere | Cost rewritten separately, without the main code | Less than 0.0001% apart | Passed |
| **Consistency:** no line lost or counted twice | Wrong totals after a join | Totals before and after each step | 6,514 lines and $940.6M on both sides | Passed |
| **Consistency:** one unit per product | Comparing bottles of 30 with bottles of 60 | Count the pack sizes of each product | One each | Passed |
| **Currentness:** no peeking at the future | Results too good to be true | Change everything after the decision date | Same decisions | Passed |
| **Traceability:** every figure says where it comes from | A simulated number passed off as a real one | Work out each label again, and plant a wrong one | Labels match, and the wrong one is caught | Passed |
| **Confidentiality:** no real line in the demo | Leaking data | Compare the demo with the real file | No country, maker or product in common | Passed |
| **Confidentiality:** a country only sees its own purchases | Showing one country's amounts to another | Open the Power BI model as a country user | Only its own lines | Passed |
| **The tests themselves** | Tests that never fail | Plant 16 errors in a copy of the code | 16 out of 16 caught | Passed |

## What runs where

- **On GitHub, once it's published:** code style, the demo, the demo tests with their coverage, the package check and a search for passwords and keys. It's all in [checks.yml](../.github/workflows/checks.yml). I've run these commands on my PC, but the workflow itself has never run on GitHub.
- **On my PC only:** anything that needs Excel, Power BI or the real data.

**The Pillow exception (29 December 2026).** The package check ignores that one advisory and still fails on any other. The hole only opens when a program runs `ImageMath` on a booby-trapped image. The project never uses it: there's no trace of it in the code, in python-pptx or in matplotlib, and it isn't loaded when every module of the project is. **Review by 31 January 2027.** The exception goes as soon as a fixed version is out.

**Coverage on GitHub: 37% of the code, 74% for the modules the demo loads.** The fair comparison, the hidden-price check and the robustness tests have **no automated test at all**, not even on my PC. The [full list](checks.md#d-what-the-github-tests-dont-run) says what's missing and where it's checked.
