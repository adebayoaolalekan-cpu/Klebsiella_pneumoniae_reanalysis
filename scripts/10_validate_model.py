#!/usr/bin/env python3
"""Validate the fragmentation model on closed genomes it was not tuned on.

For each genome: assemble simulated reads with the same ART and SKESA settings
the pilot used, then ask three questions of the model.

  1. Does component A predict the right amount of collapse, when the real
     collapse is separated from sequence genuinely missing from the assembly?
     The pilot over-collapsed by 38 percent on one genome. One genome cannot
     say whether that is the thresholds or that genome's repeat architecture.
  2. Can B1 reach the real N50 at the real contig count, within tolerance?
  3. Does the recalibrated B2 reproduce the real short-contig tail?

Usage:
  10_validate_model.py <ref.fna> <assembly.fa> [--tail-pool FILE]

Reads nothing from the Nigerian assemblies. Closed references only.
"""
import argparse, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
_model = __import__("09_fragment_model")
read_fasta = _model.read_fasta
self_hsps = _model.self_hsps
component_a = _model.component_a
fit = _model.fit
n50 = _model.n50
load_tail_pool = _model.load_tail_pool
MIN_REPEAT_BP = _model.MIN_REPEAT_BP
N50_TOLERANCE = _model.N50_TOLERANCE


def align_back(ref_path, asm_path):
    """Reference bases covered by at least one assembly alignment.

    Separates the assembly's total shortfall against the reference into
    sequence genuinely absent and sequence present but collapsed, which is
    what makes the collapse figure comparable with component A's.
    """
    with tempfile.TemporaryDirectory() as tmp:
        db = os.path.join(tmp, "ref")
        subprocess.run(["makeblastdb", "-in", ref_path, "-dbtype", "nucl",
                        "-out", db], check=True, stdout=subprocess.DEVNULL)
        out = subprocess.run(
            ["blastn", "-query", asm_path, "-db", db, "-outfmt",
             "6 sseqid sstart send length pident", "-evalue", "1e-20",
             "-perc_identity", "95", "-num_threads", "2"],
            check=True, capture_output=True, text=True).stdout
    cov = {}
    for line in out.splitlines():
        f = line.split("\t")
        if not f or len(f) < 5:
            continue
        s, a, b = f[0], int(f[1]), int(f[2])
        if a > b:
            a, b = b, a
        cov.setdefault(s, []).append((a, b))
    covered = {}
    for s, spans in cov.items():
        spans.sort()
        total, cur_a, cur_b = 0, None, None
        for a, b in spans:
            if cur_a is None:
                cur_a, cur_b = a, b
            elif a <= cur_b + 1:
                cur_b = max(cur_b, b)
            else:
                total += cur_b - cur_a + 1
                cur_a, cur_b = a, b
        if cur_a is not None:
            total += cur_b - cur_a + 1
        covered[s] = total
    return covered


def tail_profile(lengths, span):
    return {
        "n": len(lengths),
        "u1k": sum(1 for x in lengths if x < 1000),
        "u5k": sum(1 for x in lengths if x < 5000),
        "u10k": sum(1 for x in lengths if x < 10000),
        "bp10k_pct": sum(x for x in lengths if x < 10000) / span * 100,
        "median": sorted(lengths)[len(lengths) // 2],
        "n50": n50(lengths)[0],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ref")
    ap.add_argument("assembly")
    ap.add_argument("--tail-pool")
    ap.add_argument("--seeds", type=int, default=5)
    args = ap.parse_args()

    ref = read_fasta(args.ref)
    asm = read_fasta(args.assembly)
    ref_span = sum(len(s) for s in ref.values())
    asm_lens = [len(s) for s in asm.values()]
    asm_span = sum(asm_lens)
    real = tail_profile(asm_lens, asm_span)

    print("reference: %d replicons, %d bp" % (len(ref), ref_span))
    print("assembly:  %d contigs, %d bp, N50 %d, median %d"
          % (real["n"], asm_span, real["n50"], real["median"]))

    covered = align_back(args.ref, args.assembly)
    cov_total = sum(covered.get(k, 0) for k in ref)
    absent = ref_span - cov_total
    deficit = ref_span - asm_span
    collapse_real = deficit - absent
    print("\nreference bases covered by the assembly: %d (%.2f%%)"
          % (cov_total, cov_total / ref_span * 100))
    print("total deficit %d bp = genuinely absent %d + collapsed %d"
          % (deficit, absent, collapse_real))

    hsps = self_hsps(args.ref)
    a_contigs = component_a(ref, hsps, MIN_REPEAT_BP)
    a_span = sum(c["length"] for c in a_contigs)
    collapse_model = ref_span - a_span
    print("component A: %d contigs, collapsed %d bp, N50 %d"
          % (len(a_contigs), collapse_model,
             n50([c["length"] for c in a_contigs])[0]))
    if collapse_real > 0:
        err = (collapse_model - collapse_real) / collapse_real * 100
        print("collapse: model %d vs real %d, %+.1f%%"
              % (collapse_model, collapse_real, err))

    pool = load_tail_pool(args.tail_pool)
    print("\nB1 fit to the real contig count and N50, per seed:")
    errs, counts = [], []
    sim = None
    for seed in range(1, args.seeds + 1):
        _, nb, contigs, got = fit(ref, hsps, real["n"], real["n50"], seed,
                                  tail_pool=pool)
        e = (got - real["n50"]) / real["n50"] * 100
        errs.append(e)
        counts.append(len(contigs))
        if seed == 1:
            sim = [c["length"] for c in contigs]
        flag = "" if len(contigs) == real["n"] else "  COUNT MISSED"
        print("  seed %d: %2d breaks -> %d contigs, N50 %d (%+.1f%%)%s"
              % (seed, nb, len(contigs), got, e, flag))
    n50_ok = max(abs(e) for e in errs) <= N50_TOLERANCE * 100
    print("  N50 range %+.1f%% to %+.1f%%, tolerance +/-%.0f%%: %s"
          % (min(errs), max(errs), N50_TOLERANCE * 100,
             "within" if n50_ok else "OUTSIDE"))
    count_ok = all(c == real["n"] for c in counts)
    if not count_ok:
        print("  contig count %d to %d against the target %d: B1 alone already"
              % (min(counts), max(counts), real["n"]))
        print("  exceeds the budget, so B2 never runs and the count overshoots.")
        print("  The two targets are not jointly reachable on this genome.")
    ok = n50_ok and count_ok

    model = tail_profile(sim, sum(sim))
    print("\ntail, model against real:")
    print("  %-22s %6s %6s %6s %6s %9s" % ("", "<1kb", "<5kb", "<10kb",
                                           "bp<10k", "median"))
    for name, p in (("model", model), ("real", real)):
        print("  %-22s %6d %6d %6d %5.1f%% %9d"
              % (name, p["u1k"], p["u5k"], p["u10k"], p["bp10k_pct"],
                 p["median"]))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
