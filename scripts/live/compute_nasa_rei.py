#!/usr/bin/env python3
"""Compute REI / cost-per-success for accepted NASA repeats (wow-factor table)."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "results/live_trace_phase/nasa_three_repeat/nasa"

ARMS = {
    "strawman_hpa": "Soft HPA",
    "calibrated_hpa": "Tuned HPA",
    "holtwinters": "Holt-Winters",
}


def main() -> None:
    rows = []
    for arm, label in ARMS.items():
        vals = []
        for summary in sorted(BASE.glob(f"repeat*/{arm}/summary.json")):
            data = json.loads(summary.read_text())
            if data.get("decision") != "ACCEPT":
                continue
            err = float(data["error_rate"])
            pod_s = float(data["pod_seconds"])
            mean_ready = float(data["mean_ready"])
            success = float(data["successful_requests"])
            vals.append(
                dict(
                    err=err,
                    pod_s=pod_s,
                    mean_ready=mean_ready,
                    cost=pod_s / success if success else None,
                    rei=(1.0 - err) / mean_ready if mean_ready else None,
                )
            )
        if not vals:
            continue
        rows.append(
            {
                "arm": label,
                "n": len(vals),
                "err_pct": 100 * np.mean([v["err"] for v in vals]),
                "pod_s": np.mean([v["pod_s"] for v in vals]),
                "mean_ready": np.mean([v["mean_ready"] for v in vals]),
                "cost": np.mean([v["cost"] for v in vals]),
                "rei": np.mean([v["rei"] for v in vals]),
            }
        )
        print(
            f"{label}: n={len(vals)} err%={rows[-1]['err_pct']:.2f} "
            f"pod_s={rows[-1]['pod_s']:.1f} ready={rows[-1]['mean_ready']:.2f} "
            f"cost/succ={rows[-1]['cost']:.4f} REI={rows[-1]['rei']:.3f}"
        )


if __name__ == "__main__":
    main()
