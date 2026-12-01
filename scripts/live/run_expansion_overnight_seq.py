#!/usr/bin/env python3
"""Fault-tolerant, pause-aware sequential overnight runner for Batches 2, 3, 4, 5 (~15 hours)."""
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
OUT_ROOT = ROOT / "results/live_trace_phase/expansion_v2"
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


def build_all_cells(seed: int = 20261129) -> list[dict]:
    rng = random.Random(seed)
    cells = []

    # Batch 2: Cadence control (15s HW vs 10s HW) + seasonal min5 (~2.8h)
    b2 = []
    for ds in ("seasonal_qos_300s", "burst_qos_300s"):
        for rep in range(1, 6):
            for arm in ("holtwinters_15s", "holtwinters_tuned_15s"):
                b2.append(dict(batch="batch2_cadence_min5", dataset=ds, arm=arm, repeat=rep, warmup=120, duration=300))
    for rep in range(1, 4):
        b2.append(dict(batch="batch2_cadence_min5", dataset="seasonal_qos_300s", arm="hpa_tuned_min5", repeat=rep, warmup=120, duration=300))
    rng.shuffle(b2)
    cells.extend(b2)

    # Batch 3: Linear PHPA live evaluation (~3.8h)
    b3 = []
    for ds in ("seasonal_qos_300s", "burst_qos_300s"):
        for rep in range(1, 6):
            for arm in ("linear_50", "linear_70"):
                b3.append(dict(batch="batch3_linear_phpa", dataset=ds, arm=arm, repeat=rep, warmup=120, duration=300))
    for ds in ("burst_sweep_peak60", "burst_sweep_peak80"):
        for rep in range(1, 4):
            for arm in ("linear_50", "linear_70"):
                b3.append(dict(batch="batch3_linear_phpa", dataset=ds, arm=arm, repeat=rep, warmup=120, duration=300))
    rng.shuffle(b3)
    cells.extend(b3)

    # Batch 4: Azure 2024 LLM Inference live replays (~3.6h)
    b4 = []
    for ds in ("azure_llm_diurnal_300s", "azure_llm_burst_300s"):
        for rep in range(1, 4):
            for arm in ("strawman_hpa", "calibrated_hpa", "hpa_tuned_min5", "holtwinters_tuned", "linear_70"):
                b4.append(dict(batch="batch4_azure_2024", dataset=ds, arm=arm, repeat=rep, warmup=120, duration=300))
    rng.shuffle(b4)
    cells.extend(b4)

    # Batch 5: 30-min Composite Multi-Regime Trace (~5.3h)
    b5 = []
    for rep in (1, 2):
        for arm in ("strawman_hpa", "calibrated_hpa", "hpa_tuned_min5", "holtwinters_tuned", "linear_70"):
            b5.append(dict(batch="batch5_composite_30m", dataset="composite_30m", arm=arm, repeat=rep, warmup=120, duration=1800))
    rng.shuffle(b5)
    cells.extend(b5)

    return cells


def run_one(item: dict, ledger: Path) -> None:
    cat = f"expansion_v2/{item['batch']}"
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
    ]
    print(f"[{utcnow()}] START {item['batch']} | {item['dataset']} | {item['arm']} | repeat={item['repeat']}", flush=True)
    started = time.time()
    timeout_s = item["warmup"] + item["duration"] + 300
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
    ledger = OUT_ROOT / "seq_ledger.jsonl"
    cells = build_all_cells()
    print(f"[{utcnow()}] Sequential expansion initialized: {len(cells)} total cells.", flush=True)

    for idx, item in enumerate(cells, 1):
        if PAUSE_FILE.exists():
            print(f"[{utcnow()}] PAUSE_EXPANSION detected before cell {idx}/{len(cells)}. Exiting cleanly.", flush=True)
            sys.exit(0)
        if not wait_for_health():
            print(f"[{utcnow()}] Host remained unhealthy; pausing cleanly before cell {idx}/{len(cells)}.", flush=True)
            sys.exit(2)
        run_one(item, ledger)

    print(f"[{utcnow()}] ALL SEQUENTIAL BATCHES COMPLETE ({len(cells)} cells).", flush=True)


if __name__ == "__main__":
    main()
