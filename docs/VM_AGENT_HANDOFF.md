# VM Agent Handoff — Calibrated Autoscaling Benchmark (R2 Campaign)

**Host:** `dev1.corp.curatech.pk` (4 vCPU, 7.6 GiB RAM)  
**Project Directory:** `~/calibrated-autoscaling-benchmark`  
**Python Environment:** `~/calibrated-bench-venv/bin/python`  
**Kubernetes Cluster:** `kind` (`calibrated-live` / `calibrated-live-control-plane`)

---

## 1. What is Currently Running
- **Script:** `scripts/live/run_expansion_r2.py`
- **Goal:** 176-run R2 reviewer-response campaign (~27 hours total):
  - **Batch R2-1 (38 runs):** Full 50/60/65/70/75/80% HPA target frontier on Seasonal & Burst.
  - **Batch R2-2 (27 runs):** 4-vCPU Host Unification Bridge on exact frozen `nasa.csv` and `alibaba.csv` traces.
  - **Batch R2-3 (70 runs):** Variable cold-start distributions (`Uniform[5,25]s` and `LogNormal`).
  - **Batch R2-4 (41 runs):** `composite_30m` repeat 3 + 600s burst-frequency break-even validation (`1x/2x/3x`).
- **Checkpointing:** Every completed run writes a `COMPLETE` marker file and appends a JSON record to:
  `results/live_trace_phase/expansion_r2/r2_ledger.jsonl`
- **Log file:**
  `results/live_trace_phase/expansion_r2/r2_runner.log`

---

## 2. How to Pause & Resume (For Other Agents / Maintenance)

Because this VM has **4 vCPUs and 7.6 GiB RAM**, do **not** run heavy builds, Docker compiles, or high-load tasks while `run_expansion_r2.py` is actively running—it will cause host CPU contention and fail the benchmark's `dispatch_p99 <= 100 ms` integrity gate.

### To Pause Cleanly:
```bash
~/calibrated-autoscaling-benchmark/pause_research.sh
```
This creates `~/calibrated-autoscaling-benchmark/PAUSE_EXPANSION` and waits for the current run to finish cleanly. All prior runs are already saved and checkpointed.

*(If urgent, you can `pkill -f run_expansion_r2.py && pkill -f run_trace.py`; any half-finished run will be automatically quarantined and re-run on resume.)*

### To Resume After Your Work is Done:
```bash
~/calibrated-autoscaling-benchmark/resume_research.sh
```
This removes `PAUSE_EXPANSION` and restarts `run_expansion_r2.py` in the background, automatically skipping all runs that already have a `COMPLETE` marker.

### To Check Progress Anytime:
```bash
tail -n 20 ~/calibrated-autoscaling-benchmark/results/live_trace_phase/expansion_r2/r2_runner.log
wc -l ~/calibrated-autoscaling-benchmark/results/live_trace_phase/expansion_r2/r2_ledger.jsonl
```
