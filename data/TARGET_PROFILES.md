# Benchmark target profiles

Fixed by step 3 of the benchmark build, under Amendment 1. These are the assembly
characteristics that closed reference genomes are degraded to before either arm is
run. They replace the assembly-level strata registered in v1.0.0.

Derived from the 16 strict *K. pneumoniae* assemblies of PRJNA952997, whose statistics
are in `medugu_all52_assembly_stats.csv` and whose quartiles are in
`BENCHMARK_TARGETS.md`. Regenerate with `scripts/05_target_profiles.py`.

## The four profiles

| Profile | Contigs | Contig N50 | Taken from |
|---|---|---|---|
| `Clo_Nlo` | 175 | 151,653 | q1 contigs, q1 N50 |
| `Clo_Nhi` | 175 | 281,174 | q1 contigs, q3 N50 |
| `Chi_Nlo` | 298 | 151,653 | q3 contigs, q1 N50 |
| `Chi_Nhi` | 298 | 281,174 | q3 contigs, q3 N50 |

Quartiles by linear interpolation over the 16 assemblies: contigs q1 = 175.0,
median = 208.0, q3 = 297.8; contig N50 q1 = 151,652.8, median = 251,540.0,
q3 = 281,174.5. Total assembly length runs 5,493,975 to 5,835,429 bp, median
5,664,417, and degraded genomes are held to their own true length rather than to
a target length.

## Why the two measures are crossed

Crossing the marginal quartiles assumes contig count and contig N50 vary
independently. That assumption was tested rather than asserted. Over the 16
assemblies Spearman rho between them is **-0.187** (t = -0.712 on 14 df,
p = 0.49), so independence is not rejected, and the four corners are admissible
as targets.

![Targets against the observed joint distribution](benchmark_target_profiles.png)

The 16 deposited assemblies with the quartile grid and the four benchmark targets.

## What the corners rest on

Dividing 16 points by both quartiles leaves an expected count of 1 in each corner
quadrant. Observed counts are 0 (`Clo_Nlo`), 2 (`Clo_Nhi`), 2 (`Chi_Nlo`) and 1
(`Chi_Nhi`). The empty corner is consistent with chance at this expected count and
is not evidence that the combination cannot occur, but it does mean that benchmark
results at `Clo_Nlo` extrapolate marginally beyond anything observed in the
deposit. The nearest real assembly to that corner is GCA_030239185.1, at 176
contigs and N50 191,921.

Nearest deposited assembly to each corner, by rank distance:

| Profile | Nearest accession | Contigs | Contig N50 | Rank distance |
|---|---|---|---|---|
| `Clo_Nlo` | GCA_030239185.1 | 176 | 191,921 | 1.00 |
| `Clo_Nhi` | GCA_030236025.1 | 172 | 301,115 | 2.24 |
| `Chi_Nlo` | GCA_030235965.1 | 210 | 151,663 | 2.00 |
| `Chi_Nhi` | GCA_030234655.1 | 226 | 280,831 | 1.00 |

## What these profiles do not fix

Contig count and N50 constrain the length distribution, not where the breaks fall.
Two assemblies at the same profile can separate a resistance gene from its replicon
at very different rates depending on whether breaks land at repeats. The
fragmentation model, and its validation against real simulate-and-assemble runs,
is what settles that; this file only fixes the targets it must hit.
