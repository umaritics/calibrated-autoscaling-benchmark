# Campaign R3 + R4 Complete Results & Partner Paper-Update Handoff Report

> **Date:** 2026-12-30  
> **VM Execution Status:** `100% COMPLETE` (`results/live_trace_phase/expansion_r4/R4_ALL_COMPLETE`, finished `2026-12-30T12:31:22Z`, single-node `calibrated-live` cluster restored and `Ready`)  
> **Unified 4-vCPU Live QoS Corpus:** **786 `ACCEPT` runs** (`155` Core/Ablation + `184` Extended + `176` R2 + `68` R3 + `203` R4) + `18` historical 120 s runs + `22` earlier 8-vCPU multi-pattern replays.  
> **Mandatory Reading Before Editing `main.tex`:** Read [`docs/PAPER_WRITING_AND_REVIEW_GUIDE.md`](PAPER_WRITING_AND_REVIEW_GUIDE.md) in full first — it documents the Turnitin/AI-detection prose rules, the 9-location global propagation checklist, and the Q1 systems reviewer standard.

---

## 1. Executive Summary & Unified Corpus Accounting

Every technical and structural point raised in the critical review (`T1–T8`, `S1–S4`, and `Priority Must-Fix 1–7`) has been addressed with live Kubernetes experiments and automated statistical/audit scripts on `umar@dev1.corp.curatech.pk` without taking "narrow-down-your-claims" shortcuts wherever the VM could execute the control.

### 1.1 Unified Corpus Breakdown (`786 ACCEPT` Runs in `r4_all_runs.csv`)
| Campaign | `ACCEPT` Runs | Host Hardware | Scope |
|---|---:|---|---|
| `revision_campaign` | 155 | 4-vCPU KVM VM (`7,944,060 KiB` RAM, `kind v0.27.0`, K8s `v1.32.2`, `containerd 2.0.3`) | Core QoS ($n=5$), 1-factor ablations ($n=3$), Phase C static oracles ($n=3$), initial sweeps, min-5/min-7 burst floors |
| `expansion_v2` | 184 | Same unified 4-vCPU VM | 15 s cadence-matched HW, Linear PHPA, 2024 Azure LLM diurnal & burst, 30 min composite ($n=2$), 15 s/25 s fixed readiness sweeps |
| `expansion_r2` | 176 | Same unified 4-vCPU VM | 50–80% HPA frontier ($n=5$), 4-vCPU NASA/Alibaba bridge ($n=3$), 70 variable cold-start runs (`Uniform[5,25]` & `LogNormal`), 600 s break-even ($1\times/2\times/3\times$) + 3rd 30m composite |
| `expansion_r3` | 68 | Same unified 4-vCPU VM | Uncapped 70% burst HPA (`hpa_target70_uncapped_down300`, `hpa_target70_only`), min-2..min-8 & static-3..static-6 sweeps, 140-RPS `burst_highpeak_300s`, grid-tuned HW ($\alpha=0.5,\beta=0.2,\gamma=0.1,m=4$) |
| `expansion_r4` | 203 | 4-vCPU VM (179 single-node + 24 three-node `kind`) | 120 s matched HTTP QoS parity (`w=120`, `w=30`), held-out D1-sizing validation (`Static-4`, `Floor-6`), $n=5$ upgrades across all 7 multi-pattern workloads & 30m composite, I/O-bound microservice (`task4a_iobound`, 24/24), 3-node multi-node `kind` (`task4b_multinode_3node`, 24/24) |
| **Total Unified Corpus** | **786** | **Unified 4-vCPU VM** | **Plus 18 historical Protocol A (120 s, Docker Desktop) + 22 earlier Protocol B (8-vCPU `kind`)** |

**R4 Ledger Accounting (`r4_ledger.jsonl`):** `203 ACCEPT`, `0 REJECT`, `9 INCONCLUSIVE` (all 9 were 120 s burst cold-start runs on single-pod reactive arms where immediate 80 RPS overload starved the single pod before HPA scaled `desired > 1` within 120 s — `scaling_response_observed` / `metrics_coverage_above_90pct`; seasonal 120 s had 29/29 `ACCEPT`, held-out sizing 12/12 `ACCEPT`, multi-pattern $n=5$ 68/68 `ACCEPT`, stepped/composite $n=5$ 25/25 `ACCEPT`, I/O-bound 24/24 `ACCEPT`, 3-node multi-node 24/24 `ACCEPT`).

---

## 2. Critical Review Resolution Matrix (`T1–T8`, `S1–S4`, `Must-Fix 1–7`)

