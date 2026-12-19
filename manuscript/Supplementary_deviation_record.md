# Deviations, corrections and unregistered additions

Consolidated record for the preregistered reanalysis. The protocol was registered
at Zenodo as v1.0.0 on 8 December 2026, DOI 10.5281/zenodo.24982649, before any
Nigerian outcome was inspected.

**How to read this.** Entries are grouped by what they are, because the groups
carry different evidential weight. Group A is a pinned requirement honoured after
an access problem. Group B is deviations decided before any Nigerian outcome
existed, so they cannot have been chosen to suit a result. Group C is corrections
to our own completed work, made after the benchmark froze and after Nigerian
outcomes were visible; these are the ones that need declaring most plainly. Group
D is work that was never registered and is exploratory.

Every entry says what the protocol required, what was done, why, when relative to
seeing Nigerian outcomes, and what it changed in the reported results.

## Summary

| | Entry | Changed a reported number? |
|---|---|---|
| A1 | ResFinder release reconstructed after access failure | yes, 4 of 26 quantities between database versions |
| B1 | Repeat floor 1500 bp primary, 500 bp retained | yes, reachable cells 91 to 114 |
| B2 | MOB-suite 3.1.9 and a hand-built reference database | no |
| B3 | Species basis of 16 strict *K. pneumoniae* | yes, denominators throughout |
| B4 | MOB-recon settings grid not run | no |
| B5 | Over-collapse accepted, thresholds not refitted | no |
| C1 | Assignment endpoint corrected | yes, 23 to 22, effect +1.000 to +0.9688 |
| C2 | Length-weighted null withdrawn | yes, expectation 26.0 to 4.6-6.4 |
| C3 | Co-location "never" softened to almost never | yes, 0 to 2 of 163 at relaxed cutoffs |
| C4 | Self-check 3 rescoped | no |
| C5 | Median computed by integer halving | yes, 5,152 to 5,152.5 |
| C6 | Transfer claim withdrawn | no, wording only |
| C7 | Three bugs in the reference-support analysis | yes, all within unreported intermediates |
| C8 | Significance bounded by lineage | yes, p 0.0235 to 0.0432 |
| D1-D4 | Four unregistered analyses | new material, nothing superseded |
| E1 | Reference-support stratification of the panel | no, qualifies how 0.948 is read |
| E2 | Co-location in real-pipeline assemblies | no, underpowered and reported as such |
| E3 | Genome-clustered intervals for Table 1 | intervals widen 1.4-1.8x, no estimate changed |
| E4 | Holm adjustment and risk differences | yes, no p-value survives adjustment |
| E5 | geNomad added as a second classifier | new material, one Discussion claim withdrawn |

## A. Pinned requirement honoured after an access problem

### A1. ResFinder release of 30 May 2021

The protocol pins the ResFinder release of 30 May 2021. Every route named in the
protocol was closed in this environment: the CGE distribution points were refused
by the network allowlist, the GitHub repository does not exist, the GitHub API
credential covers only the user's own repositories, and no dated Zenodo snapshot
of that release exists. The benchmark was initially run against the database
bundled with abricate 1.4.0, 3,206 sequences dated 3 April 2026.

The user then added `bitbucket.org` to the allowlist, which made the pinned
release obtainable. It was reconstructed from `genomicepidemiology/resfinder_db`
at commit `6d00142a7d14fccf0b9c6b802cfeea7d97dc6873`, 3,160 sequences, sha256
`70ddcdde83181f43fe46631c036b08f4`, and made primary. The 2026 bundle, sha256
`e0df4d10932cafa32df26f732574c598`, is retained as a documented sensitivity
option.

**Residual deviation.** That commit is dated 20 April 2021, the last on or before
30 May 2021. The reconstruction is therefore the repository state at 20 April
2021, not at 30 May 2021 exactly. No dated artefact for the latter exists.

**Effect.** A full audit of all 26 reported quantities found the resolution table
changes in 4 cells between database versions. The 2021 database is primary
throughout, and every Nigerian figure was additionally confirmed to be identical
under the 2026 bundle. Timing: before the freeze.
Recorded in `RESFINDER_DEVIATION.md`.

## B. Deviations decided before any Nigerian outcome

### B1. Repeat floor of 1500 bp as primary

The registered fragmentation model was built with a 500 bp repeat floor. The
primary analysis uses 1500 bp, with 500 bp retained as a sensitivity arm rather
than discarded.

