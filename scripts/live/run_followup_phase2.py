#!/usr/bin/env python3
"""Resumable overnight runner for Phase 2 Q1 follow-up experiments.

Blocks (can be run all together overnight or individually via --block):
  A: Burst floor sweep (R_min in {2,3,4,5,6,7,8}, n=3) + static pools ({3,4,5,6}, n=3)
     + higher-peak burst (peak 140 RPS exceeding 5-pod floor, n=3)
  B: Training-trace-tuned Holt-Winters (alpha=0.5, beta=0.2, gamma=0.1, m=4) vs Tuned 70% HPA
     on seasonal_qos_300s and burst_qos_300s (n=3)
  C: Protocol A->B duration bridge (120 s vs 300 s on the SAME host with HTTP QoS, n=3)
  D: Single-host readiness-delay curve (5 s, 15 s, 25 s, n=3) on burst + 25 s seasonal,
     recording BOTH ready pod_seconds AND allocated desired_pod_seconds.

Safe stop: create file PAUSE_FOLLOWUP in repo root to pause cleanly between runs.
"""
from __future__ import annotations

import argparse
import csv
import ctypes
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "manifests/sample-app.yaml"
OUT_ROOT = ROOT / "results/live_trace_phase/followup_phase2"
PAUSE_FILE = ROOT / "PAUSE_FOLLOWUP"
PY = sys.executable


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()


def set_readiness_delay(sec: int) -> None:
    text = MANIFEST.read_text(encoding="utf-8")
    updated = re.sub(
        r"(readinessProbe:[\s\S]*?initialDelaySeconds:\s*)\d+",
        rf"\g<1>{sec}",
        text,
        count=1,
    )
    MANIFEST.write_text(updated, encoding="utf-8")
    print(f"[{utcnow()}] Set readinessProbe.initialDelaySeconds={sec}s", flush=True)