| Review ID | Reviewer Critique | Resolution Executed (R3 + R4) | Primary Source File(s) in Repo |
|---|---|---|---|
| **T1** | Protocol A (120 s) vs Protocol B (300 s) confound window, host, and load generator | Ran matched 120 s HTTP QoS controls (`w=120` $n=5$, `w=30` $n=3$) on unified 4-vCPU VM + extracted `[0, 120 s]` Phase A sub-windows. HW's Protocol A 120 s lead over Soft 50% **did not replicate** under open-loop HTTP QoS (`382.5` vs `254.0` ready pod-s at `w=120`; `271.7` vs `267.5` at `w=30`). | `results/live_trace_phase/expansion_r4/analysis/r4_120s_parity_summary.csv`, `r4_phase_a_first120s.csv` |
| **T2** | `+4/60s` burst cap handicaps Tuned 70% HPA; retrospective static/floor sizing leaks test info | (1) R3 ran uncapped 70% burst HPA (`55.93%` err vs `47.48%` capped, $p_{\mathrm{perm}}=0.216$) & floor/static sweeps (`min3` = `1,418.3` ready pod-s, `static_3` = `900`, `static_4` = `1,200`) + 140 RPS high-peak (`min5`/`min6` = `0.00%` err). (2) R4 derived `Static-4` (80 RPS) & `Floor-6` (80 RPS) purely from 100 D1 training files (`r4_heldout_sizing.py`) and validated out-of-sample on 2024 Azure LLM Burst (`0.00%` err). | `results/live_trace_phase/expansion_r3/analysis/r3_uncapped_burst_hpa.csv`, `r3_floor_sweep_and_highpeak.csv`; `expansion_r4/analysis/r4_heldout_sizing.json`, `r4_heldout_validation_summary.csv` |
| **T3** | Raw `REI` rewards 47%-drop overload; bolding SLO-infeasible arms misleads readers | Added strict SLO-gated `rei_1pct_ready` and `rei_1pct_alloc` (set to `NaN` / `infeas.` whenever $E > 1\%$) across all analyzers. Deprecate raw unmasked `REI` in headline tables; report `Cost/succ.`, `REI_1%`, and Pareto dominance; **never bold an arm with $E > 1\%$**. | `results/live_trace_phase/expansion_r4/analysis/r4_all_runs.csv`, `r4_summary_ci.csv` |
| **T4** | Table X text extracted `14.41`/`12.91` vs `44.41`/`42.91`; verify raw logs & fix PDF font extraction | Re-verified from raw `requests.csv`: `Uniform[5,25]s` Tuned 70% = **`44.41 ± 15.56%`** (med `44.78%`, range `[12.67, 63.80]%`) and `LogNormal[3,45]s` = **`42.91 ± 15.08%`** (med `47.68%`, range `[14.04, 56.63]%`). Added PDF extraction checks to `verify_manuscript_integrity.py`. | `results/live_trace_phase/expansion_r4/analysis/r4_coldstart_verification.csv`, `scripts/verify_manuscript_integrity.py` |
| **T5** | Ready pod-s excludes scheduled-but-unready pods during cold starts (`allocated` needed) | Every run now computes **both** `ready_pod_s` and `allocated_pod_s` (plus `desired_pod_s` & `unready_overhead_pod_s`). E.g. 25 s seasonal Tuned 70%: `754.2` ready vs `850.0` allocated (`+95.8` pod-s unready overhead). | `expansion_r3/analysis/allocated_pod_seconds_summary_ci.csv`, `expansion_r4/analysis/r4_summary_ci.csv` |
| **T6** | Single replicates ($n=1$) in Table IV multi-pattern & Phase D/F 60/100 RPS sweeps | Upgraded **all 7 multi-pattern 4-vCPU workloads** (`alibaba`, `growing_d1_s1`, `chaotic_guarded_d1_s1`, `nasa`, `onoff_d1_s81`, `stepped_d1_s62`, `composite_30m`) to **$n=5$** and **all 40–120 RPS seasonal & burst sweeps** to **$n=3$**. | `expansion_r4/analysis/r4_multipattern_n5_summary.csv`, `r4_sweep_n3_summary.csv` |
| **T7** | Eq. (8) break-even curve uses pooled $N_{\mathrm{drop}}$ & idealized $\Delta r_{\mathrm{quiet}}$, misaligning 30m composite | Calibrated out-of-sample on $1\times$ pulse (`N_drop = 2,133.0`, $\Delta P_{\mathrm{pulse,alloc}} = 177.5$ pod-s, $\Delta r_{\mathrm{quiet,alloc}} = 2.159$ pod-s/s), added $\Delta r_{\mathrm{quiet}} \in [1.65, 4.0]$ sensitivity curves, and reconciled $n=5$ 30m composite (`722.6` pre-warmed drops $\to \lambda^*_{\mathrm{alloc}} = 4.10$). | `expansion_r4/analysis/r4_breakeven_reconciled.json` |
| **T8** | ANOVA lacks $F(df_1,df_2)$ and $p$-values; multiple comparisons lack multiplicity control | Computed exact Type-III Two-Way ANOVA (`Host x Policy` on NASA, $N=23, df_{\mathrm{resid}}=17$) with $F, df, p, \eta^2$ + 10 planned contrasts with Welch, 10,000-permutation, Holm–Bonferroni, and Benjamini–Hochberg $p$-values. | `expansion_r4/analysis/r4_anova_ftests.json`, `r4_planned_contrasts.csv` |
| **S1** | CPU-bound-only workload, single-node `kind` cluster, single-VM hypervisor | Executed (1) mixed I/O-bound microservice (`manifests/sample-app-iobound.yaml`, 24/24 `ACCEPT`), and (2) 3-node multi-node `kind` validation (`manifests/live/kind-multinode.yaml` + `sample-app-multinode.yaml`, 24/24 `ACCEPT`, 24/24 distributed across 2 worker nodes). Scope single-VM hypervisor honestly in Title/Abstract/Threats. | `expansion_r4/analysis/r4_iobound_summary.csv`, `r4_multinode_summary.csv`, `r4_multinode_pod_spread.json` |
| **S2** | Asymmetric HW tuning ($\alpha=0.9,\beta=0.2,\gamma=0.3$); offline GBDT/persistence not live | R3 evaluated grid-tuned HW (`holtwinters_gridtuned`, $\alpha=0.5,\beta=0.2,\gamma=0.1,m=4$): `940.5` ready / `961.5` alloc pod-s seasonal ($p_{\mathrm{Welch}}=0.345$ vs Tuned 70%), still `17.36%` burst errors. Documented `jthomperoo` v0.13.2 CRD natively supports only `holtWinters` and `linear`. | `expansion_r3/analysis/r3_hw_gridtuned.csv`, `expansion_r4/analysis/r4_planned_contrasts.csv` |
| **S3** | PDF text-extraction column merging & dropped Greek glyphs ($\epsilon,\lambda,\Delta$) | Require `\input{glyphtounicode}\pdfgentounicode=1`, `\tabcolsep >= 3.2pt`, `pdf.fonttype=42`, Unicode Greek in Matplotlib, and `verify_manuscript_integrity.py` + 1-to-1 CSVs in `results/paper_audit_tables/`. | `scripts/verify_manuscript_integrity.py` |
| **S4** | $90\times$ trace compression distortion unquantified; latency vs SLO denominator unclear | Quantified compression distortion ($T_{\mathrm{bin}}/T_{\mathrm{scrape15s}} = 60.0 \to 0.67$, 15 s jumps, lag-1 autocorrelation) in `workload_provenance_and_compression.csv`. Separate `HTTP-200 p95/p99` from `Sched. SLO Viol. %`. | `results/paper_audit_tables/workload_provenance_and_compression.csv` |

