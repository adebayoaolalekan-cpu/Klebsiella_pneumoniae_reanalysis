#!/usr/bin/env python3
"""Genome-clustered inference for the Nigerian paired comparison.

The 23 target occurrences come from 16 genomes, so they are not independent: two
copies of blaCTX-M-15 in one isolate share that isolate's assembly, its plasmid
content and its sequencing. The exact McNemar in 26_medugu_paired.py treats them
as 23 independent pairs and so overstates the evidence. The genome is the unit
that was sampled, and this script treats it as such, as the benchmark does.

Two quantities:

  a genome-level sign-flip permutation on the paired difference in assignment
  rate, which is the test to report

  a genome-clustered bootstrap interval for Arm B's plasmid share, resampling
  genomes with replacement rather than occurrences

Neither needs truth, and neither supplies it. This is about how often each arm
assigns, not about whether an assignment is right.

Usage: 27_medugu_clustered.py [--gene-db resfinder2021] [--draws 20000]
"""
import argparse, collections, csv, itertools, os, random, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gene-db", default="resfinder2021")
    ap.add_argument("--draws", type=int, default=20000)
    ap.add_argument("--seed", type=int, default=20261212)
    args = ap.parse_args()

    src = os.path.join(ROOT, "data", "medugu_paired_%s.csv" % args.gene_db)
    rows = list(csv.DictReader(open(src)))
    by_g = collections.defaultdict(list)
    for r in rows:
        by_g[r["accession"]].append(r)
    genomes = sorted(by_g)
    print("occurrences %d across %d genomes (database %s)"
          % (len(rows), len(genomes), args.gene_db))
    print("occurrences per genome: %s\n"
          % ", ".join("%d" % len(by_g[g]) for g in genomes))

    def assigned_a(r, rule):
        return r[rule] == "plasmid"

    def assigned_b(r):
        return r["arm_b"] in ("plasmid", "chromosome")

    print("=== Genome-level sign-flip permutation on assignment rate ===")
    print("Per genome, the difference in the share of its occurrences each arm")
    print("assigns. Flipping the sign of a genome's difference is the null that")
    print("the two arms are interchangeable for that genome.\n")
    for rule in ("R1", "R2", "R3"):
        d = []
        for g in genomes:
            sub = by_g[g]
            pa = sum(assigned_a(r, rule) for r in sub) / len(sub)
            pb = sum(assigned_b(r) for r in sub) / len(sub)
            d.append(pb - pa)
        obs = sum(d) / len(d)
        k = len(d)
        if k <= 20:          # exact: enumerate every sign assignment
            ge = 0
            for signs in itertools.product((1, -1), repeat=k):
                m = sum(s * x for s, x in zip(signs, d)) / k
                if abs(m) >= abs(obs) - 1e-12:
                    ge += 1
            p = ge / 2 ** k
            how = "exact over %d sign assignments" % 2 ** k
        else:
            rng = random.Random(args.seed)
            ge = sum(1 for _ in range(args.draws)
                     if abs(sum(rng.choice((1, -1)) * x for x in d) / k)
                     >= abs(obs) - 1e-12)
            p = (ge + 1) / (args.draws + 1)
            how = "%d random flips" % args.draws
        print("  MOB-recon minus %s: mean per-genome difference %+.3f" % (rule, obs))
        print("      p = %.3g (%s); genomes favouring MOB-recon: %d of %d"
              % (p, how, sum(1 for x in d if x > 0), k))

    print("\n=== Genome-clustered bootstrap, Arm B plasmid share ===")
    rng = random.Random(args.seed)
    share = []
    for _ in range(args.draws):
        pick = [rng.choice(genomes) for _ in genomes]
        occ = [r for g in pick for r in by_g[g]]
        share.append(sum(1 for r in occ if r["arm_b"] == "plasmid") / len(occ))
    share.sort()
    obs = sum(1 for r in rows if r["arm_b"] == "plasmid") / len(rows)
    lo = share[int(0.025 * len(share))]
    hi = share[int(0.975 * len(share)) - 1]
    print("  observed %.3f (%d of %d)"
          % (obs, sum(1 for r in rows if r["arm_b"] == "plasmid"), len(rows)))
    print("  genome-clustered 95%% interval %.3f to %.3f" % (lo, hi))
    print("  (occurrence-level Wilson interval was 0.790 to 0.992; the clustered")
    print("   one is the honest width, since genomes were sampled, not occurrences)")

    print("\n=== The single chromosome call ===")
    for r in rows:
        if r["arm_b"] == "chromosome":
            print("  %s  %s on %s (%s bp), MOB-recon cluster %s"
                  % (r["accession"], r["gene"], r["contig"],
                     r["contig_len"], r["mob_primary_cluster"] or "none"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
