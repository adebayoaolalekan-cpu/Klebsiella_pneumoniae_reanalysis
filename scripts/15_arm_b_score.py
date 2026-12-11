#!/usr/bin/env python3
"""Score MOB-recon (Arm B) against truth, paired with Arm A. Plan steps 7 and 8.

Deliberately reuses Arm A's machinery: the same manifest, the same gene hits from
abricate, the same resolution statuses, the same truth. A paired comparison is
only a comparison if both arms are asked about the same occurrences, so the
resolution status of an occurrence is a property of the degraded assembly and not
of the method being tested.

What differs is only how the plasmid verdict is reached:

  Arm A  a plasmid replicon marker within R1/R2/R3's reach on the same contig
  Arm B  MOB-recon's molecule_type for that contig

MOB-recon answers for every contig it classifies, so where Arm A can decline by
finding no marker, Arm B commits either way. That asymmetry is real and is
reported rather than smoothed over.

Usage: 15_arm_b_score.py --floor 1500 [--settings default]
"""
import argparse, collections, csv, glob, gzip, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
_a = __import__("13_arm_a_score")


def read_mob(path):
    """contig_id -> (molecule_type, primary_cluster, secondary_cluster).

    MOB-recon keeps the whole FASTA header line as contig_id, description and
    all, so its ids read "..._ctg0021 len=93307" where abricate's SEQUENCE is
    just "..._ctg0021". Keying on the first whitespace-delimited token makes the
    two agree. Caught because every molecule_type came back empty rather than
    wrong, which is the failure mode to be grateful for.
    """
    out = {}
    with open(path) as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            cid = (r.get("contig_id") or "").split()[0:1]
            if cid:
                out[cid[0]] = (r.get("molecule_type", ""),
                               r.get("primary_cluster_id", ""),
                               r.get("secondary_cluster_id", ""))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--floor", default="1500")
    ap.add_argument("--settings", default="default")
    ap.add_argument("--work", default=os.environ.get("CS_WORKDIR", "."))
    ap.add_argument("--detect-dir", default=None)
    ap.add_argument("--gene-suffix", default="resfinder")
    ap.add_argument("--out-tag", default=None)
    args = ap.parse_args()

    manifest = _a.load_manifest(args.floor)
    truth = [r for r in csv.DictReader(open(os.path.join(
        ROOT, "data/benchmark_truth.csv")))
        if r["is_target"].strip().lower() in ("true", "1", "yes")]
    kind_of = {r["replicon"]: r["kind"] for r in
               csv.DictReader(open(os.path.join(ROOT, "data/panel_replicons.csv")))}
    by_genome = collections.defaultdict(list)
    for r in truth:
        by_genome[r["genome"]].append(r)

    abr = args.detect_dir or os.path.join(args.work, ".cache",
                                          "abricate_%s" % args.floor)
    mob = os.path.join(args.work, ".cache",
                       "mobrecon_%s_%s" % (args.floor, args.settings))
    reports = sorted(glob.glob(os.path.join(mob, "*.contig_report.txt")))
    cells = [os.path.basename(p)[:-len(".contig_report.txt")] for p in reports]
    print("floor %s, settings %s: %d cells with a MOB-recon report"
          % (args.floor, args.settings, len(cells)))
    if not cells:
        print("nothing scored yet")
        return 1

    rows = []
    for cell in cells:
        genome, profile = cell.split("__")
        genes = _a.read_tsv(os.path.join(abr, "%s.%s.tsv"
                                        % (cell, args.gene_suffix)))
        calls = read_mob(os.path.join(mob, "%s.contig_report.txt" % cell))
        if genes is None:
            continue
        hits = []
        for seq, a, b, g, pid, cov in genes:
            info = manifest.get(seq)
            if info is None:
                continue
            hits.append((seq, a, b, _a.norm(g),
                         _a.places(info, a, b), 1 + len(info[4])))
        for t in by_genome[genome]:
            tg, ts, te = _a.norm(t["gene"]), int(t["start"]), int(t["end"])
            trep = t["replicon_accession"]
            true_plasmid = kind_of.get(trep, t["replicon_kind"]) == "plasmid"
            matched = [h for h in hits
                       if h[3] == tg and any(
                           r == trep and not (e < ts or s > te)
                           for (r, s, e, _how) in h[4])]
            # start and end identify the occurrence; see the note in
            # 13_arm_a_score.py on why gene plus replicon is not unique.
            rec = dict(genome=genome, profile=profile, gene=t["gene"],
                       replicon=trep, start=ts, end=te,
                       true_location="plasmid" if true_plasmid else "chromosome")
            if not matched:
                rec.update(status="not recovered", contig="", n_places=0,
                           mob_molecule="", mob_cluster="", B="")
                rows.append(rec)
                continue
            matched.sort(key=lambda h: h[5])
            seq, a, b, _, pl, nplaces = matched[0]
            status = "resolved" if nplaces == 1 else "copy-ambiguous"
            mol, pc, sc = calls.get(seq, ("", "", ""))
            rec.update(status=status, contig=seq, n_places=nplaces,
                       mob_molecule=mol, mob_cluster=pc)
            if status != "resolved":
                rec["B"] = "copy-ambiguous"
            elif not mol:
                rec["B"] = "not classified"
            else:
                said_plasmid = mol == "plasmid"
                if said_plasmid == true_plasmid:
                    rec["B"] = "correct"
                elif said_plasmid:
                    rec["B"] = "incorrect"
                else:
                    rec["B"] = "no assignment"
            rows.append(rec)

    out = os.path.join(ROOT, "data/arm_b_calls_%s_%s.csv.gz"
                       % (args.out_tag or args.floor, args.settings))
    with gzip.open(out, "wt", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print("wrote %s: %d scored occurrences" % (os.path.basename(out), len(rows)))

    pl = [r for r in rows if r["status"] == "resolved"
          and r["true_location"] == "plasmid"]
    ch = [r for r in rows if r["status"] == "resolved"
          and r["true_location"] == "chromosome"]
    tp = sum(1 for r in pl if r["B"] == "correct")
    fn = sum(1 for r in pl if r["B"] in ("no assignment", "not classified"))
    fp = sum(1 for r in ch if r["B"] == "incorrect")
    tn = sum(1 for r in ch if r["B"] == "correct")
    sens = tp / (tp + fn) if tp + fn else float("nan")
    spec = tn / (tn + fp) if tn + fp else float("nan")
    ppv = tp / (tp + fp) if tp + fp else float("nan")
    print("\nMOB-recon among the resolved (%d plasmid-borne, %d chromosomal)"
          % (len(pl), len(ch)))
    print("  TP %-4d FN %-4d FP %-3d TN %-4d  sensitivity %.3f  specificity %.3f"
          "  PPV %.3f" % (tp, fn, fp, tn, sens, spec, ppv))
    nc = sum(1 for r in rows if r["B"] == "not classified")
    if nc:
        print("  contigs MOB-recon did not classify at all: %d" % nc)
    print("  molecule_type where truth is plasmid:    %s"
          % dict(collections.Counter(r["mob_molecule"] for r in pl)))
    print("  molecule_type where truth is chromosome: %s"
          % dict(collections.Counter(r["mob_molecule"] for r in ch)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