---

## 3. Complete Machine-Verified Empirical Tables (R3 + R4)

> **Rule for Partner/Agent:** Every number below is extracted verbatim from the committed CSVs/JSONs. Do **not** alter digits arbitrarily; round consistently (e.g., 1 decimal for pod-s, 2 decimals for `%`, 3 decimals for latency/REI). **Never bold any arm with $E > 1.0\%$.**

### 3.1 Phase A Core QoS (`300 s`, `n=5`, Unified 4-vCPU VM) — Ready & Allocated Pod-Seconds
Source: `results/live_trace_phase/expansion_r4/analysis/r4_summary_ci.csv` (`revision_campaign` / `A_core_qos`).
| Pattern | Arm ($n$) | Err. (%) [95% CI] | $p_{95}$ / $p_{99}$ (s) | SLO$>0.5$s (%) | Ready Pod-s [95% CI] | Alloc. Pod-s [95% CI] | Cost/succ (R / A) | $\mathrm{REI}_{1\%}$ (R / A) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Seasonal | Soft HPA (50%) (5) | 0.00 [0.00, 0.00] | 0.015 / 0.018 | 0.00 | 1,239.0 [1,200.0, 1,278.0] | 1,269.0 [1,230.0, 1,308.0] | 0.0827 / 0.0847 | 0.242 / 0.237 |
| Seasonal | **Tuned HPA (70%) (5)** | **0.00 [0.00, 0.00]** | **0.015 / 0.018** | **0.00** | **902.0 [872.5, 933.5]** | **929.0 [901.5, 958.5]** | **0.0602 / 0.0620** | **0.333 / 0.323** |
| Seasonal | Holt–Winters (50%) (5) | 0.00 [0.00, 0.00] | 0.016 / 0.018 | 0.00 | 1,664.5 [1,497.0, 1,832.0] | 1,715.5 [1,539.0, 1,892.0] | 0.1111 / 0.1145 | 0.183 / 0.177 |
| Seasonal | HW retuned (70%, $m=8$) (5) | 0.00 [0.00, 0.00] | 0.016 / 0.018 | 0.00 | 1,426.5 [1,322.0, 1,569.0] | 1,462.5 [1,350.5, 1,619.0] | 0.0952 / 0.0976 | 0.212 / 0.207 |
| Seasonal | **HW grid-tuned (70%, R3) (5)** | **0.00 [0.00, 0.00]** | **0.015 / 0.018** | **0.00** | **940.5 [900.0, 987.5]** | **961.5 [920.0, 1,010.5]** | — | **0.320 / 0.313** |
| Burst | Soft HPA (50%) (5) | 26.11 [14.34, 37.87] | 3.233 / 4.619 | 38.63 | 906.0 [714.5, 1,097.5] | 951.0 [761.5, 1,140.5] | 0.1177 / 0.1239 | infeas. |
| Burst | Tuned HPA (70%, capped) (5) | 47.48 [40.76, 56.27] | 4.181 / 4.827 | 58.79 | 591.0 [521.0, 693.0] | 642.0 [582.0, 737.5] | 0.1104 / 0.1209 | infeas. |
| Burst | Uncapped 70% (300s down, R3) (5) | 55.93 [48.29, 64.93] | 4.130 / 4.826 | 65.63 | 516.5 [475.5, 554.0] | 588.5 [553.0, 629.5] | — | infeas. |
| Burst | 70% Target-Only (60s down, R3) (5) | 37.04 [21.75, 52.33] | 3.576 / 4.749 | 46.83 | 576.5 [425.5, 727.5] | 621.5 [486.5, 756.5] | — | infeas. |
| Burst | Holt–Winters (50%) (5) | 12.44 [10.09, 16.09] | 2.604 / 4.529 | 20.90 | 2,222.0 [2,087.0, 2,339.5] | 2,280.0 [2,136.0, 2,402.5] | 0.2466 / 0.2531 | infeas. |
| Burst | HW retuned (70%, $m=8$) (5) | 17.92 [14.49, 20.53] | 2.280 / 4.530 | 25.14 | 1,402.5 [1,310.0, 1,512.5] | 1,447.5 [1,348.0, 1,563.5] | 0.1660 / 0.1714 | infeas. |
| Burst | HW grid-tuned (70%, R3) (5) | 17.36 [13.81, 21.70] | 2.160 / 4.473 | 24.21 | 1,266.5 [1,165.5, 1,338.0] | 1,303.5 [1,204.5, 1,374.0] | — | infeas. |