Two independent measurements agree on 1500 bp. It matches repeat collapse measured
from four real SKESA assemblies within 8 percent at any identity from 95 to 99,
where 500 bp runs 38.5 percent high. It also takes the registered four-profile
design from 91 reachable cells to 114. Six cells remain unreachable at 1500 bp
and were left so: the N50 tolerance stayed at the plus or minus 10 percent fixed
before the panel ran, and no genome was dropped to balance the design.

This was the user's decision, taken on the reachability evidence and recorded
before either arm was run. Timing: before the freeze, before any arm ran.
Recorded in `DEGRADATION_DECISION.md`, `DEGRADATION_REACHABILITY.md` and
`FLOOR_SENSITIVITY.md`.

### B2. MOB-suite version and reference database

The protocol names MOB-recon as Arm B without pinning a version. The first
resolution gave MOB-suite 3.0.0, from 2020, which fails on import against pandas
2.3.3. A dedicated environment with MOB-suite 3.1.9 on Python 3.10 was used
instead. The package ships none of the reference files MOB-recon needs, so the
database was assembled, including an ete3 taxonomy built from the NCBI taxdump
at `ftp.ncbi.nlm.nih.gov`, md5 `b466dd670d18c8d3b21c46d11b244367`, 3,236,848
nodes.

One thing was declined: forging the tool's `status.txt` sentinel to bypass its
own integrity check. Timing: before the freeze.
Recorded in `ARM_B_BLOCKER.md`.

### B3. Species basis of the Nigerian analysis

The primary comparison runs on the 16 assemblies NCBI identifies as *Klebsiella
pneumoniae*, from the 52 under the BioProject. Checking the paper's supplementary
table against BioSample and assembly records before any outcome was opened found
three discrepancies. The isolate LabID 16920, SAMN34101117, is reported as *K.
pneumoniae* by the paper and as *Pseudomonas aeruginosa* by NCBI; it is excluded
from Enterobacterales analyses and the exclusion is recorded. Three assemblies
have no row in the paper's table. Every count states its species basis and
denominator. Timing: before the freeze, before any Nigerian sequence was
examined. Recorded in `MEDUGU_SPECIES_COMPOSITION.md`.

### B4. MOB-recon settings grid not run

A settings grid was built and deliberately not used. Arm A's rules are fixed by
the publication and were not tuned, so tuning only Arm B would answer a different
question. Arm B ran at shipped defaults. Timing: before the freeze.

### B5. Over-collapse accepted rather than refitted

Validation on three genomes beyond the pilot showed the fragmentation model
over-collapses repeat sequence on all four, by 9 to 54 percent, and never
under-collapses. The thresholds were left at 500 bp and 95 percent because the
error varies threefold across genomes and refitting to such a statistic would be
fitting noise. The consequence, that both arms face a harder problem than real
assemblies of these genomes present, is recorded rather than corrected. Timing:
before the freeze. Recorded in `MODEL_VALIDATION.md`.

## C. Corrections made after the freeze

These are corrections to our own completed work, made with Nigerian outcomes
visible. None alters the frozen benchmark, whose release at tag
`benchmark-frozen`, commit `ebc542528b03b571e5a3211381386d0dec74ef8b`, preserves
its state.

### C1. Assignment endpoint

The paired comparison and the permutation test initially counted MOB-suite's
`molecule_type` of `chromosome` as an assignment. An audit of that field had
already established that it is exactly the absence of a primary cluster
assignment, never positive chromosomal evidence, so counting it contradicted the
project's own finding. The endpoint was corrected to a positive plasmid-cluster
assignment.

MOB-recon assignments fell from 23 of 23 to 22 of 23. The mean per-genome
difference in the proportion of occurrences assigned fell from +1.000 to +0.9688.
The genome-level permutation p was unchanged at 3.05e-05, because the affected
genome retains one assigned occurrence of two. A derived
`localisation_interpretation` column now carries the project's reading while
`molecule_type` is preserved verbatim. Raised in review.

### C2. Length-weighted null withdrawn

`ARM_A_NON_TRANSFER.md` originally reported a length-weighted permutation null
predicting 26.0 co-locating contigs against 0 observed, and concluded that genes
and replicon markers are segregated far beyond chance. That null assumed
independent placement in proportion to contig length, which real drafts do not
follow. Measured cohorts give 2.85 and 3.95 percent, predicting 4.6 and 6.4 for
163 gene-bearing contigs, with P(0) of 0.0090 and 0.0014.

The direction of the finding stands; its magnitude does not. The
far-beyond-chance claim is withdrawn from all three documents that carried it.

### C3. Co-location "never" softened

