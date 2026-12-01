#!/usr/bin/env python3
"""Batch 6: Cold-Start Readiness Sensitivity Sweep (15s and 25s readiness initialDelaySeconds)
on burst_qos_300s (n=3) and seasonal_qos_300s (n=3 at 25s), safely restoring 5s on exit.
"""
from __future__ import annotations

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
OUT_ROOT = ROOT / "results/live_trace_phase/expansion_v2/batch6_coldstart"
PAUSE_FILE = ROOT / "PAUSE_EXPANSION"
PY = sys.executable


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()


def set_readiness_delay(sec: int) -> None:
    text = MANIFEST.read_text()
    # Update readinessProbe initialDelaySeconds (first occurrence after readinessProbe:)
    updated = re.sub(
        r"(readinessProbe:[\s\S]*?initialDelaySeconds:\s*)\d+",
        rf"\g<1>{sec}",
        text,
        count=1,
    )
    MANIFEST.write_text(updated)
    print(f"[{utcnow()}] Set readinessProbe.initialDelaySeconds={sec}s", flush=True)


def host_healthy() -> bool:
    load1 = os.getloadavg()[0]
    mem_kb = 0
    for line in Path("/proc/meminfo").read_text().splitlines():
        if line.startswith("MemAvailable:"):
            mem_kb = int(line.split()[1])
            break
    return load1 <= 6.0 and mem_kb >= 1_500_000


def build_cells() -> list[dict]:
    cells = []
    arms = ["calibrated_hpa", "hpa_tuned_min5", "holtwinters_tuned", "linear_70"]
    for delay in (15, 25):
        for rep in (1, 2, 3):
            for arm in arms:
                cells.append(dict(delay=delay, dataset="burst_qos_300s", arm=arm, repeat=rep, warmup=120, duration=300))
    for rep in (1, 2, 3):
        for arm in ("calibrated_hpa", "holtwinters_tuned", "linear_70"):
            cells.append(dict(delay=25, dataset="seasonal_qos_300s", arm=arm, repeat=rep, warmup=120, duration=300))
    return cells


def main() -> None:
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    ledger = OUT_ROOT / "ledger.jsonl"
    cells = build_cells()
    print(f"[{utcnow()}] Batch 6 initialized: {len(cells)} cells.", flush=True)

    current_delay = None
    try:
        for idx, item in enumerate(cells, 1):
            if PAUSE_FILE.exists():
                print(f"[{utcnow()}] PAUSE_EXPANSION detected before cell {idx}/{len(cells)}.", flush=True)
                break
            while not host_healthy():
                print(f"[{utcnow()}] Waiting for host health...", flush=True)
                time.sleep(15)

            if item["delay"] != current_delay:
                set_readiness_delay(item["delay"])
                current_delay = item["delay"]

            cat = f"expansion_v2/batch6_coldstart/delay_{item['delay']}s"
            path = ROOT / "results/live_trace_phase" / cat / item["dataset"] / f"repeat{item['repeat']}" / item["arm"]
            if (path / "COMPLETE").exists():
                print(f"SKIP complete {path.relative_to(ROOT)}", flush=True)
                continue
            if path.exists():
                bad = path.with_name(path.name + f"_incomplete_{int(time.time())}")
                path.rename(bad)

            cmd = [
                PY,
                str(ROOT / "scripts/live/run_trace.py"),
                "--dataset", item["dataset"],
                "--arm", item["arm"],
                "--repeat", str(item["repeat"]),
                "--warmup", str(item["warmup"]),
                "--duration", str(item["duration"]),
                "--category", cat,
                "--static-replicas", "0",
            ]
            print(f"[{utcnow()}] START delay={item['delay']}s | {item['dataset']} | {item['arm']} | r={item['repeat']}", flush=True)
            started = time.time()
            try:
                proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=720)
                rc = proc.returncode
            except subprocess.TimeoutExpired:
                rc = -9
            elapsed = round(time.time() - started, 2)
            rec = {"timestamp_utc": utcnow(), "elapsed_seconds": elapsed, "returncode": rc, "complete": (path / "COMPLETE").exists(), **item}
            with ledger.open("a", encoding="utf-8") as f:
                f.write(json.dumps(rec) + "\n")
            print(f"[{utcnow()}] END rc={rc} complete={rec['complete']} elapsed={elapsed}s", flush=True)
    finally:
        set_readiness_delay(5)
        print(f"[{utcnow()}] Batch 6 finished; readinessProbe restored to 5s.", flush=True)


if __name__ == "__main__":
    main()
