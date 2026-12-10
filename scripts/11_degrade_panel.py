#!/usr/bin/env python3
"""Degrade every panel genome to all four target profiles, with a fixed seed.

Plan step 5. Each degraded assembly keeps a record of which true replicon each
contig came from, which is the truth both arms are scored against.

Two things the validation work requires of this step:

  1. The contig-count and N50 targets are not jointly reachable on every genome.
     Component A's contig count plus the interior breaks the N50 needs can
     already exceed the count budget, in which case B2 never runs and the count
     overshoots. GCF_023920325.1 showed this at its own real assembly's targets.
     This script asserts the condition per genome and per profile and reports
     every failure rather than assuming none.
  2. A contig that represents a collapsed repeat family carries alternative
     origins. Those are written to the manifest, because a gene inside such a
     contig is genuinely copy-ambiguous and scoring it as a single location
     would be wrong.

Usage: 11_degrade_panel.py [--seed 42] [--out-dir DIR]
"""
import argparse, collections, csv, gzip, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
_m = __import__("09_fragment_model")

PROFILES = [
    ("Clo_Nlo", 175, 151653),
    ("Clo_Nhi", 175, 281174),
    ("Chi_Nlo", 298, 151653),
    ("Chi_Nhi", 298, 281174),
]


def hsp_cache(path, acc, cache_dir):
    """blastn self-alignment, cached so a re-run costs nothing."""
    f = os.path.join(cache_dir, acc + ".hsps.tsv")
    if os.path.exists(f) and os.path.getsize(f) > 0:
        out = []
        with open(f) as h:
            for line in h:
                q, qa, qb, s, sa, sb, al = line.rstrip("\n").split("\t")
                out.append((q, int(qa), int(qb), s, int(sa), int(sb), int(al)))
        return out
    hsps = _m.self_hsps(path)
    os.makedirs(cache_dir, exist_ok=True)
    with open(f, "w") as h:
        for t in hsps:
            h.write("\t".join(str(x) for x in t) + "\n")
    return hsps


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--min-repeat", type=int, default=_m.MIN_REPEAT_BP)
    ap.add_argument("--tag", default=None,
                    help="suffix for the output data files; defaults to the "
                         "repeat floor, so the two floors never overwrite")
    ap.add_argument("--dry-run", action="store_true",
                    help="report reachability only; write nothing")
    ap.add_argument("--genome-dir",
                    default=os.path.join(os.environ.get("CS_WORKDIR", "."),
                                         ".cache", "genomes"))
    ap.add_argument("--out-dir", default=None)
    ap.add_argument("--cache-dir",
                    default=os.path.join(os.environ.get("CS_WORKDIR", "."),
                                         ".cache", "hsps"))
    args = ap.parse_args()
    tag = args.tag or str(args.min_repeat)

    panel = [r["accession"] for r in
             csv.DictReader(open(os.path.join(ROOT, "data/benchmark_panel.csv")))]
    pool = _m.load_tail_pool(os.path.join(ROOT, "data/medugu_tail_pool.txt"))
    out_dir = args.out_dir or os.path.join(
        os.environ.get("CS_WORKDIR", "."), ".cache", "degraded_%s" % tag)
    os.makedirs(out_dir, exist_ok=True)
    print("panel: %d genomes, %d profiles, seed %d, min repeat %d bp, "
          "tail pool %d lengths"
          % (len(panel), len(PROFILES), args.seed, args.min_repeat, len(pool)))

    manifest = gzip.open(os.path.join(
        ROOT, "data/degraded_panel_manifest_%s.csv.gz" % tag), "wt", newline="")
    w = csv.writer(manifest)
    w.writerow(["genome", "profile", "contig", "length", "kind", "replicon",
                "start", "end", "n_alt_origins", "alt_origins"])

    fails, rows, summary = [], 0, []
    for gi, acc in enumerate(panel, 1):
        fna = os.path.join(args.genome_dir, acc + ".fna")
        if not os.path.exists(fna):
            fails.append((acc, "-", "reference FASTA absent"))
            continue
        seqs = _m.read_fasta(fna)
        hsps = hsp_cache(fna, acc, args.cache_dir)
        a_contigs = _m.component_a(seqs, hsps, args.min_repeat)
        print("[%2d/%d] %-18s %d replicons, %d component-A contigs"
              % (gi, len(panel), acc, len(seqs), len(a_contigs)), flush=True)

        for pname, target_n, target_n50 in PROFILES:
            if len(a_contigs) > target_n:
                fails.append((acc, pname,
                              "component A alone gives %d contigs, over the "
                              "budget of %d" % (len(a_contigs), target_n)))
                continue
            err, nb, contigs, got = _m.fit(seqs, hsps, target_n, target_n50,
                                           args.seed, tail_pool=pool,
                                           min_repeat=args.min_repeat)
            n50_err = (got - target_n50) / target_n50
            if len(contigs) != target_n:
                fails.append((acc, pname,
                              "count %d against target %d after %d breaks; the "
                              "two targets are not jointly reachable"
                              % (len(contigs), target_n, nb)))
                continue
            if abs(n50_err) > _m.N50_TOLERANCE:
                fails.append((acc, pname, "N50 %d against target %d, %+.1f%%, "
                              "outside tolerance"
                              % (got, target_n50, n50_err * 100)))
                continue

            if args.dry_run:
                summary.append(dict(
                    genome=acc, profile=pname, breaks=nb, contigs=len(contigs),
                    n50=got, n50_err_pct=round(n50_err * 100, 2),
                    span=sum(c["length"] for c in contigs),
                    collapsed=sum(len(s) for s in seqs.values())
                              - sum(c["length"] for c in a_contigs),
                    with_alts=sum(1 for c in contigs if c["alts"]),
                    unique=0, repeat=0, background=0))
                continue
            out = os.path.join(out_dir, "%s__%s.fna" % (acc, pname))
            with open(out, "w") as fh:
                for i, c in enumerate(sorted(contigs, key=lambda x: -x["length"]), 1):
                    cid = "%s_%s_ctg%04d" % (acc, pname, i)
                    seq = seqs[c["replicon"]][c["start"] - 1:c["end"]]
                    fh.write(">%s len=%d\n" % (cid, len(seq)))
                    for j in range(0, len(seq), 70):
                        fh.write(seq[j:j + 70] + "\n")
                    alts = c["alts"]
                    w.writerow([acc, pname, cid, c["length"], c["kind"],
                                c["replicon"], c["start"], c["end"], len(alts),
                                ";".join("%s:%d-%d" % t for t in alts)])
                    rows += 1
            kinds = collections.Counter(c["kind"] for c in contigs)
            summary.append(dict(
                genome=acc, profile=pname, breaks=nb, contigs=len(contigs),
                n50=got, n50_err_pct=round(n50_err * 100, 2),
                span=sum(c["length"] for c in contigs),
                collapsed=sum(len(s) for s in seqs.values())
                          - sum(c["length"] for c in a_contigs),
                with_alts=sum(1 for c in contigs if c["alts"]),
                unique=kinds.get("unique", 0), repeat=kinds.get("repeat", 0),
                background=kinds.get("background", 0)))
    manifest.close()

    if args.dry_run:
        print("\nDRY RUN: %d of %d cells reachable at min repeat %d bp"
              % (len(summary), len(panel) * len(PROFILES), args.min_repeat))
        for pname, tn, tn50 in PROFILES:
            n = sum(1 for s in summary if s["profile"] == pname)
            print("  %-8s %2d/%d" % (pname, n, len(panel)))
        if fails:
            print("  failures: %d" % len(fails))
            for acc, pname, why in fails:
                print("    %-18s %-8s %s" % (acc, pname, why))
        return 1 if fails else 0

    with open(os.path.join(ROOT, "data/degraded_panel_summary_%s.csv" % tag),
              "w", newline="") as fh:
        ww = csv.DictWriter(fh, fieldnames=list(summary[0]))
        ww.writeheader()
        ww.writerows(summary)

    print("\ndegraded assemblies written: %d" % len(summary))
    print("manifest rows (contigs with a true origin): %d" % rows)
    print("contigs carrying alternative origins: %d"
          % sum(s["with_alts"] for s in summary))
    done = collections.Counter(s["profile"] for s in summary)
    for pname, tn, tn50 in PROFILES:
        got = [s["n50_err_pct"] for s in summary if s["profile"] == pname]
        if got:
            print("  %-8s %2d/%d genomes, N50 error %+.1f%% to %+.1f%%"
                  % (pname, done[pname], len(panel), min(got), max(got)))
        else:
            print("  %-8s 0/%d genomes" % (pname, len(panel)))

    if fails:
        print("\nFAILURES (%d):" % len(fails))
        for acc, pname, why in fails:
            print("  %-18s %-8s %s" % (acc, pname, why))
    else:
        print("\nno genome or profile failed; all targets jointly reachable")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
