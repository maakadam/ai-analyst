-- Matured trials and conversions by day 1 sessions (0, 1-3, 4+) and active days on trial days 2 to 4
-- (0-1, 2, 3), to separate a heavy day 1 from not coming back. 4+ / 0-1 is the binge-then-quiet group,
-- 1-3 / 0-1 is light-then-quiet, 1-3 and 4+ with 3 make up the steady group.
-- Sessions aggregated per trial before grouping, so the join cannot fan out trials.
WITH t AS (
  SELECT trial_id, user_id, started_at::date AS d0, outcome
  FROM public.trials
  WHERE started_at >= DATE '2026-08-01' AND ends_at < DATE '2026-09-25'
), act AS (
  SELECT t.trial_id, t.outcome,
         COUNT(s.session_id) FILTER (WHERE s.session_date::date = t.d0) AS s1,
         COUNT(DISTINCT s.session_date::date) FILTER (WHERE s.session_date::date BETWEEN t.d0 + 1 AND t.d0 + 3) AS active_days_2_4
  FROM t
  LEFT JOIN public.sessions s
    ON s.user_id = t.user_id
   AND s.session_date >= t.d0 AND s.session_date < t.d0 + 4
   AND s.session_date < DATE '2026-09-25'
  GROUP BY t.trial_id, t.outcome
)
SELECT CASE WHEN s1 = 0 THEN '0' WHEN s1 <= 3 THEN '1-3' ELSE '4+' END AS day1_sessions,
       CASE WHEN active_days_2_4 <= 1 THEN '0-1' ELSE active_days_2_4::text END AS active_days_2_4,
       COUNT(*) AS matured_trials,
       COUNT(*) FILTER (WHERE outcome = 'converted') AS converted_trials
FROM act
GROUP BY 1, 2
ORDER BY 1, 2;
