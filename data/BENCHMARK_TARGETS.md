# Benchmark target distributions

Observed assembly characteristics of the 16 deposited Medugu *K. pneumoniae*
assemblies. Closed reference genomes are degraded to match these before
benchmarking any assignment rule or classifier.

Retrieved from the NCBI Datasets API, 9 December 2026.

## All 16

| Statistic | min | q1 | median | q3 | max |
|---|---|---|---|---|---|
| Contigs | 112 | 175 | 208 | 298 | 496 |
| Contig N50 | 115,640 | 151,653 | 251,540 | 281,175 | 385,547 |
| Total length | 5,493,975 | | 5,664,417 | | 5,835,429 |

## By assembly level

| Stratum | n | Contigs (min / median / max) | Contig N50 (min / median / max) |
|---|---|---|---|
| Scaffold | 11 | 112 / 226 / 496 | 115,640 / 235,423 / 385,547 |
| Contig | 5 | 153 / 180 / 208 | 129,582 / 267,657 / 274,845 |

## Observation that bears on the protocol

Section 6.2 specifies stratifying the benchmark by assembly level. These data
do not support that as the meaningful axis for the *K. pneumoniae* subset. The
contig-level stratum sits entirely inside the scaffold-level range on both
fragmentation measures, and its median contig count is lower, meaning its
assemblies are if anything less fragmented than the scaffold-level ones. The
label records how the submitter deposited each genome, not how fragmented it is.

Stratifying instead on contig count or contig N50 bands would separate genomes
that behave differently under contig-based plasmid classification. A sensible
split is below and above the median contig N50 of roughly 250 kb, which divides
the 16 into two groups of eight that genuinely differ in fragmentation.

Assembly level remains worth recording and reporting, but it should not be the
stratification variable unless the full 52-genome set behaves differently from
the *K. pneumoniae* subset.

## Context for interpretation

At a median contig N50 near 250 kb on genomes of 5.5 to 5.8 Mb, a typical
assembly holds roughly 200 contigs. Plasmid replicons and resistance genes
will frequently sit on separate contigs at this level of fragmentation, which
is precisely the regime in which the R1 strict same-contig rule becomes
decisive, and the regime the benchmark has to characterise.
