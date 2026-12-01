# Panel revision plan (publishable rewrite)

## Target venue bar
Match empirical discipline of recent Kubernetes autoscaling papers (e.g. AAPA arXiv:2507.05653; LARE-HPA ICSOC 2024; ANN-HS Cluster Computing 2025):
- report capacity **and** QoS together
- quantify tradeoffs with a combined metric (REI / cost-per-success)
- use fair baselines (tuned reactive + tuned predictive)
- disclose n, CIs, rejections, and host headroom

## Publishable claim (goal)
> Against a soft 50% HPA, Holt–Winters often looks capacity-cheap; against a **factor-isolated** calibrated reactive baseline and a **capacity-matched** static control, prediction’s remaining benefit is confined to overload regimes and is largely explained by extra provisioned pod-seconds unless the predictor is retuned (70% target + period≈8).

## Experiments (remote: umar@dev1)
| Phase | What | Addresses |
|------|------|-----------|
| A | seasonal/burst QoS, 300s, n=5, randomized | 3.1, 3.4, item 1 |
| B | one-factor HPA ablations + HW@70 + period8 + HW-tuned | 3.2, 3.3, item 2 |
| C | static equal-capacity matched to HW mean ready | item 3 (prediction vs pods) |
| D | RPS load sweep | 3.4b, item 5 |
| Analysis | bootstrap CIs, REI, cost/success, host headroom | 3.4, 3.4b, 3.5 |

## Manuscript changes
1. Modest title + abstract matching measured QoS
2. Rename strawman → reference/soft HPA
3. Compress offline D1 to short subsection / appendix
4. Replace derived Table V ablation with live one-factor + static results
5. Fix VI-E: no QoS claims without request accounting
6. Add REI / Pareto tradeoff figure
7. Citation audit + Kubernetes-docs justification for 300s window
8. Report n everywhere; hedge recommendations to n≥3

## Wow factors
1. **Calibration attribution**: which single knob reverses HW’s capacity edge
2. **Prediction ≠ provision**: static matched-capacity control
3. **REI frontier**: when predictive wins on efficiency, not just raw errors
4. **Load-onset curves**: where each controller starts to fail
