#!/usr/bin/env python3
"""Overnight R1 follow-on campaign: min5 burst floor, burst peak-RPS sweep, and seasonal sweep repeats."""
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
OUT = ROOT / "results/live_trace_phase/revision_campaign/F_r1_overnight"
PY = sys.executable
CORE_ARMS = ["strawman_hpa", "calibrated_hpa", "holtwinters", "holtwinters_tuned"]


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()


def analyze_one(path: Path) -> dict:
    sys.path.insert(0, str(ROOT / "scripts/live"))
    from analyze_runs import analyze

    return analyze(path)


def build_cells(seed: int) -> list[dict]:
    rng = random.Random(seed)
    cells = []
    # 1. Matched floor min5 on burst_qos_300s (n=3)
    for repeat in range(1, 4):
        cells.append(
            dict(
                phase="F_r1_overnight",
                dataset="burst_qos_300s",
                arm="hpa_tuned_min5",
                repeat=repeat,
                warmup=120,
                duration=300,
                category="revision_campaign/F_r1_overnight",
                static_replicas=0,
            )
        )
    # 2. Burst peak-RPS sweep (40..120 RPS, n=1) for SLO-onset frontier
    for peak in (40, 60, 80, 100, 120):
        for arm in CORE_ARMS:
            cells.append(
                dict(
                    phase="F_r1_overnight",
                    dataset=f"burst_sweep_peak{peak}",
                    arm=arm,
                    repeat=1,
                    warmup=120,
                    duration=300,
                    category="revision_campaign/F_r1_overnight",
                    static_replicas=0,
                )
            )
    # 3. Seasonal sweep repeats 2 & 3 at 40, 80, 120 RPS (upgrades Phase D from n=1 to n=3)
    for peak in (40, 80, 120):
        for repeat in (2, 3):
            for arm in CORE_ARMS:
                cells.append(
                    dict(
                        phase="F_r1_overnight",
                        dataset=f"seasonal_sweep_peak{peak}",
                        arm=arm,
                        repeat=repeat,
                        warmup=120,
                        duration=300,
                        category="revision_campaign/F_r1_overnight",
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
    print(f"START {item}", flush=True)
    started = time.time()
    proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    decision = "RUN_FAILED"
    summary = None
    if proc.returncode == 0 and path.exists():
        try:
            summary = analyze_one(path)
            decision = summary.get("decision")
        except Exception as exc:  # noqa: BLE001
            decision = f"ANALYZE_ERROR:{exc}"
            summary = None

    record = {
        "item": item,
        "returncode": proc.returncode,
        "decision": decision,
        "elapsed_s": time.time() - started,
        "finished_utc": utcnow(),
        "pod_seconds": None if not summary else summary.get("pod_seconds"),
        "error_rate": None if not summary else summary.get("error_rate"),
        "resource_efficiency_index": None if not summary else summary.get("resource_efficiency_index"),
    }
    with ledger.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record) + "\n")
    print(
        f"FINISHED rc={proc.returncode} decision={decision} "
        f"err={record['error_rate']} pods={record['pod_seconds']} "
        f"REI={record['resource_efficiency_index']}",
        flush=True,
    )
    time.sleep(15)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=20261130)
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    cells = build_cells(args.seed)
    (OUT / "run_plan.json").write_text(json.dumps(cells, indent=2) + "\n")
    ledger = OUT / "execution_ledger.jsonl"
    print(f"=== R1 OVERNIGHT: {len(cells)} planned cells ===", flush=True)
    for item in cells:
        run_one(item, ledger)
    subprocess.run([PY, str(ROOT / "scripts/live/analyze_revision_campaign.py")], cwd=ROOT, check=False)
    print("R1 overnight complete", flush=True)


if __name__ == "__main__":
    main()
