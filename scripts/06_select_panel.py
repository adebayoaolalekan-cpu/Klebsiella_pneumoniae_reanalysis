#!/usr/bin/env python3
"""Select the closed reference benchmark panel.

Reproduces the 30-genome panel from data/benchmark_pool.csv, the screening summary
for the 129 downloaded candidates, and checks it against the committed
data/benchmark_panel.csv. Quotas are asserted against the achieved panel rather
than against counters, so a quota that silently fails to fill is an error and not
a wrong number in a log.

Run:  python3 scripts/06_select_panel.py
No third-party dependencies and no network access.
"""

import collections
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, os.pardir, "data")
POOL = os.path.join(DATA, "benchmark_pool.csv")
PANEL = os.path.join(DATA, "benchmark_panel.csv")

PANEL_SIZE = 30
NIGERIAN = "GCF_056382215.1"
MIN_CHROMOSOMAL = 10
MIN_AFRICAN = 12


def load_pool():
    with open(POOL) as handle:
        rows = [r for r in csv.DictReader(handle) if r["eligible"] == "yes"]
    for r in rows:
        for k in ("plasmids", "amr_genes_total", "ctxm15_chromosome",
                  "ctxm15_plasmid", "carbapenemase_chromosome",
                  "carbapenemase_plasmid"):
            r[k] = int(r[k])
        r["fams"] = set(f for f in r["carbapenemase_families"].split(";") if f)
        r["reps"] = set(t for t in r["plasmid_replicon_types"].split(";") if t)
        r["is_african"] = r["african"] == "yes"
        r["has_chrom"] = r["ctxm15_chromosome"] > 0 or r["carbapenemase_chromosome"] > 0
        r["has_plas"] = r["ctxm15_plasmid"] > 0 or r["carbapenemase_plasmid"] > 0
    return {r["accession"]: r for r in rows}


def select(pool):
    chosen, why = [], {}

    def take(acc, reason):
        if acc in chosen or len(chosen) >= PANEL_SIZE or acc not in pool:
            return False
        chosen.append(acc)
        why[acc] = reason
        return True

    take(NIGERIAN, "only Nigerian complete genome (poultry, 2024)")

    for acc in sorted((a for a in pool if pool[a]["has_chrom"]),
                      key=lambda a: (not pool[a]["is_african"],
                                     -(pool[a]["ctxm15_chromosome"]
                                       + pool[a]["carbapenemase_chromosome"]),
                                     -pool[a]["amr_genes_total"], a)):
        if sum(1 for c in chosen if pool[c]["has_chrom"]) >= MIN_CHROMOSOMAL:
            break
        take(acc, "chromosomal target gene"
             + (" (African)" if pool[acc]["is_african"] else ""))

    all_fams = sorted(set().union(*(pool[a]["fams"] for a in pool)))
    for fam in all_fams:
        if any(fam in pool[c]["fams"] for c in chosen):
            continue
        for acc in sorted((a for a in pool if fam in pool[a]["fams"]),
                          key=lambda a: (not pool[a]["is_african"],
                                         -pool[a]["amr_genes_total"], a)):
            if take(acc, "carbapenemase " + fam):
                break

    for acc in sorted((a for a in pool if pool[a]["is_african"]),
                      key=lambda a: (pool[a]["country"],
                                     -pool[a]["amr_genes_total"], a)):
        if sum(1 for c in chosen if pool[c]["is_african"]) >= MIN_AFRICAN:
            break
        take(acc, "African (%s)" % pool[acc]["country"])

    while len(chosen) < PANEL_SIZE:
        seen = set().union(*(pool[c]["reps"] for c in chosen)) if chosen else set()
        best, gain = None, -1
        for acc in sorted(pool):
            if acc in chosen:
                continue
            g = len(pool[acc]["reps"] - seen)
            if g > gain or (g == gain and best is not None
                            and pool[acc]["amr_genes_total"] > pool[best]["amr_genes_total"]):
                best, gain = acc, g
        if best is None:
            break
        take(best, "adds %d replicon type(s)" % gain if gain else "plasmid diversity")

    return chosen, why


def main():
    pool = load_pool()
    print("eligible pool: %d genomes" % len(pool))
    chosen, _ = select(pool)

    n_afr = sum(1 for a in chosen if pool[a]["is_african"])
    n_ch = sum(1 for a in chosen if pool[a]["has_chrom"])
    n_pl = sum(1 for a in chosen if pool[a]["has_plas"])
    n_both = sum(1 for a in chosen if pool[a]["has_chrom"] and pool[a]["has_plas"])
    fams = set().union(*(pool[a]["fams"] for a in chosen))
    all_fams = set().union(*(pool[a]["fams"] for a in pool))
    reps = set().union(*(pool[a]["reps"] for a in chosen))

    print("selected          : %d" % len(chosen))
    print("  African         : %d" % n_afr)
    print("  countries       : %d" % len({pool[a]["country"] for a in chosen}))
    print("  chromosomal tgt : %d" % n_ch)
    print("  plasmid tgt     : %d" % n_pl)
    print("  both locations  : %d" % n_both)
    print("  carbapenemase families: %d of %d" % (len(fams), len(all_fams)))
    print("  replicon types  : %d" % len(reps))
    print("  plasmids        : %d" % sum(pool[a]["plasmids"] for a in chosen))

    failures = []
    if len(chosen) != PANEL_SIZE:
        failures.append("panel size %d, expected %d" % (len(chosen), PANEL_SIZE))
    if NIGERIAN not in chosen:
        failures.append("the Nigerian genome is not in the panel")
    if n_ch < MIN_CHROMOSOMAL:
        failures.append("only %d genomes carry a chromosomal target gene, need %d"
                        % (n_ch, MIN_CHROMOSOMAL))
    if n_afr < MIN_AFRICAN:
        failures.append("only %d African genomes, need %d" % (n_afr, MIN_AFRICAN))
    if fams != all_fams:
        failures.append("carbapenemase families not covered: %s"
                        % sorted(all_fams - fams))

    if os.path.exists(PANEL):
        with open(PANEL) as handle:
            committed = [r["accession"] for r in csv.DictReader(handle)]
        if set(committed) != set(chosen):
            failures.append("selection differs from the committed panel: "
                            "only here %s; only committed %s"
                            % (sorted(set(chosen) - set(committed)),
                               sorted(set(committed) - set(chosen))))
        else:
            print("\nmatches the committed data/benchmark_panel.csv")

    print()
    if failures:
        for line in failures:
            print("FAIL  " + line)
        sys.exit("%d check(s) failed" % len(failures))
    print("All checks passed.")


if __name__ == "__main__":
    main()
