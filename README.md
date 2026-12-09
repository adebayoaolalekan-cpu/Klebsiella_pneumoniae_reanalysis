# Klebsiella pneumoniae reanalysis

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24982648.svg)](https://doi.org/10.5281/zenodo.24982648)

Cite the concept DOI [10.5281/zenodo.24982648](https://doi.org/10.5281/zenodo.24982648)
to point at whichever version is current, or a version DOI below to point at a fixed one.

Reproducibility and method dependence of beta-lactamase genomic-context inference
in Nigerian *Klebsiella pneumoniae*.

A paired, benchmarked reanalysis of public whole-genome datasets.

## Status

Preregistration stage. No outcome analysis has been run.

| Version | Date | DOI | Change |
|---|---|---|---|
| v1.0.0 | 8 Dec 2026 | [10.5281/zenodo.24982649](https://doi.org/10.5281/zenodo.24982649) | Initial registration |
| v1.1.0 | 9 Dec 2026 | [10.5281/zenodo.25002915](https://doi.org/10.5281/zenodo.25002915) | Amendment 1, benchmark stratification |

The v1.1.0 DOI is minted when the release is published, so the copy of this table
inside the v1.1.0 archive still reads "pending" against its own row. This file in the
repository carries the resolved value.

Amendment 1 replaces assembly-level stratification of the benchmark with discrete
target profiles taken at the observed quartiles of contig count and contig N50, and
adds contig N50 as a continuous covariate. It was made before any outcome analysis,
on assembly metadata alone. Protocol section 13 records it in full; the test behind
it is in `data/ASSEMBLY_LEVEL_TEST.md`, and `scripts/04_assembly_level_mwu.py`
regenerates every figure in that record from `data/medugu_all52_assembly_stats.csv`.
The registered endpoints and decision gates are unchanged.

## Design in brief

The primary analysis is a paired method comparison on the deposited Medugu et al. (2023)
assemblies. Arm A applies a pre-specified family of publication-compatible gene-to-plasmid
assignment rules (R1 strict same-contig, R2 within 1 kb, R3 within 10 kb). Arm B applies a
harmonised plasmid-contig classifier, reported at tool defaults and at benchmark-selected
settings. The primary endpoint is the proportion of isolates on which the two disagree,
with an exact Clopper-Pearson interval; directional bias is tested secondarily by exact
McNemar. Both arms are benchmarked against closed reference genomes degraded to the
observed assembly characteristics of the deposit.

## Pre-analysis findings

Three were established before any outcome analysis, and are documented in the protocol:

1. **Medugu et al. report no gene-to-plasmid assignment rule.** Their software and database
   versions are reported, and PlasmidFinder thresholds are given as 95% identity and 60%
   coverage, but no criterion links a resistance gene to a detected plasmid. The published
   zero-mapping result cannot be exactly replicated from the methods as written.

2. **PRJNA952997 contains no raw reads.** The data availability statement says raw reads were
   uploaded. The BioProject holds 52 Nucleotide WGS master records, 53 BioSamples and 52
   assemblies, with no SRA component; the SRA Run Selector returns nothing for the accession.
   Of the 52 assemblies, 40 are scaffold-level and 12 contig-level.

3. **Isolate 16920 is not K. pneumoniae.** The supplementary table calls it *Klebsiella
   pneumoniae* ST-476. BioSample SAMN34101117 and assembly GCA_030235825.1 both register it as
   *Pseudomonas aeruginosa*, and it is the only one of eight ST-476 isolates in the collection
   not called *K. quasipneumoniae*. The strict *K. pneumoniae* count is 16, not 17.

## Established denominators

| Quantity | Value |
|---|---|
| Strict *K. pneumoniae* (after exclusion) | 16 |
| blaCTX-M-15 positive | 15 |
| Carbapenemase positive | 5 |
| Surplus BioSamples excluded | 4 |

## Contents

- `protocol/` analysis plan
- `data/medugu_manifest.csv` the 49 published isolates joined to BioSamples, with both species assignments, MLST and the AMR gene matrix
- `data/kp_assemblies.csv` the 16 deposited *K. pneumoniae* assemblies with GCA and WGS master accessions
- `data/medugu_all52_assembly_stats.csv` assembly statistics for all 52 GCA records of PRJNA952997, retrieved from the NCBI Datasets API
- `scripts/` reconciliation, power calculations and the assembly-level test

Running `python3 scripts/04_assembly_level_mwu.py` reproduces the statistics behind
Amendment 1 and fails loudly if any published value does not hold. No third-party
packages are needed.

## Data sources

| Collection | Accession |
|---|---|
| Afolayan et al. 2021 | ENA PRJEB29739 |
| Medugu et al. 2023 | NCBI PRJNA952997 |
| Kawa et al. 2023 | NCBI PRJNA701275, PRJNA962793 |
| Adesoji et al. 2025 (external validation) | NCBI PRJNA1135675 |

## Authors

Olalekan, A.A.; Ogundeji, R.O.; Akinsanya, M.A.; Chukwu, C.E.; Alagbe, O.A.

## Licence

CC BY 4.0
