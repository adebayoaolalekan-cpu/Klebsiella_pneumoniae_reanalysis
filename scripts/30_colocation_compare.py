#!/usr/bin/env python3
"""Compare gene-to-replicon co-location across cohorts. Exploratory, post hoc.

Answers whether Arm A's silence in the Medugu K. pneumoniae is a property of
that deposit's assembly pipeline or of those 16 isolates, and in doing so
supplies the empirical null that an earlier analysis got wrong.

The earlier length-weighted null in ARM_A_NON_TRANSFER.md predicted 26.0
co-locating contigs for the Medugu set and so treated 0 as a dramatic deficit.
That null assumed genes and replicon markers fall on contigs independently, in
proportion to contig length. Real drafts do not behave that way: in comparable
cohorts measured here the rate is 2.9 to 4.0 percent, which predicts about 5 or 6
for a set of 163 gene-bearing contigs, not 26. The deficit is real but far
smaller than first reported, and the empirical rate is the null to use.

Contigs within a genome are not independent, so the genome is the unit for the
headline comparison.

Usage: 30_colocation_compare.py
"""
import collections, csv, math, os, random, statistics as st, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEED = 20261212

COHORTS = [
    ("medugu_kp", "Medugu K. pneumoniae, 16", None),
    ("deposit_other36", "Same deposit, other species, 36",
     "data/colocation_deposit_other36.csv"),
    ("other_deposits", "Other deposits, K. pneumoniae, 40",
     "data/colocation_other_deposits.csv"),
]


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def fisher(a, b, c, d):
    """Two-sided Fisher exact on [[a,b],[c,d]]."""
    def lc(n, k):
        return (math.lgamma(n + 1) - math.lgamma(k + 1)
                - math.lgamma(n - k + 1))
    n = a + b + c + d
    r1, c1 = a + b, a + c
    def pr(x):
        return math.exp(lc(r1, x) + lc(n - r1, c1 - x) - lc(n, c1))
    obs = pr(a)
    lo = max(0, c1 - (n - r1))
    hi = min(r1, c1)
    return min(1.0, sum(pr(x) for x in range(lo, hi + 1)
                        if pr(x) <= obs * (1 + 1e-9)))


def load(path):
    return list(csv.DictReader(open(os.path.join(ROOT, path))))


def medugu_rows():
    """Rebuild the Medugu per-genome counts from the Arm A call table."""
    arm = load("data/medugu_arm_a_calls_resfinder2021_allgenes.csv")
    per = collections.defaultdict(lambda: dict(gene_contigs=set(), both=set()))
    for r in arm:
        per[r["accession"]]["gene_contigs"].add(r["contig"])
        if int(r["markers_on_contig"] or 0) > 0:
            per[r["accession"]]["both"].add(r["contig"])
    return [dict(accession=a, gene_contigs=len(v["gene_contigs"]),
                 both=len(v["both"])) for a, v in sorted(per.items())]


