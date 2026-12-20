# R2 Manuscript Updates Guide (`main.tex` Integration Blueprint)

**Important Note for Co-Author:** `main.tex` has **not** been modified directly. Every section below contains exact, verified numbers, ready-to-paste LaTeX tables, equations, and BibTeX entries derived from the completed **515-run** QoS corpus (`155` Core/Ablation + `184` Extended + `176` R2 runs; **515 / 515 ACCEPT**) so you can update `main.tex` cleanly without missing any detail.

---

## 1. Title Recommendation

Of the two suggested alternatives in `SuggestionsG036.txt`:
- **Option A:** *"Calibration Matters More Than Forecasting: A Controlled Reversal of Predictive Autoscaling Gains in Kubernetes"*
- **Option B:** *"When Floors Beat Forecasts: Burst Protection, Readiness Delay, and the Limits of Predictive Autoscaling"*

**Recommended Title:** **Option A** (or a tight hybrid: *"When Floors Beat Forecasts: Calibration, Readiness Delay, and the Limits of Predictive Autoscaling in Kubernetes"*).  
- **Why Option A is strongest for a journal:** It directly pairs with RLScale-Bench (*"When Does Deep RL Beat Calibrated Baselines?"*, `arXiv:2605.26418`), foregrounds the methodological contribution (*calibration > model sophistication*), and frames the negative/conditional result as a generalizable benchmark finding rather than a one-off case study.
- **If you prefer Option B:** It highlights the actionable systems mechanism (`min-5` floor + readiness delay). Either works; update `\title{...}` and `\markboth{...}` in `main.tex` accordingly.

---

## 2. Critical Host-Attribution Correction (Fixes Suggestion 2)

### What `host_audit.csv` Proved
Inspecting `host_headroom.memtotal_kb` in raw `metrics.jsonl` across all `COMPLETE` runs (`results/live_trace_phase/expansion_r2/analysis/host_audit.csv`) revealed:
- **ALL 155 Core/Ablation runs (`revision_campaign`)**, **ALL 184 Extended Suite runs (`expansion_v2`)**, and **ALL 176 R2 runs (`expansion_r2`)**—**515 / 515 QoS runs total**—executed on the **exact same 4-vCPU / `7,944,060 KiB` (~7.6 GiB) RAM `kind` VM (`dev1`)**.
- Only the **22 earlier multi-pattern replays** (Oct 2026: `nasa_three_repeat`, `alibaba`, `onoff`, `growing`, `stepped`, `guarded_chaotic`) ran on the **8-vCPU / `20,164,312 KiB` RAM** host, and the **18 historical capacity-only runs** ran on Docker Desktop v1.36.1.

### Exact Places in `main.tex` to Correct
1. **Abstract, Section I, Section III-A, Table IV/V captions, and Section VI:**
   - Remove the erroneous claim that the 155-run Core/Ablation campaign ran on an 8-vCPU host while the 184-run Extended Suite ran on a 4-vCPU VM. State accurately that **all 515 QoS campaign runs (`155 + 184 + 176`) ran on the unified 4-vCPU VM**, eliminating cross-host confounding across the entire Core, Ablation, Sensitivity, Cadence, Linear, Azure 2024, Composite, Cold-Start, and Break-Even corpus.
   - Update total QoS corpus count from **339** to **515 accepted QoS runs** (plus 18 historical + 22 earlier 8-vCPU multi-pattern replays + 27 new 4-vCPU NASA/Alibaba bridge runs).
   - Update manifest count from **18** to **21 Kubernetes policies** (adding `hpa-target50.yaml`, `hpa-target65.yaml`, `hpa-target75.yaml`) plus **2 variable cold-start manifests** (`sample-app-coldstart-uniform.yaml`, `sample-app-coldstart-lognormal.yaml`).

---

## 3. New Verified Citations & Related Work / Discussion Text (Suggestions 4, 5 & CNCF Blog)

### Ready-to-Paste BibTeX Entries (Add to `\begin{thebibliography}{99}`)

