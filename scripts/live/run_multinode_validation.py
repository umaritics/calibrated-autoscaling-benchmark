#!/usr/bin/env python3
"""Safe sequential 3-node kind cluster validation for S1 (24 runs: seasonal + burst x 4 arms x 3 repeats).
Exports PHPA CRD/RBAC/Deployment + cached containerd images from single-node calibrated-live,
pauses calibrated-live-control-plane, brings up 3-node calibrated-multinode, runs 24 trials,
and guarantees restoration of single-node calibrated-live in a finally block.
"""
from __future__ import annotations

import json
import os
import random
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KUBECTL = str(ROOT / ".tools/kubectl")
KUBECONFIG = str(ROOT / "live-kubeconfig")
BAK_KUBECONFIG = str(ROOT / "live-kubeconfig.singlenode.bak")
OUT_ROOT = ROOT / "results/live_trace_phase/expansion_r4"
LEDGER = OUT_ROOT / "r4_ledger.jsonl"
PAUSE_FILE = ROOT / "PAUSE_EXPANSION"
PY = sys.executable

sys.path.insert(0, str(ROOT / "scripts/live"))
from analyze_runs import analyze


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()


def sh(cmd: list[str], check: bool = True, capture: bool = False) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=ROOT, check=check, capture_output=capture, text=True)


def kctl(args: list[str], check: bool = True) -> str:
    p = sh([KUBECTL, "--kubeconfig", KUBECONFIG, *args], check=check, capture=True)
    return p.stdout


def append_ledger(rec: dict) -> None:
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    with LEDGER.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")


def export_phpa_and_images(stage_dir: Path) -> list[Path]:
    stage_dir.mkdir(parents=True, exist_ok=True)
    # 1. Export PHPA CRD + namespace + RBAC + deployment from calibrated-live
    crd_json = json.loads(kctl(["get", "crd", "predictivehorizontalpodautoscalers.jamiethompson.me", "-o", "json"]))
    for k in ("resourceVersion", "uid", "creationTimestamp", "generation"):
        crd_json.get("metadata", {}).pop(k, None)
    crd_json.pop("status", None)
    (stage_dir / "phpa-crd.json").write_text(json.dumps(crd_json, indent=2))

    # Export clusterroles/bindings matching predictive-horizontal-pod-autoscaler
    rbac_items = []
    for kind in ("clusterrole", "clusterrolebinding"):
        lst = json.loads(kctl(["get", kind, "-o", "json"]))
        for it in lst.get("items", []):
            if "predictive-horizontal-pod-autoscaler" in it.get("metadata", {}).get("name", ""):
                it["kind"] = "ClusterRole" if kind == "clusterrole" else "ClusterRoleBinding"
                it["apiVersion"] = "rbac.authorization.k8s.io/v1"
                for k in ("resourceVersion", "uid", "creationTimestamp", "generation"):
                    it.get("metadata", {}).pop(k, None)
                rbac_items.append(it)
    (stage_dir / "phpa-cluster-rbac.json").write_text(json.dumps({"apiVersion": "v1", "kind": "List", "items": rbac_items}, indent=2))

    # Export phpa-system objects
    ns_items = []
    for kind, apiv in (("serviceaccount", "v1"), ("deployment", "apps/v1"), ("service", "v1")):
        lst = json.loads(kctl(["-n", "phpa-system", "get", kind, "-o", "json"]))
        for it in lst.get("items", []):
            it["kind"] = {"serviceaccount": "ServiceAccount", "deployment": "Deployment", "service": "Service"}[kind]
            it["apiVersion"] = apiv
            for k in ("resourceVersion", "uid", "creationTimestamp", "generation"):
                it.get("metadata", {}).pop(k, None)
            it.pop("status", None)
            ns_items.append(it)
    (stage_dir / "phpa-system-objs.json").write_text(json.dumps({"apiVersion": "v1", "kind": "List", "items": ns_items}, indent=2))

    # 2. Export cached images from calibrated-live-control-plane containerd
    imgs = [
        ("php.tar", "docker.io/library/php:8.2-apache"),
        ("phpa.tar", "docker.io/jthomperoo/predictive-horizontal-pod-autoscaler:v0.13.2"),
        ("ms.tar", "registry.k8s.io/metrics-server/metrics-server:v0.7.1"),
    ]
    tars = []
    for fname, ref in imgs:
        out_tar = stage_dir / fname
        if not out_tar.exists():
            # Fast path: if already present in host Docker daemon, save single-arch linux/amd64 tar
            insp = sh(["docker", "image", "inspect", ref], check=False, capture=True)
            if insp.returncode == 0:
                print(f"[{utcnow()}] Saving cached host docker image {ref} (--platform linux/amd64)...", flush=True)
                sh(["docker", "save", "--platform", "linux/amd64", "-o", str(out_tar), ref])
            else:
                try:
                    print(f"[{utcnow()}] Streaming {ref} from unpacked containerd snapshot...", flush=True)
                    sh([
                        "docker", "exec", "calibrated-live-control-plane", "sh", "-c",
                        f"ctr -n k8s.io images unmount /tmp/snap-mnt >/dev/null 2>&1 || true; "
                        f"rm -rf /tmp/snap-mnt /tmp/ms-rootfs.tar /tmp/ms-mnt && mkdir -p /tmp/snap-mnt && "
                        f"ctr -n k8s.io images mount --platform linux/amd64 {ref} /tmp/snap-mnt >/dev/null",
                    ])
                    import_cmd = ["docker", "import"]
                    if "metrics-server" in ref:
                        import_cmd.extend([
                            "--change", "USER 65534",
                            "--change", "ENV PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin",
                            "--change", "ENV SSL_CERT_FILE=/etc/ssl/certs/ca-certificates.crt",
                            "--change", "WORKDIR /",
                            "--change", 'ENTRYPOINT ["/metrics-server"]',
                        ])
                    import_cmd.extend(["-", ref])
                    p_tar = subprocess.Popen(
                        ["docker", "exec", "calibrated-live-control-plane", "tar", "-C", "/tmp/snap-mnt", "-cf", "-", "."],
                        stdout=subprocess.PIPE,
                    )
                    subprocess.run(import_cmd, stdin=p_tar.stdout, check=True)
                    p_tar.stdout.close()
                    if p_tar.wait() != 0:
                        raise subprocess.CalledProcessError(p_tar.returncode, "tar snapshot")
                    sh(["docker", "exec", "calibrated-live-control-plane", "sh", "-c", "ctr -n k8s.io images unmount /tmp/snap-mnt && rmdir /tmp/snap-mnt"], check=False)
                    sh(["docker", "save", "--platform", "linux/amd64", "-o", str(out_tar), ref])
                except subprocess.CalledProcessError:
                    print(f"[{utcnow()}] snapshot fallback failed; pulling {ref} via host docker...", flush=True)
                    sh(["docker", "pull", "--platform", "linux/amd64", ref])
                    sh(["docker", "save", "--platform", "linux/amd64", "-o", str(out_tar), ref])
        tars.append(out_tar)
    return tars


