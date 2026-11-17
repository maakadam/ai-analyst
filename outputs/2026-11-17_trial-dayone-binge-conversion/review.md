# Review: Binge-then-quiet vs steady trial conversion

## Verdict
**Ship it**: both round 1 Small fixes are in and rerun exactly; the new split shows the gap comes from not returning on days 2 to 4, not from a heavy day 1, and what remains are limits for the brief to carry.

## Data flow
```mermaid
flowchart LR
  T[public.trials<br/>2,073 trials] --> M[matured: started from 2026-08-01,<br/>ends_at before 2026-09-25<br/>1,553 trials, 828 converted]
  U[public.users] --> M
  S[public.sessions<br/>trial days 1 to 4, capped 2026-09-24] --> A[per trial: day 1 sessions,<br/>active days on days 2 to 4]
  M --> A
  A --> G[groups: binge then quiet 96,<br/>steady 818, other 639]
  A --> D[day 1 x return days grid<br/>9 cells, 1,553 trials]
  G --> H[headline_gap.csv<br/>conversion_rate_by_group.csv]
  G --> B[activity_matched_*.csv<br/>conversion_rate_by_activity_band.csv]
  G --> SG[segments_binge_vs_steady.csv<br/>sensitivity_rates.csv]
  G --> P[public.payments + subscriptions:<br/>renewal_by_group.csv]
  D --> DG[day1_vs_return_gaps.csv] --> C3[conversion_by_day1_and_return.png]
  B --> MS[money_at_stake.csv<br/>735 non-steady, 507 matched]
  H --> C1c[conversion_by_group.png]
  B --> C2[conversion_by_activity_band.png]
  DG:::issue
  MS:::issue
  H:::issue
  P:::issue
  C2:::issue
  C3:::issue
  classDef issue fill:#fde2e2
  %% DG: A1, A3. MS: A2. H: A3. P, C2, C3: A4. SQL dates: C1.
```

## Code review
- **C1 Note** Partly fixed: the start-days count is now derived from check_population.csv, but all 9 SQL files still hard-code `DATE '2026-09-25'` (correct for this run, analysis date 2026-09-24), so a rerun on newer data would keep the old window. Where: sql/*.sql. Fix: none needed for this brief; parameterise the date if the run is reused.

## Analysis review
- **A1 Note** Round 1 A1 fixed: at every return level a heavy day 1 makes no difference (gaps within 3 points, every interval spans zero), while coming back on all of days 2 to 4 against 0 to 1 of them is worth 64 to 68 points at both day 1 levels; the brief should say the message is "come back on days 2 to 4", not "don't binge on day 1". Where: day1_vs_return_gaps.csv, day1_and_return_rates.csv. Fix: carry into the brief.
- **A2 Note** Round 1 A2 fixed: money now covers all 735 non-steady trials on the activity-matched gap; the brief must keep it a ceiling and say that the 228 lowest-use trials (0 to 3 sessions, no steady match) are left out, that revenue per conversion uses the steady group's plan mix, and that the annual figure assumes no churn after conversion. Where: money_at_stake.csv. Fix: carry these limits into the brief.
- **A3 Note** Still an association, now on both splits: users who have lost interest stop coming back, so neither the binge gap nor the return gap shows what an email would change; the direction holds in every start month, device and region and under every cut-off. Where: headline_gap.csv, day1_vs_return_gaps.csv. Fix: the brief states it as a pattern and recommends a split test of the email, as the frame's Out of scope says.
- **A4 Note** Renewal check is too early to read (2 binge-then-quiet first renewals due, 0 of 172 missed in any group); small cells are still unflagged (15+ band on the band chart rests on 8 trials, September and most region binge cells are under 30); the new grid chart puts the axis title on the category axis instead of the value axis and shows no group sizes. Where: renewal_by_group.csv, charts/conversion_by_activity_band.png, charts/conversion_by_day1_and_return.png. Fix: label renewal as too early and mark small cells in the brief.

## Checked
- Recheck: round 1 A1 and A2 fixed (new grid query and matched money for all non-steady trials); C1 partly fixed; A3, A4 and A5 were Notes and are carried as A3 and A4.
- Dates and windows: analysis date 2026-09-24 follows the index.yaml rule; only trials whose 14 days ended by then are counted (starts 2026-08-01 to 2026-09-10, 41 days, now derived from the data); sessions capped at 2026-09-24; the quiet window (days 2 to 4) ends before the earliest cancel on day 5; the new query uses the same window and caps.
- Rerun: all 9 queries rerun through execute_sql, the script reran from a copy with 18 of 18 checks passing (including the new grid ties to the binge and steady groups and the money groups covering all 735 non-steady trials), and all 21 result files match.
- Source data (Act 6): not repeated, since the fixes use the same fields; round 1 found conversion share and days 2 to 4 activity steady from August to September starts, no step in session logging at the trial launch, and steady weekly volume and device and region mix.
- Charts: the new grid chart shows what its title says, with the value axis from zero; the grid is a full split of the 1,553 trials with no cell under 30.

## Not checked
- Whether the group sizes were shown to the user before conversion was looked at, as the frame's open question asked; the run folder does not record it.
- Revenue after the first renewal and annual-plan retention: no annual renewal falls due in the window.
- Whether binge-then-quiet users differ in activity type (browse, listen, read); not asked by the frame.
