-- Matured trials and conversions by activity group and total sessions over trial days 1 to 4,
-- so binge-then-quiet and steady users are compared at similar total activity.
-- Groups as in conversion_by_group.sql. Sessions aggregated per trial before grouping.
WITH t AS (
  SELECT trial_id, user_id, started_at::date AS d0, outcome
  FROM public.trials
  WHERE started_at >= DATE '2026-08-01' AND ends_at < DATE '2026-09-25'
), act AS (
  SELECT t.trial_id, t.outcome,
         COUNT(s.session_id) FILTER (WHERE s.session_date::date = t.d0) AS s1,
         COUNT(DISTINCT s.session_date::date) FILTER (WHERE s.session_date::date BETWEEN t.d0 + 1 AND t.d0 + 3) AS active_days_2_4,
         COUNT(s.session_id) AS sessions_1_4,
         COALESCE(SUM(s.duration_minutes), 0) AS minutes_1_4
  FROM t
  LEFT JOIN public.sessions s
    ON s.user_id = t.user_id
   AND s.session_date >= t.d0 AND s.session_date < t.d0 + 4
   AND s.session_date < DATE '2026-09-25'
  GROUP BY t.trial_id, t.outcome
), g AS (
  SELECT *, CASE WHEN s1 >= 4 AND active_days_2_4 <= 1 THEN 'binge_then_quiet'
                 WHEN s1 >= 1 AND active_days_2_4 = 3 THEN 'steady'
                 ELSE 'other' END AS grp,
         CASE WHEN sessions_1_4 < 4 THEN '00-03'
              WHEN sessions_1_4 < 7 THEN '04-06'
              WHEN sessions_1_4 < 10 THEN '07-09'
              WHEN sessions_1_4 < 15 THEN '10-14'
              ELSE '15+' END AS sessions_1_4_band
  FROM act
)
SELECT grp, sessions_1_4_band,
       COUNT(*) AS matured_trials,
       COUNT(*) FILTER (WHERE outcome = 'converted') AS converted_trials,
       SUM(sessions_1_4) AS sessions_1_4,
       SUM(minutes_1_4) AS minutes_1_4
FROM g
GROUP BY 1, 2
ORDER BY 1, 2;
