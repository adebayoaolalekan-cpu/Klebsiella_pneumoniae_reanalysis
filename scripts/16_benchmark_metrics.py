#!/usr/bin/env python3
"""Benchmark metrics for both arms. Plan step 8.

Per rule and per classifier setting, against known truth: sensitivity,
specificity and misassignment rate for gene-to-plasmid calls, broken down by
target profile and by gene family.

Three things this refuses to do, each because it would overstate what the
benchmark establishes.

It never reports a single "accuracy" or "correct" rate. Correct plasmid calls and
correct declines on chromosomal genes answer different questions, and the panel
holds 207 plasmid-borne against 89 chromosomal occurrences, so any pooled rate is
mostly a statement about that ratio.

It never compares an arm's metric on one set of occurrences with another arm's on
a different set. Both arms are scored on the same resolved occurrences, and the
paired comparison uses only cells where both arms have run.

It attaches a Wilson interval to every proportion and says so when a denominator
is below 30, because several denominators here are in the twenties and a bare
0.818 invites more confidence than 22 observations support.

Usage: 16_benchmark_metrics.py [--floors 1500,500]
"""
import argparse, collections, csv, gzip, math, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SMALL_N = 30


def wilson(k, n, z=1.96):
    """Wilson score interval: behaves at 0 and at 1, where Wald does not."""
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, centre - half), min(1.0, centre + half))


def fmt(k, n):
    if n == 0:
        return "    n/a      "
    lo, hi = wilson(k, n)
    return "%.3f (%.2f-%.2f)" % (k / n, lo, hi)


def load(path):
    if not os.path.exists(path):
        return None
    with gzip.open(path, "rt") as fh:
        return list(csv.DictReader(fh))


def confusion(rows, verdict_key):
    pl = [r for r in rows if r["status"] == "resolved"
          and r["true_location"] == "plasmid"]
    ch = [r for r in rows if r["status"] == "resolved"
          and r["true_location"] == "chromosome"]
    tp = sum(1 for r in pl if r[verdict_key] == "correct")
    fn = sum(1 for r in pl if r[verdict_key] in ("no assignment", "not classified"))
    fp = sum(1 for r in ch if r[verdict_key] == "incorrect")
    tn = sum(1 for r in ch if r[verdict_key] == "correct")
    return tp, fn, fp, tn


def report(name, rows, verdict_key, indent="  "):
    tp, fn, fp, tn = confusion(rows, verdict_key)
    print("%s%-14s TP %-4d FN %-4d FP %-3d TN %-4d" % (indent, name, tp, fn, fp, tn))
    print("%s%-14s sensitivity %s  on %d plasmid-borne"
          % (indent, "", fmt(tp, tp + fn), tp + fn))
    print("%s%-14s specificity %s  on %d chromosomal"
          % (indent, "", fmt(tn, tn + fp), tn + fp))
    print("%s%-14s misassignment %s  (chromosomal genes called plasmid)"
          % (indent, "", fmt(fp, tn + fp)))
    flags = []
    if tp + fn < SMALL_N:
        flags.append("sensitivity denominator %d" % (tp + fn))
    if tn + fp < SMALL_N:
        flags.append("specificity denominator %d" % (tn + fp))
    if flags:
        print("%s%-14s WEAK: %s (under %d)" % (indent, "", "; ".join(flags), SMALL_N))
    return tp, fn, fp, tn


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--floors", default="1500,500")
    ap.add_argument("--settings", default="default")
    args = ap.parse_args()
    floors = args.floors.split(",")

    for floor in floors:
        a = load(os.path.join(ROOT, "data/arm_a_calls_%s.csv.gz" % floor))
        b = load(os.path.join(ROOT, "data/arm_b_calls_%s_%s.csv.gz"
                              % (floor, args.settings)))
        print("=" * 78)
        print("REPEAT FLOOR %s bp%s" % (floor,
              "  (primary)" if floor == floors[0] else "  (sensitivity)"))
        print("=" * 78)
        if a is None:
            print("Arm A not scored at this floor")
            continue
        print("\nArm A, all %d scored occurrences" % len(a))
        for rule in ("R1", "R2", "R3"):
            report(rule, a, rule)
        if b is None:
            print("\nArm B not scored at this floor yet")
            continue

        # the paired comparison uses only cells both arms have run
        cells_b = {(r["genome"], r["profile"]) for r in b}
        a_p = [r for r in a if (r["genome"], r["profile"]) in cells_b]
        print("\nArm B, %d occurrences over %d cells" % (len(b), len(cells_b)))
        report("MOB-recon", b, "B")
        print("\nPaired on the %d cells both arms have run (%d occurrences):"
              % (len(cells_b), len(a_p)))
        for rule in ("R1", "R2", "R3"):
            report(rule, a_p, rule)
        report("MOB-recon", b, "B")

        print("\nBy target profile, paired:")
        for prof in ("Clo_Nlo", "Clo_Nhi", "Chi_Nlo", "Chi_Nhi"):
            ap_ = [r for r in a_p if r["profile"] == prof]
            bp_ = [r for r in b if r["profile"] == prof]
            if not ap_ and not bp_:
                continue
            print("  %s" % prof)
            for rule in ("R1", "R3"):
                report(rule, ap_, rule, indent="    ")
            if bp_:
                report("MOB-recon", bp_, "B", indent="    ")

        print("\nBy gene family, paired:")
        fams = sorted({r["gene"] for r in a_p})
        for fam in fams:
            ap_ = [r for r in a_p if r["gene"] == fam]
            bp_ = [r for r in b if r["gene"] == fam]
            tpa, fna, fpa, tna = confusion(ap_, "R1")
            tpb, fnb, fpb, tnb = confusion(bp_, "B") if bp_ else (0, 0, 0, 0)
            if tpa + fna + tna + fpa == 0 and tpb + fnb + tnb + fpb == 0:
                continue
            print("  %-14s R1 sens %s   MOB-recon sens %s"
                  % (fam, fmt(tpa, tpa + fna), fmt(tpb, tpb + fnb)))

        print("\nResolution status, which both arms share:")
        st = collections.Counter((r["true_location"], r["status"]) for r in a_p)
        for loc in ("plasmid", "chromosome"):
            print("  %-11s resolved %3d  copy-ambiguous %3d  not recovered %3d"
                  % (loc, st[(loc, "resolved")], st[(loc, "copy-ambiguous")],
                     st[(loc, "not recovered")]))
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
