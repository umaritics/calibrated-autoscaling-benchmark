#!/usr/bin/env python3
"""Generate frozen 600s (60 bins x 10s) burst-frequency schedules for R2 break-even validation."""
from __future__ import annotations

import csv
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
LIVE_DIR = ROOT / "data/live_traces"


def write_schedule(name: str, bins: np.ndarray) -> None:
    path = LIVE_DIR / name
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["replay_second", "source_time", "source_value", "target_rps"])
        for idx, rps in enumerate(bins):
            w.writerow([idx * 10, f"bin_{idx}", round(float(rps), 4), round(float(rps), 6)])
    print(f"Wrote {path.name}: {len(bins)} bins (10s each), min={bins.min()}, max={bins.max()}")


def main() -> None:
    # 1x burst in 600s (bins 24..29 @ 80 RPS, 60s burst) -> inter-arrival = 600s
    b1 = np.full(60, 10.0)
    b1[24:30] = 80.0
    write_schedule("burst_freq_1x_600s.csv", b1)

    # 2x bursts in 600s (bins 12..17 and 42..47 @ 80 RPS) -> inter-arrival = 300s
    b2 = np.full(60, 10.0)
    b2[12:18] = 80.0
    b2[42:48] = 80.0
    write_schedule("burst_freq_2x_600s.csv", b2)

    # 3x bursts in 600s (bins 6..11, 26..31, 46..51 @ 80 RPS) -> inter-arrival = 200s
    b3 = np.full(60, 10.0)
    b3[6:12] = 80.0
    b3[26:32] = 80.0
    b3[46:52] = 80.0
    write_schedule("burst_freq_3x_600s.csv", b3)


if __name__ == "__main__":
    main()
