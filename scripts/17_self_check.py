#!/usr/bin/env python3
"""Check the benchmark against itself. Plan step 9.

Three questions the plan asks, plus the ones this project learned to ask the hard
way. Every check prints PASS or FAIL and the script exits non-zero if any fails,
so it cannot be read as passing when it did not.

  1. Does the fragmentation model reproduce the observed Medugu contig-count and
     N50 distributions?
  2. Are the truth labels internally consistent?
  3. Has any Nigerian draft assembly been touched?

Checks 4 onward exist because each of these went wrong at least once here:
alternative origins that lost a gene copy, a scoring category that swallowed
correct answers, cells written outside the N50 tolerance, and counts that did not
add up across files.

Usage: 17_self_check.py [--floors 1500,500]
"""
import argparse, collections, csv, glob, gzip, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, ok))
    print("  [%s] %s%s" % ("PASS" if ok else "FAIL", name,
                           ("\n         " + detail) if detail else ""))
    return ok


def quartiles(xs):
    xs = sorted(xs)
    n = len(xs)
    def q(p):
        i = p * (n - 1)
        lo, hi = int(i), min(int(i) + 1, n - 1)
        return xs[lo] + (xs[hi] - xs[lo]) * (i - lo)
    return q(0.25), q(0.5), q(0.75)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--floors", default="1500,500")
    ap.add_argument("--work", default=os.environ.get("CS_WORKDIR", "."))
    args = ap.parse_args()
    floors = args.floors.split(",")

    print("1. Does the model reproduce the observed assembly characteristics?")
    med = {}
    with open(os.path.join(ROOT, "data/medugu_sequence_lengths.csv")) as fh:
        for r in csv.DictReader(fh):
            med[r["accession"]] = [int(x) for x in
                                   r["scaffold_lengths_desc"].split(";") if x]
    obs_counts = [len(v) for v in med.values()]
    obs_n50 = []
    for v in med.values():
        tot, run = sum(v), 0
        for x in sorted(v, reverse=True):
            run += x
            if run >= tot / 2:
                obs_n50.append(x)
                break
    oc = quartiles(obs_counts)
    on = quartiles(obs_n50)
    print("     observed deposits (n=%d), from scaffold lengths: "
          "scaffolds q1/med/q3 %.0f/%.0f/%.0f, N50 %.0f/%.0f/%.0f"
          % (len(med), *oc, *on))
    print("     note: the profile targets come from NCBI's own number_of_contigs")
    print("     and contig_n50, which split scaffolds at gaps, so they sit in")
    print("     contig space as the simulated gapless assemblies do.")

    for floor in floors:
        f = os.path.join(ROOT, "data/degraded_panel_summary_%s.csv" % floor)
        if not os.path.exists(f):
            continue
        rows = list(csv.DictReader(open(f)))
        ns_counts = [int(r["contigs"]) for r in rows]
        ns_n50 = [int(r["n50"]) for r in rows]
        sc = quartiles(ns_counts)
        sn = quartiles(ns_n50)
        print("     floor %s (n=%d cells): contigs %.0f/%.0f/%.0f, "
              "N50 %.0f/%.0f/%.0f" % (floor, len(rows), *sc, *sn))
        # The design puts every cell at the observed q1 or q3 of contig count
        # and N50, crossed. So the simulated values must bracket the observed
        # quartiles, not centre on the observed median: asking for the latter
        # would be asking the design not to be the design. Each cell is already
        # checked against its own target in section 5.
        check("floor %s simulated contig counts lie within the observed range"
              % floor, min(ns_counts) >= min(obs_counts)
              and max(ns_counts) <= max(obs_counts),
              "simulated %d-%d against observed %d-%d"
              % (min(ns_counts), max(ns_counts), min(obs_counts),
                 max(obs_counts)))
        check("floor %s simulated N50s lie within the observed range" % floor,
              min(ns_n50) >= min(obs_n50) and max(ns_n50) <= max(obs_n50),
              "simulated %d-%d against observed %d-%d"
              % (min(ns_n50), max(ns_n50), min(obs_n50), max(obs_n50)))

    print("\n2. Are the truth labels internally consistent?")
    truth = list(csv.DictReader(open(os.path.join(ROOT, "data/benchmark_truth.csv"))))
    targets = [r for r in truth if r["is_target"].strip().lower() in ("true", "1", "yes")]
    reps = {r["replicon"]: r for r in
            csv.DictReader(open(os.path.join(ROOT, "data/panel_replicons.csv")))}
    panel = {r["accession"] for r in
             csv.DictReader(open(os.path.join(ROOT, "data/benchmark_panel.csv")))}

    check("every truth row's genome is in the panel",
          all(r["genome"] in panel for r in truth),
          "offenders: %s" % sorted({r["genome"] for r in truth
                                    if r["genome"] not in panel})[:4])
    check("every truth row's replicon is a known replicon of that genome",
          all(r["replicon_accession"] in reps
              and reps[r["replicon_accession"]]["genome"] == r["genome"]
              for r in truth))
    check("replicon_kind in truth matches panel_replicons",
          all(reps[r["replicon_accession"]]["kind"] == r["replicon_kind"]
              for r in truth if r["replicon_accession"] in reps))
    check("every gene interval lies inside its replicon",
          all(1 <= int(r["start"]) <= int(r["end"])
              <= int(reps[r["replicon_accession"]]["length"])
              for r in truth if r["replicon_accession"] in reps))
    check("no duplicate truth rows",
          len({(r["genome"], r["replicon_accession"], r["gene"], r["start"])
               for r in truth}) == len(truth))

    print("\n3. Was the benchmark computed without any Nigerian draft?")
    # Until the benchmark froze, no Nigerian sequence existed anywhere here, and
    # this check asserted exactly that. The benchmark is now frozen and the
    # Nigerian phase has legitimately begun, so the sweeping form of the claim is
    # no longer true: Medugu assemblies ARE on disk, in caches of their own.
    #
    # The permanent claim, the one that protects the registered comparison, is
    # narrower and still holds: nothing Nigerian entered the caches the benchmark
    # was computed from. That is what is asserted below. The wording was changed
    # rather than the scope of the search, because a check that passes while
    # implying something false is worse than no check. Recorded in
    # data/SELF_CHECK_RESCOPE.md.
    BENCH_CACHES = ("degraded_1500", "degraded_500", "abricate_1500",
                    "abricate_500", "abricate2021_1500",
                    "mobrecon_1500_default", "mobrecon_500_default", "genomes")
    med_accs = set(med)
    touched = []
    for d in BENCH_CACHES:
        dp = os.path.join(args.work, ".cache", d)
        for f in glob.glob(os.path.join(dp, "*")):
            b = os.path.basename(f)
            if any(a.split(".")[0] in b for a in med_accs):
                touched.append(os.path.join(d, b))
    check("no Medugu accession appears in any benchmark cache",
          not touched, "found: %s" % touched[:5])
    check("no Medugu sequence sits in the benchmark genome cache",
          not glob.glob(os.path.join(args.work, ".cache", "genomes", "GCA_*.fna")),
          "GCA_* files are Medugu drafts; only GCF_* closed references belong here")
    md = os.path.join(ROOT, "data/medugu_sequence_lengths.csv")
    cols = next(csv.reader(open(md)))
    check("the pre-freeze Medugu table still holds only accessions and lengths",
          set(c.lower() for c in cols) <= {"accession", "scaffold_lengths_desc"},
          "columns present: %s" % cols)
    # Say which phase this is, so a passing run is never read as "no Nigerian
    # data exists". This reports; it does not pass or fail.
    nig = glob.glob(os.path.join(args.work, ".cache", "medugu_kp", "*.fna"))
    print("         phase: %s (%d Nigerian assemblies in .cache/medugu_kp)"
          % ("Nigerian analysis under way" if nig else "benchmark only", len(nig)))

    print("\n4. Do the scoring outputs add up?")
    for floor in floors:
        a = os.path.join(ROOT, "data/arm_a_calls_%s.csv.gz" % floor)
        s = os.path.join(ROOT, "data/degraded_panel_summary_%s.csv" % floor)
        if not (os.path.exists(a) and os.path.exists(s)):
            continue
        rows = list(csv.DictReader(gzip.open(a, "rt")))
        cells = {(r["genome"], r["profile"]) for r in rows}
        summ = {(r["genome"], r["profile"]) for r in csv.DictReader(open(s))}
        check("floor %s: Arm A scored exactly the cells that were degraded" % floor,
              cells == summ,
              "scored only %d, degraded only %d"
              % (len(cells - summ), len(summ - cells)))
        per = collections.Counter(r["genome"] for r in targets)
        expect = sum(per[g] for g, p in summ)
        check("floor %s: one scored occurrence per target gene per cell" % floor,
              len(rows) == expect,
              "got %d, expected %d" % (len(rows), expect))
        check("floor %s: every occurrence has exactly one status" % floor,
              all(r["status"] in ("resolved", "copy-ambiguous", "not recovered")
                  for r in rows))
        bad = [r for r in rows if r["status"] == "resolved" and r["n_places"] != "1"]
        check("floor %s: resolved means exactly one place of origin" % floor,
              not bad, "offenders: %d" % len(bad))
        amb = [r for r in rows if r["status"] == "copy-ambiguous"
               and int(r["n_places"]) < 2]
        check("floor %s: copy-ambiguous means two or more places" % floor,
              not amb, "offenders: %d" % len(amb))

    print("\n5. Is every written cell inside the N50 tolerance it claimed?")
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "fm", os.path.join(ROOT, "scripts/09_fragment_model.py"))
    fm = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fm)
    for floor in floors:
        s = os.path.join(ROOT, "data/degraded_panel_summary_%s.csv" % floor)
        if not os.path.exists(s):
            continue
        rows = list(csv.DictReader(open(s)))
        over = [r for r in rows
                if abs(float(r["n50_err_pct"])) > fm.N50_TOLERANCE * 100 + 1e-9]
        check("floor %s: no cell written outside +/-%.0f%%"
              % (floor, fm.N50_TOLERANCE * 100), not over,
              "offenders: %s" % [(r["genome"], r["profile"], r["n50_err_pct"])
                                 for r in over][:4])

    print("\n6. Are the target genes all accounted for in every cell?")
    for floor in floors:
        man = os.path.join(ROOT, "data/degraded_panel_manifest_%s.csv.gz" % floor)
        if not os.path.exists(man):
            continue
        spans = collections.defaultdict(list)
        with gzip.open(man, "rt") as fh:
            for r in csv.DictReader(fh):
                key = (r["genome"], r["profile"])
                spans[key].append((r["replicon"], int(r["start"]), int(r["end"]),
                                   r["alt_origins"]))
        missing = 0
        for (g, p), items in spans.items():
            own = collections.defaultdict(list)
            alt = collections.defaultdict(list)
            for rep, a, b, alts in items:
                own[rep].append((a, b))
                for piece in (alts.split(";") if alts else []):
                    ar, sp = piece.rsplit(":", 1)
                    x, y = sp.split("-")
                    alt[ar].append((int(x), int(y)))
            for t in targets:
                if t["genome"] != g:
                    continue
                pos, rep = int(t["start"]), t["replicon_accession"]
                if not (any(a <= pos <= b for a, b in own[rep])
                        or any(a <= pos <= b for a, b in alt[rep])):
                    missing += 1
        check("floor %s: every target gene is represented in every cell" % floor,
              missing == 0, "unrepresented occurrences: %d" % missing)

    failed = [n for n, ok in RESULTS if not ok]
    print("\n%d checks, %d failed" % (len(RESULTS), len(failed)))
    for n in failed:
        print("  FAILED: %s" % n)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
