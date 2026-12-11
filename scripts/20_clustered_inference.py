#!/usr/bin/env python3
"""Genome-clustered inference on the paired comparison.

Why this exists. The exact McNemar tests in 19_paired_tests.py treat the 296
scored occurrences as independent pairs. They are not. Each of the 78 target gene
occurrences in the panel reappears in up to four degraded assemblies of its own
genome, and gene occurrences cluster within the 30 reference genomes. Pairing
handles the fact that both methods judged the same occurrence in the same
assembly; it does nothing about the fact that occurrences from one genome share
that genome's repeat architecture, gene arrangement and replicon content. So the
McNemar p-values and the Wilson intervals describe occurrence-level precision and
overstate how much independent evidence the panel holds.

The unit that was sampled, in any meaningful sense, is the genome. This script
therefore resamples genomes, carrying every occurrence and every profile of a
selected genome together, and tests at genome level.

  Bootstrap:   draw 30 genomes with replacement, keep all their rows, recompute
               each method's sensitivity and specificity and the paired
               difference. Percentile interval over replicates.

  Permutation: under the null that the two methods are exchangeable, the sign of
               a genome's mean paired difference is arbitrary. Flip signs per
               genome, rebuild the null distribution of the mean difference, and
               read off a two-sided p. This respects the clustering because the
               flip happens once per genome, not once per occurrence.

Both are reported beside the occurrence-level numbers rather than replacing them,
because the occurrence-level confusion matrices are the raw observation and
should stay visible.

Usage: 20_clustered_inference.py --floor 1500 [--reps 10000]
"""
import argparse, collections, csv, gzip, os, random, statistics, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
_p = __import__("19_paired_tests")
RULES = ("R1", "R2", "R3")


def key(r):
    return (r["genome"], r["profile"], r["gene"], r["replicon"], r["start"])


def load(floor):
    a = {key(r): r for r in csv.DictReader(gzip.open(
        os.path.join(ROOT, "data/arm_a_calls_%s.csv.gz" % floor), "rt"))}
    b = {key(r): r for r in csv.DictReader(gzip.open(
        os.path.join(ROOT, "data/arm_b_calls_%s_default.csv.gz" % floor), "rt"))}
    rows = collections.defaultdict(list)
    for k in set(a) & set(b):
        rows[k[0]].append((a[k], b[k]))
    return rows


def rates(bundle, loc, method):
    """(hits, n) for a method among resolved occurrences of one true location."""
    hits = n = 0
    for ra, rb in bundle:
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
        # a hit is a correct answer: said plasmid when plasmid, declined when not
        hits += v if loc == "plasmid" else (not v)
    return hits, n


