-- Matured trials (started from 2026-08-01, ends_at before analysis_date + 1 day) by day 1 sessions
-- (capped at 6) and active days on trial days 2 to 4. No outcome attached: used to set cut-offs.
-- Sessions are aggregated per trial before grouping, so the session join cannot fan out trials.
WITH t AS (
  SELECT trial_id, user_id, started_at::date AS d0
  FROM public.trials
  WHERE started_at >= DATE '2026-08-01' AND ends_at < DATE '2026-09-25'
), act AS (
  SELECT t.trial_id,
         COUNT(*) FILTER (WHERE s.session_date::date = t.d0) AS s1,
         COUNT(DISTINCT s.session_date::date) FILTER (WHERE s.session_date::date BETWEEN t.d0 + 1 AND t.d0 + 3) AS active_days_2_4,
         COUNT(*) FILTER (WHERE s.session_date::date BETWEEN t.d0 + 1 AND t.d0 + 3) AS s2_4
  FROM t
  LEFT JOIN public.sessions s
    ON s.user_id = t.user_id
   AND s.session_date >= t.d0 AND s.session_date < t.d0 + 4
   AND s.session_date < DATE '2026-09-25'
  GROUP BY t.trial_id
)
SELECT LEAST(s1, 6) AS day1_sessions_capped6, active_days_2_4, COUNT(*) AS trials, SUM(s2_4) AS sessions_days_2_4
FROM act
GROUP BY 1, 2
ORDER BY 1, 2;
