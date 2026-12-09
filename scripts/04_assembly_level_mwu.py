#!/usr/bin/env python3
"""Does assembly level track fragmentation in PRJNA952997?

Reproduces every statistic reported in data/ASSEMBLY_LEVEL_TEST.md and in
Amendment 1 of the protocol, from data/medugu_all52_assembly_stats.csv.

Mann-Whitney U, two-sided, normal approximation with tie and continuity
correction, comparing scaffold-level against contig-level assemblies. The
reported U is min(U_scaffold, U_contig), so z is negative by construction and
carries no directional information; read direction from the two medians.

Run:  python3 scripts/04_assembly_level_mwu.py
No third-party dependencies.
"""

import csv
import math
import os
import sys
from collections import Counter
from statistics import median

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                    os.pardir, "data", "medugu_all52_assembly_stats.csv")

MEASURES = ("contig_n50", "number_of_contigs")

# Values as published in data/ASSEMBLY_LEVEL_TEST.md, checked on every run.
PUBLISHED = {
    ("All 52", "contig_n50"):                 (174796, 230936, 190.0, -1.075, 0.282),
    ("All 52", "number_of_contigs"):          (261, 176.5, 116.5, -2.672, 0.0075),
    ("16 K. pneumoniae", "contig_n50"):       (235423, 267657, 25.0, -0.227, 0.821),
    ("16 K. pneumoniae", "number_of_contigs"): (226, 180, 13.0, -1.587, 0.113),
}
PUBLISHED_GAP = {"n": 40, "median": 154, "max": 3088}


def rank(values):
    """Midranks, plus the tie-group sizes needed for the variance correction."""
    order = sorted(range(len(values)), key=lambda i: values[i])
    out = [0.0] * len(values)
    groups = []
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        mid = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            out[order[k]] = mid
        groups.append(j - i + 1)
        i = j + 1
    return out, groups


def mann_whitney(a, b):
    n1, n2 = len(a), len(b)
    if n1 == 0 or n2 == 0:
        raise ValueError("both groups must be non-empty")
    r, groups = rank(list(a) + list(b))
    u1 = sum(r[:n1]) - n1 * (n1 + 1) / 2.0
    u2 = n1 * n2 - u1
    u = min(u1, u2)
    n = n1 + n2
    tie = sum(t ** 3 - t for t in groups)
    sigma = math.sqrt((n1 * n2 / 12.0) * ((n + 1) - tie / float(n * (n - 1))))
    z = (u - n1 * n2 / 2.0 + 0.5) / sigma
    p = math.erfc(abs(z) / math.sqrt(2))
    return u, z, p


def holm(pairs):
    """Holm step-down, returning (key, raw p, adjusted p) in test order."""
    ordered = sorted(pairs, key=lambda kv: kv[1])
    m = len(ordered)
    adjusted = {}
    running = 0.0
    for i, (key, p) in enumerate(ordered):
        running = max(running, min(1.0, (m - i) * p))
        adjusted[key] = running
    return [(k, p, adjusted[k]) for k, p in pairs]


def main():
    with open(DATA) as handle:
        rows = list(csv.DictReader(handle))
    for row in rows:
        for field in ("number_of_contigs", "contig_n50",
                      "total_sequence_length", "total_ungapped_length"):
            row[field] = int(row[field])

    if len(rows) != 52:
        sys.exit("expected 52 assemblies, found %d" % len(rows))

    print("Genomes: %d   levels: %s" % (
        len(rows), dict(Counter(r["assembly_level"] for r in rows))))
    techs = set(r["sequencing_tech"] for r in rows)
    print("Sequencing technology: %s" % ", ".join(sorted(techs)))
    print()

    subsets = [
        ("All 52", rows),
        ("16 K. pneumoniae",
         [r for r in rows if r["organism"] == "Klebsiella pneumoniae"]),
    ]

    header = "%-18s %-18s %7s %6s %12s %12s %8s %8s %9s"
    print(header % ("Set", "Measure", "n_scaf", "n_ctg",
                    "med_scaf", "med_ctg", "U", "z", "p"))

    failures = []
    collected = []
    for name, subset in subsets:
        scaffold = [r for r in subset if r["assembly_level"] == "Scaffold"]
        contig = [r for r in subset if r["assembly_level"] == "Contig"]
        for measure in MEASURES:
            a = [r[measure] for r in scaffold]
            b = [r[measure] for r in contig]
            u, z, p = mann_whitney(a, b)
            med_a, med_b = median(a), median(b)
            print(header % (name, measure, len(a), len(b),
                            "%.1f" % med_a, "%.1f" % med_b,
                            "%.1f" % u, "%.3f" % z, "%.4f" % p))
            collected.append(((name, measure), p))

            want = PUBLISHED[(name, measure)]
            for label, got, expected, tol in (
                    ("median_scaffold", med_a, want[0], 0.51),
                    ("median_contig", med_b, want[1], 0.51),
                    ("U", u, want[2], 0.051),
                    ("z", z, want[3], 0.0015),
                    ("p", p, want[4], 0.0006)):
                if abs(got - expected) > tol:
                    failures.append("%s / %s / %s: got %r, published %r"
                                    % (name, measure, label, got, expected))

    print("\nHolm correction across the %d tests" % len(collected))
    for key, raw, adj in holm(collected):
        print("  %-18s %-18s raw p=%.4f  adjusted p=%.4f%s"
              % (key[0], key[1], raw, adj,
                 "   significant at 0.05" if adj < 0.05 else ""))

    gaps = [r["total_sequence_length"] - r["total_ungapped_length"]
            for r in rows if r["assembly_level"] == "Scaffold"]
    print("\nGap content, scaffold-level assemblies")
    print("  n=%d  min=%d bp  median=%d bp  max=%d bp"
          % (len(gaps), min(gaps), median(gaps), max(gaps)))
    for label, got, expected in (("n", len(gaps), PUBLISHED_GAP["n"]),
                                 ("median", median(gaps), PUBLISHED_GAP["median"]),
                                 ("max", max(gaps), PUBLISHED_GAP["max"])):
        if got != expected:
            failures.append("gap content / %s: got %r, published %r"
                            % (label, got, expected))

    contig_gaps = [r["total_sequence_length"] - r["total_ungapped_length"]
                   for r in rows if r["assembly_level"] == "Contig"]
    print("  contig-level assemblies carry no gaps: %s"
          % all(g == 0 for g in contig_gaps))

    print()
    if failures:
        for line in failures:
            print("MISMATCH  " + line)
        sys.exit("%d published value(s) did not reproduce" % len(failures))
    print("All published values reproduce.")


if __name__ == "__main__":
    main()
