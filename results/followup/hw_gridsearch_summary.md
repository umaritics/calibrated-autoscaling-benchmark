# Offline Additive Holt-Winters Hyperparameter Grid Search

Searched `5 x 4 x 4 x 3 = 240` combinations over `alpha in [0.1, 0.3, 0.5, 0.7, 0.9]`, `beta in [0.05, 0.1, 0.2, 0.4]`, `gamma in [0.05, 0.1, 0.3, 0.5]`, `m in [4, 6, 8]` across 6 archived live replay traces (chronological 60/40 train/validation rolling one-step MAE).

- **Best overall normalized multi-trace setting:** `alpha=0.5`, `beta=0.2`, `gamma=0.1`, `m=4` (mean normalized val MAE `0.324`)
- **Best seasonal-specific setting (`phpa_seasonal`):** `alpha=0.3`, `beta=0.4`, `gamma=0.3`, `m=6` (val MAE `1.747` RPS)
- **Duman & Eken [2] published default:** `alpha=0.9`, `beta=0.2`, `gamma=0.3`, `m=6`

| Trace | Bins | D&E Default Val MAE (RPS) | Retuned (m=8) Val MAE | Grid-Tuned Val MAE | Improvement vs. D&E |
|---|---:|---:|---:|---:|---:|
| `phpa_seasonal` | 42 | 2.818 | 3.899 | 2.085 | +26.0% |
| `nasa` | 42 | 11.377 | 11.844 | 8.931 | +21.5% |
| `alibaba` | 42 | 26.003 | 28.261 | 13.791 | +47.0% |
| `onoff` | 42 | 17.936 | 23.559 | 16.661 | +7.1% |
| `growing` | 42 | 5.561 | 9.396 | 5.893 | -6.0% |
| `stepped` | 120 | 8.752 | 7.793 | 6.523 | +25.5% |
