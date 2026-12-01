#!/usr/bin/env python3
"""Run R1 reviewer-requested sensitivity (60%/80% HPA) and matched-floor (min7) experiments."""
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
OUT = ROOT / "results/live_trace_phase/revision_campaign/E_r1_supplement"
PY = sys.executable


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()


def analyze_one(path: Path) -> dict:
    sys.path.insert(0, str(ROOT / "scripts/live"))
    from analyze_runs import analyze

    return analyze(path)


def build_cells(seed: int) -> list[dict]:
    rng = random.Random(seed)
    cells = []
    for arm in ("hpa_target60", "hpa_target80"):
        for dataset in ("seasonal_qos_300s", "burst_qos_300s"):
            for repeat in range(1, 4):
                cells.append(
                    dict(
                        phase="E_r1_supplement",
                        dataset=dataset,
                        arm=arm,
                        repeat=repeat,
                        warmup=120,
                        duration=300,
                        category="revision_campaign/E_r1_supplement",
                        static_replicas=0,
                    )
                )
    for repeat in range(1, 4):
        cells.append(
            dict(
                phase="E_r1_supplement",
                dataset="burst_qos_300s",
                arm="hpa_tuned_min7",
                repeat=repeat,
                warmup=120,
                duration=300,
                category="revision_campaign/E_r1_supplement",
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
        "stdout_tail": (proc.stdout or "")[-2000:],
        "stderr_tail": (proc.stderr or "")[-2000:],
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
    parser.add_argument("--seed", type=int, default=20261129)
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    cells = build_cells(args.seed)
    (OUT / "run_plan.json").write_text(json.dumps(cells, indent=2) + "\n")
    ledger = OUT / "execution_ledger.jsonl"
    print(f"=== R1 SUPPLEMENT: {len(cells)} planned cells ===", flush=True)
    for item in cells:
        run_one(item, ledger)
    subprocess.run([PY, str(ROOT / "scripts/live/analyze_revision_campaign.py")], cwd=ROOT, check=False)
    print("R1 supplement complete", flush=True)


if __name__ == "__main__":
    main()
