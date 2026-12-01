# Research Expansion & Overnight VM Execution Plan

**Target:** Elevate *Calibrated Autoscaling Benchmark* (`FA26_Grp36_23i0585_23i0782`) from a bounded single-node study with exploratory $n{=}1$ arms into a statistically complete, multi-predictor, multi-workload journal benchmark.

**Core Principle:** Every addition below directly extends the existing central thesis—*under which workload regimes and system constraints does predictive autoscaling justify its complexity over a properly calibrated reactive HPA?*—without drifting into an unrelated topic or padding with low-value experiments.

---

## 1. Honest Audit of Current Strengths & Remaining Gaps

### What is Already Strong
- **155/155 accepted randomized QoS runs** across Seasonal and Burst (Phases A–F), with 5,000-resample bootstrap 95% CIs, Cohen's $d$, and a 15-check integrity gate (`REJECT` / `INCONCLUSIVE`).
- **Sharp, non-trivial findings:**
  1. Raising `averageUtilization` from 50% to 70% alone accounts for nearly all seasonal capacity savings (`hpa_target70_only` = 915.0 pod-s vs. Tuned HPA = 920.0 pod-s), while 80% doubles hot-sample saturation (0.281 $\to$ 0.572).
  2. Under burst overload, unconstrained REI rewards high-drop controllers (Tuned HPA: 47.48% errors, REI 0.269), whereas **SLO-feasible efficiency** ($\mathrm{REI}_\epsilon$) and the Cost-vs-Error Pareto frontier show `hpa_tuned_min5` (0.00% errors, 1,500 pod-s) Pareto-dominates both original and retuned Holt–Winters.
  3. Offline forecasting (600 D1 scenarios + raw NASA/Alibaba) demonstrates that lower MAE (e.g., GBDT vs. Exponential Smoothing) does not automatically translate into live cluster efficiency.

### Remaining Scientific Gaps (What Reviewers Will Target Next)
1. **Unreplicated Multi-Pattern Matrix ($n{=}1$):** Alibaba, On/off, Growing, Stepped, Guarded Chaotic, and the Burst peak-RPS sweep are all $n{=}1$ with fixed run order. NASA Tuned is $n{=}2$ (two Repeat-3 attempts failed the 90% CPU coverage gate at 89.3%).
2. **Single Predictive Model Family Live:** Only Holt–Winters was evaluated in Kubernetes. Reviewers will ask: *Holt–Winters is a simple seasonal smoother—what happens if you run `jthomperoo` Linear Regression or an ML forecaster (GBDT, which won your offline D1/NASA/Alibaba benchmarks) inside the live cluster?*
3. **Time-Compression Distortion ($90\times$) & Pure Single-Regime Windows:** Compressing 15-minute D1 intervals into 10-second bins makes trends shorter than Kubernetes' 15-second `metrics-server` scrape and distorts the 300-second scale-down stabilization window. Furthermore, 300s pure-burst windows favor static `min5` floors only because there are no long quiet valleys afterward.
4. **Confounded Cadence & Cold-Start Effects:** PHPA polls every 10s (`syncPeriod=10000` ms) while Kubernetes HPA polls every 15s (`metrics-server` + HPA sync). Also, `php-apache` has a fast ~5s readiness probe; slower cold-starts (e.g., 15–20s) could shift the value of proactive scaling.
5. **Single-Workload & Single-Node Contention:** All live runs use CPU-bound `php-apache` on a single-node `kind` cluster where the `aiohttp` generator shares host CPUs. I/O-bound workloads (where CPU is a lagging/noisy indicator) and multi-node scheduling are untested.
6. **Deferred Modern Cloud Traces (Azure):** `docs/FUTURE_AZURE.md` outlines Azure Public Dataset integration, which remains unimplemented. NASA (1995) and Alibaba (3,489 10s points) are narrow real-world samples.

---

## 2. Prioritized Workstreams for the Remote VM

Ordered by **scientific value per hour of VM compute**. Workstreams 1–4 can run largely unattended overnight on your remote VM.

---

### Workstream 1: Statistical Completion of the Multi-Pattern & Sweep Matrices
**Goal:** Eliminate all $n{=}1$ "exploratory-only" caveats on the existing Protocol B matrix and sweeps so every table in the paper supports 95% bootstrap CIs and paired effect sizes.