```bibtex
\bibitem{beshley2026}
H.~Beshley, S.~Vilhutskyi, M.~Beshley, and M.~Gregu\v{s}, ``AI-Based Proactive Autoscaling Technique for Web Applications in Kubernetes,'' in \emph{Proc. 2026 IEEE 18th Int. Conf. on Advanced Trends in Radioelectronics, Telecommunications and Computer Engineering (TCSET)}, 2026, doi:10.1109/TCSET65181.2026.11461141.

\bibitem{cncf2026gpu}
R.~Nagaraj and B.~N.~Karthik, ``Scale before the spike: Predictive autoscaling for GPU workloads on Kubernetes,'' Cloud Native Computing Foundation (CNCF) Blog, Aug.~28, 2026. [Online]. Available: \url{https://www.cncf.io/blog/2026/08/28/scale-before-the-spike-predictive-autoscaling-for-gpu-workloads-on-kubernetes/}
```

### Text to Add in Section II (`Related Work`) & Section V (`Discussion`)

1. **RLScale-Bench Positioning (Section II-A & Section V-A):**
   > ``RLScale-Bench~\cite{rlscale2026} showed that deep reinforcement learning gains evaporate against a calibrated rule-based controller across 240 Kubernetes runs. We show that lightweight predictive gains (Holt--Winters) likewise evaporate against a calibrated reactive HPA on serviceable traffic. Together, these results suggest that baseline calibration is a first-order confound in Kubernetes autoscaling research, regardless of whether the challenger is reinforcement learning or time-series forecasting.''

