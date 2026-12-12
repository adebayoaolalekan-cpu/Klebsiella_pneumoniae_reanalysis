# Frozen reference benchmark

Everything the Nigerian analysis is calibrated against, recorded before any
Medugu outcome is opened. Nothing in this list may be changed in response to
Nigerian results. If something has to change afterwards, it is a new protocol
deviation and is documented as one, not folded back into this benchmark.

## Frozen method definitions

**Arm A**, the publication-compatible rules, fixed and untuned:

| Rule | Definition |
|---|---|
| R1 | a plasmid replicon marker anywhere on the same sequence record as the gene |
| R2 | a marker within 1,000 bp of the gene on that record |
| R3 | a marker within 10,000 bp of the gene on that record |

Gap is measured between interval edges, zero when the gene and marker overlap or
abut (`gap()` in `scripts/13_arm_a_score.py`, unit-tested at the overlap,
abutting and either-side cases).

**Arm B**: MOB-recon at shipped defaults, `molecule_type` per contig. No settings
grid was run, so the comparison is untuned against untuned by design.

**Scoring**: an occurrence is resolved when it sits on a contig standing for
exactly one place in the closed genome, copy-ambiguous when the contig stands for
two or more, not recovered when the gene is not called. Copy-ambiguous and not
recovered are excluded from every confusion matrix rather than forced into a call.

## Frozen software and database provenance

| Component | Version | Provenance |
|---|---|---|
| abricate | 1.4.0 | ResFinder 3,206 seqs dated 2026-Apr-3, sha256 `e0df4d10932cafa32df26f732574c598`; PlasmidFinder 488 seqs |
| ResFinder, registered | 30 May 2021 | Bitbucket `genomicepidemiology/resfinder_db` commit `6d00142a7d14fccf0b9c6b802cfeea7d97dc6873`, 3,160 seqs, sha256 `70ddcdde83181f43fe46631c036b08f4` |
| MOB-suite | 3.1.9 | database v3.1.8, DOI 10.5281/zenodo.10304948, published 2023-12-08, archive md5 `670e293e4ff1918db5b654278a60bea8` |
| NCBI taxonomy for ete3 | 2026-12-10 | taxdump.tar.gz md5 `b466dd670d18c8d3b21c46d11b244367`, 3,236,848 nodes |
| mlst | 2.35.0 | |
| blastn | 2.16.0 | |
| ART | MiSeq v3 profile | 2x250, 30-fold, 450 bp inserts, 50 bp spread, seed 42 |
| SKESA | 2.5.1 | 2 cores |

## Frozen fragmentation model

Repeat floor 1500 bp at 95 percent identity for the primary analysis, 500 bp
retained as the sensitivity arm. Seed 42 throughout. N50 tolerance plus or minus
10 percent, fixed before the panel ran and not relaxed afterwards.

Components: A, repeat collapse by self-alignment with family detection via
union-find, alternative origins recorded as whole family-member intervals; B1,
interior breaks, length-proportional, fitted per seed to the N50 target; B2, end
shaving with fragment lengths drawn from `medugu_tail_pool.txt`, the deposited
sub-20 kb sequence lengths of the 16 Medugu *K. pneumoniae* assemblies.

Target profiles, crossed from the observed quartiles: (175 contigs, 151,653 N50),
(175, 281,174), (298, 151,653), (298, 281,174).

## Frozen panel

30 closed reference genomes, 17 African, 19 sequence types, 18 countries, all 10
carbapenemase families, 78 target gene occurrences with established true
locations. Listed in `data/benchmark_panel.csv`, truth in
`data/benchmark_truth.csv`.

Degraded panel: 114 cells at the primary floor, 91 at the sensitivity floor, with
truth manifests in `data/degraded_panel_manifest_{1500,500}.csv.gz`.

## Frozen results

| Document | Contents |
|---|---|
| `BENCHMARK_REPORT.md` | the whole benchmark, every figure computed from `data/` |
| `data/FLOOR_SENSITIVITY.md` | the repeat-floor sensitivity analysis |
| `data/RESFINDER_DEVIATION.md` | the 2021 versus 2026 database comparison |
| `data/db_version_audit_1500.csv` | machine-readable diff of all 26 quantities |
| `data/MODEL_VALIDATION.md` | fragmentation model validated on four genomes |
| `data/DEGRADATION_REACHABILITY.md` | repeat-floor reachability and the threshold sweep |
| `data/DEGRADATION_DECISION.md` | why 1500 bp is primary and how to read the sensitivity arm |
| `data/PROXIMITY_CEILING.md` | closed-genome gene-to-marker distances |
| `data/MEDUGU_SPECIES_COMPOSITION.md` | the species basis for the Nigerian analysis |

Headline, primary floor, both arms on the same 296 occurrences:

| Method | Sensitivity | Genome-clustered CI | Specificity | End-to-end |
|---|---|---|---|---|
| R1 | 0.377 | 0.250 to 0.509 | 0.818 | 28.0% |
| R2 | 0.000 | 0.000 to 0.000 | 1.000 | 0.0% |
| R3 | 0.227 | 0.121 to 0.342 | 1.000 | 16.9% |
| MOB-recon | 0.948 | 0.896 to 0.993 | 0.864 | 70.5% |

Paired difference against R1: +0.571 (+0.414 to +0.720) genome-clustered, with a
genome-level permutation p below the 1/4001 resolution floor.

## Decisions carried into the Medugu analysis

1. **Database.** The reconstructed 30 May 2021 ResFinder release is primary,
   because that is what the protocol registered. The 2026 bundle is a documented
   sensitivity option. Both are built and checksummed above.
2. **Species.** The primary comparison runs on the 16 strict *K. pneumoniae*
   assemblies. Every count states its species basis and denominator. The
   *Pseudomonas aeruginosa* isolate is excluded from Enterobacterales analyses and
   the exclusion recorded. See `data/MEDUGU_SPECIES_COMPOSITION.md`.
3. **No reopening.** Rule definitions, classifier settings, the degradation model
   and its seed are closed. Any later change is a new deviation.

## Verification

`scripts/17_self_check.py` passes 26 of 26 invariants, including that no Medugu
assembly appears in any analysis cache, that no Medugu sequence was downloaded,
and that the only Medugu data held is accessions and deposited sequence lengths.
