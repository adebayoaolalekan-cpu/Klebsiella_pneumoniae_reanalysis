# Arm B reference-database circularity (referee major point 1)

## What was asked

State whether the 30 panel genomes' plasmids are present in the installed MOB-suite
reference set (cluster database 3.1.8, 23,240 plasmids), and if so either re-run the
calibration with them held out, or report each panel plasmid's identity to its nearest
reference and stratify the sensitivity by it.

## Presence in the reference set

The panel holds 127 plasmid replicons. Reference headers carry bare GenBank accessions
(CP031654), panel replicons carry RefSeq accessions (NZ_CP015501.1), so the comparison
was made on the GenBank-equivalent accession.

- 7 of 127 are present under their own accession, drawn from 2 of the 30 genomes.
- Megablast of all 127 against ncbi_plasmid_full_seqs.fas (1,752,853 HSPs) gives, for
  each plasmid, the best non-self reference by union query coverage:

  | nearest other reference | n | of which >=99% identity |
  |---|---|---|
  | >=95% query coverage | 81 | 68 |
  | 80 to 95% | 25 | 6 |
  | 50 to 80% | 21 | 2 |
  | below 50% | 0 | 0 |

- 68 of 127 are effectively present under a different accession (>=95% coverage at
  >=99% identity). Counting both routes, 72 of 127 (57%) are in the reference set.
- No panel plasmid is novel relative to the database. Every one has a reference
  covering at least half of it.

**The referee's factual premise is correct and will be stated in the manuscript.**

## Stratified sensitivity

Sensitivity over the 154 resolved plasmid-borne occurrences, by the reference support
of the plasmid the occurrence actually sits on:

| reference support of the true plasmid | n | MOB-recon | R1 |
|---|---|---|---|
| in database by accession | 2 | 1.000 | 0.500 |
| present under another accession | 85 | 0.906 | 0.494 |
| full-length match below 99% identity | 19 | 1.000 | 0.316 |
| partial match only (>=50% coverage) | 48 | 1.000 | 0.188 |
| all | 154 | 0.948 | 0.377 |

MOB-recon minus R1, within band: +0.500, +0.412, +0.684, +0.812 respectively.

## What this shows

Sensitivity does not track reference support. MOB-recon is least sensitive (0.906) in
the best-supported stratum and perfectly sensitive in the two weakest, and all 8 of its
failures fall in the "present under another accession" band. The paired advantage over
R1 is largest where reference support is weakest (+0.812) and smallest where it is
strongest (+0.412). Memorisation predicts the opposite pattern in both cases.

R1 behaves as the memorisation hypothesis would predict, declining from 0.494 to 0.188
as support weakens, which is consistent with better-characterised plasmids being the
ones more likely to carry a recognisable replicon marker near the gene.

So the 0.948 is not an artefact of the panel's database representation, and the paired
advantage is conservative rather than inflated.

## Limits of this answer, to be stated in the manuscript

- n = 2 in the accession-matched band is too small to carry weight on its own.
- The bands are unbalanced and were defined post hoc from the blast result.
- "Partial match only" still means at least 50% query coverage. No stratum here is
  unrepresented in the database, so these data cannot speak to a plasmid with no
  database representation at all. That limitation already stands in the Discussion and
  is reinforced, not removed, by this analysis.
- A held-out re-run would test the same question more directly by rebuilding the
  database without the matched references. It is not reported here.
