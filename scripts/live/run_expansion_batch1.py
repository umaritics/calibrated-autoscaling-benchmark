#!/usr/bin/env python3
"""Checkpointable, pause-aware overnight expansion batch 1:
Upgrades alibaba_derived, onoff, growing, and guarded_chaotic to n=5 randomized repeats.
"""
from __future__ import annotations

import argparse
import json
import random
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results/live_trace_phase/expansion_v2/batch1_multipatterm_n5"
PAUSE_FILE = ROOT / "PAUSE_EXPANSION"
PY = sys.executable
CORE_ARMS = ["strawman_hpa", "calibrated_hpa", "holtwinters", "holtwinters_tuned"]

WORKLOADS = [
    ("burst_sweep_peak40", 120, 300),
    ("burst_sweep_peak60", 120, 300),
    ("burst_sweep_peak80", 120, 300),
    ("burst_sweep_peak100", 120, 300),
    ("burst_sweep_peak120", 120, 300),
    ("seasonal_sweep_peak60", 120, 300),
    ("seasonal_sweep_peak100", 120, 300),
]


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()


def build_cells(seed: int) -> list[dict]:
    rng = random.Random(seed)
    cells = []
    for dataset, warmup, duration in WORKLOADS:
        for repeat in (2, 3):
            for arm in CORE_ARMS:
                cells.append(
                    dict(
                        phase="expansion_batch1",
                        dataset=dataset,
                        arm=arm,
                        repeat=repeat,
                        warmup=warmup,
                        duration=duration,
                        category="expansion_v2/batch1_multipatterm_n5",
                        static_replicas=0,
                    )
                )
    rng.shuffle(cells)
    return cells


def run_one(item: dict, ledger: Path) -> None:
    path = (
        ROOT
        / "results/live_trace_phase"
        / item["category"]
        / item["dataset"]
        / f"repeat{item['repeat']}"
        / item["arm"]
    )
    if (path / "COMPLETE").exists():
        print(f"SKIP complete {path.relative_to(ROOT)}", flush=True)
        return
    if path.exists() and not (path / "COMPLETE").exists():
        bad = path.with_name(path.name + f"_incomplete_{int(time.time())}")
        path.rename(bad)
        print(f"QUARANTINE unfinished -> {bad.relative_to(ROOT)}", flush=True)

    cmd = [
        PY,
        str(ROOT / "scripts/live/run_trace.py"),
        "--dataset",
        item["dataset"],
        "--arm",
        item["arm"],
        "--repeat",
        str(item["repeat"]),
        "--warmup",
        str(item["warmup"]),
        "--duration",
        str(item["duration"]),
        "--category",
        item["category"],
        "--static-replicas",
        "0",
    ]
    print(f"[{utcnow()}] START {item['dataset']} {item['arm']} repeat={item['repeat']}", flush=True)
    started = time.time()
    proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    elapsed = round(time.time() - started, 2)
    record = {
        "timestamp_utc": utcnow(),
        "elapsed_seconds": elapsed,
        "returncode": proc.returncode,
        "complete": (path / "COMPLETE").exists(),
        **item,
    }
    ledger.parent.mkdir(parents=True, exist_ok=True)
    with ledger.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")
    print(f"[{utcnow()}] END rc={proc.returncode} complete={record['complete']} elapsed={elapsed}s", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=20261129)
    args = parser.parse_args()

    OUT.mkdir(parents=True, exist_ok=True)
    ledger = OUT / "ledger.jsonl"
    cells = build_cells(args.seed)
    print(f"[{utcnow()}] Batch 1 initialized: {len(cells)} total cells, seed={args.seed}", flush=True)

    for idx, item in enumerate(cells, 1):
        if PAUSE_FILE.exists():
            print(f"[{utcnow()}] PAUSE_EXPANSION detected before cell {idx}/{len(cells)}. Exiting cleanly.", flush=True)
            sys.exit(0)
        run_one(item, ledger)

    print(f"[{utcnow()}] Batch 1 COMPLETE ({len(cells)} cells).", flush=True)


if __name__ == "__main__":
    main()
