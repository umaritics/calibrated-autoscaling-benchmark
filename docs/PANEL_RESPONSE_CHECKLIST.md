# Panel response checklist

| Panel item | Status | Where addressed |
|------------|--------|-----------------|
| 3.1 Protocol A QoS + 300s + n≥5 + randomized | **Running** on `dev1` (Phase A) | `run_revision_campaign.py`, `main.tex` §IV–V |
| 3.2 One-factor ablations + HW@70% | **Implemented + queued** (Phase B) | `policies/hpa-*-only.yaml`, `phpa-holtwinters-70.yaml` |
| 3.3 Retuned predictor (period 8, joint) | **Implemented + queued** | `phpa-holtwinters-period8.yaml`, `phpa-holtwinters-tuned.yaml` |
| 3.4 Stats: CIs, n disclosure, no overclaim | **Done in analysis + paper** | `analyze_revision_campaign.py`, Discussion |
| 3.4b Capacity–QoS metric | **Done (REI + cost/success)** | Table `tab:rei`, Fig `fig_nasa_rei` |
| 3.5 Host headroom | **Done in harness** | `run_trace.host_headroom`, analyzer fields |
| Equal-capacity static control | **Implemented + queued** (Phase C) | `static_equal` arm |
| Load sweep | **Implemented + queued** (Phase D) | `prepare_revision_traces.py` |
| Fix VI-E contradiction | **Done** | Guidance requires request-accounted n≥3 |
| Compress offline D1 | **Done** | Short subsection only |
| Rename strawman | **Done** | Soft/reference HPA |
| Modest title | **Done** | Calibrated Reactive Baselines versus… |
| Citation audit / Autopilot caveat | **Done** | Tuned knobs justified; Autopilot not over-claimed |
| Remove trivial derived ablation | **Done** | Replaced by live one-factor plan |

## Headline finding already supported by existing NASA evidence
Holt–Winters cuts errors (18% vs 38–45%) but has the **worst REI (0.099)**; tuned HPA has the **best REI (0.286)**. Error ranking ≠ efficiency ranking.

## Remote campaign
- Host: `umar@dev1.corp.curatech.pk`
- Dir: `~/calibrated-autoscaling-benchmark`
- Log: `results/live_trace_phase/revision_campaign/logs/campaign.out`
- ETA: Phase A alone ≈ 40 runs × ~8–10 min ≈ 6–8 hours
