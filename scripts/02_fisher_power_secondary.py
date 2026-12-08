from scipy.stats import binom, fisher_exact
import numpy as np

def exact_power(n1, p1, n2, p2, alpha=0.05):
    """Unconditional exact power of two-sided Fisher's exact test."""
    pmf1 = binom.pmf(np.arange(n1+1), n1, p1)
    pmf2 = binom.pmf(np.arange(n2+1), n2, p2)
    # cache p-values
    power = 0.0
    for x1 in range(n1+1):
        if pmf1[x1] < 1e-12:
            continue
        for x2 in range(n2+1):
            w = pmf1[x1]*pmf2[x2]
            if w < 1e-14:
                continue
            table = [[x1, n1-x1],[x2, n2-x2]]
            p = fisher_exact(table, alternative='two-sided')[1]
            if p < alpha:
                power += w
    return power

scenarios = [(0.60,0.15),(0.60,0.25),(0.60,0.30)]
print("n1=96 (Afolayan), n2=13 (Medugu, illustrative), alpha=0.05, two-sided Fisher")
for p1,p2 in scenarios:
    pw = exact_power(96,p1,13,p2)
    print(f"  {int(p1*100)}% vs {int(p2*100)}%  ->  exact power = {pw*100:.1f}%")

print()
print("Sensitivity of the secondary comparison to the Medugu denominator (60% vs 20%):")
for n2 in [8,10,13,17]:
    pw = exact_power(96,0.60,n2,0.20)
    print(f"  n2={n2:2d}  ->  power = {pw*100:.1f}%")

print()
print("If benchmarking leaves 40% of loci unresolved (effective n shrinks):")
for n1,n2 in [(58,8),(58,10)]:
    pw = exact_power(n1,0.60,n2,0.15)
    print(f"  n1={n1}, n2={n2} -> power = {pw*100:.1f}% for 60% vs 15%")
