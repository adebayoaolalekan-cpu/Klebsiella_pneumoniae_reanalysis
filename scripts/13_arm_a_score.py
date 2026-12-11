#!/usr/bin/env python3
"""Apply Arm A rules R1, R2 and R3 to the degraded panel and score against truth.

Plan step 6, second half.

The rules, as the publication applies them: a resistance gene is called
plasmid-borne when a plasmid replicon marker sits

  R1  anywhere on the same sequence record
  R2  within 1 kb of it on that record
  R3  within 10 kb of it on that record

Scoring has to respect something the degradation makes unavoidable. A contig that
represents a collapsed repeat family stands for two or more places in the closed
genome at once, so a gene found on it may correspond to several true occurrences,
and those occurrences can differ in whether they sit on a plasmid. Scoring such a
hit as one correct or incorrect call would be a fabrication either way, so it is
scored copy-ambiguous and kept out of the correct and incorrect counts. The
numbers would look better if these were forced into a call; they would also be
wrong.

Resolution status per true occurrence:
  resolved         recovered on a contig standing for exactly one place
  copy-ambiguous   recovered only on a contig standing for several places
  not recovered    no gene hit maps to it

Call per occurrence, for each rule, among the resolved:
  correct        rule's plasmid/not-plasmid verdict matches the truth
  incorrect      it does not
  no assignment  the rule reaches no marker, so it makes no plasmid claim

A chromosomal gene with no marker in reach is a correct decline, not a failure to
assign: the rule is asked whether the gene is plasmid-borne and rightly says no.
That distinction was got wrong once in this project and is kept explicit here.

Usage: 13_arm_a_score.py --floor 1500
"""
import argparse, collections, csv, gzip, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RULES = (("R1", None), ("R2", 1000), ("R3", 10000))


def norm(gene):
    """abricate suffixes an allele index; the truth table does not."""
    return re.sub(r"_\d+$", "", gene).lower()


def load_manifest(floor):
    """contig -> (replicon, start, end, kind, [(replicon, start, end), ...])."""
    out = {}
    path = os.path.join(ROOT, "data/degraded_panel_manifest_%s.csv.gz" % floor)
    with gzip.open(path, "rt") as fh:
        for r in csv.DictReader(fh):
            alts = []
            if r["alt_origins"]:
                for piece in r["alt_origins"].split(";"):
                    rep, span = piece.rsplit(":", 1)
                    a, b = span.split("-")
                    alts.append((rep, int(a), int(b)))
            out[r["contig"]] = (r["replicon"], int(r["start"]), int(r["end"]),
                                r["kind"], alts)
    return out


def read_tsv(path):
    if not (os.path.exists(path) and os.path.getsize(path) > 0):
        return None
    rows = []
    with open(path) as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            if not r.get("SEQUENCE"):
                continue
            rows.append((r["SEQUENCE"], int(r["START"]), int(r["END"]),
                         r["GENE"], float(r["%IDENTITY"]),
                         float(r["%COVERAGE"])))
    return rows


def gap(a, b, m0, m1):
    """Bases between two intervals on one contig; 0 when they touch or overlap."""
    if not (m1 < a or m0 > b):
        return 0
    return a - m1 - 1 if m1 < a else m0 - b - 1


