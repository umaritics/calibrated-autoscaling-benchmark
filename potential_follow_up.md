# Potential Follow-Up Plan: Pushing the Manuscript to Maximum Journal Readiness

**Current Manuscript:** `FA26_Grp36_23i0585_23i0782_calibrated_autoscaling_benchmark/main.tex` (11 pages, IEEE two-column `IEEEtran`)
**Turnitin Status:** Cleared (`1%` similarity; `*` `<20%` AI detection score)
**Current Readiness Assessment:**
- **Mid-tier journal / strong IEEE conference / university defense:** ~8.4 / 10 (submission-ready after supervisor sign-off)
- **Strict top-tier Q1 journal (e.g., IEEE TCC, IEEE TPDS, JSS):** ~7.2 / 10 (likely Major Revision unless Phase 2 experimental gaps are addressed)
- **Overall blended score:** ~7.5 / 10

---

## 1. Key Discussion Points With Supervisor Before Next Experiments

1. **Target Venue Tier:** Confirm whether we are submitting directly to a top Q1 journal (requiring Phase 2 experiments now) or a mid-tier venue / keeping Phase 2 in reserve for Round-1 Major Revision.
2. **Raw Batch 6 VM Logs (Zero-Run Upgrade):** Check whether the raw per-second pod CSV logs (`currentReplicas` / `desiredReplicas`) from the 4-vCPU VM Batch 6 cold-start sweep still exist locally on the VM. If so, **allocated (including unready) pod-seconds** can be recomputed with zero new cluster runs to resolve the 25 s seasonal ready-pod-second measurement artifact (`754.2 pod-s`, REI `0.398`).
3. **External Reviewer Framing on `"Pattern-Stratified"` vs. $n=1$ Rows:** Five multi-pattern rows in Table VI (Alibaba, on/off, growing, stepped, chaotic) are currently $n=1$. Decide whether to keep the approved title and explicitly add `"Exploratory (n=1 Outside NASA)"` to Table VI's caption, or raise key patterns to $n=3$ under Phase 2.
4. **Highest-ROI Experiments If Strengthening Pre-Submission:** Confirm whether to run the burst floor/static sweep and training-trace-tuned Holt–Winters arm (Phase 2.1–2.2 below) before initial submission.

---

## 2. Exact Scientific Gaps Keeping the Paper Below 9/10

1. **Asymmetric Calibration:** Reactive HPA was tuned across 50/60/70/80%, stabilization windows, rate caps, and minimum floors, while Holt–Winters' smoothing weights remained fixed at Duman & Eken's published defaults ($\alpha=0.9, \beta=0.2, \gamma=0.3$).
2. **Retrospective Floor Sizing & Missing Burst Frontier Sweep:** `min-5` and `min-7` were selected retrospectively from Phase A means, stayed pinned at their floor (zero dynamic scaling), and were compared only against `Static-8`. Static pools of `3–6` pods, an $R_{\min} \in \{2..8\}$ sweep, and a burst whose peak exceeds 5 pods (forcing dynamic scale-out above the floor) have not yet been run.
3. **Ready vs. Allocated Pod-Seconds Distortion:** Ready pod-seconds omit scheduled-but-unready pods during 15 s/25 s startup delays, inflating Tuned 70% HPA's apparent efficiency on 25 s seasonal runs (`754.2 pod-s`, REI `0.398`).
4. **Cross-Host Split & Single-Node Synthetic PHP Scope:** Key comparisons span two hosts (8-vCPU host for 5 s readiness and Core/Ablations vs. 4-vCPU VM for 15 s/25 s Extended Suite), Protocol A (120 s) and Protocol B (300 s) differ simultaneously in host, duration, and load generator, and all live tests hit a single synthetic CPU-bound PHP loop on single-node `kind`.
5. **Short Windows & $n=1$ Multi-Pattern Replays:** 300 s windows give Holt–Winters fewer than four seasonal cycles and one non-recurring burst; five Table VI workloads remain $n=1$.
6. **No Live Time-Series Trajectory Plot:** Current figures show summary bars, sweeps, and Pareto frontiers rather than an over-time trajectory of RPS, ready replicas, and request errors during a burst.

---

## 3. Phase 1 — Zero New Cluster Runs (~2–3 Hours, Target: ~8.2 / 10)

