# External data

**Decided on 2026-12-29:** FDA as a sensitivity, WHO as what-if scenarios, PEPFAR budgets dropped. The FDA page and its 2009 archive were then downloaded to `data/external/` (not in Git). **For WHO 2009, only a summary was read**, not the original document.

This review was done on 2026-12-29, from web pages only.

## One rule for all of it

Every external variable carries a `date_disponibilite` (availability date), separate from the date of the fact it describes. A decision for year N only uses what had been published by 31 December N-1. A line without an availability date is rejected, and an automatic test checks it.

## Summary

| Source | Recommendation | Use | Main reason |
|---|---|---|---|
| a. FDA PEPFAR approvals | **Keep** | Sensitivity test on supplier eligibility | Precise dates, matches well, free to reuse |
| b. WHO recommendations 2009 and 2013 | **Keep** | Substitution scenarios set out in the protocol | Two dates and a few rules to type in by hand |
| c. PEPFAR budgets (amfAR) | **Drop** | None | No known publication date, so a risk of using the future |

## a. FDA PEPFAR approvals

| Criterion | What I found |
|---|---|
| Link | [PEPFAR database](https://www.accessdata.fda.gov/scripts/cder/daf/index.cfm?event=pepfar.page), [guide](https://www.fda.gov/international-programs/presidents-emergency-plan-aids-relief-pepfar/quick-reference-guide-pepfar-database), [list archived in May 2009](https://webarchive.library.unt.edu/eot2008/20090511173005mp_/http:/www.fda.gov/oia/pepfar.htm) |
| Licence | Content on www.fda.gov isn't protected by copyright unless stated otherwise ([policy](https://www.fda.gov/about-fda/about-website/website-policies)). I saw no terms specific to the database. |
| Period | From 3 December 2004 to 2025. The 2009 archive has 91 lines, up to 7 May 2009. |
| Level of detail | One application: company, manufacturer, site, active ingredient, dosage, form, packaging (free text), status history |
| Join key | Manufacturer + active ingredient + dosage + form. The mapping table has to be written by hand (Matrix = Mylan, for example). |
| Expected match | Strong for generic medicines, none for diagnostic tests, which the database doesn't cover. |
| Publication date | Date of approval or tentative approval. The 2009 archive shows these dates were public at the time. How long they took to go online isn't known. |

**Checked by hand:** 20 product-manufacturer pairs (6 products, first direct delivery before 2010) were looked up in the 2009 archive. All 20 are there, and no first delivery comes before the approval. The sample covers the main products, so the others may not match as well.

**Watch out for:**
- Use the **tentative** approval date when there is one: it's enough for PEPFAR purchases. Full approval often comes much later.
- Withdrawn applications stay in the database, which limits survivorship bias.
- "Approved" doesn't mean "available" or "registered in the country".
- Part of the page was only read through an automatic extract. Dates after May 2009 need checking line by line.

## b. WHO recommendations

| Criterion | November 2009 (Rapid Advice) | June 2013 (consolidated guidelines) |
|---|---|---|
| Link | [IRIS record](https://iris.who.int/items/e10af3f9-8e56-416e-a966-b9155f49bfef) (access denied), [i-Base summary](https://i-base.info/htb/7828) | [WHO record](https://www.who.int/publications/i/item/9789241505727), [copy of the text](https://docs.bvsalud.org/biblioref/2022/02/1354954/9789241505727_eng.pdf) (not opened, seen in search results) |
| Availability date | End of November 2009 according to i-Base, press release dated 1 December 2009 | 30 June 2013 according to the WHO record |
| Usable from | 2010 decision | **2014 decision, not 2013** |
| Useful content | Move from stavudine (d4T) to other treatments; first line based on zidovudine or tenofovir; second line lopinavir/r or atazanavir/r | Fixed combination tenofovir + lamivudine (or emtricitabine) + efavirenz preferred; stavudine dropped from first line |
| Licence | Not checked | "All rights reserved" on the record, although the [general policy](https://www.who.int/about/policies/publishing/copyright) says CC BY-NC-SA 3.0 IGO. We'll cite the facts and the link, without copying the text. |

- **Level of detail:** worldwide, by treatment. Nothing by country.
- **Join key:** active ingredients in the `Molecule/Test Type` column. Strong match expected for antiretrovirals, none for tests.
- **Main limitation:** we don't know how long each country took to adopt them. So the substitution rates are **assumptions**, not measurements, and had to be fixed in the protocol before the test.
- **Still to check:** the 2009 rules come from a secondary source. The original document should be read before relying on them.

## c. PEPFAR budgets by country

| Criterion | What I found |
|---|---|
| Link | [amfAR database](https://copsdata.amfar.org/), [about page](https://copsdata.amfar.org/about) |
| Licence | No terms of use found |
| Period | 2005 to 2023 according to the home page, 2005 to 2015 according to the about page |
| Level of detail | Country, plan year, partner, budget code. "Partnership for Supply Chain Management" appears under two names. |
| Join key | Country + year. The US fiscal year (October to September) doesn't line up with the calendar year of our contracts. |
| Expected match | Probably good on countries, not measured. A "Not Available" line carries 13.89% of the amounts, with no partner. |
| Publication date | **Not found.** The [pepfar.gov archive](https://webarchive.library.unt.edu/web/20130213203655/http://www.pepfar.gov/about/c19388.htm) shows a 2010 plan updated in April 2011 and a 2011 plan updated in February 2012. |

**Why drop it:**
- The published amounts may date from after the decision. The February 2012 version of the 2011 plan wasn't known on 31 December 2011.
- These are **planned** budgets, not actual spending.
- I found no export, and the database still calls itself a beta.
- There are too few tuning years to show an improvement over a simple reference.

**What would reopen the question:** finding a dated version of each plan, published before the decision.

## Background sources

GPRM prices (WHO) and UNAIDS data weren't looked into here. They could be used for context, never for the forecast or the optimisation. No one-off epidemic (H1N1, Ebola) will be used as a variable.

## Pages I couldn't open

2009 IRIS record (error 403), article PMC3699697 (anti-bot check), old amfAR page (invalid certificate), National Academies chapter (anti-bot check), one KFF page (error 404).
