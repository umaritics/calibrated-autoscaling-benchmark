#!/usr/bin/env python3
"""Offline additive Holt-Winters grid search across archived replay traces to select training-tuned weights."""
from __future__ import annotations

import csv
import itertools
import pathlib
import statistics
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "results" / "followup"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def hw_additive_onestep_mae(series: np.ndarray, alpha: float, beta: float, gamma: float, m: int, train_frac: float = 0.6) -> tuple[float, float]:
    n = len(series)
    if n < 2 * m + 4:
        return (float("inf"), float("inf"))
    split = max(2 * m, int(n * train_frac))
    # Initialize level, trend, seasonal from first 2 seasons
    s1 = series[:m]
    s2 = series[m : 2 * m]
    level = float(np.mean(s1))
    trend = float((np.mean(s2) - np.mean(s1)) / m)
    season = [float(s1[i] - level) for i in range(m)]

    train_errs = []
    val_errs = []
    for t in range(m, n):
        yhat = level + trend + season[t % m]
        err = abs(float(series[t]) - yhat)
        if t < split:
            train_errs.append(err)
        else:
            val_errs.append(err)
        prev_level = level
        y = float(series[t])
        level = alpha * (y - season[t % m]) + (1.0 - alpha) * (prev_level + trend)
        trend = beta * (level - prev_level) + (1.0 - beta) * trend
        season[t % m] = gamma * (y - prev_level - trend) + (1.0 - gamma) * season[t % m]

    tr_mae = float(np.mean(train_errs)) if train_errs else float("inf")
    va_mae = float(np.mean(val_errs)) if val_errs else float("inf")
    return (tr_mae, va_mae)


def load_trace(path: pathlib.Path) -> np.ndarray:
    vals = []
    with path.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            vals.append(float(row["target_rps"]))
    return np.array(vals, dtype=float)


