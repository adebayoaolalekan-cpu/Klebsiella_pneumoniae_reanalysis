# Does repeat over-collapse change the relative advantage of MOB-recon?

This is the sensitivity analysis the over-collapse finding demanded, and the one
remaining item before the benchmark could be called complete.

## The question

The fragmentation model over-collapses repeat sequence relative to real SKESA
assemblies. Both arms saw identical degraded assemblies, but identical inputs do
not imply equal effect: R1 to R3 need a replicon marker adjacent to the gene on
one contig, while MOB-recon classifies a contig by homology to known plasmids and
needs no marker nearby. So excess collapse could shift the two methods
differently, and if it does, the magnitude of MOB-recon's advantage would be a
property of the model rather than of the methods.

The two repeat floors give a direct test, because they differ in exactly this
respect. The threshold sweep in `DEGRADATION_REACHABILITY.md` established that
1500 bp matches the collapse measured from four real assemblies within 8 percent,
while 500 bp over-collapses by 38.5 percent. The primary floor is therefore the
better-calibrated one and the sensitivity floor is the deliberately worse one.

## Matching

The floors reached different numbers of cells, 114 and 91, and the 91 are not a
random subset: they are the cells reachable at the lower floor, which excludes
the higher-repeat genomes at the high-N50 profiles. Comparing the aggregates
would confound the floor with panel composition. Every figure below uses the 91
matched genome-profile cells, 238 occurrences across all 30 genomes.

The headline comparison goes further and uses only the 116 plasmid-borne
occurrences that are resolved at **both** floors, so the denominator is identical
and no selection effect can enter.

## The result: the methods respond differently

On those identical 116 occurrences:

| | 1500 bp (better calibrated) | 500 bp (over-collapses by 38.5%) |
|---|---|---|
| R1 sensitivity | 46/116 = 0.397 | 25/116 = 0.216 |
| MOB-recon sensitivity | 110/116 = 0.948 | 113/116 = 0.974 |
| MOB-recon advantage | +0.551 | +0.758 |

More aggressive repeat collapse nearly halves R1's sensitivity and leaves
MOB-recon's untouched.

On the full matched set of 121 resolved plasmid occurrences, with uncertainty
from resampling the 30 genomes:

| Comparison | Delta | Genome-clustered 95% CI | Reading |
|---|---|---|---|
| vs R1 | -0.223 | -0.343 to -0.105 | excludes zero |
| vs R2 | -0.025 | -0.081 to +0.023 | includes zero |
| vs R3 | -0.074 | -0.167 to +0.009 | includes zero |

Delta is the advantage at 1500 bp minus the advantage at 500 bp, so a negative
value means the advantage is **larger** at the lower floor.

Against R2 the delta is necessarily near zero, since R2 scores zero sensitivity
at both floors and has no room to fall. Against R3 the interval includes zero but
sits almost entirely below it.

This is a method-by-fragmentation interaction. Repeat-associated assembly
degradation does not affect proximity-based assignment and plasmid-contig
classification equivalently, and the mechanism is the one predicted: R1 depends
on an adjacency that collapse and fragmentation destroy, while MOB-recon depends
on homology that they largely preserve.

## What this means for the primary result

The direction is the opposite of the concern.

The worry was that over-collapse might inflate MOB-recon's advantage, making the
primary figure too generous. The finding is that over-collapse does inflate the
advantage, but the primary floor is the **less** collapsed condition, and it
reports the **smaller** advantage: 0.551 against 0.758. So the primary estimate
is the conservative one of the two, not the inflated one.

A rough bound on what remains. Moving from roughly calibrated collapse to 38.5
percent excess adds about 0.21 to the advantage. If that relationship were
linear, the residual miscalibration of about 8 percent at the primary floor would
inflate the advantage by roughly 0.04 to 0.05. That extrapolation rests on one
perturbation and an assumption of linearity, so it is a rough bound rather than a
correction, but it places the residual concern at a few percentage points against
an advantage of 0.55 to 0.57.

## Specificity, and what is not established

| | 1500 bp | 500 bp |
|---|---|---|
| R1 | 14/18 = 0.778 | 19/19 = 1.000 |
| MOB-recon | 16/18 = 0.889 | 14/19 = 0.737 |

Every delta on specificity includes zero, on 18 and 19 observations. Directionally
MOB-recon misassigns more as collapse worsens, 2 of 18 rising to 5 of 19, which is
consistent with a classifier more willing to call plasmid, but the panel cannot
estimate it. Nothing is claimed.

## What the floor comparison does not do

It tests sensitivity to one assumption. It does not establish that the 1500 bp
model is correctly calibrated against real assemblies; that rests on the
independent collapse measurement in `MODEL_VALIDATION.md`, which aligned the 1500
bp floor with real SKESA collapse to within 8 percent across four genomes. The
two together are what support reading the primary floor as the realistic
condition.

## Resolution also moves, in the expected direction

On matched cells, going from 1500 bp to 500 bp:

| | 1500 bp | 500 bp | change |
|---|---|---|---|
| plasmid copy-ambiguous | 27 | 23 | -4 |
| plasmid not recovered | 15 | 19 | +4 |
| chromosome copy-ambiguous | 35 | 26 | -9 |
| chromosome not recovered | 22 | 30 | +8 |

Copy-ambiguity falls and non-recovery rises. That looks backwards for a setting
that collapses more repeats, and the reason is that the lower floor's assemblies
are also more fragmented: genes are cut by contig breaks and fall below abricate's
80 percent coverage threshold, so they are not detected at all rather than being
detected ambiguously. More collapse costs occurrences outright rather than making
them ambiguous.
