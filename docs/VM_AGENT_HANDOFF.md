# VM Agent Handoff — Calibrated Autoscaling Benchmark

**Host:** `dev1.corp.curatech.pk` (4 vCPU, 7.6 GiB RAM)  
**Project Directory:** `~/calibrated-autoscaling-benchmark`  
**Python Environment:** `~/calibrated-bench-venv/bin/python`  
**Kubernetes Cluster:** `kind` (`calibrated-live` / `calibrated-live-control-plane`)

---

## 1. What is Currently Running
- **Script:** `scripts/live/run_expansion_batch1.py`
- **Goal:** Upgrade `alibaba_derived`, `onoff`, `growing`, and `guarded_chaotic` from `n=1` to `n=5` randomized repeats across 4 arms (`strawman_hpa`, `calibrated_hpa`, `holtwinters`, `holtwinters_tuned`) = 80 runs total (~9 min/run).
- **Checkpointing:** Every completed run writes a `COMPLETE` marker file and appends a JSON record to:
  `results/live_trace_phase/expansion_v2/batch1_multipatterm_n5/ledger.jsonl`
- **Log file:**
  `results/live_trace_phase/expansion_v2/batch1_runner.log`

---

## 2. How to Pause & Resume (For Other Agents / Maintenance)

Because this VM has **4 vCPUs and 7.6 GiB RAM**, do **not** run heavy builds, Docker compiles, or high-load tasks while `run_expansion_batch1.py` is actively running—it will cause host CPU contention and fail the benchmark's `dispatch_p99 <= 100 ms` integrity gate.

### To Pause Cleanly:
```bash
~/calibrated-autoscaling-benchmark/pause_research.sh
```
This creates `~/calibrated-autoscaling-benchmark/PAUSE_EXPANSION` and waits for the current ~9-minute run to finish cleanly. All prior runs are already saved and checkpointed.

*(If urgent, you can `pkill -f run_expansion_batch1.py && pkill -f run_trace.py`; any half-finished run will be automatically quarantined and re-run on resume.)*

### To Resume After Your Work is Done:
```bash
~/calibrated-autoscaling-benchmark/resume_research.sh
```
This removes `PAUSE_EXPANSION` and restarts `run_expansion_batch1.py` in the background, automatically skipping all runs that already have a `COMPLETE` marker.

### To Check Progress Anytime:
```bash
tail -n 20 ~/calibrated-autoscaling-benchmark/results/live_trace_phase/expansion_v2/batch1_runner.log
wc -l ~/calibrated-autoscaling-benchmark/results/live_trace_phase/expansion_v2/batch1_multipatterm_n5/ledger.jsonl
```
