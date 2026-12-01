#!/usr/bin/env python3
"""Overnight supervisor: keep revision campaign alive, then finalize artifacts."""
from __future__ import annotations

import json
import os
import signal
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path.home() / "calibrated-autoscaling-benchmark"
PY = Path.home() / "calibrated-bench-venv/bin/python"
LOG_DIR = ROOT / "results/live_trace_phase/revision_campaign/logs"
PID_FILE = LOG_DIR / "campaign.pid"
SUPER_LOG = LOG_DIR / "supervisor.log"
SEED = os.environ.get("SEED", "20261125")
PHASES = os.environ.get("PHASES", "A,C,B,D")


def log(msg: str) -> None:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    line = f"[{datetime.now(timezone.utc).isoformat()}] {msg}"
    print(line, flush=True)
    with SUPER_LOG.open("a", encoding="utf-8") as handle:
        handle.write(line + "\n")


def pids_for(needle: str) -> list[int]:
    out = subprocess.check_output(["ps", "-eo", "pid,args"], text=True)
    pids = []
    for line in out.splitlines()[1:]:
        if needle not in line:
            continue
        if "overnight_supervisor.py" in line:
            continue
        pid = int(line.split(None, 1)[0])
        if pid != os.getpid():
            pids.append(pid)
    return pids


def campaign_running() -> bool:
    if PID_FILE.exists():
        try:
            pid = int(PID_FILE.read_text().strip())
            os.kill(pid, 0)
            return True
        except (ValueError, ProcessLookupError, PermissionError):
            pass
    return bool(pids_for("scripts/live/run_revision_campaign.py"))


def start_campaign() -> None:
    log(f"Starting campaign phases={PHASES}")
    out = (LOG_DIR / "campaign.out").open("a", encoding="utf-8")
    proc = subprocess.Popen(
        [
            str(PY),
            str(ROOT / "scripts/live/run_revision_campaign.py"),
            "--seed",
            SEED,
            "--phases",
            PHASES,
        ],
        cwd=ROOT,
        stdout=out,
        stderr=subprocess.STDOUT,
        start_new_session=True,
    )
    PID_FILE.write_text(str(proc.pid))
    log(f"Campaign PID {proc.pid}")


def complete_count() -> int:
    base = ROOT / "results/live_trace_phase/revision_campaign"
    return len([p for p in base.rglob("COMPLETE") if "smoke" not in str(p)])


def finalize() -> None:
    log("Finalizing analysis and packaging")
    for script in (
        "scripts/live/analyze_revision_campaign.py",
        "scripts/live/write_findings_report.py",
        "scripts/live/fill_paper_tables.py",
    ):
        subprocess.run([str(PY), str(ROOT / script)], cwd=ROOT, check=False)
    status = {
        "finished_utc": datetime.now(timezone.utc).isoformat(),
        "complete_runs": complete_count(),
        "failed_runs": len(list((ROOT / "results/live_trace_phase/revision_campaign").rglob("FAILED.txt"))),
        "analysis_exists": (ROOT / "results/live_trace_phase/revision_campaign/analysis/RESULTS.md").exists(),
        "findings_exists": (ROOT / "results/live_trace_phase/revision_campaign/FINDINGS.md").exists(),
    }
    (LOG_DIR / "status.json").write_text(json.dumps(status, indent=2) + "\n")
    log(f"Finalize complete: {status}")


def main() -> None:
    os.chdir(ROOT)
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    if campaign_running():
        pids = pids_for("scripts/live/run_revision_campaign.py")
        if pids:
            PID_FILE.write_text(str(pids[0]))
            log(f"Adopting existing campaign PID {pids[0]}")
    else:
        start_campaign()

    idle_rounds = 0
    while True:
        complete = complete_count()
        running = campaign_running()
        log(f"heartbeat complete={complete} running={running}")
        if running:
            idle_rounds = 0
            time.sleep(300)
            continue

        ledger = ROOT / "results/live_trace_phase/revision_campaign/execution_ledger.jsonl"
        ledger_n = sum(1 for _ in ledger.open()) if ledger.exists() else 0
        campaign_out = LOG_DIR / "campaign.out"
        text = campaign_out.read_text(errors="replace") if campaign_out.exists() else ""
        if "Campaign complete" in text and ledger_n >= 20:
            finalize()
            return

        idle_rounds += 1
        log(f"Campaign not running (idle_round={idle_rounds}, ledger={ledger_n}); restarting")
        start_campaign()
        if idle_rounds >= 8 and ledger_n >= 20:
            log("Too many restarts with substantial ledger; finalizing partial results")
            finalize()
            return
        time.sleep(300)


if __name__ == "__main__":
    main()
