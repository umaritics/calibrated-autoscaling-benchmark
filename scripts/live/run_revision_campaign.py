#!/usr/bin/env python3
"""Panel-revision experiment campaign with sequential phases and resume safety.

Phase order (intentional):
  A. Core QoS seasonal/burst (300 s, n=5), randomized within phase
  C. Static equal-capacity matched to HW mean ready (requires A)
  B. One-factor ablations + retuned HW on seasonal (n=3)
  D. Load sweep on seasonal peaks

All runs use Protocol-B request accounting + host headroom logging.
"""
from __future__ import annotations

import argparse
import json
import math
import random
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results/live_trace_phase/revision_campaign"
PY = sys.executable

CORE_ARMS = ["strawman_hpa", "calibrated_hpa", "holtwinters", "holtwinters_tuned"]
ABLATION_ARMS = [
    "strawman_hpa",
    "hpa_target70_only",
    "hpa_scaledown300_only",
    "hpa_bounded_scaleup_only",
    "calibrated_hpa",
    "holtwinters",
    "holtwinters_70",
    "holtwinters_period8",
    "holtwinters_tuned",
]
SWEEP_PEAKS = [40, 60, 80, 100, 120]
SWEEP_ARMS = ["strawman_hpa", "calibrated_hpa", "holtwinters", "holtwinters_tuned"]


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()


def run_cmd(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)


def analyze_one(path: Path) -> dict:
    sys.path.insert(0, str(ROOT / "scripts/live"))
    from analyze_runs import analyze  # noqa: WPS433

    return analyze(path)


def mean_ready_from_summaries(paths: list[Path]) -> float | None:
    values = []
    for path in paths:
        summary = path / "summary.json"
        if not summary.exists():
            try:
                analyze_one(path)
            except Exception:
                continue
        if summary.exists():
            data = json.loads(summary.read_text())
            if data.get("decision") == "ACCEPT" and data.get("mean_ready") is not None:
                if float(data.get("duration") or 0) < 300:
                    continue
                values.append(float(data["mean_ready"]))
    if not values:
        return None
    return sum(values) / len(values)


def phase_a(seed: int) -> list[dict]:
    rng = random.Random(seed)
    cells = []
    for pattern in ("seasonal_qos_300s", "burst_qos_300s"):
        for repeat in range(1, 6):
            for arm in CORE_ARMS:
                cells.append(
                    dict(
                        phase="A_core_qos",
                        dataset=pattern,
                        arm=arm,
                        repeat=repeat,
                        warmup=120,
                        duration=300,
                        category="revision_campaign/A_core_qos",
                        static_replicas=0,
                    )
                )
    rng.shuffle(cells)
    return cells


def phase_b(seed: int) -> list[dict]:
    rng = random.Random(seed + 11)
    cells = []
    for repeat in range(1, 4):
        for arm in ABLATION_ARMS:
            cells.append(
                dict(
                    phase="B_ablation",
                    dataset="seasonal_qos_300s",
                    arm=arm,
                    repeat=repeat,
                    warmup=120,
                    duration=300,
                    category="revision_campaign/B_ablation",
                    static_replicas=0,
                )
            )
    rng.shuffle(cells)
    return cells


def phase_c(seed: int) -> list[dict]:
    """Build static equal-capacity arms from accepted HW means."""
    rng = random.Random(seed + 17)
    cells = []
    for dataset in ("seasonal_qos_300s", "burst_qos_300s"):
        hw_paths = list(
            (ROOT / "results/live_trace_phase/revision_campaign/A_core_qos" / dataset).glob(
                "repeat*/holtwinters"
            )
        )
        completed = [p for p in hw_paths if (p / "COMPLETE").exists()]
        mean_ready = mean_ready_from_summaries(completed)
        if mean_ready is None:
            print(f"WARN phase C: no HW mean ready for {dataset}; skipping", flush=True)
            continue
        replicas = max(1, int(math.ceil(mean_ready - 1e-9)))
        for repeat in range(1, 4):
            cells.append(
                dict(
                    phase="C_static_equal",
                    dataset=dataset,
                    arm="static_equal",
                    repeat=repeat,
                    warmup=120,
                    duration=300,
                    category="revision_campaign/C_static_equal",
                    static_replicas=replicas,
                    matched_to="holtwinters_mean_ready",
                    matched_mean_ready=mean_ready,
                )
            )
            # Also run a high-min HPA-style reference: soft HPA already in A;
            # add matched-capacity HW@same replicas is the static arm itself.
    rng.shuffle(cells)
    return cells


def phase_d(seed: int) -> list[dict]:
    rng = random.Random(seed + 23)
    cells = []
    for peak in SWEEP_PEAKS:
        for arm in SWEEP_ARMS:
            cells.append(
                dict(
                    phase="D_load_sweep",
                    dataset=f"seasonal_sweep_peak{peak}",
                    arm=arm,
                    repeat=1,
                    warmup=120,
                    duration=300,
                    category="revision_campaign/D_load_sweep",
                    static_replicas=0,
                    peak_rps=peak,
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
        # Resume-safe: quarantine unfinished directories and retry cleanly.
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
        str(item.get("static_replicas") or 0),
    ]
    print(f"START {item}", flush=True)
    started = time.time()
    proc = run_cmd(cmd)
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
    time.sleep(20)


def execute_phase(name: str, cells: list[dict], ledger: Path) -> None:
    print(f"=== PHASE {name}: {len(cells)} planned cells ===", flush=True)
    for item in cells:
        run_one(item, ledger)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=20261125)
    parser.add_argument(
        "--phases",
        default="A,C,B,D",
        help="Comma-separated phases in execution order (recommended A,C,B,D).",
    )
    parser.add_argument("--prepare-only", action="store_true")
    args = parser.parse_args()
    phases = [p.strip().upper() for p in args.phases.split(",") if p.strip()]

    OUT.mkdir(parents=True, exist_ok=True)
    prep = run_cmd([PY, str(ROOT / "scripts/live/prepare_revision_traces.py")])
    print(prep.stdout)
    if prep.returncode:
        print(prep.stderr, file=sys.stderr)
        raise SystemExit(prep.returncode)
    if args.prepare_only:
        return

    ledger = OUT / "execution_ledger.jsonl"
    builders = {"A": phase_a, "B": phase_b, "C": phase_c, "D": phase_d}
    plan_record = {"seed": args.seed, "phases": phases, "built_utc": utcnow(), "cells": {}}
    for phase in phases:
        if phase not in builders:
            raise SystemExit(f"Unknown phase {phase}")
        cells = builders[phase](args.seed)
        plan_record["cells"][phase] = cells
        (OUT / f"run_plan_phase_{phase}.json").write_text(json.dumps(cells, indent=2) + "\n")
        execute_phase(phase, cells, ledger)

    (OUT / "run_plan_sequential.json").write_text(json.dumps(plan_record, indent=2) + "\n")
    agg = run_cmd([PY, str(ROOT / "scripts/live/analyze_revision_campaign.py")])
    print(agg.stdout)
    findings = run_cmd([PY, str(ROOT / "scripts/live/write_findings_report.py")])
    print(findings.stdout)
    fill = run_cmd([PY, str(ROOT / "scripts/live/fill_paper_tables.py")])
    print(fill.stdout)
    print("Campaign complete", flush=True)


if __name__ == "__main__":
    main()
