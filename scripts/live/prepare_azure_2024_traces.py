#!/usr/bin/env python3
"""Download Azure LLM Inference Trace 2024 (conv), aggregate to 10s bins,
create 2 contrasting 300s live replay schedules (diurnal & burst),
and create a 30-min composite multi-regime schedule.
"""
from __future__ import annotations

import csv
import hashlib
import json
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data" / "azure_2024"
LIVE_DIR = ROOT / "data" / "live_traces"
OUT_DIR = ROOT / "results" / "azure_forecasting"

URL = "https://raw.githubusercontent.com/Azure/AzurePublicDataset/master/data/AzureLLMInferenceTrace_conv.csv"


def write_schedule(path: Path, rps_bins: np.ndarray, bin_sec: int = 10) -> None:
    """Write deterministic 10s-bin schedule matching run_trace.py format."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["replay_second", "source_time", "source_value", "target_rps"])
        for idx, rps in enumerate(rps_bins):
            w.writerow([idx * bin_sec, f"bin_{idx}", round(float(rps), 4), round(float(rps), 6)])
    print(f"Wrote {path.name}: {len(rps_bins)} bins over {len(rps_bins)*bin_sec}s (RPS {rps_bins.min():.1f}..{rps_bins.max():.1f})")


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    raw_csv = DATA_DIR / "AzureLLMInferenceTrace_conv.csv"
    if not raw_csv.exists():
        print(f"Downloading {URL} ...")
        urllib.request.urlretrieve(URL, raw_csv)
    sha = hashlib.sha256(raw_csv.read_bytes()).hexdigest()

    df = pd.read_csv(raw_csv)
    ts_col = [c for c in df.columns if "time" in c.lower() or "stamp" in c.lower()][0]
    ts = pd.to_datetime(df[ts_col], utc=True)
    t0 = ts.min()
    bins = ((ts - t0).dt.total_seconds() // 10).astype(int)
    counts = bins.value_counts().sort_index()
    full_idx = np.arange(0, counts.index.max() + 1)
    series = counts.reindex(full_idx, fill_value=0).to_numpy(dtype=float)

    # Save 10s aggregated series
    pd.DataFrame({"bin_10s": full_idx, "requests": series}).to_csv(OUT_DIR / "azure_llm_conv_10s.csv", index=False)

    # Find 30-bin (300s) windows: one low-CoV steady/diurnal, one high-CoV bursty
    win = 30
    best_steady = (1e9, 0)
    best_burst = (-1.0, 0)
    for start in range(0, len(series) - win, 10):
        seg = series[start : start + win]
        if seg.mean() < 5:
            continue
        cov = seg.std() / (seg.mean() + 1e-9)
        if cov < best_steady[0]:
            best_steady = (cov, start)
        if cov > best_burst[0]:
            best_burst = (cov, start)

    def norm_to_rps(seg: np.ndarray, lo: float = 20.0, hi: float = 80.0) -> np.ndarray:
        smin, smax = seg.min(), seg.max()
        if smax - smin < 1e-9:
            return np.full_like(seg, (lo + hi) / 2.0)
        return lo + (seg - smin) / (smax - smin) * (hi - lo)

    steady_seg = norm_to_rps(series[best_steady[1] : best_steady[1] + win], 20.0, 60.0)
    burst_seg = norm_to_rps(series[best_burst[1] : best_burst[1] + win], 15.0, 85.0)

    write_schedule(LIVE_DIR / "azure_llm_diurnal_300s.csv", steady_seg)
    write_schedule(LIVE_DIR / "azure_llm_burst_300s.csv", burst_seg)

    # Also build 30-min (180 bins x 10s) composite multi-regime schedule:
    # Quiet (30 bins @ 10 RPS) -> Seasonal (48 bins @ 20-75) -> Burst (24 bins @ 15-85) -> Quiet (48 bins @ 10) -> Ramp (30 bins @ 15-80)
    q1 = np.full(30, 10.0)
    seas = 47.5 + 27.5 * np.sin(np.linspace(0, 6 * np.pi, 48))
    brst = np.full(24, 15.0)
    brst[6:14] = 85.0
    q2 = np.full(48, 10.0)
    ramp = np.linspace(15.0, 80.0, 30)
    comp = np.concatenate([q1, seas, brst, q2, ramp])
    write_schedule(LIVE_DIR / "composite_30m.csv", comp)

    meta = {
        "source_url": URL,
        "sha256": sha,
        "total_rows": int(len(df)),
        "total_10s_bins": int(len(series)),
        "steady_window_start_bin": int(best_steady[1]),
        "steady_cov": float(best_steady[0]),
        "burst_window_start_bin": int(best_burst[1]),
        "burst_cov": float(best_burst[0]),
    }
    (OUT_DIR / "azure_2024_metadata.json").write_text(json.dumps(meta, indent=2))
    print("Azure 2024 prep complete.")


if __name__ == "__main__":
    main()
