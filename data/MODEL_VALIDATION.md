# Validating the fragmentation model on genomes it was not tuned on

The pilot built the model on one genome, GCF_056382215.1, and found that it
over-collapsed repeat sequence by 38 percent. One genome cannot say whether that
is a property of the thresholds or of that genome's repeat architecture. Three
further closed genomes were put through the same ART and SKESA settings, chosen
to contrast on the two things that should matter: repeat load and replicon count.

| Genome | Replicons | Repeat loci at 500 bp / 95% | Span |
|---|---|---|---|
| GCF_056382215.1 (pilot) | 2 | 44 | 5.35 Mb |
| GCF_001316565.3 | 3 | 86 | 5.85 Mb |
| GCF_019928405.2 | 8 | 44 | 5.91 Mb |
| GCF_023920325.1 | 8 | 55 | 5.73 Mb |

Reads: ART MiSeq v3, 2 x 250, 30-fold, 450 bp inserts with 50 bp spread, seed 42.
Assembly: SKESA 2.5.1 on 2 cores. Same as the pilot, so nothing about read
simulation differs between the four.

## 1. The over-collapse is systematic

Each assembly was aligned back to its closed reference at 95 percent identity,
which separates the assembly's total shortfall into sequence genuinely absent and
sequence present but collapsed. Only the second figure is comparable with what
component A does.

| Genome | Absent | Collapsed, real | Collapsed, model | Error |
|---|---|---|---|---|
| GCF_056382215.1 | 24,986 | 53,559 | 74,163 | +38.5% |
| GCF_001316565.3 | 46,656 | 105,269 | 161,790 | +53.7% |
| GCF_019928405.2 | 30,044 | 80,297 | 110,489 | +37.6% |
| GCF_023920325.1 | 16,855 | 78,055 | 85,190 | +9.1% |

The model over-collapses on all four, by 9 to 54 percent, and never under-collapses.
That settles the question the pilot left open: the direction is a property of the
500 bp threshold, not of one genome. SKESA resolves repeats that read geometry
alone says it should not, which is what a variable-k assembler is built to do.
The size of the error varies threefold across genomes, so no single refitted
threshold would correct it everywhere.

Coverage of the reference by the assembly is 99.20 to 99.71 percent in all cases,
so the assemblies are not missing large regions and the comparison is sound.

**What follows for the benchmark.** The model fragments more aggressively at
repeat boundaries than SKESA does, so Arm A and Arm B both face a harder problem
than they would on real assemblies of these genomes. That biases the benchmark
toward under-stating how often either method resolves a gene, in the same
direction for both arms, since both see the same degraded contigs. It does not
bias the comparison between them. The thresholds are left at 500 bp and 95
percent, because read geometry sets the floor and refitting to a statistic that
moves threefold across genomes would be fitting noise.

## 2. B1 reaches the N50, and one genome shows where it cannot

B1 was fitted per seed to each genome's real contig count and real N50.

| Genome | Target contigs | Target N50 | N50 error across 5 seeds | Contig count |
|---|---|---|---|---|
| GCF_001316565.3 | 153 | 143,062 | -2.5% to +7.4% | exact |
| GCF_019928405.2 | 85 | 199,306 | -0.0% to +7.5% | exact |
| GCF_023920325.1 | 98 | 144,247 | -6.6% to +0.2% | 103 to 119, missed |

Every N50 sits inside the plus or minus 10 percent tolerance fixed before the
panel runs. The third genome missed its contig count, and this is a real limit
rather than a tuning failure. Component A alone leaves it at 81 contigs, and
reaching an N50 of 144,247 takes 22 to 38 interior breaks on top of that, which
puts the count past 98 before B2 runs at all. The two targets are not jointly
reachable on that genome: its real assembly is both unusually contiguous in count
and unusually broken in N50, and no amount of end shaving can lower a count that
B1 has already raised.

The condition is checkable in advance: the count target must exceed component A's
contig count plus the breaks the N50 target needs. Across these four genomes
component A gives 61 to 112 contigs and the N50 targets need 5 to 38 breaks, so
the worst case is 150, below the benchmark's lower profile of 175. The benchmark
run therefore has to assert this per genome and report any panel member where it
fails, rather than assume it.

## 3. The recalibrated B2 reproduces the real tail out of sample

B2 now samples lengths from the 16 Medugu deposits (their deposited scaffolds
under 20 kb; see the correction in `FRAGMENTATION_MODEL.md`, which does not
affect this pool). None of these three
genomes contributed to that pool, so this is an out-of-sample test.

| Genome | | under 1 kb | under 5 kb | under 10 kb | span under 10 kb | median |
|---|---|---|---|---|---|---|
| GCF_001316565.3 | model | 34 | 80 | 99 | 4.4% | 4,092 |
| | real | 42 | 88 | 99 | 3.9% | 3,545 |
| GCF_019928405.2 | model | 13 | 27 | 35 | 1.5% | 25,994 |
| | real | 12 | 31 | 37 | 1.6% | 34,439 |
| GCF_023920325.1 | model | 9 | 35 | 44 | 2.5% | 18,037 |
| | real | 10 | 37 | 42 | 2.0% | 20,518 |

The tail matches on all three, across a 20-fold range of median contig length.
The uniform draw it replaced would have been wrong by roughly fourfold on the
sub-1 kb count.

## 4. The repeat-derived ceilings held on every genome tested

The repeat-capacity analysis predicted an upper bound on contig count from repeat
loci and replicon count alone. The real assemblies test it:

| Genome | Predicted ceiling | Observed contigs |
|---|---|---|
| GCF_056382215.1 | 90 | 70 |
| GCF_001316565.3 | 175 | 153 |
| GCF_019928405.2 | 96 | 85 |
| GCF_023920325.1 | 118 | 98 |

Four for four, each observed count below its ceiling and between 78 and 88
percent of it. That is an independent check of the ceiling argument, which until
now rested on arithmetic rather than assembly.

## 5. What this says about the target profiles

All four genomes assemble to 70 to 153 contigs from clean simulated reads at even
coverage. The Medugu deposits run 175 to 415. The gap is not repeats, because
the ceilings above are the most repeats can do, and three of the four ceilings
fall below the deposits' lower quartile.

So when the panel is degraded to 175 and 298 contigs, B2 is standing in for
whatever produces the extra contigs in a real deposit: coverage dips, quality
variation, residual contamination, retention of short contigs that another
pipeline would have filtered. The measured tail says those extra contigs are
mostly very short, which is why sampling the real distribution rather than a
uniform one matters. It also means the benchmark's degraded assemblies resemble
the deposits in contig count and length distribution without reproducing the
causes, and a gene's fate in the benchmark reflects its repeat context and the
fragmentation statistics, not any particular sequencing failure.
