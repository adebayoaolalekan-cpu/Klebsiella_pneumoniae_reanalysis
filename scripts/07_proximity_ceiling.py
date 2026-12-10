#!/usr/bin/env python3
"""What any marker-proximity rule can reach on closed reference genomes.

Measures, for every plasmid-borne target gene in the 30-genome panel, the
distance to the nearest PlasmidFinder replicon marker on its own replicon, going
around the circle. That bounds what rules R2 (within 1 kb) and R3 (within 10 kb)
could achieve with no assembly error at all.

Carries the published values as assertions and exits non-zero if any stops
reproducing. Standard library only, no network.

Run:  python3 scripts/07_proximity_ceiling.py
"""

import collections
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, os.pardir, "data")

PUBLISHED = {
    "occurrences": 53,
    "with_marker": 51,
    "no_marker": 2,
    "min": 1603,
    "q1": 6686,
    "median": 18263,
    "q3": 39134,
    "max": 129623,
    "R2_1kb": 0,
    "R3_10kb": 14,
    "within_20kb": 27,
    "within_50kb": 40,
}


def circular_gap(a1, a2, b1, b2, length):
    """Shortest distance between two intervals on a circle; 0 if they overlap."""
    if a1 <= b2 and b1 <= a2:
        return 0
    forward = (b1 - a2) % length
    backward = (a1 - b2) % length
    return max(0, min(forward, backward))


def main():
    with open(os.path.join(DATA, "panel_replicons.csv")) as handle:
        rep_len = {(r["genome"], r["replicon"]): int(r["length"])
                   for r in csv.DictReader(handle)}

    markers = collections.defaultdict(list)
    with open(os.path.join(DATA, "panel_replicon_markers.csv")) as handle:
        for r in csv.DictReader(handle):
            markers[(r["genome"], r["replicon"])].append(
                (int(r["start"]), int(r["end"]), r["marker"]))

    with open(os.path.join(DATA, "benchmark_truth.csv")) as handle:
        truth = [r for r in csv.DictReader(handle)
                 if r["is_target"] == "yes" and r["replicon_kind"] == "plasmid"]

    distances, no_marker = [], 0
    for r in truth:
        key = (r["genome"], r["replicon_accession"])
        ms = markers.get(key, [])
        if not ms:
            no_marker += 1
            continue
        length = rep_len[key]
        gs, ge = int(r["start"]), int(r["end"])
        distances.append(min(circular_gap(gs, ge, m[0], m[1], length) for m in ms))

    distances.sort()
    n = len(truth)
    got = {
        "occurrences": n,
        "with_marker": len(distances),
        "no_marker": no_marker,
        "min": distances[0],
        "q1": distances[len(distances) // 4],
        "median": distances[len(distances) // 2],
        "q3": distances[3 * len(distances) // 4],
        "max": distances[-1],
        "R2_1kb": sum(1 for d in distances if d <= 1_000),
        "R3_10kb": sum(1 for d in distances if d <= 10_000),
        "within_20kb": sum(1 for d in distances if d <= 20_000),
        "within_50kb": sum(1 for d in distances if d <= 50_000),
    }

    print("plasmid-borne target occurrences : %d" % got["occurrences"])
    print("  on a plasmid with a marker     : %d" % got["with_marker"])
    print("  on a plasmid with no marker    : %d" % got["no_marker"])
    print()
    print("gene to nearest replicon marker, around the circle (bp)")
    print("  min %s   q1 %s   median %s   q3 %s   max %s"
          % tuple("{:,}".format(got[k]) for k in ("min", "q1", "median", "q3", "max")))
    print()
    print("ceiling on perfect closed references")
    for key, label in (("R2_1kb", "R2, within 1 kb"), ("R3_10kb", "R3, within 10 kb"),
                       ("within_20kb", "within 20 kb"), ("within_50kb", "within 50 kb")):
        print("  %-18s %3d of %d (%3.0f%%)"
              % (label, got[key], n, got[key] / n * 100))

    failures = ["%s: got %r, published %r" % (k, got[k], v)
                for k, v in PUBLISHED.items() if got[k] != v]
    print()
    if failures:
        for line in failures:
            print("MISMATCH  " + line)
        sys.exit("%d published value(s) did not reproduce" % len(failures))
    print("All published values reproduce.")


if __name__ == "__main__":
    main()
