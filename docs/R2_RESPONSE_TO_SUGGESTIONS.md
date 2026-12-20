# Point-by-Point Response to Reviewer & Advisor Suggestions (R2)

**Manuscript:** *Calibrated Autoscaling Benchmark (FA26 Grp 36)*  
**Status:** All computational experiments, statistical analyses, and artifact verification completed (`515 / 515` accepted QoS runs across Core/Ablation, Extended, and R2 suites). Exact manuscript edits and LaTeX tables are compiled in [R2_MANUSCRIPT_UPDATES.md](R2_MANUSCRIPT_UPDATES.md).

---

## Title Alternatives
We evaluated both suggested titles:
- *"Calibration Matters More Than Forecasting: A Controlled Reversal of Predictive Autoscaling Gains in Kubernetes"*
- *"When Floors Beat Forecasts: Burst Protection, Readiness Delay, and the Limits of Predictive Autoscaling"*

We recommend adopting the first title (or a combined variant) because it directly pairs with RLScale-Bench (`arXiv:2605.26418`) and foregrounds the broader methodological insight (*baseline calibration > model sophistication*).

---

## Literature Positioning & Differentiation

### 1. RLScale-Bench (`arXiv:2605.26418`, 2026)
- **Action:** We prepared explicit differentiation text for Section II-A and Section V-A positioning our benchmark as the time-series forecasting counterpart to RLScale-Bench's DRL study: RLScale-Bench demonstrated that six DRL controllers lose on cost to a calibrated rule-based HPA across 240 runs, and we demonstrate that lightweight time-series forecasters (Holt--Winters, Linear PHPA) likewise lose on efficiency to a calibrated reactive HPA on serviceable traffic—establishing baseline calibration as a first-order confound across controller families.

### 2. Beshley et al., *AI-Based Proactive Autoscaling Technique for Web Applications in Kubernetes* (IEEE TCSET 2026, `doi:10.1109/TCSET65181.2026.11461141`)
- **Action:** We verified the exact bibliographic metadata and prepared an explicit reconciliation paragraph + BibTeX entry (`\bibitem{beshley2026}`). We explain that their reported 87% SLA violation reduction over reactive HPA differs from our burst findings due to: (a) an uncalibrated reactive HPA baseline without a matched minimum-replica floor, (b) a hybrid Holt--Winters + LSTM MSE-based selector rather than single-model Holt--Winters, and (c) SLA violation definitions tied to tail-latency thresholds rather than scheduled-request error rate.

### 3. CNCF Blog: *Scale before the spike: Predictive autoscaling for GPU workloads on Kubernetes* (Nagaraj & Karthik, Aug 28, 2026)
- **Action:** Added `\bibitem{cncf2026gpu}` and supporting discussion noting that production GPU scaling confirms our readiness-delay mechanism: proactive forecasting yields net value primarily when provisioning lags exceed 30\,s--300\,s alongside repeatable periodicity, whereas sub-30\,s container startup leaves little margin over calibrated reactive baselines.

---

## Point-by-Point Response to Numbered Suggestions

### Suggestion 1 — Break-Even Burst Frequency Cost Model for Pre-Warmed Floors
- **What we did:** Derived a closed-form break-even inter-arrival model $T^*_{\text{burst}}(\lambda, d) = T_{\text{pulse}} + (\lambda N_{\text{drop}}(d) - \Delta P_{\text{pulse}})/\Delta r_{\text{quiet}}$, upgraded `composite_30m` to $n{=}3$, and executed **36 new 600\,s live runs** across three burst frequencies (`burst_freq_1x_600s`, `2x`, `3x`; $T_{\text{inter}} \in \{600, 300, 200\}\,\text{s}$, $n{=}3$ per arm).
- **Key result:** On 60\,s 80\,RPS pulses ($N_{\text{drop}} \approx 1,463$ drops/pulse), `Min-5 HPA` eliminates all drops (`0.00%` error, $p_{99} \le 0.017$\,s, `3,000.0` pod-s) with break-even penalty ratios $\lambda^* = 0.65, 0.37, 0.25$\,pod-s/drop at $1\times, 2\times, 3\times$ frequency—and at $3\times$ (`200 s` inter-arrival), `Min-5 HPA` is even **cheaper in raw pod-seconds** than `HW retuned` (`3,000.0` vs. `3,955.0` pod-s at `10.12%` error). On `composite_30m` ($n{=}3$), `Min-5 HPA` adds `+50.1%` capacity (`9,216.7` vs. `6,175.0` pod-s) to remove the remaining `1.83%` drops ($\lambda^* = 3.07$\,pod-s/drop).
- **Artifacts:** `results/live_trace_phase/expansion_r2/analysis/r2_breakeven_model.csv`, `r2_breakeven_summary.json`.

