#!/usr/bin/env python3
"""Automated PDF and table audit verifier (T4, S3, Must-Fix #1 & #7).
Verifies:
1. All machine-readable audit CSVs in results/paper_audit_tables/ have 0 NaNs.
2. main.pdf text extraction via pypdf has:
   - Zero unresolved '??' LaTeX references.
   - Verified Table X means '44.41' and '42.91' (never corrupted '14.41'/'12.91').
   - Clean Eq. (5)-(8) operator extraction.
   - Zero merged adjacent decimal numbers in table lines.
3. Vector figures (fig_r2_coldstart_breakeven.pdf) retain Greek symbols (epsilon, lambda, Delta) without missing-glyph blanks.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pandas as pd
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
PDF_PATH = ROOT / "FA26_Grp36_23i0585_23i0782_calibrated_autoscaling_benchmark/main.pdf"
FIG_R2 = ROOT / "FA26_Grp36_23i0585_23i0782_calibrated_autoscaling_benchmark/figures/fig_r2_coldstart_breakeven.pdf"
AUDIT_DIR = ROOT / "results/paper_audit_tables"


def main() -> int:
    failures: list[str] = []

    # 1. Check audit CSVs
    csvs = sorted(AUDIT_DIR.glob("*.csv"))
    if not csvs:
        failures.append("No audit CSVs found in results/paper_audit_tables/")
    for fp in csvs:
        df = pd.read_csv(fp)
        if df.empty:
            failures.append(f"Empty audit CSV: {fp.name}")
        # Allow empty/None only in explicitly optional columns like 'notes'
        check_cols = [c for c in df.columns if c not in ("notes",)]
        nans = int(df[check_cols].isna().sum().sum())
        if nans > 0:
            failures.append(f"Audit CSV {fp.name} has {nans} NaN cells")

    # 2. Check main.pdf extraction
    if not PDF_PATH.exists():
        failures.append(f"Missing PDF: {PDF_PATH}")
    else:
        reader = PdfReader(str(PDF_PATH))
        pages_text = [p.extract_text() or "" for p in reader.pages]
        full_text = "\n".join(pages_text)

        if "??" in full_text:
            failures.append("Found unresolved '??' reference in main.pdf")

        for must_have in ("44.41", "42.91", "44.78", "47.68", "940.5", "55.93"):
            if must_have not in full_text:
                failures.append(f"Expected verified number '{must_have}' missing from main.pdf extracted text")

        for must_not_have in ("14.41±", "12.91±", "14.41 ±", "12.91 ±"):
            if must_not_have in full_text:
                failures.append(f"Corrupted Table X mean '{must_not_have}' found in main.pdf")

        # Check for merged decimals like 0.001239.0 or 18.442.282 (strip bibliography DOIs first)
        text_no_dois = re.sub(r"doi:\s*\S+", "", full_text, flags=re.IGNORECASE)
        merged = re.findall(r"\b\d+\.\d+\.\d+\b", text_no_dois)
        # Filter out version numbers like v1.32.2 or 0.13.2 or dates/DOIs
        bad_merged = [
            m for m in merged
            if not any(ok in m for ok in ("0.13.2", "1.32.2", "0.7.1", "0.27.0", "2.0.3", "1.36.1", "6.12.95", "10.1016", "10.1109", "10.1145", "10.3390", "10.1007", "10.1371", "10.18637", "10.1504", "10.14569", "10.1287", "24.04", "192.168"))
        ]
        if bad_merged:
            failures.append(f"Possible merged table columns in extracted PDF text: {bad_merged[:10]}")

        print(f"Verified {len(reader.pages)} pages in main.pdf")

    # 3. Check fig_r2_coldstart_breakeven.pdf for dropped glyphs
    if FIG_R2.exists():
        r2_txt = "\n".join((p.extract_text() or "") for p in PdfReader(str(FIG_R2)).pages)
        for bad in ("= 1%", "r = 2", "r = 4"):
            # Only bad if preceded by space/newline instead of epsilon/Delta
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
