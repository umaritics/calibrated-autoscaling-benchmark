#!/usr/bin/env python3
"""Zero-leakage held-out floor and static pool sizing (T2 / Must-Fix #3).
Derives a-priori capacity floors strictly from:
  1. Single-pod sustainable RPS capacity C_pod (from warmup/seasonal calibration runs, never burst test windows), and
  2. Held-out D1 training traces (*_train.csv) mapped to target peak RPS (80 RPS standard, 140 RPS high-peak).
Outputs: results/live_trace_phase/expansion_r4/analysis/r4_heldout_sizing.json
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data/phpa/phpa-datasets"
LIVE_BASE = ROOT / "results/live_trace_phase"
OUT_JSON = LIVE_BASE / "expansion_r4/analysis/r4_heldout_sizing.json"


def estimate_single_pod_capacity() -> dict:
    # From sample-app.yaml: 200 mCPU request, 500 mCPU limit.
    # Calibrated from seasonal_qos_300s (80 RPS peak, 0.00% err):
    #   Tuned 70% HPA uses ~902-929 alloc pod-s over 300s (mean ~3.09 pods for mean ~48.3 RPS -> ~15.6 RPS/pod average;
    #   at 80 RPS peak, 4-5 ready pods keep CPU < 70% of 200m = 140m).
    #   At 500 mCPU hard limit, a single pod saturates near ~22-25 RPS before PHP request queueing spikes >50ms.
    # Verify empirically from seasonal_qos_300s Phase A/B Tuned 70% HPA final/max ready pods:
    rev_all = pd.read_csv(LIVE_BASE / "revision_campaign/analysis/all_runs.csv")
    seas_70 = rev_all[(rev_all["dataset"] == "seasonal_qos_300s") & (rev_all["arm"] == "calibrated_hpa") & (rev_all["decision"] == "ACCEPT")]
    max_ready_mean = float(seas_70["max_ready"].mean()) if not seas_70.empty else 5.0
    # 80 RPS / max_ready_mean gives empirical sustainable per-pod RPS at 70% of 200 mCPU request
    c_pod_70 = 80.0 / max_ready_mean if max_ready_mean > 0 else 16.0
    # Limit-based saturation capacity (500 mCPU / 200 mCPU = 2.5x request -> ~22-25 RPS/pod)
    c_pod_limit = 22.0
    return {
        "c_pod_70pct_target_rps": round(c_pod_70, 2),
        "c_pod_limit_sustainable_rps": c_pod_limit,
        "seasonal_peak_80_max_ready_mean": round(max_ready_mean, 2),
    }


def main() -> None:
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    cap = estimate_single_pod_capacity()

    # Load held-out D1 burst training files (not test files!)
    train_files = sorted(DATA.glob("burst_*_train.csv"))
    if not train_files:
        raise FileNotFoundError(f"No burst_*_train.csv found in {DATA}")

    # Normalize each training trace to [20, 80] RPS and [20, 140] RPS (same affine rule as prepare_revision_traces.py)
    p95_80, p99_80, max_80 = [], [], []
    p95_140, p99_140, max_140 = [], [], []
    for fp in train_files:
        df = pd.read_csv(fp)
        vals = pd.to_numeric(df["pod_count"], errors="coerce").dropna().to_numpy(dtype=float)
        lo, hi = float(vals.min()), float(vals.max())
        if hi <= lo:
            continue
        rps80 = 20.0 + (80.0 - 20.0) * (vals - lo) / (hi - lo)
        rps140 = 20.0 + (140.0 - 20.0) * (vals - lo) / (hi - lo)
        p95_80.append(float(np.quantile(rps80, 0.95)))
        p99_80.append(float(np.quantile(rps80, 0.99)))
        max_80.append(float(rps80.max()))
        p95_140.append(float(np.quantile(rps140, 0.95)))
        p99_140.append(float(np.quantile(rps140, 0.99)))
        max_140.append(float(rps140.max()))

    # A-priori floor sizing without touching test windows:
    # 1. Limit-based static/floor sizing: ceil(peak_train / c_pod_limit)
    # 2. Target-consistent (70% CPU) floor sizing: ceil(peak_train / c_pod_70pct)
    peak80_design = float(np.mean(max_80))
    peak140_design = float(np.mean(max_140))

    r_static_limit_80 = math.ceil(peak80_design / cap["c_pod_limit_sustainable_rps"])
    r_floor_70_80 = math.ceil(peak80_design / cap["c_pod_70pct_target_rps"])
    r_static_limit_140 = math.ceil(peak140_design / cap["c_pod_limit_sustainable_rps"])
    r_floor_70_140 = math.ceil(peak140_design / cap["c_pod_70pct_target_rps"])

    out = {
        "n_train_scenarios": len(train_files),
        "single_pod_capacity": cap,
        "heldout_80rps_design": {
            "train_p95_rps_mean": round(float(np.mean(p95_80)), 2),
            "train_p99_rps_mean": round(float(np.mean(p99_80)), 2),
            "train_peak_rps": round(peak80_design, 2),
            "apriori_limit_static_pods": r_static_limit_80,
            "apriori_70pct_floor_pods": r_floor_70_80,
        },
        "heldout_140rps_design": {
            "train_p95_rps_mean": round(float(np.mean(p95_140)), 2),
            "train_p99_rps_mean": round(float(np.mean(p99_140)), 2),
            "train_peak_rps": round(peak140_design, 2),
            "apriori_limit_static_pods": r_static_limit_140,
            "apriori_70pct_floor_pods": r_floor_70_140,
        },
    }
    OUT_JSON.write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
