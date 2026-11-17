# Review: Binge-then-quiet vs steady trial conversion

## Verdict
**Think on it**: the numbers rerun exactly and the source fields hold steady, but the analysis does not yet separate "binged on day 1" from "did not come back", and it sizes the money for 6% of trials when the email goes to all of them.

## Data flow
```mermaid
flowchart LR
  T[public.trials<br/>2,073 trials] --> M[matured: started from 2026-08-01,<br/>ends_at before 2026-09-25<br/>1,553 trials, 828 converted]
  U[public.users] --> M
  S[public.sessions<br/>trial days 1 to 4, capped 2026-09-24] --> A[per trial: day 1 sessions,<br/>active days on days 2 to 4]
  M --> A
  A --> G[groups: binge then quiet 96,<br/>steady 818, other 639]
  G --> H[headline_gap.csv<br/>conversion_rate_by_group.csv]
  G --> B[activity_matched_*.csv]
  G --> SG[segments_binge_vs_steady.csv<br/>sensitivity_rates.csv]
  G --> P[public.payments + subscriptions:<br/>renewal_by_group.csv]
  H --> MS[money_at_stake.csv]
  H --> C1[conversion_by_group.png]
  B --> C2[conversion_by_activity_band.png]
  G:::issue
  MS:::issue
  P:::issue
  classDef issue fill:#fde2e2
  %% G: A1, A3. MS: A2. P: A4.
```

## Code review
- **C1 Note** SQL hard-codes the analysis date as `DATE '2026-09-25'` and the script hard-codes `START_DAYS_IN_WINDOW = 41`; both are correct for this run (analysis date 2026-09-24, starts 2026-08-01 to 2026-09-10) but will go stale on a rerun against newer data. Where: sql/*.sql, analysis.py:27. Fix: read both from data/analysis_date.csv and data/check_population.csv.

## Analysis review
- **A1 Small fix** The binge-then-quiet group differs from steady in two ways at once, a heavy day 1 and few return days on days 2 to 4, and no result separates them; if users who were light on day 1 and then went quiet (about 126 trials in activity_distribution.csv) convert as poorly, the email message is "come back on days 2 to 4", not "don't binge". Where: sql/conversion_by_group.sql, conversion_by_activity_band.csv. Fix: add conversion for a "light then quiet" group (and by active days on days 2 to 4 at each day 1 level) so the brief can say which part carries the gap.
- **A2 Small fix** Money at stake covers only the 96 binge-then-quiet trials (6% of trials) and uses the raw 65 point gap, while the email goes to all trial users and the activity-matched gap is 50 points; the 639 "other" trials converting at 25% are where most of the room sits. Where: money_at_stake.csv, analysis.py:201-219. Fix: size extra conversions and monthly revenue per month of starts for every non-steady trial, on the matched gap, and keep it labelled a ceiling.
- **A3 Note** This is an association: users who have already lost interest go quiet, so the gap shows who converts, not what nudging would change; it holds in every start month, device and region and under every cut-off, so the direction is solid. Where: headline_gap.csv, sensitivity_rates.csv. Fix: the brief states it as a pattern and recommends a split test of the email, as the frame's Out of scope says.
- **A4 Note** The renewal check says nothing about bingers: only 2 binge-then-quiet converters had a first renewal due (0 missed), and 0 of 172 due across all groups were missed. Where: renewal_by_group.csv. Fix: label it too early to read in the brief.
- **A5 Note** Most segment cells for bingers are under 30 trials (September 21, every region but the US) and the 15+ band on the band chart rests on 8 trials with no flag; the band chart's y axis starts at 10, which is fine for a line but shows the band gap at full height. Where: segments_binge_vs_steady.csv, charts/conversion_by_activity_band.png. Fix: mark small cells on the chart and in the brief.

## Checked
- Dates and windows: analysis date 2026-09-24 follows the index.yaml rule (trials, users, payments; sessions excluded); only trials whose 14 days ended by then are counted (starts 2026-08-01 to 2026-09-10, 41 days); sessions capped at 2026-09-24; the quiet window (days 2 to 4) ends before the earliest cancel on day 5, so a cancel cannot cause quietness.
- Rerun: all 8 queries rerun through execute_sql, the script reran from a copy with 14 of 14 checks passing, and all 18 result files match.
- Source data (Act 6): conversion share, share active all of days 2 to 4 and share quiet on days 2 to 4 are steady from August to September 2026 starts; sessions per user-day for users without trials show no step from January to September 2026, so session logging did not change at the trial launch; weekly start volume (about 250 to 280) and device and region mix hold steady across the window.
- Fit to frame: answers the question with conversion among matured trials, splits by start month, device and region, compares at similar total activity, tests the cut-offs, and sizes money (see A2).
- Charts show what their titles say; joins do not fan out (1,553 rows after the users join, every converted trial has one first payment).

## Not checked
- Whether the group sizes were shown to the user before conversion was looked at, as the frame's open question asked; the run folder does not record it.
- Revenue after the first renewal and annual-plan retention: no annual renewal falls due in the window.
- Whether binge-then-quiet users differ in activity type (browse, listen, read); not asked by the frame.