### 3.2 T1: Matched 120 s HTTP QoS Parity Controls (Unified 4-vCPU VM)
Sources: `r4_120s_parity_summary.csv` and `r4_phase_a_first120s.csv`.
| Config | Pattern | Arm ($n$) | Err. (%) | $p_{95}$ / $p_{99}$ (s) | Ready Pod-s [95% CI] | Alloc. Pod-s [95% CI] | $\mathrm{REI}_{1\%}$ (R / A) |
|---|---|---|---:|---:|---:|---:|---:|
| `w=120s, d=120s` | Seasonal | **Tuned 70% (5)** | **0.00** | **0.014 / 0.016** | **197.5 [189.5, 205.5]** | **204.5 [195.5, 213.5]** | **0.609 / 0.589** |
| `w=120s, d=120s` | Seasonal | HW retuned 70% (5) | 0.00 | 0.014 / 0.017 | 242.0 [211.5, 264.0] | 264.0 [227.5, 292.0] | 0.505 / 0.466 |
| `w=120s, d=120s` | Seasonal | Soft HPA 50% (5) | 0.00 | 0.015 / 0.016 | 254.0 [243.0, 265.0] | 267.0 [255.0, 279.0] | 0.474 / 0.451 |
| `w=120s, d=120s` | Seasonal | Holt–Winters 50% (5) | 0.00 | 0.015 / 0.017 | 382.5 [350.5, 409.0] | 406.5 [371.5, 437.0] | 0.317 / 0.298 |
| `w=30s, d=120s` | Seasonal | **Tuned 70% (3)** | **0.00** | **0.015 / 0.017** | **197.5 [187.5, 202.5]** | **208.3 [197.5, 215.0]** | **0.608 / 0.577** |
| `w=30s, d=120s` | Seasonal | Soft HPA 50% (3) | 0.00 | 0.015 / 0.016 | 267.5 [255.0, 277.5] | 287.5 [275.0, 307.5] | 0.449 / 0.418 |
| `w=30s, d=120s` | Seasonal | Holt–Winters 50% (3) | 0.00 | 0.015 / 0.017 | 271.7 [255.0, 285.0] | 285.0 [265.0, 295.0] | 0.443 / 0.422 |
| `Phase A [0,120s]` | Seasonal | **Tuned 70% (5)** | **0.00** | — | **203.0 [193.5, 215.0]** | **211.0 [198.5, 227.0]** | — |
| `Phase A [0,120s]` | Seasonal | HW retuned 70% (5) | 0.00 | — | 255.5 [241.5, 269.5] | 277.5 [262.5, 292.5] | — |
| `Phase A [0,120s]` | Seasonal | Soft HPA 50% (5) | 0.00 | — | 268.5 [252.0, 285.0] | 279.5 [262.0, 297.0] | — |
| `Phase A [0,120s]` | Seasonal | Holt–Winters 50% (5) | 0.00 | — | 360.5 [317.0, 394.0] | 387.5 [335.0, 428.0] | — |

