#!/usr/bin/env python3
"""Characterise the reference support behind MOB-recon's Nigerian assignments.

MOB-recon places a contig by similarity to a reference set of complete plasmids,
clustered at a permissive Mash distance. Robertson and Nash (2018) state that the
default thresholds are optimised for publicly available Enterobacteriaceae
plasmids, that the distance metric groups plasmids differing considerably in
size, and that the software will not perform well on novel plasmids without
significant similarity to the database. None of that is hypothetical for a
Nigerian collection, and none of it is measured by the benchmark, which used
closed genomes.

This script does not validate plasmid localisation and cannot: the classifier and
its reference set are not independent ground truth. It characterises what the 22
assignments rest on, so that strong similarity, broad cluster membership and
independent marker evidence can be told apart.

For each assigned occurrence it reports MOB-recon's own cluster and Mash
neighbour, the independent replicon and relaxase markers, the size and host
composition of the assigned cluster in the installed reference set, and a direct
blastn of the contig against that reference set for alignment identity and query
coverage. It then separates assignments carrying independent marker evidence from
those resting on reference similarity alone.

Two fields the reviewer asked for are not obtainable and are not invented:
collection country and collection year. The installed clusters.txt carries
organism and taxid only, with no geographic or date column, so regional
representation cannot be assessed from the database as installed.

Usage: 28_medugu_reference_support.py [--gene-db resfinder2021] [--threads 2]
"""
import argparse, collections, csv, glob, os, statistics as st, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def find_db():
    pats = ["/root/.claude-science/cc/*/compute.envs/gen/*/lib/python*/"
            "site-packages/mob_suite/databases",
            os.path.expanduser("~") + "/**/mob_suite/databases"]
    for p in pats:
        for d in sorted(glob.glob(p)):
            if os.path.exists(os.path.join(d, "clusters.txt")):
                return d
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gene-db", default="resfinder2021")
    ap.add_argument("--threads", type=int, default=2)
    ap.add_argument("--work", default=os.environ.get("CS_WORKDIR", "."))
    ap.add_argument("--db-dir", default=None)
    args = ap.parse_args()

    dbdir = args.db_dir or find_db()
    if not dbdir:
        print("MOB-suite database directory not found")
        return 1
    print("installed reference database: %s" % dbdir)

    paired = os.path.join(ROOT, "data", "medugu_paired_%s.csv" % args.gene_db)
    rows = [r for r in csv.DictReader(open(paired))
            if r["localisation_interpretation"] == "plasmid_cluster_assignment"]
    print("assigned occurrences to characterise: %d\n" % len(rows))

    # --- MOB-recon's own per-contig evidence -------------------------------
    mobdir = os.path.join(args.work, ".cache", "medugu_mobrecon")
    detail = {}
    for f in sorted(glob.glob(os.path.join(mobdir, "*.contig_report.txt"))):
        acc = os.path.basename(f)[:-len(".contig_report.txt")]
        for r in csv.DictReader(open(f), delimiter="\t"):
            cid = (r.get("contig_id") or "").split()
            if cid:
                detail[(acc, cid[0])] = r

    # --- the installed reference set, by cluster ---------------------------
    refs = collections.defaultdict(list)
    by_acc = {}
    with open(os.path.join(dbdir, "clusters.txt")) as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            refs[r["primary_cluster_id"]].append(r)
            by_acc[r["sample_id"]] = r
    print("reference plasmids in the installed set: %d across %d primary clusters"
          % (sum(len(v) for v in refs.values()), len(refs)))
    cols = next(csv.reader(open(os.path.join(dbdir, "clusters.txt")),
                           delimiter="\t"))
    geo = [c for c in cols if any(k in c.lower() for k in
                                  ("country", "geo", "date", "year", "collect"))]
    print("geographic or collection-date columns in clusters.txt: %s\n"
          % (geo if geo else "none"))

    # --- blastn the assigned contigs against the reference set -------------
    fa = os.path.join(args.work, ".cache", "medugu_assigned_contigs.fna")
    seqs = {}
    for acc in sorted({r["accession"] for r in rows}):
        want = {r["contig"] for r in rows if r["accession"] == acc}
        name = None
        for line in open(os.path.join(args.work, ".cache", "medugu_kp",
                                      acc + ".fna")):
            if line.startswith(">"):
                tok = line[1:].split()[0]
                name = tok if tok in want else None
                if name:
                    seqs[(acc, name)] = []
            elif name:
                seqs[(acc, name)].append(line.strip())
    with open(fa, "w") as fh:
        for (acc, ctg), parts in sorted(seqs.items()):
            fh.write(">%s|%s\n%s\n" % (acc, ctg, "".join(parts)))
    print("wrote %d distinct contigs for alignment" % len(seqs))

    bl = os.path.join(args.work, ".cache", "medugu_assigned_blast.tsv")
    if not (os.path.exists(bl) and os.path.getsize(bl) > 0):
        cmd = ["blastn", "-query", fa,
               "-db", os.path.join(dbdir, "ncbi_plasmid_full_seqs.fas"),
               "-outfmt", "6 qseqid sseqid pident length qlen slen qcovhsp bitscore",
               # 25 censored the count at exactly 25 for every contig, which
               # is the number asked for, not a limit to impose on it.
               "-max_target_seqs", "5000", "-perc_identity", "80",
               "-evalue", "1e-20", "-num_threads", str(args.threads),
               "-out", bl + ".part"]
        print("running blastn, this is the slow step ...", flush=True)
        p = subprocess.run(cmd, capture_output=True, text=True)
        if p.returncode != 0:
            print("blastn failed: %s" % (p.stderr or "")[-400:])
            return 1
        os.replace(bl + ".part", bl)
    hits = collections.defaultdict(list)
    with open(bl) as fh:
        for line in fh:
            f = line.rstrip("\n").split("\t")
            if len(f) < 8:
                continue
            q = tuple(f[0].split("|"))
            hits[q].append(dict(sref=f[1], pident=float(f[2]),
                                length=int(f[3]), qlen=int(f[4]),
                                slen=int(f[5]), qcov=float(f[6]),
                                bits=float(f[7])))
    print("contigs with at least one reference alignment: %d of %d\n"
          % (len(hits), len(seqs)))

    # --- assemble the table ------------------------------------------------
    # --- the reconstructed bin each gene-bearing contig was placed in -------
    bins = collections.defaultdict(list)
    for f in sorted(glob.glob(os.path.join(mobdir, "*.contig_report.txt"))):
        acc = os.path.basename(f)[:-len(".contig_report.txt")]
        for r in csv.DictReader(open(f), delimiter="\t"):
            if (r.get("molecule_type") or "").strip() == "plasmid":
                bins[(acc, r["primary_cluster_id"])].append(r)

    out = []
    for r in rows:
        key = (r["accession"], r["contig"])
        d = detail.get(key, {})
        cl = r["mob_primary_cluster"]
        binr = bins.get((r["accession"], cl), [])
        bin_bp = sum(int(x["size"]) for x in binr)
        bin_rep = any((x.get("rep_type(s)") or "-").strip("- ") for x in binr)
        bin_rel = any((x.get("relaxase_type(s)") or "-").strip("- ") for x in binr)
        members = refs.get(cl, [])
        sizes = sorted(int(m["size"]) for m in members if m["size"].isdigit())
        orgs = collections.Counter(m["organism"] for m in members)
        hh = sorted(hits.get(key, []), key=lambda x: -x["bits"])
        best = hh[0] if hh else None
        def acc_of(sref):
            """sseqid is 'gb|CP021959|', so the accession is the middle field.

            Taking the last field gave the empty string after the trailing pipe,
            which made every cluster lookup miss and report 'unknown'.
            """
            parts = [x for x in sref.split("|") if x]
            return (parts[-1] if parts else sref).split(".")[0]

        best_cl = ""
        if best:
            best_cl = (by_acc.get(acc_of(best["sref"])) or {}).get(
                "primary_cluster_id", "")
        # Count DISTINCT references per cluster. Counting HSP lines gave a
        # share of 129.3 percent, since one reference can align several times.
        ref_cl = {}
        for h in hh:
            ref_cl[h["sref"]] = (by_acc.get(acc_of(h["sref"])) or {}).get(
                "primary_cluster_id", "")
        matched_cl = collections.Counter(c for c in ref_cl.values() if c)
        n_refs = len(ref_cl)
        in_cl = matched_cl.get(cl, 0)
        assert in_cl <= n_refs, "distinct-reference accounting is wrong"
        # MOB-recon clusters by whole-sequence Mash distance, not by local
        # alignment, so its own nearest neighbour is the tool's actual basis and
        # is reported beside the alignment rather than in place of it.
        #
        # The Mash fields are BIN-LEVEL, not contig-level. In all 49 cases where
        # an assembly's cluster holds two or more contigs, every contig carries
        # the same neighbour and the same distance, so the value describes the
        # reconstructed plasmid bin and the gene-bearing contig inherits it. A
        # distance of 0.0002 between a 2,537 bp contig and a 70 kb reference is
        # not a contig-level figure, and treating it as one would credit the
        # contig with evidence that belongs to the bin.
        mnn = (d.get("mash_nearest_neighbor") or "").strip("- ")
        mnn_cl = (by_acc.get(acc_of(mnn)) or {}).get("primary_cluster_id", "") \
            if mnn else ""
        rep = (d.get("rep_type(s)") or "-").strip("- ")
        rel = (d.get("relaxase_type(s)") or "-").strip("- ")
        out.append(dict(
            accession=r["accession"], gene=r["gene"], contig=r["contig"],
            contig_len=r["contig_len"], primary_cluster=cl,
            mash_nearest_neighbor=d.get("mash_nearest_neighbor", ""),
            mash_neighbor_distance=d.get("mash_neighbor_distance", ""),
            mash_neighbor_identification=d.get("mash_neighbor_identification", ""),
            rep_types=rep or "none", relaxase_types=rel or "none",
            predicted_mobility=d.get("predicted_mobility", ""),
            circularity=d.get("circularity_status", ""),
            cluster_reference_plasmids=len(members),
            cluster_size_min=sizes[0] if sizes else "",
            cluster_size_median=st.median(sizes) if sizes else "",
            cluster_size_max=sizes[-1] if sizes else "",
            cluster_size_fold=round(sizes[-1] / sizes[0], 1) if sizes and sizes[0] else "",
            bin_contigs=len(binr), bin_total_bp=bin_bp,
            bin_has_replicon="yes" if bin_rep else "no",
            bin_has_relaxase="yes" if bin_rel else "no",
            bin_bp_over_reference_median=(
                round(bin_bp / st.median(sizes), 2) if sizes else ""),
            cluster_top_host=orgs.most_common(1)[0][0] if orgs else "",
            cluster_distinct_hosts=len(orgs),
            blast_best_reference=best["sref"] if best else "",
            blast_best_identity=round(best["pident"], 2) if best else "",
            blast_best_query_coverage=round(best["qcov"], 1) if best else "",
            blast_best_alignment_len=best["length"] if best else "",
            blast_best_in_assigned_cluster=("yes" if best_cl == cl else
                                            ("no" if best_cl else "unknown"))
            if best else "",
            mash_neighbor_cluster=mnn_cl,
            mash_neighbor_cluster_matches_assigned=(
                "yes" if mnn_cl and mnn_cl == cl else
                "no" if mnn_cl else "unknown"),
            blast_references_matched=n_refs,
            blast_references_in_assigned_cluster=in_cl,
            blast_distinct_clusters_matched=len(matched_cl),
            blast_share_in_assigned_cluster=(
                round(100.0 * in_cl / n_refs, 1) if n_refs else ""),
            marker_evidence=("replicon and relaxase" if rep and rel else
                             "replicon only" if rep else
                             "relaxase only" if rel else "none"),
            support_basis=("marker supported" if (rep or rel)
                           else "reference similarity only"),
        ))
        o = out[-1]
        reasons = []
        if not bin_rep and not bin_rel:
            reasons.append("bin carries no replicon or relaxase")
        ratio = o["bin_bp_over_reference_median"]
        if ratio != "" and not (0.5 <= ratio <= 2.0):
            reasons.append("bin is %.2gx the cluster's reference median" % ratio)
        try:
            if float(d.get("mash_neighbor_distance") or 1) > 0.02:
                reasons.append("Mash distance %s, near the 0.05 threshold"
                               % d.get("mash_neighbor_distance"))
        except ValueError:
            pass
        if len(binr) <= 1:
            reasons.append("bin is the gene contig alone")
        o["bin_support_grade"] = "weaker" if reasons else "stronger"
        o["bin_support_caveats"] = "; ".join(reasons)

    dst = os.path.join(ROOT, "data",
                       "medugu_reference_support_%s.csv" % args.gene_db)
    with open(dst, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)

    print("=== Independent marker evidence per assigned occurrence ===")
    for k, v in sorted(collections.Counter(
            o["marker_evidence"] for o in out).items(), key=lambda x: -x[1]):
        print("  %-22s %2d of %d" % (k, v, len(out)))
    print()
    for k, v in sorted(collections.Counter(
            o["support_basis"] for o in out).items(), key=lambda x: -x[1]):
        print("  %-26s %2d of %d" % (k, v, len(out)))

    print("\n=== The nine clusters in the installed reference set ===")
    print("Size spread tests the permissive-threshold caution directly: a cluster")
    print("whose reference plasmids span a large size range is a broad grouping.\n")
    print("  %-9s %6s %9s %9s %9s %6s %6s %s"
          % ("cluster", "refs", "min bp", "median", "max bp", "fold", "hosts",
             "commonest host"))
    seen = set()
    for o in out:
        cl = o["primary_cluster"]
        if cl in seen:
            continue
        seen.add(cl)
        print("  %-9s %6s %9s %9s %9s %6s %6s %s"
              % (cl, o["cluster_reference_plasmids"], o["cluster_size_min"],
                 o["cluster_size_median"], o["cluster_size_max"],
                 o["cluster_size_fold"], o["cluster_distinct_hosts"],
                 o["cluster_top_host"][:34]))

    print("\n=== Alignment of each contig to the reference set ===")
    print("refs = deposited plasmids matched at 80%% identity or better.")
    print("clus = distinct primary clusters those matched plasmids belong to.")
    print("in-cl = share of matched plasmids that are in the assigned cluster.\n")
    print("  %-16s %-12s %6s %7s %6s %6s %5s %6s %s"
          % ("accession", "gene", "len", "ident", "qcov", "refs", "clus",
             "in-cl", "best hit in cluster"))
    for o in sorted(out, key=lambda x: (x["gene"], x["accession"])):
        print("  %-16s %-12s %6s %7s %6s %6s %5s %5s%% %s"
              % (o["accession"], o["gene"], o["contig_len"],
                 o["blast_best_identity"], o["blast_best_query_coverage"],
                 o["blast_references_matched"],
                 o["blast_distinct_clusters_matched"],
                 o["blast_share_in_assigned_cluster"],
                 o["blast_best_in_assigned_cluster"]))
    nr = [o["blast_references_matched"] for o in out]
    nc = [o["blast_distinct_clusters_matched"] for o in out]
    sh = [o["blast_share_in_assigned_cluster"] for o in out
          if o["blast_share_in_assigned_cluster"] != ""]
    print("\n  deposited plasmids matched   min %d  median %.0f  max %d"
          % (min(nr), st.median(nr), max(nr)))
    print("  distinct clusters matched    min %d  median %.0f  max %d"
          % (min(nc), st.median(nc), max(nc)))
    print("  share in the assigned cluster  min %.1f%%  median %.1f%%  max %.1f%%"
          % (min(sh), st.median(sh), max(sh)))
    print("  best local-alignment hit lies in the assigned cluster: %d of %d"
          % (sum(1 for o in out
                 if o["blast_best_in_assigned_cluster"] == "yes"), len(out)))

    print("\n=== MOB-recon's own basis: its Mash nearest neighbour ===")
    print("Mash distance compares whole sequences, so for a short contig against")
    print("a large reference plasmid it is not the same quantity as a local")
    print("alignment. This is the tool's own evidence for the assignment.\n")
    print("  %-16s %-12s %-14s %-9s %-8s %s"
          % ("accession", "gene", "mash neighbour", "distance", "its clus",
             "matches assigned"))
    for o in sorted(out, key=lambda x: (x["gene"], x["accession"])):
        print("  %-16s %-12s %-14s %-9s %-8s %s"
              % (o["accession"], o["gene"],
                 (o["mash_nearest_neighbor"] or "none")[:14],
                 o["mash_neighbor_distance"] or "-",
                 o["mash_neighbor_cluster"] or "-",
                 o["mash_neighbor_cluster_matches_assigned"]))
    mm = collections.Counter(
        o["mash_neighbor_cluster_matches_assigned"] for o in out)
    print("\n  Mash neighbour's cluster equals the assigned cluster: %s"
          % dict(mm))
    dd = [float(o["mash_neighbor_distance"]) for o in out
          if (o["mash_neighbor_distance"] or "").replace(".", "").isdigit()]
    if dd:
        print("  Mash distance  min %.4f  median %.4f  max %.4f  (threshold 0.05)"
              % (min(dd), st.median(dd), max(dd)))
    ids = [o["blast_best_identity"] for o in out if o["blast_best_identity"] != ""]
    qcs = [o["blast_best_query_coverage"] for o in out
           if o["blast_best_query_coverage"] != ""]
    if ids:
        print("\n  best-hit identity   min %.2f  median %.2f  max %.2f"
              % (min(ids), st.median(ids), max(ids)))
        print("  best-hit query cov  min %.1f  median %.1f  max %.1f"
              % (min(qcs), st.median(qcs), max(qcs)))
        print("  contigs with no reference alignment at 80%% identity: %d of %d"
              % (len(out) - len(ids), len(out)))

    print("\n=== The reconstructed bin behind each assignment ===")
    print("The gene-bearing contig carries no marker of its own in any of the 22")
    print("cases, so the question is what the bin it was placed in rests on.\n")
    print("  %-16s %-12s %-7s %5s %10s %6s %-9s %s"
          % ("accession", "gene", "cluster", "ctgs", "bin bp", "x ref",
             "markers", "grade"))
    for o in sorted(out, key=lambda x: (x["bin_support_grade"], x["gene"])):
        mk = ("rep+rel" if o["bin_has_replicon"] == "yes"
              and o["bin_has_relaxase"] == "yes"
              else "rep" if o["bin_has_replicon"] == "yes"
              else "rel" if o["bin_has_relaxase"] == "yes" else "neither")
        print("  %-16s %-12s %-7s %5d %10d %6s %-9s %s"
              % (o["accession"], o["gene"], o["primary_cluster"],
                 o["bin_contigs"], o["bin_total_bp"],
                 o["bin_bp_over_reference_median"], mk, o["bin_support_grade"]))
    g = collections.Counter(o["bin_support_grade"] for o in out)
    print("\n  stronger %d of %d, weaker %d of %d"
          % (g["stronger"], len(out), g["weaker"], len(out)))
    print("\n  the weaker assignments and why:")
    for o in sorted(out, key=lambda x: x["gene"]):
        if o["bin_support_grade"] == "weaker":
            print("    %s %s, cluster %s: %s"
                  % (o["accession"], o["gene"], o["primary_cluster"],
                     o["bin_support_caveats"]))

    print("\nwrote %s" % os.path.relpath(dst, ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
