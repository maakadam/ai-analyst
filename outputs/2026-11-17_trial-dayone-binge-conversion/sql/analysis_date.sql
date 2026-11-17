-- Analysis date: earliest MAX(event date)::date of the event date columns in play
-- (trials.started_at, users.signup_date, payments.payment_date). Sessions never set it.
SELECT LEAST(
         (SELECT MAX(started_at)::date FROM public.trials),
         (SELECT MAX(signup_date)::date FROM public.users),
         (SELECT MAX(payment_date)::date FROM public.payments)) AS analysis_date,
       (SELECT MAX(started_at)::date FROM public.trials) AS max_trial_start,
       (SELECT MAX(signup_date)::date FROM public.users) AS max_signup,
       (SELECT MAX(payment_date)::date FROM public.payments) AS max_payment
ORDER BY 1;