The claim that no gene-bearing contig carries a replicon marker was true at the
frozen cutoffs and too strong as stated. At 40 percent coverage and 70 percent
identity, 2 of 163 gene-bearing contigs gain a marker, one of them carrying a
target gene, on an IncFII hit of 72.10 percent identity. Both thresholds are now
reported throughout.

### C4. Self-check 3 rescoped

Check 3 asserted that no Medugu sequence had ever been downloaded, while
searching only the benchmark cache. After the Nigerian assemblies were downloaded
into a separate directory it continued to pass while asserting something untrue.
It now asserts the narrower claim that still holds, that nothing Nigerian entered
the benchmark's computation, and reports which phase a run is in. No rule,
setting, parameter, seed or reported quantity changed. Recorded in
`SELF_CHECK_RESCOPE.md`.

### C5. Median by integer halving

An even-numbered median was computed by integer halving, reporting 5,152 bp for a
true median of 5,152.5 bp, a length no contig has. The reviewed draft results
paragraph also carried 5,144, which is the median across all 23 occurrences
rather than the 22 assigned.

### C6. Transfer claim withdrawn

The wording that MOB-recon's transfer from benchmark to Nigerian data is "more
plausible" than Arm A's was withdrawn. What transfers is the mechanism, since
MOB-recon requires no co-location; this explains why it produces output where the
rules produce none and says nothing about whether that output is correct. Raised
in review.

### C7. Three bugs in the reference-support analysis

Found and fixed while characterising reference support. The BLAST subject
identifier is `gb|ACC|`, so taking the last pipe-delimited field gave an empty
accession and reported every cluster lookup as unknown. A `max_target_seqs` of 25
censored the count of matching references at exactly 25, which was the quantity
being measured. Cluster shares computed from HSP lines against distinct
references produced an impossible 129.3 percent. All three were in intermediates
that had not been reported.

### C8. Significance bounded by lineage

The genome-level Fisher tests treated the 16 Nigerian assemblies as 16
independent draws. MLST gives 10 sequence types for those 16 genomes, with 4 of
the 5 repeated types carrying an identical target-gene profile, against 33 types
across the 40-genome comparison cohort. Repeating the primary comparison with the
sequence type as the unit gives 0 of 10 against 11 of 33, p = 0.0432, where the
genome unit gave 0.0235. Both units are reported and the conservative one is
quoted.

## D. Unregistered additions, exploratory

None of these was in the protocol. They are reported as exploratory and none
supersedes a registered outcome.

- **D1.** Characterisation of the reference support behind the 22 assignments:
  alignment identity and coverage against the installed reference set, breadth of
  reference matching, bin composition and a graded support classification.
  `scripts/28_medugu_reference_support.py`, `MOB_REFERENCE_SUPPORT.md`.
- **D2.** Co-location measured in two comparison cohorts, the deposit's other 36
  assemblies and 40 *K. pneumoniae* drafts from 40 unrelated deposits, to test
  whether Arm A's silence is the pipeline or the isolates.
  `scripts/29_colocation_cohort.py`, `scripts/30_colocation_compare.py`,
  `COLOCATION_COHORTS.md`.
- **D3.** The lineage-level bound in C8. `scripts/31_colocation_lineage.py`.
- **D4.** Audit of what MOB-suite's `molecule_type` asserts, across all 30,738
  contigs of both datasets, 3,777 Nigerian and 26,961 simulated.
  `MOB_MOLECULE_TYPE_SEMANTICS.md`.

## Timing discipline

No Nigerian assembly sequence was downloaded or gene-called until the benchmark
was frozen and released. `scripts/17_self_check.py` check 3 verified this
continuously during the benchmark phase and, since C4, verifies the narrower
claim that nothing Nigerian entered the benchmark's computation. All 26 checks
pass at the time of writing.

Groups A and B were settled before any Nigerian outcome existed. Group C was
settled afterwards, and every entry in it either corrects an error in our own
work or narrows a claim; none widens one. Group E was added during revision, after
external review; E4 weakened a claim we had made and E5 forced the withdrawal of a
Discussion generalisation.

## E. Post-review additions (referee revision, December 2026)

Every entry in this group is an unregistered analysis run to answer an external referee. In each case the outcome was unknown when the analysis was chosen. None supersedes a registered result; E1 to E4 test or qualify results already reported, and E5 adds a method.

### E1. Reference-support stratification of the panel

Asked whether Arm B's calibration is circular, because the panel's own plasmids may sit in MOB-suite's reference database. Each of the 127 panel plasmid replicons was aligned against that database and Arm B sensitivity stratified by the support found. 7 are present under their own accession, 68 more under another accession at 95 per cent coverage and 99 per cent identity, and none is novel. Sensitivity does not track that support: MOB-recon's lowest stratum sensitivity, 0.906, falls in the best-represented group, and its advantage over R1 is largest where support is weakest. Reported in Results and Table S5. Changed no previously reported number; it qualifies how the 0.948 should be read.

