# Revision campaign analysis

Accepted runs: 155 / 155

## Aggregate means with 95% bootstrap CIs

| dataset | arm | n | err% | pod-s | REI | cost/success | host load1 |
|---|---|---:|---:|---:|---:|---:|---:|
| burst_qos_300s | calibrated_hpa | 5 | 47.48 | 591.0 | 0.269 | 0.1104 | 5.05 |
| burst_qos_300s | holtwinters | 5 | 12.44 | 2222.0 | 0.119 | 0.2466 | 2.84 |
| burst_qos_300s | holtwinters_tuned | 5 | 17.92 | 1402.5 | 0.177 | 0.1660 | 5.44 |
| burst_qos_300s | hpa_target60 | 3 | 53.17 | 498.3 | 0.281 | 0.1038 | 10.87 |
| burst_qos_300s | hpa_target80 | 3 | 45.58 | 627.5 | 0.282 | 0.1109 | 6.99 |
| burst_qos_300s | hpa_tuned_min5 | 3 | 0.00 | 1500.0 | 0.200 | 0.1454 | 0.73 |
| burst_qos_300s | hpa_tuned_min7 | 3 | 0.00 | 2100.0 | 0.143 | 0.2036 | 1.36 |
| burst_qos_300s | static_equal | 3 | 0.00 | 2400.0 | 0.125 | 0.2327 | 1.37 |
| burst_qos_300s | strawman_hpa | 5 | 26.11 | 906.0 | 0.248 | 0.1177 | 3.72 |
| burst_sweep_peak100 | calibrated_hpa | 1 | 64.80 | 547.5 | 0.193 | 0.1323 | 11.24 |
| burst_sweep_peak100 | holtwinters | 1 | 25.64 | 1902.5 | 0.117 | 0.2176 | 9.26 |
| burst_sweep_peak100 | holtwinters_tuned | 1 | 22.03 | 1300.0 | 0.180 | 0.1418 | 1.52 |
| burst_sweep_peak100 | strawman_hpa | 1 | 66.22 | 515.0 | 0.197 | 0.1297 | 13.85 |
| burst_sweep_peak120 | calibrated_hpa | 1 | 47.08 | 635.0 | 0.250 | 0.0909 | 9.02 |
| burst_sweep_peak120 | holtwinters | 1 | 23.96 | 1912.5 | 0.119 | 0.1906 | 4.31 |
| burst_sweep_peak120 | holtwinters_tuned | 1 | 28.49 | 1852.5 | 0.116 | 0.1963 | 6.25 |
| burst_sweep_peak120 | strawman_hpa | 1 | 76.80 | 585.0 | 0.119 | 0.1911 | 7.88 |
| burst_sweep_peak40 | calibrated_hpa | 1 | 0.00 | 810.0 | 0.370 | 0.1089 | 0.40 |
| burst_sweep_peak40 | holtwinters | 1 | 0.00 | 1300.0 | 0.231 | 0.1748 | 1.17 |
| burst_sweep_peak40 | holtwinters_tuned | 1 | 0.00 | 825.0 | 0.364 | 0.1109 | 0.65 |
| burst_sweep_peak40 | strawman_hpa | 1 | 0.00 | 827.5 | 0.363 | 0.1113 | 0.50 |
| burst_sweep_peak60 | calibrated_hpa | 1 | 0.02 | 1057.5 | 0.284 | 0.1191 | 3.46 |
| burst_sweep_peak60 | holtwinters | 1 | 2.28 | 1967.5 | 0.149 | 0.2268 | 7.80 |
| burst_sweep_peak60 | holtwinters_tuned | 1 | 0.34 | 1340.0 | 0.223 | 0.1514 | 2.87 |
| burst_sweep_peak60 | strawman_hpa | 1 | 1.32 | 1055.0 | 0.281 | 0.1204 | 0.34 |
| burst_sweep_peak80 | calibrated_hpa | 1 | 49.24 | 525.0 | 0.290 | 0.1003 | 10.55 |
| burst_sweep_peak80 | holtwinters | 1 | 18.82 | 2297.5 | 0.106 | 0.2744 | 2.25 |
| burst_sweep_peak80 | holtwinters_tuned | 1 | 17.58 | 1305.0 | 0.189 | 0.1535 | 5.37 |
| burst_sweep_peak80 | strawman_hpa | 1 | 53.78 | 490.0 | 0.283 | 0.1028 | 12.83 |
| seasonal_qos_300s | calibrated_hpa | 8 | 0.00 | 908.7 | 0.330 | 0.0606 | 0.78 |
| seasonal_qos_300s | holtwinters | 8 | 0.00 | 1625.3 | 0.187 | 0.1085 | 1.25 |
| seasonal_qos_300s | holtwinters_70 | 3 | 0.00 | 1271.7 | 0.239 | 0.0849 | 1.47 |
| seasonal_qos_300s | holtwinters_period8 | 3 | 0.00 | 2059.2 | 0.147 | 0.1374 | 1.00 |
| seasonal_qos_300s | holtwinters_tuned | 8 | 0.00 | 1361.9 | 0.223 | 0.0909 | 1.48 |
| seasonal_qos_300s | hpa_bounded_scaleup_only | 3 | 0.00 | 1185.0 | 0.253 | 0.0791 | 0.77 |
| seasonal_qos_300s | hpa_scaledown300_only | 3 | 0.00 | 1175.0 | 0.255 | 0.0784 | 0.89 |
| seasonal_qos_300s | hpa_target60 | 3 | 0.00 | 1089.2 | 0.275 | 0.0727 | 0.91 |
| seasonal_qos_300s | hpa_target70_only | 3 | 0.00 | 915.0 | 0.328 | 0.0611 | 0.83 |
| seasonal_qos_300s | hpa_target80 | 3 | 0.00 | 856.7 | 0.351 | 0.0572 | 0.82 |
| seasonal_qos_300s | static_equal | 3 | 0.00 | 1800.0 | 0.167 | 0.1201 | 2.19 |
| seasonal_qos_300s | strawman_hpa | 8 | 0.00 | 1220.6 | 0.246 | 0.0815 | 1.05 |
| seasonal_sweep_peak100 | calibrated_hpa | 1 | 0.00 | 1042.5 | 0.288 | 0.0580 | 0.67 |
| seasonal_sweep_peak100 | holtwinters | 1 | 0.00 | 1700.0 | 0.176 | 0.0945 | 0.85 |
| seasonal_sweep_peak100 | holtwinters_tuned | 1 | 0.00 | 1867.5 | 0.161 | 0.1039 | 1.20 |
| seasonal_sweep_peak100 | strawman_hpa | 1 | 0.00 | 1387.5 | 0.216 | 0.0772 | 1.16 |
| seasonal_sweep_peak120 | calibrated_hpa | 3 | 0.00 | 1210.0 | 0.248 | 0.0577 | 1.73 |
| seasonal_sweep_peak120 | holtwinters | 3 | 0.00 | 2059.2 | 0.147 | 0.0982 | 1.35 |
| seasonal_sweep_peak120 | holtwinters_tuned | 3 | 0.00 | 1860.8 | 0.161 | 0.0887 | 1.30 |
| seasonal_sweep_peak120 | strawman_hpa | 3 | 0.00 | 1728.3 | 0.174 | 0.0824 | 1.07 |
| seasonal_sweep_peak40 | calibrated_hpa | 3 | 0.00 | 646.7 | 0.464 | 0.0719 | 0.49 |
| seasonal_sweep_peak40 | holtwinters | 3 | 0.00 | 1175.8 | 0.265 | 0.1307 | 0.86 |
| seasonal_sweep_peak40 | holtwinters_tuned | 3 | 0.00 | 1240.8 | 0.244 | 0.1379 | 0.91 |
| seasonal_sweep_peak40 | strawman_hpa | 3 | 0.00 | 845.0 | 0.357 | 0.0939 | 0.70 |
| seasonal_sweep_peak60 | calibrated_hpa | 1 | 0.00 | 742.5 | 0.404 | 0.0619 | 0.53 |
| seasonal_sweep_peak60 | holtwinters | 1 | 0.00 | 1582.5 | 0.190 | 0.1320 | 1.48 |
| seasonal_sweep_peak60 | holtwinters_tuned | 1 | 0.00 | 1140.0 | 0.263 | 0.0951 | 0.77 |
| seasonal_sweep_peak60 | strawman_hpa | 1 | 0.00 | 1005.0 | 0.299 | 0.0838 | 0.87 |
| seasonal_sweep_peak80 | calibrated_hpa | 3 | 0.00 | 922.5 | 0.326 | 0.0616 | 0.79 |
| seasonal_sweep_peak80 | holtwinters | 3 | 0.00 | 1650.8 | 0.184 | 0.1102 | 1.09 |
| seasonal_sweep_peak80 | holtwinters_tuned | 3 | 0.00 | 1281.7 | 0.235 | 0.0855 | 0.83 |
| seasonal_sweep_peak80 | strawman_hpa | 3 | 0.00 | 1210.0 | 0.249 | 0.0808 | 0.84 |

