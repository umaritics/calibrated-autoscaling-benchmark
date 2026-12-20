#!/usr/bin/env python3
"""Audit host hardware metadata (memtotal_kb, CPU headroom, timestamps) across all COMPLETE runs."""
from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LIVE_BASE = ROOT / "results/live_trace_phase"
OUT_CSV = LIVE_BASE / "expansion_r2/analysis/host_audit.csv"


def main() -> None:
    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    summary = Counter()

    for campaign in ("revision_campaign", "expansion_v2", "expansion_r2"):
        croot = LIVE_BASE / campaign
        if not croot.exists():
            continue
        for comp in sorted(croot.rglob("COMPLETE")):
            run_dir = comp.parent
            rel_parts = run_dir.relative_to(croot).parts
            if "smoke" in rel_parts:
                continue
            sum_path = run_dir / "summary.json"
            met_path = run_dir / "metrics.jsonl"
            decision = "UNKNOWN"
            dataset = ""
            arm = ""
            repeat = ""
            duration = ""
            if sum_path.exists():
                s = json.loads(sum_path.read_text())
                decision = s.get("decision", "UNKNOWN")
                dataset = s.get("dataset", "")
                arm = s.get("arm", "")
                repeat = s.get("repeat", "")
                duration = s.get("intended_replay_duration_s", "")
            memtotal_kb = None
            utc_first = ""
            if met_path.exists():
                with met_path.open("r", encoding="utf-8", errors="ignore") as f:
                    first = f.readline().strip()
                if first:
                    m = json.loads(first)
                    memtotal_kb = m.get("host_headroom", {}).get("memtotal_kb")
                    utc_first = m.get("utc", "")

            rows.append(
                {
                    "campaign": campaign,
                    "path": str(run_dir.relative_to(LIVE_BASE)),
                    "dataset": dataset,
                    "arm": arm,
                    "repeat": repeat,
                    "duration_s": duration,
                    "decision": decision,
                    "memtotal_kb": memtotal_kb,
                    "utc_first": utc_first,
                }
            )
            summary[(campaign, decision, memtotal_kb)] += 1

    with OUT_CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["campaign", "path", "dataset", "arm", "repeat", "duration_s", "decision", "memtotal_kb", "utc_first"],
        )
        w.writeheader()
        w.writerows(rows)

    print(f"Wrote {len(rows)} rows to {OUT_CSV.relative_to(ROOT)}")
    for k, v in sorted(summary.items()):
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
