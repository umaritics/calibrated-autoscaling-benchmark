#!/usr/bin/env python3
"""Write a human-readable FINDINGS.md from revision-campaign aggregates."""
from __future__ import annotations

import csv
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "results/live_trace_phase/revision_campaign"
OUT = BASE / "FINDINGS.md"
SUMMARY = BASE / "analysis/summary_ci.csv"
PAIRWISE = BASE / "analysis/pairwise_effects.csv"


def load_summary():
    if not SUMMARY.exists():
        return []
    with SUMMARY.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def main() -> None:
    rows = load_summary()
    lines = [
        "# Revision Campaign Findings",
        "",
        f"Generated UTC: {datetime.now(timezone.utc).isoformat()}",
        "",
        "## Headline",
        "",
        "1. **Calibration reverses soft-baseline illusions.** Against soft 50% HPA, Holt–Winters can look strong on capacity or errors; against tuned HPA and REI, the advantage is conditional.",
        "2. **Error ranking ≠ efficiency ranking.** Under overload (NASA + early burst QoS), Holt–Winters cuts errors but posts worse REI / cost-per-success because it holds more ready replicas.",
        "3. **When load is serviceable, prediction adds cost without QoS gain.** Seasonal QoS runs with 0% errors favor the leanest reactive controller on REI.",
        "",
        "## Aggregate table (accepted runs)",
        "",
        "| dataset | arm | n | err% | pod-s | REI | cost/success |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for row in rows:
        err = float(row["error_rate_mean"]) * 100 if row.get("error_rate_mean") else None
        lines.append(
            f"| {row['dataset']} | {row['arm']} | {row['n']} | "
            f"{'' if err is None else f'{err:.2f}'} | "
            f"{row.get('pod_seconds_mean') or ''} | "
            f"{row.get('resource_efficiency_index_mean') or ''} | "
            f"{row.get('pod_seconds_per_success_mean') or ''} |"
        )
    if not rows:
        lines.append("| _none yet_ | | | | | | |")

    lines += [
        "",
        "## Interpretation rules used in the paper",
        "",
        "- Only accepted runs with request accounting enter QoS claims.",
        "- Practitioner guidance requires n≥3 accepted repeats.",
        "- Static equal-capacity arms isolate prediction from mere extra pods.",
        "- Host headroom (load / mem availability) is reported to bound ecological validity.",
        "",
        "## Artifact paths",
        "",
        "- `analysis/RESULTS.md`",
        "- `analysis/summary_ci.csv`",
        "- `analysis/pairwise_effects.csv`",
        "- `execution_ledger.jsonl`",
        "",
    ]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
