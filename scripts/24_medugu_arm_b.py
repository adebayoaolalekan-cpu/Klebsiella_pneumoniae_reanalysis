#!/usr/bin/env python3
"""Run MOB-recon over the Medugu K. pneumoniae assemblies. Nigerian phase, Arm B.

Same classifier, same version, same shipped defaults as the frozen benchmark.
BENCHMARK_FROZEN.md forbids reopening classifier settings, so this script takes
no settings argument: there is one Arm B and it is MOB-recon as installed.

Resumable for the same reason as 14_arm_b_run.py: the container sleeps after each
reply, and these assemblies are real drafts of 110 to 495 contigs, so a pass is
slower per genome than the degraded panel was.

Usage: 24_medugu_arm_b.py [--minutes 75]
"""
import argparse, glob, os, shutil, subprocess, sys, time


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--minutes", type=float, default=75.0)
    ap.add_argument("--work", default=os.environ.get("CS_WORKDIR", "."))
    args = ap.parse_args()

    src = os.path.join(args.work, ".cache", "medugu_kp")
    dst = os.path.join(args.work, ".cache", "medugu_mobrecon")
    tmp = os.path.join(args.work, ".cache", "medugu_mobrecon_tmp")
    os.makedirs(dst, exist_ok=True)
    assemblies = sorted(glob.glob(os.path.join(src, "*.fna")))
    if not assemblies:
        print("no assemblies at %s" % src)
        return 1
    todo = [f for f in assemblies
            if not os.path.exists(os.path.join(
                dst, os.path.basename(f)[:-4] + ".contig_report.txt"))]
    print("%d assemblies, %d done, %d to run"
          % (len(assemblies), len(assemblies) - len(todo), len(todo)), flush=True)
    if not todo:
        print("nothing to do")
        return 0

    t0, done, fails = time.time(), 0, []
    for fna in todo:
        if time.time() - t0 > args.minutes * 60:
            print("  budget reached, stopping cleanly", flush=True)
            break
        stem = os.path.basename(fna)[:-4]
        shutil.rmtree(tmp, ignore_errors=True)
        t1 = time.time()
        p = subprocess.run(["mob_recon", "--infile", fna, "--outdir", tmp,
                            "--num_threads", "2", "--force"],
                           capture_output=True, text=True)
        report = os.path.join(tmp, "contig_report.txt")
        if p.returncode != 0 or not os.path.exists(report):
            fails.append((stem, (p.stderr or "").strip().splitlines()[-1:]))
            print("  %s FAILED %s" % (stem, fails[-1][1]), flush=True)
        else:
            shutil.copy(report, os.path.join(dst, stem + ".contig_report.txt"))
            mt = os.path.join(tmp, "mobtyper_results.txt")
            if os.path.exists(mt):
                shutil.copy(mt, os.path.join(dst, stem + ".mobtyper.txt"))
            done += 1
            print("  %s done in %.0f s (%d/%d)"
                  % (stem, time.time() - t1, done, len(todo)), flush=True)
        shutil.rmtree(tmp, ignore_errors=True)
    print("\ncompleted %d, failed %d, elapsed %.1f min"
          % (done, len(fails), (time.time() - t0) / 60))
    for s, e in fails:
        print("  FAILED %s: %s" % (s, e))
    return 0


if __name__ == "__main__":
    sys.exit(main())
