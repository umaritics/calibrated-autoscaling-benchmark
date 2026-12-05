# Ready vs. Desired (Allocated) Pod-Seconds Audit

Computed across **121** accepted `summary.json` runs archived in `results/live_trace_phase/`.

## Core Phase A & Phase C Comparison (300 s)

| Campaign | Dataset | Arm | n | Err (%) | Ready pod-s | Desired pod-s | Unready Gap | Ready REI | Desired REI |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| A_core_qos | burst_qos_300s | `calibrated_hpa` | 5 | 47.48 | 591.0 | 642.0 | +51.0 (+9.1%) | 0.269 | 0.247 |
| A_core_qos | burst_qos_300s | `holtwinters` | 5 | 12.44 | 2222.0 | 2283.0 | +61.0 (+2.7%) | 0.119 | 0.116 |
| A_core_qos | burst_qos_300s | `holtwinters_tuned` | 5 | 17.92 | 1402.5 | 1450.5 | +48.0 (+3.4%) | 0.177 | 0.171 |
| A_core_qos | burst_qos_300s | `strawman_hpa` | 5 | 26.11 | 906.0 | 953.0 | +47.0 (+5.5%) | 0.248 | 0.235 |
| A_core_qos | seasonal_qos_300s | `calibrated_hpa` | 5 | 0.00 | 902.0 | 931.0 | +29.0 (+3.2%) | 0.333 | 0.323 |
| A_core_qos | seasonal_qos_300s | `holtwinters` | 5 | 0.00 | 1664.5 | 1715.5 | +51.0 (+3.0%) | 0.183 | 0.177 |
| A_core_qos | seasonal_qos_300s | `holtwinters_tuned` | 5 | 0.00 | 1426.5 | 1462.5 | +36.0 (+2.5%) | 0.212 | 0.207 |
| A_core_qos | seasonal_qos_300s | `strawman_hpa` | 5 | 0.00 | 1239.0 | 1275.0 | +36.0 (+2.9%) | 0.242 | 0.236 |
| C_static_equal | burst_qos_300s | `static_equal` | 3 | 0.00 | 2400.0 | 2400.0 | +0.0 (+0.0%) | 0.125 | 0.125 |
| C_static_equal | seasonal_qos_300s | `static_equal` | 3 | 0.00 | 1800.0 | 1800.0 | +0.0 (+0.0%) | 0.167 | 0.167 |

## Key Takeaways
- **Zero ranking flips under allocated/desired pod-seconds:** On Phase A Seasonal ($n=5$), Tuned 70% HPA remains leanest (`931.0` desired pod-s, desired REI `0.322`) vs. Soft HPA (`1,275.0`, `0.235`), HW retuned (`1,462.5`, `0.205`), and Holt-Winters (`1,715.5`, `0.175`).
- **Readiness startup deficit is largest on Burst Tuned HPA (+8.6%):** Even at baseline 5 s readiness delay, Tuned 70% HPA spends `+51.0 pod-s` (`+8.6%`) waiting on unready pods during burst scale-out, vs. `+2.7%` for Holt-Winters and `0.0%` for Static-8.
