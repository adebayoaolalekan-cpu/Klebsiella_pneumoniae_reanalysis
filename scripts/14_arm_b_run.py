#!/usr/bin/env python3
"""Run MOB-recon over the degraded assemblies. Plan step 7.

Resumable by design. MOB-recon costs about 130 s per assembly on two cores, so a
full pass is hours against a 90 minute cell limit and a container that sleeps
after each reply. One output directory per assembly, and the per-contig report is
copied out and the directory deleted as soon as it is complete, so a run that is
cut off loses only the assembly in flight. Re-running picks up where it stopped.

The bulky outputs (chromosome.fasta, plasmid_*.fasta) are discarded: they are
reconstructible from the contig report plus the input, and keeping them for 205
assemblies would cost about a gigabyte for nothing.

Usage: 14_arm_b_run.py --floor 1500 [--minutes 75] [--settings default]
"""
import argparse, glob, os, shutil, subprocess, sys, time

SETTINGS = {
    # name: extra arguments. 'default' is MOB-recon as shipped, which is what
    # the registered comparison needs: Arm A's rules are fixed by the
    # publication and were not tuned, so tuning only Arm B would answer a
    # different question. The rest exist for the settings grid.
    "default": [],
    "loose_rep": ["--min_rep_ident", "80", "--min_rep_cov", "80"],
    "strict_rep": ["--min_rep_ident", "95", "--min_rep_cov", "95"],
    "tight_cluster": ["--primary_cluster_dist", "0.04"],
    "loose_cluster": ["--primary_cluster_dist", "0.10"],
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--floor", default="1500")
    ap.add_argument("--settings", default="default", choices=sorted(SETTINGS))
    ap.add_argument("--minutes", type=float, default=75.0,
                    help="stop cleanly before the cell limit")
    ap.add_argument("--work", default=os.environ.get("CS_WORKDIR", "."))
    args = ap.parse_args()

    src = os.path.join(args.work, ".cache", "degraded_%s" % args.floor)
    dst = os.path.join(args.work, ".cache",
                       "mobrecon_%s_%s" % (args.floor, args.settings))
    tmp = os.path.join(args.work, ".cache", "mobrecon_tmp")
    os.makedirs(dst, exist_ok=True)
    assemblies = sorted(glob.glob(os.path.join(src, "*.fna")))
    if not assemblies:
        print("no assemblies at %s" % src)
        return 1

    todo = [f for f in assemblies
            if not os.path.exists(os.path.join(
                dst, os.path.basename(f)[:-4] + ".contig_report.txt"))]
    print("floor %s, settings %s: %d assemblies, %d done, %d to run"
          % (args.floor, args.settings, len(assemblies),
             len(assemblies) - len(todo), len(todo)))
    if not todo:
        print("nothing to do")
        return 0
    print("budget %.0f min; at ~130 s each that is about %d assemblies"
          % (args.minutes, int(args.minutes * 60 / 130)))

    t0, done, fails = time.time(), 0, []
    for fna in todo:
        if time.time() - t0 > args.minutes * 60:
            print("  budget reached, stopping cleanly", flush=True)
            break
        stem = os.path.basename(fna)[:-4]
        shutil.rmtree(tmp, ignore_errors=True)
        p = subprocess.run(["mob_recon", "--infile", fna, "--outdir", tmp,
                            "--num_threads", "2", "--force"]
                           + SETTINGS[args.settings],
                           capture_output=True, text=True)
        report = os.path.join(tmp, "contig_report.txt")
        if p.returncode != 0 or not os.path.exists(report):
            fails.append((stem, (p.stderr or "").strip().splitlines()[-1:]))
        else:
            shutil.copy(report, os.path.join(dst, stem + ".contig_report.txt"))
            mt = os.path.join(tmp, "mobtyper_results.txt")
            if os.path.exists(mt):
                shutil.copy(mt, os.path.join(dst, stem + ".mobtyper.txt"))
            done += 1
        shutil.rmtree(tmp, ignore_errors=True)
        if done and done % 5 == 0:
            el = time.time() - t0
            print("  %3d done this run, %.1f min elapsed, %.0f s each, %d failed"
                  % (done, el / 60, el / done, len(fails)), flush=True)

    left = sum(1 for f in assemblies
               if not os.path.exists(os.path.join(
                   dst, os.path.basename(f)[:-4] + ".contig_report.txt")))
    print("\nthis run: %d done, %d failed. Still outstanding: %d of %d"
          % (done, len(fails), left, len(assemblies)))
    for t in fails[:10]:
        print("  FAILED %s: %s" % t)
    return 0


if __name__ == "__main__":
    sys.exit(main())
