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
        """The endpoint: a positive plasmid-cluster assignment.

        An earlier version counted MOB-suite's residual chromosome label as an
        assignment, which contradicts MOB_MOLECULE_TYPE_SEMANTICS.md: that label
        is exactly the absence of a primary cluster. Counting it inflated the
        per-genome effect from 0.969 to 1.000.
        """
        return r["localisation_interpretation"] == "plasmid_cluster_assignment"

    def permute(d, label):
        """Exact two-sided sign-flip over every assignment when k is small."""
        obs, k = sum(d) / len(d), len(d)
        if k <= 20:
            ge = sum(1 for signs in itertools.product((1, -1), repeat=k)
                     if abs(sum(sg * x for sg, x in zip(signs, d)) / k)
                     >= abs(obs) - 1e-12)
            p, how = ge / 2 ** k, "exact over %d sign assignments" % 2 ** k
        else:
            rng = random.Random(args.seed)
            ge = sum(1 for _ in range(args.draws)
                     if abs(sum(rng.choice((1, -1)) * x for x in d) / k)
                     >= abs(obs) - 1e-12)
            p, how = (ge + 1) / (args.draws + 1), "%d random flips" % args.draws
        nz = sum(1 for x in d if abs(x) > 1e-12)
        print("    %-46s %+.4f  p = %.3g" % (label, obs, p))
        print("      %s; genomes favouring MOB-recon %d of %d, non-zero %d"
              % (how, sum(1 for x in d if x > 0), k, nz))
        return obs, p

    print("=== Genome-level sign-flip permutation ===")
    print("Endpoint: propensity to produce a positive plasmid-cluster assignment.")
    print("Not accuracy, and not successful biological localisation.")
    print()
    print("Two statistics, because they are different outcomes and the choice")
    print("changes the effect estimate. Both are reported so neither is implied.")
    print("  (a) proportion of a genome's target occurrences assigned")
    print("  (b) whether a genome has at least one assigned occurrence")
    print()
    for rule in ("R1", "R2", "R3"):
        print("  MOB-recon minus %s:" % rule)
        da, db = [], []
        for g in genomes:
            sub = by_g[g]
            da.append(sum(assigned_b(r) for r in sub) / len(sub)
                      - sum(assigned_a(r, rule) for r in sub) / len(sub))
            db.append(float(any(assigned_b(r) for r in sub))
                      - float(any(assigned_a(r, rule) for r in sub)))
        permute(da, "(a) mean difference in proportion assigned")
        permute(db, "(b) mean difference in any-assignment")
        print()

    print("=== Genome-clustered bootstrap ===")
    print("Uncertainty around the proportion of occurrences receiving a")
    print("plasmid-cluster assignment. This is not an accuracy interval.\n")
    rng = random.Random(args.seed)
    share = []
    for _ in range(args.draws):
        pick = [rng.choice(genomes) for _ in genomes]
        occ = [r for g in pick for r in by_g[g]]
        share.append(sum(1 for r in occ if assigned_b(r)) / len(occ))
    share.sort()
    obs = sum(1 for r in rows if assigned_b(r)) / len(rows)
    lo = share[int(0.025 * len(share))]
    hi = share[int(0.975 * len(share)) - 1]
    print("  observed %.3f (%d of %d)"
          % (obs, sum(1 for r in rows if assigned_b(r)), len(rows)))
    print("  genome-clustered 95%% interval %.3f to %.3f" % (lo, hi))
    print("  (occurrence-level Wilson interval was 0.790 to 0.992; the clustered")
    print("   one is the honest width, since genomes were sampled, not occurrences)")

    print("\n=== Occurrences with no confident localisation, Arm B ===")
    for r in rows:
        if not assigned_b(r):
            print("  %s  %s on %s (%s bp)"
                  % (r["accession"], r["gene"], r["contig"], r["contig_len"]))
            print("     raw molecule_type %s, primary cluster %s, interpretation %s"
                  % (r["arm_b"], r["mob_primary_cluster"] or "none",
                     r["localisation_interpretation"]))
            sub = by_g[r["accession"]]
            print("     this genome has %d target occurrence(s), %d assigned"
                  % (len(sub), sum(1 for x in sub if assigned_b(x))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
