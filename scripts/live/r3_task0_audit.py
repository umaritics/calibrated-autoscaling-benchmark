#!/usr/bin/env python3
"""Task 0 (R3):
0A. Recompute ready, allocated (status.replicas), and desired (spec.replicas) pod-seconds across all 515 ACCEPT runs.
0B. Capture complete VM hardware provenance & pinned Docker image digests.
0C. Build Zenodo raw-log tarball outside git + lightweight SHA-256 manifest inside analysis/.
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
import subprocess
import tarfile
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
LIVE_BASE = ROOT / "results/live_trace_phase"
OUT_DIR = LIVE_BASE / "expansion_r3/analysis"
ZENODO_DIR = Path.home() / "zenodo_release_bundle"
KUBECTL = [str(ROOT / ".tools/kubectl"), "--kubeconfig", str(ROOT / "live-kubeconfig")]


def bootstrap_ci(values, n_boot: int = 5000, alpha: float = 0.05, seed: int = 0):
    arr = np.asarray(values, dtype=float)
    arr = arr[np.isfinite(arr)]
    if len(arr) == 0:
        return None, None, None
    if len(arr) == 1:
        v = float(arr[0])
        return v, v, v
    rng = np.random.default_rng(seed)
    means = np.empty(n_boot, dtype=float)
    for i in range(n_boot):
        means[i] = rng.choice(arr, size=len(arr), replace=True).mean()
    lo, hi = np.quantile(means, [alpha / 2.0, 1.0 - alpha / 2.0])
    return float(arr.mean()), float(lo), float(hi)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_pod_integrals(metrics_path: Path, warmup: float, duration: float) -> tuple[float | None, float | None, float | None]:
    elapsed, ready, alloc, desired = [], [], [], []
    with metrics_path.open("r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            items = rec.get("objects", {}).get("items", [])
            dep = next((x for x in items if x.get("kind") == "Deployment"), None)
            if dep is None:
                continue
            t = rec.get("elapsed_seconds")
            if t is None:
                continue
            elapsed.append(float(t))
            ready.append(float(dep.get("status", {}).get("readyReplicas") or 0))
            alloc.append(float(dep.get("status", {}).get("replicas") or 0))
            desired.append(float(dep.get("spec", {}).get("replicas") or 0))

    if not elapsed:
        return None, None, None
    order = np.argsort(elapsed)
    el = np.asarray(elapsed)[order]
    rd = np.asarray(ready)[order]
    al = np.asarray(alloc)[order]
    ds = np.asarray(desired)[order]

    start, end = float(warmup), float(warmup) + float(duration)
    if el[0] > start or el[-1] < end:
        return None, None, None
    win_el = el[(el >= start) & (el <= end)]
    pts = np.unique(np.r_[start, win_el, end])
    rd_s = float(np.trapezoid(np.interp(pts, el, rd), pts))
    al_s = float(np.trapezoid(np.interp(pts, el, al), pts))
    ds_s = float(np.trapezoid(np.interp(pts, el, ds), pts))
    return rd_s, al_s, ds_s


def task_0a() -> None:
    rows = []
    for campaign in ("revision_campaign", "expansion_v2", "expansion_r2"):
        croot = LIVE_BASE / campaign
        if not croot.exists():
            continue
        for comp in sorted(croot.rglob("COMPLETE")):
            run_dir = comp.parent
            rel_parts = run_dir.relative_to(croot).parts
            if "smoke" in rel_parts:
                continue
            sum_path = run_dir / "summary.json"
            met_path = run_dir / "metrics.jsonl"
            if not sum_path.exists() or not met_path.exists():
                continue
            s = json.loads(sum_path.read_text())
            if s.get("decision") != "ACCEPT":
                continue
            dur = float(s.get("intended_replay_duration_s") or 0)
            if dur < 300:
                continue
            # get warmup from metadata.json
            meta_path = run_dir / "metadata.json"
            warmup = float(json.loads(meta_path.read_text()).get("warmup", 120)) if meta_path.exists() else 120.0
            rd_s, al_s, ds_s = parse_pod_integrals(met_path, warmup, dur)
            err_rate = float(s.get("error_rate") or 0.0)
            mean_rd = (rd_s / dur) if (rd_s is not None and dur > 0) else None
            mean_al = (al_s / dur) if (al_s is not None and dur > 0) else None
            rei_rd = ((1.0 - err_rate) / mean_rd) if (mean_rd and mean_rd > 0) else None
            rei_al = ((1.0 - err_rate) / mean_al) if (mean_al and mean_al > 0) else None

            batch = rel_parts[0] if len(rel_parts) >= 1 else ""
            if batch in ("batch6_coldstart", "batch3_var_coldstart") and len(rel_parts) >= 2:
                batch = f"{batch}/{rel_parts[1]}"

            rows.append({
                "campaign": campaign,
                "batch": batch,
                "path": str(run_dir.relative_to(LIVE_BASE)),
                "dataset": s.get("dataset"),
                "arm": s.get("arm"),
                "repeat": s.get("repeat"),
                "duration_s": dur,
                "error_pct": 100.0 * err_rate,
                "ready_pod_s": rd_s,
                "summary_pod_s": s.get("pod_seconds"),
                "allocated_pod_s": al_s,
                "desired_pod_s": ds_s,
                "unready_overhead_pod_s": (al_s - rd_s) if (al_s is not None and rd_s is not None) else None,
                "rei_ready": rei_rd,
                "rei_alloc": rei_al,
            })

    df = pd.DataFrame(rows)
    df.to_csv(OUT_DIR / "allocated_pod_seconds_all_515.csv", index=False)
    print(f"[0A] Wrote {len(df)} runs to allocated_pod_seconds_all_515.csv")

    sum_rows = []
    for (campaign, batch, dataset, arm), g in df.groupby(["campaign", "batch", "dataset", "arm"], sort=True):
        rec = {"campaign": campaign, "batch": batch, "dataset": dataset, "arm": arm, "n": int(len(g))}
        for col in ("error_pct", "ready_pod_s", "allocated_pod_s", "desired_pod_s", "unready_overhead_pod_s", "rei_ready", "rei_alloc"):
            m, lo, hi = bootstrap_ci(g[col].dropna().to_numpy())
            rec[f"{col}_mean"] = m
            rec[f"{col}_ci_lo"] = lo
            rec[f"{col}_ci_hi"] = hi
        sum_rows.append(rec)
    sdf = pd.DataFrame(sum_rows)
    sdf.to_csv(OUT_DIR / "allocated_pod_seconds_summary_ci.csv", index=False)
    print(f"[0A] Wrote {len(sdf)} group summaries to allocated_pod_seconds_summary_ci.csv")

    # Print cold-start seasonal/burst comparison
    cs = sdf[sdf["batch"].str.contains("coldstart|A_core_qos|E_r1_supplement|F_r1_overnight") & sdf["dataset"].isin(["seasonal_qos_300s", "burst_qos_300s"])]
    cols = ["batch", "dataset", "arm", "n", "ready_pod_s_mean", "allocated_pod_s_mean", "unready_overhead_pod_s_mean", "rei_ready_mean", "rei_alloc_mean"]
    print("\n[0A] Cold-Start Ready vs Allocated Pod-Seconds:")
    print(cs[cols].to_string(index=False))


def run_cmd(cmd: list[str]) -> str:
    p = subprocess.run(cmd, capture_output=True, text=True)
    return p.stdout.strip() if p.returncode == 0 else f"ERR: {p.stderr.strip()}"


def task_0b() -> None:
    nodes_raw = run_cmd(KUBECTL + ["get", "nodes", "-o", "json"])
    try:
        nodes_json = json.loads(nodes_raw)
        node_caps = [
            {
                "name": it["metadata"]["name"],
                "kubeletVersion": it["status"]["nodeInfo"]["kubeletVersion"],
                "containerRuntimeVersion": it["status"]["nodeInfo"]["containerRuntimeVersion"],
                "capacity": it["status"]["capacity"],
                "allocatable": it["status"]["allocatable"],
            }
            for it in nodes_json.get("items", [])
        ]
    except Exception:
        node_caps = nodes_raw

    meminfo = {}
    for line in Path("/proc/meminfo").read_text().splitlines():
        if line.startswith(("MemTotal:", "SwapTotal:")):
            k, v = line.split(":", 1)
            meminfo[k] = v.strip()

    prov = {
        "nproc": os.cpu_count(),
        "uname": run_cmd(["uname", "-a"]),
        "lscpu": run_cmd(["lscpu"]),
        "meminfo": meminfo,
        "kind_version": run_cmd([str(ROOT / ".tools/kind"), "version"]) if (ROOT / ".tools/kind").exists() else run_cmd(["kind", "version"]),
        "kubernetes_nodes": node_caps,
        "docker_images_digests": run_cmd(["docker", "images", "--digests", "--format", "{{.Repository}}:{{.Tag}}\t{{.Digest}}"]).splitlines(),
    }
    (OUT_DIR / "vm_hardware_provenance.json").write_text(json.dumps(prov, indent=2))
    print("[0B] Wrote vm_hardware_provenance.json")


def task_0c() -> None:
    ZENODO_DIR.mkdir(parents=True, exist_ok=True)
    tar_path = ZENODO_DIR / "calibrated_autoscaling_raw_logs_515.tar.gz"
    manifest_rows = []
    target_files = ("requests.csv", "metrics.jsonl", "summary.json", "metadata.json")

    with tarfile.open(tar_path, "w:gz") as tar:
        for campaign in ("revision_campaign", "expansion_v2", "expansion_r2"):
            croot = LIVE_BASE / campaign
            if not croot.exists():
                continue
            for run_dir in sorted({p.parent for p in croot.rglob("summary.json")}):
                if "smoke" in run_dir.relative_to(croot).parts:
                    continue
                for fname in target_files:
                    fp = run_dir / fname
                    if fp.exists():
                        rel = fp.relative_to(ROOT)
                        tar.add(fp, arcname=str(rel))
                        manifest_rows.append({
                            "campaign": campaign,
                            "file": str(rel),
                            "bytes": fp.stat().st_size,
                            "sha256": sha256_file(fp),
                        })

    tar_sha = sha256_file(tar_path)
    tar_size_mb = tar_path.stat().st_size / (1024 * 1024)
    # Add summary header row
    manifest_path = OUT_DIR / "raw_archive_sha256_manifest.csv"
    with manifest_path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["campaign", "file", "bytes", "sha256"])
        w.writeheader()
        w.writerow({"campaign": "ARCHIVE_BUNDLE", "file": tar_path.name, "bytes": tar_path.stat().st_size, "sha256": tar_sha})
        w.writerows(manifest_rows)

    print(f"[0C] Created {tar_path} ({tar_size_mb:.2f} MiB, {len(manifest_rows)} files, sha256={tar_sha[:16]}...)")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    task_0a()
    task_0b()
    task_0c()


if __name__ == "__main__":
    main()