def ci(xs, lo=2.5, hi=97.5):
    xs = sorted(xs)
    if not xs:
        return (float("nan"), float("nan"))
    def q(p):
        i = p / 100 * (len(xs) - 1)
        a, b = int(i), min(int(i) + 1, len(xs) - 1)
        return xs[a] + (xs[b] - xs[a]) * (i - a)
    return q(lo), q(hi)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--floor", default="1500")
    ap.add_argument("--reps", type=int, default=10000)
    ap.add_argument("--seed", type=int, default=20261211)
    args = ap.parse_args()
    rows = load(args.floor)
    genomes = sorted(rows)
    rng = random.Random(args.seed)
    print("floor %s bp: %d genomes, %d occurrence pairs, %d replicates"
          % (args.floor, len(genomes), sum(len(v) for v in rows.values()),
             args.reps))
    print("Resampling unit: the genome. Every occurrence and profile of a drawn")
    print("genome travels with it.\n")

    for loc, what in (("plasmid", "sensitivity"), ("chromosome", "specificity")):
        per = {m: rates([r for g in genomes for r in rows[g]], loc, m)
               for m in RULES + ("B",)}
        print("=== %s occurrences: %s ===" % (loc, what))
        print("  point estimates (occurrence level, as before):")
        for m in RULES + ("B",):
            h, n = per[m]
            nm = "MOB-recon" if m == "B" else m
            print("    %-10s %d/%d = %s" % (nm, h, n,
                  "%.3f" % (h / n) if n else "n/a"))

        boots = {m: [] for m in RULES + ("B",)}
        diffs = {m: [] for m in RULES}
        for _ in range(args.reps):
            drawn = [rng.choice(genomes) for _ in genomes]
            bundle = [r for g in drawn for r in rows[g]]
            vals = {}
            for m in RULES + ("B",):
                h, n = rates(bundle, loc, m)
                v = h / n if n else float("nan")
                vals[m] = v
                if v == v:
                    boots[m].append(v)
            for m in RULES:
                if vals[m] == vals[m] and vals["B"] == vals["B"]:
                    diffs[m].append(vals["B"] - vals[m])
        print("  genome-clustered bootstrap 95%% interval (%d replicates):"
              % args.reps)
        for m in RULES + ("B",):
            lo, hi = ci(boots[m])
            nm = "MOB-recon" if m == "B" else m
            print("    %-10s %.3f (%.3f-%.3f)"
                  % (nm, per[m][0] / per[m][1] if per[m][1] else float("nan"),
                     lo, hi))

        print("  MOB-recon minus rule, genome-clustered:")
        for m in RULES:
            lo, hi = ci(diffs[m])
            obs = (per["B"][0] / per["B"][1] if per["B"][1] else float("nan")) \
                - (per[m][0] / per[m][1] if per[m][1] else float("nan"))
            # genome-level sign-flip permutation on the paired difference
            gdiff = []
            for g in genomes:
                hb, nb = rates(rows[g], loc, "B")
                hm, nm_ = rates(rows[g], loc, m)
                if nb and nm_:
                    gdiff.append(hb / nb - hm / nm_)
            if gdiff:
                obs_mean = statistics.fmean(gdiff)
                worse = 0
                for _ in range(args.reps):
                    flipped = statistics.fmean(
                        [d if rng.random() < 0.5 else -d for d in gdiff])
                    if abs(flipped) >= abs(obs_mean) - 1e-12:
                        worse += 1
                pv = (worse + 1) / (args.reps + 1)
                floored = worse == 0
            else:
                obs_mean, pv, floored = float("nan"), float("nan"), False
            # When no permutation reaches the observed difference, the p-value is
            # bounded by the replicate count and must be reported as such rather
            # than as a point value the test cannot resolve.
            pstr = ("< %.1g (floor at %d replicates)" % (pv, args.reps)
                    if floored else "= %.4g" % pv)
            print("    %-10s difference %+.3f (%+.3f to %+.3f); genome-level "
                  "permutation p %s on %d genomes"
                  % (m, obs, lo, hi, pstr, len(gdiff)))
        print()

    # End-to-end recovery: the denominator is every plasmid-origin occurrence,
    # not only the resolvable ones. Conditional sensitivity answers "when the
    # genomic origin survives fragmentation, does the method get it right"; this
    # answers "how often does the whole pipeline deliver a correct unique plasmid
    # localisation". Copy-ambiguous and not-recovered count as failures, because
    # neither yields a usable localisation.
    print("=== end-to-end recovery of plasmid-origin occurrences ===")
    print("  denominator: every plasmid-origin occurrence, resolvable or not.")
    all_rows = [r for g in genomes for r in rows[g]]
    denom = sum(1 for ra, rb in all_rows if ra["true_location"] == "plasmid")
    def e2e(bundle, m):
        d = h = 0
        for ra, rb in bundle:
            if ra["true_location"] != "plasmid":
                continue
            d += 1
            if m == "B":
                h += rb["status"] == "resolved" and _p.verdict(rb, "B") is True
            else:
                h += ra["status"] == "resolved" and _p.verdict(ra, m) is True
        return h, d
    eb = {m: [] for m in RULES + ("B",)}
    for _ in range(args.reps):
        drawn = [rng.choice(genomes) for _ in genomes]
        bundle = [r for g in drawn for r in rows[g]]
        for m in RULES + ("B",):
            h, d = e2e(bundle, m)
            if d:
                eb[m].append(h / d)
    for m in RULES + ("B",):
        h, d = e2e(all_rows, m)
        lo, hi = ci(eb[m])
        nm = "MOB-recon" if m == "B" else m
        print("    %-10s %3d/%d = %.3f (%.3f-%.3f) genome-clustered"
              % (nm, h, d, h / d, lo, hi))
    print()

    print("=== is the advantage consistent across the four profiles? ===")
    profs = sorted({ra["profile"] for ra, rb in all_rows})
    print("  conditional sensitivity on plasmid occurrences, by profile")
    print("  %-10s %-14s %-14s %-14s %s"
          % ("profile", "R1", "R3", "MOB-recon", "MOB-recon minus R1"))
    for prof in profs:
        bundle = [r for r in all_rows if r[0]["profile"] == prof]
        cells = {}
        for m in ("R1", "R3", "B"):
            h, n = rates(bundle, "plasmid", m)
            cells[m] = (h, n)
        d = (cells["B"][0] / cells["B"][1] - cells["R1"][0] / cells["R1"][1]
             if cells["B"][1] and cells["R1"][1] else float("nan"))
        print("  %-10s %-14s %-14s %-14s %+.3f"
              % (prof,
                 "%d/%d=%.3f" % (cells["R1"][0], cells["R1"][1],
                                 cells["R1"][0] / cells["R1"][1]),
                 "%d/%d=%.3f" % (cells["R3"][0], cells["R3"][1],
                                 cells["R3"][0] / cells["R3"][1]),
                 "%d/%d=%.3f" % (cells["B"][0], cells["B"][1],
                                 cells["B"][0] / cells["B"][1]), d))
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
