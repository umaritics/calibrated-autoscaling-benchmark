# Revision Campaign Findings (final)

Generated from Phase A/B/C/D accepted runs on `dev1`.

## Headline results

1. **Seasonal (n=5):** all core controllers at 0% errors; tuned HPA best REI (0.333); original HW worst among core (0.183).
2. **Burst (n=5):** HW lowest errors (12.4%) but worst REI (0.119); tuned HPA leanest and best REI (0.269) with 47.5% errors.
3. **Ablation:** 70% target alone ≈ full tuned HPA on seasonal REI (0.328 vs 0.326).
4. **Static equal-capacity:** burst static @8 pods → 0% errors vs HW 12.4%; seasonal static @6 → 0% like everyone, lower REI than tuned.
5. **Load sweep:** seasonal peaks 40–120 RPS stayed at 0% errors; tuned HPA led REI at every point (n=1).

## Metric disagreement

Error ranking and REI ranking disagree under burst/NASA overload. Controllers must be chosen against an explicit SLO + budget, not a single scoreboard column.
