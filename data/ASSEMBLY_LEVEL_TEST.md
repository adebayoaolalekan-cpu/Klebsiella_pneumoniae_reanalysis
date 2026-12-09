# Does assembly level track fragmentation?

## Retrieval provenance

| Item | Value |
|---|---|
| Endpoint | `https://api.ncbi.nlm.nih.gov/datasets/v2alpha/genome/accession/{accessions}/dataset_report?page_size=100` |
| Method | GET, accessions in batches of 13, executed in-browser because the analysis container cannot reach NCBI or EBI |
| Retrieval date | 9 December 2026 |
| Genomes | All 52 assemblies of PRJNA952997, by accession.version |
| Fields used | assembly_level, number_of_contigs, contig_n50, contig_l50, number_of_scaffolds, scaffold_n50, total_sequence_length, total_ungapped_length, gc_percent, sequencing_tech |

Accession list and returned values are in `medugu_all52_assembly_stats.csv`, one row
per GCA accession. The query returns 103 records for the BioProject, 52 GCA and 51
GCF; the GCF records are RefSeq copies of the same assemblies and are dropped, so the
denominator is 52.

Every statistic below is regenerated from that file by
`scripts/04_assembly_level_mwu.py`, which carries the published values as assertions
and exits non-zero if any of them fails to reproduce. It needs only the standard
library.

## Sequencing technology

Every one of the 52 assemblies reports `sequencing_tech: Illumina MiSeq`. Short-read
origin is therefore established from submitter metadata rather than inferred.

## Test

Mann-Whitney U, two-sided, normal approximation with tie and continuity correction,
comparing scaffold-level against contig-level assemblies. The U in the table is
min(U_scaffold, U_contig), which makes z negative in every row by construction. The
sign therefore says nothing about direction; read direction from the two medians.

| Set | Measure | Median scaffold | Median contig | U | z | p |
|---|---|---|---|---|---|---|
| All 52 | contig N50 | 174,796 | 230,936 | 190 | -1.075 | 0.282 |
| All 52 | contig count | 261 | 176.5 | 116.5 | -2.672 | **0.0075** |
| 16 K. pneumoniae | contig N50 | 235,423 | 267,657 | 25 | -0.227 | 0.821 |
| 16 K. pneumoniae | contig count | 226 | 180 | 13 | -1.587 | 0.113 |

Four tests were run. Under Holm correction only the contig-count comparison across
all 52 remains significant, at adjusted p = 0.030.

## What the test shows

Assembly level carries no detectable information about contig N50, the continuity
measure most relevant to whether a gene and a replicon are co-assembled. This holds
in the K. pneumoniae subset (p = 0.82) and across all 52 (p = 0.28).

Assembly level is associated with contig count across all 52, but with the opposite
sign to the intuitive one: scaffold-level assemblies carry more contigs, not fewer
(median 261 against 176.5). Anyone treating scaffold-level as the more contiguous
class would be wrong. In the 16-genome subset the same direction appears but does
not reach significance, which is unsurprising at n = 11 against 5.

## Gap content

Scaffolding is near-trivial in this collection. Across the 40 scaffold-level
assemblies gap content runs from 16 bp to 3,088 bp, with a median of 154 bp, in
genomes of roughly 5 Mb. The 12 contig-level assemblies carry no gaps at all, as
expected. Scaffold records are therefore contigs joined at a handful of very
short gaps, not substantially different sequence objects.

This has a practical consequence for rule R1. Because the deposited sequence records
for scaffold-level genomes are scaffolds rather than contigs, "same contig" needs an
operational definition. The gap data show the choice barely matters here, but the
definition should still be fixed in advance: R1 is evaluated on the deposited
sequence record, with gap positions recorded so that any affected call can be
identified.

## Recommendation

Contig N50 enters the analysis as a continuous assembly-quality variable. Contig
count is reported alongside it. Assembly level is retained as a reported covariate,
not because it adds structural information, which the gap data show is negligible,
but because its inverted association with contig count is a result worth recording.

For the benchmark itself a continuous variable cannot be simulated. Reference
genomes are degraded to a small set of discrete target profiles spanning the
observed joint distribution of contig count and contig N50, taken at the observed
quartiles rather than at a median split.