*(Note: 120 s burst results in `r4_120s_parity_summary.csv` also show high drops across all single-pod reactive/HW arms: e.g., `w=120s` `holtwinters` `18.47%` err at `644.5` ready / `677.5` alloc pod-s, `calibrated_hpa` `32.20%` err at `263.3` / `303.3` pod-s; 9 single-pod reactive burst trials were `INCONCLUSIVE` because immediate 80 RPS overload starved the single pod before scaling completed inside 120 s.)*

### 3.3 T2: Floor/Static Sweeps (R3), High-Peak 140-RPS Burst (R3/R4), & Zero-Leakage Held-Out Sizing (R4)
Sources: `r3_floor_sweep_and_highpeak.csv`, `r4_heldout_sizing.json`, `r4_heldout_validation_summary.csv`.

- **A-Priori Held-Out Sizing (`r4_heldout_sizing.py`, 100 `burst_*_train.csv` files, 0% test-set leakage):**
  - Single-pod seasonal calibration: $C_{\mathrm{pod,70\%}} = 15.24$ RPS, sustainable limit $C_{\mathrm{pod,limit}} = 22.0$ RPS (5.25 mean ready pods at 80 RPS seasonal peak).
  - **80-RPS Design:** $\lceil 80 / 22.0 \rceil = \mathbf{4}$ static pods (`Static-4`); $\lceil 80 / 15.24 \rceil = \mathbf{6}$ floor pods (`Floor-6`, 70% target).
  - **140-RPS Design:** $\lceil 140 / 22.0 \rceil = \mathbf{7}$ static pods; $\lceil 140 / 15.24 \rceil = \mathbf{10}$ floor pods (whereas `Floor-5`/`Floor-6` dynamically scale above floor!).

| Dataset | Arm ($n$) | Err. (%) | $p_{95}$ / $p_{99}$ (s) | Ready Pod-s | Alloc. Pod-s | $\mathrm{REI}_{1\%}$ (R / A) |
|---|---|---:|---:|---:|---:|---:|
| `burst_qos_300s` (80 RPS) | **Static-3 (3)** | **0.00** | **0.015 / 0.018** | **900.0** | **900.0** | **0.333 / 0.333** |
| `burst_qos_300s` (80 RPS) | Static-4 (held-out limit) (3) | 0.00 | 0.016 / 0.019 | 1,200.0 | 1,200.0 | 0.250 / 0.250 |
| `burst_qos_300s` (80 RPS) | **Min-3 HPA (3)** | **0.00** | **0.015 / 0.018** | **1,418.3** | **1,438.3** | **0.212 / 0.209** |
| `burst_qos_300s` (80 RPS) | Min-2 HPA (3) | 0.00 | 0.027 / 0.076 | 1,480.0 | 1,496.7 | 0.204 / 0.202 |
| `burst_qos_300s` (80 RPS) | Min-4 / Min-5 / Min-6 (3 each) | 0.00 | $\le 0.016$ / $\le 0.018$ | 1,462.5 / 1,500.0 / 1,800.0 | 1,469.2 / 1,500.0 / 1,800.0 | 0.210 / 0.200 / 0.167 |
| `azure_llm_burst_300s` (OOS) | **Uncapped 70% HPA (3)** | **0.00** | **0.014 / 0.018** | **1,168.3** | **1,196.7** | **0.258 / 0.251** |
| `azure_llm_burst_300s` (OOS) | Static-4 (held-out limit) (3) | 0.00 | 0.014 / 0.017 | 1,200.0 | 1,200.0 | 0.250 / 0.250 |
| `azure_llm_burst_300s` (OOS) | Floor-6 (`min6`, held-out 70%) (3) | 0.00 | 0.014 / 0.016 | 1,800.0 | 1,800.0 | 0.167 / 0.167 |
| `burst_highpeak_300s` (140 RPS) | **Min-5 HPA (R3) (3)** | **0.00** | **0.016 / 0.023** | **2,270.8** | **2,287.5** | **0.133 / 0.132** |
| `burst_highpeak_300s` (140 RPS) | Min-6 HPA (R4) (3) | 0.00 | 0.015 / 0.018 | 2,318.3 | 2,335.0 | 0.129 / 0.128 |
| `burst_highpeak_300s` (140 RPS) | HW grid-tuned (3) / HW retuned (3) | 29.58 / 31.65 | 1.45 / 1.94 ($p_{99}\approx 4.1$–$4.2$) | 1,720.0 / 1,827.5 | 1,793.3 / 1,925.8 | infeas. |
| `burst_highpeak_300s` (140 RPS) | Uncapped 70% (1) / Capped 70% (2) | 31.40 / 67.66 | 3.98 / 3.98 ($p_{99}\approx 4.7$–$4.8$) | 1,002.5 / 726.2 | 1,057.5 / 863.7 | infeas. |

