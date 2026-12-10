#!/usr/bin/env python3
"""Fix the four benchmark target profiles, under Amendment 1.

Derives the quartiles of contig count and contig N50 over the 16 strict
K. pneumoniae assemblies of PRJNA952997, tests whether the two measures vary
independently, and crosses the quartiles into four degradation targets.

Carries the committed values as assertions and exits non-zero if any fails to
reproduce. Standard library only.

Run:  python3 scripts/05_target_profiles.py
"""

import csv
import math
import os
import sys

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                    os.pardir, "data", "medugu_all52_assembly_stats.csv")

PUBLISHED = {
    "n": 16,
    "contigs": {"q1": 175.0, "median": 208.0, "q3": 297.75},
    "contig_n50": {"q1": 151652.75, "median": 251540.0, "q3": 281174.5},
    "spearman_rho": -0.187,
    "spearman_p": 0.4882,
    "corner_counts": {"Clo_Nlo": 0, "Clo_Nhi": 2, "Chi_Nlo": 2, "Chi_Nhi": 1},
}


def quartile(sorted_vals, p):
    """Linear-interpolation quantile, the rule numpy uses as method='linear'."""
    n = len(sorted_vals)
    pos = (n - 1) * p
    lo = int(pos)
    hi = min(lo + 1, n - 1)
    frac = pos - lo
    return sorted_vals[lo] * (1 - frac) + sorted_vals[hi] * frac


def midranks(values):
    order = sorted(range(len(values)), key=lambda i: values[i])
    out = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        mid = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            out[order[k]] = mid
        i = j + 1
    return out


def pearson(x, y):
    mx = sum(x) / len(x)
    my = sum(y) / len(y)
    sx = math.sqrt(sum((a - mx) ** 2 for a in x))
    sy = math.sqrt(sum((b - my) ** 2 for b in y))
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (sx * sy)


def _betacf(a, b, x):
    maxit, eps, fpmin = 200, 3e-16, 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    if abs(d) < fpmin:
        d = fpmin
    d = 1.0 / d
    h = d
    for m in range(1, maxit + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        c = 1.0 + aa / c
        d = fpmin if abs(d) < fpmin else d
        c = fpmin if abs(c) < fpmin else c
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        c = 1.0 + aa / c
        d = fpmin if abs(d) < fpmin else d
        c = fpmin if abs(c) < fpmin else c
        d = 1.0 / d
        de = d * c
        h *= de
        if abs(de - 1.0) < eps:
            break
    return h


def _betai(a, b, x):
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    lb = (math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
          + a * math.log(x) + b * math.log(1 - x))
    bt = math.exp(lb)
    if x < (a + 1) / (a + b + 2):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1 - x) / b


def spearman(x, y):
    """Spearman rho with a two-sided p from the t approximation."""
    rho = pearson(midranks(x), midranks(y))
    n = len(x)
    t = rho * math.sqrt((n - 2) / (1 - rho ** 2))
    df = n - 2
    return rho, t, _betai(df / 2.0, 0.5, df / (df + t * t))


def main():
    with open(DATA) as handle:
        rows = [r for r in csv.DictReader(handle)
                if r["organism"] == "Klebsiella pneumoniae"]

    if len(rows) != PUBLISHED["n"]:
        sys.exit("expected %d K. pneumoniae assemblies, found %d"
                 % (PUBLISHED["n"], len(rows)))

    contigs = [int(r["number_of_contigs"]) for r in rows]
    n50s = [int(r["contig_n50"]) for r in rows]

    failures = []
    quarts = {}
    for name, vals in (("contigs", contigs), ("contig_n50", n50s)):
        s = sorted(vals)
        quarts[name] = {k: quartile(s, p)
                        for k, p in (("q1", 0.25), ("median", 0.5), ("q3", 0.75))}
        print("%-12s q1=%12.2f  median=%12.2f  q3=%12.2f"
              % (name, quarts[name]["q1"], quarts[name]["median"], quarts[name]["q3"]))
        for key, got in quarts[name].items():
            want = PUBLISHED[name][key]
            if abs(got - want) > 0.01:
                failures.append("%s %s: got %r, published %r" % (name, key, got, want))

    rho, t, p = spearman(contigs, n50s)
    print()
    print("Spearman rho(contigs, contig N50) = %+.3f   t = %+.3f on %d df   p = %.4f"
          % (rho, t, len(contigs) - 2, p))
    print("Independence is not rejected, so the quartiles may be crossed."
          if p >= 0.05 else "WARNING: the two measures are associated; crossing is not safe.")
    if abs(rho - PUBLISHED["spearman_rho"]) > 0.001:
        failures.append("spearman rho: got %.3f, published %.3f"
                        % (rho, PUBLISHED["spearman_rho"]))
    if abs(p - PUBLISHED["spearman_p"]) > 0.0001:
        failures.append("spearman p: got %.4f, published %.4f"
                        % (p, PUBLISHED["spearman_p"]))

    print()
    print("Target profiles")
    print("%-10s %9s %12s" % ("profile", "contigs", "contig N50"))
    profiles = []
    for cl, cv in (("lo", quarts["contigs"]["q1"]), ("hi", quarts["contigs"]["q3"])):
        for nl, nv in (("lo", quarts["contig_n50"]["q1"]),
                       ("hi", quarts["contig_n50"]["q3"])):
            pid = "C%s_N%s" % (cl, nl)
            profiles.append((pid, round(cv), round(nv)))
            print("%-10s %9d %12d" % (pid, round(cv), round(nv)))

    print()
    print("Deposited assemblies per corner quadrant (expected 1 each at n=16)")
    counts = dict.fromkeys(PUBLISHED["corner_counts"], 0)
    for c, nn in zip(contigs, n50s):
        cl = "lo" if c <= quarts["contigs"]["q1"] else (
            "hi" if c >= quarts["contigs"]["q3"] else None)
        nl = "lo" if nn <= quarts["contig_n50"]["q1"] else (
            "hi" if nn >= quarts["contig_n50"]["q3"] else None)
        if cl and nl:
            counts["C%s_N%s" % (cl, nl)] += 1
    for pid, got in counts.items():
        want = PUBLISHED["corner_counts"][pid]
        print("  %-10s %d" % (pid, got))
        if got != want:
            failures.append("corner %s: got %d, published %d" % (pid, got, want))

    print()
    if failures:
        for line in failures:
            print("MISMATCH  " + line)
        sys.exit("%d published value(s) did not reproduce" % len(failures))
    print("All published values reproduce.")


if __name__ == "__main__":
    main()
