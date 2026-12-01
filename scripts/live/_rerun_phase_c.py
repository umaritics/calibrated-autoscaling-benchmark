#!/usr/bin/env python3
"""Clear failed Phase C runs and re-execute only Phase C, then finalize."""
from __future__ import annotations

import shutil
import subprocess
import time
from pathlib import Path

ROOT = Path.home() / "calibrated-autoscaling-benchmark"
PY = Path.home() / "calibrated-bench-venv/bin/python"
BASE = ROOT / "results/live_trace_phase/revision_campaign"


def main() -> None:
    cdir = BASE / "C_static_equal"
    if cdir.exists():
        for run in cdir.rglob("FAILED.txt"):
            parent = run.parent
            print(f"removing failed {parent}")
            shutil.rmtree(parent, ignore_errors=True)
        # also remove empty repeat dirs leftovers
        for path in sorted(cdir.rglob("*"), reverse=True):
            if path.is_dir():
                try:
                    path.rmdir()
                except OSError:
                    pass

    print("Starting Phase C only")
    proc = subprocess.run(
        [str(PY), str(ROOT / "scripts/live/run_revision_campaign.py"), "--seed", "20261125", "--phases", "C"],
        cwd=ROOT,
    )
    print("phase C returncode", proc.returncode)
    for script in (
        "scripts/live/analyze_revision_campaign.py",
        "scripts/live/write_findings_report.py",
        "scripts/live/fill_paper_tables.py",
    ):
        subprocess.run([str(PY), str(ROOT / script)], cwd=ROOT, check=False)
    complete = list((BASE / "C_static_equal").rglob("COMPLETE")) if (BASE / "C_static_equal").exists() else []
    print(f"C_static_equal COMPLETE={len(complete)}")


if __name__ == "__main__":
    main()
