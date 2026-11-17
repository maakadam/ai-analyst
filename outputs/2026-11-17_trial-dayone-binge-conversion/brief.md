# Brief: Bring trial users back on days 2 to 4

## Question
Should the onboarding emails push trial users to spread their first week out?

## Recommendation
**Change the onboarding emails to bring trial users back on days 2 to 4, as a split test (half of new trials get them) before rolling out.**
Trial users who go quiet on days 2 to 4 convert to paid far less often than those who come back, however much they used day 1. If the emails closed the whole gap, they would add at most about $17,000 a year in revenue for each month of trial starts.
Fairly confident the pattern is real: it holds in both start months, every device and every region. How much an email can change is unknown, since users who lose interest stop coming back anyway.
What would change this: if the split test shows no lift in conversion, keep the current emails.

**Open for you**
- Is a ceiling of about $17,000 a year per month of trial starts worth the email work and a test?

## Key Takeaways
- Trial users who binge on day 1 and then go quiet convert at 14.6%, against 80.1% for steady users.
- A heavy day 1 makes no difference on its own; coming back on all of days 2 to 4 rather than at most one of them goes with 64 to 68 points higher conversion.
- Even at the same total use over days 1 to 4, binge-then-quiet users convert at 14.6% against 65.1% for steady users.

## Findings
### Users who binge on day 1 and then go quiet rarely convert
![Conversion to paid for binge-then-quiet, steady and all other trial users](charts/conversion_by_group.png)
- Conversion: the share of finished 14-day trials that became paid. Binge then quiet: 4 or more sessions on day 1, then active on at most one of days 2 to 4. Steady: active on day 1 and on each of days 2 to 4.
- Only 96 users fit binge then quiet; the gap holds under looser and stricter cut-offs, though September and most region groups have under 30.

### What matters is coming back, not how heavy day 1 was
![Conversion by day 1 sessions and number of days back on days 2 to 4](charts/conversion_by_day1_and_return.png)
- The message is "come back on days 2 to 4", not "don't binge on day 1": with the same return pattern, heavy and light day 1 users convert alike.

### The gap is not just about using Beam less
![Conversion by total sessions on days 1 to 4, binge then quiet against steady](charts/conversion_by_activity_band.png)
- Matched on total use, the gap shrinks from 65.5 to 50.5 points but stays large.
- The heaviest-use point for binge then quiet rests on 8 users.

## Appendix
### How this was done
- Data: Beam's trials, sessions, users and payments tables, analysis date 2026-09-24.
- Population: 1,553 trials started 2026-08-01 to 2026-09-10 whose 14 days had ended by the analysis date; 828 converted.
- Measure: conversion to paid. Groups from sessions on trial days 1 to 4 only (the earliest cancel falls on day 5, so quiet days 2 to 4 cannot be caused by a cancel).
- Comparisons: binge then quiet against steady; a day 1 by days-back grid over all 1,553 trials; steady conversion reweighted to the binge group's total-use mix; splits by start month, device and region; four cut-off variants.
- Money: extra conversions if every non-steady trial converted like steady trials with the same total use, times revenue per conversion at the steady group's plan mix, per 30 days of trial starts, annualised.

### Sources
- Users who binge on day 1 and then go quiet rarely convert: data/conversion_rate_by_group.csv, data/headline_gap.csv, data/segments_binge_vs_steady.csv, data/sensitivity_rates.csv; sql/conversion_by_group.sql, sql/sensitivity_definitions.sql; analysis.py (Headline: conversion by group; Sensitivity to the cut-offs; Segments: start month, device, region).
- What matters is coming back, not how heavy day 1 was: data/day1_and_return_rates.csv, data/day1_vs_return_gaps.csv; sql/conversion_by_day1_and_return.sql; analysis.py (Heavy day 1 vs not coming back).
- The gap is not just about using Beam less: data/activity_matched_summary.csv, data/activity_matched_by_band.csv, data/conversion_rate_by_activity_band.csv; sql/conversion_by_activity_band.sql; analysis.py (Activity-matched comparison).
- Money in the Recommendation: data/money_at_stake.csv; sql/conversion_by_activity_band.sql, sql/renewal_after_conversion.sql; analysis.py (Renewal after conversion and money at stake).

### Checks
- Checked: 18 of 18 script checks pass (population ties, no join fan-out, every table sums to the 1,553 trials and 828 conversions, the grid ties to both groups, money covers all 735 non-steady trials); all 9 queries and the script rerun by the reviewer with all 21 result files matching; the direction holds in every start month, device, region and cut-off.
- Not checked: whether the group sizes were shown before conversion was looked at; revenue after the first renewal and annual-plan retention (the annual money figure assumes no churn after conversion); the 228 lowest-use trials (0 to 3 sessions) have no steady match and are left out of the money, which is a ceiling; the renewal check is too early to read (2 binge-then-quiet first renewals due, none missed); small cells (September and most region binge groups under 30, the heaviest-use band on 8 trials).
- Out of scope: use after converting; whether nudging users to come back raises conversion (the split test answers this); activity type (browse, listen, read).
- Review findings: none at Small fix or Needs the user.
- Other review findings: 5 Notes, in review.md (C1 dates hard-coded in SQL, A1 day 1 vs return split, A2 money limits, A3 association only, A4 renewal too early and small cells), each carried above.
