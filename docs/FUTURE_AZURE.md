# Future work: Azure Public Dataset integration

This item is **deferred** from the current paper and submission package. It remains part of the long-term benchmark vision documented in `docs/course/Research_Development_Plan.md`.

## Why Azure still fits the project

The research question is regime-stratified autoscaling: when does a conservatively tuned reactive HPA beat lightweight prediction, and when does prediction pay for itself in service quality? Duman and Eken’s six synthetic patterns and our NASA/Alibaba extensions already provide pattern and real-trace evidence. Azure VM CPU traces add **production cloud variability** and let us test whether rule-based regime labels (spike, ramp, diurnal, chaotic) align with controller rankings on data that were not authored for the PHPA harness.

## Planned phases (not started in repo)

### Phase A — Offline characterization and forecasting (no cluster)

1. Download Azure Public Dataset VM CPU utilization series (5-minute granularity) from [Azure/AzurePublicDataset](https://github.com/Azure/AzurePublicDataset).
2. Segment traces into fixed windows (e.g. 24–48 h) and compute transparent features: coefficient of variation, lag-1 autocorrelation, FFT spectral entropy, peak-to-mean ratio, linear trend slope.
3. Assign interpretable regime labels with the rule-based classifier described in the development plan (primary) and optional k-means validation (secondary only).
4. Run the **same offline model stack** as Task 11 (`persistence`, moving average, exponential smoothing, histogram GBDT) with chronological splits and rolling origins.
5. Publish outputs under `results/azure_forecasting/` with `REPRODUCE.md`, `metrics.csv`, and `evidence_manifest.json` mirroring `results/real_world_forecasting/`.

### Phase B — Live replay on kind (optional, higher cost)

1. Select 2–4 labeled windows with contrasting regimes.
2. Normalize each window to a bounded RPS schedule using the **live trace protocol** (`docs/LIVE_TRACE_PROTOCOL.md`), documenting compression and mapping.
3. Run soft HPA, tuned HPA, and Holt–Winters PHPA once per window (descriptive n=1 unless repeats are added).
4. Store evidence under `results/live_trace_phase/azure_*` without overwriting accepted runs.

## Acceptance criteria before citing Azure in a publication

- Frozen preprocessing and split boundaries committed in JSON.
- SHA-256 manifests for raw inputs used.
- Verifier script (e.g. `scripts/verify_azure_forecasting.py`) that recomputes headline metrics from saved predictions.
- Explicit statement that Azure-derived live replays are **not** comparable to Duman pattern runs without matching protocol.

## Dependencies and risks

- Trace volume: use documented subsets; do not commit multi-GB archives to git (see `data/README.md`).
- Regime labels on Azure are **our** taxonomy; mapping to Duman’s six patterns is interpretive, not ground truth.
- Live replay requires Docker Desktop Kubernetes and the same operator stack as existing live phases.

## Owner and tracking

| Phase | Suggested owner | Target |
|---|---|---|
| A offline | Either co-author | After course submission if time permits |
| B live | Both | Optional journal extension |

When work starts, add a row to `docs/STATUS_DATASET_PHASE.md` and link this file from `README.md` under a “Future work” bullet.
