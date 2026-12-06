-- Matured trials and conversions by activity group, start month, signup device and region.
-- Population: trials started from 2026-08-01 with ends_at < analysis_date + 1 day (matured_trials).
-- Groups, set from the day 1 to 4 distribution before conversion was looked at:
--   binge_then_quiet: 4+ sessions on trial day 1, then active on at most 1 of trial days 2 to 4
--   steady: active on trial day 1 and on every one of trial days 2 to 4
--   other: everyone else
-- Days 1 to 4 only: no trial is canceled before day 5, and canceled users have no sessions after the cancel.
-- Sessions are aggregated per trial before the group is set, so the join cannot fan out trials.
WITH t AS (
  SELECT tr.trial_id, tr.user_id, tr.started_at::date AS d0, tr.outcome,
         DATE_TRUNC('month', tr.started_at)::date AS start_month, u.device_type, u.country
  FROM public.trials tr
  JOIN public.users u ON u.user_id = tr.user_id
  WHERE tr.started_at >= DATE '2026-08-01' AND tr.ends_at < DATE '2026-09-25'
), act AS (
  SELECT t.trial_id,
         COUNT(s.session_id) FILTER (WHERE s.session_date::date = t.d0) AS s1,
         COUNT(DISTINCT s.session_date::date) FILTER (WHERE s.session_date::date BETWEEN t.d0 + 1 AND t.d0 + 3) AS active_days_2_4
  FROM t
  LEFT JOIN public.sessions s
    ON s.user_id = t.user_id
   AND s.session_date >= t.d0 AND s.session_date < t.d0 + 4
   AND s.session_date < DATE '2026-09-25'
  GROUP BY t.trial_id
), g AS (
  SELECT t.*, CASE WHEN a.s1 >= 4 AND a.active_days_2_4 <= 1 THEN 'binge_then_quiet'
                   WHEN a.s1 >= 1 AND a.active_days_2_4 = 3 THEN 'steady'
                   ELSE 'other' END AS grp
  FROM t JOIN act a USING (trial_id)
)
SELECT grp, start_month, device_type, country,
       COUNT(*) AS matured_trials,
       COUNT(*) FILTER (WHERE outcome = 'converted') AS converted_trials
FROM g
GROUP BY 1, 2, 3, 4
ORDER BY 1, 2, 3, 4;