### E2. Co-location in real-pipeline assemblies of four panel genomes

Asked whether the gap between the panel's 14.84 per cent co-location and the real cohorts' 2.85 and 3.95 per cent reflects the fragmentation model or the panel's selection. Co-location was recomputed in the existing ART and SKESA assemblies of the four model-validation genomes and in the degraded versions of the same four, both sides recalled against one database so the contrast is internal: 2.17 per cent against 8.87 per cent, a 4.08-fold ratio, Fisher p = 0.1840. The direction supports the model account and the test is underpowered; it is not reported as settling the question. Because both sides use a 2026 database snapshot, neither figure is comparable with the manuscript's 14.84 per cent.

### E3. Genome-clustered intervals for Table 1

Each true occurrence is scored under up to four target profiles, so the occurrence-level Wilson intervals originally shown treated repeated scorings as independent. Clustered intervals from 10,000 genome resamples are now reported in the text and the table's own intervals are labelled descriptive. The intervals widen 1.4 to 1.8 times; no point estimate changed.

### E4. Multiplicity adjustment and effect sizes

The three co-location comparisons were reported as unadjusted marginal p-values. A Holm adjustment across them gives 0.0705, 0.0864 and 0.0864, so none survives at 0.05; this is now stated. Risk differences with Newcombe intervals were added. **This weakened a reported claim.**

### E5. A second classifier (geNomad)

**Category: unregistered analysis, added after external review, outcome not known when
the design was fixed.**

Referee point 5 asked for a second reference-based classifier on both the degraded panel
and the Nigerian collection, to test whether the limitation attributed to reference-based
methods generalises beyond MOB-recon and whether the 22-of-23 assignment propensity is
tool-specific. geNomad 1.13.0 was added with database v1.9.

Two design choices were made after the data were in hand and are declared here.

1. **Scope on the panel.** geNomad was run on one target profile, Clo_Nhi, rather than
   all four, for all genomes reaching it (27 of 30 cells). Clo_Nhi is the profile whose
   contiguity most closely matches the Nigerian deposits on both axes: median 175 contigs
   against the deposits' median of 208, and median N50 278,971 bp against 269,393 bp. The
   four-profile grid exists to probe the registered arms' sensitivity to contiguity; for a
   post-hoc fourth method, evaluating at the contiguity of the application material is the
   most informative single choice. Running all 114 cells was not done. Any reader
   preferring the full grid should treat the geNomad figures as conditional on this profile.

2. **Endpoint.** geNomad classifies each contig as plasmid, chromosome or virus. It does
   not produce plasmid cluster assignments, so its output is **not** comparable with the
   corrected Arm B endpoint (plasmid_cluster_assignment). It is comparable with a
   per-contig plasmid call, which is what the proximity rules make and what MOB-recon's
   molecule_type field reports. Comparisons are drawn on that basis only, and this is
   stated wherever geNomad figures appear.

Neither choice was registered. Both were made to answer a reviewer, and the result was
unknown when they were made.

**Outcome.** 26 of the 27 Clo_Nhi cells completed. GCF_990135775.1__Clo_Nhi failed twice
at the same mmseqs prefilter step in annotation and is excluded; it is unremarkable in
size at 175 contigs and 5.7 Mb, so the cause is not evident. No workaround was attempted,
because running one cell under different settings would make it non-comparable with the
other 26. Six further cells reported a non-zero exit from an early prefilter error but
completed with full marker annotation, and were retained after their gene counts, marker
enrichment, hallmark counts and plasmid scores were checked against the other twenty and
found indistinguishable, with no missing marker values in either group.

**A conclusion withdrawn during the revision.** An interim reading of the geNomad panel
result, taken on 20 of 27 cells, concluded that geNomad was the weaker classifier on both
axes and that its lower assignment propensity was lower sensitivity rather than caution.
That compared independent confidence intervals rather than testing the paired data. Exact
McNemar on the occurrences all methods scored gives p = 0.125 between the two classifiers,
so the difference is not established, and the claim was withdrawn before it reached the
manuscript. A separate scoring error in the first pass, which treated a correct withholding
on a chromosomal occurrence as a false positive, had inverted specificity for the rules and
MOB-recon and pointed to the opposite conclusion again; it was caught because R2 and R3
showed 0.000 specificity against 1.000 in the main panel table.
