from math import lgamma, exp, log
from scipy.stats import binomtest
import numpy as np

# cache exact two-sided McNemar (binomial) p-values
_pcache = {}
def mcnemar_p(b, c):
    key = (b, c)
    if key in _pcache: return _pcache[key]
    n = b + c
    p = 1.0 if n == 0 else binomtest(min(b,c), n, 0.5, alternative='two-sided').pvalue
    _pcache[key] = p
    return p

def log_trinom(n, b, c):
    return (lgamma(n+1) - lgamma(b+1) - lgamma(c+1) - lgamma(n-b-c+1))

def exact_mcnemar_power(n, p01, p10, alpha=0.05):
    """Unconditional exact power, trinomial over (b, c, concordant)."""
    p00 = 1.0 - p01 - p10
    if p00 < 0: return float('nan')
    power = 0.0
    for b in range(n+1):
        for c in range(n+1-b):
            lp = log_trinom(n, b, c)
            if p01 > 0: lp += b*log(p01)
            elif b > 0: continue
            if p10 > 0: lp += c*log(p10)
            elif c > 0: continue
            if p00 > 0: lp += (n-b-c)*log(p00)
            elif (n-b-c) > 0: continue
            w = exp(lp)
            if w < 1e-12: continue
            if mcnemar_p(b, c) < alpha:
                power += w
    return power

print("Exact two-sided McNemar power, alpha = 0.05")
print("p01 = P(R1 positive, Arm B negative);  p10 = P(R1 negative, Arm B positive)")
print()
grid01 = [0.05, 0.10, 0.15, 0.20, 0.25, 0.30]
for n in (49, 17):
    print(f"n = {n} paired isolates")
    header = "  p01 \\ p10 " + "".join(f"{v:>8.2f}" for v in [0.00,0.05,0.10,0.15])
    print(header)
    for p01 in grid01:
        row = f"    {p01:.2f}    "
        for p10 in [0.00,0.05,0.10,0.15]:
            if p01 + p10 > 1:
                row += "       -"
                continue
            pw = exact_mcnemar_power(n, p01, p10)
            row += f"{pw*100:>7.1f}%"
        print(row)
    print()

print("Minimum one-directional discordance giving >=80% power:")
for n in (49, 17):
    for p01 in [x/100 for x in range(2, 61)]:
        if exact_mcnemar_power(n, p01, 0.0) >= 0.80:
            print(f"  n={n}: p01 = {p01:.2f}  (about {round(p01*n)} isolates)")
            break
