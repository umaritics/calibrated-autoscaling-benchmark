#!/usr/bin/env python3
"""Fill main.tex placeholder tables from revision-campaign analysis CSVs."""
from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEX = ROOT / "FA26_Grp36_23i0585_23i0782_calibrated_autoscaling_benchmark" / "main.tex"
SUMMARY = ROOT / "results/live_trace_phase/revision_campaign/analysis/summary_ci.csv"

ARM_LABEL = {
    "strawman_hpa": "Soft HPA",
    "calibrated_hpa": "Tuned HPA",
    "holtwinters": "Holt--Winters",
    "holtwinters_tuned": "HW retuned",
    "holtwinters_70": "HW @70\\%",
    "holtwinters_period8": "HW period~8",
    "hpa_target70_only": "HPA 70\\% only",
    "hpa_scaledown300_only": "HPA 300\\,s only",
    "hpa_bounded_scaleup_only": "HPA bound-up only",
    "static_equal": "Static equal-cap.",
}


def fmt(x, digits=1):
    if x is None or x == "":
        return "--"
    return f"{float(x):.{digits}f}"


def rows_for(datasets, arms):
    if not SUMMARY.exists():
        return []
    out = []
    with SUMMARY.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["dataset"] not in datasets:
                continue
            if row["arm"] not in arms:
                continue
            out.append(row)
    return out


def latex_core(rows):
    if not rows:
        return (
            r"\multicolumn{6}{l}{\emph{Populated from revision campaign accepted aggregates; see repository CSV.}} \\"
        )
    lines = []
    for row in rows:
        label = ARM_LABEL.get(row["arm"], row["arm"])
        pattern = row["dataset"].replace("_qos_300s", "").replace("_", " ")
        err = float(row["error_rate_mean"]) * 100 if row["error_rate_mean"] else None
        lines.append(
            f"{pattern} & {label} & {fmt(err,1)} & {fmt(row['pod_seconds_mean'],1)} & "
            f"{fmt(row['resource_efficiency_index_mean'],3)} & "
            f"{fmt(row['pod_seconds_per_success_mean'],4)} \\\\"
        )
    return "\n".join(lines)


def latex_ablation(rows):
    if not rows:
        return r"\multicolumn{4}{l}{\emph{Populated from Phase~B accepted aggregates.}} \\"
    lines = []
    for row in rows:
        label = ARM_LABEL.get(row["arm"], row["arm"])
        err = float(row["error_rate_mean"]) * 100 if row["error_rate_mean"] else None
        lines.append(
            f"{label} & {fmt(err,1)} & {fmt(row['pod_seconds_mean'],1)} & "
            f"{fmt(row['resource_efficiency_index_mean'],3)} \\\\"
        )
    return "\n".join(lines)


def latex_static(rows):
    if not rows:
        return r"\multicolumn{5}{l}{\emph{Populated from Phase~C accepted aggregates.}} \\"
    lines = []
    for row in rows:
        label = ARM_LABEL.get(row["arm"], row["arm"])
        pattern = row["dataset"].replace("_qos_300s", "")
        err = float(row["error_rate_mean"]) * 100 if row["error_rate_mean"] else None
        lines.append(
            f"{pattern} & {label} & {fmt(err,1)} & {fmt(row['pod_seconds_mean'],1)} & "
            f"{fmt(row['resource_efficiency_index_mean'],3)} \\\\"
        )
    return "\n".join(lines)


def replace_between(text: str, start: str, end: str, body: str) -> str:
    i = text.index(start)
    j = text.index(end, i)
    # replace tabular body between toprule block markers using unique comments
    return text[:i] + start + "\n" + body + "\n" + text[j:]


def main() -> None:
    text = TEX.read_text(encoding="utf-8")
    core = rows_for(
        {"seasonal_qos_300s", "burst_qos_300s"},
        {"strawman_hpa", "calibrated_hpa", "holtwinters", "holtwinters_tuned"},
    )
    ablation = rows_for(
        {"seasonal_qos_300s"},
        {
            "strawman_hpa",
            "hpa_target70_only",
            "hpa_scaledown300_only",
            "hpa_bounded_scaleup_only",
            "calibrated_hpa",
            "holtwinters",
            "holtwinters_70",
            "holtwinters_period8",
            "holtwinters_tuned",
        },
    )
    static = rows_for(
        {"seasonal_qos_300s", "burst_qos_300s"},
        {"holtwinters", "static_equal", "calibrated_hpa"},
    )

    # Marker-based replacement keeps the LaTeX structure stable.
    replacements = [
        (
            "% BEGIN_CORE_QOS_ROWS",
            "% END_CORE_QOS_ROWS",
            latex_core(core),
        ),
        (
            "% BEGIN_ABLATION_ROWS",
            "% END_ABLATION_ROWS",
            latex_ablation(ablation),
        ),
        (
            "% BEGIN_STATIC_ROWS",
            "% END_STATIC_ROWS",
            latex_static(static),
        ),
    ]
    # If markers are absent, skip quietly (first-time manuscript).
    changed = False
    for start, end, body in replacements:
        if start in text and end in text:
            text = replace_between(text, start, end, body)
            changed = True
    if changed:
        TEX.write_text(text, encoding="utf-8")
        print(f"Updated {TEX}")
    else:
        print("No markers found; writing rows to analysis/table_snippets.tex instead")
        out = SUMMARY.parent / "table_snippets.tex"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(
            "\n".join(
                [
                    "% core",
                    latex_core(core),
                    "% ablation",
                    latex_ablation(ablation),
                    "% static",
                    latex_static(static),
                ]
            ),
            encoding="utf-8",
        )
        print(f"Wrote {out}")


if __name__ == "__main__":
    main()
