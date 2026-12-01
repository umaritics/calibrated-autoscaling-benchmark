#!/usr/bin/env python3
"""Aggregate revision-campaign runs with bootstrap CIs and tradeoff tables."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "results/live_trace_phase/revision_campaign"
OUT = BASE / "analysis"


def bootstrap_ci(values, n_boot=5000, alpha=0.05, seed=0):
    values = np.asarray(values, dtype=float)
    values = values[np.isfinite(values)]
    if len(values) == 0:
        return None, None, None
    if len(values) == 1:
        v = float(values[0])
        return v, v, v
    rng = np.random.default_rng(seed)
    means = []
    for _ in range(n_boot):
        sample = rng.choice(values, size=len(values), replace=True)
        means.append(sample.mean())
    lo, hi = np.quantile(means, [alpha / 2, 1 - alpha / 2])
    return float(values.mean()), float(lo), float(hi)


def cohens_d(a, b):
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    if len(a) < 2 or len(b) < 2:
        return None
    va, vb = a.var(ddof=1), b.var(ddof=1)
    pooled = np.sqrt(((len(a) - 1) * va + (len(b) - 1) * vb) / (len(a) + len(b) - 2))
    if pooled == 0:
        return None
    return float((a.mean() - b.mean()) / pooled)


def collect_rows():
    rows = []
    for summary in BASE.rglob("summary.json"):
        data = json.loads(summary.read_text())
        text = str(summary).replace("\\", "/")
        if "revision_campaign" not in text:
            continue
        if "/smoke/" in text or text.endswith("/smoke/summary.json"):
            continue
        if float(data.get("duration") or 0) < 300:
            continue  # ignore short smoke/pilot windows
        rows.append(
            {
                "path": str(summary.parent.relative_to(ROOT)),
                "phase": summary.parent.parent.parent.parent.name
                if summary.parent.parent.parent.parent.name.startswith(("A_", "B_", "C_", "D_", "E_", "F_"))
                else summary.parts[-5] if len(summary.parts) >= 5 else "",
                "dataset": data.get("dataset"),
                "arm": data.get("arm"),
                "repeat": data.get("repeat"),
                "decision": data.get("decision"),
                "error_rate": data.get("error_rate"),
                "p95_latency_s": data.get("p95_latency_s"),
                "pod_seconds": data.get("pod_seconds"),
                "mean_ready": data.get("mean_ready"),
                "max_ready": data.get("max_ready"),
                "pod_seconds_per_success": data.get("pod_seconds_per_success"),
                "resource_efficiency_index": data.get("resource_efficiency_index"),
                "slo500ms_violation_rate": data.get("slo500ms_violation_rate"),
                "cpu_hot_sample_fraction": data.get("cpu_hot_sample_fraction"),
                "mean_host_load1": data.get("mean_host_load1"),
                "min_host_mem_available_frac": data.get("min_host_mem_available_frac"),
                "static_replicas": data.get("static_replicas"),
                "successful_requests": data.get("successful_requests"),
                "scheduled_measurement_requests": data.get("scheduled_measurement_requests"),
            }
        )
    return pd.DataFrame(rows)


def summarize(df: pd.DataFrame) -> pd.DataFrame:
    accepted = df[df.decision == "ACCEPT"].copy()
    records = []
    for (dataset, arm), group in accepted.groupby(["dataset", "arm"]):
        metrics = [
            "error_rate",
            "pod_seconds",
            "p95_latency_s",
            "pod_seconds_per_success",
            "resource_efficiency_index",
            "slo500ms_violation_rate",
            "mean_ready",
            "cpu_hot_sample_fraction",
            "mean_host_load1",
            "min_host_mem_available_frac",
        ]
        row = {"dataset": dataset, "arm": arm, "n": len(group)}
        for metric in metrics:
            mean, lo, hi = bootstrap_ci(group[metric].to_numpy(), seed=hash((dataset, arm, metric)) % (2**32))
            row[f"{metric}_mean"] = mean
            row[f"{metric}_ci_lo"] = lo
            row[f"{metric}_ci_hi"] = hi
        records.append(row)
    return pd.DataFrame(records)


def pairwise(df: pd.DataFrame) -> pd.DataFrame:
    accepted = df[df.decision == "ACCEPT"]
    rows = []
    for dataset, group in accepted.groupby("dataset"):
        arms = sorted(group.arm.unique())
        for i, left in enumerate(arms):
            for right in arms[i + 1 :]:
                a = group[group.arm == left]
                b = group[group.arm == right]
                for metric in ("pod_seconds", "error_rate", "resource_efficiency_index"):
                    d = cohens_d(a[metric], b[metric])
                    rows.append(
                        {
                            "dataset": dataset,
                            "left": left,
                            "right": right,
                            "metric": metric,
                            "left_n": len(a),
                            "right_n": len(b),
                            "left_mean": float(a[metric].mean()) if len(a) else None,
                            "right_mean": float(b[metric].mean()) if len(b) else None,
                            "cohens_d": d,
                        }
                    )
    return pd.DataFrame(rows)


def write_markdown(summary: pd.DataFrame, pairs: pd.DataFrame, raw: pd.DataFrame) -> str:
    lines = [
        "# Revision campaign analysis",
        "",
        f"Accepted runs: {(raw.decision == 'ACCEPT').sum()} / {len(raw)}",
        "",
        "## Aggregate means with 95% bootstrap CIs",
        "",
        "| dataset | arm | n | err% | pod-s | REI | cost/success | host load1 |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for row in summary.itertuples():
        err = None if row.error_rate_mean is None else 100 * row.error_rate_mean
        lines.append(
            f"| {row.dataset} | {row.arm} | {row.n} | "
            f"{err if err is None else f'{err:.2f}'} | "
            f"{row.pod_seconds_mean if row.pod_seconds_mean is None else f'{row.pod_seconds_mean:.1f}'} | "
            f"{row.resource_efficiency_index_mean if row.resource_efficiency_index_mean is None else f'{row.resource_efficiency_index_mean:.3f}'} | "
            f"{row.pod_seconds_per_success_mean if row.pod_seconds_per_success_mean is None else f'{row.pod_seconds_per_success_mean:.4f}'} | "
            f"{row.mean_host_load1_mean if row.mean_host_load1_mean is None else f'{row.mean_host_load1_mean:.2f}'} |"
        )
    lines += ["", "## Pairwise Cohen's d (accepted runs only)", ""]
    if pairs.empty:
        lines.append("_No pairwise rows yet._")
    else:
        lines.append("| dataset | left | right | metric | d | left mean | right mean |")
        lines.append("|---|---|---|---|---:|---:|---:|")
        for row in pairs.itertuples():
            lines.append(
                f"| {row.dataset} | {row.left} | {row.right} | {row.metric} | "
                f"{'' if row.cohens_d is None else f'{row.cohens_d:.2f}'} | "
                f"{'' if row.left_mean is None else f'{row.left_mean:.4g}'} | "
                f"{'' if row.right_mean is None else f'{row.right_mean:.4g}'} |"
            )
    lines += [
        "",
        "## Interpretation notes",
        "",
        "- REI = success_rate / mean_ready (higher is better).",
        "- cost/success = pod_seconds / successful_requests (lower is better).",
        "- Static equal-capacity arms test whether prediction beats matched provision.",
        "- Recommendations require n>=3 accepted runs; otherwise report as exploratory.",
        "",
    ]
    return "\n".join(lines)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    raw = collect_rows()
    raw.to_csv(OUT / "all_runs.csv", index=False)
    if raw.empty:
        (OUT / "RESULTS.md").write_text("# Revision campaign analysis\n\nNo runs yet.\n")
        print("No revision runs found")
        return
    summary = summarize(raw)
    pairs = pairwise(raw)
    summary.to_csv(OUT / "summary_ci.csv", index=False)
    pairs.to_csv(OUT / "pairwise_effects.csv", index=False)
    text = write_markdown(summary, pairs, raw)
    (OUT / "RESULTS.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
