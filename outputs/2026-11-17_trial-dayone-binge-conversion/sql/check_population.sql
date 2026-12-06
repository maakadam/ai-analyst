-- Checks on the trial population: matured vs all, outcomes known, edge dates,
-- earliest cancel day (quiet window must end before it), and no fan-out from the users join.
SELECT COUNT(*) AS all_trials,
       COUNT(*) FILTER (WHERE ends_at < DATE '2026-09-25') AS matured_trials,
       COUNT(*) FILTER (WHERE ends_at < DATE '2026-09-25' AND outcome = 'converted') AS converted_trials,
       COUNT(*) FILTER (WHERE ends_at < DATE '2026-09-25' AND outcome IS NULL) AS matured_without_outcome,
       (MIN(started_at) FILTER (WHERE ends_at < DATE '2026-09-25'))::date AS first_matured_start,
       (MAX(started_at) FILTER (WHERE ends_at < DATE '2026-09-25'))::date AS last_matured_start,
       MIN(outcome_at::date - started_at::date + 1) FILTER (WHERE outcome = 'canceled') AS earliest_cancel_trial_day,
       (SELECT COUNT(*) FROM public.trials tr JOIN public.users u ON u.user_id = tr.user_id
         WHERE tr.started_at >= DATE '2026-08-01' AND tr.ends_at < DATE '2026-09-25') AS matured_after_users_join
FROM public.trials
WHERE started_at >= DATE '2026-08-01'
ORDER BY 1;
