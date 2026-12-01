# Overnight execution plan

## Goal
Finish every panel-required experiment, collect results, write findings, and finalize the paper.

## Remote
- Host: `umar@dev1.corp.curatech.pk`
- Repo: `~/calibrated-autoscaling-benchmark`
- Supervisor: `scripts/live/overnight_supervisor.py` (auto-restarts campaign, finalizes at end)
- Campaign: `scripts/live/run_revision_campaign.py --phases A,C,B,D`

## Phase plan
| Phase | Content | Target |
|------|---------|--------|
| A | seasonal/burst QoS, 300s, 4 arms × 5 repeats | n=5 |
| C | static equal-capacity matched to HW mean ready | n=3/pattern |
| B | one-factor HPA ablations + HW@70/period8/tuned | n=3 |
| D | seasonal load sweep peaks 40–120 RPS | n=1 exploratory |

## Monitor
```bash
ssh umar@dev1.corp.curatech.pk
tail -f ~/calibrated-autoscaling-benchmark/results/live_trace_phase/revision_campaign/logs/supervisor.log
tail -f ~/calibrated-autoscaling-benchmark/results/live_trace_phase/revision_campaign/logs/campaign.out
cat ~/calibrated-autoscaling-benchmark/results/live_trace_phase/revision_campaign/logs/status.json
```

## After completion
Artifacts expected:
- `results/live_trace_phase/revision_campaign/analysis/RESULTS.md`
- `results/live_trace_phase/revision_campaign/FINDINGS.md`
- filled tables in `FA26_.../main.tex`
- `logs/status.json`

Then sync results back to the local workspace and regenerate figures.
