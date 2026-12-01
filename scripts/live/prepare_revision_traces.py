#!/usr/bin/env python3
"""Freeze seasonal/burst and load-sweep traces for the panel-revision campaign.

Maps D1 synthetic pod_count windows to open-loop target_rps schedules using the
same affine formula as prior Protocol-B pattern replays. Duration is 300 s
(30 × 10 s bins) to match the original PHPA online window.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data/phpa/phpa-datasets"
TRACE_DIR = ROOT / "data/live_traces"
OUT = ROOT / "results/live_trace_phase/revision_campaign"
BIN_SECONDS = 10
WINDOW_ROWS = 30  # 300 s measurement
WARMUP_SECONDS = 120
WARMUP_RPS = 4
MIN_RPS = 20.0
BASE_MAX_RPS = 80.0  # moderate stress so QoS can appear without immediate saturation
SWEEP_MAX_RPS = [40.0, 60.0, 80.0, 100.0, 120.0]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_trace(name: str, selected: pd.DataFrame, max_rps: float) -> dict:
    low = float(selected.pod_count.min())
    high = float(selected.pod_count.max())
    if high <= low:
        raise RuntimeError(f"{name}: flat pod_count window")
    selected = selected.copy()
    selected["target_rps"] = MIN_RPS + (max_rps - MIN_RPS) * (
        selected.pod_count.astype(float) - low
    ) / (high - low)
    path = TRACE_DIR / f"{name}.csv"
    TRACE_DIR.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["replay_second", "source_time", "source_value", "target_rps"])
        for index, (_, row) in enumerate(selected.iterrows()):
            writer.writerow(
                [
                    index * BIN_SECONDS,
                    row.timestamp,
                    int(row.pod_count),
                    float(row.target_rps),
                ]
            )
    scheduled = int(round(selected.target_rps.astype(float) * BIN_SECONDS).sum())
    return {
        "dataset": name,
        "trace_path": str(path.relative_to(ROOT)),
        "trace_sha256": sha256(path),
        "rows": len(selected),
        "measurement_seconds": len(selected) * BIN_SECONDS,
        "min_rps": float(selected.target_rps.min()),
        "max_rps": float(selected.target_rps.max()),
        "mean_rps": float(selected.target_rps.mean()),
        "scheduled_measurement_requests": scheduled,
        "peak_mapping_rps": max_rps,
        "formula": (
            f"target_rps = {MIN_RPS:g} + ({max_rps:g}-{MIN_RPS:g}) * "
            f"(pod_count - {low:g}) / ({high:g} - {low:g})"
        ),
    }


def pick_window(pattern: str) -> tuple[Path, pd.DataFrame, dict]:
    """Pick the first scenario whose early window has useful amplitude."""
    candidates = sorted(DATA.glob(f"{pattern}_*_test.csv"))
    if not candidates:
        raise RuntimeError(
            f"No {pattern} D1 test CSVs under {DATA}. Run dataset acquisition first."
        )
    for path in candidates:
        frame = pd.read_csv(path, parse_dates=["timestamp"])
        values = pd.to_numeric(frame.pod_count, errors="coerce")
        if values.isna().any() or len(frame) < WINDOW_ROWS:
            continue
        # Prefer a high-variance contiguous window in the held-out prefix.
        best_start, best_score = 0, -1.0
        for start in range(0, min(120, len(frame) - WINDOW_ROWS + 1)):
            window = values.iloc[start : start + WINDOW_ROWS].to_numpy(dtype=float)
            score = float(window.std() + 0.25 * (window.max() - window.min()))
            if score > best_score:
                best_start, best_score = start, score
        selected = frame.iloc[best_start : best_start + WINDOW_ROWS].copy()
        meta = {
            "pattern": pattern,
            "source": str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path),
            "source_sha256": sha256(path),
            "window_start_row": best_start,
            "window_score": best_score,
            "scenario_file": path.name,
        }
        return path, selected, meta
    raise RuntimeError(f"No usable {pattern} window found")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "warmup_seconds": WARMUP_SECONDS,
        "warmup_rps": WARMUP_RPS,
        "bin_seconds": BIN_SECONDS,
        "measurement_rows": WINDOW_ROWS,
        "datasets": {},
    }
    for pattern in ("seasonal", "burst"):
        _, selected, meta = pick_window(pattern)
        info = write_trace(f"{pattern}_qos_300s", selected, BASE_MAX_RPS)
        info.update(meta)
        manifest["datasets"][info["dataset"]] = info
        # Load sweep variants share the same source window, vary peak RPS only.
        for peak in SWEEP_MAX_RPS:
            sweep_name = f"{pattern}_sweep_peak{int(peak)}"
            sweep = write_trace(sweep_name, selected, peak)
            sweep.update(meta)
            sweep["parent_dataset"] = info["dataset"]
            manifest["datasets"][sweep_name] = sweep

    path = OUT / "trace_manifest.json"
    path.write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps({"wrote": str(path), "datasets": list(manifest["datasets"])}, indent=2))


if __name__ == "__main__":
    main()