### Suggestion 2 — Unifying the 8-vCPU and 4-vCPU Comparisons
- **What we did:** First audited `host_headroom.memtotal_kb` across all `metrics.jsonl` logs (`host_audit.csv`), discovering that **all 515 Core/Ablation + Extended + R2 QoS runs executed on the exact same 4-vCPU `dev1` VM** (`7,944,060 KiB` RAM)—meaning the split-host framing in the prior draft was a manuscript attribution error, and only the 22 earlier Oct 2026 multi-pattern replays ran on the 8-vCPU host. Second, we ran a **27-run 4-vCPU Host Unification Bridge** (`nasa` and `alibaba`, $n{=}3$ per arm) and computed a two-way variance decomposition ($\text{Host} \times \text{Policy}$).
- **Key result:** On NASA, policy choice accounts for **92.8% of variance in pod-seconds** ($\eta^2_{\text{policy}} = 0.928$ vs. $\eta^2_{\text{host}} = 0.0008$), **59.8% in error rate** ($\eta^2_{\text{host}} = 0.0003$), and **63.8% in REI** ($\eta^2_{\text{host}} = 0.081$). On Alibaba 4-vCPU ($n{=}3$), reactive HPA maintains its exact lead over Holt--Winters at `0.00%` errors.
- **Artifacts:** `results/live_trace_phase/expansion_r2/analysis/host_audit.csv`, `r2_host_unification.csv`, `r2_host_anova.json`.

### Suggestion 3 — Full Tail Latency (`p99`, `p99.9`) & Multi-Threshold SLO Violations (`200 ms`, `500 ms`, `1 s`)
- **What we did:** Re-processed raw `requests.csv` across all **515 accepted runs** to compute `p50`, `p90`, `p95`, `p99`, `p99.9`, `max`, empirical CDF buckets, and scheduled-denominator SLO violation rates at `200 ms`, `500 ms`, and `1,000 ms` with 5,000-resample bootstrap 95% CIs.
- **Key result:** Tail metrics expose overload masked by `p95`: on `azure_llm_burst_300s`, `Tuned 70% HPA` has `p95 = 0.087 s` and `0.05%` error, yet **`p99 = 0.979 s`** (`p99.9 = 1.690 s`, `2.00%` violating `200 ms`). On 300\,s burst, `HW` (`p95 = 2.604 s`) still hits `p99 = 4.529 s` (`21.65%` violating `200 ms`), whereas `Min-5 HPA` and `Linear 70%` keep `p99 <= 0.019 s` (`0.00%` violations at all three thresholds).
- **Artifacts:** `results/live_trace_phase/expansion_r2/analysis/tail_slo_all_runs.csv`, `tail_slo_summary_ci.csv`.

### Suggestion 4 — Addressing IEEE TCSET 2026 (`beshley2026`)
- **What we did:** Verified the exact IEEE TCSET 2026 paper (`10.1109/TCSET65181.2026.11461141`) and added a full differentiation section in `R2_MANUSCRIPT_UPDATES.md` (Section 3).

### Suggestion 5 — Explicit RLScale-Bench Differentiation (`rlscale2026`)
- **What we did:** Added explicit Related Work and Discussion paragraphs positioning our benchmark alongside RLScale-Bench (`arXiv:2605.26418`) in `R2_MANUSCRIPT_UPDATES.md` (Section 3).

### Suggestion 6 — Complete `50%--80%` HPA Target-Utilization Frontier (`50, 60, 65, 70, 75, 80%`)
- **What we did:** Added three new policies (`hpa-target50.yaml`, `hpa-target65.yaml`, `hpa-target75.yaml`) with identical `300 s/50%` scale-down and `+4/60 s` scale-up behavior, and ran **38 new runs** so every target from `50%` to `80%` has $n \ge 5$ on both Seasonal and Burst at 5\,s readiness.
- **Key result:** On Seasonal (`0.00%` errors throughout), pod-seconds decline monotonically to **75%** (`1,165.0 -> 1,046.5 -> 931.5 -> 908.7 -> 800.5 pod-s`, REI `0.375`) before rebounding slightly at **80%** (`823.0 pod-s`, hot fraction `0.533`). Thus **65%--75%** is the true capacity-saturation knee (`70%` keeps `hot_frac = 0.281 < 0.30`; `75%` minimizes pod-seconds at `hot_frac = 0.417`). On Burst, all $R_{\min}{=}1$ targets fail $\epsilon \le 1\%$ (`24.03%--47.48%` errors).
- **Artifacts:** `results/live_trace_phase/expansion_r2/analysis/r2_target_frontier.csv`.

### Suggestion 7 — Variable Cold-Start Readiness Distributions (`Uniform[5,25]s` & `LogNormal`)
- **What we did:** Built two dedicated manifests (`sample-app-coldstart-uniform.yaml`, `sample-app-coldstart-lognormal.yaml`) logging each container's exact random startup delay (`COLD_START_DELAY_S`), and ran **70 live burst runs** ($n{=}10$ for `calibrated_hpa`, `holtwinters_tuned`, `linear_70`; $n{=}5$ for `hpa_tuned_min5`), capturing **388 pod startup realizations**.
- **Key result:** Across both `Uniform[5,25]s` (mean `15.48 s`, SD `5.96 s`) and `LogNormal` (mean `15.92 s`, median `14.10 s`, max `45.00 s`), `Tuned 70% HPA` suffers wide error variance (`12.67%--63.80%` Uniform; `14.04%--56.63%` LogNormal), and `HW retuned` spans `12.36%--25.87%`. `Min-5 HPA` maintains **`0.00%` errors with zero variance** at `1,500.0 pod-s` (`29.7%--31.4%` cheaper than `Linear 70%`).
- **Artifacts:** `results/live_trace_phase/expansion_r2/analysis/r2_variable_coldstart_dist.csv`, `r2_coldstart_realizations.csv`.
