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
and the same verdicts throughout. Twenty-three target-gene occurrences: 15
blaCTX-M-15, 4 blaNDM-1, 3 blaOXA-48, 1 blaNDM-5.

**There is no closed genome behind these assemblies.** No sensitivity,
specificity or accuracy is computed here, and none can be. What follows is each
arm's calls and a test of how often each arm assigns at all.

## 1. The two arms

| | Assigns a plasmid | Assigns chromosome | Makes no claim |
|---|---|---|---|
| R1, same record | 0 of 23 | n/a | 23 |
| R2, within 1 kb | 0 of 23 | n/a | 23 |
| R3, within 10 kb | 0 of 23 | n/a | 23 |
| MOB-recon | 22 of 23 | 1 of 23 | 0 |

Arm A places none of the 23 genes. `data/ARM_A_NON_TRANSFER.md` establishes that
this is not an identifier mismatch, not scarcity, not fragmentation and not quite
a threshold artifact: relaxing marker detection to 40 percent coverage and 70
percent identity would let R1 assign 1 of 23, on a hit of 72.10 percent identity
that no PlasmidFinder usage would accept.

Arm B places all 23. The contigs it placed are short, from 1,944 to 16,879 bp with
a median of 5,144, which is the length range on which Arm A has nothing to work
with because the co-located marker is on another contig.

## 2. By gene

| Gene | Occurrences | MOB-recon plasmid | MOB-recon chromosome |
|---|---|---|---|
| blaCTX-M-15 | 15 | 15 | 0 |
| blaNDM-1 | 4 | 4 | 0 |
| blaOXA-48 | 3 | 3 | 0 |
| blaNDM-5 | 1 | 0 | 1 |

## 3. Assignment propensity, with the genome as the unit

The 23 occurrences come from 16 genomes, so they are not independent: two copies
in one isolate share its assembly, its plasmid content and its sequencing. An
exact McNemar over 23 pairs returns p < 1e-6 and **overstates the evidence**. It
is reported here only to be set aside.

Treating the genome as what was sampled, a sign-flip permutation on each genome's
difference in assignment rate, enumerated exactly over all 65,536 assignments:

| Comparison | Mean per-genome difference | Genomes favouring MOB-recon | p |
|---|---|---|---|
| MOB-recon minus R1 | +1.000 | 16 of 16 | 3.05e-05 |
| MOB-recon minus R2 | +1.000 | 16 of 16 | 3.05e-05 |
| MOB-recon minus R3 | +1.000 | 16 of 16 | 3.05e-05 |

**p = 3.05e-05 is the figure to report.** It is the smallest value 16 genomes can
produce: every genome favours MOB-recon, and 2 / 2^16 is the two-sided floor. The
evidence is bounded by having 16 isolates, not by the effect.

This tests how often each arm assigns. It does not test whether an assignment is
right, and nothing in this collection can.

## 4. What MOB-recon's one chromosome call rests on

`GCA_030236085.1`, blaNDM-5 on contig `JARUOX010000051.1`, 4,466 bp.

| Field | Value |
|---|---|
| molecule_type | chromosome |
| primary_cluster_id | - |
| rep_type(s) | - |
| relaxase_type(s) | - |
| mash_nearest_neighbor | - |
| repetitive_dna_type | IS5D, ISKox3 |

Every field that could carry positive evidence is empty, and the contig is
flagged as holding two insertion sequences. `data/MOB_MOLECULE_TYPE_SEMANTICS.md`
shows that in both datasets `chromosome` means exactly the absence of a cluster
assignment, never a positive chromosomal identification.

So this is better described as MOB-recon failing to place a 4.5 kb IS-dominated
contig than as locating blaNDM-5 on the chromosome. It should be reported as not
placed, with the label noted. Treating it as a chromosomal finding for a gene
whose usual carriage is plasmid-borne would read a positive result out of a
residual.

Correspondingly, Arm B's plasmid share should be read as 22 of 23 placed on a
plasmid and 1 not placed, rather than 22 plasmid against 1 chromosome.

| Arm B plasmid share | Estimate | 95 percent interval |
|---|---|---|
| Occurrence-level Wilson | 0.957 | 0.790 to 0.992 |
| Genome-clustered bootstrap | 0.957 | 0.864 to 1.000 |

The clustered interval is the one to use, for the reason in section 3.

## 5. Plasmid clusters carrying the target genes

Nine distinct MOB-suite primary clusters across the 22 placed occurrences.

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

Two clusters carry both blaCTX-M-15 and blaNDM-1. Nothing here establishes that
these are the same plasmid in different isolates: a shared primary cluster is a
similarity threshold in MOB-suite's reference set, not an identity claim, and
testing relatedness would need a separate analysis that this reanalysis did not
register.

## 6. What this does and does not support

Supported:

- In this collection the publication-compatible proximity rules localise no
  resistance gene to a plasmid, and the classifier localises 22 of 23 to one.
- The two arms differ in assignment propensity, with every one of the 16 genomes
  pointing the same way, p = 3.05e-05.
- The classifier works on the short contigs where the rules cannot, which is
  where these genes are.

Not supported, and not to be claimed:

- Any accuracy figure for either arm in this collection. The benchmark supplies
  accuracy for simulated drafts, and `ARM_A_NON_TRANSFER.md` shows its Arm A
  figures do not transfer here.
- That Arm B's 22 plasmid calls are correct. Its benchmark sensitivity of 0.948
  was measured where co-location was present and its mechanism does not depend on
  co-location, which makes transfer more plausible than Arm A's but not
  established. Its own untested exposure is how well MOB-suite's reference set
  represents Nigerian plasmids.
- That blaNDM-5 is chromosomal.
- That genes sharing a primary cluster sit on the same plasmid.
- Anything about the 36 non-*K. pneumoniae* assemblies in the deposit, which were
  not analysed.

## Reproducing

```
scripts/24_medugu_arm_b.py            # MOB-recon, 16 assemblies, 27.9 min
scripts/25_medugu_arm_a.py --gene-db resfinder2021
scripts/26_medugu_paired.py --gene-db resfinder2021
scripts/27_medugu_clustered.py --gene-db resfinder2021
```

Outputs `data/medugu_paired_resfinder2021.csv`, one row per occurrence with both
arms' verdicts, the contig and its length, the nearest marker and the gap to it,
and MOB-recon's cluster assignments.
