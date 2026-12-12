# The Nigerian comparison

Primary analysis of the registered reanalysis. Arm A and Arm B applied to the 16
Medugu *K. pneumoniae* drafts under the frozen protocol, with no rule definition,
classifier setting, degradation parameter or seed reopened.

Basis and denominators, stated once and applying throughout. Sixteen assemblies
that NCBI identifies as *Klebsiella pneumoniae*, from the 52 in the Medugu
deposit. The *Pseudomonas aeruginosa* isolate (LabID 16920, SAMN34101117), which
the paper reports as *K. pneumoniae*, is excluded, as recorded in
`data/MEDUGU_SPECIES_COMPOSITION.md`. Gene calls from the reconstructed 30 May
2021 ResFinder release; the 2026 bundle returns the same 23 target occurrences
and every figure below unchanged. Twenty-three target-gene occurrences: 15
blaCTX-M-15, 4 blaNDM-1, 3 blaOXA-48, 1 blaNDM-5.

**There is no closed genome behind these assemblies.** No sensitivity,
specificity or accuracy is computed here, and none can be. Every figure below is
an assignment outcome. The word accuracy does not apply to any of them.

This study demonstrates a method effect. It does not demonstrate the biological
accuracy of the 22 plasmid assignments, and the two conclusions are kept apart
throughout. The reliability of a reference-dependent assignment is conditional on
the representativeness of the reference set, which section 6b characterises and
does not establish.

## 1. Final classification

| Outcome | Arm A (R1, R2, R3) | MOB-recon |
|---|---|---|
| Plasmid-cluster assignment | 0 of 23 | 22 of 23 |
| Positive chromosomal localisation | 0 | 0 |
| No confident localisation | 23 of 23 | 1 of 23 |

The middle row is zero for both arms and is shown rather than omitted, because
neither arm produces a positive chromosomal finding. Arm A's rules ask only
whether a gene is plasmid-borne. MOB-recon's `chromosome` label is the absence of
a plasmid-cluster assignment, not evidence of chromosomal origin, as section 4
sets out.

Each of R1, R2 and R3 assigns nothing. `data/ARM_A_NON_TRANSFER.md` establishes
that this is not an identifier mismatch, not fragmentation and not quite a
threshold artifact: relaxing marker detection to 40 percent coverage and 70
percent identity would let R1 assign 1 of 23, on a hit of 72.10 percent identity
that no PlasmidFinder usage would accept.

`data/COLOCATION_COHORTS.md` sets the rate this should be read against.
Gene-to-replicon co-location is uncommon in all real short-read drafts measured,
at 2.85 percent of gene-bearing contigs in the same deposit's other 36
assemblies and 3.95 percent across 40 unrelated *K. pneumoniae* deposits. The
registered 16 sit at the bottom of that range rather than far below a high
baseline, with 0 of 16 genomes showing any co-location against 11 of 40
elsewhere, Fisher p = 0.0235. The deposit's CLC pipeline is not the explanation,
since its other assemblies co-locate at the usual rate.

## 2. By gene

| Gene | Occurrences | Plasmid-cluster assignment | No confident localisation |
|---|---|---|---|
| blaCTX-M-15 | 15 | 15 | 0 |
| blaNDM-1 | 4 | 4 | 0 |
| blaOXA-48 | 3 | 3 | 0 |
| blaNDM-5 | 1 | 0 | 1 |

Arm A assigns none of these, so the column is omitted rather than printed as
four zeros.

## 3. Assignment propensity, with the genome as the unit

**Endpoint: propensity to produce a positive plasmid-cluster assignment.** Not
accuracy, and not successful biological localisation.

The 23 occurrences come from 16 genomes, so they are not independent: two copies
in one isolate share its assembly, its plasmid content and its sequencing. An
exact McNemar over the 22 discordant pairs returns p < 1e-6 and **overstates the
evidence**. It is reported here only to be set aside.

Treating the genome as what was sampled, a sign-flip permutation on each genome's
difference, enumerated exactly over all 65,536 sign assignments. Two statistics,
because they are different outcomes and the choice changes the effect estimate:

| Statistic | MOB-recon minus each of R1, R2, R3 | Genomes favouring MOB-recon | p |
|---|---|---|---|
| (a) mean difference in the proportion of a genome's occurrences assigned | +0.9688 | 16 of 16, all non-zero | 3.05e-05 |
| (b) mean difference in whether a genome has at least one assignment | +1.0000 | 16 of 16, all non-zero | 3.05e-05 |

Statistic (a) is the one to lead with, and it is +0.969 rather than +1.000
because one genome, `GCA_030236085.1`, has two target occurrences of which one is
assigned. Statistic (b) is exactly +1.000 because every one of the 16 genomes has
at least one assignment. Both must be labelled, since an unlabelled "+1.000"
silently means (b).

