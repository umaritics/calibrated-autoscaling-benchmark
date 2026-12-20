#!/usr/bin/env python3
"""Fault-tolerant, checkpointed, pause-aware sequential runner for the 176-run R2 Reviewer Campaign."""
from __future__ import annotations

import json
import os
import random
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "results/live_trace_phase/expansion_r2"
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


def build_all_cells(seed: int = 20261218) -> list[dict]:
    rng = random.Random(seed)
    cells = []

    # Batch R2-1: Full 50/60/65/70/75/80% Target Frontier (38 runs, ~4.5h)
    b1 = []
    for ds in ("seasonal_qos_300s", "burst_qos_300s"):
        for arm in ("hpa_target50", "hpa_target65", "hpa_target75"):
            for rep in range(1, 6):
                b1.append(dict(batch="batch1_target_frontier", dataset=ds, arm=arm, repeat=rep, warmup=120, duration=300, manifest="manifests/sample-app.yaml"))
        for arm in ("hpa_target60", "hpa_target80"):
            for rep in (4, 5):
                b1.append(dict(batch="batch1_target_frontier", dataset=ds, arm=arm, repeat=rep, warmup=120, duration=300, manifest="manifests/sample-app.yaml"))
    rng.shuffle(b1)
    cells.extend(b1)

    # Batch R2-2: Host Unification Bridge on 4-vCPU VM using exact 8-vCPU NASA & Alibaba traces (27 runs, ~4.1h)
    b2 = []
    for arm in ("strawman_hpa", "calibrated_hpa", "holtwinters", "holtwinters_tuned", "hpa_tuned_min5"):
        for rep in (1, 2, 3):
            b2.append(dict(batch="batch2_host_bridge", dataset="nasa", arm=arm, repeat=rep, warmup=120, duration=420, manifest="manifests/sample-app.yaml"))
    for arm in ("strawman_hpa", "calibrated_hpa", "holtwinters", "holtwinters_tuned"):
        for rep in (1, 2, 3):
            b2.append(dict(batch="batch2_host_bridge", dataset="alibaba", arm=arm, repeat=rep, warmup=120, duration=420, manifest="manifests/sample-app.yaml"))
    rng.shuffle(b2)
    cells.extend(b2)

    # Batch R2-3: Variable Cold-Start Distributions Uniform[5,25]s & LogNormal (70 runs, ~8.5h)
    b3 = []
    for dist_tag, man in (("uniform", "manifests/sample-app-coldstart-uniform.yaml"), ("lognormal", "manifests/sample-app-coldstart-lognormal.yaml")):
        for arm in ("calibrated_hpa", "holtwinters_tuned", "linear_70"):
            for rep in range(1, 11):
                b3.append(dict(batch="batch3_var_coldstart", sub=dist_tag, dataset="burst_qos_300s", arm=arm, repeat=rep, warmup=120, duration=300, manifest=man))
        for rep in range(1, 6):
            b3.append(dict(batch="batch3_var_coldstart", sub=dist_tag, dataset="burst_qos_300s", arm="hpa_tuned_min5", repeat=rep, warmup=120, duration=300, manifest=man))
    rng.shuffle(b3)
    cells.extend(b3)

    # Batch R2-4: Composite n=3 (repeat 3) + Burst-Frequency Break-Even Validation (41 runs, ~9.9h)
    b4 = []
    for arm in ("strawman_hpa", "calibrated_hpa", "hpa_tuned_min5", "holtwinters_tuned", "linear_70"):
        b4.append(dict(batch="batch4_breakeven", dataset="composite_30m", arm=arm, repeat=3, warmup=120, duration=1800, manifest="manifests/sample-app.yaml"))
    for ds in ("burst_freq_1x_600s", "burst_freq_2x_600s", "burst_freq_3x_600s"):
        for arm in ("calibrated_hpa", "hpa_tuned_min5", "holtwinters_tuned", "linear_70"):
            for rep in (1, 2, 3):
                b4.append(dict(batch="batch4_breakeven", dataset=ds, arm=arm, repeat=rep, warmup=120, duration=600, manifest="manifests/sample-app.yaml"))
    rng.shuffle(b4)
    cells.extend(b4)

    return cells


def run_one(item: dict, ledger: Path) -> None:
    sub = item.get("sub")
    cat = f"expansion_r2/{item['batch']}/{sub}" if sub else f"expansion_r2/{item['batch']}"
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
        "--static-replicas", "0",
        "--manifest", item["manifest"],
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
    ledger = OUT_ROOT / "r2_ledger.jsonl"
    cells = build_all_cells()
    print(f"[{utcnow()}] R2 Expansion initialized: {len(cells)} total cells.", flush=True)

    for idx, item in enumerate(cells, 1):
        if PAUSE_FILE.exists():
            print(f"[{utcnow()}] PAUSE_EXPANSION detected before cell {idx}/{len(cells)}. Exiting cleanly.", flush=True)
            sys.exit(0)
        if not wait_for_health():
            print(f"[{utcnow()}] Host remained unhealthy; pausing cleanly before cell {idx}/{len(cells)}.", flush=True)
            sys.exit(2)
        run_one(item, ledger)

    print(f"[{utcnow()}] ALL R2 BATCHES COMPLETE ({len(cells)} cells). Running analyze_expansion_r2.py...", flush=True)
    subprocess.run([PY, str(ROOT / "scripts/live/analyze_expansion_r2.py")], cwd=ROOT, check=True)
    print(f"[{utcnow()}] R2 ANALYSIS COMPLETE.", flush=True)


if __name__ == "__main__":
    main()