def places(contig_info, hit_start, hit_end):
    """Every closed-genome interval a contig hit could have come from.

    The primary origin is exact: the contig is a literal substring of that
    replicon, so a hit at contig offset p came from cs + p - 1.

    An alternative origin is not. component_a records each member of a collapsed
    repeat family as the same length at its own start, which assumes the copies
    are co-extensive and co-oriented. They are not: in GCF_001644765.1 three
    copies of blaOXA-181 sit in one four-member family whose members are offset
    from each other by over a kilobase, so offset arithmetic put one copy 1,473 bp
    from where it is. The HSP that linked the members carries the true
    correspondence and repeat_families discards it when merging intervals.

    So an alternative origin contributes its whole interval rather than an
    offset-mapped point. That is coarser and it is what is actually known: the
    contig stands for that region of that replicon. It costs nothing in scoring,
    because R1 to R3 compare gene and marker positions on the contig, never in
    replicon coordinates.
    """
    rep, cs, ce, kind, alts = contig_info
    out = [(rep, cs + hit_start - 1, cs + hit_end - 1, "exact")]
    for (ar, aa, ab) in alts:
        out.append((ar, aa, ab, "window"))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--floor", default="1500")
    ap.add_argument("--work", default=os.environ.get("CS_WORKDIR", "."))
    ap.add_argument("--detect-dir", default=None,
                    help="directory of abricate output to score; defaults to "
                         "abricate_<floor>. Used to re-score with another "
                         "ResFinder version.")
    ap.add_argument("--gene-suffix", default="resfinder",
                    help="the database name in the gene TSV file names")
    ap.add_argument("--out-tag", default=None,
                    help="suffix for the output file; defaults to the floor")
    args = ap.parse_args()

    manifest = load_manifest(args.floor)
    truth = [r for r in csv.DictReader(open(os.path.join(
        ROOT, "data/benchmark_truth.csv")))
        if r["is_target"].strip().lower() in ("true", "1", "yes")]
    kind_of = {}
    for r in csv.DictReader(open(os.path.join(ROOT, "data/panel_replicons.csv"))):
        kind_of[r["replicon"]] = r["kind"]

    truth_by_genome = collections.defaultdict(list)
    for r in truth:
        truth_by_genome[r["genome"]].append(r)

    abr = args.detect_dir or os.path.join(args.work, ".cache",
                                          "abricate_%s" % args.floor)
    marks_dir = os.path.join(args.work, ".cache", "abricate_%s" % args.floor)
    deg = os.path.join(args.work, ".cache", "degraded_%s" % args.floor)
    cells = sorted(os.path.basename(p)[:-4]
                   for p in __import__("glob").glob(os.path.join(deg, "*.fna")))
    print("floor %s bp: %d cells, %d contigs in manifest, %d target occurrences"
          % (args.floor, len(cells), len(manifest), len(truth)))

    rows, skipped = [], []
    for cell in cells:
        genome, profile = cell.split("__")
        genes = read_tsv(os.path.join(abr, "%s.%s.tsv"
                                      % (cell, args.gene_suffix)))
        # PlasmidFinder is unchanged between the two ResFinder versions, so the
        # replicon markers always come from the primary detection directory.
        marks = read_tsv(os.path.join(marks_dir, "%s.plasmidfinder.tsv" % cell))
        if genes is None or marks is None:
            skipped.append(cell)
            continue
        by_contig_marks = collections.defaultdict(list)
        for seq, a, b, g, pid, cov in marks:
            by_contig_marks[seq].append((a, b, g))

        # map every gene hit to the closed-genome places it could stand for
        hits = []
        for seq, a, b, g, pid, cov in genes:
            info = manifest.get(seq)
            if info is None:
                continue
            hits.append((seq, a, b, norm(g), places(info, a, b),
                         1 + len(info[4])))

        for t in truth_by_genome[genome]:
            tg, ts, te = norm(t["gene"]), int(t["start"]), int(t["end"])
            trep = t["replicon_accession"]
            true_plasmid = kind_of.get(trep, t["replicon_kind"]) == "plasmid"
            matched = [h for h in hits
                       if h[3] == tg and any(
                           r == trep and not (e < ts or s > te)
                           for (r, s, e, _how) in h[4])]
            if not matched:
                rows.append(dict(genome=genome, profile=profile, gene=t["gene"],
                                 replicon=trep, start=ts, end=te,
                                 true_location="plasmid" if true_plasmid
                                 else "chromosome",
                                 status="not recovered", contig="",
                                 n_places=0, **{r: "" for r, _ in RULES}))
                continue
            # prefer a hit that stands for exactly one place
            matched.sort(key=lambda h: h[5])
            seq, a, b, _, pl, nplaces = matched[0]
            status = "resolved" if nplaces == 1 else "copy-ambiguous"
            # start and end identify the occurrence: a gene can occur several
            # times on one replicon (blaOXA-181 three times on one chromosome
            # here), so genome+profile+gene+replicon is not unique and keying on
            # it silently merges occurrences.
            rec = dict(genome=genome, profile=profile, gene=t["gene"],
                       replicon=trep, start=ts, end=te,
                       true_location="plasmid" if true_plasmid else "chromosome",
                       status=status, contig=seq, n_places=nplaces)
            for rname, window in RULES:
                near = [m for m in by_contig_marks.get(seq, [])
                        if window is None or gap(a, b, m[0], m[1]) <= window]
                said_plasmid = bool(near)
                if status != "resolved":
                    rec[rname] = "copy-ambiguous"
                elif said_plasmid == true_plasmid:
                    rec[rname] = "correct"
                elif said_plasmid and not true_plasmid:
                    rec[rname] = "incorrect"
                else:
                    rec[rname] = "no assignment"
            rows.append(rec)

    out = os.path.join(ROOT, "data/arm_a_calls_%s.csv.gz"
                       % (args.out_tag or args.floor))
    with gzip.open(out, "wt", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print("wrote %s: %d scored occurrences" % (os.path.basename(out), len(rows)))
    if skipped:
        print("cells with no abricate output yet: %d (%s...)"
              % (len(skipped), ", ".join(skipped[:3])))

    # Never print a single "correct" rate: it would merge correct plasmid calls
    # with correct declines on chromosomal genes, which answer different
    # questions. Split by true location and give the confusion matrix.
    sts = ["resolved", "copy-ambiguous", "not recovered"]
    print("\nresolution status by true location")
    print("  %-11s %10s %16s %15s %8s" % ("", *sts, "total"))
    for loc in ("plasmid", "chromosome"):
        n = [sum(1 for r in rows if r["true_location"] == loc
                 and r["status"] == st) for st in sts]
        print("  %-11s %10d %16d %15d %8d" % (loc, *n, sum(n)))

    pl = [r for r in rows if r["status"] == "resolved"
          and r["true_location"] == "plasmid"]
    ch = [r for r in rows if r["status"] == "resolved"
          and r["true_location"] == "chromosome"]
    print("\nrule performance among the resolved "
          "(%d plasmid-borne, %d chromosomal)" % (len(pl), len(ch)))
    for rname, _ in RULES:
        tp = sum(1 for r in pl if r[rname] == "correct")
        fn = sum(1 for r in pl if r[rname] == "no assignment")
        fp = sum(1 for r in ch if r[rname] == "incorrect")
        tn = sum(1 for r in ch if r[rname] == "correct")
        sens = tp / (tp + fn) if tp + fn else float("nan")
        spec = tn / (tn + fp) if tn + fp else float("nan")
        ppv = tp / (tp + fp) if tp + fp else float("nan")
        print("  %s  TP %-4d FN %-4d FP %-3d TN %-4d  sensitivity %.3f  "
              "specificity %.3f  PPV %.3f" % (rname, tp, fn, fp, tn,
                                              sens, spec, ppv))
    if len(ch) < 40:
        print("  Specificity rests on only %d resolved chromosomal occurrences; "
              "it is weakly estimated." % len(ch))
    return 0


if __name__ == "__main__":
    sys.exit(main())