#### What to Run (Overnight Batch 1)
1. **Repeat Multi-Pattern Protocol B ($n{=}5$ randomized per arm):**
   - Workloads: `alibaba_derived`, `onoff`, `growing`, `stepped`, `guarded_chaotic` (10–45 RPS).
   - Arms: `strawman_hpa` (50%), `calibrated_hpa` (70%), `holtwinters` (50%), `holtwinters_tuned` (70%, $m{=}8$ or matched period).
   - **Estimated runs:** $5 \text{ workloads} \times 4 \text{ arms} \times 5 \text{ repeats} = 100 \text{ runs}$ (~12–14 hours unattended).
   - *Note:* Stepped is 1,200s + 120s warmup = 22 min/run (20 runs = ~7.3 hours); the other four are 420s + 120s = 9 min/run (80 runs = ~12 hours). Split across two nights.
2. **Repair NASA Tuned ($n \ge 3$, ideally $n{=}5$):**
   - Re-run NASA-derived (`strawman_hpa`, `calibrated_hpa`, `holtwinters`, `holtwinters_tuned`) to $n{=}5$ randomized repeats on the remote VM (with dedicated CPU affinity so `metrics-server` does not drop below 90% sample coverage).
3. **Complete Burst & Seasonal Peak-RPS Sweeps ($n{=}3$ everywhere):**
   - Upgrade Burst sweep (40, 60, 80, 100, 120 RPS) from $n{=}1$ to $n{=}3$, and fill 60/100 RPS in the Seasonal sweep to $n{=}3$.

#### Expected Outcome
- Upgrades Table V (`tab:proto_b`) and Fig. 4/5 from descriptive $n{=}1$ observations to full Mean $\pm$ 95% CI comparisons.
- Resolves the NASA Tuned $n{=}2$ selection-bias threat.

---

### Workstream 2: Second & Third Live Predictive Controllers (Linear PHPA + Custom GBDT PHPA)
**Goal:** Directly connect RQ3 (offline forecasting) to live Kubernetes control by testing whether stronger offline predictors actually beat calibrated reactive HPA in a live cluster.

#### Why This Adds Huge Value
Right now, a reviewer can dismiss the paper's generality by saying *"Holt–Winters is weak on non-seasonal traffic; of course it lost."* Testing **Linear Regression** (built into `jthomperoo/predictive-horizontal-pod-autoscaler:v0.13.2`) and a **Custom ML/GBDT Predictor** (via `jthomperoo`'s HTTP/custom model hook) closes that loophole completely.

#### Concrete Implementation Steps
1. **Built-in Linear PHPA (`policies/phpa-linear.yaml`):**
   - `jthomperoo` natively supports `type: Linear` (`lookAhead`, `historySize`).
   - Create two policies: `phpa-linear-50.yaml` (50% target, `lookAhead: 20000`, `historySize: 6`) and `phpa-linear-70.yaml` (70% target).
2. **Custom GBDT/Persistence PHPA Sidecar (`policies/phpa-gbdt.yaml`):**
   - `jthomperoo` PHPA supports custom external prediction endpoints (`type: Custom` / HTTP webhook or command hook in the Custom Pod Autoscaler framework).
   - Deploy a lightweight Python FastAPI/Flask sidecar inside `phpa-system` that maintains the rolling window of observed pod/CPU metrics, runs a pre-trained `HistGradientBoostingRegressor` (matching your offline D1/NASA/Alibaba model), and returns the predicted replica/CPU target.
   - Also test a **1-step Persistence / EWMA-tuned PHPA** as a control to isolate ML complexity vs. simple smoothing.
3. **Live Evaluation ($n{=}5$):**
   - Run on Seasonal (300s), Burst (300s), Growing (420s), and On/Off (420s).
   - Measure **controller inference latency & CPU overhead** alongside pod-seconds, error rate, $p_{95}$, and $\mathrm{REI}_\epsilon$.

#### Expected Outcome
- Answers the missing link in RQ3: *Does GBDT's offline MAE advantage over Holt–Winters translate into better live $\mathrm{REI}_\epsilon$, or do 15s `metrics-server` lag and pod readiness delays neutralize ML complexity?*

---

### Workstream 3: Azure Public Dataset Integration (Offline + Regime-Stratified Live Replay)
**Goal:** Execute and expand `docs/FUTURE_AZURE.md` using modern production cloud traces from `Azure/AzurePublicDataset`.

#### Datasets to Add
1. **Azure Public Dataset v2 (VM CPU Utilization, 2019):**
   - 5-minute granularity VM CPU traces from Microsoft Azure (`vm_cpu_readings`).
   - Sample a documented, reproducible subset (e.g., 500–1,000 VMs with complete 7-day or 14-day contiguous windows, hashed with SHA-256).
2. **Azure Functions Invocation Trace 2021 (`AzureFunctionsInvocationTraceForTwoWeeksJan2021`):**
   - Serverless invocation timestamps and durations—ideal for **bursty/spiky** real-world request-rate traces (unlike VM CPU utilization, this gives true request arrival patterns!).