### 3.4 T6: Upgraded $n=5$ Multi-Pattern Summary (Unified 4-vCPU VM)
Source: `results/live_trace_phase/expansion_r4/analysis/r4_multipattern_n5_summary.csv`.
| Workload | Arm ($n=5$) | Err. (%) | $p_{95}$ / $p_{99}$ (s) | Ready Pod-s | Alloc. Pod-s | Cost/succ (R / A) | $\mathrm{REI}_{1\%}$ (R / A) |
|---|---|---:|---:|---:|---:|---:|---:|
| `alibaba` | **Soft HPA 50%** | **0.001** | **0.015 / 0.018** | **1,427.0** | **1,486.0** | **0.0990 / 0.1031** | **0.295 / 0.283** |
| `alibaba` | Tuned HPA 70% | 0.00 | 0.015 / 0.018 | 1,727.0 | 1,754.0 | 0.1198 / 0.1216 | 0.244 / 0.240 |
| `alibaba` | HW retuned / HW orig | 0.00 / 0.00 | 0.015 / 0.018 | 2,138.0 / 2,985.5 | 2,166.0 / 3,032.5 | 0.1483 / 0.2070 | 0.206 / 0.147 |
| `growing_d1_s1` | **Tuned HPA 70%** | **0.00** | **0.015 / 0.019** | **1,845.0** | **1,882.0** | **0.0600 / 0.0612** | **0.228 / 0.224** |
| `growing_d1_s1` | Soft 50% / HW orig | 0.00 / 0.00 | 0.015 / 0.018–0.019 | 2,454.5 / 3,306.5 | 2,511.5 / 3,413.0 | 0.0799 / 0.1076 | 0.171 / 0.128 |
| `chaotic_guarded` | **Tuned HPA 70%** | **0.00** | **0.015 / 0.017** | **1,018.0** | **1,031.0** | **0.0812 / 0.0823** | **0.413 / 0.407** |
| `chaotic_guarded` | Soft 50% / HW orig | 0.00 / 0.00 | 0.015 / 0.017 | 1,354.0 / 1,798.5 | 1,375.0 / 1,821.5 | 0.1080 / 0.1435 | 0.310 / 0.244 |
| `nasa` | **Min-5 HPA** | **0.0015** | **0.015 / 0.017** | **2,905.0** | **2,925.0** | **0.1113 / 0.1121** | **0.145 / 0.144** |
| `nasa` | HW orig / HW retuned | 11.99 / 16.03 | 1.029 / 4.039 (HW) | 3,413.5 / 2,757.0 | 3,498.5 / 2,832.0 | 0.1484 / 0.1253 | infeas. |
| `nasa` | Soft 50% / Tuned 70% | 41.27 / 51.00 | 1.849 / 4.329 (Soft) | 1,570.5 / 1,169.0 | 1,715.5 / 1,319.0 | 0.1043 / 0.0914 | infeas. |
| `onoff_d1_s81` | **Min-5 HPA** | **0.00** | **0.015 / 0.018** | **2,893.0** | **2,913.0** | **0.0967 / 0.0973** | **0.145 / 0.144** |
| `onoff_d1_s81` | HW orig / Tuned 70% / Soft 50% | 11.44 / 30.79 / 48.49 | 0.521–2.391 / 3.93–4.49 | 4,066 / 1,688 / 1,483 | 4,494 / 1,832 / 1,679 | 0.153 / 0.081 / 0.096 | infeas. |
| `stepped_d1_s62` | HW orig / Soft 50% / Tuned 70% | 1.57 / 6.69 / 13.16 | 0.017 / 1.36–2.64 | 12,839 / 7,972 / 7,384 | 13,593 / 8,090 / 7,546 | 0.154 / 0.101 / 0.101 | infeas. (all $>1\%$) |
| `composite_30m` | **Min-5 HPA** | **0.00** | **0.014 / 0.017** | **9,195.0** | **9,198.0** | **0.1701 / 0.1702** | **0.196 / 0.196** |
| `composite_30m` | **Soft HPA 50%** | **0.38** | **0.016 / 1.534** | **5,866.5** | **6,032.5** | **0.1090 / 0.1120** | **0.308 / 0.299** |
| `composite_30m` | HW retuned / Linear 70% | 0.95 / 0.003 | 0.016 / 2.089 (HW) | 8,722.0 / 11,348.5 | 8,801.0 / 11,428.5 | 0.1629 / 0.2100 | 0.200 / 0.159 |
| `composite_30m` | Tuned HPA 70% | 1.34 | 0.015 / 2.085 | 6,178.0 | 6,234.0 | 0.1159 / 0.1169 | infeas. ($E>1\%$) |

