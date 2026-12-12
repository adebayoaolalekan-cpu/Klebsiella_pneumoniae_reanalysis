#!/usr/bin/env python3
"""Apply Arm A rules R1, R2 and R3 to the Medugu K. pneumoniae drafts.

Nigerian phase. The rules are the frozen ones, unchanged:

  R1  a plasmid replicon marker anywhere on the same sequence record
  R2  a marker within 1 kb of the gene on that record
  R3  a marker within 10 kb of the gene on that record

One thing differs from the benchmark and it governs how this output may be read.
These are real draft assemblies, so there is no closed genome behind them and no
truth column. Nothing here can be scored correct or incorrect. What this script
produces is each rule's call, and the benchmark supplies what those calls are
worth. Any accuracy number for this collection would be invented.

The decline is kept distinct from a chromosomal call, as in the benchmark: a rule
that reaches no marker has made no plasmid claim, which is not the same as
claiming the gene is chromosomal.

Usage: 25_medugu_arm_a.py [--gene-db resfinder2021] [--all-genes]
"""
import argparse, collections, csv, glob, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
_a = __import__("13_arm_a_score")

RULES = (("R1", None), ("R2", 1000), ("R3", 10000))

TARGETS = {"blactx-m-15", "blakpc-2", "blakpc-3", "blandm-1", "blandm-5",
           "blandm-7", "blaoxa-48", "blaoxa-181"}


def norm(gene):
    return re.sub(r"_\d+$", "", gene).lower()


def read_tsv(path):
    if not (os.path.exists(path) and os.path.getsize(path) > 0):
        return []
    with open(path) as fh:
        return [r for r in csv.DictReader(fh, delimiter="\t") if r.get("SEQUENCE")]


def contig_lengths(fna):
    out, name = {}, None
    with open(fna) as fh:
        for line in fh:
            if line.startswith(">"):
                name = line[1:].split()[0]
                out[name] = 0
            elif name:
                out[name] += len(line.strip())
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gene-db", default="resfinder2021")
    ap.add_argument("--all-genes", action="store_true")
    ap.add_argument("--work", default=os.environ.get("CS_WORKDIR", "."))
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    gdir = os.path.join(args.work, ".cache", "medugu_abricate")
    adir = os.path.join(args.work, ".cache", "medugu_kp")
    out_path = args.out or os.path.join(
        ROOT, "data", "medugu_arm_a_calls_%s%s.csv"
        % (args.gene_db, "_allgenes" if args.all_genes else ""))

    rows = []
    for fna in sorted(glob.glob(os.path.join(adir, "*.fna"))):
        acc = os.path.basename(fna)[:-4]
        clen = contig_lengths(fna)
        genes = read_tsv(os.path.join(gdir, "%s.%s.tsv" % (acc, args.gene_db)))
        marks = read_tsv(os.path.join(gdir, "%s.plasmidfinder.tsv" % acc))
        by_contig = collections.defaultdict(list)
        for m in marks:
            by_contig[m["SEQUENCE"]].append(
                (int(m["START"]), int(m["END"]), m["GENE"]))
        for g in genes:
            gn = norm(g["GENE"])
            if not args.all_genes and gn not in TARGETS:
                continue
            ctg = g["SEQUENCE"]
            a, b = int(g["START"]), int(g["END"])
            on = by_contig.get(ctg, [])
            gaps = sorted((_a.gap(a, b, m0, m1), nm) for m0, m1, nm in on)
            row = dict(accession=acc, gene=gn, contig=ctg,
                       contig_len=clen.get(ctg, ""), gene_start=a, gene_end=b,
                       markers_on_contig=len(on),
                       nearest_marker=gaps[0][1] if gaps else "",
                       nearest_gap=gaps[0][0] if gaps else "")
            for name, win in RULES:
                if not gaps:
                    row[name] = "no_claim"
                elif win is None or gaps[0][0] <= win:
                    row[name] = "plasmid"
                else:
                    row[name] = "no_claim"
            rows.append(row)

    rows.sort(key=lambda r: (r["accession"], r["gene"], r["gene_start"]))
    cols = ["accession", "gene", "contig", "contig_len", "gene_start",
            "gene_end", "markers_on_contig", "nearest_marker", "nearest_gap",
            "R1", "R2", "R3"]
    with open(out_path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)

    # occurrence keys must be unique, as they were made to be in the benchmark
    keys = [(r["accession"], r["gene"], r["contig"], r["gene_start"]) for r in rows]
    assert len(set(keys)) == len(keys), "occurrence keys collide"

    print("database: %s; genes: %s" % (args.gene_db,
          "all acquired" if args.all_genes else "frozen target set"))
    print("occurrences: %d across %d assemblies\n"
          % (len(rows), len({r["accession"] for r in rows})))
    print("%-6s %10s %10s" % ("rule", "plasmid", "no claim"))
    for name, _ in RULES:
        n = sum(1 for r in rows if r[name] == "plasmid")
        print("%-6s %10d %10d" % (name, n, len(rows) - n))
    print("\nby gene, R1 plasmid calls:")
    for gn in sorted({r["gene"] for r in rows}):
        sub = [r for r in rows if r["gene"] == gn]
        print("  %-14s %2d of %2d" % (
            gn, sum(1 for r in sub if r["R1"] == "plasmid"), len(sub)))
    print("\nwrote %s" % os.path.relpath(out_path, ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
