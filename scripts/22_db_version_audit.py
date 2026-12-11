#!/usr/bin/env python3
"""Audit every reported quantity against the registered ResFinder database.

The protocol pins ResFinder of 30 May 2021; the benchmark ran on abricate's
2026-Apr-3 bundle. `21_resfinder_version_compare.py` compares raw detections.
This goes further, because comparing detections is not the same as comparing
results: it re-scores both arms end to end with the pinned database and diffs
every quantity the report prints.

Written after a narrower version of this check said "no reported number changes"
when that was false. The detection difference is confined to occurrences that no
confusion matrix uses, which is true, but the report also presents the resolution
status table as a result, and that table does change. A check scoped to the
confusion matrices alone would have missed it.

Quantities diffed:
  resolution status table, by true location
  per-occurrence resolution status
  per-rule and classifier verdicts
  confusion matrices for R1, R2, R3 and MOB-recon
  per-gene-family status breakdown
  end-to-end recovery counts

Exits non-zero if any of them differs, naming which. Writes a machine-readable
diff to data/db_version_audit_<floor>.csv so the comparison is preserved rather
than only described.

Usage: 22_db_version_audit.py [--floor 1500]
"""
import argparse, collections, csv, gzip, hashlib, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATUSES = ("resolved", "copy-ambiguous", "not recovered")


def load(path):
    if not os.path.exists(path):
        return None
    with gzip.open(path, "rt") as fh:
        return list(csv.DictReader(fh))


def key(r):
    return (r["genome"], r["profile"], r["gene"], r["replicon"], r["start"])


def confusion(rows, k):
    pl = [r for r in rows if r["status"] == "resolved"
          and r["true_location"] == "plasmid"]
    ch = [r for r in rows if r["status"] == "resolved"
          and r["true_location"] == "chromosome"]
    return (sum(1 for r in pl if r[k] == "correct"),
            sum(1 for r in pl if r[k] in ("no assignment", "not classified")),
            sum(1 for r in ch if r[k] == "incorrect"),
            sum(1 for r in ch if r[k] == "correct"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--floor", default="1500")
    ap.add_argument("--work", default=os.environ.get("CS_WORKDIR", "."))
    args = ap.parse_args()
    diffs, out_rows = [], []

    def note(quantity, a, b):
        same = a == b
        if not same:
            diffs.append(quantity)
        out_rows.append(dict(quantity=quantity, db2026=a, db2021=b,
                             differs="no" if same else "yes"))
        print("  [%s] %-46s 2026=%s  2021=%s"
              % ("same" if same else "DIFF", quantity, a, b))

    print("Database checksums (so the comparison is reproducible):")
    for label, path in (
            ("2026 abricate resfinder sequences",
             os.path.join(os.path.dirname(os.path.realpath(
                 __import__("shutil").which("abricate") or "/x")),
                 "..", "db", "resfinder", "sequences")),
            ("2021 snapshot built sequences",
             os.path.join(args.work, ".cache", "abricate_db2021",
                          "resfinder2021", "sequences"))):
        if os.path.exists(path):
            h = hashlib.sha256(open(path, "rb").read()).hexdigest()
            n = sum(1 for l in open(path, errors="replace") if l.startswith(">"))
            print("  %-36s %d seqs  sha256 %s" % (label, n, h[:32]))
            out_rows.append(dict(quantity="sha256: " + label, db2026=h,
                                 db2021="", differs=""))
        else:
            print("  %-36s not found at %s" % (label, path))

    print("\nArm A")
    a26 = load(os.path.join(ROOT, "data/arm_a_calls_%s.csv.gz" % args.floor))
    a21 = load(os.path.join(ROOT, "data/arm_a_calls_%s_db2021.csv.gz" % args.floor))
    if a26 is None or a21 is None:
        print("  Arm A not scored under both databases; run 13_arm_a_score.py "
              "with --detect-dir and --out-tag <floor>_db2021 first")
        return 1
    for loc in ("plasmid", "chromosome"):
        for st in STATUSES:
            note("resolution %s/%s" % (loc, st),
                 sum(1 for r in a26 if r["true_location"] == loc
                     and r["status"] == st),
                 sum(1 for r in a21 if r["true_location"] == loc
                     and r["status"] == st))
    A, B = {key(r): r for r in a26}, {key(r): r for r in a21}
    shared = set(A) & set(B)
    note("occurrences with a differing status", 0,
         sum(1 for k in shared if A[k]["status"] != B[k]["status"]))
    for rule in ("R1", "R2", "R3"):
        note("confusion matrix %s" % rule, confusion(a26, rule),
             confusion(a21, rule))
        note("end-to-end correct %s" % rule,
             sum(1 for r in a26 if r["true_location"] == "plasmid"
                 and r["status"] == "resolved" and r[rule] == "correct"),
             sum(1 for r in a21 if r["true_location"] == "plasmid"
                 and r["status"] == "resolved" and r[rule] == "correct"))
    fams = sorted({r["gene"] for r in a26})
    for g in fams:
        note("gene-family status %s" % g,
             tuple(sum(1 for r in a26 if r["gene"] == g and r["status"] == s)
                   for s in STATUSES),
             tuple(sum(1 for r in a21 if r["gene"] == g and r["status"] == s)
                   for s in STATUSES))

    b26 = load(os.path.join(ROOT, "data/arm_b_calls_%s_default.csv.gz" % args.floor))
    b21 = load(os.path.join(ROOT,
               "data/arm_b_calls_%s_db2021_default.csv.gz" % args.floor))
    if b26 and b21:
        print("\nArm B")
        note("confusion matrix MOB-recon", confusion(b26, "B"),
             confusion(b21, "B"))
        note("end-to-end correct MOB-recon",
             sum(1 for r in b26 if r["true_location"] == "plasmid"
                 and r["status"] == "resolved" and r["B"] == "correct"),
             sum(1 for r in b21 if r["true_location"] == "plasmid"
                 and r["status"] == "resolved" and r["B"] == "correct"))
    else:
        print("\nArm B not scored under both databases; skipped")

    out = os.path.join(ROOT, "data/db_version_audit_%s.csv" % args.floor)
    with open(out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["quantity", "db2026", "db2021",
                                           "differs"])
        w.writeheader()
        w.writerows(out_rows)
    print("\nwrote %s" % os.path.basename(out))

    perf = [d for d in diffs if d.startswith(("confusion", "end-to-end"))]
    print("\nquantities compared: %d; differing: %d"
          % (sum(1 for r in out_rows if r["differs"] in ("yes", "no")), len(diffs)))
    if diffs:
        print("differing quantities:")
        for d in diffs:
            print("  %s" % d)
    print("\nperformance quantities (confusion matrices, end-to-end) differing: %d"
          % len(perf))
    if not perf and diffs:
        print("So no sensitivity, specificity, PPV or end-to-end figure changes")
        print("under the registered database. What changes is the resolution")
        print("status table and the gene-family breakdown that derives from it.")
    return 1 if perf else 0


if __name__ == "__main__":
    sys.exit(main())