def main() -> None:
    stage_dir = Path("/tmp/r4_multinode_stage")
    cells = []
    for rep in (1, 2, 3):
        for ds in ("seasonal_qos_300s", "burst_qos_300s"):
            for arm in ("strawman_hpa", "calibrated_hpa", "holtwinters", "hpa_tuned_min5"):
                cells.append(dict(batch="task4b_multinode_3node", dataset=ds, arm=arm, repeat=rep, warmup=120, duration=300))
    random.Random(20261229 + 4).shuffle(cells)

    # Skip entirely if all 24 cells are already COMPLETE
    pending = [
        c for c in cells
        if not (OUT_ROOT / c["batch"] / c["dataset"] / f"repeat{c['repeat']}" / c["arm"] / "COMPLETE").exists()
    ]
    if not pending:
        print(f"[{utcnow()}] All 24 multinode cells already COMPLETE. Skipping cluster swap.", flush=True)
        return

    print(f"[{utcnow()}] Starting 3-node kind cluster validation ({len(pending)}/{len(cells)} cells pending)...", flush=True)
    tars = export_phpa_and_images(stage_dir)
    shutil.copy2(KUBECONFIG, BAK_KUBECONFIG)

    try:
        # Pause single-node cluster cleanly
        sh(["docker", "stop", "calibrated-live-control-plane"])
        # Clean any stale multinode cluster
        sh(["kind", "delete", "cluster", "--name", "calibrated-multinode"], check=False)
        sh([
            "kind", "create", "cluster",
            "--name", "calibrated-multinode",
            "--image", "kindest/node:v1.32.2",
            "--config", str(ROOT / "manifests/live/kind-multinode.yaml"),
            "--kubeconfig", KUBECONFIG,
        ])
        nodes = [
            "calibrated-multinode-control-plane",
            "calibrated-multinode-worker",
            "calibrated-multinode-worker2",
        ]
        for tar in tars:
            for node in nodes:
                with tar.open("rb") as tf:
                    subprocess.run(
                        [
                            "docker", "exec", "--privileged", "-i", node,
                            "ctr", "--namespace=k8s.io", "images", "import",
                            "--platform=linux/amd64", "--digests", "--snapshotter=overlayfs", "-",
                        ],
                        stdin=tf,
                        cwd=ROOT,
                        check=True,
                    )

        kctl(["create", "namespace", "phpa-system"], check=False)
        kctl(["create", "namespace", "trace-benchmark"], check=False)
        kctl(["apply", "-f", str(ROOT / "manifests/metrics-server.yaml")])
        kctl(["apply", "-f", str(stage_dir / "phpa-crd.json")])
        kctl(["apply", "-f", str(stage_dir / "phpa-cluster-rbac.json")])
        kctl(["apply", "-f", str(stage_dir / "phpa-system-objs.json")])

        kctl(["wait", "--for=condition=Ready", "nodes", "--all", "--timeout=180s"])
        kctl(["-n", "kube-system", "rollout", "status", "deploy/metrics-server", "--timeout=180s"])
        kctl(["-n", "phpa-system", "rollout", "status", "deploy/predictive-horizontal-pod-autoscaler", "--timeout=180s"])

        # Wait until metrics-server serves node metrics
        for _ in range(24):
            p = sh([KUBECTL, "--kubeconfig", KUBECONFIG, "top", "nodes"], check=False, capture=True)
            if p.returncode == 0:
                break
            time.sleep(5)

        for item in cells:
            if PAUSE_FILE.exists():
                print(f"[{utcnow()}] PAUSE_EXPANSION detected during multinode suite.", flush=True)
                break
            cat = f"expansion_r4/{item['batch']}"
            path = OUT_ROOT / item["batch"] / item["dataset"] / f"repeat{item['repeat']}" / item["arm"]
            if (path / "COMPLETE").exists():
                continue
            for attempt in (1, 2):
                if path.exists():
                    bad = path.with_name(path.name + f"_incomplete_{int(time.time())}")
                    path.rename(bad)
                started = time.time()
                cmd = [
                    PY, str(ROOT / "scripts/live/run_trace.py"),
                    "--dataset", item["dataset"],
                    "--arm", item["arm"],
                    "--repeat", str(item["repeat"]),
                    "--warmup", str(item["warmup"]),
                    "--duration", str(item["duration"]),
                    "--category", cat,
                    "--manifest", "manifests/sample-app-multinode.yaml",
                ]
                print(f"[{utcnow()}] START (3-node attempt {attempt}) {item['dataset']} | {item['arm']} | repeat={item['repeat']}", flush=True)
                proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=item["warmup"] + item["duration"] + 360)
                elapsed = round(time.time() - started, 2)
                comp = (path / "COMPLETE").exists()
                summary = analyze(path) if comp else None
                dec = summary.get("decision") if summary else None
                failed = [k for k, v in summary.get("checks", {}).items() if not v] if summary else []
                append_ledger({
                    "timestamp_utc": utcnow(), "attempt": attempt, "elapsed_seconds": elapsed,
                    "returncode": proc.returncode, "complete": comp, "decision": dec,
                    "failed_checks": failed, **item,
                })
                print(f"[{utcnow()}] END (3-node) rc={proc.returncode} decision={dec} failed={failed} elapsed={elapsed}s", flush=True)
                if dec == "INCONCLUSIVE" and attempt == 1 and all(k in {"metrics_coverage_above_90pct", "sample_gap_below_15s"} for k in failed):
                    path.rename(path.with_name(path.name + f"_inconclusive_{int(time.time())}"))
                    time.sleep(10)
                    continue
                break
    finally:
        print(f"[{utcnow()}] Restoring single-node calibrated-live cluster...", flush=True)
        sh(["kind", "delete", "cluster", "--name", "calibrated-multinode"], check=False)
        if Path(BAK_KUBECONFIG).exists():
            shutil.move(BAK_KUBECONFIG, KUBECONFIG)
        sh(["docker", "start", "calibrated-live-control-plane"], check=False)
        time.sleep(20)
        sh([KUBECTL, "--kubeconfig", KUBECONFIG, "wait", "--for=condition=Ready", "nodes", "--all", "--timeout=120s"], check=False)
        shutil.rmtree(stage_dir, ignore_errors=True)
        print(f"[{utcnow()}] Single-node calibrated-live restored.", flush=True)

    if not PAUSE_FILE.exists():
        # Summarize pod node spread across 3-node runs
        spread_rows = []
        mn_root = OUT_ROOT / "task4b_multinode_3node"
        for comp in sorted(mn_root.rglob("COMPLETE")) if mn_root.exists() else []:
            fo = comp.parent / "final_objects.json"
            if not fo.exists():
                continue
            objs = json.loads(fo.read_text()).get("items", [])
            nodes = {}
            for o in objs:
                if o.get("kind") == "Pod" and o.get("metadata", {}).get("labels", {}).get("run") == "php-apache":
                    nd = o.get("spec", {}).get("nodeName") or "unscheduled"
                    nodes[nd] = nodes.get(nd, 0) + 1
            spread_rows.append({"run": str(comp.parent.relative_to(OUT_ROOT)), "pods_by_node": nodes, "distinct_nodes": len(nodes)})
        an_dir = OUT_ROOT / "analysis"
        an_dir.mkdir(parents=True, exist_ok=True)
        (an_dir / "r4_multinode_pod_spread.json").write_text(json.dumps(spread_rows, indent=2) + "\n")

        print(f"[{utcnow()}] Running autonomous post-completion R4 analysis pipeline...", flush=True)
        for script in (
            "scripts/live/analyze_expansion_r4.py",
            "scripts/live/r4_heldout_sizing.py",
            "scripts/live/r4_breakeven_reconcile.py",
            "scripts/live/r4_statistical_inference.py",
            "scripts/live/r4_compression_audit.py",
        ):
            subprocess.run([PY, str(ROOT / script)], cwd=ROOT, check=True)
        (OUT_ROOT / "R4_ALL_COMPLETE").write_text(f"Completed at {utcnow()}\n", encoding="utf-8")
        print(f"[{utcnow()}] ALL R4 BATCHES & ANALYSES COMPLETE.", flush=True)


if __name__ == "__main__":
    main()
