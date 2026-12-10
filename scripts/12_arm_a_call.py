#!/usr/bin/env python3
"""Call resistance genes and plasmid replicons on the degraded assemblies.

Plan step 6, first half. abricate against ResFinder and PlasmidFinder, one cached
TSV per assembly per database, so the container falling asleep mid-run costs only
the assemblies not yet done rather than the whole pass.

Usage: 12_arm_a_call.py --floor 1500 [--limit N]
"""
import argparse, glob, os, subprocess, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run_one(fna, db, out):
    tmp = out + ".partial"
    with open(tmp, "w") as fh:
        p = subprocess.run(["abricate", "--db", db, "--quiet", "--threads", "2",
                            "--mincov", "80", "--minid", "90", fna],
                           stdout=fh, stderr=subprocess.PIPE, text=True)
    if p.returncode != 0:
        os.unlink(tmp)
        return False, p.stderr.strip().splitlines()[-1] if p.stderr else "failed"
    os.replace(tmp, out)                    # only a complete file gets the name
    return True, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--floor", default="1500")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--work", default=os.environ.get("CS_WORKDIR", "."))
    args = ap.parse_args()

    src = os.path.join(args.work, ".cache", "degraded_%s" % args.floor)
    dst = os.path.join(args.work, ".cache", "abricate_%s" % args.floor)
    os.makedirs(dst, exist_ok=True)
    assemblies = sorted(glob.glob(os.path.join(src, "*.fna")))
    if not assemblies:
        print("no assemblies at %s" % src)
        return 1
    print("floor %s bp: %d assemblies, 2 databases" % (args.floor, len(assemblies)))

    todo = []
    for fna in assemblies:
        stem = os.path.basename(fna)[:-4]
        for db in ("resfinder", "plasmidfinder"):
            out = os.path.join(dst, "%s.%s.tsv" % (stem, db))
            if not (os.path.exists(out) and os.path.getsize(out) > 0):
                todo.append((fna, db, out))
    print("already done: %d of %d jobs; to run: %d"
          % (len(assemblies) * 2 - len(todo), len(assemblies) * 2, len(todo)))
    if args.limit:
        todo = todo[:args.limit]

    t0, fails = time.time(), []
    for i, (fna, db, out) in enumerate(todo, 1):
        ok, err = run_one(fna, db, out)
        if not ok:
            fails.append((os.path.basename(fna), db, err))
        if i % 20 == 0 or i == len(todo):
            el = time.time() - t0
            print("  %4d/%d  %.1f min elapsed, %.1f s per job, %d failed"
                  % (i, len(todo), el / 60, el / i, len(fails)), flush=True)
    if fails:
        print("\nFAILURES (%d):" % len(fails))
        for t in fails[:20]:
            print("  %s %s: %s" % t)
    remaining = sum(1 for fna in assemblies for db in
                    ("resfinder", "plasmidfinder")
                    if not os.path.exists(os.path.join(
                        dst, "%s.%s.tsv" % (os.path.basename(fna)[:-4], db))))
    print("\njobs still outstanding for this floor: %d" % remaining)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