**p = 3.05e-05 is the figure to report, and it is a floor.** Every genome points
the same way, and 2 / 2^16 is the smallest two-sided value 16 genomes can
produce. The evidence is bounded by having 16 isolates, not by the size of the
effect.

## 4. The occurrence with no confident localisation

`GCA_030236085.1`, blaNDM-5 on contig `JARUOX010000051.1`, 4,466 bp.

| Field | Value |
|---|---|
| molecule_type, as MOB-suite wrote it | chromosome |
| primary_cluster_id | - |
| rep_type(s) | - |
| relaxase_type(s) | - |
| mash_nearest_neighbor | - |
| repetitive_dna_type | IS5D, ISKox3 |
| derived localisation_interpretation | unplaced_no_primary_cluster |

Every field that could carry positive evidence is empty, and the contig holds two
insertion sequences. `data/MOB_MOLECULE_TYPE_SEMANTICS.md` shows that across
3,239 Nigerian and 24,347 simulated chromosome-labelled contigs, not one carries
a plasmid cluster, while every plasmid-labelled contig does. So `chromosome` is
precisely the absence of a cluster assignment.

This occurrence is therefore classified **unplaced, not chromosomal**. Treating it
as a chromosomal finding for a gene whose usual carriage is plasmid-borne would
read a positive result out of an empty record.

The raw `molecule_type` is preserved verbatim in the output. The reading of it
lives in a separate derived column, `localisation_interpretation`, so that
MOB-suite's output and this project's interpretation of it are never conflated.

| Proportion of occurrences receiving a plasmid-cluster assignment | Estimate | 95 percent interval |
|---|---|---|
| Occurrence-level Wilson | 0.957 | 0.790 to 0.992 |
| Genome-clustered bootstrap | 0.957 | 0.864 to 1.000 |

The clustered interval is the one to use, for the reason in section 3. **It
describes uncertainty around the proportion assigned. It is not an accuracy
interval**, and 0.957 is not a 95.7 percent accuracy.

## 5. Why the two arms differ

The 22 assigned contigs run from 1,944 to 16,879 bp, median 5,152.5. Across all
23 occurrences the median is 5,144.

Contig length is not what stops Arm A. A contig of a few kilobases can hold a
replicon and a resistance cassette together, and plasmid backbones commonly place
them that close. What prevents a call is the absence of the relevant marker on the
same sequence record, so the same-record and within-distance conditions cannot be
satisfied whatever the contig's length.

The defensible statement is this. MOB-recon assigned the resistance-gene-bearing
contigs to plasmid clusters despite the absence of the co-located replicon
markers the publication-compatible proximity rules require. That demonstrates a
difference in the sequence information and classification criteria the two
approaches use. It does not establish the correctness of either set of
assignments.

## 6. MOB-suite primary plasmid clusters associated with the detected occurrences

Nine distinct primary clusters across the 22 assigned occurrences.

| Cluster | Occurrences | Genes |
|---|---|---|
| AA405 | 6 | blaCTX-M-15, blaNDM-1 |
| AA002 | 3 | blaOXA-48 |
| AA277 | 3 | blaCTX-M-15 |
| AA276 | 3 | blaCTX-M-15 |
| AA019 | 2 | blaCTX-M-15, blaNDM-1 |
| AA513 | 2 | blaCTX-M-15 |
| AA553 | 1 | blaCTX-M-15 |
| AA554 | 1 | blaCTX-M-15 |
| AE971 | 1 | blaCTX-M-15 |

These are clusters associated with the detected resistance-gene occurrences, not
nine plasmids. Two clusters, AA405 and AA019, are associated with occurrences of
both blaCTX-M-15 and blaNDM-1, which is worth reporting as possible co-occurrence
of different resistance-gene families within related plasmid sequence groups.

A shared primary cluster is a similarity threshold in MOB-suite's reference set.
It does not establish that the genes sit on the same individual plasmid, that one
plasmid circulates between isolates, that any transmission occurred, or that the
isolates are epidemiologically related. These are hypotheses for further work and
none was registered in this reanalysis.

## 6b. What the 22 assignments rest on

`data/MOB_REFERENCE_SUPPORT.md` characterises the reference support behind each
assignment. It does not validate localisation and cannot, since the classifier
and its reference set are not independent ground truth. Four findings constrain
how the 22 may be read.

**The contigs are not novel to the reference set.** All 22 align to deposited
plasmids at 99.94 to 100 percent identity, with query coverage of 81 to 100
percent. Robertson and Nash's caution about novel plasmids lacking database
similarity does not describe this collection.

