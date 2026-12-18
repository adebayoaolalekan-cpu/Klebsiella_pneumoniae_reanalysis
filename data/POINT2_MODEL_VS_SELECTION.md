# Fragmentation model against panel selection (referee major point 2)

## What was asked

The 14.84% against 2.85/3.95% gap mixes two causes, the fragmentation model and the
enrichment of the panel for plasmid-borne target genes. The referee proposed a cleaner
test: measure co-location in the ART and SKESA assemblies already generated for model
validation, and compare it to the degraded version of the same genomes.

## What was run

Four closed genomes have real-pipeline assemblies: GCF_056382215.1 (the pilot, strain
S6B, the only complete Nigerian K. pneumoniae genome), GCF_001316565.3, GCF_019928405.2
and GCF_023920325.1.

Both sides were re-called from scratch with one abricate installation (1.4.0,
plasmidfinder and resfinder snapshot 2026-Apr-3) at the registered thresholds, mincov 80
and minid 90, so the contrast is internal. The stored panel calls were not reused,
because they were made against a different database snapshot.

Co-location is defined as in Table 3: contigs carrying both an acquired resistance gene
and a replicon marker, over contigs carrying a resistance gene.

## Result

| assembly of the same four genomes | gene-bearing contigs | co-locating | rate |
|---|---|---|---|
| real, ART + SKESA | 46 | 1 | 2.17% (95% CI 0.38 to 11.34) |
| degraded by the model | 124 | 11 | 8.87% (95% CI 5.03 to 15.19) |

Risk difference, degraded minus real: +6.70 percentage points, 95% CI -3.24 to +13.26.
Ratio 4.08-fold. Fisher exact p = 0.1840.

## What it does and does not show

The direction supports the fragmentation-model account rather than the panel-selection
account. Holding genome selection exactly constant, the model still produces about four
times the co-location that the real pipeline produces on the same genomes, and the
real-pipeline figure of 2.17% sits inside the range of the real cohorts, 2.85% and
3.95%, rather than near the panel's 14.84%.

**The test is underpowered and does not establish this.** One co-locating contig out of
46 drives the real-side estimate, the confidence interval on the difference spans zero,
and p = 0.18. The honest statement is that the comparison is consistent with the model
being the dominant cause and inconsistent with selection being the whole cause, but it
cannot settle the question.

Three further limits:

- These four genomes are the model-validation set, not a random sample of the panel.
- Their degraded co-location, 8.87%, is itself below the full panel's 14.84%, so they
  are not representative of the panel either.
- Because both sides were recomputed against a 2026 database snapshot, neither figure
  is directly comparable with the manuscript's 14.84%. Only the within-comparison is clean.

A properly powered version would run the real pipeline across the whole 30-genome panel.
That was not done here.
