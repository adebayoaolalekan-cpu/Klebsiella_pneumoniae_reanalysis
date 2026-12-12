#!/usr/bin/env python3
"""Pair Arm A and Arm B on the Medugu K. pneumoniae drafts. Nigerian phase.

There is no closed genome behind these assemblies, so neither arm can be scored
correct or incorrect and no sensitivity or specificity is computed here. What is
testable without truth is assignment propensity: whether the two arms differ in
how often they place a gene at all. That is a paired question about the same
occurrences, so exact McNemar applies to it, and it is the only test this script
runs.

The benchmark supplies what an assignment is worth, with one asymmetry worth
stating. Arm A's mechanism depends on a gene and a replicon marker landing on one
contig, and ARM_A_NON_TRANSFER.md shows that co-location does not transfer from
the simulated panel to this collection, so the benchmark's Arm A figures are an
upper bound here. Arm B's mechanism does not depend on co-location at all: it
classifies a contig by similarity to its own reference set. That makes its
transfer more plausible, not established. Its own exposure is reference coverage,
and a collection of Nigerian isolates may be represented in MOB-suite's database
less well than the closed genomes the benchmark used. This script reports the
evidence bearing on that and claims nothing beyond it.

Usage: 26_medugu_paired.py [--gene-db resfinder2021]
"""
import argparse, collections, csv, glob, math, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
_b = __import__("15_arm_b_score")


def exact_mcnemar(b, c):
    """Two-sided exact binomial on the discordant pairs."""
    n = b + c
    if n == 0:
        return 1.0
    def cf(k):
        return math.comb(n, k) * 0.5 ** n
    obs = cf(b)
    return min(1.0, sum(cf(k) for k in range(n + 1)
                        if cf(k) <= obs + 1e-12))


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gene-db", default="resfinder2021")
    ap.add_argument("--work", default=os.environ.get("CS_WORKDIR", "."))
    args = ap.parse_args()

    acalls = os.path.join(ROOT, "data",
                          "medugu_arm_a_calls_%s.csv" % args.gene_db)
    rows = list(csv.DictReader(open(acalls)))
    mobdir = os.path.join(args.work, ".cache", "medugu_mobrecon")

    mob = {}
    for f in sorted(glob.glob(os.path.join(mobdir, "*.contig_report.txt"))):
        acc = os.path.basename(f)[:-len(".contig_report.txt")]
        mob[acc] = _b.read_mob(f)
    have = sorted(mob)
    print("Arm B reports available: %d assemblies" % len(have))
    need = sorted({r["accession"] for r in rows})
    missing = [a for a in need if a not in mob]
    if missing:
        print("INCOMPLETE: no Arm B report yet for %d of %d assemblies: %s"
              % (len(missing), len(need), ", ".join(missing[:6])))
        print("Re-run scripts/24_medugu_arm_b.py, then this script.")
        return 2

    out = []
    for r in rows:
        mt, pc, sc = mob[r["accession"]].get(r["contig"], ("", "", ""))
        armb = {"plasmid": "plasmid", "chromosome": "chromosome"}.get(
            (mt or "").strip().lower(), "unclassified" if not mt else mt)
        out.append(dict(r, arm_b=armb, mob_primary_cluster=pc,
                        mob_secondary_cluster=sc))

    dst = os.path.join(ROOT, "data", "medugu_paired_%s.csv" % args.gene_db)
    cols = list(rows[0].keys()) + ["arm_b", "mob_primary_cluster",
                                   "mob_secondary_cluster"]
    with open(dst, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(out)

    n = len(out)
    print("\noccurrences: %d across %d assemblies (database %s)\n"
          % (n, len(need), args.gene_db))

    print("=== Arm B verdicts ===")
    for k, v in sorted(collections.Counter(o["arm_b"] for o in out).items(),
                       key=lambda x: -x[1]):
        lo, hi = wilson(v, n)
        print("  %-14s %3d of %3d   %.3f  95%% CI %.3f to %.3f"
              % (k, v, n, v / n, lo, hi))

    print("\n=== Arm B verdicts by gene ===")
    print("  %-14s %8s %11s %13s" % ("gene", "n", "plasmid", "chromosome"))
    for gn in sorted({o["gene"] for o in out}):
        sub = [o for o in out if o["gene"] == gn]
        p = sum(1 for o in sub if o["arm_b"] == "plasmid")
        c = sum(1 for o in sub if o["arm_b"] == "chromosome")
        print("  %-14s %8d %11d %13d" % (gn, len(sub), p, c))

    print("\n=== Assignment propensity, paired, exact McNemar ===")
    print("Tests whether the arms differ in how often they place a gene at all.")
    print("It is not a test of correctness; nothing here establishes that an")
    print("assignment is right.\n")
    for rule in ("R1", "R2", "R3"):
        a_assigns = [o[rule] == "plasmid" for o in out]
        b_assigns = [o["arm_b"] in ("plasmid", "chromosome") for o in out]
        b_only = sum(1 for x, y in zip(a_assigns, b_assigns) if y and not x)
        a_only = sum(1 for x, y in zip(a_assigns, b_assigns) if x and not y)
        both = sum(1 for x, y in zip(a_assigns, b_assigns) if x and y)
        none = sum(1 for x, y in zip(a_assigns, b_assigns) if not x and not y)
        p = exact_mcnemar(b_only, a_only)
        print("  %s vs MOB-recon: both %d, Arm B only %d, %s only %d, neither %d"
              % (rule, both, b_only, rule, a_only, none))
        print("      exact McNemar p = %s"
              % ("< 1e-6" if p < 1e-6 else "%.3g" % p))

    print("\n=== Contig length and whether Arm B classified it ===")
    for lbl, pred in (("classified", lambda o: o["arm_b"] in
                       ("plasmid", "chromosome")),
                      ("unclassified", lambda o: o["arm_b"] not in
                       ("plasmid", "chromosome"))):
        v = sorted(int(o["contig_len"]) for o in out if pred(o))
        if v:
            print("  %-13s n=%2d  min %6d  median %6d  max %6d"
                  % (lbl, len(v), v[0], v[len(v) // 2], v[-1]))
        else:
            print("  %-13s n= 0" % lbl)

    print("\n=== Plasmid clusters carrying the target genes ===")
    cl = collections.Counter(
        o["mob_primary_cluster"] for o in out if o["arm_b"] == "plasmid")
    for k, v in sorted(cl.items(), key=lambda x: -x[1]):
        genes = sorted({o["gene"] for o in out
                        if o["arm_b"] == "plasmid"
                        and o["mob_primary_cluster"] == k})
        print("  cluster %-10s %2d occurrence(s)  %s"
              % (k or "(none)", v, ", ".join(genes)))

    print("\nwrote %s" % os.path.relpath(dst, ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