def host_healthy() -> bool:
    if hasattr(os, "getloadavg"):
        load1 = os.getloadavg()[0]
        if load1 > 6.5:
            return False
    meminfo = Path("/proc/meminfo")
    if meminfo.exists():
        for line in meminfo.read_text(encoding="utf-8").splitlines():
            if line.startswith("MemAvailable:"):
                if int(line.split()[1]) < 1_500_000:
                    return False
                break
    elif os.name == "nt":
        class MEMORYSTATUSEX(ctypes.Structure):
            _fields_ = [
                ("dwLength", ctypes.c_uint32), ("dwMemoryLoad", ctypes.c_uint32),
                ("ullTotalPhys", ctypes.c_uint64), ("ullAvailPhys", ctypes.c_uint64),
                ("ullTotalPageFile", ctypes.c_uint64), ("ullAvailPageFile", ctypes.c_uint64),
                ("ullTotalVirtual", ctypes.c_uint64), ("ullAvailVirtual", ctypes.c_uint64),
                ("ullAvailExtendedVirtual", ctypes.c_uint64),
            ]
        stat = MEMORYSTATUSEX()
        stat.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat)):
            if (stat.ullAvailPhys // 1024) < 1_500_000:
                return False
    return True


def ensure_highpeak_burst_trace() -> None:
    """Create burst_highpeak_300s.csv (scaled up to 140 RPS peak) from burst_qos_300s.csv."""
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


def build_cells(blocks: list[str]) -> list[dict]:
    cells: list[dict] = []

    for blk in blocks:
        if blk == "A":
            # Burst R_min sweep (2..8) + static pools (3..6)
            for rep in (1, 2, 3):
                for rmin in (2, 3, 4, 5, 6, 7, 8):
                    cells.append(dict(
                        block="A_floor_sweep", delay=5, dataset="burst_qos_300s",
                        arm=f"hpa_tuned_min{rmin}", repeat=rep, warmup=120, duration=300, static_replicas=0,
                    ))
                for st in (3, 4, 5, 6):
                    cells.append(dict(
                        block=f"A_static_{st}", delay=5, dataset="burst_qos_300s",
                        arm="static_equal", repeat=rep, warmup=120, duration=300, static_replicas=st,
                    ))
            # High-peak burst (140 RPS) so min-5 HPA must dynamically scale above floor
            for rep in (1, 2, 3):
                for arm in ("calibrated_hpa", "hpa_tuned_min5", "holtwinters_tuned", "holtwinters_gridtuned"):
                    cells.append(dict(
                        block="A_highpeak_140rps", delay=5, dataset="burst_highpeak_300s",
                        arm=arm, repeat=rep, warmup=120, duration=300, static_replicas=0,
                    ))

        elif blk == "B":
            # Training-trace-tuned Holt-Winters vs calibrated HPA & retuned HW
            for ds in ("seasonal_qos_300s", "burst_qos_300s"):
                for rep in (1, 2, 3):
                    for arm in ("holtwinters_gridtuned", "holtwinters_tuned", "calibrated_hpa"):
                        cells.append(dict(
                            block="B_hw_gridtuned", delay=5, dataset=ds,
                            arm=arm, repeat=rep, warmup=120, duration=300, static_replicas=0,
                        ))

        elif blk == "C":
            # Protocol A->B 120s bridge on same host with full HTTP QoS
            for ds in ("seasonal_qos_300s", "burst_qos_300s"):
                for rep in (1, 2, 3):
                    for arm in ("strawman_hpa", "calibrated_hpa", "holtwinters"):
                        cells.append(dict(
                            block="C_bridge_120s", delay=5, dataset=ds,
                            arm=arm, repeat=rep, warmup=30, duration=120, static_replicas=0,
                        ))

        elif blk == "D":
            # Single-host 5s/15s/25s cold-start curve logging both ready and desired pod-seconds
            for delay in (5, 15, 25):
                for rep in (1, 2, 3):
                    for arm in ("calibrated_hpa", "hpa_tuned_min5", "holtwinters_tuned", "linear_70"):
                        cells.append(dict(
                            block=f"D_coldstart_{delay}s", delay=delay, dataset="burst_qos_300s",
                            arm=arm, repeat=rep, warmup=120, duration=300, static_replicas=0,
                        ))
            for rep in (1, 2, 3):
                for arm in ("calibrated_hpa", "holtwinters_tuned", "linear_70"):
                    cells.append(dict(
                        block="D_coldstart_25s", delay=25, dataset="seasonal_qos_300s",
                        arm=arm, repeat=rep, warmup=120, duration=300, static_replicas=0,
                    ))

    return cells


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--blocks", default="A,B,C,D", help="Comma-separated blocks to run in order (A,B,C,D)")
    ap.add_argument("--dry-run", action="store_true", help="Print planned cells and exit")
    args = ap.parse_args()

    blocks = []
    for b in args.blocks.split(","):
        b = b.strip().upper()
        if b and b not in blocks:
            blocks.append(b)
    ensure_highpeak_burst_trace()
    cells = build_cells(blocks)

    est_min = sum((c["warmup"] + c["duration"] + 45) / 60.0 for c in cells)
    print(f"[{utcnow()}] Phase 2 follow-up plan: {len(cells)} cells across blocks {blocks} (~{est_min/60:.1f} hours)", flush=True)
    if args.dry_run:
        for i, c in enumerate(cells, 1):
            print(f"  {i:3d}. {c['block']:20s} delay={c['delay']:2d}s {c['dataset']:20s} {c['arm']:22s} r={c['repeat']} dur={c['duration']}s static={c['static_replicas']}")
        return

    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    ledger = OUT_ROOT / "ledger.jsonl"
    current_delay = None
    try:
        for idx, item in enumerate(cells, 1):
            if PAUSE_FILE.exists():
                print(f"[{utcnow()}] PAUSE_FOLLOWUP detected before cell {idx}/{len(cells)}.", flush=True)
                break
            while not host_healthy():
                print(f"[{utcnow()}] Waiting for host headroom...", flush=True)
                time.sleep(15)

            if item["delay"] != current_delay:
                set_readiness_delay(item["delay"])
                current_delay = item["delay"]

            cat = f"followup_phase2/{item['block']}"
            path = ROOT / "results/live_trace_phase" / cat / item["dataset"] / f"repeat{item['repeat']}" / item["arm"]
            if (path / "COMPLETE").exists():
                print(f"[{idx}/{len(cells)}] SKIP complete {path.relative_to(ROOT)}", flush=True)
                continue
            if path.exists():
                path.rename(path.with_name(path.name + f"_incomplete_{int(time.time())}"))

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
            print(f"[{utcnow()}] [{idx}/{len(cells)}] START {item['block']} | {item['dataset']} | {item['arm']} | r={item['repeat']}", flush=True)
            t0 = time.time()
            try:
                proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=780)
                rc = proc.returncode
            except subprocess.TimeoutExpired:
                rc = -9
            elapsed = round(time.time() - t0, 2)
            complete = (path / "COMPLETE").exists()
            # Automatically verify run right after completion so summary.json records BOTH pod_seconds & desired_pod_seconds
            if complete and (ROOT / "scripts/live/analyze_runs.py").exists():
                subprocess.run([PY, str(ROOT / "scripts/live/analyze_runs.py"), "--root", str(path)], cwd=ROOT, capture_output=True, text=True, timeout=120)
            rec = {"timestamp_utc": utcnow(), "elapsed_seconds": elapsed, "returncode": rc, "complete": complete, **item}
            with ledger.open("a", encoding="utf-8") as f:
                f.write(json.dumps(rec) + "\n")
            print(f"[{utcnow()}] [{idx}/{len(cells)}] END rc={rc} complete={complete} elapsed={elapsed}s", flush=True)
    finally:
        set_readiness_delay(5)
        print(f"[{utcnow()}] Follow-up Phase 2 finished; readinessProbe restored to 5s.", flush=True)


if __name__ == "__main__":
    main()
