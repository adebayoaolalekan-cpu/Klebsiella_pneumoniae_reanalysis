#!/usr/bin/env python3
"""Compare target-gene detection between the 2021 and 2026 ResFinder databases.

The registered protocol pins the ResFinder release of 30 May 2021; the benchmark
ran on the 2026-Apr-3 copy bundled with abricate, which is recorded as a protocol
deviation in data/RESFINDER_DEVIATION.md. This closes that gap by detecting the
same genes on the same degraded assemblies with the pinned database, through the
same tool at the same thresholds, and comparing.

Two levels are compared, because they answer different questions:

  detection  does each database find the same target gene at the same place on
             the same contig? A difference here changes which occurrences the
             benchmark can score at all.

  scoring    does any occurrence change resolution status or rule verdict? A
             difference here would change a reported number.

The 2021 state used is commit 6d00142a7d14fccf0b9c6b802cfeea7d97dc6873, the last
commit on or before 30 May 2021, dated 20 April 2021.

Usage: 21_resfinder_version_compare.py [--floor 1500]
"""
import argparse, collections, csv, glob, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGETS = {"blactx-m-15", "blakpc-2", "blakpc-3", "blandm-1", "blandm-5",
           "blandm-7", "blaoxa-48", "blaoxa-181"}


def norm(g):
    return re.sub(r"_\d+$", "", g).lower()


def read(path):
    """(contig, start, end, gene) for target-gene hits only."""
    out = set()
    if not (os.path.exists(path) and os.path.getsize(path) > 0):
        return None
    with open(path) as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            if not r.get("SEQUENCE"):
                continue
            g = norm(r["GENE"])
            if g in TARGETS:
                out.add((r["SEQUENCE"], int(r["START"]), int(r["END"]), g))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--floor", default="1500")
    ap.add_argument("--work", default=os.environ.get("CS_WORKDIR", "."))
    args = ap.parse_args()
    new_dir = os.path.join(args.work, ".cache", "abricate_%s" % args.floor)
    old_dir = os.path.join(args.work, ".cache", "abricate2021_%s" % args.floor)

    cells = sorted(os.path.basename(p)[:-len(".resfinder2021.tsv")]
                   for p in glob.glob(os.path.join(old_dir, "*.resfinder2021.tsv")))
    print("floor %s bp: %d cells detected with both databases" % (args.floor, len(cells)))
    if not cells:
        print("the 2021 detection pass has not produced output yet")
        return 1

    same = only_new = only_old = 0
    shifted = []
    per_gene = collections.Counter()
    cells_differing = set()
    for cell in cells:
        a = read(os.path.join(new_dir, "%s.resfinder.tsv" % cell))
        b = read(os.path.join(old_dir, "%s.resfinder2021.tsv" % cell))
        if a is None or b is None:
            continue
        same += len(a & b)
        for h in a - b:
            only_new += 1
            per_gene["2026 only: " + h[3]] += 1
            cells_differing.add(cell)
        for h in b - a:
            only_old += 1
            per_gene["2021 only: " + h[3]] += 1
            cells_differing.add(cell)
        # a hit at the same gene and contig but shifted coordinates is a
        # different thing from a hit present in one database only
        for h in a - b:
            for k in b - a:
                if h[0] == k[0] and h[3] == k[3] and abs(h[1] - k[1]) < 50:
                    shifted.append((cell, h[3], h[1], k[1]))

    print("\ntarget-gene hits, identical in gene, contig and coordinates: %d" % same)
    print("found only with the 2026 database: %d" % only_new)
    print("found only with the 2021 database: %d" % only_old)
    print("cells where the two differ at all: %d of %d" % (len(cells_differing), len(cells)))
    if per_gene:
        print("\nby gene:")
        for k, v in sorted(per_gene.items()):
            print("  %-28s %d" % (k, v))
    if shifted:
        print("\nsame gene and contig, coordinates shifted under 50 bp: %d" % len(shifted))
        for t in shifted[:5]:
            print("  %s %s: 2026 at %d, 2021 at %d" % t)

    # A difference only matters if it touches an occurrence that enters a
    # confusion matrix. Copy-ambiguous and not-recovered occurrences are
    # excluded from every reported figure in both arms, so a detection
    # difference confined to those changes no number. Counting differences
    # without checking this would call a cosmetic disagreement material.
    import gzip as _gz
    scored = set()
    for arm in ("arm_a_calls_%s.csv.gz" % args.floor,
                "arm_b_calls_%s_default.csv.gz" % args.floor):
        f = os.path.join(ROOT, "data", arm)
        if not os.path.exists(f):
            continue
        with _gz.open(f, "rt") as fh:
            for r in csv.DictReader(fh):
                if r["status"] == "resolved":
                    scored.add((r["genome"], r["profile"], norm(r["gene"])))

    material = []
    for cell in cells_differing:
        genome, profile = cell.split("__")
        a = read(os.path.join(new_dir, "%s.resfinder.tsv" % cell)) or set()
        b = read(os.path.join(old_dir, "%s.resfinder2021.tsv" % cell)) or set()
        for h in (a ^ b):
            if (genome, profile, h[3]) in scored:
                material.append((cell, h[3]))

    print("\ndifferences touching an occurrence that enters a confusion matrix: "
          "%d" % len(material))
    for t in material[:10]:
        print("  %s %s" % t)
    if not material and (only_new or only_old):
        print("Every differing hit falls on an occurrence scored copy-ambiguous")
        print("or not recovered, which both arms exclude from every reported")
        print("figure.")

    if only_new == 0 and only_old == 0:
        print("\nIDENTICAL: the pinned 2021 database detects exactly the same")
        print("target genes at exactly the same places.")
        return 0
    if not material:
        print("\nIMMATERIAL: the databases disagree on %d of %d target-gene hits,"
              % (only_new + only_old, same + only_new + only_old))
        print("and no disagreement reaches an occurrence that any reported figure")
        print("depends on. The version deviation does not change a benchmark")
        print("number. It remains a deviation from the registered protocol.")
        return 0
    print("\nMATERIAL: %d disagreement(s) fall on scored occurrences, so the"
          % len(material))
    print("benchmark numbers depend on which database is used.")
    return 2


if __name__ == "__main__":
    sys.exit(main())
