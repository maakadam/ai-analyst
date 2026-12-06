-- Conversion under alternative binge-then-quiet cut-offs, next to steady and all matured trials.
-- A trial can sit in several definitions (they overlap); each row is its own population.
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
), defs AS (
  SELECT 'main_4plus_le1day' AS definition, trial_id, outcome FROM act WHERE s1 >= 4 AND active_days_2_4 <= 1
  UNION ALL SELECT 'looser_3plus_le1day', trial_id, outcome FROM act WHERE s1 >= 3 AND active_days_2_4 <= 1
  UNION ALL SELECT 'stricter_5plus_le1day', trial_id, outcome FROM act WHERE s1 >= 5 AND active_days_2_4 <= 1
  UNION ALL SELECT 'strict_4plus_0days', trial_id, outcome FROM act WHERE s1 >= 4 AND active_days_2_4 = 0
  UNION ALL SELECT 'steady_all_4_days', trial_id, outcome FROM act WHERE s1 >= 1 AND active_days_2_4 = 3
  UNION ALL SELECT 'all_matured', trial_id, outcome FROM act
)
SELECT definition,
       COUNT(*) AS matured_trials,
       COUNT(*) FILTER (WHERE outcome = 'converted') AS converted_trials
FROM defs
GROUP BY 1
ORDER BY 1;