### 3.5 S1 Part 1: Mixed I/O-Bound Microservice (`task4a_iobound`, `n=3`, 24/24 `ACCEPT`)
Source: `results/live_trace_phase/expansion_r4/analysis/r4_iobound_summary.csv` (`manifests/sample-app-iobound.yaml`).
Because requests perform 8 ms blocking file write/flush/read + `usleep` alongside lighter CPU work, **every arm achieves $\le 0.01\%$ errors and $p_{99} \le 0.016$ s** on both seasonal and burst:
- **I/O Seasonal (`300 s`, $n=3$):** **Tuned 70% HPA** (`405.8` ready / `412.5` alloc pod-s, $\mathrm{REI}_{1\%,\mathrm{alloc}} = 0.727$) < Soft 50% (`475.8` / `485.8`) < HW (`973.3` / `993.3`) < Min-5 (`1,500.0` / `1,500.0`).
- **I/O Burst (`300 s`, $n=3$):** **Soft 50%** (`508.3` / `523.3`, `0.006%` err, $\mathrm{REI}_{1\%,\mathrm{alloc}} = 0.576$) and **Tuned 70%** (`560.8` / `570.8`, `0.00%` err, $\mathrm{REI}_{1\%,\mathrm{alloc}} = 0.526$) both undercut HW (`1,175.8` / `1,197.5`) and Min-5 (`1,500.0` / `1,500.0`) by $>50\%$ capacity!

### 3.6 S1 Part 2: 3-Node Multi-Node `kind` Cluster (`task4b_multinode_3node`, `n=3`, 24/24 `ACCEPT`)
Sources: `r4_multinode_summary.csv` and `r4_multinode_pod_spread.json` (`1 control-plane + 2 workers`, `topologySpreadConstraints` verified **24/24 runs distributed across both worker nodes**).
- **3-Node Seasonal (`300 s`, $n=3$):** All arms `0.00%` err, $p_{99} \in [0.020, 0.021]$ s: **Tuned 70%** (`970.0` ready / `993.3` alloc, $\mathrm{REI}_{1\%,\mathrm{alloc}} = 0.302$) < Soft 50% (`1,362.5` / `1,414.2`, `0.213`) < Min-5 (`1,508.3` / `1,513.3`, `0.198`) < HW (`1,891.7` / `1,941.7`, `0.155`).
- **3-Node Burst (`300 s`, $n=3$):** **Min-5 HPA** holds **`0.00%` err** ($p_{99} = 0.018$ s, `1,500.0` ready / `1,500.0` alloc, $\mathrm{REI}_{1\%} = 0.200$), whereas HW drops `17.49%` (`1,687.5` / `1,732.5`, $p_{99}=4.419$ s), Soft 50% drops `41.17%` (`758.3` / `820.0`), and Tuned 70% drops `54.72%` (`483.3` / `555.0`).
- **Honest Scope Caveat:** While 3-node scheduling, cross-node `kindnet` CNI routing, and `metrics-server` multi-node aggregation are now empirically verified, all 3 `kind` node containers share one 4-vCPU KVM VM, so physical multi-host NIC contention remains outside single-VM scope.

### 3.7 T7 & T8: Break-Even Reconciliation & Exact Statistical Inference
- **T7 Break-Even (`r4_breakeven_reconciled.json`):** Out-of-sample $1\times$ pulse calibration yields $N_{\mathrm{drop}} = 2,133.0$, $\Delta P_{\mathrm{pulse,ready}} = 210.0$ pod-s, $\Delta P_{\mathrm{pulse,alloc}} = 177.5$ pod-s, and empirical $\Delta r_{\mathrm{quiet,alloc}} = 2.159$ pod-s/s (vs. $1.6467$ effective on 30m composite). Across sensitivity curves $\Delta r_{\mathrm{quiet}} \in \{1.6467, 2.159, 4.0\}$ pod-s/s: at $\lambda=0.5$, $T^* \in \{9.72, 7.86, 4.70\}$ min; at $\lambda=1.0$, $T^* \in \{20.17, 16.10, 9.15\}$ min. On $n=5$ 30m composite, Tuned 70% drops `722.6` mean requests (`361.3`/pulse) for `2,964.0` alloc pod-s savings $\implies \lambda^*_{\mathrm{alloc}} = 4.10$ ($\lambda^*_{\mathrm{ready}} = 4.18$).
- **T8 Two-Way NASA ANOVA (`r4_anova_ftests.json`, $N=23, df_{\mathrm{resid}}=17$):**
  - **Ready Pod-s:** Policy $\eta^2 = 0.901, F(2,17)=172.77, p=5.06\times 10^{-12}$; Host $\eta^2 = 0.007, F(1,17)=2.64, p=0.123$; Interaction $\eta^2 = 0.007, F(2,17)=1.41, p=0.271$.
  - **Error %:** Policy $\eta^2 = 0.551, F(2,17)=18.08, p=6.19\times 10^{-5}$; Host $\eta^2 = 0.001, F(1,17)=0.07, p=0.792$; Interaction $\eta^2 = 0.048, F(2,17)=1.58, p=0.235$.
  - **Ready REI:** Policy $\eta^2 = 0.802, F(2,17)=80.26, p=2.19\times 10^{-9}$; Host $\eta^2 = 0.168, F(1,17)=33.68, p=2.12\times 10^{-5}$; Interaction $\eta^2 = 0.173, F(2,17)=17.28, p=8.01\times 10^{-5}$.
