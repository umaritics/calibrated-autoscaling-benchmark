#!/usr/bin/env python3
import json
from pathlib import Path

ROOT = Path.home() / "calibrated-autoscaling-benchmark"
base = ROOT / "results/live_trace_phase/revision_campaign"

print("=== C static runs ===")
for path in sorted((base / "C_static_equal").rglob("metadata.json")):
    run = path.parent
    meta = json.loads(path.read_text())
    summary = run / "summary.json"
    complete = (run / "COMPLETE").exists()
    failed = (run / "FAILED.txt").exists()
    decision = None
    if summary.exists():
        decision = json.loads(summary.read_text()).get("decision")
    print(
        run.relative_to(base),
        "complete=" + str(complete),
        "failed=" + str(failed),
        "decision=" + str(decision),
        "static_replicas=" + str(meta.get("static_replicas")),
        "duration=" + str(meta.get("duration")),
    )
    if failed:
        print("  FAIL:", (run / "FAILED.txt").read_text()[:300])
    if summary.exists() and decision and decision != "ACCEPT":
        data = json.loads(summary.read_text())
        bad = [k for k, v in data.get("checks", {}).items() if not v]
        print("  checks_failed:", bad)

print("\n=== FAILED anywhere ===")
for path in sorted(base.rglob("FAILED.txt")):
    print(path.relative_to(base))
    print((path.read_text()[:240] + "\n---"))

print("\n=== phase counts ===")
for phase in ("A_core_qos", "B_ablation", "C_static_equal", "D_load_sweep"):
    n = len(list((base / phase).rglob("COMPLETE"))) if (base / phase).exists() else 0
    print(f"{phase}={n}")

plan_c = base / "run_plan_phase_C.json"
if plan_c.exists():
    cells = json.loads(plan_c.read_text())
    print(f"\nplan C cells={len(cells)}")
    if cells:
        print(cells[0])

findings = base / "FINDINGS.md"
print("\nfindings_exists", findings.exists())
if findings.exists():
    print("\n".join(findings.read_text().splitlines()[:35]))
