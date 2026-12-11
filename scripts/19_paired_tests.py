#!/usr/bin/env python3
"""Exact McNemar tests between the arms. Plan step 8, paired comparison.

Two independent confidence intervals do not test whether two methods differ when
both answered about the same occurrences. McNemar's test uses only the discordant
pairs, which is the information that bears on the difference, and the exact
binomial form is used rather than the chi-square approximation because several
discordant counts here are small.

Reported separately for plasmid-borne occurrences (where a difference is a
difference in sensitivity) and chromosomal ones (specificity). Pooling them would
average two different questions.

Usage: 19_paired_tests.py --floor 1500
"""
import argparse, csv, gzip, math, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def exact_mcnemar(b, c):
    """Two-sided exact p from the binomial on the b+c discordant pairs."""
    n = b + c
    if n == 0:
        return float("nan")
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(0, k + 1)) / (2 ** n)
    return min(1.0, 2 * tail)


def verdict(r, key):
    """Did this method call this occurrence plasmid? None if not scoreable."""
    v = r[key]
    if v in ("", "copy-ambiguous", "not classified"):
        return None
    if r["true_location"] == "plasmid":
        return v == "correct"            # correct means it said plasmid
    return v == "incorrect"              # incorrect means it said plasmid


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--floor", default="1500")
    args = ap.parse_args()
    a = {(r["genome"], r["profile"], r["gene"], r["replicon"], r["start"]): r
         for r in csv.DictReader(gzip.open(
             os.path.join(ROOT, "data/arm_a_calls_%s.csv.gz" % args.floor), "rt"))}
    b = {(r["genome"], r["profile"], r["gene"], r["replicon"], r["start"]): r
         for r in csv.DictReader(gzip.open(
             os.path.join(ROOT, "data/arm_b_calls_%s_default.csv.gz" % args.floor),
             "rt"))}
    shared = sorted(set(a) & set(b))
    print("floor %s bp: %d occurrences scored by both arms" % (args.floor, len(shared)))

    for loc, what in (("plasmid", "sensitivity"), ("chromosome", "specificity")):
        keys = [k for k in shared
                if a[k]["true_location"] == loc
                and a[k]["status"] == "resolved" and b[k]["status"] == "resolved"]
        print("\n%s occurrences, resolved in both arms: %d  (a difference here is "
              "a difference in %s)" % (loc, len(keys), what))
        for rule in ("R1", "R2", "R3"):
            n11 = n10 = n01 = n00 = 0
            for k in keys:
                x, y = verdict(a[k], rule), verdict(b[k], "B")
                if x is None or y is None:
                    continue
                if x and y:
                    n11 += 1
                elif x and not y:
                    n10 += 1
                elif y and not x:
                    n01 += 1
                else:
                    n00 += 1
            p = exact_mcnemar(n10, n01)
            print("  %s vs MOB-recon: both say plasmid %3d, only %s %2d, "
                  "only MOB-recon %3d, neither %3d"
                  % (rule, n11, rule, n10, n01, n00))
            print("     discordant %d; exact McNemar p = %s"
                  % (n10 + n01, "%.3g" % p if p == p else "n/a"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
