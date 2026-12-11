#!/usr/bin/env python3
"""Does the repeat floor change the relative advantage of MOB-recon over Arm A?

This is the decisive sensitivity analysis. The fragmentation model over-collapses
repeat sequence by 9 to 54 percent against the validation assemblies and never
under-collapses, so the benchmark may present a harder problem than real
assemblies do. Both arms saw identical inputs, but identical inputs do not imply
equal effect: R1 to R3 need a marker adjacent to the gene on one contig, while
MOB-recon classifies a contig by homology and needs no marker nearby. Excess
collapse could therefore shift the two methods differently.

The 500 bp floor collapses more than the primary 1500 bp floor, so comparing the
two tests exactly that.

The statistic of interest is the change in the difference:

    delta = (S_MOB,1500 - S_rule,1500) - (S_MOB,500 - S_rule,500)

A delta near zero means the relative advantage is stable under the perturbation.
A large positive delta means the advantage shrinks when collapse worsens, which
would make the primary magnitude conditional on the model.

Two things this does carefully.

Matched cells only. The floors reached different numbers of cells, 114 and 91,
and the 91 are not a random subset: they are the cells reachable at the lower
floor, which excludes the higher-repeat genomes at the high-N50 profiles.
Comparing 114 aggregate against 91 aggregate would confound the floor with panel
composition, so every figure here uses only genome-profile cells present at both
floors.

Genome-clustered uncertainty. Cells from one genome are not independent, so the
interval on delta comes from resampling genomes, not cells.

What this does not do: it tests sensitivity to one assumption. It does not show
the 1500 bp model is correctly calibrated against real assemblies, which is what
the validation-genome collapse measurement in MODEL_VALIDATION.md addresses.

Usage: 23_floor_sensitivity.py [--reps 4000]
"""
import argparse, collections, csv, gzip, os, random, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
_p = __import__("19_paired_tests")
_c = __import__("20_clustered_inference")
RULES = ("R1", "R2", "R3")


def load(floor):
    a = os.path.join(ROOT, "data/arm_a_calls_%s.csv.gz" % floor)
    b = os.path.join(ROOT, "data/arm_b_calls_%s_default.csv.gz" % floor)
    for f in (a, b):
        if not os.path.exists(f):
            return None
    A = {_c.key(r): r for r in csv.DictReader(gzip.open(a, "rt"))}
    B = {_c.key(r): r for r in csv.DictReader(gzip.open(b, "rt"))}
    return A, B


def rate(pairs, loc, method):
    hits = n = 0
    for ra, rb in pairs:
        if ra["true_location"] != loc or ra["status"] != "resolved":
            continue
        if method == "B":
            if rb["status"] != "resolved":
                continue
            v = _p.verdict(rb, "B")
        else:
            v = _p.verdict(ra, method)
        if v is None:
            continue
        n += 1
        hits += v if loc == "plasmid" else (not v)
    return hits, n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=4000)
    ap.add_argument("--seed", type=int, default=20261211)
    args = ap.parse_args()
    hi, lo = load("1500"), load("500")
    if hi is None or lo is None:
        print("both floors must be scored for both arms first")
        return 1
    (A1, B1), (A0, B0) = hi, lo

    cells1 = {(k[0], k[1]) for k in A1}
    cells0 = {(k[0], k[1]) for k in A0}
    matched = cells1 & cells0
    print("cells at 1500 bp: %d; at 500 bp: %d; matched: %d"
          % (len(cells1), len(cells0), len(matched)))
    print("All figures below use the matched cells only, because the 91 cells")
    print("reachable at 500 bp exclude the higher-repeat genomes at the high-N50")
    print("profiles and are not a random subset of the 114.\n")

    keys = [k for k in set(A1) & set(A0) & set(B1) & set(B0)
            if (k[0], k[1]) in matched]
    by_genome = collections.defaultdict(list)
    for k in keys:
        by_genome[k[0]].append(k)
    genomes = sorted(by_genome)
    print("matched occurrences: %d across %d genomes\n" % (len(keys), len(genomes)))

    def pairs(floor, ks):
        A, B = (A1, B1) if floor == "1500" else (A0, B0)
        return [(A[k], B[k]) for k in ks]

    print("=== does the floor change what is assessable? ===")
    for st in ("resolved", "copy-ambiguous", "not recovered"):
        for loc in ("plasmid", "chromosome"):
            n1 = sum(1 for k in keys if A1[k]["true_location"] == loc
                     and A1[k]["status"] == st)
            n0 = sum(1 for k in keys if A0[k]["true_location"] == loc
                     and A0[k]["status"] == st)
            print("  %-15s %-11s 1500 bp %3d   500 bp %3d   change %+d"
                  % (st, loc, n1, n0, n0 - n1))

    for loc, what in (("plasmid", "sensitivity"), ("chromosome", "specificity")):
        print("\n=== %s on matched cells ===" % what)
        print("  %-10s %-18s %-18s %s" % ("method", "1500 bp", "500 bp", "change"))
        for m in RULES + ("B",):
            h1, n1 = rate(pairs("1500", keys), loc, m)
            h0, n0 = rate(pairs("500", keys), loc, m)
            s1 = h1 / n1 if n1 else float("nan")
            s0 = h0 / n0 if n0 else float("nan")
            print("  %-10s %d/%-4d = %.3f    %d/%-4d = %.3f    %+.3f"
                  % ("MOB-recon" if m == "B" else m, h1, n1, s1, h0, n0, s0,
                     s0 - s1))

        print("\n  change in the MOB-recon advantage, genome-clustered:")
        rng = random.Random(args.seed)
        for m in RULES:
            def delta(ks):
                hb1, nb1 = rate(pairs("1500", ks), loc, "B")
                hm1, nm1 = rate(pairs("1500", ks), loc, m)
                hb0, nb0 = rate(pairs("500", ks), loc, "B")
                hm0, nm0 = rate(pairs("500", ks), loc, m)
                if not (nb1 and nm1 and nb0 and nm0):
                    return None
                return (hb1 / nb1 - hm1 / nm1) - (hb0 / nb0 - hm0 / nm0)
            obs = delta(keys)
            boots = []
            for _ in range(args.reps):
                drawn = [rng.choice(genomes) for _ in genomes]
                ks = [k for g in drawn for k in by_genome[g]]
                d = delta(ks)
                if d is not None:
                    boots.append(d)
            lo_, hi_ = _c.ci(boots)
            if obs is None:
                print("    %-10s not estimable at this location" % m)
                continue
            crosses = lo_ <= 0 <= hi_
            print("    %-10s delta %+.3f (%+.3f to %+.3f)  %s"
                  % (m, obs, lo_, hi_,
                     "interval includes zero: advantage stable"
                     if crosses else "interval excludes zero: advantage shifts"))
    print("\nA positive delta means the MOB-recon advantage is smaller at the")
    print("lower floor, that is, when repeat collapse is more aggressive.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