## Pairwise Cohen's d (accepted runs only)

| dataset | left | right | metric | d | left mean | right mean |
|---|---|---|---|---:|---:|---:|
| burst_qos_300s | calibrated_hpa | holtwinters | pod_seconds | -11.46 | 591 | 2222 |
| burst_qos_300s | calibrated_hpa | holtwinters | error_rate | 4.68 | 0.4748 | 0.1244 |
| burst_qos_300s | calibrated_hpa | holtwinters | resource_efficiency_index | 4.93 | 0.2686 | 0.1188 |
| burst_qos_300s | calibrated_hpa | holtwinters_tuned | pod_seconds | -6.62 | 591 | 1402 |
| burst_qos_300s | calibrated_hpa | holtwinters_tuned | error_rate | 3.95 | 0.4748 | 0.1792 |
| burst_qos_300s | calibrated_hpa | holtwinters_tuned | resource_efficiency_index | 2.87 | 0.2686 | 0.1768 |
| burst_qos_300s | calibrated_hpa | hpa_target60 | pod_seconds | 0.94 | 591 | 498.3 |
| burst_qos_300s | calibrated_hpa | hpa_target60 | error_rate | -0.65 | 0.4748 | 0.5317 |
| burst_qos_300s | calibrated_hpa | hpa_target60 | resource_efficiency_index | -0.36 | 0.2686 | 0.2814 |
| burst_qos_300s | calibrated_hpa | hpa_target80 | pod_seconds | -0.23 | 591 | 627.5 |
| burst_qos_300s | calibrated_hpa | hpa_target80 | error_rate | 0.22 | 0.4748 | 0.4558 |
| burst_qos_300s | calibrated_hpa | hpa_target80 | resource_efficiency_index | -0.20 | 0.2686 | 0.2824 |
| burst_qos_300s | calibrated_hpa | hpa_tuned_min5 | pod_seconds | -9.54 | 591 | 1500 |
| burst_qos_300s | calibrated_hpa | hpa_tuned_min5 | error_rate | 5.95 | 0.4748 | 0 |
| burst_qos_300s | calibrated_hpa | hpa_tuned_min5 | resource_efficiency_index | 2.04 | 0.2686 | 0.2 |
| burst_qos_300s | calibrated_hpa | hpa_tuned_min7 | pod_seconds | -15.83 | 591 | 2100 |
| burst_qos_300s | calibrated_hpa | hpa_tuned_min7 | error_rate | 5.95 | 0.4748 | 0 |
| burst_qos_300s | calibrated_hpa | hpa_tuned_min7 | resource_efficiency_index | 3.74 | 0.2686 | 0.1429 |
| burst_qos_300s | calibrated_hpa | static_equal | pod_seconds | -18.98 | 591 | 2400 |
| burst_qos_300s | calibrated_hpa | static_equal | error_rate | 5.95 | 0.4748 | 0 |
| burst_qos_300s | calibrated_hpa | static_equal | resource_efficiency_index | 4.27 | 0.2686 | 0.125 |
| burst_qos_300s | calibrated_hpa | strawman_hpa | pod_seconds | -1.62 | 591 | 906 |
| burst_qos_300s | calibrated_hpa | strawman_hpa | error_rate | 1.64 | 0.4748 | 0.2611 |
| burst_qos_300s | calibrated_hpa | strawman_hpa | resource_efficiency_index | 0.63 | 0.2686 | 0.2483 |
| burst_qos_300s | holtwinters | holtwinters_tuned | pod_seconds | 5.57 | 2222 | 1402 |
| burst_qos_300s | holtwinters | holtwinters_tuned | error_rate | -1.34 | 0.1244 | 0.1792 |
| burst_qos_300s | holtwinters | holtwinters_tuned | resource_efficiency_index | -3.70 | 0.1188 | 0.1768 |
| burst_qos_300s | holtwinters | hpa_target60 | pod_seconds | 12.67 | 2222 | 498.3 |
| burst_qos_300s | holtwinters | hpa_target60 | error_rate | -8.10 | 0.1244 | 0.5317 |
| burst_qos_300s | holtwinters | hpa_target60 | resource_efficiency_index | -10.41 | 0.1188 | 0.2814 |
| burst_qos_300s | holtwinters | hpa_target80 | pod_seconds | 8.65 | 2222 | 627.5 |
| burst_qos_300s | holtwinters | hpa_target80 | error_rate | -7.17 | 0.1244 | 0.4558 |
| burst_qos_300s | holtwinters | hpa_target80 | resource_efficiency_index | -2.76 | 0.1188 | 0.2824 |
| burst_qos_300s | holtwinters | hpa_tuned_min5 | pod_seconds | 5.39 | 2222 | 1500 |
| burst_qos_300s | holtwinters | hpa_tuned_min5 | error_rate | 3.70 | 0.1244 | 0 |
| burst_qos_300s | holtwinters | hpa_tuned_min5 | resource_efficiency_index | -8.21 | 0.1188 | 0.2 |
| burst_qos_300s | holtwinters | hpa_tuned_min7 | pod_seconds | 0.91 | 2222 | 2100 |
| burst_qos_300s | holtwinters | hpa_tuned_min7 | error_rate | 3.70 | 0.1244 | 0 |
| burst_qos_300s | holtwinters | hpa_tuned_min7 | resource_efficiency_index | -2.43 | 0.1188 | 0.1429 |
| burst_qos_300s | holtwinters | static_equal | pod_seconds | -1.33 | 2222 | 2400 |
| burst_qos_300s | holtwinters | static_equal | error_rate | 3.70 | 0.1244 | 0 |
| burst_qos_300s | holtwinters | static_equal | resource_efficiency_index | -0.62 | 0.1188 | 0.125 |
| burst_qos_300s | holtwinters | strawman_hpa | pod_seconds | 6.24 | 2222 | 906 |
| burst_qos_300s | holtwinters | strawman_hpa | error_rate | -1.19 | 0.1244 | 0.2611 |
| burst_qos_300s | holtwinters | strawman_hpa | resource_efficiency_index | -8.09 | 0.1188 | 0.2483 |
| burst_qos_300s | holtwinters_tuned | hpa_target60 | pod_seconds | 8.41 | 1402 | 498.3 |
| burst_qos_300s | holtwinters_tuned | hpa_target60 | error_rate | -7.07 | 0.1792 | 0.5317 |
| burst_qos_300s | holtwinters_tuned | hpa_target60 | resource_efficiency_index | -5.40 | 0.1768 | 0.2814 |
| burst_qos_300s | holtwinters_tuned | hpa_target80 | pod_seconds | 4.71 | 1402 | 627.5 |
| burst_qos_300s | holtwinters_tuned | hpa_target80 | error_rate | -6.04 | 0.1792 | 0.4558 |
| burst_qos_300s | holtwinters_tuned | hpa_target80 | resource_efficiency_index | -1.75 | 0.1768 | 0.2824 |
| burst_qos_300s | holtwinters_tuned | hpa_tuned_min5 | pod_seconds | -0.93 | 1402 | 1500 |
| burst_qos_300s | holtwinters_tuned | hpa_tuned_min5 | error_rate | 5.43 | 0.1792 | 0 |
| burst_qos_300s | holtwinters_tuned | hpa_tuned_min5 | resource_efficiency_index | -1.54 | 0.1768 | 0.2 |
| burst_qos_300s | holtwinters_tuned | hpa_tuned_min7 | pod_seconds | -6.66 | 1402 | 2100 |
| burst_qos_300s | holtwinters_tuned | hpa_tuned_min7 | error_rate | 5.43 | 0.1792 | 0 |
| burst_qos_300s | holtwinters_tuned | hpa_tuned_min7 | resource_efficiency_index | 2.24 | 0.1768 | 0.1429 |
| burst_qos_300s | holtwinters_tuned | static_equal | pod_seconds | -9.52 | 1402 | 2400 |
| burst_qos_300s | holtwinters_tuned | static_equal | error_rate | 5.43 | 0.1792 | 0 |
| burst_qos_300s | holtwinters_tuned | static_equal | resource_efficiency_index | 3.42 | 0.1768 | 0.125 |
| burst_qos_300s | holtwinters_tuned | strawman_hpa | pod_seconds | 2.51 | 1402 | 906 |
| burst_qos_300s | holtwinters_tuned | strawman_hpa | error_rate | -0.72 | 0.1792 | 0.2611 |
| burst_qos_300s | holtwinters_tuned | strawman_hpa | resource_efficiency_index | -3.80 | 0.1768 | 0.2483 |
| burst_qos_300s | hpa_target60 | hpa_target80 | pod_seconds | -0.82 | 498.3 | 627.5 |
| burst_qos_300s | hpa_target60 | hpa_target80 | error_rate | 1.26 | 0.5317 | 0.4558 |
| burst_qos_300s | hpa_target60 | hpa_target80 | resource_efficiency_index | -0.01 | 0.2814 | 0.2824 |
| burst_qos_300s | hpa_target60 | hpa_tuned_min5 | pod_seconds | -34.02 | 498.3 | 1500 |
| burst_qos_300s | hpa_target60 | hpa_tuned_min5 | error_rate | 11.62 | 0.5317 | 0 |
| burst_qos_300s | hpa_target60 | hpa_tuned_min5 | resource_efficiency_index | 5.50 | 0.2814 | 0.2 |
| burst_qos_300s | hpa_target60 | hpa_tuned_min7 | pod_seconds | -54.41 | 498.3 | 2100 |
| burst_qos_300s | hpa_target60 | hpa_tuned_min7 | error_rate | 11.62 | 0.5317 | 0 |
| burst_qos_300s | hpa_target60 | hpa_tuned_min7 | resource_efficiency_index | 9.36 | 0.2814 | 0.1429 |
| burst_qos_300s | hpa_target60 | static_equal | pod_seconds | -64.60 | 498.3 | 2400 |
| burst_qos_300s | hpa_target60 | static_equal | error_rate | 11.62 | 0.5317 | 0 |
| burst_qos_300s | hpa_target60 | static_equal | resource_efficiency_index | 10.56 | 0.2814 | 0.125 |
| burst_qos_300s | hpa_target60 | strawman_hpa | pod_seconds | -1.99 | 498.3 | 906 |
| burst_qos_300s | hpa_target60 | strawman_hpa | error_rate | 2.03 | 0.5317 | 0.2611 |
| burst_qos_300s | hpa_target60 | strawman_hpa | resource_efficiency_index | 1.68 | 0.2814 | 0.2483 |
| burst_qos_300s | hpa_target80 | hpa_tuned_min5 | pod_seconds | -5.62 | 627.5 | 1500 |
| burst_qos_300s | hpa_target80 | hpa_tuned_min5 | error_rate | 11.72 | 0.4558 | 0 |
| burst_qos_300s | hpa_target80 | hpa_tuned_min5 | resource_efficiency_index | 1.15 | 0.2824 | 0.2 |
| burst_qos_300s | hpa_target80 | hpa_tuned_min7 | pod_seconds | -9.48 | 627.5 | 2100 |
| burst_qos_300s | hpa_target80 | hpa_tuned_min7 | error_rate | 11.72 | 0.4558 | 0 |
| burst_qos_300s | hpa_target80 | hpa_tuned_min7 | resource_efficiency_index | 1.95 | 0.2824 | 0.1429 |
| burst_qos_300s | hpa_target80 | static_equal | pod_seconds | -11.41 | 627.5 | 2400 |
| burst_qos_300s | hpa_target80 | static_equal | error_rate | 11.72 | 0.4558 | 0 |
| burst_qos_300s | hpa_target80 | static_equal | resource_efficiency_index | 2.20 | 0.2824 | 0.125 |
| burst_qos_300s | hpa_target80 | strawman_hpa | pod_seconds | -1.16 | 627.5 | 906 |
| burst_qos_300s | hpa_target80 | strawman_hpa | error_rate | 1.48 | 0.4558 | 0.2611 |
| burst_qos_300s | hpa_target80 | strawman_hpa | resource_efficiency_index | 0.56 | 0.2824 | 0.2483 |
| burst_qos_300s | hpa_tuned_min5 | hpa_tuned_min7 | pod_seconds | nan | 1500 | 2100 |
| burst_qos_300s | hpa_tuned_min5 | hpa_tuned_min7 | error_rate | nan | 0 | 0 |
| burst_qos_300s | hpa_tuned_min5 | hpa_tuned_min7 | resource_efficiency_index | 2377284075140257.50 | 0.2 | 0.1429 |
| burst_qos_300s | hpa_tuned_min5 | static_equal | pod_seconds | nan | 1500 | 2400 |
| burst_qos_300s | hpa_tuned_min5 | static_equal | error_rate | nan | 0 | 0 |
| burst_qos_300s | hpa_tuned_min5 | static_equal | resource_efficiency_index | 3120185348621587.00 | 0.2 | 0.125 |
| burst_qos_300s | hpa_tuned_min5 | strawman_hpa | pod_seconds | 2.92 | 1500 | 906 |
| burst_qos_300s | hpa_tuned_min5 | strawman_hpa | error_rate | -2.04 | 0 | 0.2611 |
| burst_qos_300s | hpa_tuned_min5 | strawman_hpa | resource_efficiency_index | -3.09 | 0.2 | 0.2483 |
| burst_qos_300s | hpa_tuned_min7 | static_equal | pod_seconds | nan | 2100 | 2400 |
| burst_qos_300s | hpa_tuned_min7 | static_equal | error_rate | nan | 0 | 0 |
| burst_qos_300s | hpa_tuned_min7 | static_equal | resource_efficiency_index | nan | 0.1429 | 0.125 |
| burst_qos_300s | hpa_tuned_min7 | strawman_hpa | pod_seconds | 5.87 | 2100 | 906 |
| burst_qos_300s | hpa_tuned_min7 | strawman_hpa | error_rate | -2.04 | 0 | 0.2611 |
| burst_qos_300s | hpa_tuned_min7 | strawman_hpa | resource_efficiency_index | -6.75 | 0.1429 | 0.2483 |
| burst_qos_300s | static_equal | strawman_hpa | pod_seconds | 7.35 | 2400 | 906 |
| burst_qos_300s | static_equal | strawman_hpa | error_rate | -2.04 | 0 | 0.2611 |
| burst_qos_300s | static_equal | strawman_hpa | resource_efficiency_index | -7.89 | 0.125 | 0.2483 |
| burst_sweep_peak100 | calibrated_hpa | holtwinters | pod_seconds | nan | 547.5 | 1902 |
| burst_sweep_peak100 | calibrated_hpa | holtwinters | error_rate | nan | 0.648 | 0.2564 |
| burst_sweep_peak100 | calibrated_hpa | holtwinters | resource_efficiency_index | nan | 0.1929 | 0.1172 |
| burst_sweep_peak100 | calibrated_hpa | holtwinters_tuned | pod_seconds | nan | 547.5 | 1300 |
| burst_sweep_peak100 | calibrated_hpa | holtwinters_tuned | error_rate | nan | 0.648 | 0.2203 |
| burst_sweep_peak100 | calibrated_hpa | holtwinters_tuned | resource_efficiency_index | nan | 0.1929 | 0.1799 |
| burst_sweep_peak100 | calibrated_hpa | strawman_hpa | pod_seconds | nan | 547.5 | 515 |
| burst_sweep_peak100 | calibrated_hpa | strawman_hpa | error_rate | nan | 0.648 | 0.6622 |
| burst_sweep_peak100 | calibrated_hpa | strawman_hpa | resource_efficiency_index | nan | 0.1929 | 0.1968 |
| burst_sweep_peak100 | holtwinters | holtwinters_tuned | pod_seconds | nan | 1902 | 1300 |
| burst_sweep_peak100 | holtwinters | holtwinters_tuned | error_rate | nan | 0.2564 | 0.2203 |
| burst_sweep_peak100 | holtwinters | holtwinters_tuned | resource_efficiency_index | nan | 0.1172 | 0.1799 |
| burst_sweep_peak100 | holtwinters | strawman_hpa | pod_seconds | nan | 1902 | 515 |
| burst_sweep_peak100 | holtwinters | strawman_hpa | error_rate | nan | 0.2564 | 0.6622 |
| burst_sweep_peak100 | holtwinters | strawman_hpa | resource_efficiency_index | nan | 0.1172 | 0.1968 |
| burst_sweep_peak100 | holtwinters_tuned | strawman_hpa | pod_seconds | nan | 1300 | 515 |
| burst_sweep_peak100 | holtwinters_tuned | strawman_hpa | error_rate | nan | 0.2203 | 0.6622 |
| burst_sweep_peak100 | holtwinters_tuned | strawman_hpa | resource_efficiency_index | nan | 0.1799 | 0.1968 |
| burst_sweep_peak120 | calibrated_hpa | holtwinters | pod_seconds | nan | 635 | 1912 |
| burst_sweep_peak120 | calibrated_hpa | holtwinters | error_rate | nan | 0.4708 | 0.2396 |
| burst_sweep_peak120 | calibrated_hpa | holtwinters | resource_efficiency_index | nan | 0.25 | 0.1193 |
| burst_sweep_peak120 | calibrated_hpa | holtwinters_tuned | pod_seconds | nan | 635 | 1852 |
| burst_sweep_peak120 | calibrated_hpa | holtwinters_tuned | error_rate | nan | 0.4708 | 0.2849 |
| burst_sweep_peak120 | calibrated_hpa | holtwinters_tuned | resource_efficiency_index | nan | 0.25 | 0.1158 |
| burst_sweep_peak120 | calibrated_hpa | strawman_hpa | pod_seconds | nan | 635 | 585 |
| burst_sweep_peak120 | calibrated_hpa | strawman_hpa | error_rate | nan | 0.4708 | 0.768 |
| burst_sweep_peak120 | calibrated_hpa | strawman_hpa | resource_efficiency_index | nan | 0.25 | 0.119 |
| burst_sweep_peak120 | holtwinters | holtwinters_tuned | pod_seconds | nan | 1912 | 1852 |
| burst_sweep_peak120 | holtwinters | holtwinters_tuned | error_rate | nan | 0.2396 | 0.2849 |
| burst_sweep_peak120 | holtwinters | holtwinters_tuned | resource_efficiency_index | nan | 0.1193 | 0.1158 |
| burst_sweep_peak120 | holtwinters | strawman_hpa | pod_seconds | nan | 1912 | 585 |
| burst_sweep_peak120 | holtwinters | strawman_hpa | error_rate | nan | 0.2396 | 0.768 |
| burst_sweep_peak120 | holtwinters | strawman_hpa | resource_efficiency_index | nan | 0.1193 | 0.119 |
| burst_sweep_peak120 | holtwinters_tuned | strawman_hpa | pod_seconds | nan | 1852 | 585 |
| burst_sweep_peak120 | holtwinters_tuned | strawman_hpa | error_rate | nan | 0.2849 | 0.768 |
| burst_sweep_peak120 | holtwinters_tuned | strawman_hpa | resource_efficiency_index | nan | 0.1158 | 0.119 |
| burst_sweep_peak40 | calibrated_hpa | holtwinters | pod_seconds | nan | 810 | 1300 |
| burst_sweep_peak40 | calibrated_hpa | holtwinters | error_rate | nan | 0 | 0 |
| burst_sweep_peak40 | calibrated_hpa | holtwinters | resource_efficiency_index | nan | 0.3704 | 0.2308 |
| burst_sweep_peak40 | calibrated_hpa | holtwinters_tuned | pod_seconds | nan | 810 | 825 |
| burst_sweep_peak40 | calibrated_hpa | holtwinters_tuned | error_rate | nan | 0 | 0 |
| burst_sweep_peak40 | calibrated_hpa | holtwinters_tuned | resource_efficiency_index | nan | 0.3704 | 0.3636 |
| burst_sweep_peak40 | calibrated_hpa | strawman_hpa | pod_seconds | nan | 810 | 827.5 |
| burst_sweep_peak40 | calibrated_hpa | strawman_hpa | error_rate | nan | 0 | 0 |
| burst_sweep_peak40 | calibrated_hpa | strawman_hpa | resource_efficiency_index | nan | 0.3704 | 0.3625 |
| burst_sweep_peak40 | holtwinters | holtwinters_tuned | pod_seconds | nan | 1300 | 825 |
| burst_sweep_peak40 | holtwinters | holtwinters_tuned | error_rate | nan | 0 | 0 |
| burst_sweep_peak40 | holtwinters | holtwinters_tuned | resource_efficiency_index | nan | 0.2308 | 0.3636 |
| burst_sweep_peak40 | holtwinters | strawman_hpa | pod_seconds | nan | 1300 | 827.5 |
| burst_sweep_peak40 | holtwinters | strawman_hpa | error_rate | nan | 0 | 0 |
| burst_sweep_peak40 | holtwinters | strawman_hpa | resource_efficiency_index | nan | 0.2308 | 0.3625 |
| burst_sweep_peak40 | holtwinters_tuned | strawman_hpa | pod_seconds | nan | 825 | 827.5 |
| burst_sweep_peak40 | holtwinters_tuned | strawman_hpa | error_rate | nan | 0 | 0 |
| burst_sweep_peak40 | holtwinters_tuned | strawman_hpa | resource_efficiency_index | nan | 0.3636 | 0.3625 |
| burst_sweep_peak60 | calibrated_hpa | holtwinters | pod_seconds | nan | 1057 | 1967 |
| burst_sweep_peak60 | calibrated_hpa | holtwinters | error_rate | nan | 0.0002253 | 0.02275 |
| burst_sweep_peak60 | calibrated_hpa | holtwinters | resource_efficiency_index | nan | 0.2836 | 0.149 |
| burst_sweep_peak60 | calibrated_hpa | holtwinters_tuned | pod_seconds | nan | 1057 | 1340 |
| burst_sweep_peak60 | calibrated_hpa | holtwinters_tuned | error_rate | nan | 0.0002253 | 0.003379 |
| burst_sweep_peak60 | calibrated_hpa | holtwinters_tuned | resource_efficiency_index | nan | 0.2836 | 0.2231 |
| burst_sweep_peak60 | calibrated_hpa | strawman_hpa | pod_seconds | nan | 1057 | 1055 |
| burst_sweep_peak60 | calibrated_hpa | strawman_hpa | error_rate | nan | 0.0002253 | 0.01318 |
| burst_sweep_peak60 | calibrated_hpa | strawman_hpa | resource_efficiency_index | nan | 0.2836 | 0.2806 |
| burst_sweep_peak60 | holtwinters | holtwinters_tuned | pod_seconds | nan | 1967 | 1340 |
| burst_sweep_peak60 | holtwinters | holtwinters_tuned | error_rate | nan | 0.02275 | 0.003379 |
| burst_sweep_peak60 | holtwinters | holtwinters_tuned | resource_efficiency_index | nan | 0.149 | 0.2231 |
| burst_sweep_peak60 | holtwinters | strawman_hpa | pod_seconds | nan | 1967 | 1055 |
| burst_sweep_peak60 | holtwinters | strawman_hpa | error_rate | nan | 0.02275 | 0.01318 |
| burst_sweep_peak60 | holtwinters | strawman_hpa | resource_efficiency_index | nan | 0.149 | 0.2806 |
| burst_sweep_peak60 | holtwinters_tuned | strawman_hpa | pod_seconds | nan | 1340 | 1055 |
| burst_sweep_peak60 | holtwinters_tuned | strawman_hpa | error_rate | nan | 0.003379 | 0.01318 |
| burst_sweep_peak60 | holtwinters_tuned | strawman_hpa | resource_efficiency_index | nan | 0.2231 | 0.2806 |
| burst_sweep_peak80 | calibrated_hpa | holtwinters | pod_seconds | nan | 525 | 2297 |
| burst_sweep_peak80 | calibrated_hpa | holtwinters | error_rate | nan | 0.4924 | 0.1882 |
| burst_sweep_peak80 | calibrated_hpa | holtwinters | resource_efficiency_index | nan | 0.2901 | 0.106 |
| burst_sweep_peak80 | calibrated_hpa | holtwinters_tuned | pod_seconds | nan | 525 | 1305 |
| burst_sweep_peak80 | calibrated_hpa | holtwinters_tuned | error_rate | nan | 0.4924 | 0.1758 |
| burst_sweep_peak80 | calibrated_hpa | holtwinters_tuned | resource_efficiency_index | nan | 0.2901 | 0.1895 |
| burst_sweep_peak80 | calibrated_hpa | strawman_hpa | pod_seconds | nan | 525 | 490 |
| burst_sweep_peak80 | calibrated_hpa | strawman_hpa | error_rate | nan | 0.4924 | 0.5378 |
| burst_sweep_peak80 | calibrated_hpa | strawman_hpa | resource_efficiency_index | nan | 0.2901 | 0.283 |
| burst_sweep_peak80 | holtwinters | holtwinters_tuned | pod_seconds | nan | 2297 | 1305 |
| burst_sweep_peak80 | holtwinters | holtwinters_tuned | error_rate | nan | 0.1882 | 0.1758 |
| burst_sweep_peak80 | holtwinters | holtwinters_tuned | resource_efficiency_index | nan | 0.106 | 0.1895 |
| burst_sweep_peak80 | holtwinters | strawman_hpa | pod_seconds | nan | 2297 | 490 |
| burst_sweep_peak80 | holtwinters | strawman_hpa | error_rate | nan | 0.1882 | 0.5378 |
| burst_sweep_peak80 | holtwinters | strawman_hpa | resource_efficiency_index | nan | 0.106 | 0.283 |
| burst_sweep_peak80 | holtwinters_tuned | strawman_hpa | pod_seconds | nan | 1305 | 490 |
| burst_sweep_peak80 | holtwinters_tuned | strawman_hpa | error_rate | nan | 0.1758 | 0.5378 |
| burst_sweep_peak80 | holtwinters_tuned | strawman_hpa | resource_efficiency_index | nan | 0.1895 | 0.283 |
| seasonal_qos_300s | calibrated_hpa | holtwinters | pod_seconds | -5.28 | 908.7 | 1625 |
| seasonal_qos_300s | calibrated_hpa | holtwinters | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | calibrated_hpa | holtwinters | resource_efficiency_index | 8.67 | 0.3305 | 0.1867 |
| seasonal_qos_300s | calibrated_hpa | holtwinters_70 | pod_seconds | -4.21 | 908.7 | 1272 |
| seasonal_qos_300s | calibrated_hpa | holtwinters_70 | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | calibrated_hpa | holtwinters_70 | resource_efficiency_index | 5.00 | 0.3305 | 0.2388 |
| seasonal_qos_300s | calibrated_hpa | holtwinters_period8 | pod_seconds | -10.55 | 908.7 | 2059 |
| seasonal_qos_300s | calibrated_hpa | holtwinters_period8 | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | calibrated_hpa | holtwinters_period8 | resource_efficiency_index | 14.18 | 0.3305 | 0.1469 |
| seasonal_qos_300s | calibrated_hpa | holtwinters_tuned | pod_seconds | -3.78 | 908.7 | 1362 |
| seasonal_qos_300s | calibrated_hpa | holtwinters_tuned | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | calibrated_hpa | holtwinters_tuned | resource_efficiency_index | 5.27 | 0.3305 | 0.2231 |
| seasonal_qos_300s | calibrated_hpa | hpa_bounded_scaleup_only | pod_seconds | -9.59 | 908.7 | 1185 |
| seasonal_qos_300s | calibrated_hpa | hpa_bounded_scaleup_only | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | calibrated_hpa | hpa_bounded_scaleup_only | resource_efficiency_index | 7.51 | 0.3305 | 0.2532 |
| seasonal_qos_300s | calibrated_hpa | hpa_scaledown300_only | pod_seconds | -9.15 | 908.7 | 1175 |
| seasonal_qos_300s | calibrated_hpa | hpa_scaledown300_only | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | calibrated_hpa | hpa_scaledown300_only | resource_efficiency_index | 7.27 | 0.3305 | 0.2554 |
| seasonal_qos_300s | calibrated_hpa | hpa_target60 | pod_seconds | -6.19 | 908.7 | 1089 |
| seasonal_qos_300s | calibrated_hpa | hpa_target60 | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | calibrated_hpa | hpa_target60 | resource_efficiency_index | 5.29 | 0.3305 | 0.2755 |
| seasonal_qos_300s | calibrated_hpa | hpa_target70_only | pod_seconds | -0.19 | 908.7 | 915 |
| seasonal_qos_300s | calibrated_hpa | hpa_target70_only | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | calibrated_hpa | hpa_target70_only | resource_efficiency_index | 0.18 | 0.3305 | 0.3283 |
| seasonal_qos_300s | calibrated_hpa | hpa_target80 | pod_seconds | 1.58 | 908.7 | 856.7 |
| seasonal_qos_300s | calibrated_hpa | hpa_target80 | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | calibrated_hpa | hpa_target80 | resource_efficiency_index | -1.63 | 0.3305 | 0.3506 |
| seasonal_qos_300s | calibrated_hpa | static_equal | pod_seconds | -31.90 | 908.7 | 1800 |
| seasonal_qos_300s | calibrated_hpa | static_equal | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | calibrated_hpa | static_equal | resource_efficiency_index | 16.10 | 0.3305 | 0.1667 |
| seasonal_qos_300s | calibrated_hpa | strawman_hpa | pod_seconds | -7.89 | 908.7 | 1221 |
| seasonal_qos_300s | calibrated_hpa | strawman_hpa | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | calibrated_hpa | strawman_hpa | resource_efficiency_index | 8.16 | 0.3305 | 0.2461 |
| seasonal_qos_300s | holtwinters | holtwinters_70 | pod_seconds | 1.90 | 1625 | 1272 |
| seasonal_qos_300s | holtwinters | holtwinters_70 | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | holtwinters | holtwinters_70 | resource_efficiency_index | -2.21 | 0.1867 | 0.2388 |
| seasonal_qos_300s | holtwinters | holtwinters_period8 | pod_seconds | -2.20 | 1625 | 2059 |
| seasonal_qos_300s | holtwinters | holtwinters_period8 | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | holtwinters | holtwinters_period8 | resource_efficiency_index | 2.02 | 0.1867 | 0.1469 |
| seasonal_qos_300s | holtwinters | holtwinters_tuned | pod_seconds | 1.48 | 1625 | 1362 |
| seasonal_qos_300s | holtwinters | holtwinters_tuned | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | holtwinters | holtwinters_tuned | resource_efficiency_index | -1.54 | 0.1867 | 0.2231 |
| seasonal_qos_300s | holtwinters | hpa_bounded_scaleup_only | pod_seconds | 2.64 | 1625 | 1185 |
| seasonal_qos_300s | holtwinters | hpa_bounded_scaleup_only | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | holtwinters | hpa_bounded_scaleup_only | resource_efficiency_index | -3.68 | 0.1867 | 0.2532 |
| seasonal_qos_300s | holtwinters | hpa_scaledown300_only | pod_seconds | 2.70 | 1625 | 1175 |
| seasonal_qos_300s | holtwinters | hpa_scaledown300_only | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | holtwinters | hpa_scaledown300_only | resource_efficiency_index | -3.80 | 0.1867 | 0.2554 |
| seasonal_qos_300s | holtwinters | hpa_target60 | pod_seconds | 3.21 | 1625 | 1089 |
| seasonal_qos_300s | holtwinters | hpa_target60 | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | holtwinters | hpa_target60 | resource_efficiency_index | -4.90 | 0.1867 | 0.2755 |
| seasonal_qos_300s | holtwinters | hpa_target70_only | pod_seconds | 4.23 | 1625 | 915 |
| seasonal_qos_300s | holtwinters | hpa_target70_only | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | holtwinters | hpa_target70_only | resource_efficiency_index | -7.35 | 0.1867 | 0.3283 |
| seasonal_qos_300s | holtwinters | hpa_target80 | pod_seconds | 4.58 | 1625 | 856.7 |
| seasonal_qos_300s | holtwinters | hpa_target80 | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | holtwinters | hpa_target80 | resource_efficiency_index | -8.48 | 0.1867 | 0.3506 |
| seasonal_qos_300s | holtwinters | static_equal | pod_seconds | -1.05 | 1625 | 1800 |
| seasonal_qos_300s | holtwinters | static_equal | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | holtwinters | static_equal | resource_efficiency_index | 1.11 | 0.1867 | 0.1667 |
| seasonal_qos_300s | holtwinters | strawman_hpa | pod_seconds | 2.94 | 1625 | 1221 |
| seasonal_qos_300s | holtwinters | strawman_hpa | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | holtwinters | strawman_hpa | resource_efficiency_index | -3.77 | 0.1867 | 0.2461 |
| seasonal_qos_300s | holtwinters_70 | holtwinters_period8 | pod_seconds | -3.94 | 1272 | 2059 |
| seasonal_qos_300s | holtwinters_70 | holtwinters_period8 | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | holtwinters_70 | holtwinters_period8 | resource_efficiency_index | 3.56 | 0.2388 | 0.1469 |
| seasonal_qos_300s | holtwinters_70 | holtwinters_tuned | pod_seconds | -0.54 | 1272 | 1362 |
| seasonal_qos_300s | holtwinters_70 | holtwinters_tuned | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | holtwinters_70 | holtwinters_tuned | resource_efficiency_index | 0.57 | 0.2388 | 0.2231 |
| seasonal_qos_300s | holtwinters_70 | hpa_bounded_scaleup_only | pod_seconds | 0.71 | 1272 | 1185 |
| seasonal_qos_300s | holtwinters_70 | hpa_bounded_scaleup_only | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | holtwinters_70 | hpa_bounded_scaleup_only | resource_efficiency_index | -0.63 | 0.2388 | 0.2532 |
| seasonal_qos_300s | holtwinters_70 | hpa_scaledown300_only | pod_seconds | 0.79 | 1272 | 1175 |
| seasonal_qos_300s | holtwinters_70 | hpa_scaledown300_only | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | holtwinters_70 | hpa_scaledown300_only | resource_efficiency_index | -0.72 | 0.2388 | 0.2554 |
| seasonal_qos_300s | holtwinters_70 | hpa_target60 | pod_seconds | 1.49 | 1272 | 1089 |
| seasonal_qos_300s | holtwinters_70 | hpa_target60 | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | holtwinters_70 | hpa_target60 | resource_efficiency_index | -1.59 | 0.2388 | 0.2755 |
| seasonal_qos_300s | holtwinters_70 | hpa_target70_only | pod_seconds | 2.84 | 1272 | 915 |
| seasonal_qos_300s | holtwinters_70 | hpa_target70_only | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | holtwinters_70 | hpa_target70_only | resource_efficiency_index | -3.57 | 0.2388 | 0.3283 |
| seasonal_qos_300s | holtwinters_70 | hpa_target80 | pod_seconds | 3.32 | 1272 | 856.7 |
| seasonal_qos_300s | holtwinters_70 | hpa_target80 | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | holtwinters_70 | hpa_target80 | resource_efficiency_index | -4.44 | 0.2388 | 0.3506 |
| seasonal_qos_300s | holtwinters_70 | static_equal | pod_seconds | -4.32 | 1272 | 1800 |
| seasonal_qos_300s | holtwinters_70 | static_equal | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | holtwinters_70 | static_equal | resource_efficiency_index | 3.16 | 0.2388 | 0.1667 |
| seasonal_qos_300s | holtwinters_70 | strawman_hpa | pod_seconds | 0.56 | 1272 | 1221 |
| seasonal_qos_300s | holtwinters_70 | strawman_hpa | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | holtwinters_70 | strawman_hpa | resource_efficiency_index | -0.42 | 0.2388 | 0.2461 |
| seasonal_qos_300s | holtwinters_period8 | holtwinters_tuned | pod_seconds | 3.86 | 2059 | 1362 |
| seasonal_qos_300s | holtwinters_period8 | holtwinters_tuned | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | holtwinters_period8 | holtwinters_tuned | resource_efficiency_index | -3.09 | 0.1469 | 0.2231 |
| seasonal_qos_300s | holtwinters_period8 | hpa_bounded_scaleup_only | pod_seconds | 5.51 | 2059 | 1185 |
| seasonal_qos_300s | holtwinters_period8 | hpa_bounded_scaleup_only | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | holtwinters_period8 | hpa_bounded_scaleup_only | resource_efficiency_index | -8.70 | 0.1469 | 0.2532 |
| seasonal_qos_300s | holtwinters_period8 | hpa_scaledown300_only | pod_seconds | 5.57 | 2059 | 1175 |
| seasonal_qos_300s | holtwinters_period8 | hpa_scaledown300_only | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | holtwinters_period8 | hpa_scaledown300_only | resource_efficiency_index | -8.82 | 0.1469 | 0.2554 |
| seasonal_qos_300s | holtwinters_period8 | hpa_target60 | pod_seconds | 6.11 | 2059 | 1089 |
| seasonal_qos_300s | holtwinters_period8 | hpa_target60 | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | holtwinters_period8 | hpa_target60 | resource_efficiency_index | -10.36 | 0.1469 | 0.2755 |
| seasonal_qos_300s | holtwinters_period8 | hpa_target70_only | pod_seconds | 7.12 | 2059 | 915 |
| seasonal_qos_300s | holtwinters_period8 | hpa_target70_only | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | holtwinters_period8 | hpa_target70_only | resource_efficiency_index | -11.47 | 0.1469 | 0.3283 |
| seasonal_qos_300s | holtwinters_period8 | hpa_target80 | pod_seconds | 7.50 | 2059 | 856.7 |
| seasonal_qos_300s | holtwinters_period8 | hpa_target80 | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | holtwinters_period8 | hpa_target80 | resource_efficiency_index | -12.73 | 0.1469 | 0.3506 |
| seasonal_qos_300s | holtwinters_period8 | static_equal | pod_seconds | 1.64 | 2059 | 1800 |
| seasonal_qos_300s | holtwinters_period8 | static_equal | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | holtwinters_period8 | static_equal | resource_efficiency_index | -1.65 | 0.1469 | 0.1667 |
| seasonal_qos_300s | holtwinters_period8 | strawman_hpa | pod_seconds | 7.42 | 2059 | 1221 |
| seasonal_qos_300s | holtwinters_period8 | strawman_hpa | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | holtwinters_period8 | strawman_hpa | resource_efficiency_index | -8.81 | 0.1469 | 0.2461 |
| seasonal_qos_300s | holtwinters_tuned | hpa_bounded_scaleup_only | pod_seconds | 1.20 | 1362 | 1185 |
| seasonal_qos_300s | holtwinters_tuned | hpa_bounded_scaleup_only | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | holtwinters_tuned | hpa_bounded_scaleup_only | resource_efficiency_index | -1.29 | 0.2231 | 0.2532 |
| seasonal_qos_300s | holtwinters_tuned | hpa_scaledown300_only | pod_seconds | 1.27 | 1362 | 1175 |
| seasonal_qos_300s | holtwinters_tuned | hpa_scaledown300_only | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | holtwinters_tuned | hpa_scaledown300_only | resource_efficiency_index | -1.38 | 0.2231 | 0.2554 |
| seasonal_qos_300s | holtwinters_tuned | hpa_target60 | pod_seconds | 1.85 | 1362 | 1089 |
| seasonal_qos_300s | holtwinters_tuned | hpa_target60 | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | holtwinters_tuned | hpa_target60 | resource_efficiency_index | -2.24 | 0.2231 | 0.2755 |
| seasonal_qos_300s | holtwinters_tuned | hpa_target70_only | pod_seconds | 3.02 | 1362 | 915 |
| seasonal_qos_300s | holtwinters_tuned | hpa_target70_only | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | holtwinters_tuned | hpa_target70_only | resource_efficiency_index | -4.33 | 0.2231 | 0.3283 |
| seasonal_qos_300s | holtwinters_tuned | hpa_target80 | pod_seconds | 3.42 | 1362 | 856.7 |
| seasonal_qos_300s | holtwinters_tuned | hpa_target80 | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | holtwinters_tuned | hpa_target80 | resource_efficiency_index | -5.24 | 0.2231 | 0.3506 |
| seasonal_qos_300s | holtwinters_tuned | static_equal | pod_seconds | -2.98 | 1362 | 1800 |
| seasonal_qos_300s | holtwinters_tuned | static_equal | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | holtwinters_tuned | static_equal | resource_efficiency_index | 2.42 | 0.2231 | 0.1667 |
| seasonal_qos_300s | holtwinters_tuned | strawman_hpa | pod_seconds | 1.16 | 1362 | 1221 |
| seasonal_qos_300s | holtwinters_tuned | strawman_hpa | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | holtwinters_tuned | strawman_hpa | resource_efficiency_index | -1.17 | 0.2231 | 0.2461 |
| seasonal_qos_300s | hpa_bounded_scaleup_only | hpa_scaledown300_only | pod_seconds | 0.62 | 1185 | 1175 |
| seasonal_qos_300s | hpa_bounded_scaleup_only | hpa_scaledown300_only | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | hpa_bounded_scaleup_only | hpa_scaledown300_only | resource_efficiency_index | -0.62 | 0.2532 | 0.2554 |
| seasonal_qos_300s | hpa_bounded_scaleup_only | hpa_target60 | pod_seconds | 5.87 | 1185 | 1089 |
| seasonal_qos_300s | hpa_bounded_scaleup_only | hpa_target60 | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | hpa_bounded_scaleup_only | hpa_target60 | resource_efficiency_index | -5.76 | 0.2532 | 0.2755 |
| seasonal_qos_300s | hpa_bounded_scaleup_only | hpa_target70_only | pod_seconds | 9.00 | 1185 | 915 |
| seasonal_qos_300s | hpa_bounded_scaleup_only | hpa_target70_only | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | hpa_bounded_scaleup_only | hpa_target70_only | resource_efficiency_index | -7.13 | 0.2532 | 0.3283 |
| seasonal_qos_300s | hpa_bounded_scaleup_only | hpa_target80 | pod_seconds | 11.49 | 1185 | 856.7 |
| seasonal_qos_300s | hpa_bounded_scaleup_only | hpa_target80 | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | hpa_bounded_scaleup_only | hpa_target80 | resource_efficiency_index | -8.99 | 0.2532 | 0.3506 |
| seasonal_qos_300s | hpa_bounded_scaleup_only | static_equal | pod_seconds | -57.98 | 1185 | 1800 |
| seasonal_qos_300s | hpa_bounded_scaleup_only | static_equal | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | hpa_bounded_scaleup_only | static_equal | resource_efficiency_index | 38.17 | 0.2532 | 0.1667 |
| seasonal_qos_300s | hpa_bounded_scaleup_only | strawman_hpa | pod_seconds | -0.86 | 1185 | 1221 |
| seasonal_qos_300s | hpa_bounded_scaleup_only | strawman_hpa | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | hpa_bounded_scaleup_only | strawman_hpa | resource_efficiency_index | 0.88 | 0.2532 | 0.2461 |
| seasonal_qos_300s | hpa_scaledown300_only | hpa_target60 | pod_seconds | 4.92 | 1175 | 1089 |
| seasonal_qos_300s | hpa_scaledown300_only | hpa_target60 | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | hpa_scaledown300_only | hpa_target60 | resource_efficiency_index | -4.88 | 0.2554 | 0.2755 |
| seasonal_qos_300s | hpa_scaledown300_only | hpa_target70_only | pod_seconds | 8.49 | 1175 | 915 |
| seasonal_qos_300s | hpa_scaledown300_only | hpa_target70_only | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | hpa_scaledown300_only | hpa_target70_only | resource_efficiency_index | -6.86 | 0.2554 | 0.3283 |
| seasonal_qos_300s | hpa_scaledown300_only | hpa_target80 | pod_seconds | 10.89 | 1175 | 856.7 |
| seasonal_qos_300s | hpa_scaledown300_only | hpa_target80 | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | hpa_scaledown300_only | hpa_target80 | resource_efficiency_index | -8.72 | 0.2554 | 0.3506 |
| seasonal_qos_300s | hpa_scaledown300_only | static_equal | pod_seconds | -51.03 | 1175 | 1800 |
| seasonal_qos_300s | hpa_scaledown300_only | static_equal | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | hpa_scaledown300_only | static_equal | resource_efficiency_index | 33.04 | 0.2554 | 0.1667 |
| seasonal_qos_300s | hpa_scaledown300_only | strawman_hpa | pod_seconds | -1.10 | 1175 | 1221 |
| seasonal_qos_300s | hpa_scaledown300_only | strawman_hpa | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | hpa_scaledown300_only | strawman_hpa | resource_efficiency_index | 1.14 | 0.2554 | 0.2461 |
| seasonal_qos_300s | hpa_target60 | hpa_target70_only | pod_seconds | 5.68 | 1089 | 915 |
| seasonal_qos_300s | hpa_target60 | hpa_target70_only | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | hpa_target60 | hpa_target70_only | resource_efficiency_index | -4.91 | 0.2755 | 0.3283 |
| seasonal_qos_300s | hpa_target60 | hpa_target80 | pod_seconds | 7.94 | 1089 | 856.7 |
| seasonal_qos_300s | hpa_target60 | hpa_target80 | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | hpa_target60 | hpa_target80 | resource_efficiency_index | -6.80 | 0.2755 | 0.3506 |
| seasonal_qos_300s | hpa_target60 | static_equal | pod_seconds | -57.25 | 1089 | 1800 |
| seasonal_qos_300s | hpa_target60 | static_equal | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | hpa_target60 | static_equal | resource_efficiency_index | 34.73 | 0.2755 | 0.1667 |
| seasonal_qos_300s | hpa_target60 | strawman_hpa | pod_seconds | -3.17 | 1089 | 1221 |
| seasonal_qos_300s | hpa_target60 | strawman_hpa | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | hpa_target60 | strawman_hpa | resource_efficiency_index | 3.59 | 0.2755 | 0.2461 |
| seasonal_qos_300s | hpa_target70_only | hpa_target80 | pod_seconds | 1.51 | 915 | 856.7 |
| seasonal_qos_300s | hpa_target70_only | hpa_target80 | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | hpa_target70_only | hpa_target80 | resource_efficiency_index | -1.51 | 0.3283 | 0.3506 |
| seasonal_qos_300s | hpa_target70_only | static_equal | pod_seconds | -31.54 | 915 | 1800 |
| seasonal_qos_300s | hpa_target70_only | static_equal | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | hpa_target70_only | static_equal | resource_efficiency_index | 15.71 | 0.3283 | 0.1667 |
| seasonal_qos_300s | hpa_target70_only | strawman_hpa | pod_seconds | -6.84 | 915 | 1221 |
| seasonal_qos_300s | hpa_target70_only | strawman_hpa | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | hpa_target70_only | strawman_hpa | resource_efficiency_index | 7.85 | 0.3283 | 0.2461 |
| seasonal_qos_300s | hpa_target80 | static_equal | pod_seconds | -35.55 | 856.7 | 1800 |
| seasonal_qos_300s | hpa_target80 | static_equal | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | hpa_target80 | static_equal | resource_efficiency_index | 17.37 | 0.3506 | 0.1667 |
| seasonal_qos_300s | hpa_target80 | strawman_hpa | pod_seconds | -8.22 | 856.7 | 1221 |
| seasonal_qos_300s | hpa_target80 | strawman_hpa | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | hpa_target80 | strawman_hpa | resource_efficiency_index | 9.85 | 0.3506 | 0.2461 |
| seasonal_qos_300s | static_equal | strawman_hpa | pod_seconds | 14.28 | 1800 | 1221 |
| seasonal_qos_300s | static_equal | strawman_hpa | error_rate | nan | 0 | 0 |
| seasonal_qos_300s | static_equal | strawman_hpa | resource_efficiency_index | -10.02 | 0.1667 | 0.2461 |
| seasonal_sweep_peak100 | calibrated_hpa | holtwinters | pod_seconds | nan | 1042 | 1700 |
| seasonal_sweep_peak100 | calibrated_hpa | holtwinters | error_rate | nan | 0 | 0 |
| seasonal_sweep_peak100 | calibrated_hpa | holtwinters | resource_efficiency_index | nan | 0.2878 | 0.1765 |
| seasonal_sweep_peak100 | calibrated_hpa | holtwinters_tuned | pod_seconds | nan | 1042 | 1867 |
| seasonal_sweep_peak100 | calibrated_hpa | holtwinters_tuned | error_rate | nan | 0 | 0 |
| seasonal_sweep_peak100 | calibrated_hpa | holtwinters_tuned | resource_efficiency_index | nan | 0.2878 | 0.1606 |
| seasonal_sweep_peak100 | calibrated_hpa | strawman_hpa | pod_seconds | nan | 1042 | 1387 |
| seasonal_sweep_peak100 | calibrated_hpa | strawman_hpa | error_rate | nan | 0 | 0 |
| seasonal_sweep_peak100 | calibrated_hpa | strawman_hpa | resource_efficiency_index | nan | 0.2878 | 0.2162 |
| seasonal_sweep_peak100 | holtwinters | holtwinters_tuned | pod_seconds | nan | 1700 | 1867 |
| seasonal_sweep_peak100 | holtwinters | holtwinters_tuned | error_rate | nan | 0 | 0 |
| seasonal_sweep_peak100 | holtwinters | holtwinters_tuned | resource_efficiency_index | nan | 0.1765 | 0.1606 |
| seasonal_sweep_peak100 | holtwinters | strawman_hpa | pod_seconds | nan | 1700 | 1387 |
| seasonal_sweep_peak100 | holtwinters | strawman_hpa | error_rate | nan | 0 | 0 |
| seasonal_sweep_peak100 | holtwinters | strawman_hpa | resource_efficiency_index | nan | 0.1765 | 0.2162 |
| seasonal_sweep_peak100 | holtwinters_tuned | strawman_hpa | pod_seconds | nan | 1867 | 1387 |
| seasonal_sweep_peak100 | holtwinters_tuned | strawman_hpa | error_rate | nan | 0 | 0 |
| seasonal_sweep_peak100 | holtwinters_tuned | strawman_hpa | resource_efficiency_index | nan | 0.1606 | 0.2162 |
| seasonal_sweep_peak120 | calibrated_hpa | holtwinters | pod_seconds | -6.46 | 1210 | 2059 |
| seasonal_sweep_peak120 | calibrated_hpa | holtwinters | error_rate | nan | 0 | 0 |
| seasonal_sweep_peak120 | calibrated_hpa | holtwinters | resource_efficiency_index | 10.50 | 0.2479 | 0.1465 |
| seasonal_sweep_peak120 | calibrated_hpa | holtwinters_tuned | pod_seconds | -12.78 | 1210 | 1861 |
| seasonal_sweep_peak120 | calibrated_hpa | holtwinters_tuned | error_rate | nan | 0 | 0 |
| seasonal_sweep_peak120 | calibrated_hpa | holtwinters_tuned | resource_efficiency_index | 18.75 | 0.2479 | 0.1614 |
| seasonal_sweep_peak120 | calibrated_hpa | strawman_hpa | pod_seconds | -5.33 | 1210 | 1728 |
| seasonal_sweep_peak120 | calibrated_hpa | strawman_hpa | error_rate | nan | 0 | 0 |
| seasonal_sweep_peak120 | calibrated_hpa | strawman_hpa | resource_efficiency_index | 7.20 | 0.2479 | 0.1743 |
| seasonal_sweep_peak120 | holtwinters | holtwinters_tuned | pod_seconds | 1.41 | 2059 | 1861 |
| seasonal_sweep_peak120 | holtwinters | holtwinters_tuned | error_rate | nan | 0 | 0 |
| seasonal_sweep_peak120 | holtwinters | holtwinters_tuned | resource_efficiency_index | -1.41 | 0.1465 | 0.1614 |
| seasonal_sweep_peak120 | holtwinters | strawman_hpa | pod_seconds | 2.03 | 2059 | 1728 |
| seasonal_sweep_peak120 | holtwinters | strawman_hpa | error_rate | nan | 0 | 0 |
| seasonal_sweep_peak120 | holtwinters | strawman_hpa | resource_efficiency_index | -1.99 | 0.1465 | 0.1743 |
| seasonal_sweep_peak120 | holtwinters_tuned | strawman_hpa | pod_seconds | 1.21 | 1861 | 1728 |
| seasonal_sweep_peak120 | holtwinters_tuned | strawman_hpa | error_rate | nan | 0 | 0 |
| seasonal_sweep_peak120 | holtwinters_tuned | strawman_hpa | resource_efficiency_index | -1.17 | 0.1614 | 0.1743 |
| seasonal_sweep_peak40 | calibrated_hpa | holtwinters | pod_seconds | -2.82 | 646.7 | 1176 |
| seasonal_sweep_peak40 | calibrated_hpa | holtwinters | error_rate | nan | 0 | 0 |
| seasonal_sweep_peak40 | calibrated_hpa | holtwinters | resource_efficiency_index | 4.25 | 0.464 | 0.2649 |
| seasonal_sweep_peak40 | calibrated_hpa | holtwinters_tuned | pod_seconds | -5.98 | 646.7 | 1241 |
| seasonal_sweep_peak40 | calibrated_hpa | holtwinters_tuned | error_rate | nan | 0 | 0 |
| seasonal_sweep_peak40 | calibrated_hpa | holtwinters_tuned | resource_efficiency_index | 11.40 | 0.464 | 0.2437 |
| seasonal_sweep_peak40 | calibrated_hpa | strawman_hpa | pod_seconds | -3.87 | 646.7 | 845 |
| seasonal_sweep_peak40 | calibrated_hpa | strawman_hpa | error_rate | nan | 0 | 0 |
| seasonal_sweep_peak40 | calibrated_hpa | strawman_hpa | resource_efficiency_index | 4.80 | 0.464 | 0.3567 |
| seasonal_sweep_peak40 | holtwinters | holtwinters_tuned | pod_seconds | -0.31 | 1176 | 1241 |
| seasonal_sweep_peak40 | holtwinters | holtwinters_tuned | error_rate | nan | 0 | 0 |
| seasonal_sweep_peak40 | holtwinters | holtwinters_tuned | resource_efficiency_index | 0.43 | 0.2649 | 0.2437 |
| seasonal_sweep_peak40 | holtwinters | strawman_hpa | pod_seconds | 1.71 | 1176 | 845 |
| seasonal_sweep_peak40 | holtwinters | strawman_hpa | error_rate | nan | 0 | 0 |
| seasonal_sweep_peak40 | holtwinters | strawman_hpa | resource_efficiency_index | -1.80 | 0.2649 | 0.3567 |
| seasonal_sweep_peak40 | holtwinters_tuned | strawman_hpa | pod_seconds | 3.56 | 1241 | 845 |
| seasonal_sweep_peak40 | holtwinters_tuned | strawman_hpa | error_rate | nan | 0 | 0 |
| seasonal_sweep_peak40 | holtwinters_tuned | strawman_hpa | resource_efficiency_index | -4.01 | 0.2437 | 0.3567 |
| seasonal_sweep_peak60 | calibrated_hpa | holtwinters | pod_seconds | nan | 742.5 | 1582 |
| seasonal_sweep_peak60 | calibrated_hpa | holtwinters | error_rate | nan | 0 | 0 |
| seasonal_sweep_peak60 | calibrated_hpa | holtwinters | resource_efficiency_index | nan | 0.404 | 0.1896 |
| seasonal_sweep_peak60 | calibrated_hpa | holtwinters_tuned | pod_seconds | nan | 742.5 | 1140 |
| seasonal_sweep_peak60 | calibrated_hpa | holtwinters_tuned | error_rate | nan | 0 | 0 |
| seasonal_sweep_peak60 | calibrated_hpa | holtwinters_tuned | resource_efficiency_index | nan | 0.404 | 0.2632 |
| seasonal_sweep_peak60 | calibrated_hpa | strawman_hpa | pod_seconds | nan | 742.5 | 1005 |
| seasonal_sweep_peak60 | calibrated_hpa | strawman_hpa | error_rate | nan | 0 | 0 |
| seasonal_sweep_peak60 | calibrated_hpa | strawman_hpa | resource_efficiency_index | nan | 0.404 | 0.2985 |
| seasonal_sweep_peak60 | holtwinters | holtwinters_tuned | pod_seconds | nan | 1582 | 1140 |
| seasonal_sweep_peak60 | holtwinters | holtwinters_tuned | error_rate | nan | 0 | 0 |
| seasonal_sweep_peak60 | holtwinters | holtwinters_tuned | resource_efficiency_index | nan | 0.1896 | 0.2632 |
| seasonal_sweep_peak60 | holtwinters | strawman_hpa | pod_seconds | nan | 1582 | 1005 |
| seasonal_sweep_peak60 | holtwinters | strawman_hpa | error_rate | nan | 0 | 0 |
| seasonal_sweep_peak60 | holtwinters | strawman_hpa | resource_efficiency_index | nan | 0.1896 | 0.2985 |
| seasonal_sweep_peak60 | holtwinters_tuned | strawman_hpa | pod_seconds | nan | 1140 | 1005 |
| seasonal_sweep_peak60 | holtwinters_tuned | strawman_hpa | error_rate | nan | 0 | 0 |
| seasonal_sweep_peak60 | holtwinters_tuned | strawman_hpa | resource_efficiency_index | nan | 0.2632 | 0.2985 |
| seasonal_sweep_peak80 | calibrated_hpa | holtwinters | pod_seconds | -4.65 | 922.5 | 1651 |
| seasonal_sweep_peak80 | calibrated_hpa | holtwinters | error_rate | nan | 0 | 0 |
| seasonal_sweep_peak80 | calibrated_hpa | holtwinters | resource_efficiency_index | 5.98 | 0.3262 | 0.1839 |
| seasonal_sweep_peak80 | calibrated_hpa | holtwinters_tuned | pod_seconds | -4.36 | 922.5 | 1282 |
| seasonal_sweep_peak80 | calibrated_hpa | holtwinters_tuned | error_rate | nan | 0 | 0 |
| seasonal_sweep_peak80 | calibrated_hpa | holtwinters_tuned | resource_efficiency_index | 4.47 | 0.3262 | 0.235 |
| seasonal_sweep_peak80 | calibrated_hpa | strawman_hpa | pod_seconds | -3.87 | 922.5 | 1210 |
| seasonal_sweep_peak80 | calibrated_hpa | strawman_hpa | error_rate | nan | 0 | 0 |
| seasonal_sweep_peak80 | calibrated_hpa | strawman_hpa | resource_efficiency_index | 3.99 | 0.3262 | 0.2487 |
| seasonal_sweep_peak80 | holtwinters | holtwinters_tuned | pod_seconds | 2.24 | 1651 | 1282 |
| seasonal_sweep_peak80 | holtwinters | holtwinters_tuned | error_rate | nan | 0 | 0 |
| seasonal_sweep_peak80 | holtwinters | holtwinters_tuned | resource_efficiency_index | -2.30 | 0.1839 | 0.235 |
| seasonal_sweep_peak80 | holtwinters | strawman_hpa | pod_seconds | 2.74 | 1651 | 1210 |
| seasonal_sweep_peak80 | holtwinters | strawman_hpa | error_rate | nan | 0 | 0 |
| seasonal_sweep_peak80 | holtwinters | strawman_hpa | resource_efficiency_index | -3.03 | 0.1839 | 0.2487 |
| seasonal_sweep_peak80 | holtwinters_tuned | strawman_hpa | pod_seconds | 0.80 | 1282 | 1210 |
| seasonal_sweep_peak80 | holtwinters_tuned | strawman_hpa | error_rate | nan | 0 | 0 |
| seasonal_sweep_peak80 | holtwinters_tuned | strawman_hpa | resource_efficiency_index | -0.78 | 0.235 | 0.2487 |

## Interpretation notes

- REI = success_rate / mean_ready (higher is better).
- cost/success = pod_seconds / successful_requests (lower is better).
- Static equal-capacity arms test whether prediction beats matched provision.
- Recommendations require n>=3 accepted runs; otherwise report as exploratory.
