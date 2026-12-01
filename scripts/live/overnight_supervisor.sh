#!/usr/bin/env bash
# Overnight supervisor: keep revision campaign alive, then finalize artifacts.
set -uo pipefail
ROOT="${HOME}/calibrated-autoscaling-benchmark"
cd "$ROOT"
PY="${HOME}/calibrated-bench-venv/bin/python"
LOG_DIR="$ROOT/results/live_trace_phase/revision_campaign/logs"
mkdir -p "$LOG_DIR"
SUPER_LOG="$LOG_DIR/supervisor.log"
PID_FILE="$LOG_DIR/campaign.pid"
STATUS_FILE="$LOG_DIR/status.json"

log() { echo "[$(date -u +%Y-%m-%dT%H:%M:%SZ)] $*" | tee -a "$SUPER_LOG"; }

campaign_running() {
  if [[ -f "$PID_FILE" ]]; then
    local pid
    pid=$(cat "$PID_FILE")
    if kill -0 "$pid" 2>/dev/null; then
      return 0
    fi
  fi
  pgrep -f "run_revision_campaign.py" >/dev/null 2>&1
}

start_campaign() {
  log "Starting campaign phases=${PHASES:-A,C,B,D}"
  nohup "$PY" scripts/live/run_revision_campaign.py \
    --seed "${SEED:-20261125}" \
    --phases "${PHASES:-A,C,B,D}" \
    >>"$LOG_DIR/campaign.out" 2>&1 &
  echo $! >"$PID_FILE"
  log "Campaign PID $(cat "$PID_FILE")"
}

finalize() {
  log "Finalizing analysis and packaging"
  "$PY" scripts/live/analyze_revision_campaign.py >>"$LOG_DIR/finalize.out" 2>&1 || true
  "$PY" scripts/live/write_findings_report.py >>"$LOG_DIR/finalize.out" 2>&1 || true
  "$PY" scripts/live/fill_paper_tables.py >>"$LOG_DIR/finalize.out" 2>&1 || true
  tar -czf "$LOG_DIR/revision_results_$(date -u +%Y%m%dT%H%M%SZ).tgz" \
    results/live_trace_phase/revision_campaign/analysis \
    results/live_trace_phase/revision_campaign/execution_ledger.jsonl \
    results/live_trace_phase/revision_campaign/FINDINGS.md \
    FA26_Grp36_23i0585_23i0782_calibrated_autoscaling_benchmark/main.tex \
    2>/dev/null || true
  python3 - <<'PY'
import json
from datetime import datetime, timezone
from pathlib import Path
root = Path.home() / "calibrated-autoscaling-benchmark"
base = root / "results/live_trace_phase/revision_campaign"
complete = list(base.rglob("COMPLETE"))
failed = list(base.rglob("FAILED.txt"))
status = {
  "finished_utc": datetime.now(timezone.utc).isoformat(),
  "complete_runs": len(complete),
  "failed_runs": len(failed),
  "analysis_exists": (base / "analysis/RESULTS.md").exists(),
  "findings_exists": (base / "FINDINGS.md").exists(),
}
(base / "logs/status.json").write_text(json.dumps(status, indent=2) + "\n")
print(json.dumps(status, indent=2))
PY
  log "Finalize complete"
}

# If an old campaign is already running, adopt it.
if pgrep -f "run_revision_campaign.py" >/dev/null 2>&1; then
  pgrep -f "run_revision_campaign.py" | head -1 >"$PID_FILE"
  log "Adopting existing campaign PID $(cat "$PID_FILE")"
fi

IDLE_ROUNDS=0
MAX_IDLE=3
while true; do
  COMPLETE=$(find results/live_trace_phase/revision_campaign -path '*/smoke/*' -prune -o -name COMPLETE -print 2>/dev/null | wc -l)
  FAILED=$(find results/live_trace_phase/revision_campaign -name FAILED.txt 2>/dev/null | wc -l)
  log "heartbeat complete=$COMPLETE failed=$FAILED"

  if campaign_running; then
    IDLE_ROUNDS=0
    sleep 300
    continue
  fi

  # Campaign not running: either finished or crashed.
  if grep -q "Aggregate after campaign\|Finalizing\|No revision runs\|Wrote figures\|Updated\|Campaign complete" \
      "$LOG_DIR/campaign.out" 2>/dev/null; then
    # Heuristic: if process exited and ledger has many entries, finalize.
    LEDGER=$(wc -l < results/live_trace_phase/revision_campaign/execution_ledger.jsonl 2>/dev/null || echo 0)
    if [[ "$LEDGER" -ge 20 ]]; then
      log "Campaign process exited with ledger=$LEDGER; finalizing"
      finalize
      exit 0
    fi
  fi

  IDLE_ROUNDS=$((IDLE_ROUNDS + 1))
  log "Campaign not running (idle_round=$IDLE_ROUNDS); restarting"
  start_campaign
  if [[ "$IDLE_ROUNDS" -ge "$MAX_IDLE" ]]; then
    # Still useful to finalize whatever we have after repeated restarts settle.
    sleep 600
  fi
  sleep 300
done
