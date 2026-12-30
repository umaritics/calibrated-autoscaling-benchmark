#!/usr/bin/env python3
"""Fault-tolerant, checkpointed, pause-aware sequential runner for Campaign R4 (Zero-Compromise Suite)."""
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
OUT_ROOT = ROOT / "results/live_trace_phase/expansion_r4"
PAUSE_FILE = ROOT / "PAUSE_EXPANSION"
PY = sys.executable

sys.path.insert(0, str(ROOT / "scripts/live"))
from analyze_runs import analyze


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


def build_all_cells(seed: int = 20261229) -> list[dict]:
    cells = []

    # Batch 1A: Exact original 41 cells (preserves seed=20261229 order so completed cells skip cleanly)
    rng1 = random.Random(seed)
    b1_w120 = []
    for rep in range(1, 6):
        for arm in ("strawman_hpa", "calibrated_hpa", "holtwinters", "holtwinters_tuned"):
            b1_w120.append(dict(batch="task1_120s_w120", dataset="seasonal_qos_300s", arm=arm, repeat=rep, warmup=120, duration=120))
    for rep in range(1, 4):
        for arm in ("strawman_hpa", "calibrated_hpa", "holtwinters", "holtwinters_tuned"):
            b1_w120.append(dict(batch="task1_120s_w120", dataset="burst_qos_300s", arm=arm, repeat=rep, warmup=120, duration=120))
    rng1.shuffle(b1_w120)

    b1_w30 = []
    for rep in range(1, 4):
        for arm in ("strawman_hpa", "calibrated_hpa", "holtwinters"):
            b1_w30.append(dict(batch="task1_120s_w30", dataset="seasonal_qos_300s", arm=arm, repeat=rep, warmup=30, duration=120))
    rng1.shuffle(b1_w30)
    cells.extend(b1_w120)
    cells.extend(b1_w30)

    # Batch 1B: Extra 120s burst n=5 + w30 burst n=3 + Held-out sizing validation (29 runs)
    b1_extra = []
    for rep in (4, 5):
        for arm in ("strawman_hpa", "calibrated_hpa", "holtwinters", "holtwinters_tuned"):
            b1_extra.append(dict(batch="task1_120s_w120", dataset="burst_qos_300s", arm=arm, repeat=rep, warmup=120, duration=120))
    for rep in (1, 2, 3):
        for arm in ("strawman_hpa", "calibrated_hpa", "holtwinters"):
            b1_extra.append(dict(batch="task1_120s_w30", dataset="burst_qos_300s", arm=arm, repeat=rep, warmup=30, duration=120))
    for rep in (1, 2, 3):
        b1_extra.append(dict(batch="task1b_heldout_sizing_validation", dataset="azure_llm_burst_300s", arm="static_equal", repeat=rep, warmup=120, duration=300, static_replicas=4))
        b1_extra.append(dict(batch="task1b_heldout_sizing_validation", dataset="azure_llm_burst_300s", arm="hpa_tuned_min6", repeat=rep, warmup=120, duration=300))
        b1_extra.append(dict(batch="task1b_heldout_sizing_validation", dataset="azure_llm_burst_300s", arm="hpa_target70_uncapped_down300", repeat=rep, warmup=120, duration=300))
        b1_extra.append(dict(batch="task1b_heldout_sizing_validation", dataset="burst_highpeak_300s", arm="hpa_tuned_min6", repeat=rep, warmup=120, duration=300))
    random.Random(seed + 10).shuffle(b1_extra)
    cells.extend(b1_extra)

    # Batch 2: Multi-pattern n=5 across ALL 7 Protocol B workloads (68 runs)
    rng2 = random.Random(seed + 1)
    b2 = []
    for rep in (4, 5):
        for arm in ("strawman_hpa", "calibrated_hpa", "holtwinters", "holtwinters_tuned", "hpa_tuned_min5"):
            b2.append(dict(batch="task2_multipattern_n5", dataset="nasa", arm=arm, repeat=rep, warmup=120, duration=420))
        for arm in ("strawman_hpa", "calibrated_hpa", "holtwinters", "holtwinters_tuned"):
            b2.append(dict(batch="task2_multipattern_n5", dataset="alibaba", arm=arm, repeat=rep, warmup=120, duration=420))
    for rep in range(1, 6):
        for arm in ("strawman_hpa", "calibrated_hpa", "holtwinters", "hpa_tuned_min5"):
            b2.append(dict(batch="task2_multipattern_n5", dataset="onoff_d1_s81", arm=arm, repeat=rep, warmup=120, duration=420))
        for arm in ("strawman_hpa", "calibrated_hpa", "holtwinters"):
            b2.append(dict(batch="task2_multipattern_n5", dataset="growing_d1_s1", arm=arm, repeat=rep, warmup=120, duration=420))
            b2.append(dict(batch="task2_multipattern_n5", dataset="chaotic_guarded_d1_s1", arm=arm, repeat=rep, warmup=120, duration=420))
    rng2.shuffle(b2)
    cells.extend(b2)

    # Batch 3: Stepped n=5 + Composite 30m n=5 (25 runs)
    rng3 = random.Random(seed + 2)
    b3 = []
    for rep in range(1, 6):
        for arm in ("strawman_hpa", "calibrated_hpa", "holtwinters"):
            b3.append(dict(batch="task3_stepped_composite_n5", dataset="stepped_d1_s62", arm=arm, repeat=rep, warmup=120, duration=1200))
    for rep in (4, 5):
        for arm in ("strawman_hpa", "calibrated_hpa", "holtwinters_tuned", "hpa_tuned_min5", "linear_70"):
            b3.append(dict(batch="task3_stepped_composite_n5", dataset="composite_30m", arm=arm, repeat=rep, warmup=120, duration=1800))
    rng3.shuffle(b3)
    cells.extend(b3)

    # Batch 4A: I/O-bound microservice workload (24 runs)
    b4a = []
    for rep in (1, 2, 3):
        for ds in ("seasonal_qos_300s", "burst_qos_300s"):
            for arm in ("strawman_hpa", "calibrated_hpa", "holtwinters", "hpa_tuned_min5"):
                b4a.append(dict(
                    batch="task4a_iobound", dataset=ds, arm=arm, repeat=rep,
                    warmup=120, duration=300, manifest="manifests/sample-app-iobound.yaml",
                ))
    random.Random(seed + 3).shuffle(b4a)
    cells.extend(b4a)

    return cells


