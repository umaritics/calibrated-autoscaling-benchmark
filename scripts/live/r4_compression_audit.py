#!/usr/bin/env python3
"""Quantify 90x workload compression distortion and standardize unit provenance across all workloads (S4)."""
from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
TRACES = ROOT / "data/live_traces"
OUT_DIR = ROOT / "results/paper_audit_tables"


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    specs = [
        ("seasonal_qos_300s.csv", "D1 Synthetic Seasonal", "15 min pod_count proxy", 900, 10, 90),
        ("burst_qos_300s.csv", "D1 Synthetic Burst", "15 min pod_count proxy", 900, 10, 90),
        ("onoff_d1_s81.csv", "D1 Synthetic On/off (s81)", "15 min pod_count proxy", 900, 10, 90),
        ("stepped_d1_s62.csv", "D1 Synthetic Stepped (s62)", "15 min pod_count proxy", 900, 10, 90),
        ("nasa.csv", "NASA Jul 1995 HTTP", "15 min HTTP req count", 900, 10, 90),
        ("alibaba.csv", "Alibaba 2018 c_1", "Irregular ~10s CPU %", 10, 10, 1),
        ("azure_llm_diurnal_300s.csv", "Azure LLM 2024 Diurnal", "10s trace RPS", 10, 10, 1),
        ("azure_llm_burst_300s.csv", "Azure LLM 2024 Burst", "10s trace RPS", 10, 10, 1),
        ("composite_30m.csv", "30-min Composite", "10s synthetic RPS", 10, 10, 1),
    ]
    rows = []
    for fname, label, native_unit, native_bin_s, replay_bin_s, accel in specs:
        fp = TRACES / fname
        if not fp.exists():
            continue
        df = pd.read_csv(fp)
        rps = pd.to_numeric(df["target_rps"], errors="coerce").dropna().to_numpy(dtype=float)
        # Reconstruct 15s Metrics Server window sampling over 10s bins
        dur = len(rps) * replay_bin_s
        t15 = np.arange(0, dur, 15)
        idx15 = np.minimum(len(rps) - 1, t15 // replay_bin_s)
        rps15 = rps[idx15]
        rel_jumps = np.abs(np.diff(rps15)) / float(rps.max()) if len(rps15) > 1 and rps.max() > 0 else np.array([0.0])
        rho1 = float(np.corrcoef(rps[:-1], rps[1:])[0, 1]) if len(rps) > 2 and np.std(rps) > 0 else 0.0
        rows.append({
            "workload": label,
            "file": fname,
            "native_unit": native_unit,
            "native_bin_s": native_bin_s,
            "replay_bin_s": replay_bin_s,
            "compression_factor": accel,
            "native_bin_to_scrape15s": round(native_bin_s / 15.0, 2),
            "replay_bin_to_scrape15s": round(replay_bin_s / 15.0, 2),
            "mean_15s_rel_jump_pct": round(100.0 * float(rel_jumps.mean()), 2),
            "p95_15s_rel_jump_pct": round(100.0 * float(np.quantile(rel_jumps, 0.95)), 2),
            "lag1_autocorr": round(rho1, 4),
            "rps_min": round(float(rps.min()), 2),
            "rps_max": round(float(rps.max()), 2),
        })

    out = pd.DataFrame(rows)
    out.to_csv(OUT_DIR / "workload_provenance_and_compression.csv", index=False)
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