#### Execution Plan
1. **Phase A — Offline Regime Characterization & Forecasting (Remote VM CPU):**
   - Segment traces into 24h/48h windows; compute transparent time-series features: Coefficient of Variation (CoV), lag-1 autocorrelation (ACF1), FFT spectral entropy, peak-to-mean ratio, and linear trend slope.
   - Apply the **rule-based regime classifier** (from `docs/course/Research_Development_Plan.md`) to label windows into `{Stationary/Diurnal, Ramp/Growing, Spike/Burst, Chaotic}` (with fixed-seed k-means as secondary validation).
   - Run the exact same leakage-safe rolling-origin stack (`persistence`, `moving_average`, `exponential_smoothing`, `HistGradientBoostingRegressor`) per regime.
   - Store under `results/azure_forecasting/` with `evaluation_protocol.json`, `evidence_manifest.json`, and `scripts/verify_azure_forecasting.py`.
2. **Phase B — Live Replay of Contrasting Azure Regimes on `kind` ($n{=}5$):**
   - Select 1 representative window from each of the 4 Azure regimes (4 windows total), normalize via the frozen `LIVE_TRACE_PROTOCOL.md` to bounded RPS schedules, and run:
     - `strawman_hpa` (50%), `calibrated_hpa` (70%), `hpa_tuned_min5`, `holtwinters_tuned`, and `phpa_linear_70` / `phpa_gbdt`.

#### Expected Outcome
- Replaces the "only 1995 NASA + truncated Alibaba" critique with **modern production Azure traces** stratified by interpretable workload regimes.

---

### Workstream 4: Composite Multi-Regime Traces & Extended-Duration (Low-Compression) Replays
**Goal:** Stress-test the `hpa_tuned_min5` finding and eliminate the $90\times$ time-compression validity threat.

#### Why This Matters
In `main.tex`, `hpa_tuned_min5` Pareto-dominated Holt–Winters on a 300s burst trace. However, as Section VI-C admits, a fixed `min5` floor wastes pods during quiet periods. Over a realistic composite cycle, **does `hpa_tuned_min5` still win, or do dynamic controllers (Tuned HPA `min1` or PHPA) overtake it?**

#### What to Run (Overnight Batch on Remote VM)
1. **Composite Multi-Regime Trace (30–45 minutes per run, $n{=}3$):**
   - Construct a frozen, deterministic 30-minute schedule:
     `Quiet (5 min @ 10 RPS) -> Seasonal Wave (8 min @ 20–80 RPS) -> Sharp Burst (4 min @ 100 RPS) -> Quiet Valley (8 min @ 10 RPS) -> Growing Ramp (5 min @ 15–90 RPS)`.
   - Compare `strawman_hpa`, `calibrated_hpa` ($R_{\min}{=}1$), `hpa_tuned_min5` ($R_{\min}{=}5$), `holtwinters_tuned`, and a **Closed-Loop Regime-Adaptive Controller** (Component B implemented as an actual live Python controller that monitors rolling CoV/RPS slope and switches between `calibrated_hpa` and `PHPA` or adjusts `minReplicas`).
2. **Low-Compression / Native-Timescale Control (30–60 minutes, $n{=}3$):**
   - Run D1 Seasonal and Stepped at **$10\times$ or $15\times$ compression** (instead of $90\times$) so that plateaus last 10–15 minutes and Kubernetes' 300s scale-down stabilization window and 15s `metrics-server` scrape behave realistically.

---

### Workstream 5: Mechanistic Isolation Experiments (Cadence, Cold-Start, & Cluster Architecture)
**Goal:** Isolate *why* controllers differ in Kubernetes—separating forecasting skill from polling cadence, pod startup latency, and host contention.

#### Three Targeted Controls
1. **Sync-Cadence Control (10s vs. 15s):**
   - Run `holtwinters` and `holtwinters_tuned` with `syncPeriod: 15000` (15s, matching HPA) alongside `10000` (10s) on Seasonal and Burst ($n{=}5$).
   - **Answers:** How much of PHPA's "early response" was simply polling every 10s instead of 15s?
2. **Pod Cold-Start / Readiness-Delay Sensitivity:**
   - Add a configurable startup delay (e.g., `initialDelaySeconds` / readiness sleep of `5s` vs. `15s` vs. `30s`) to the test container.
   - **Answers:** Does a longer pod boot time (common in JVM/Python ML services) create a regime where proactive scaling genuinely outperforms `calibrated_hpa` and narrows the gap with `hpa_tuned_min5`?