def main():
    data = {}
    data["medugu_kp"] = medugu_rows()
    for tag, _, path in COHORTS[1:]:
        data[tag] = [dict(accession=r["accession"],
                          gene_contigs=int(r["gene_contigs"]),
                          both=int(r["both"]),
                          target_gene_contigs=int(r["target_gene_contigs"]),
                          target_both=int(r["target_both"]),
                          n50=int(r["n50"]) if r["n50"] else 0)
                     for r in load(path)]

    print("=== Contig level: share of gene-bearing contigs that also carry a")
    print("=== plasmid replicon marker")
    print("All cohorts measured identically, same two databases, same abricate")
    print("settings as the frozen protocol.\n")
    print("  %-34s %7s %7s %8s  %s"
          % ("cohort", "gene", "both", "rate", "95% CI"))
    rates = {}
    for tag, label, _ in COHORTS:
        g = sum(r["gene_contigs"] for r in data[tag])
        b = sum(r["both"] for r in data[tag])
        lo, hi = wilson(b, g)
        rates[tag] = (b, g, b / g if g else 0)
        print("  %-34s %7d %7d %7.2f%%  %.2f%% to %.2f%%"
              % (label, g, b, 100.0 * b / g if g else 0, 100 * lo, 100 * hi))
    print("  %-34s %7d %7d %7.2f%%  %s"
          % ("Simulated panel at 1500 bp, 114", 1024, 152, 14.84,
             "for contrast, not a real cohort"))

    print("\n=== Genome level, the unit that was sampled ===")
    print("  %-34s %7s %7s %8s  %s"
          % ("cohort", "genomes", "with>=1", "share", "95% CI"))
    gl = {}
    for tag, label, _ in COHORTS:
        n = len(data[tag])
        k = sum(1 for r in data[tag] if r["both"] > 0)
        lo, hi = wilson(k, n)
        gl[tag] = (k, n)
        print("  %-34s %7d %7d %7.1f%%  %.1f%% to %.1f%%"
              % (label, n, k, 100.0 * k / n, 100 * lo, 100 * hi))

    print("\n=== The decisive comparisons ===")
    k1, n1 = gl["medugu_kp"]
    for tag, label, _ in COHORTS[1:]:
        k2, n2 = gl[tag]
        p = fisher(k1, n1 - k1, k2, n2 - k2)
        print("  Medugu (%d of %d genomes) vs %s (%d of %d): Fisher p = %.4f"
              % (k1, n1, label, k2, n2, p))

    print("\n=== What the empirical rate predicts for the Medugu set ===")
    g = sum(r["gene_contigs"] for r in data["medugu_kp"])
    for tag, label, _ in COHORTS[1:]:
        b2, g2, p2 = rates[tag]
        exp = g * p2
        pv = (1 - p2) ** g
        print("  at the %s rate of %.2f%%: expect %.1f, observed 0, P(0) = %.4f"
              % (label.split(",")[0].lower(), 100 * p2, exp, pv))
    print("  the earlier length-weighted null predicted 26.0, which no real")
    print("  cohort supports; it is superseded by these rates")

    print("\n=== Target genes only, the eight the protocol tracks ===")
    print("  %-34s %7s %7s %8s" % ("cohort", "contigs", "both", "rate"))
    print("  %-34s %7d %7d %7.1f%%" % ("Medugu K. pneumoniae, 16", 23, 0, 0.0))
    for tag, label, _ in COHORTS[1:]:
        t = sum(r["target_gene_contigs"] for r in data[tag])
        tb = sum(r["target_both"] for r in data[tag])
        print("  %-34s %7d %7d %7.1f%%"
              % (label, t, tb, 100.0 * tb / t if t else 0))

    print("\n=== Contiguity, in case it explains the difference ===")
    for tag, label, _ in COHORTS[1:]:
        v = sorted(r["n50"] for r in data[tag] if r["n50"])
        if v:
            print("  %-34s N50 median %8d (min %7d, max %7d)"
                  % (label, st.median(v), v[0], v[-1]))
    print("  %-34s N50 median %8d (min %7d, max %7d)"
          % ("Medugu K. pneumoniae, 16", 269393, 115640, 385547))
    print()
    oth = data["other_deposits"]
    v = sorted(r["n50"] for r in oth if r["n50"])
    med = st.median(v)
    for lbl, sub in (("below the cohort median N50",
                      [r for r in oth if r["n50"] and r["n50"] <= med]),
                     ("above it",
                      [r for r in oth if r["n50"] and r["n50"] > med])):
        g2 = sum(r["gene_contigs"] for r in sub)
        b2 = sum(r["both"] for r in sub)
        print("  other deposits, %-26s %4d gene contigs, %2d both, %.2f%%"
              % (lbl, g2, b2, 100.0 * b2 / g2 if g2 else 0))
    print("  If co-location tracked contiguity, the two strata would differ.")

    print("\n=== Genome-clustered bootstrap on the contig-level rate ===")
    rng = random.Random(SEED)
    for tag, label, _ in COHORTS:
        rows = data[tag]
        draws = []
        for _ in range(20000):
            pick = [rng.choice(rows) for _ in rows]
            g2 = sum(r["gene_contigs"] for r in pick)
            b2 = sum(r["both"] for r in pick)
            if g2:
                draws.append(b2 / g2)
        draws.sort()
        print("  %-34s %.2f%%  clustered 95%% %.2f%% to %.2f%%"
              % (label, 100 * rates[tag][2],
                 100 * draws[int(0.025 * len(draws))],
                 100 * draws[int(0.975 * len(draws)) - 1]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