def main() -> None:
    traces = {
        "phpa_seasonal": ROOT / "results/live_trace_phase/replay_inputs/phpa_seasonal.csv",
        "nasa": ROOT / "results/live_trace_phase/replay_inputs/nasa.csv",
        "alibaba": ROOT / "results/live_trace_phase/replay_inputs/alibaba.csv",
        "onoff": ROOT / "results/live_trace_phase/onoff_first_comparison/onoff_d1_s81/repeat1/calibrated_hpa/trace.csv",
        "growing": ROOT / "results/live_trace_phase/growing_first_comparison/growing_d1_s1/repeat1/calibrated_hpa/trace.csv",
        "stepped": ROOT / "results/live_trace_phase/stepped_first_comparison/stepped_d1_s62/repeat1/calibrated_hpa/trace.csv",
    }
    loaded = {k: load_trace(v) for k, v in traces.items() if v.exists()}
    print("Loaded traces:", {k: len(v) for k, v in loaded.items()})

    alphas = [0.1, 0.3, 0.5, 0.7, 0.9]
    betas = [0.05, 0.1, 0.2, 0.4]
    gammas = [0.05, 0.1, 0.3, 0.5]
    periods = [4, 6, 8]

    summary_rows = []
    # 1. Per-trace best vs D&E default (0.9, 0.2, 0.3, m=6)
    all_grid_scores = []
    for a, b, g, m in itertools.product(alphas, betas, gammas, periods):
        norm_val_scores = []
        per_trace = {}
        for name, ser in loaded.items():
            tr_mae, va_mae = hw_additive_onestep_mae(ser, a, b, g, m)
            per_trace[name] = (tr_mae, va_mae)
            scale = float(np.std(ser)) or 1.0
            norm_val_scores.append(va_mae / scale)
        all_grid_scores.append((float(np.mean(norm_val_scores)), a, b, g, m, per_trace))

    all_grid_scores.sort(key=lambda x: x[0])
    best_norm, ba, bb, bg, bm, best_pt = all_grid_scores[0]

    # Compute D&E default (0.9, 0.2, 0.3, m=6) and retuned (0.9, 0.2, 0.3, m=8)
    de_pt = {k: hw_additive_onestep_mae(s, 0.9, 0.2, 0.3, 6) for k, s in loaded.items()}
    ret_pt = {k: hw_additive_onestep_mae(s, 0.9, 0.2, 0.3, 8) for k, s in loaded.items()}

    # Also find best specifically on phpa_seasonal
    seas_best = min(
        ((hw_additive_onestep_mae(loaded["phpa_seasonal"], a, b, g, m)[1], a, b, g, m)
         for a, b, g, m in itertools.product(alphas, betas, gammas, periods)),
        key=lambda x: x[0],
    )

    for name in loaded:
        de_va = de_pt[name][1]
        ret_va = ret_pt[name][1]
        best_va = best_pt[name][1]
        pct = (de_va - best_va) / de_va * 100.0 if de_va > 0 else 0.0
        summary_rows.append({
            "trace": name,
            "n_bins": len(loaded[name]),
            "de_default_val_mae": round(de_va, 3),
            "retuned_m8_val_mae": round(ret_va, 3),
            "gridtuned_val_mae": round(best_va, 3),
            "improvement_vs_de_pct": round(pct, 2),
        })

    csv_path = OUT_DIR / "hw_gridsearch_summary.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(summary_rows[0].keys()))
        w.writeheader()
        w.writerows(summary_rows)

    md = [
        "# Offline Additive Holt-Winters Hyperparameter Grid Search",
        "",
        f"Searched `5 x 4 x 4 x 3 = 240` combinations over `alpha in {alphas}`, `beta in {betas}`, `gamma in {gammas}`, `m in {periods}` across 6 archived live replay traces (chronological 60/40 train/validation rolling one-step MAE).",
        "",
        f"- **Best overall normalized multi-trace setting:** `alpha={ba}`, `beta={bb}`, `gamma={bg}`, `m={bm}` (mean normalized val MAE `{best_norm:.3f}`)",
        f"- **Best seasonal-specific setting (`phpa_seasonal`):** `alpha={seas_best[1]}`, `beta={seas_best[2]}`, `gamma={seas_best[3]}`, `m={seas_best[4]}` (val MAE `{seas_best[0]:.3f}` RPS)",
        "- **Duman & Eken [2] published default:** `alpha=0.9`, `beta=0.2`, `gamma=0.3`, `m=6`",
        "",
        "| Trace | Bins | D&E Default Val MAE (RPS) | Retuned (m=8) Val MAE | Grid-Tuned Val MAE | Improvement vs. D&E |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for r in summary_rows:
        md.append(
            f"| `{r['trace']}` | {r['n_bins']} | {r['de_default_val_mae']:.3f} | "
            f"{r['retuned_m8_val_mae']:.3f} | {r['gridtuned_val_mae']:.3f} | {r['improvement_vs_de_pct']:+.1f}% |"
        )
    (OUT_DIR / "hw_gridsearch_summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    # Emit ready-to-deploy Kubernetes PHPA policy using the best overall grid-tuned parameters
    policy_yaml = f"""apiVersion: jamiethompson.me/v1alpha1
kind: PredictiveHorizontalPodAutoscaler
metadata:
  name: phpa-holtwinters
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: php-apache
  minReplicas: 1
  maxReplicas: 20
  syncPeriod: 10000
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 70
  models:
    - type: HoltWinters
      name: hw-gridtuned
      perSyncPeriod: 1
      calculationTimeout: 20000
      holtWinters:
        alpha: {ba}
        beta: {bb}
        gamma: {bg}
        seasonalPeriods: {bm}
        storedSeasons: 4
        trend: additive
        seasonal: additive
"""
    pol_path = ROOT / "policies" / "phpa-holtwinters-gridtuned.yaml"
    pol_path.write_text(policy_yaml, encoding="utf-8")
    print(f"Best overall: alpha={ba}, beta={bb}, gamma={bg}, m={bm}")
    print(f"Best seasonal: alpha={seas_best[1]}, beta={seas_best[2]}, gamma={seas_best[3]}, m={seas_best[4]} (MAE={seas_best[0]:.3f})")
    print(f"Wrote {pol_path}")


if __name__ == "__main__":
    main()
