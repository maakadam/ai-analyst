-- Matured trials by sessions on trial day 1, with average day 1 minutes. No outcome attached.
-- Sessions on the start day are matched on dates (sessions have no time of day).
WITH t AS (
  SELECT trial_id, user_id, started_at::date AS d0
  FROM public.trials
  WHERE started_at >= DATE '2026-08-01' AND ends_at < DATE '2026-09-25'
), d1 AS (
  SELECT t.trial_id, COUNT(s.session_id) AS s1, COALESCE(SUM(s.duration_minutes),0) AS m1
  FROM t LEFT JOIN public.sessions s
    ON s.user_id = t.user_id AND s.session_date::date = t.d0
  GROUP BY t.trial_id
)
SELECT s1 AS day1_sessions, COUNT(*) AS trials, ROUND(AVG(m1),1) AS avg_day1_minutes
FROM d1 GROUP BY 1 ORDER BY 1;
