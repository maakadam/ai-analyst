# Frame: Binge-then-quiet vs steady trial users

## Question
Raw: "Do trial users who binge on day one and then go quiet convert worse than steady users? The head of growth is deciding whether the onboarding emails should push trial users to spread their first week out."
Framed: Among trials that have ended, do users who use Beam heavily on trial day 1 and little on days 2 to 4 convert to paid at a lower rate than users who spread their use across days 1 to 4?

## Decision it informs
Whether the onboarding emails should push trial users to spread their first week out.

## Audience
The head of growth.

## Population
All trial users, as long as each group has enough users; the groups chosen must make sense. If the groups are too small, run the main analysis on all trials.
- Analyst suggestion: split by start cohort (August vs September 2026 starts) (all trials are new signups at the same tenure, so cohort is the time comparison that keeps groups close together).
- Analyst suggestion: split by signup device and region (users.device_type, users.country) (levers the onboarding emails could target separately).
- Analyst suggestion: compare binge-then-quiet and steady users at similar total activity over days 1 to 4 (otherwise "binge" could just stand in for "uses Beam more or less").

## What would change the decision
A significant difference in conversion rate between the binge-then-quiet and the steady users. The analysis plan should make this measurable and show it to the user first.
- Analyst suggestion: the extra conversions, and the monthly revenue they would bring, if the binge-then-quiet group converted at the steady rate (a rate says which way; the money says whether changing the emails is worth it).
- Peer suggestion: for trials that converted early enough to have a first monthly renewal due by the analysis date (about those converting by 2026-08-24), check whether binge-then-quiet converters paid it, in public.payments, so a conversion from forgetting to cancel is not read as a win. Small and early; label it so.

## Tables likely involved
- public.trials: trial starts, outcomes and which trials have matured.
- public.sessions: sessions and minutes per trial day, to sort users into binge-then-quiet and steady.
- public.users: signup device and region for the splits.
- public.payments: first monthly renewal after conversion, for the peer suggestion check.

## Analysis window
Trials started from 2026-08-01 (the trial launch) whose 14 days had ended by the analysis date, about 2026-09-24, so starts up to about 2026-09-10 (about 1,550 trials).

## Additional context
- None known by the user: no other changes in the period, no expected result.
- Analyst suggestion: measure "go quiet" on trial days 2 to 4 only (cancels fall on days 5 to 14 and canceled users have no sessions after the cancel, so quiet days from day 5 on can be caused by the cancel, not lead to it).

## Out of scope
- Trial users' use after converting (public.sessions does not show it).
- Peer suggestion: whether nudging users to spread out their use would raise conversion. The data shows whether binge-then-quiet users convert worse, not why; bingers may be a different kind of user. If the gap is real, the brief suggests testing the email change with a split test.

## Open questions
- Where the binge and steady cut-offs sit. Peer suggestion: set them from the day 1 to 4 activity distribution before looking at conversion, and show the group sizes to the user first; most users may fit neither group.
- Confirm the analysis date and the last matured start date against the data.
- Whether enough converters have a first renewal due by the analysis date for the renewal check to say anything.
