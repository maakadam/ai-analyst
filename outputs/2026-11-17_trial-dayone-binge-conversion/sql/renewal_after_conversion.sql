-- Converted matured trials by activity group and plan: first payment, and for monthly plans the
-- first renewal (renewal_due_date = first payment + 30 days) due by the analysis date and whether
-- it was missed (next_payment_date empty). next_payment_date is computed over all of the
-- subscription's payments before filtering. subscriptions and trials are one per user, so the
-- joins do not fan out; payments are reduced to the first per subscription before joining.
WITH t AS (
  SELECT trial_id, user_id, started_at::date AS d0, outcome, outcome_at
  FROM public.trials
  WHERE started_at >= DATE '2026-08-01' AND ends_at < DATE '2026-09-25' AND outcome = 'converted'
), act AS (
  SELECT t.trial_id, t.user_id,
         COUNT(s.session_id) FILTER (WHERE s.session_date::date = t.d0) AS s1,
         COUNT(DISTINCT s.session_date::date) FILTER (WHERE s.session_date::date BETWEEN t.d0 + 1 AND t.d0 + 3) AS active_days_2_4
  FROM t
  LEFT JOIN public.sessions s
    ON s.user_id = t.user_id
   AND s.session_date >= t.d0 AND s.session_date < t.d0 + 4
   AND s.session_date < DATE '2026-09-25'
  GROUP BY t.trial_id, t.user_id
), g AS (
  SELECT trial_id, user_id, CASE WHEN s1 >= 4 AND active_days_2_4 <= 1 THEN 'binge_then_quiet'
                                 WHEN s1 >= 1 AND active_days_2_4 = 3 THEN 'steady'
                                 ELSE 'other' END AS grp
  FROM act
), pay AS (
  SELECT p.subscription_id, p.payment_date, p.amount_usd,
         ROW_NUMBER() OVER (PARTITION BY p.subscription_id ORDER BY p.payment_date) AS n,
         LEAD(p.payment_date) OVER (PARTITION BY p.subscription_id ORDER BY p.payment_date) AS next_payment_date
  FROM public.payments p
), sub AS (
  SELECT g.grp, s.plan, f.payment_date AS first_payment, f.amount_usd AS first_amount, f.next_payment_date
  FROM g
  JOIN public.subscriptions s ON s.user_id = g.user_id
  LEFT JOIN pay f ON f.subscription_id = s.subscription_id AND f.n = 1
)
SELECT grp, plan,
       COUNT(*) AS converted_trials,
       COUNT(first_payment) AS with_first_payment,
       SUM(first_amount) AS first_payment_usd,
       COUNT(*) FILTER (WHERE plan = 'monthly' AND first_payment + INTERVAL '30 days' < DATE '2026-09-25') AS first_renewals_due,
       COUNT(*) FILTER (WHERE plan = 'monthly' AND first_payment + INTERVAL '30 days' < DATE '2026-09-25' AND next_payment_date IS NULL) AS first_renewals_missed
FROM sub
GROUP BY 1, 2
ORDER BY 1, 2;
