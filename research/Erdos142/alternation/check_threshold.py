"""Exhaustive finite test of note #184906; not a formal proof."""

from pathlib import Path
import csv
import json

import numpy as np


def check(max_p=151, max_k=12):
    rows = []
    failures = []
    total_progressions = 0
    total_distinct_mixed = 0
    for p in range(13, max_p + 1, 2):
        # Every nonzero residue step and every starting residue.
        d = np.arange(1, p, dtype=np.int64)[:, None, None]
        a = np.arange(p, dtype=np.int64)[None, :, None]
        seq = (a + d * np.arange(max_k, dtype=np.int64)[None, None, :]) % p
        for k in range(4, min(max_k, p // 3) + 1):
            points = seq[:, :, :k]
            delta = np.diff(points, axis=2)
            mixed = np.any(delta > 0, axis=2) & np.any(delta < 0, axis=2)
            ordered = np.sort(points, axis=2)
            distinct = np.all(np.diff(ordered, axis=2) > 0, axis=2)
            diameters = np.ptp(points, axis=2)
            min_all = int(diameters[mixed].min())
            valid = mixed & distinct
            min_distinct = int(diameters[valid].min())
            expected = p // 2 + (k - 1) // 2
            idx = np.argwhere(valid & (diameters == min_distinct))[0]
            first_d, first_a = int(idx[0]) + 1, int(idx[1])

            # Explicit sharp example: the parity of k determines the translation.
            sharp_d = (p + 1) // 2
            sharp_a = 0 if k % 2 else sharp_d
            sharp_points = [(sharp_a + i * sharp_d) % p for i in range(k)]
            sharp_diffs = np.diff(sharp_points)
            sharp_mixed = bool(np.any(sharp_diffs > 0) and np.any(sharp_diffs < 0))
            sharp_diameter = max(sharp_points) - min(sharp_points)
            sorted_sharp = sorted(sharp_points)
            gaps = {sorted_sharp[i + 1] - sorted_sharp[i] for i in range(k - 1)}
            sharp_free = len(set(sharp_points)) == k and len(gaps) > 1
            ok = (min_all == min_distinct == expected == sharp_diameter
                  and sharp_mixed and sharp_free)
            row = dict(p=p, k=k, expected=expected, min_mixed=min_all,
                       min_distinct_mixed=min_distinct, first_a=first_a,
                       first_d=first_d, sharp_a=sharp_a, sharp_d=sharp_d,
                       sharp_diameter=sharp_diameter,
                       sharp_integer_k_AP_free=sharp_free, passed=ok)
            rows.append(row)
            if not ok:
                failures.append(dict(row, sharp_points=sharp_points))
            total_progressions += p * (p - 1)
            total_distinct_mixed += int(valid.sum())

    summary = dict(
        claim_note=184906,
        scope="All odd integers p <= 151 and 4 <= k <= 12 with p >= 3*k",
        parameter_pairs=len(rows),
        ordered_progressions_checked=total_progressions,
        distinct_mixed_progressions=total_distinct_mixed,
        failures=failures,
        status="EMPIRICAL ONLY; finite exhaustive enumeration is not a Lean proof",
    )
    target = Path(__file__).resolve().parent
    (target / "threshold-summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    with (target / "threshold-results.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    return summary


if __name__ == "__main__":
    print(json.dumps(check(), indent=2))