def append_ledger(ledger: Path, rec: dict) -> None:
    ledger.parent.mkdir(parents=True, exist_ok=True)
    with ledger.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")


def should_retry_inconclusive(summary: dict) -> bool:
    if summary.get("decision") != "INCONCLUSIVE":
        return False
    checks = summary.get("checks", {})
    failed = [k for k, v in checks.items() if not v]
    transient = {"metrics_coverage_above_90pct", "sample_gap_below_15s"}
    return bool(failed) and all(k in transient for k in failed)


def execute_once(item: dict, cat: str, path: Path, ledger: Path, attempt: int) -> dict | None:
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
        "--static-replicas", str(item.get("static_replicas", 0)),
        "--manifest", item.get("manifest", "manifests/sample-app.yaml"),
    ]
    print(f"[{utcnow()}] START (attempt {attempt}) {cat} | {item['dataset']} | {item['arm']} | repeat={item['repeat']}", flush=True)
    started = time.time()
    timeout_s = item["warmup"] + item["duration"] + 360
    try:
        proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=timeout_s)
        rc = proc.returncode
    except subprocess.TimeoutExpired:
        rc = -9
        print(f"[{utcnow()}] TIMEOUT after {timeout_s}s on {item['dataset']} {item['arm']}", flush=True)
    elapsed = round(time.time() - started, 2)
    complete = (path / "COMPLETE").exists()

    summary = None
    decision = None
    failed_checks = []
    if complete:
        try:
            summary = analyze(path)
            decision = summary.get("decision")
            failed_checks = [k for k, v in summary.get("checks", {}).items() if not v]
        except Exception as exc:
            decision = f"ANALYZE_ERR: {exc}"

    rec = {
        "timestamp_utc": utcnow(),
        "attempt": attempt,
        "elapsed_seconds": elapsed,
        "returncode": rc,
        "complete": complete,
        "decision": decision,
        "failed_checks": failed_checks,
        **item,
    }
    append_ledger(ledger, rec)
    print(f"[{utcnow()}] END rc={rc} complete={complete} decision={decision} failed={failed_checks} elapsed={elapsed}s", flush=True)
    return summary


def run_one(item: dict, ledger: Path) -> None:
    cat = f"expansion_r4/{item['batch']}"
    if item["arm"] == "static_equal":
        cat = f"expansion_r4/{item['batch']}/static_{item.get('static_replicas', 0)}"
    path = ROOT / "results/live_trace_phase" / cat / item["dataset"] / f"repeat{item['repeat']}" / item["arm"]

    if (path / "COMPLETE").exists():
        if not (path / "summary.json").exists():
            analyze(path)
        print(f"SKIP complete {path.relative_to(ROOT)}", flush=True)
        return

    summary = execute_once(item, cat, path, ledger, attempt=1)
    if summary is not None and should_retry_inconclusive(summary):
        quar = path.with_name(path.name + f"_inconclusive_{int(time.time())}")
        path.rename(quar)
        print(f"[{utcnow()}] TRANSIENT INCONCLUSIVE -> preserved at {quar.name}, retrying once...", flush=True)
        if wait_for_health():
            execute_once(item, cat, path, ledger, attempt=2)


def main() -> None:
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    ledger = OUT_ROOT / "r4_ledger.jsonl"
    cells = build_all_cells()
    print(f"[{utcnow()}] R4 Zero-Compromise Expansion initialized: {len(cells)} single-node cells + 24 multinode cells.", flush=True)

    for idx, item in enumerate(cells, 1):
        if PAUSE_FILE.exists():
            print(f"[{utcnow()}] PAUSE_EXPANSION detected before cell {idx}/{len(cells)}. Exiting cleanly.", flush=True)
            sys.exit(0)
        if not wait_for_health():
            print(f"[{utcnow()}] Host remained unhealthy; pausing cleanly before cell {idx}/{len(cells)}.", flush=True)
            sys.exit(2)
        run_one(item, ledger)

    if not PAUSE_FILE.exists():
        print(f"[{utcnow()}] Single-node R4 cells complete. Launching 3-node kind validation...", flush=True)
        subprocess.run([PY, str(ROOT / "scripts/live/run_multinode_validation.py")], cwd=ROOT, check=True)

    if not PAUSE_FILE.exists():
        print(f"[{utcnow()}] Running autonomous post-completion R4 analysis pipeline...", flush=True)
        for script in (
            "scripts/live/analyze_expansion_r4.py",
            "scripts/live/r4_heldout_sizing.py",
            "scripts/live/r4_breakeven_reconcile.py",
            "scripts/live/r4_statistical_inference.py",
            "scripts/live/r4_compression_audit.py",
        ):
            subprocess.run([PY, str(ROOT / script)], cwd=ROOT, check=True)
        (OUT_ROOT / "R4_ALL_COMPLETE").write_text(f"Completed at {utcnow()}\n", encoding="utf-8")
        print(f"[{utcnow()}] ALL R4 BATCHES & ANALYSES COMPLETE.", flush=True)


if __name__ == "__main__":
    main()
