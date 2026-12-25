# VM Agent Handoff — Calibrated Autoscaling Benchmark (R3 Campaign)

**Host:** `dev1.corp.curatech.pk` (4 vCPU, 7.6 GiB RAM)  
**Project Directory:** `~/calibrated-autoscaling-benchmark`  
**Python Environment:** `~/calibrated-bench-venv/bin/python`  
**Kubernetes Cluster:** `kind` (`calibrated-live` / `calibrated-live-control-plane`)

---

## 1. What is Currently Running
- **Script:** `scripts/live/run_expansion_r3.py`
- **Goal:** 71-run R3 Q1 follow-up campaign (~8.5 hours total):
  - **Task 1 (13 runs):** Uncapped 70% burst HPA (`hpa_target70_uncapped_down300`, `hpa_target70_only`)
  - **Task 2A (48 runs):** Floor sweep (`R_min=2..8`) + static pools (`3..6`) + 140 RPS high-peak burst
  - **Task 2B (10 runs):** Training-trace-tuned Holt–Winters (`phpa-holtwinters-gridtuned.yaml`)
- **Checkpointing:** `COMPLETE` marker per run + `results/live_trace_phase/expansion_r3/r3_ledger.jsonl`
- **Log file:** `results/live_trace_phase/expansion_r3/r3_runner.log`

---

## 2. How to Pause & Resume
- **Pause cleanly:** `~/calibrated-autoscaling-benchmark/pause_research.sh`
- **Resume:** `~/calibrated-autoscaling-benchmark/resume_research.sh`
- **Check progress:** `wc -l ~/calibrated-autoscaling-benchmark/results/live_trace_phase/expansion_r3/r3_ledger.jsonl`