**But their sequence does not select the cluster.** Each contig matches between
150 and 4,864 deposited plasmids, median 2,275, spanning 17 to 580 primary
clusters, median 266. The share of matched plasmids lying in the assigned cluster
has a median of 0.6 percent. That is what a resistance gene in a mobile context
looks like against a plasmid database: the sequence recurs across much of the
deposited population and so carries little information about which plasmid it
came from.

**The reference evidence is bin-level, not contig-level.** In all 49 cases where
an assembly's cluster holds two or more contigs, every contig carries the same
Mash nearest neighbour and distance, so the field describes the reconstructed bin
and the gene-bearing contig inherits it. The claim is therefore not that the
gene's contig resembles a plasmid, but that it was binned with contigs that
collectively do. Whether it belongs in that bin is untested. No gene-bearing
contig carries a replicon or relaxase of its own, in 22 of 22, which independently
confirms the Arm A result through MOB-suite's own marker database.

**The 22 are not of uniform quality: 16 stronger, 6 weaker.** The stronger 16
sit in bins carrying a replicon, 13 also a relaxase, with bin length 0.81 to 1.37
times the cluster's reference median. All six weaker assignments are
blaCTX-M-15; their bins carry no marker, or depart from the reference median by
more than twofold, or sit near the 0.05 Mash threshold, and in two cases the bin
is the gene-bearing contig alone. Cluster AA513, assigned to two of them, has
*Salmonella enterica* as its commonest reference host and reference plasmids
smaller than either Nigerian contig placed in it.

Regional representation could not be assessed at all: the installed reference
table carries organism and taxid and no geographic or collection-date column.

## 7. What this does and does not support

Supported:

- In this collection the publication-compatible proximity rules assign no
  resistance gene to a plasmid, and the classifier assigns 22 of 23 to a plasmid
  cluster.
- The two arms differ in propensity to produce a plasmid-cluster assignment, with
  all 16 genomes pointing the same way, p = 3.05e-05.
- The classifier assigns short gene-bearing contigs that carry no co-located
  replicon marker, which is a difference in criteria rather than in correctness.
- The chromosome-labelled occurrence shows why a software output category needs
  interpretation before it becomes a biological finding.
- The 22 assignments differ in what they rest on, and 16 of them rest on bins
  with independent replicon evidence while 6 do not.

Not supported, and not to be claimed:

- Any accuracy, sensitivity or localisation-accuracy figure for either arm in this
  collection. The benchmark supplies accuracy for simulated drafts, and
  `ARM_A_NON_TRANSFER.md` shows its Arm A figures do not transfer here.
- That Arm B's 22 assignments are correct, or that its benchmark accuracy
  transfers to this collection. What transfers is the mechanism, not the
  accuracy: MOB-recon does not require co-location, which explains why it
  produces output where the rules produce none, and explains nothing about
  whether that output is right. Section 6 sets out what the assignments rest on.
- That blaNDM-5 is chromosomal.
- That genes sharing a primary cluster sit on the same plasmid, or that any
  cluster represents transmission.
- That MOB-suite's reference set represents Nigerian plasmid diversity. The
  question was not addressable here, because the installed reference table holds
  no geographic metadata.
- Anything about the 36 non-*K. pneumoniae* assemblies in the deposit, which were
  not analysed.

## 8. Correction made before freezing

The first version of this analysis counted MOB-suite's residual `chromosome`
label as an assignment, which contradicted the semantics established in section
4. Correcting the endpoint to positive plasmid-cluster assignment changed two
things and left one unchanged:

| | Before | After |
|---|---|---|
| MOB-recon assignments | 23 of 23 | 22 of 23 |
| Mean per-genome difference, statistic (a) | +1.000 | +0.9688 |
| Genome-level permutation p | 3.05e-05 | 3.05e-05 |
| Median length of assigned contigs | 5,144 (all 23) | 5,152.5 (the 22 assigned) |

The p-value is unchanged because the affected genome still has one assigned
occurrence of two, so its per-genome difference is +0.5, still positive, and all
16 genomes still favour MOB-recon. Had that genome held only the unplaced
occurrence, its difference would have been zero and both the effect and the
p-value would have moved. The check was worth making rather than assuming.

A second small correction: the median of an even-numbered set was being computed
by integer halving, which reported 5,152 for a true median of 5,152.5, a length
no contig has.

## Reproducing

```
scripts/24_medugu_arm_b.py            # MOB-recon, 16 assemblies, 27.9 min
scripts/25_medugu_arm_a.py --gene-db resfinder2021
scripts/26_medugu_paired.py --gene-db resfinder2021
scripts/27_medugu_clustered.py --gene-db resfinder2021
```

Outputs `data/medugu_paired_resfinder2021.csv`, one row per occurrence with both
arms' verdicts, MOB-suite's raw `molecule_type`, the derived
`localisation_interpretation`, the contig and its length, the nearest marker and
the gap to it, and the cluster assignments.
