# Calibrated Autoscaling Benchmark

**Empirical Kubernetes Autoscaling Benchmark — 786 Unified-VM Live QoS Runs, 28 Controller Policies, Single- & 3-Node `kind` Clusters, CPU- & I/O-Bound Microservices, and 600 Offline Rolling-Origin Splits**

This repository contains the complete experimental artifacts, Kubernetes YAML policies, open-loop load-generation and integrity-gate scripts, machine-readable 1-to-1 paper audit CSVs, and LaTeX manuscript sources for:

> **Calibration Matters More Than Forecasting: A Controlled Reversal of Predictive Autoscaling Gains on a Single-Host Kubernetes Testbed**  
> Muhammad Umar, Muhammad Usman Al Haq, Basharat Hussain, Muhammad Rizwan, and Farhan Aadil  
> Base comparison study: C. Duman and S. Eken, *"From Reactive to Predictive: A Pattern-Aware Framework for Kubernetes Autoscaling with Large Language Model Integration,"* *Journal of Systems and Software*, vol. 237, 2026 (<https://doi.org/10.1016/j.jss.2026.112861>).

---

## Corpus Overview

All primary live HTTP QoS experiments execute isolated single-controller trials behind a 15-check client/cluster integrity gate (`dispatch p99 <= 100 ms`, `>90%` Metrics Server sample coverage, `<15 s` gaps, exact request-count parity, and zero generator rejections) on one unified 4-vCPU KVM virtual machine (`Intel Haswell`, `7,944,060 KiB` RAM, Debian Linux `6.12.95-1`, `kind v0.27.0`, Kubernetes `v1.32.2`, `containerd 2.0.3`, `jthomperoo` PHPA `v0.13.2`):

| Corpus Tier | Accepted Runs | Topology & Service Scope | Primary Artifact |
|---|---:|---|---|
| Core & Ablation (`revision_campaign`) | 155 | Single-node `kind`, CPU-bound PHP: Phase A seasonal/burst (`n=5`), 1-factor ablations (`n=3`), static caps, sweeps, floors | `results/live_trace_phase/expansion_r4/analysis/r4_all_runs.csv` |
| Extended Suite (`expansion_v2`) | 184 | 15 s cadence-matched HW, Linear PHPA, 2024 Azure LLM diurnal & burst (`n=3`), initial 30 min composite, 15 s/25 s fixed cold-start sweeps | `results/live_trace_phase/expansion_r4/analysis/r4_all_runs.csv` |
| R2 Expansion (`expansion_r2`) | 176 | 50%–80% HPA target frontier, 4-vCPU NASA/Alibaba repeats, 70 Uniform/LogNormal stochastic cold-start runs (`n=10` dynamic, `n=5` Min-5), 600 s break-even (`1x/2x/3x`) | `results/live_trace_phase/expansion_r4/analysis/r4_all_runs.csv` |
| R3 Calibration (`expansion_r3`) | 68 | Uncapped 70% burst HPA (`n=5`), `R_min in {2..8}` & `Static-3..6` sweeps (`n=3`), 140 RPS high-peak burst, damped grid-tuned 70% Holt–Winters (`n=5`) | `results/live_trace_phase/expansion_r4/analysis/r4_all_runs.csv` |
| R4 Parity & Scope (`expansion_r4`) | 203 | Matched 120 s HTTP QoS parity (`w=120 s`, `w=30 s`), design-peak sizing validation, `n=5` completion across all 7 multi-pattern workloads, mixed I/O-bound microservice (`24/24`), 3-node `kind` cluster (`24/24`) | `results/live_trace_phase/expansion_r4/analysis/r4_all_runs.csv` |
| **Total Unified 4-vCPU QoS Runs** | **786** | Plus `18` historical 120 s Protocol A runs (Docker Desktop) + `22` earlier 8-vCPU `kind` replays + `600` D1 / `42` D2 / NASA / Alibaba offline splits | `results/paper_audit_tables/` |

---

## Key Empirical Findings

1. **Matched-Window Seasonal Calibration & Symmetric Predictor Parity (RQ1):**
   - Under matched 120 s and 300 s open-loop HTTP QoS windows on the unified 4-vCPU VM (`0.00%` errors throughout), default 50% Holt–Winters never significantly undercuts 50% Soft HPA (`406.5` vs. `267.0` allocated pod-s at 120 s, `w=120 s`; `285.0` vs. `287.5` tie at `w=30 s`; `1,715.5` vs. `1,269.0` at 300 s).
   - Raising reactive HPA's CPU target to 70% cuts allocated seasonal capacity by **23.4%** at 120 s (`204.5` vs. `267.0` pod-s, Welch `p = 1.24e-4`, exact BH-permutation `p = 0.0099`) and by **26.8%** below 50% Soft HPA and **45.8%** below default Holt–Winters at 300 s (`929.0` vs. `1,269.0` and `1,715.5` pod-s), while tying damped grid-tuned 70% Holt–Winters (`940.5` ready / `961.5` allocated pod-s, Welch `p = 0.345`).
2. **Uncapped Burst Limits, Design-Peak Sizing, and Cold-Start Break-Even (RQ2):**
   - Removing HPA's `+4/60 s` scale-up cap on abrupt 80 RPS bursts does not prevent single-pod cold-start drops (`55.93%` uncapped vs. `47.48%` capped, exact permutation `p = 0.2143`).
   - Analytical sizing from the 80 RPS design peak (`Static-4` at sustainable pod ceiling `22.0` RPS; `Floor-6` at 70%-target throughput `15.24` RPS) clears 80 RPS bursts and 85 RPS 2024 Azure LLM bursts with `0.00%` drops (`p99 <= 0.019 s`), dynamic floors (`Min-5`, `Floor-6`) clear off-design 140 RPS spikes (`0.00%` drops, `p99 <= 0.023 s`), and `Min-5` clears fixed 15–25 s and stochastic uniform/log-normal cold-start sweeps (`0.00%` drops, `p99 <= 0.017 s`).
   - An out-of-sample `1x`-calibrated break-even frontier favors a 5-pod floor when cold 60 s bursts recur within **7.9–16.1 min** (`lambda = 0.5–1.0` pod-s/drop), whereas multi-regime pre-warming on the `n=5` 30 min composite trace shifts the empirical break-even ratio to `lambda*_alloc = 4.10` (`47.5%` allocated valley overhead).
3. **Multi-Pattern `n=5` Replication, Mixed I/O-Bound & 3-Node Validation, and Host ANOVA (RQ3):**
   - Across `n=5` multi-pattern replays, I/O-bound (`n=3`, 24 runs), and 3-node `kind` (`n=3`, 24 runs) suites, Tuned 70% HPA leads smooth/moderate serviceable workloads (`Growing D1`, `Guarded Chaotic`, `Azure Diurnal`, `I/O-bound Seasonal`, `3-node Seasonal`), whereas 50% Soft HPA's larger headroom uses less capacity on jagged `Alibaba c_1` (`1,486.0` vs. `1,754.0` pod-s) and `I/O-bound Burst` (`523.3` vs. `570.8` pod-s) and stays under `1%` error on `30 min Composite` (`0.38%` vs. `1.34%`) — with both reactive HPA settings beating default Holt–Winters.
   - Exact Type-III two-way NASA ANOVA (`N = 23`, `df_resid = 17`) confirms controller policy drives **90.1%** of ready pod-second variance (`F(2,17) = 172.77`, `p = 5.06e-12`) versus **0.7%** for host hardware (`p = 0.123`, interaction `p = 0.271`).

---

## Verification & Reproduction

Run the automated end-to-end verification suite (checks raw 786-run ledger -> 14 paper audit CSVs -> 12 LaTeX tables -> compiled PDF & figure glyph integrity, plus offline dataset verifiers):

```bash
python scripts/export_paper_audit_tables.py
python scripts/verify_manuscript_integrity.py
python -m unittest discover -s tests -v
python scripts/verify_dataset_results.py
python scripts/verify_real_world_forecasting.py
```

### Key Paths
- **Manuscript & Compiled PDF:** [`FA26_Grp36_23i0585_23i0782_calibrated_autoscaling_benchmark/main.tex`](FA26_Grp36_23i0585_23i0782_calibrated_autoscaling_benchmark/main.tex) and [`main.pdf`](FA26_Grp36_23i0585_23i0782_calibrated_autoscaling_benchmark/main.pdf)
- **1-to-1 Printed-Table Audit CSVs (`0` NaNs):** [`results/paper_audit_tables/`](results/paper_audit_tables/)
- **Unified 786-Run Ledger, ANOVA & Planned Contrasts:** [`results/live_trace_phase/expansion_r4/analysis/`](results/live_trace_phase/expansion_r4/analysis/)
- **28 Kubernetes Controller Policies:** [`policies/`](policies/)
- **CPU-Bound, I/O-Bound, & 3-Node `kind` Manifests:** [`manifests/`](manifests/)
- **Offline D1/D2 & NASA/Alibaba Forecasting Summaries:** [`results/dataset_phase/offline_results.md`](results/dataset_phase/offline_results.md) and [`results/real_world_forecasting/RESULTS.md`](results/real_world_forecasting/RESULTS.md)

## License

MIT. Upstream datasets, harnesses, and operators retain their own licenses.
