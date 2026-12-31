#!/usr/bin/env python3
"""Formal Two-Way ANOVA (F, df, p, eta^2) and multiplicity-adjusted planned contrasts (T8 / Must-Fix #5)."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
LIVE_BASE = ROOT / "results/live_trace_phase"
OUT_DIR = LIVE_BASE / "expansion_r4/analysis"


def holm_bonferroni(pvals: list[float]) -> list[float]:
    m = len(pvals)
    order = np.argsort(pvals)
    adj = np.empty(m, dtype=float)
    running_max = 0.0
    for rank, idx in enumerate(order):
        val = (m - rank) * pvals[idx]
        running_max = max(running_max, val)
        adj[idx] = min(1.0, running_max)
    return [float(x) for x in adj]


def benjamini_hochberg(pvals: list[float]) -> list[float]:
    m = len(pvals)
    order = np.argsort(pvals)
    adj = np.empty(m, dtype=float)
    running_min = 1.0
    for rank in range(m - 1, -1, -1):
        idx = order[rank]
        val = (m / (rank + 1)) * pvals[idx]
        running_min = min(running_min, val)
        adj[idx] = min(1.0, running_min)
    return [float(x) for x in adj]


def perm_test_two_sided(a: np.ndarray, b: np.ndarray, n_perm: int = 10000, seed: int = 0) -> float:
    import itertools
    import math
    obs = abs(float(a.mean() - b.mean()))
    pooled = np.concatenate([a, b])
    n_tot = len(pooled)
    na = len(a)
    n_combs = math.comb(n_tot, na)
    if n_combs <= 50000:
        tot_sum = float(pooled.sum())
        nb = n_tot - na
        ge = 0
        for idx in itertools.combinations(range(n_tot), na):
            sa = float(pooled[list(idx)].sum())
            sb = tot_sum - sa
            diff = abs(sa / na - sb / nb)
            if diff >= obs - 1e-12:
                ge += 1
        return float(ge / n_combs)
    rng = np.random.default_rng(seed)
    ge = 0
    for _ in range(n_perm):
        perm = rng.permutation(pooled)
        diff = abs(float(perm[:na].mean() - perm[na:].mean()))
        if diff >= obs - 1e-12:
            ge += 1
    return float((ge + 1) / (n_perm + 1))


def two_way_anova_ols(df: pd.DataFrame, factor_a: str, factor_b: str, metric: str) -> dict:
    """Type-I/OLS balanced-cell-aware two-way ANOVA with exact F, df, p, eta^2."""
    sub = df[[factor_a, factor_b, metric]].dropna().copy()
    levels_a = sorted(sub[factor_a].unique())
    levels_b = sorted(sub[factor_b].unique())
    n_total = len(sub)
    df_a = len(levels_a) - 1
    df_b = len(levels_b) - 1
    df_ab = df_a * df_b
    df_err = n_total - len(levels_a) * len(levels_b)

    # Build design matrix with sum-to-zero coding (orthogonal Type-III equivalent for main effects + interaction)
    y = sub[metric].to_numpy(dtype=float)
    grand = y.mean()
    ss_tot = float(((y - grand) ** 2).sum())

    # Fit full model y ~ A + B + A:B via least squares
    def encode(vals, levels):
        cols = []
        ref = levels[-1]
        for lv in levels[:-1]:
            cols.append(np.where(vals == lv, 1.0, np.where(vals == ref, -1.0, 0.0)))
        return np.column_stack(cols) if cols else np.empty((len(vals), 0))

    Xa = encode(sub[factor_a].to_numpy(), levels_a)
    Xb = encode(sub[factor_b].to_numpy(), levels_b)
    Xab = np.column_stack([Xa[:, i] * Xb[:, j] for i in range(Xa.shape[1]) for j in range(Xb.shape[1])])
    X_full = np.column_stack([np.ones(n_total), Xa, Xb, Xab])

    def rss(X):
        beta, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
        resid = y - X @ beta
        return float((resid ** 2).sum())

    rss_full = rss(X_full)
    ms_err = rss_full / df_err if df_err > 0 else np.nan

    # Type-III SS: drop each block from full model
    X_no_a = np.column_stack([np.ones(n_total), Xb, Xab])
    X_no_b = np.column_stack([np.ones(n_total), Xa, Xab])
    X_no_ab = np.column_stack([np.ones(n_total), Xa, Xb])

    ss_a = max(0.0, rss(X_no_a) - rss_full)
    ss_b = max(0.0, rss(X_no_b) - rss_full)
    ss_ab = max(0.0, rss(X_no_ab) - rss_full)

    def f_stat(ss, df1):
        if df1 <= 0 or df_err <= 0 or ms_err <= 0:
            return None, None
        f = (ss / df1) / ms_err
        p = float(stats.f.sf(f, df1, df_err))
        return float(f), p

    fa, pa = f_stat(ss_a, df_a)
    fb, pb = f_stat(ss_b, df_b)
    fab, pab = f_stat(ss_ab, df_ab)

    return {
        "n_total": int(n_total),
        "df_resid": int(df_err),
        "ss_total": ss_tot,
        "ss_resid": rss_full,
        factor_a: {"df": df_a, "ss": ss_a, "eta2": ss_a / ss_tot if ss_tot else 0.0, "F": fa, "p": pa},
        factor_b: {"df": df_b, "ss": ss_b, "eta2": ss_b / ss_tot if ss_tot else 0.0, "F": fb, "p": pb},
        "interaction": {"df": df_ab, "ss": ss_ab, "eta2": ss_ab / ss_tot if ss_tot else 0.0, "F": fab, "p": pab},
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    r4_all = pd.read_csv(OUT_DIR / "r4_all_runs.csv")

    # 1. Two-Way NASA Host x Policy ANOVA (4-vCPU n=5 vs 8-vCPU n=2..3)
    nasa_4 = r4_all[(r4_all["dataset"] == "nasa") & (r4_all["arm"].isin(["strawman_hpa", "calibrated_hpa", "holtwinters"]))].copy()
    nasa_4["host"] = "4-vCPU VM"
    nasa_8_raw = pd.read_csv(LIVE_BASE / "nasa_three_repeat/per_repeat.csv")
    nasa_8_raw = nasa_8_raw[(nasa_8_raw["decision"] == "ACCEPT") & (nasa_8_raw["arm"].isin(["strawman_hpa", "calibrated_hpa", "holtwinters"]))].copy()
    nasa_8 = pd.DataFrame({
        "host": "8-vCPU host",
        "arm": nasa_8_raw["arm"],
        "ready_pod_s": nasa_8_raw["pod_seconds"].astype(float),
        "error_pct": 100.0 * nasa_8_raw["error_rate"].astype(float),
        "rei_ready": (1.0 - nasa_8_raw["error_rate"].astype(float)) / nasa_8_raw["mean_ready"].astype(float),
    })
    nasa_both = pd.concat([nasa_4[["host", "arm", "ready_pod_s", "error_pct", "rei_ready"]], nasa_8], ignore_index=True)

    anova_results = {}
    for metric in ("ready_pod_s", "error_pct", "rei_ready"):
        anova_results[f"nasa_{metric}"] = two_way_anova_ols(nasa_both, "host", "arm", metric)

    (OUT_DIR / "r4_anova_ftests.json").write_text(json.dumps(anova_results, indent=2) + "\n")

    # 2. Planned Contrasts with Holm-Bonferroni and Benjamini-Hochberg adjustments
    contrasts_spec = [
        # (family, label, mask_a, mask_b, metric)
        ("seasonal_300s", "Tuned 70% vs Soft 50% (Ready Pod-s)",
         (r4_all["batch"] == "A_core_qos") & (r4_all["dataset"] == "seasonal_qos_300s") & (r4_all["arm"] == "calibrated_hpa"),
         (r4_all["batch"] == "A_core_qos") & (r4_all["dataset"] == "seasonal_qos_300s") & (r4_all["arm"] == "strawman_hpa"),
         "ready_pod_s"),
        ("seasonal_300s", "Tuned 70% vs Soft 50% (Alloc Pod-s)",
         (r4_all["batch"] == "A_core_qos") & (r4_all["dataset"] == "seasonal_qos_300s") & (r4_all["arm"] == "calibrated_hpa"),
         (r4_all["batch"] == "A_core_qos") & (r4_all["dataset"] == "seasonal_qos_300s") & (r4_all["arm"] == "strawman_hpa"),
         "allocated_pod_s"),
        ("seasonal_300s", "Tuned 70% vs HW Orig 50% (Alloc Pod-s)",
         (r4_all["batch"] == "A_core_qos") & (r4_all["dataset"] == "seasonal_qos_300s") & (r4_all["arm"] == "calibrated_hpa"),
         (r4_all["batch"] == "A_core_qos") & (r4_all["dataset"] == "seasonal_qos_300s") & (r4_all["arm"] == "holtwinters"),
         "allocated_pod_s"),
        ("seasonal_300s", "Tuned 70% vs HW Retuned 70% (Alloc Pod-s)",
         (r4_all["batch"] == "A_core_qos") & (r4_all["dataset"] == "seasonal_qos_300s") & (r4_all["arm"] == "calibrated_hpa"),
         (r4_all["batch"] == "A_core_qos") & (r4_all["dataset"] == "seasonal_qos_300s") & (r4_all["arm"] == "holtwinters_tuned"),
         "allocated_pod_s"),
        ("seasonal_300s", "Tuned 70% vs HW Grid-Tuned 70% (Alloc Pod-s)",
         (r4_all["batch"] == "A_core_qos") & (r4_all["dataset"] == "seasonal_qos_300s") & (r4_all["arm"] == "calibrated_hpa"),
         (r4_all["batch"] == "task2b_hw_gridtuned") & (r4_all["dataset"] == "seasonal_qos_300s") & (r4_all["arm"] == "holtwinters_gridtuned"),
         "allocated_pod_s"),
        ("seasonal_120s", "120s Seasonal: Tuned 70% vs Soft 50% (Alloc Pod-s)",
         (r4_all["batch"] == "task1_120s_w120") & (r4_all["dataset"] == "seasonal_qos_300s") & (r4_all["arm"] == "calibrated_hpa"),
         (r4_all["batch"] == "task1_120s_w120") & (r4_all["dataset"] == "seasonal_qos_300s") & (r4_all["arm"] == "strawman_hpa"),
         "allocated_pod_s"),
        ("seasonal_120s", "120s Seasonal: HW 50% vs Soft 50% (Alloc Pod-s)",
         (r4_all["batch"] == "task1_120s_w120") & (r4_all["dataset"] == "seasonal_qos_300s") & (r4_all["arm"] == "holtwinters"),
         (r4_all["batch"] == "task1_120s_w120") & (r4_all["dataset"] == "seasonal_qos_300s") & (r4_all["arm"] == "strawman_hpa"),
         "allocated_pod_s"),
        ("burst_300s", "Burst: Uncapped 70% vs Capped 70% (Error %)",
         (r4_all["batch"] == "task1_uncapped_hpa") & (r4_all["dataset"] == "burst_qos_300s") & (r4_all["arm"] == "hpa_target70_uncapped_down300"),
         (r4_all["batch"] == "A_core_qos") & (r4_all["dataset"] == "burst_qos_300s") & (r4_all["arm"] == "calibrated_hpa"),
         "error_pct"),
        ("burst_300s", "Burst: Min-5 Floor vs HW Orig (Alloc Pod-s)",
         (r4_all["batch"] == "E_r1_supplement") & (r4_all["dataset"] == "burst_qos_300s") & (r4_all["arm"] == "hpa_tuned_min5"),
         (r4_all["batch"] == "A_core_qos") & (r4_all["dataset"] == "burst_qos_300s") & (r4_all["arm"] == "holtwinters"),
         "allocated_pod_s"),
        ("burst_300s", "Burst: Min-5 Floor vs Linear 70% (Alloc Pod-s)",
         (r4_all["batch"] == "E_r1_supplement") & (r4_all["dataset"] == "burst_qos_300s") & (r4_all["arm"] == "hpa_tuned_min5"),
         (r4_all["dataset"] == "burst_qos_300s") & (r4_all["arm"] == "linear_70"),
         "allocated_pod_s"),
        ("multipattern", "NASA 4-vCPU: Min-5 vs HW Orig (Error %)",
         (r4_all["dataset"] == "nasa") & (r4_all["arm"] == "hpa_tuned_min5"),
         (r4_all["dataset"] == "nasa") & (r4_all["arm"] == "holtwinters"),
         "error_pct"),
        ("multipattern", "Alibaba 4-vCPU: Soft 50% vs HW Orig (Alloc Pod-s)",
         (r4_all["dataset"] == "alibaba") & (r4_all["arm"] == "strawman_hpa"),
         (r4_all["dataset"] == "alibaba") & (r4_all["arm"] == "holtwinters"),
         "allocated_pod_s"),
    ]

    c_rows = []
    for fam, label, ma, mb, metric in contrasts_spec:
        a = r4_all.loc[ma, metric].dropna().to_numpy(dtype=float)
        b = r4_all.loc[mb, metric].dropna().to_numpy(dtype=float)
        if len(a) < 2 or len(b) < 2:
            continue
        t_stat, p_welch = stats.ttest_ind(a, b, equal_var=False)
        p_perm = perm_test_two_sided(a, b, n_perm=10000, seed=0)
        c_rows.append({
            "family": fam,
            "contrast": label,
            "metric": metric,
            "n_a": len(a),
            "n_b": len(b),
            "mean_a": float(a.mean()),
            "mean_b": float(b.mean()),
            "diff_a_minus_b": float(a.mean() - b.mean()),
            "p_welch": float(p_welch) if np.isfinite(p_welch) else 1.0,
            "p_perm": p_perm,
        })

    cdf = pd.DataFrame(c_rows)
    if not cdf.empty:
        cdf["p_holm_perm"] = holm_bonferroni(cdf["p_perm"].tolist())
        cdf["p_bh_perm"] = benjamini_hochberg(cdf["p_perm"].tolist())
        cdf["p_holm_welch"] = holm_bonferroni(cdf["p_welch"].tolist())
        cdf["p_bh_welch"] = benjamini_hochberg(cdf["p_welch"].tolist())
        cdf.to_csv(OUT_DIR / "r4_planned_contrasts.csv", index=False)

    print("ANOVA F-tests:", json.dumps(anova_results, indent=2))
    if not cdf.empty:
        print("\nPlanned Contrasts (Holm & BH):")
        print(cdf[["contrast", "n_a", "n_b", "mean_a", "mean_b", "p_perm", "p_holm_perm", "p_bh_perm"]].to_string(index=False))


if __name__ == "__main__":
    main()
