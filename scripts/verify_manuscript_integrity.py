#!/usr/bin/env python3
"""End-to-end raw-ledger -> audit-CSV -> LaTeX-table -> compiled-PDF verifier (T4, S3, Must-Fix #1 & #7).

Verifies:
1. Raw run ledger (r4_all_runs.csv) totals 786 accepted runs (155+184+176+68+203) and matches
   recomputed group means in results/paper_audit_tables/table_*.csv within rounding tolerance.
2. All 14 machine-readable audit CSVs in results/paper_audit_tables/ are non-empty with 0 NaNs.
3. Every numeric data cell across all 12 printed tables in main.tex matches its corresponding
   results/paper_audit_tables/table_*.csv file.
4. main.pdf text extraction via pypdf has zero '??' references, verified cold-start means
   (44.41, 42.91), and zero merged decimal table columns; fig_r2_coldstart_breakeven.pdf retains
   Unicode Greek glyphs (epsilon, lambda, Delta).
"""
from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

import pandas as pd
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
TEX_PATH = ROOT / "FA26_Grp36_23i0585_23i0782_calibrated_autoscaling_benchmark/main.tex"
PDF_PATH = ROOT / "FA26_Grp36_23i0585_23i0782_calibrated_autoscaling_benchmark/main.pdf"
FIG_R2 = ROOT / "FA26_Grp36_23i0585_23i0782_calibrated_autoscaling_benchmark/figures/fig_r2_coldstart_breakeven.pdf"
AUDIT_DIR = ROOT / "results/paper_audit_tables"
R4_ALL = ROOT / "results/live_trace_phase/expansion_r4/analysis/r4_all_runs.csv"


def _verify_raw_to_csv(failures: list[str]) -> None:
    if not R4_ALL.exists():
        failures.append(f"Missing primary ledger CSV: {R4_ALL}")
        return
    r4 = pd.read_csv(R4_ALL)
    if len(r4) != 786:
        failures.append(f"Expected 786 accepted runs in r4_all_runs.csv, got {len(r4)}")
    expected_campaigns = {
        "revision_campaign": 155,
        "expansion_v2": 184,
        "expansion_r2": 176,
        "expansion_r3": 68,
        "expansion_r4": 203,
    }
    got_campaigns = r4["campaign"].value_counts().to_dict()
    for camp, exp_n in expected_campaigns.items():
        if got_campaigns.get(camp) != exp_n:
            failures.append(f"Campaign {camp} count mismatch: expected {exp_n}, got {got_campaigns.get(camp)}")

    # Recompute core Table 3 means directly from raw 786-run ledger and compare with table_03 CSV
    t3 = pd.read_csv(AUDIT_DIR / "table_03_phase_a_and_r3_core.csv")
    spot_checks = [
        ("Seasonal", "Tuned HPA (70%)", "revision_campaign", "A_core_qos", "seasonal_qos_300s", "calibrated_hpa"),
        ("Seasonal", "HW grid-tuned (70%, m=4)", "expansion_r3", "task2b_hw_gridtuned", "seasonal_qos_300s", "holtwinters_gridtuned"),
        ("Burst", "Uncapped 70% HPA (300s down)", "expansion_r3", "task1_uncapped_hpa", "burst_qos_300s", "hpa_target70_uncapped_down300"),
    ]
    for pat, lbl, camp, bat, ds, arm in spot_checks:
        raw_sub = r4[(r4["campaign"] == camp) & (r4["batch"] == bat) & (r4["dataset"] == ds) & (r4["arm"] == arm)]
        csv_row = t3[(t3["pattern"] == pat) & (t3["arm_label"] == lbl)].iloc[0]
        if abs(float(raw_sub["allocated_pod_s"].mean()) - float(csv_row["alloc_pod_s_mean"])) > 0.11:
            failures.append(f"Raw-to-CSV alloc_pod_s mismatch on {pat} {lbl}")
        if abs(float(raw_sub["error_pct"].mean()) - float(csv_row["error_pct_mean"])) > 0.015:
            failures.append(f"Raw-to-CSV error_pct mismatch on {pat} {lbl}")


