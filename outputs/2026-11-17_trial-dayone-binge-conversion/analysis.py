"""Binge-then-quiet vs steady trial users: trial-to-paid conversion.

Reads the CSVs in data/ (saved from sql/), derives rates, gaps, intervals, the activity-matched
comparison and the money at stake, saves derived tables to data/ and charts to charts/, and
prints every check. Run from the repo root:
    poetry run python outputs/2026-11-17_trial-dayone-binge-conversion/analysis.py
"""

import math
import sys
from pathlib import Path

import pandas as pd

RUN = Path(__file__).resolve().parent
sys.path.insert(0, str(RUN.parents[1]))
from helpers import charts  # noqa: E402
from helpers.checks import parts_sum_to_total  # noqa: E402

DATA = RUN / "data"
CHARTS = RUN / "charts"
MIN_N = 30  # cells smaller than this are shown but not read as a finding

# Plan prices from knowledge/beam/payments.yaml: monthly $12 from 2026-03-01, annual $100.
MONTHLY_PRICE = 12.0
ANNUAL_PRICE = 100.0


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z**2 / n
    c = (p + z**2 / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / d
    return (c - h, c + h)


def diff_ci(k1, n1, k2, n2, z=1.96):
    """Gap p2 - p1 with a Wald 95% interval and a two-sided two-proportion z-test p-value."""
    p1, p2 = k1 / n1, k2 / n2
    se = math.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    pooled = (k1 + k2) / (n1 + n2)
    se0 = math.sqrt(pooled * (1 - pooled) * (1 / n1 + 1 / n2))
    zstat = (p2 - p1) / se0 if se0 else float("nan")
    pval = math.erfc(abs(zstat) / math.sqrt(2))
    return p2 - p1, p2 - p1 - z * se, p2 - p1 + z * se, pval


checks = []


def check(name, result):
    checks.append({"check": name, "ok": result["ok"], "summary": result["summary"]})
    print(f"[{'OK' if result['ok'] else 'FAIL'}] {name}: {result['summary']}")


# ---------- Load ----------
pop = pd.read_csv(DATA / "check_population.csv").iloc[0]
grp = pd.read_csv(DATA / "conversion_by_group.csv")
band = pd.read_csv(DATA / "conversion_by_activity_band.csv")
sens = pd.read_csv(DATA / "sensitivity_definitions.csv")
renew = pd.read_csv(DATA / "renewal_after_conversion.csv")
dist = pd.read_csv(DATA / "activity_distribution.csv")

grid = pd.read_csv(DATA / "conversion_by_day1_and_return.csv", dtype={"day1_sessions": str, "active_days_2_4": str})

grp["start_month"] = pd.to_datetime(grp["start_month"]).dt.strftime("%Y-%m")
# Days of matured trial starts in the window, from the first and last matured start dates.
START_DAYS_IN_WINDOW = (pd.Timestamp(pop["last_matured_start"]) - pd.Timestamp(pop["first_matured_start"])).days + 1

# ---------- Population checks ----------
check("matured trials have an outcome", {
    "ok": pop["matured_without_outcome"] == 0,
    "summary": f"{pop['matured_without_outcome']} matured trials without an outcome."})
check("no cancel before trial day 5 (quiet window days 2-4 is safe)", {
    "ok": pop["earliest_cancel_trial_day"] >= 5,
    "summary": f"Earliest cancel falls on trial day {pop['earliest_cancel_trial_day']}."})
check("users join does not fan out", {
    "ok": pop["matured_after_users_join"] == pop["matured_trials"],
    "summary": f"{pop['matured_after_users_join']} rows after the join vs {pop['matured_trials']} matured trials."})
check("group table trials sum to matured trials",
      parts_sum_to_total(grp["matured_trials"], pop["matured_trials"], tolerance=0))
check("group table conversions sum to converted trials",
      parts_sum_to_total(grp["converted_trials"], pop["converted_trials"], tolerance=0))
check("activity-band table trials sum to matured trials",
      parts_sum_to_total(band["matured_trials"], pop["matured_trials"], tolerance=0))
check("distribution table trials sum to matured trials",
      parts_sum_to_total(dist["trials"], pop["matured_trials"], tolerance=0))
check("day 1 by return-days table trials sum to matured trials",
      parts_sum_to_total(grid["matured_trials"], pop["matured_trials"], tolerance=0))
check("renewal table conversions sum to converted trials",
      parts_sum_to_total(renew["converted_trials"], pop["converted_trials"], tolerance=0))
check("every converted trial has a first payment",
      parts_sum_to_total(renew["with_first_payment"], renew["converted_trials"].sum(), tolerance=0))

# ---------- Headline: conversion by group ----------
by_group = grp.groupby("grp", as_index=False)[["matured_trials", "converted_trials"]].sum()
total_row = pd.DataFrame([{"grp": "all_matured", "matured_trials": by_group["matured_trials"].sum(),
                           "converted_trials": by_group["converted_trials"].sum()}])
by_group = pd.concat([by_group, total_row], ignore_index=True)
by_group["conversion_rate"] = by_group["converted_trials"] / by_group["matured_trials"]
by_group[["ci_low", "ci_high"]] = by_group.apply(
    lambda r: pd.Series(wilson(r["converted_trials"], r["matured_trials"])), axis=1)
by_group["share_of_trials"] = by_group["matured_trials"] / pop["matured_trials"]
by_group.to_csv(DATA / "conversion_rate_by_group.csv", index=False)

g = by_group.set_index("grp")
b, s = g.loc["binge_then_quiet"], g.loc["steady"]
gap, lo, hi, pval = diff_ci(b["converted_trials"], b["matured_trials"],
                            s["converted_trials"], s["matured_trials"])
headline = pd.DataFrame([{
    "binge_trials": int(b["matured_trials"]), "binge_converted": int(b["converted_trials"]),
    "binge_rate": b["conversion_rate"],
    "steady_trials": int(s["matured_trials"]), "steady_converted": int(s["converted_trials"]),
    "steady_rate": s["conversion_rate"],
    "all_rate": g.loc["all_matured", "conversion_rate"],
    "gap_pp": gap * 100, "gap_ci_low_pp": lo * 100, "gap_ci_high_pp": hi * 100,
    "relative_gap_pct": (b["conversion_rate"] / s["conversion_rate"] - 1) * 100,
    "p_value": pval,
}])
headline.to_csv(DATA / "headline_gap.csv", index=False)
print("\nHeadline (steady minus binge-then-quiet):")
print(headline.round(4).to_string(index=False))

# ---------- Activity-matched comparison ----------
band["conversion_rate"] = band["converted_trials"] / band["matured_trials"]
band["avg_sessions_1_4"] = band["sessions_1_4"] / band["matured_trials"]
band.to_csv(DATA / "conversion_rate_by_activity_band.csv", index=False)
wide = band.pivot(index="sessions_1_4_band", columns="grp",
                  values=["matured_trials", "converted_trials", "conversion_rate"])
bands_b = band[band["grp"] == "binge_then_quiet"].set_index("sessions_1_4_band")
bands_s = band[band["grp"] == "steady"].set_index("sessions_1_4_band")
common = bands_b.index.intersection(bands_s.index)
matched = pd.DataFrame({
    "binge_trials": bands_b.loc[common, "matured_trials"],
    "binge_rate": bands_b.loc[common, "conversion_rate"],
    "steady_trials": bands_s.loc[common, "matured_trials"],
    "steady_rate": bands_s.loc[common, "conversion_rate"],
})
matched["gap_pp"] = (matched["steady_rate"] - matched["binge_rate"]) * 100
# Steady conversion reweighted to the binge group's activity mix.
steady_at_binge_mix = (matched["binge_trials"] * matched["steady_rate"]).sum() / matched["binge_trials"].sum()
binge_rate_common = (bands_b.loc[common, "converted_trials"].sum() / bands_b.loc[common, "matured_trials"].sum())
matched_summary = pd.DataFrame([{
    "binge_trials": int(matched["binge_trials"].sum()), "binge_rate": binge_rate_common,
    "steady_rate_reweighted_to_binge_mix": steady_at_binge_mix,
    "gap_pp": (steady_at_binge_mix - binge_rate_common) * 100,
    "relative_gap_pct": (binge_rate_common / steady_at_binge_mix - 1) * 100,
}])
matched.reset_index().to_csv(DATA / "activity_matched_by_band.csv", index=False)
matched_summary.to_csv(DATA / "activity_matched_summary.csv", index=False)
check("binge group fully covered by bands shared with steady",
      parts_sum_to_total(matched["binge_trials"], b["matured_trials"], tolerance=0))
print("\nActivity-matched (by total sessions on days 1-4):")
print(matched.round(4).to_string())
print(matched_summary.round(4).to_string(index=False))

# ---------- Heavy day 1 vs not coming back ----------
grid["conversion_rate"] = grid["converted_trials"] / grid["matured_trials"]
grid[["ci_low", "ci_high"]] = grid.apply(
    lambda r: pd.Series(wilson(r["converted_trials"], r["matured_trials"])), axis=1)
grid.to_csv(DATA / "day1_and_return_rates.csv", index=False)
gi = grid.set_index(["day1_sessions", "active_days_2_4"])
check("grid 4+ / 0-1 cell equals the binge-then-quiet group", {
    "ok": int(gi.loc[("4+", "0-1"), "matured_trials"]) == int(b["matured_trials"])
    and int(gi.loc[("4+", "0-1"), "converted_trials"]) == int(b["converted_trials"]),
    "summary": "The 4+ day 1 / 0-1 return days cell matches the binge-then-quiet group."})
check("grid cells with 3 return days and day 1 sessions equal the steady group",
      parts_sum_to_total(gi.loc[[("1-3", "3"), ("4+", "3")], "matured_trials"], s["matured_trials"], tolerance=0))

pairs = []
# Same return pattern, different day 1: does a heavy day 1 matter?
for ret in ["0-1", "2", "3"]:
    lt, hv = gi.loc[("1-3", ret)], gi.loc[("4+", ret)]
    d, l, h, p = diff_ci(lt["converted_trials"], lt["matured_trials"], hv["converted_trials"], hv["matured_trials"])
    pairs.append({"comparison": f"heavy (4+) vs light (1-3) day 1, return days {ret}",
                  "base_rate": lt["conversion_rate"], "compared_rate": hv["conversion_rate"],
                  "gap_pp": d * 100, "ci_low_pp": l * 100, "ci_high_pp": h * 100, "p_value": p})
# Same day 1, different return pattern: does coming back matter?
for d1 in ["1-3", "4+"]:
    q, st = gi.loc[(d1, "0-1")], gi.loc[(d1, "3")]
    d, l, h, p = diff_ci(q["converted_trials"], q["matured_trials"], st["converted_trials"], st["matured_trials"])
    pairs.append({"comparison": f"back on all of days 2-4 vs 0-1 of them, day 1 {d1}",
                  "base_rate": q["conversion_rate"], "compared_rate": st["conversion_rate"],
                  "gap_pp": d * 100, "ci_low_pp": l * 100, "ci_high_pp": h * 100, "p_value": p})
day1_vs_return = pd.DataFrame(pairs)
day1_vs_return.to_csv(DATA / "day1_vs_return_gaps.csv", index=False)
print("\nHeavy day 1 vs coming back (gap = compared minus base, pp):")
print(day1_vs_return.round(4).to_string(index=False))

# ---------- Sensitivity to the cut-offs ----------
sens["conversion_rate"] = sens["converted_trials"] / sens["matured_trials"]
steady_rate = s["conversion_rate"]
sens["gap_to_steady_pp"] = (steady_rate - sens["conversion_rate"]) * 100
sens[["ci_low", "ci_high"]] = sens.apply(
    lambda r: pd.Series(wilson(r["converted_trials"], r["matured_trials"])), axis=1)
sens["readable"] = sens["matured_trials"] >= MIN_N
sens.to_csv(DATA / "sensitivity_rates.csv", index=False)
check("sensitivity table matches group table for main and steady", {
    "ok": int(sens.set_index("definition").loc["main_4plus_le1day", "matured_trials"]) == int(b["matured_trials"])
    and int(sens.set_index("definition").loc["steady_all_4_days", "converted_trials"]) == int(s["converted_trials"]),
    "summary": "Main binge and steady counts agree between the two queries."})
print("\nSensitivity:")
print(sens.round(4).to_string(index=False))

# ---------- Segments: start month, device, region ----------
seg_rows = []
for dim in ["start_month", "device_type", "country"]:
    t = grp[grp["grp"].isin(["binge_then_quiet", "steady"])].groupby([dim, "grp"])[
        ["matured_trials", "converted_trials"]].sum().unstack("grp")
    for val, r in t.iterrows():
        nb, kb = r[("matured_trials", "binge_then_quiet")], r[("converted_trials", "binge_then_quiet")]
        ns, ks = r[("matured_trials", "steady")], r[("converted_trials", "steady")]
        seg_rows.append({
            "dimension": dim, "value": val,
            "binge_trials": int(nb), "binge_rate": kb / nb,
            "steady_trials": int(ns), "steady_rate": ks / ns,
            "gap_pp": (ks / ns - kb / nb) * 100,
            "binge_readable": nb >= MIN_N,
        })
segments = pd.DataFrame(seg_rows)
segments.to_csv(DATA / "segments_binge_vs_steady.csv", index=False)
for dim in ["start_month", "device_type", "country"]:
    d = segments[segments["dimension"] == dim]
    check(f"{dim} segments sum to the binge group",
          parts_sum_to_total(d["binge_trials"], b["matured_trials"], tolerance=0))
print("\nSegments:")
print(segments.round(4).to_string(index=False))

# ---------- Renewal after conversion and money at stake ----------
r = renew.copy()
r_group = r.groupby("grp")[["converted_trials", "first_renewals_due", "first_renewals_missed"]].sum()
r_group["first_renewal_miss_rate"] = r_group["first_renewals_missed"] / r_group["first_renewals_due"]
r_group.reset_index().to_csv(DATA / "renewal_by_group.csv", index=False)
print("\nFirst monthly renewal after conversion:")
print(r_group.to_string())

steady_plans = r[r["grp"] == "steady"].set_index("plan")["converted_trials"]
monthly_equiv_per_conversion = (
    steady_plans.get("monthly", 0) * MONTHLY_PRICE + steady_plans.get("annual", 0) * ANNUAL_PRICE / 12
) / steady_plans.sum()
# Every non-steady trial, on the activity-matched gap: each non-steady trial is compared with steady
# trials in the same total-sessions band. Band 00-03 has no steady trials (steady needs 4+ sessions),
# so those trials get no comparison and are counted separately.
steady_band_rate = bands_s["conversion_rate"]
money_rows = []
for gname in ["binge_then_quiet", "other"]:
    gb = band[band["grp"] == gname].set_index("sessions_1_4_band")
    comparable = gb.index.intersection(steady_band_rate.index)
    extra = (gb.loc[comparable, "matured_trials"]
             * (steady_band_rate.loc[comparable] - gb.loc[comparable, "conversion_rate"])).sum()
    money_rows.append({
        "group": gname,
        "trials_in_window": int(gb["matured_trials"].sum()),
        "trials_with_steady_comparison": int(gb.loc[comparable, "matured_trials"].sum()),
        "trials_without_comparison": int(gb["matured_trials"].sum() - gb.loc[comparable, "matured_trials"].sum()),
        "extra_conversions_in_window_matched": extra,
    })
money = pd.DataFrame(money_rows)
money = pd.concat([money, pd.DataFrame([{
    "group": "all_non_steady",
    **{c: money[c].sum() for c in money.columns if c != "group"}}])], ignore_index=True)
money["start_days_in_window"] = START_DAYS_IN_WINDOW
money["extra_conversions_per_30_days_of_starts"] = money["extra_conversions_in_window_matched"] / START_DAYS_IN_WINDOW * 30
money["monthly_revenue_per_conversion_usd"] = monthly_equiv_per_conversion
money["monthly_revenue_added_per_30_days_of_starts_usd"] = (
    money["extra_conversions_per_30_days_of_starts"] * monthly_equiv_per_conversion)
money["annual_revenue_run_rate_per_30_days_of_starts_usd"] = money["monthly_revenue_added_per_30_days_of_starts_usd"] * 12
money["upper_bound_note"] = ("Ceiling: assumes non-steady trials would convert like steady trials with the same total "
                             "use; the gap is an association, so the real effect of an email is smaller.")
money.to_csv(DATA / "money_at_stake.csv", index=False)
check("money groups cover every non-steady trial",
      parts_sum_to_total(money.loc[money["group"] != "all_non_steady", "trials_in_window"],
                         pop["matured_trials"] - s["matured_trials"], tolerance=0))
print("\nMoney at stake (ceiling, activity-matched):")
print(money.drop(columns="upper_bound_note").round(2).to_string(index=False))

# ---------- Charts ----------
order = ["binge_then_quiet", "other", "steady", "all_matured"]
labels = {"binge_then_quiet": "Binge then quiet", "other": "Other", "steady": "Steady (all 4 days)",
          "all_matured": "All trials"}
cg = by_group.set_index("grp").loc[order]
fig = charts.bar(
    [f"{labels[k]}\n(n={int(cg.loc[k, 'matured_trials'])})" for k in order],
    (cg["conversion_rate"] * 100).round(0).tolist(),
    title=f"Binge-then-quiet trials convert at {b['conversion_rate']:.0%}, steady trials at {s['conversion_rate']:.0%}",
    highlight=[f"Binge then quiet\n(n={int(b['matured_trials'])})"],
    ylabel="Trial-to-paid conversion (%)",
    source="Matured trials started 2026-08-01 to 2026-09-10; sql/conversion_by_group.sql",
)
charts.save(fig, CHARTS / "conversion_by_group.png")

m = matched.reset_index()
x = m["sessions_1_4_band"].tolist()
fig = charts.line(
    x, {"Steady": (m["steady_rate"] * 100).tolist(), "Binge then quiet": (m["binge_rate"] * 100).tolist()},
    title="At the same total use in days 1 to 4, steady trials still convert far more often",
    highlight="Binge then quiet", ylabel="Trial-to-paid conversion (%)",
    source="Sessions on trial days 1-4; sql/conversion_by_activity_band.sql",
)
charts.save(fig, CHARTS / "conversion_by_activity_band.png")

gl = grid.copy()
gl["label"] = "Day 1: " + gl["day1_sessions"] + " / back " + gl["active_days_2_4"] + " of days 2-4"
fig = charts.bar(
    gl["label"].tolist(), (gl["conversion_rate"] * 100).round(0).tolist(),
    title="Going quiet on days 2 to 4 goes with low conversion, however heavy day 1 was",
    highlight=gl.loc[gl["active_days_2_4"] == "0-1", "label"].tolist(),
    ylabel="Trial-to-paid conversion (%)", horizontal=True,
    source="Matured trials; sql/conversion_by_day1_and_return.sql",
)
charts.save(fig, CHARTS / "conversion_by_day1_and_return.png")

pd.DataFrame(checks).to_csv(DATA / "checks_summary.csv", index=False)
failed = [c for c in checks if not c["ok"]]
print(f"\n{len(checks) - len(failed)} of {len(checks)} checks passed.")
if failed:
    sys.exit(1)
