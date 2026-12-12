#!/usr/bin/env python3
"""Measure gene-to-replicon co-location in any cohort of draft assemblies.

Exploratory, post hoc, and outside the registered protocol. It answers one
question the registered analysis raised but cannot settle: is Arm A's silence in
the Medugu collection a property of that deposit's assembly pipeline or of those
16 isolates?

The statistic is the one that decides whether R1 can fire at all: the share of
contigs carrying an acquired resistance gene that also carry a plasmid replicon
marker. Measured identically on every cohort, with the same databases and the
same abricate settings as the frozen protocol.

Reference values already in hand:
  Medugu K. pneumoniae, 16 assemblies      0 of 163 gene-bearing contigs
  simulated panel at 1500 bp, 114 cells    152 of 1024 (14.8 percent)

The Medugu deposit is BioProject PRJNA952997, assembled with CLC Genomics
Workbench 21.0.4 from Illumina MiSeq reads. Two cohorts separate the two
explanations:

  same deposit, other species   tests whether it is those 16 isolates
  other deposits, same species  tests whether it is that pipeline

Neither cohort is clean on its own. The first changes species along with the
isolates; the second changes deposit, pipeline and isolates together. Read
jointly they still discriminate, because the explanations predict opposite
patterns.

Usage: 29_colocation_cohort.py --accessions FILE --tag NAME [--call] [--stat]
"""
import argparse, collections, csv, glob, gzip, os, re, statistics as st
import subprocess, sys, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGETS = {"blactx-m-15", "blakpc-2", "blakpc-3", "blandm-1", "blandm-5",
           "blandm-7", "blaoxa-48", "blaoxa-181"}


def norm(g):
    return re.sub(r"_\d+$", "", g).lower()


def rd(p):
    if not (os.path.exists(p) and os.path.getsize(p) > 0):
        return []
    with open(p) as fh:
        return [r for r in csv.DictReader(fh, delimiter="\t") if r.get("SEQUENCE")]


def download(accs, dst):
    os.makedirs(dst, exist_ok=True)
    ok = fail = 0
    for acc in accs:
        out = os.path.join(dst, acc + ".fna")
        if os.path.exists(out) and os.path.getsize(out) > 500_000:
            ok += 1
            continue
        p, num = acc.split("_")[0], acc.split("_")[1].split(".")[0]
        base = "https://ftp.ncbi.nlm.nih.gov/genomes/all/%s/%s/%s/%s/" % (
            p, num[0:3], num[3:6], num[6:9])
        try:
            with urllib.request.urlopen(base, timeout=60) as fh:
                listing = fh.read().decode("utf8", "replace")
            dirs = re.findall(r'href="(%s[^"/]*)/"' % re.escape(acc), listing)
            if not dirs:
                print("  %s: no directory" % acc); fail += 1; continue
            url = base + dirs[0] + "/" + dirs[0] + "_genomic.fna.gz"
            with urllib.request.urlopen(url, timeout=240) as fh:
                raw = fh.read()
            open(out, "wb").write(gzip.decompress(raw))
            ok += 1
        except Exception as e:
            print("  %s: %s" % (acc, e)); fail += 1
    print("downloaded or present: %d; failed: %d" % (ok, fail))
    return ok, fail


def call_genes(src, out, dd):
    os.makedirs(out, exist_ok=True)
    n = 0
    for f in sorted(glob.glob(os.path.join(src, "*.fna"))):
        s = os.path.basename(f)[:-4]
        for db, args_, suf in (
                ("resfinder2021", ["--datadir", dd, "--db", "resfinder2021"],
                 "resfinder2021"),
                ("plasmidfinder", ["--db", "plasmidfinder"], "plasmidfinder")):
            t = os.path.join(out, "%s.%s.tsv" % (s, suf))
            if os.path.exists(t) and os.path.getsize(t) > 0:
                continue
            p = subprocess.run(["abricate"] + args_ +
                               ["--quiet", "--threads", "2",
                                "--mincov", "80", "--minid", "90", f],
                               capture_output=True, text=True)
            if p.returncode == 0:
                open(t, "w").write(p.stdout)
        n += 1
    print("assemblies called: %d" % n)


def stat(src, out, tag):
    rows = []
    g_tot = m_tot = both = 0
    tgt_tot = tgt_both = 0
    n50s = []
    for f in sorted(glob.glob(os.path.join(src, "*.fna"))):
        acc = os.path.basename(f)[:-4]
        L, name = {}, None
        for line in open(f):
            if line.startswith(">"):
                name = line[1:].split()[0]
                L[name] = 0
            elif name:
                L[name] += len(line.strip())
        v = sorted(L.values(), reverse=True)
        tot = sum(v)
        run = 0
        for x in v:
            run += x
            if run >= tot / 2:
                n50s.append(x)
                break
        genes = rd(os.path.join(out, acc + ".resfinder2021.tsv"))
        marks = rd(os.path.join(out, acc + ".plasmidfinder.tsv"))
        gc = {r["SEQUENCE"] for r in genes}
        tc = {r["SEQUENCE"] for r in genes if norm(r["GENE"]) in TARGETS}
        mc = {r["SEQUENCE"] for r in marks}
        unknown = (gc | mc) - set(L)
        assert not unknown, "%s: names absent from the FASTA: %s" % (
            acc, sorted(unknown)[:3])
        g_tot += len(gc); m_tot += len(mc); both += len(gc & mc)
        tgt_tot += len(tc); tgt_both += len(tc & mc)
        rows.append(dict(cohort=tag, accession=acc, contigs=len(L),
                         n50=n50s[-1] if n50s else "",
                         gene_contigs=len(gc), marker_contigs=len(mc),
                         both=len(gc & mc), target_gene_contigs=len(tc),
                         target_both=len(tc & mc)))
    dst = os.path.join(ROOT, "data", "colocation_%s.csv" % tag)
    with open(dst, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print("\ncohort %s: %d assemblies" % (tag, len(rows)))
    print("  N50 median %s (min %s, max %s)"
          % (int(st.median(n50s)) if n50s else "-",
             min(n50s) if n50s else "-", max(n50s) if n50s else "-"))
    print("  gene-bearing contigs   %d" % g_tot)
    print("  marker-bearing contigs %d" % m_tot)
    print("  carrying both          %d  (%.2f%% of gene-bearing)"
          % (both, 100.0 * both / g_tot if g_tot else 0))
    print("  target-gene contigs    %d, of which carry a marker %d (%.2f%%)"
          % (tgt_tot, tgt_both, 100.0 * tgt_both / tgt_tot if tgt_tot else 0))
    print("  assemblies with at least one co-locating contig: %d of %d"
          % (sum(1 for r in rows if r["both"]), len(rows)))
    print("\nwrote %s" % os.path.relpath(dst, ROOT))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--accessions", required=True)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--work", default=os.environ.get("CS_WORKDIR", "."))
    ap.add_argument("--download", action="store_true")
    ap.add_argument("--call", action="store_true")
    ap.add_argument("--stat", action="store_true")
    args = ap.parse_args()

    accs = [l.strip() for l in open(args.accessions) if l.strip()]
    src = os.path.join(args.work, ".cache", "cohort_%s" % args.tag)
    out = os.path.join(args.work, ".cache", "cohort_%s_abricate" % args.tag)
    dd = os.path.join(args.work, ".cache", "abricate_db2021")
    print("cohort %s: %d accessions" % (args.tag, len(accs)))
    if args.download:
        download(accs, src)
    if args.call:
        call_genes(src, out, dd)
    if args.stat:
        stat(src, out, args.tag)
    return 0


if __name__ == "__main__":
    sys.exit(main())
