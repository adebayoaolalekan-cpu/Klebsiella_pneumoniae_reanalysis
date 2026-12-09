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

Section 6.2 specifies stratifying the benchmark by assembly level. Formal testing
across all 52 deposited assemblies does not support that choice. See
`ASSEMBLY_LEVEL_TEST.md` for the test, the provenance of the retrieval and the
full result.

In short: assembly level carries no detectable information about contig N50, the
continuity measure that matters here, either in the K. pneumoniae subset
(Mann-Whitney p = 0.82) or across all 52 (p = 0.28). It is associated with contig
count across all 52, but inversely, with scaffold-level assemblies carrying more
contigs rather than fewer (median 261 against 176.5, p = 0.0075, Holm-adjusted
0.030). Gap content in scaffold-level assemblies is negligible, with a median of
154 bp and a maximum of 3,088 bp in genomes of roughly 5 Mb.

The recommendation is therefore not a median split on N50, which would create
balanced groups by construction and discard information. Contig N50 enters the
analysis as a continuous variable, contig count is reported alongside it, and
assembly level is retained as a reported covariate because its inverted
association is itself worth recording.

For the benchmark, where a continuous variable cannot be simulated, reference
genomes are degraded to a small set of discrete target profiles spanning the
observed joint distribution of contig count and contig N50, taken at the observed
quartiles.

## Context for interpretation

All 52 assemblies report Illumina MiSeq as the sequencing technology, so these are
moderately contiguous short-read draft assemblies. Contig count and N50 do not by
themselves establish completeness, contamination or per-base accuracy, and none of
those is claimed here.

At a median contig N50 near 250 kb on genomes of 5.5 to 5.8 Mb, a typical assembly
holds roughly 200 contigs. Fragmentation at this level may influence whether a
resistance gene and a plasmid replicon are recovered on the same sequence record,
but it does not determine it. Actual co-location depends on local contig structure,
repeat content, coverage and the assembly graph, which is why the benchmark measures
recovery directly rather than inferring it from a summary statistic.
