#!/usr/bin/env python3
"""Fault-tolerant, checkpointed, pause-aware sequential runner for Campaign R3 (71 runs, ~8.5h)."""
from __future__ import annotations

import csv
import json
import os
import random
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "results/live_trace_phase/expansion_r3"
PAUSE_FILE = ROOT / "PAUSE_EXPANSION"
PY = sys.executable


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()


def host_healthy() -> tuple[bool, str]:
    load1 = os.getloadavg()[0]
    mem_avail_kb = 0
    for line in Path("/proc/meminfo").read_text().splitlines():
        if line.startswith("MemAvailable:"):
            mem_avail_kb = int(line.split()[1])
            break
    if load1 > 6.0:
        return False, f"load1={load1:.2f} > 6.0"
    if mem_avail_kb < 1_500_000:
        return False, f"MemAvailable={mem_avail_kb/1024:.0f}MiB < 1500MiB"
    return True, f"load1={load1:.2f}, MemAvail={mem_avail_kb/1024:.0f}MiB"


def wait_for_health(max_wait_s: int = 120) -> bool:
    waited = 0
    while waited <= max_wait_s:
        ok, msg = host_healthy()
        if ok:
            return True
        print(f"[{utcnow()}] Host stressed ({msg}), waiting 15s...", flush=True)
        time.sleep(15)
        waited += 15
    return False


def ensure_highpeak_burst_trace() -> None:
    src = ROOT / "data/live_traces/burst_qos_300s.csv"
    dst = ROOT / "data/live_traces/burst_highpeak_300s.csv"
    if dst.exists() or not src.exists():
        return
    with src.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    vals = [float(r["target_rps"]) for r in rows]
    lo, hi = min(vals), max(vals)
    with dst.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["replay_second", "source_time", "source_value", "target_rps"])
        for r in rows:
            v = float(r["target_rps"])
            scaled = 20.0 + (140.0 - 20.0) * (v - lo) / (hi - lo) if hi > lo else v
            w.writerow([r["replay_second"], r["source_time"], r["source_value"], f"{scaled:.4f}"])
    print(f"[{utcnow()}] Created {dst.relative_to(ROOT)} (peak 140 RPS)", flush=True)


def build_all_cells(seed: int = 20261224) -> list[dict]:
    rng = random.Random(seed)
    cells = []

    # Task 1: Uncapped 70% Burst HPA Control (13 runs, ~1.5h)
    t1 = []
    for rep in range(1, 6):
        t1.append(dict(batch="task1_uncapped_hpa", dataset="burst_qos_300s", arm="hpa_target70_uncapped_down300", repeat=rep, warmup=120, duration=300, static_replicas=0))
        t1.append(dict(batch="task1_uncapped_hpa", dataset="burst_qos_300s", arm="hpa_target70_only", repeat=rep, warmup=120, duration=300, static_replicas=0))
    for rep in range(1, 4):
        t1.append(dict(batch="task1_uncapped_hpa", dataset="seasonal_qos_300s", arm="hpa_target70_uncapped_down300", repeat=rep, warmup=120, duration=300, static_replicas=0))
    rng.shuffle(t1)
    cells.extend(t1)

    # Task 2A: Floor Sweep (R_min 2..8) + Static Pools (3..6) + High-Peak 140 RPS Burst (48 runs, ~5.8h)
    t2a = []
    for rep in (1, 2, 3):
        for rmin in (2, 3, 4, 5, 6, 7, 8):
            t2a.append(dict(batch="task2a_floor_highpeak", dataset="burst_qos_300s", arm=f"hpa_tuned_min{rmin}", repeat=rep, warmup=120, duration=300, static_replicas=0))
        for st in (3, 4, 5, 6):
            t2a.append(dict(batch="task2a_floor_highpeak", dataset="burst_qos_300s", arm="static_equal", repeat=rep, warmup=120, duration=300, static_replicas=st))
        for arm in ("calibrated_hpa", "hpa_target70_uncapped_down300", "hpa_tuned_min5", "holtwinters_tuned", "holtwinters_gridtuned"):
            t2a.append(dict(batch="task2a_floor_highpeak", dataset="burst_highpeak_300s", arm=arm, repeat=rep, warmup=120, duration=300, static_replicas=0))
    rng.shuffle(t2a)
    cells.extend(t2a)

    # Task 2B: Training-Trace-Tuned Holt-Winters (10 runs, ~1.2h)
    t2b = []
    for ds in ("seasonal_qos_300s", "burst_qos_300s"):
        for rep in range(1, 6):
            t2b.append(dict(batch="task2b_hw_gridtuned", dataset=ds, arm="holtwinters_gridtuned", repeat=rep, warmup=120, duration=300, static_replicas=0))
    rng.shuffle(t2b)
    cells.extend(t2b)

    return cells