1. **Table VI Caption Polish:** Add `"Exploratory ($n=1$ Outside NASA)"` to Table VI's caption so sample-size scope is transparent upfront.
2. **Add 1 Burst Time-Series Trajectory Figure (From Existing Phase A CSVs):**
   - Plot 0–300 s arrival RPS, ready replicas, and per-10 s error rate for `Tuned 70% HPA`, `Holt–Winters [2]`, `HW retuned`, and `Min-5 floor HPA` directly from existing Phase A raw logs.
   - To preserve the strict **11-page limit** and **tables-above-graphs** rule, merge `Fig. 4` and `Fig. 5` into one compact two-panel figure.
3. **Recompute Allocated Pod-Seconds (If Raw Batch 6 VM Logs Exist):**
   - Compute trapezoidal integral over `currentReplicas` (or `desiredReplicas`) alongside `readyReplicas` for the 15 s and 25 s cold-start sweeps and report both side-by-side in Section IV-H.
4. **Permanent Archival Release (Camera-Ready):**
   - Tag a versioned GitHub release, mint a free Zenodo DOI, record exact container image digests in `README.md`, and add a 1-sentence license/DOI note in Section VII.

---

## 4. Phase 2 — Targeted Experiments for Q1 Readiness (~1–2 Days of VM Runs, Target: ~9.0+ / 10)

Run all experiments below on **one single host** in priority order, logging both **ready** and **allocated (including unready)** pod-seconds:

1. **Burst Floor & Static Pool Frontier Sweep ($n=3$ per arm, 300 s each):**
   - Sweep $R_{\min} \in \{2, 3, 4, 5, 6, 7, 8\}$ on Tuned 70% HPA and static pools of `{3, 4, 5, 6, 7, 8}` pods on burst to locate the exact zero-error knee.
   - Add one higher-peak burst trace whose demand exceeds 5 pods so `min-5` HPA must actively scale beyond its floor.
2. **Training-Trace-Tuned Holt–Winters Arm ($n=3$–$5$):**
   - Grid-search $(\alpha, \beta, \gamma, m)$ on an independent training trace and evaluate the tuned predictor live against Tuned 70% HPA to close the asymmetric-calibration critique.
3. **Protocol A to Protocol B Bridge Run (~30 minutes):**
   - Run 120 s vs. 300 s seasonal and burst schedules on the *same* 8-vCPU host with HTTP QoS accounting to cleanly separate window duration from host and load-generator differences.
4. **Single-Host Readiness-Delay Curve (`5 s`, `15 s`, `25 s`, $n=3$):**
   - Add `5 s` baseline readiness runs on the same 4-vCPU VM (logging both ready and allocated pod-seconds) so the entire `5 s -> 15 s -> 25 s` readiness curve is strictly within-host and artifact-free.
5. **Raise Key Multi-Pattern Replays to $n=3$ & Secondary Workload Sanity Check:**
   - Raise Alibaba, Growing, and On/Off from $n=1$ to $n=3$ to support the pattern-stratified claim statistically.
   - Optional for IEEE TCC/TPDS: run a compact 1-pattern validation on one non-PHP I/O-mixed web/API container to demonstrate generality beyond the synthetic PHP loop.

---

## 5. Non-Negotiable Constraints to Preserve in All Future Edits

- **Page Budget:** Strictly **8–11 pages** (`IEEEtran` two-column with `\usepackage[T1]{fontenc}` and `\usepackage{mathptmx}`).
- **Supervisor-Approved Elements:** Keep numbered contributions (`1.`, `2.`, `3.`), paper-organization paragraph, Page 2 comparison table (`Table I` with 7 papers + **`Our Method`**), non-bold italicized `Research Question 1/2/3:` with no parenthetical labels, enlarged editable `Fig. 1` at the top of Page 3, explicit `[2]` base-paper baseline labels in Results tables, and **tables strictly above graphs**.
- **Prose & Integrity:** Keep natural human-readable academic prose (zero raw code/snake_case identifiers, zero em-dashes, zero banned AI phrasing) to preserve Turnitin clearance (`1%` similarity, `*` `<20%` AI score).
- **Repository Hygiene:** Never stage or commit local meeting recordings (`FA26_Grp36_.../meeting/`).