2. **Reconciling Contradictory IEEE TCSET 2026 Result (Section II-B & Section V-B):**
   > ``Beshley et al.~\cite{beshley2026} report an 87\% SLA violation reduction using a hybrid Holt--Winters + LSTM selector over reactive HPA on stochastic Kubernetes traffic. That discrepancy with our burst findings can be explained by three factors: (a) their reactive HPA baseline is not shown to be calibration-tuned or matched with a minimum-replica floor; (b) their hybrid architecture combines Holt--Winters with an LSTM selector selected by MSE, whereas our `HW retuned' arm only adjusts Holt--Winters' target and seasonal period; and (c) their SLA violation metric captures tail-latency threshold breaches rather than scheduled-request error rate alone. Our results confirm that single-model Holt--Winters is insufficient for burst protection against a calibrated floor, while hybrid sequence selectors~\cite{beshley2026} remain an important avenue for future controlled benchmarking.''

3. **CNCF 2026 GPU Predictive Autoscaling Corroboration (Section II-C or Section V-B):**
   > ``Industry engineering reports on GPU Kubernetes clusters~\cite{cncf2026gpu} similarly observe that predictive scaling pays off primarily when provisioning lags exceed 30\,s--300\,s (e.g., CUDA/driver initialization) alongside repeatable diurnal peaks, whereas sub-30\,s pod startup regimes leave little margin for forecast timing over calibrated reactive rules.''

---

## 4. Ready-to-Paste Results & LaTeX Tables for Suggestions 1, 2, 3, 6, 7

### A. Full Tail Latency (`p95`, `p99`, `p99.9`) & Multi-Threshold SLO Violations (`200 ms`, `500 ms`, `1 s`) — Suggestion 3
**Source:** `results/live_trace_phase/expansion_r2/analysis/tail_slo_summary_ci.csv` (all 515 accepted runs).

| Workload | Arm ($n$) | Err. (%) | $p_{95}$ (s) | $p_{99}$ (s) | $p_{99.9}$ (s) | SLO$>0.2$\,s (%) | SLO$>0.5$\,s (%) | SLO$>1.0$\,s (%) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Seasonal (300s) | Soft HPA 50% (5) | 0.00 | 0.015 | 0.018 | 0.024 | 0.00 | 0.00 | 0.00 |
| Seasonal (300s) | Tuned HPA 70% (5) | 0.00 | 0.015 | 0.018 | 0.027 | 0.00 | 0.00 | 0.00 |
| Seasonal (300s) | Holt--Winters (5) | 0.00 | 0.016 | 0.018 | 0.025 | 0.00 | 0.00 | 0.00 |
| Seasonal (300s) | HW retuned (5) | 0.00 | 0.016 | 0.018 | 0.024 | 0.00 | 0.00 | 0.00 |
| Burst (300s) | Soft HPA 50% (5) | 26.11 | 3.233 | 4.619 | 4.965 | 39.28 | 38.63 | 37.35 |
| Burst (300s) | Tuned HPA 70% (5) | 47.48 | 4.181 | 4.827 | 4.973 | 59.51 | 58.79 | 57.73 |
| Burst (300s) | Holt--Winters (5) | 12.44 | 2.604 | 4.529 | 4.944 | 21.65 | 20.90 | 19.72 |
| Burst (300s) | HW retuned (5) | 17.92 | 2.280 | 4.530 | 4.947 | 25.71 | 25.14 | 24.35 |
| Burst (300s) | Min-5 HPA (3) | **0.00** | **0.016** | **0.018** | **0.023** | **0.00** | **0.00** | **0.00** |
| Burst (300s) | Min-7 HPA (3) | **0.00** | **0.016** | **0.019** | **0.026** | **0.00** | **0.00** | **0.00** |
| Burst (300s) | Linear 70% (5) | **0.00** | **0.016** | **0.019** | **0.032** | **0.00** | **0.00** | **0.00** |
| Azure Burst | Tuned HPA 70% (3) | 0.05 | 0.087 | 0.979 | 1.690 | 2.00 | 1.61 | 1.29 |
| Azure Burst | Soft HPA 50% (3) | 0.13 | 0.160 | 2.551 | 3.527 | 3.87 | 3.44 | 2.76 |
| Azure Burst | Min-5 / HW ret. / Lin70 (3) | **0.00** | **0.016** | **0.019--0.020** | **0.026--0.032** | **0.00** | **0.00** | **0.00** |

**Key Insight for Text:** On `azure_llm_burst_300s`, `calibrated_hpa` looks nearly error-free at $p_{95}{=}0.087$\,s ($0.05\%$ error), **yet $p_{99}$ jumps to $0.979$\,s ($p_{99.9}{=}1.690$\,s)** and $2.00\%$ of requests violate a 200\,ms SLO ($1.61\%$ at 500\,ms). On 300\,s burst, even Holt--Winters' $p_{95}$ of $2.28$--$2.60$\,s masks $p_{99} \approx 4.53$\,s ($21.65\%$--$25.71\%$ violating 200\,ms), whereas `Min-5 HPA` and `Linear 70%` hold $p_{99} \le 0.019$\,s and $0.00\%$ violations across all three SLO thresholds.

---

### B. Complete 50%--80% HPA Target-Utilization Frontier (5\,s Readiness) — Suggestion 6
**Source:** `results/live_trace_phase/expansion_r2/analysis/r2_target_frontier.csv` (all targets share identical 300\,s/50\% scale-down and $+4$/60\,s scale-up policies at 5\,s readiness).

```latex
\begin{table*}[!t]
\caption{HPA Target-Utilization Frontier (50\%--80\%, Identical 300\,s/50\% Down and +4/60\,s Up Policies, 5\,s Readiness, Mean [95\% CI])}
\label{tab:target_frontier}
\centering
\scriptsize
\setlength{\tabcolsep}{3.0pt}
\begin{adjustbox}{max width=\textwidth}
\begin{tabular}{@{}llrrrrrrr@{}}
\toprule
Pattern & Target ($n$) & Err.\ (\%) & $p_{99}$ (s) & SLO$>$0.5\,s (\%) & Pod-s [95\% CI] & Hot Frac. & REI [95\% CI] \\
\midrule
Seasonal & 50\% (5) & 0.00 & 0.017 & 0.00 & 1165.0 [1152.0, 1183.0] & 0.070 & 0.258 [0.254, 0.260] \\
Seasonal & 60\% (5) & 0.00 & 0.018 & 0.001 & 1046.5 [997.5, 1092.5] & 0.100 & 0.287 [0.275, 0.301] \\
Seasonal & 65\% (5) & 0.00 & 0.016 & 0.00 & 931.5 [900.0, 967.5] & 0.190 & 0.323 [0.311, 0.333] \\
Seasonal & 70\% (8) & 0.00 & 0.018 & 0.00 & 908.7 [888.4, 929.4] & 0.281 & 0.330 [0.323, 0.338] \\
Seasonal & 75\% (5) & 0.00 & 0.017 & 0.00 & \textbf{800.5 [784.5, 816.0]} & 0.417 & \textbf{0.375 [0.368, 0.383]} \\
Seasonal & 80\% (5) & 0.00 & 0.018 & 0.00 & 823.0 [785.0, 864.5] & 0.533 & 0.366 [0.348, 0.383] \\
\midrule
Burst & 50\% (5) & 30.23 & 4.713 & 43.14 & 1072.0 [972.0, 1217.0] & 0.289 & 0.195 [0.189, 0.201] \\
Burst & 60\% (5) & 40.97 & 4.751 & 51.90 & 639.5 [489.0, 867.5] & 0.423 & 0.281 [0.261, 0.302] \\
Burst & 65\% (5) & 25.15 & 4.725 & 37.82 & 998.5 [811.5, 1242.5] & 0.273 & 0.231 [0.203, 0.251] \\
Burst & 70\% (5) & 47.48 & 4.827 & 58.79 & \textbf{591.0 [521.0, 693.0]} & 0.496 & 0.269 [0.237, 0.300] \\
Burst & 75\% (5) & \textbf{24.03} & 4.696 & \textbf{37.22} & 846.5 [674.5, 1018.5] & 0.277 & 0.275 [0.250, 0.300] \\
Burst & 80\% (5) & 37.32 & 4.737 & 48.27 & 661.5 [520.5, 799.5] & 0.408 & \textbf{0.295 [0.240, 0.350]} \\
\bottomrule
\end{tabular}
\end{adjustbox}
\end{table*}
```

**Key Nuance to Highlight in Section V-A:**
- On **Seasonal**, capacity drops monotonically from 50\% to **75\%** (`1,165.0 -> 800.5 pod-s`, REI `0.375`), then **plateaus/rebounds slightly at 80%** (`823.0 pod-s`, hot fraction `0.533`). Thus **65\%--75\%** forms the true capacity-saturation knee (`hot_frac` jumps `0.190 -> 0.281 -> 0.417 -> 0.533`), with **70\%** representing the balanced midpoint (`hot_frac < 0.30`, `REI = 0.330`) and **75\%** achieving the empirical minimum capacity (`800.5 pod-s`) before CPU saturation triggers extra scale-outs at 80\%.
- On **Burst**, all $R_{\min}{=}1$ targets fail the production SLO ($\epsilon \le 1\%$) with `24.03%--47.48%` errors because Kubernetes' 10\% tolerance deadband and integer `ceil` step thresholds (`4->5` pods) create non-monotonic scaling triggers on the initial spike.

---

### C. Unified 8-vCPU vs. 4-vCPU Host Comparison & Two-Way ANOVA — Suggestion 2
**Source:** `results/live_trace_phase/expansion_r2/analysis/r2_host_unification.csv` & `r2_host_anova.json`.

- **NASA Two-Way Variance Decomposition ($\text{Host} \in \{\text{8-vCPU}, \text{4-vCPU}\} \times \text{Policy} \in \{\text{Soft}, \text{Tuned 70\%}, \text{HW}\}$):**
  - **Pod-seconds:** $\eta^2_{\text{policy}} = 0.928$ (**92.8%** of total variance) vs. $\eta^2_{\text{host}} = 0.0008$ (**0.08%**) and $\eta^2_{\text{interaction}} = 0.025$ (**2.5%**).
  - **Error rate:** $\eta^2_{\text{policy}} = 0.598$ (**59.8%**) vs. $\eta^2_{\text{host}} = 0.0003$ (**0.03%**) and $\eta^2_{\text{interaction}} = 0.078$ (**7.8%**).
  - **REI:** $\eta^2_{\text{policy}} = 0.638$ (**63.8%**) vs. $\eta^2_{\text{host}} = 0.081$ (**8.1%**) and $\eta^2_{\text{interaction}} = 0.200$ (**20.0%**).
  - **Cross-host NASA comparison (4-vCPU $n{=}3$ vs. 8-vCPU $n{=}2$--$3$):**
    - *Soft HPA (50%):* 4-vCPU `35.50%` err, `1,680.8` pod-s (REI `0.158`) vs. 8-vCPU `44.76%` err, `1,192.5` pod-s (REI `0.197`).
    - *Tuned HPA (70%):* 4-vCPU `51.34%` err, `1,155.0` pod-s (REI `0.177`) vs. 8-vCPU `37.75%` err, `915.0` pod-s (REI `0.286`).
    - *Holt--Winters (50%):* 4-vCPU `13.77%` err, `3,282.5` pod-s (REI `0.111`) vs. 8-vCPU `18.04%` err, `3,479.2` pod-s (REI `0.099`).
    - *Min-5 HPA (4-vCPU, $n{=}3$):* `0.003%` err ($p_{99}{=}0.017$\,s), `2,781.7` pod-s (REI `0.151`) — beats Holt--Winters on both error rate and capacity on the 4-vCPU VM!
  - **Cross-host Alibaba comparison (4-vCPU $n{=}3$ vs. 8-vCPU $n{=}1$):**
    - All arms achieve `0.00%` errors ($p_{99} \le 0.019$\,s on 4-vCPU). On 4-vCPU, Soft HPA (`1,399.2` pod-s, REI `0.300`) and Tuned HPA (`1,705.8` pod-s, REI `0.247`) both beat HW retuned (`2,030.0` pod-s, REI `0.220`) and original HW (`2,773.3` pod-s, REI `0.159`), preserving the exact reactive-over-predictive ranking from the 8-vCPU host.

---

### D. Variable Cold-Start Distributions (`Uniform[5,25]s` & `LogNormal`) — Suggestion 7
**Source:** `results/live_trace_phase/expansion_r2/analysis/r2_variable_coldstart_dist.csv` & `r2_coldstart_realizations.csv` (70 accepted runs; 388 total pod startup delays logged via `COLD_START_DELAY_S`).

- **Empirical Pod Startup Delay Realizations:**
  - `Uniform[5,25]s` ($N{=}194$ pod starts): mean `15.48 s` (SD `5.96 s`), median `15.78 s`, range `5.21--24.75 s`.
  - `LogNormal` ($\mu{=}\ln 13.5$, $\sigma{=}0.45$, clipped $[3,45]$\,s; $N{=}194$ pod starts): mean `15.92 s` (SD `7.96 s`), median `14.10 s`, range `3.13--45.00 s`.

```latex
\begin{table*}[!t]
\caption{Variable Cold-Start Distributions on 300\,s Burst ($n{=}10$ for Dynamic Arms, $n{=}5$ for Min-5 Floor)}
\label{tab:var_coldstart}
\centering
\scriptsize
\setlength{\tabcolsep}{3.0pt}
\begin{adjustbox}{max width=\textwidth}
\begin{tabular}{@{}llrrrrrrr@{}}
\toprule
Delay Dist. & Arm ($n$) & Err.\ Mean$\pm$SD (\%) & Err.\ Med.\ [IQR] & Err.\ [Min, Max] & $p_{99}$ (s) & SLO$>$0.5\,s (\%) & Pod-s [95\% CI] & REI \\
\midrule
Uniform [5,25]\,s & Tuned 70\% (10) & 44.41$\pm$15.56 & 44.78 [21.11] & [12.67, 63.80] & 4.811 & 56.29 & \textbf{588.0 [484.5, 731.0]} & \textbf{0.291} \\
Uniform [5,25]\,s & HW retuned (10) & 16.97$\pm$4.60 & 14.95 [4.54] & [12.36, 25.87] & 4.547 & 26.00 & 1318.7 [1275.7, 1367.3] & 0.189 \\
Uniform [5,25]\,s & Min-5 HPA (5) & \textbf{0.00$\pm$0.00} & \textbf{0.00 [0.00]} & [0.00, 0.00] & \textbf{0.017} & \textbf{0.00} & 1500.0 [1500.0, 1500.0] & 0.200 \\
Uniform [5,25]\,s & Linear 70\% (10) & \textbf{0.00$\pm$0.00} & \textbf{0.00 [0.00]} & [0.00, 0.00] & 0.018 & \textbf{0.00} & 2186.0 [1940.5, 2445.3] & 0.142 \\
\midrule
LogNormal & Tuned 70\% (10) & 42.91$\pm$15.08 & 47.68 [10.13] & [14.04, 56.63] & 4.755 & 54.31 & \textbf{576.0 [472.0, 705.7]} & \textbf{0.308} \\
LogNormal & HW retuned (10) & 19.46$\pm$4.00 & 20.17 [6.86] & [13.91, 24.41] & 4.602 & 28.93 & 1380.2 [1262.2, 1507.5] & 0.179 \\
LogNormal & Min-5 HPA (5) & \textbf{0.00$\pm$0.00} & \textbf{0.00 [0.00]} & [0.00, 0.00] & \textbf{0.017} & \textbf{0.00} & 1500.0 [1500.0, 1500.0] & 0.200 \\
LogNormal & Linear 70\% (10) & \textbf{0.00$\pm$0.00} & \textbf{0.00 [0.00]} & [0.00, 0.00] & 0.018 & \textbf{0.00} & 2133.7 [1953.5, 2317.5] & 0.144 \\
\bottomrule
\end{tabular}
\end{adjustbox}
\end{table*}
```

**Key Takeaway:** Under realistic stochastic cold-start jitter, `Tuned 70% HPA` exhibits massive run-to-run dispersion (`12.67%--63.80%` error range under Uniform, `14.04%--56.63%` under LogNormal), and `HW retuned` spans `12.36%--25.87%`, whereas `Min-5 HPA` holds **`0.00%` errors with zero variance** at `1,500.0 pod-s` (`31.4%` cheaper than `Linear 70%` on Uniform and `29.7%` cheaper on LogNormal).

---

### E. Break-Even Burst Frequency Cost Model & Empirical Validation — Suggestion 1
**Source:** `results/live_trace_phase/expansion_r2/analysis/r2_breakeven_model.csv` & `r2_breakeven_summary.json`.

#### Closed-Form Design Rule
Let a periodic burst workload alternate between a quiet valley (requiring $R_{\text{val}}$ pods) and a burst pulse of duration $T_{\text{pulse}}$ occurring every $T_{\text{inter}}$ seconds, where single-floor reactive HPA drops $N_{\text{drop}}(d)$ requests per pulse as a function of readiness delay $d$. Let $\lambda = c_{\text{err}} / c_{\text{pod-s}}$ denote the operator's SLA penalty ratio (equivalent pod-seconds per dropped request), and $\Delta r_{\text{quiet}}$ denote the excess idle pod-seconds per quiet second held by floor $R_{\min} > R_{\text{val}}$. The pre-warmed floor outperforms $R_{\min}{=}1$ reactive HPA in total cost ($P + \lambda N_{\text{drop}}$) whenever the burst inter-arrival time $T_{\text{inter}}$ satisfies:
$$T_{\text{inter}} \le T^*( \lambda, d ) = T_{\text{pulse}} + \frac{\lambda \cdot N_{\text{drop}}(d) - \Delta P_{\text{pulse}}}{\Delta r_{\text{quiet}}}.$$

#### Empirical Validation (`600 s` Burst-Frequency Suite, $n{=}3$, & `30 min` Composite, $n{=}3$)
- **`burst_freq_1x_600s` (1 × 60\,s @ 80\,RPS burst in 600\,s, $T_{\text{inter}}{=}600$\,s):**
  - `Tuned 70%`: `20.91%` err (`2,133` drops), `1,620.0` pod-s ($p_{99}{=}4.570$\,s).
  - `HW retuned`: `20.47%` err, `1,878.3` pod-s ($p_{99}{=}4.578$\,s).
  - `Min-5 HPA`: **`0.00%` err**, `3,000.0` pod-s ($p_{99}{=}0.017$\,s) $\implies$ excess `+1,380.0` pod-s, break-even $\lambda^* = 0.65$\,pod-s/drop.
  - `Linear 70%`: **`0.00%` err**, `3,554.2` pod-s ($p_{99}{=}0.018$\,s).
- **`burst_freq_2x_600s` (2 × 60\,s bursts in 600\,s, $T_{\text{inter}}{=}300$\,s):**
  - `Tuned 70%`: `16.94%` err (`2,439` drops), `2,104.2` pod-s; `HW retuned`: `9.46%` err, `2,752.5` pod-s; `Min-5 HPA`: **`0.00%` err**, `3,000.0` pod-s ($\lambda^* = 0.37$\,pod-s/drop); `Linear 70%`: `0.00%` err, `3,927.5` pod-s.
- **`burst_freq_3x_600s` (3 × 60\,s bursts in 600\,s, $T_{\text{inter}}{=}200$\,s):**
  - `Tuned 70%`: `16.69%` err (`3,105` drops), `2,226.7` pod-s; `HW retuned`: `10.12%` err, `3,955.0` pod-s; `Min-5 HPA`: **`0.00%` err**, `3,000.0` pod-s ($\lambda^* = 0.25$\,pod-s/drop, **cheaper than `HW retuned` AND `0.00%` errors**); `Linear 70%`: `0.00%` err, `4,900.0` pod-s.
- **`composite_30m` (1,800\,s multi-regime, $n{=}3$):**
  - `Tuned 70%`: `1.83%` err (`990` drops), `6,175.0` pod-s (REI `0.286`, $p_{99}{=}2.589$\,s); `HW retuned`: `1.13%` err, `8,428.3` pod-s; `Min-5 HPA`: **`0.00%` err**, `9,216.7` pod-s ($\lambda^* = 3.07$\,pod-s/drop); `Linear 70%`: `0.004%` err, `11,292.5` pod-s.

**Practical Design Rule for Practitioners:** Across our measured `60 s` 80\,RPS bursts ($N_{\text{drop}} \approx 1,463$ drops/pulse, stabilized $\Delta r_{\text{quiet}} \approx 2.0$\,pod-s/s), if an operator values each dropped request at $\lambda = 0.5$\,pod-s (or $\lambda = 1.0$\,pod-s), a pre-warmed floor (`Min-5`) beats single-replica reactive HPA whenever bursts arrive at least once every **$7.1$\,min** (or **$13.2$\,min**). When bursts are rarer than $T^*_{\text{burst}}$ (e.g., once per 30\,min composite), $R_{\min}{=}1$ Tuned 70\% HPA saves 33\% capacity unless strict $\epsilon \le 1\%$ SLO compliance is mandatory.

---

## 5. Figure Updates Checklist
1. **Update Fig. 6 (Burst Pareto Frontier):** Add `50%` (`1,072.0, 30.23%`), `65%` (`998.5, 25.15%`), `75%` (`846.5, 24.03%`), and `Linear 70%` (`2,132.5, 0.00%`) so the full 50--80\% + floor + predictive Pareto frontier is visible.
2. **Optional New Figure (Recommended):** A 2-panel figure showing (a) Variable Cold-Start error boxplots (`Uniform` vs `LogNormal`, highlighting `Min-5` at 0.00\% vs `Tuned 70%` 12.7--63.8\%) and (b) the Break-Even Curve $T^*(\lambda)$ vs. burst inter-arrival time.