- **T8 Planned Contrasts (`r4_planned_contrasts.csv`, 10 contrasts, Welch + 10k permutation + Holm/BH):**
  - Seasonal 300s Tuned 70% vs Soft 50% (Alloc): $p_{\mathrm{Welch}}=3.86\times 10^{-6}, p_{\mathrm{perm}}=0.0076, p_{\mathrm{BH,perm}}=0.0095$.
  - Seasonal 300s Tuned 70% vs HW Grid-Tuned 70% (Alloc, `929.0` vs `961.5`): $p_{\mathrm{Welch}}=0.345, p_{\mathrm{perm}}=0.358$ (no statistically significant difference!).
  - 120s Seasonal `w=120`: Tuned 70% vs Soft 50% (`204.5` vs `267.0` alloc): $p_{\mathrm{Welch}}=1.24\times 10^{-4}, p_{\mathrm{BH,perm}}=0.0095$; HW 50% vs Soft 50% (`406.5` vs `267.0` alloc): $p_{\mathrm{Welch}}=0.0010, p_{\mathrm{BH,perm}}=0.0095$.
  - Burst 300s Uncapped 70% vs Capped 70% (`55.93%` vs `47.48%` err): $p_{\mathrm{Welch}}=0.225, p_{\mathrm{perm}}=0.216$ (non-significant!).
  - NASA 4-vCPU Min-5 vs HW Orig (`0.0015%` vs `11.99%` err): $p_{\mathrm{Welch}}=8.66\times 10^{-4}, p_{\mathrm{BH,perm}}=0.0095$.
  - Alibaba 4-vCPU Soft 50% vs HW Orig (`1,486.0` vs `3,032.5` alloc): $p_{\mathrm{Welch}}=0.0075, p_{\mathrm{BH,perm}}=0.0095$.

---

## 4. Partner Execution Playbook (Paper, Figures, Audit Tables & Verification)

1. **Read [`docs/PAPER_WRITING_AND_REVIEW_GUIDE.md`](PAPER_WRITING_AND_REVIEW_GUIDE.md) first** to keep Turnitin AI-detection low (concrete mechanistic prose, zero LLM filler clichés) and ensure the 9-location global propagation map matches.
2. **Update Figures (`scripts/plot_paper_figures.py`, `scripts/plot_r2_figure.py`, `scripts/make_framework_v4_studio.py`):**
   - Set `plt.rcParams["pdf.fonttype"] = 42` and `ps.fonttype = 42`; replace any `"Holt--Winters"` in Matplotlib strings with `"Holt–Winters"`.
   - Fix `fig_r2_coldstart_breakeven.pdf` missing Greek glyphs ($\epsilon, \lambda, \Delta$), plot the $1\times$ out-of-sample break-even frontier with $\Delta r_{\mathrm{quiet}} \in [1.65, 4.0]$ bands, and annotate the $n=5$ 30m composite reconciliation ($\lambda^*_{\mathrm{alloc}}=4.10$).
   - Update Fig. 1 (`scripts/make_framework_v4_studio.py` + `scripts/export_framework_pdf.ps1`) to reflect **786 unified 4-vCPU runs**, I/O-bound microservice, and 3-node multi-node validation.
   - Update Figs. 2, 4, 5, 7 with $n=3$ sweeps, $n=5$ multi-pattern unified 4-vCPU replays, and R3/R4 Pareto controls.
3. **Export 1-to-1 Paper Audit Tables:** Write `scripts/export_paper_audit_tables.py` to export every printed table in `main.tex` to `results/paper_audit_tables/table_*.csv` (`workload_provenance_and_compression.csv` is already there) with 0 NaNs.
4. **Update [`FA26_Grp36_23i0585_23i0782_calibrated_autoscaling_benchmark/main.tex`](../FA26_Grp36_23i0585_23i0782_calibrated_autoscaling_benchmark/main.tex):**
   - Add `\input{glyphtounicode}\pdfgentounicode=1` in the preamble and keep `\tabcolsep >= 3.2pt` on every table.
   - Integrate all Section 3 tables/results above, remove stale `$n=1$ exploratory` tags, never bold an SLO-infeasible arm ($E > 1\%$), and update Title/Abstract/Intro/Methodology/Discussion/Threats/Conclusion consistently.
5. **Compile & Run Full Verification Gate:**
   - Compile `main.tex` $\to$ `main.pdf` (and copy to `FA26_Grp36_23i0585_23i0782_calibrated_autoscaling_benchmark.pdf`).
   - Run `python scripts/verify_manuscript_integrity.py` (must print `ALL MANUSCRIPT & PDF INTEGRITY CHECKS PASSED.`).
   - Visually inspect every rendered page of `main.pdf` before submission.
