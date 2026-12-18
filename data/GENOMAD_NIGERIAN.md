# A second classifier on the Nigerian collection (referee point 5, part 1)

geNomad 1.13.0, database v1.9, end-to-end on all 16 Nigerian assemblies. geNomad
classifies each contig as plasmid, chromosome or virus, so its output is comparable with
a per-contig plasmid call and **not** with MOB-recon's plasmid-cluster assignment.

## The assignment propensity is strongly tool-specific

On the 23 target gene occurrences:

| method | what it requires of the contig | plasmid calls |
|---|---|---|
| proximity rules R1 to R3 | a replicon marker on the same contig | 0 of 23 |
| geNomad | enough genes on the contig to classify it | 10 of 23 |
| MOB-recon | whole-contig similarity to deposited plasmids | 22 of 23 |

Agreement between the two classifiers is partial: both call plasmid for 9, MOB-recon
alone for 13, geNomad alone for 1, neither for none. The single geNomad-only call,
blaNDM-5 on JARUOX010000051.1, is precisely the occurrence MOB-recon left unplaced.

Across all 163 gene-bearing contigs, geNomad calls 62 plasmid (38.0%).

By gene family, geNomad calls plasmid for 8 of 15 blaCTX-M-15, 1 of 4 blaNDM-1, 1 of 1
blaNDM-5 and **0 of 3 blaOXA-48**.

## Consequence for the manuscript

**The Discussion sentence extending the limitation "to the whole family of reference-based
methods" cannot stand as written, and the referee was right to challenge it.** Two
reference-based classifiers applied to the same 23 occurrences differ by more than
twofold in how often they assign. The propensity is a property of the method, not of the
material.

It also weakens a note added earlier in this revision. All three blaOXA-48 occurrences
were assigned by MOB-recon to one cluster, which was reported as coherent with the
epidemic pOXA-48-like plasmid. geNomad calls none of those three contigs plasmid. That
coherence was already labelled a consistency check rather than evidence; it now has a
second classifier disagreeing with it, and should be reported with that disagreement.

## Proposed mechanism, which is not established

Contigs geNomad calls plasmid are longer than those it does not: among the 23 targets,
median 10,240 against 5,005 bp; across all 163, median 8,839 against 5,161 bp. The
direction is the same in both sets, and would fit a classifier that needs enough genes on
a contig to score it.

**The association is not established.** It reaches conventional significance on the 23
targets (Mann-Whitney p = 0.025) but not on the better-powered set of all 163
gene-bearing contigs (p = 0.089). Having just argued in this same revision that marginal
unadjusted p-values should not carry weight, we do not rely on the smaller, significant
result while setting aside the larger, non-significant one. The mechanism is offered as a
hypothesis consistent with the data, not as a finding.

## What is still needed to interpret this

Whether geNomad's lower propensity is better calibration or worse sensitivity cannot be
told from the Nigerian collection, which has no closed-genome truth. The degraded-panel
run now in progress answers it: high specificity with moderate sensitivity would make 10
of 23 the more cautious estimate, while poor sensitivity on known truth would make it
simply less sensitive. The Discussion is not rewritten until that is in.