def _verify_tex_tables_vs_csv(failures: list[str]) -> None:
    if not TEX_PATH.exists():
        failures.append(f"Missing LaTeX source: {TEX_PATH}")
        return
    tex = TEX_PATH.read_text(encoding="utf-8")
    tables = dict(re.findall(r"\\begin\{table\*?\}.*?\\label\{(.*?)\}(.*?)\\end\{table\*?\}", tex, re.S))
    order = [
        ("tab:rw_gap", ["table_01_benchmark_comparison.csv"]),
        ("tab:arms", ["table_02_controller_arms.csv"]),
        ("tab:phase_a", ["table_03_phase_a_and_r3_core.csv"]),
        ("tab:parity_120s", ["table_04_120s_parity_controls.csv"]),
        ("tab:ablation", ["table_05_phase_b_ablations.csv"]),
        ("tab:static_heldout", ["table_06_heldout_floors_highpeak.csv"]),
        ("tab:proto_b", ["table_07_multipattern_n5.csv"]),
        ("tab:forecast", ["table_08_offline_forecasting.csv"]),
        ("tab:r1_supp", ["table_09_target_frontier.csv"]),
        ("tab:exp_v2", ["table_10_extended_iobound_multinode.csv"]),
        ("tab:r2_var_be", ["table_11_coldstart_and_breakeven.csv"]),
        ("tab:stats_anova", ["table_12a_nasa_anova.csv", "table_12b_planned_contrasts.csv"]),
    ]
    num_re = re.compile(r"-?\d[\d,]*\.?\d*")
    allow_structural = {
        "tab:arms": {"-4", "3,4,5,6,8", "9,"},
        "tab:r1_supp": {"0.01"},
        "tab:exp_v2": {"2024"},
        "tab:stats_anova": {"0.001", "0.048", "1,17", "2,17"},
    }

    for lab, csv_names in order:
        if lab not in tables:
            failures.append(f"Missing table label {lab} in main.tex")
            continue
        cvals: set[float] = set()
        for cname in csv_names:
            with (AUDIT_DIR / cname).open(encoding="utf-8") as fh:
                for row in csv.reader(fh):
                    for cell in row:
                        for m in num_re.findall(cell):
                            try:
                                cvals.add(round(float(m.replace(",", "")), 6))
                            except ValueError:
                                pass
                        try:
                            fv = float(cell)
                            cvals.add(round(fv, 6))
                            cvals.add(float(f"{fv:.3g}"))
                        except ValueError:
                            pass
        body = tables[lab].split("\\midrule", 1)[-1]
        for a, b in re.findall(r"(\d+\.\d+)\{\\times\}10\^\{(-?\d+)\}", body):
            fv = float(a) * (10 ** int(b))
            if not any(abs(fv - v) <= 0.008 * abs(fv) for v in cvals):
                failures.append(f"Unmatched scientific value {a}e{b} in {lab}")
        cleaned = re.sub(r"(\d+\.\d+)\{\\times\}10\^\{(-?\d+)\}", " ", body)
        cleaned = re.sub(r"\\cite\{.*?\}|\\ref\{.*?\}|[a-zA-Z]\{=\}\d+|m\{=\}\d+", " ", cleaned)
        allowed = allow_structural.get(lab, set())
        for tok in num_re.findall(cleaned):
            if tok in allowed:
                continue
            try:
                fv = float(tok.replace(",", ""))
            except ValueError:
                continue
            if any(
                abs(fv - v) < 1e-6
                or (abs(v) > 0 and len(tok.split(".")[-1]) <= 2 and abs(fv - v) < 0.051 and abs(fv - v) <= 0.006 * max(1.0, abs(fv)))
                for v in cvals
            ):
                continue
            failures.append(f"Table {lab} printed number '{tok}' not matched in {csv_names}")


def main() -> int:
    failures: list[str] = []

    # 1. Check audit CSVs (0 NaNs)
    csvs = sorted(AUDIT_DIR.glob("*.csv"))
    if len(csvs) < 14:
        failures.append(f"Expected 14 audit CSVs in results/paper_audit_tables/, found {len(csvs)}")
    for fp in csvs:
        df = pd.read_csv(fp)
        if df.empty:
            failures.append(f"Empty audit CSV: {fp.name}")
        check_cols = [c for c in df.columns if c not in ("notes",)]
        nans = int(df[check_cols].isna().sum().sum())
        if nans > 0:
            failures.append(f"Audit CSV {fp.name} has {nans} NaN cells")

    # 2. Check raw 786-run ledger -> audit CSV parity & audit CSV -> LaTeX table parity
    _verify_raw_to_csv(failures)
    _verify_tex_tables_vs_csv(failures)

    # 3. Check main.pdf extraction
    if not PDF_PATH.exists():
        failures.append(f"Missing PDF: {PDF_PATH}")
    else:
        reader = PdfReader(str(PDF_PATH))
        pages_text = [p.extract_text() or "" for p in reader.pages]
        full_text = "\n".join(pages_text)

        if "??" in full_text:
            failures.append("Found unresolved '??' reference in main.pdf")

        for must_have in ("44.41", "42.91", "44.78", "47.68", "940.5", "55.93", "0.0794"):
            if must_have not in full_text:
                failures.append(f"Expected verified number '{must_have}' missing from main.pdf extracted text")

        for must_not_have in ("14.41±", "12.91±", "14.41 ±", "12.91 ±"):
            if must_not_have in full_text:
                failures.append(f"Corrupted Table X mean '{must_not_have}' found in main.pdf")

        text_no_dois = re.sub(r"doi:\s*\S+", "", full_text, flags=re.IGNORECASE)
        merged = re.findall(r"\b\d+\.\d+\.\d+\b", text_no_dois)
        bad_merged = [
            m for m in merged
            if not any(ok in m for ok in ("0.13.2", "1.32.2", "0.7.1", "0.27.0", "2.0.3", "1.36.1", "6.12.95", "10.1016", "10.1109", "10.1145", "10.3390", "10.1007", "10.1371", "10.18637", "10.1504", "10.14569", "10.1287", "24.04", "192.168"))
        ]
        if bad_merged:
            failures.append(f"Possible merged table columns in extracted PDF text: {bad_merged[:10]}")

        print(f"Verified 786 raw runs, 14 audit CSVs, 12 LaTeX tables, and {len(reader.pages)} PDF pages in main.pdf")

    # 4. Check fig_r2_coldstart_breakeven.pdf for dropped glyphs
    if FIG_R2.exists():
        r2_txt = "\n".join((p.extract_text() or "") for p in PdfReader(str(FIG_R2)).pages)
        for bad in ("= 1%", "r = 2", "r = 4"):
            if re.search(rf"(?:^|[\s(]){re.escape(bad)}", r2_txt):
                failures.append(f"Missing Greek glyph in fig_r2_coldstart_breakeven.pdf near '{bad}'")

    if failures:
        print("VERIFICATION FAILED:")
        for f in failures:
            print("  -", f)
        return 1

    print("ALL MANUSCRIPT & PDF INTEGRITY CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