def run_one(item: dict, ledger: Path) -> None:
    arm_dir = f"static_{item['static_replicas']}" if item["arm"] == "static_equal" else item["arm"]
    cat = f"expansion_r3/{item['batch']}"
    path = ROOT / "results/live_trace_phase" / cat / item["dataset"] / f"repeat{item['repeat']}" / arm_dir
    # Note: run_trace.py writes to .../repeat{rep}/{args.arm}; for static_equal move or keep distinct via category
    if item["arm"] == "static_equal":
        cat = f"expansion_r3/{item['batch']}/static_{item['static_replicas']}"
        path = ROOT / "results/live_trace_phase" / cat / item["dataset"] / f"repeat{item['repeat']}" / item["arm"]

    if (path / "COMPLETE").exists():
        print(f"SKIP complete {path.relative_to(ROOT)}", flush=True)
        return
    if path.exists():
        bad = path.with_name(path.name + f"_incomplete_{int(time.time())}")
        path.rename(bad)
        print(f"QUARANTINE unfinished -> {bad.relative_to(ROOT)}", flush=True)

    cmd = [
        PY,
        str(ROOT / "scripts/live/run_trace.py"),
        "--dataset", item["dataset"],
        "--arm", item["arm"],
        "--repeat", str(item["repeat"]),
        "--warmup", str(item["warmup"]),
        "--duration", str(item["duration"]),
        "--category", cat,
        "--static-replicas", str(item["static_replicas"]),
    ]
    print(f"[{utcnow()}] START {cat} | {item['dataset']} | {item['arm']} | repeat={item['repeat']}", flush=True)
    started = time.time()
    timeout_s = item["warmup"] + item["duration"] + 360
    try:
        proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=timeout_s)
        rc = proc.returncode
    except subprocess.TimeoutExpired:
        rc = -9
        print(f"[{utcnow()}] TIMEOUT after {timeout_s}s on {item['dataset']} {item['arm']}", flush=True)
    elapsed = round(time.time() - started, 2)
    rec = {
        "timestamp_utc": utcnow(),
        "elapsed_seconds": elapsed,
        "returncode": rc,
        "complete": (path / "COMPLETE").exists(),
        **item,
    }
    ledger.parent.mkdir(parents=True, exist_ok=True)
    with ledger.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")
    print(f"[{utcnow()}] END rc={rc} complete={rec['complete']} elapsed={elapsed}s", flush=True)


def main() -> None:
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    ensure_highpeak_burst_trace()
    ledger = OUT_ROOT / "r3_ledger.jsonl"
    cells = build_all_cells()
    print(f"[{utcnow()}] R3 Expansion initialized: {len(cells)} total cells.", flush=True)

    for idx, item in enumerate(cells, 1):
        if PAUSE_FILE.exists():
            print(f"[{utcnow()}] PAUSE_EXPANSION detected before cell {idx}/{len(cells)}. Exiting cleanly.", flush=True)
            sys.exit(0)
        if not wait_for_health():
            print(f"[{utcnow()}] Host remained unhealthy; pausing cleanly before cell {idx}/{len(cells)}.", flush=True)
            sys.exit(2)
        run_one(item, ledger)

    print(f"[{utcnow()}] ALL R3 BATCHES COMPLETE ({len(cells)} cells). Running analyze_expansion_r3.py...", flush=True)
    subprocess.run([PY, str(ROOT / "scripts/live/analyze_expansion_r3.py")], cwd=ROOT, check=True)
    print(f"[{utcnow()}] R3 ANALYSIS COMPLETE.", flush=True)


if __name__ == "__main__":
    main()