3. **Multi-Node `kind` & Generator Isolation:**
   - Configure `manifests/live/kind.yaml` on the remote VM with **1 control-plane + 2–3 worker nodes**, and pin the `aiohttp` load generator to host CPUs excluded from all `kind` nodes (or run the generator from a second VM/container).
   - **Answers:** Eliminates the same-host CPU contention limitation in Section VII and captures realistic multi-node pod scheduling latency.

---

### Workstream 6: Second Workload Archetype (I/O-Bound / Mixed Latency Service)
**Goal:** Test whether the CPU-target calibration finding (`70%` knee) holds when the application is **not** purely CPU-bound.

#### Concrete Setup
- Keep the harness identical, but deploy a second lightweight target service (e.g., a small Python/Go HTTP service with a configurable `io_sleep_ms` + `cpu_work` mix, backed by an in-cluster Redis or simulated downstream delay, or a lightweight subset of **TeaStore**).
- Compare:
  1. CPU-based `strawman_hpa` (50%) vs. `calibrated_hpa` (70%) vs. `holtwinters`.
  2. **Request-rate / Concurrency-based scaling** (e.g., **KEDA** `http-add-on` or Prometheus RPS scaler) vs. CPU-based HPA/PHPA.
- **Why it fits:** Directly tests whether the "70% CPU target calibration" rule breaks down when CPU utilization is decoupled from request latency—providing clear, honest boundary conditions for practitioners.

---

## 3. Practical Overnight VM Execution Strategy

To maximize reliability and avoid wasted overnight compute (remembering the host-freeze lessons from the 20–120 RPS chaotic runs):

1. **Pre-Flight Safety & Watchdog (`configs/guarded_chaotic_safety.json`):**
   - Always keep `safety_watchdog.py` active with CPU pinning (`cpuset_cpus` separating `kind` workers from the `aiohttp` generator) and memory/PSI limits.
   - Never run unguarded high-concurrency (>512 in-flight) bursts without first running a 1-repeat smoke test.
2. **Suggested 5-Night Remote VM Schedule:**
   - **Night 1:** Workstream 1A — Complete `n=5` randomized repeats for `alibaba_derived`, `onoff`, `growing`, `guarded_chaotic`, and `nasa` Tuned repair (~12h).
   - **Night 2:** Workstream 1B — Complete `n=5` for `stepped` (1,200s) + upgrade Seasonal/Burst RPS sweeps to `n=3` (~12h).
   - **Night 3:** Workstream 5 — Cadence control (`syncPeriod=15000` vs `10000`) + Cold-start readiness sweep (`5s`, `15s`, `30s`) on Burst & Seasonal ($n{=}5$) (~10h).
   - **Night 4:** Workstream 2 — Live `Linear` PHPA + custom `GBDT` PHPA sidecar across Seasonal, Burst, Growing, On/off ($n{=}5$) (~10h).
   - **Night 5:** Workstream 3 & 4 — Azure Phase A (CPU-only offline characterization + forecasting, runs in parallel anytime) + Azure Phase B live replays + 30-min Composite Multi-Regime trace ($n{=}3$) (~12h).
   - **Night 6 (Optional/Stretch):** Workstream 6 — Multi-node `kind` + I/O-bound service / KEDA comparison ($n{=}3$).
3. **Immutable Evidence Discipline:**
   - Save all new campaigns under distinct directories (e.g., `results/live_trace_phase/v2_multipatterm_n5/`, `results/azure_forecasting/`, `results/live_trace_phase/composite_30m/`) without overwriting the accepted 155-run revision campaign.
   - Run the existing 15-check integrity gate (`analyze_runs.py`) and add verifier scripts (`verify_azure_forecasting.py`, etc.) so every new claim is backed by SHA-256 manifests and deterministic CSVs.

---

## 4. Summary of Paper Impact

| Addition | Eliminates Which Critique? | Strengthens Which Section? |
|---|---|---|
| **Workstream 1** ($n{=}5$ multi-pattern + sweeps) | "$n{=}1$ exploratory / NASA $n{=}2$ bias" | Tables IV, V, Fig. 4–5 (full CIs) |
| **Workstream 2** (Linear + GBDT live PHPA) | "Only tested Holt–Winters live" | RQ3 linkage, Controller Comparison |
| **Workstream 3** (Azure VM + Functions traces) | "Only 1995 NASA & small Alibaba prefix" | External Validity, Regime Taxonomy |
| **Workstream 4** (30-min composite + low-compression) | "$90\times$ distortion & static `min5` valley waste" | Burst Pareto & Adaptive Control |
| **Workstream 5** (Cadence + cold-start + multi-node) | "10s vs 15s confound & host contention" | Mechanistic Attribution & Validity |
| **Workstream 6** (I/O-bound + KEDA RPS scaling) | "CPU-bound `php-apache` only" | Practitioner Guidance & Scope |
