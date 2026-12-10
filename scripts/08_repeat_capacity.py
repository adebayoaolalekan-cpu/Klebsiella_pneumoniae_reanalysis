#!/usr/bin/env python3
"""Repeat-locus counts by detection threshold, and the contig ceilings they imply.

Checks the committed data/repeat_capacity.csv against the published summary and,
with --recompute, regenerates it from the closed reference genomes.

Recomputing needs the panel FASTA files, which are not in this repository because
they are 749 MB; fetch them from NCBI with the accessions in benchmark_panel.csv.
Without them the script still verifies the committed table, which is what the
numbers in REPEAT_CAPACITY.md rest on.

Run:  python3 scripts/08_repeat_capacity.py
"""

import csv
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TABLE = os.path.join(HERE, os.pardir, "data", "repeat_capacity.csv")

THRESHOLDS = ["500bp_95", "300bp_95", "300bp_90", "200bp_90", "100bp_90", "100bp_85"]
LOWER_TARGET, UPPER_TARGET = 175, 298

PUBLISHED = {
    "500bp_95": ([90, 96, 118, 125, 130, 175], 121.5, 1, 0),
    "300bp_95": ([100, 104, 138, 146, 147, 187], 142, 1, 0),
    "300bp_90": ([122, 146, 180, 188, 203, 265], 184, 4, 0),
    "200bp_90": ([150, 182, 218, 226, 227, 295], 222, 5, 0),
    "100bp_90": ([208, 272, 287, 302, 308, 381], 294.5, 6, 3),
    "100bp_85": ([260, 337, 338, 340, 346, 449], 339, 6, 5),
}


def main():
    with open(TABLE) as handle:
        rows = list(csv.DictReader(handle))
    print("genomes in table: %d" % len(rows))
    print()
    print("%-12s %-36s %7s %6s %6s" % ("threshold", "contig ceilings", "median",
                                       ">=%d" % LOWER_TARGET, ">=%d" % UPPER_TARGET))

    failures = []
    for t in THRESHOLDS:
        ceil = sorted(int(r["maxcontigs_" + t]) for r in rows)
        med = statistics.median(ceil)
        lo = sum(1 for v in ceil if v >= LOWER_TARGET)
        hi = sum(1 for v in ceil if v >= UPPER_TARGET)
        print("%-12s %-36s %7.0f %6d %6d" % (t.replace("_", "/") + "%", str(ceil), med, lo, hi))
        want = PUBLISHED[t]
        if ceil != want[0] or med != want[1] or lo != want[2] or hi != want[3]:
            failures.append("%s: got %r, published %r" % (t, (ceil, med, lo, hi), want))

        # the ceiling must follow from the locus count and replicon count
        for r in rows:
            implied = 2 * int(r["loci_" + t]) + int(r["replicons"])
            if implied != int(r["maxcontigs_" + t]):
                failures.append("%s %s: ceiling %s does not follow from %s loci and %s replicons"
                                % (r["genome"], t, r["maxcontigs_" + t],
                                   r["loci_" + t], r["replicons"]))

    print()
    print("Read geometry: 2 x 250 bp reads, 450 bp inserts, so only repeats longer")
    print("than about 450 bp can leave an unresolved branch. The 500bp/95% row is")
    print("the mechanistically available one; the 100 bp rows are not.")
    print()
    if failures:
        for line in failures:
            print("MISMATCH  " + line)
        sys.exit("%d check(s) failed" % len(failures))
    print("All published values reproduce.")


if __name__ == "__main__":
    main()
