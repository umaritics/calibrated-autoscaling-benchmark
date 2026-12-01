#!/usr/bin/env python3
"""Restart the revision campaign under the overnight supervisor (remote helper)."""
from __future__ import annotations

import os
import signal
import subprocess
import time
from pathlib import Path

ROOT = Path.home() / "calibrated-autoscaling-benchmark"
LOG = ROOT / "results/live_trace_phase/revision_campaign/logs"
LOG.mkdir(parents=True, exist_ok=True)


def pids_matching(needle: str) -> list[int]:
    out = subprocess.check_output(["ps", "-eo", "pid,args"], text=True)
    pids = []
    for line in out.splitlines()[1:]:
        line = line.strip()
        if needle not in line:
            continue
        if "_remote_restart_overnight.py" in line:
            continue
        if "overnight_supervisor.sh" in needle and "tee" in line:
            continue
        pid = int(line.split(None, 1)[0])
        if pid == os.getpid():
            continue
        pids.append(pid)
    return pids


def kill_needles(needles: list[str]) -> None:
    for needle in needles:
        for pid in pids_matching(needle):
            print(f"kill {pid} for {needle}")
            try:
                os.kill(pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
    time.sleep(3)
    for needle in needles:
        for pid in pids_matching(needle):
            print(f"kill -9 {pid} for {needle}")
            try:
                os.kill(pid, signal.SIGKILL)
            except ProcessLookupError:
                pass


def quarantine_unfinished() -> int:
    base = ROOT / "results/live_trace_phase/revision_campaign"
    count = 0
    for meta in base.rglob("metadata.json"):
        run = meta.parent
        text = str(run)
        if (run / "COMPLETE").exists():
            continue
        if "smoke" in text or "_incomplete_" in text:
            continue
        bad = run.with_name(f"{run.name}_incomplete_{int(time.time())}")
        run.rename(bad)
        print(f"quarantined {bad}")
        count += 1
    return count


def main() -> None:
    os.chdir(ROOT)
    kill_needles(
        [
            "scripts/live/run_revision_campaign.py",
            "scripts/live/run_trace.py",
            "scripts/live/overnight_supervisor.py",
            "scripts/live/overnight_supervisor.sh",
        ]
    )
    n = quarantine_unfinished()
    print(f"quarantined_total {n}")

    subprocess.run(
        [str(Path.home() / "calibrated-bench-venv/bin/python"), "scripts/live/prepare_revision_traces.py"],
        check=False,
    )

    py = Path.home() / "calibrated-bench-venv/bin/python"
    with (LOG / "supervisor.out").open("a", encoding="utf-8") as handle:
        proc = subprocess.Popen(
            [str(py), str(ROOT / "scripts/live/overnight_supervisor.py")],
            stdout=handle,
            stderr=subprocess.STDOUT,
            cwd=ROOT,
            start_new_session=True,
        )
    print(f"SUPERVISOR_PID={proc.pid}")
    time.sleep(8)
    print("campaign_pids", pids_matching("scripts/live/run_revision_campaign.py"))
    print("supervisor_pids", pids_matching("scripts/live/overnight_supervisor.py"))
    complete = list((ROOT / "results/live_trace_phase/revision_campaign").rglob("COMPLETE"))
    complete = [p for p in complete if "smoke" not in str(p)]
    print(f"COMPLETE={len(complete)}")
    for path in (LOG / "supervisor.log", LOG / "campaign.out"):
        if path.exists():
            print(f"--- {path.name} ---")
            print("\n".join(path.read_text(errors="replace").splitlines()[-25:]))


if __name__ == "__main__":
    main()
