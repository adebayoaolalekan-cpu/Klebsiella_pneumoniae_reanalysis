# A second classifier against closed-genome truth (referee point 5, part 2)

geNomad 1.13.0 on the degraded panel at the Clo_Nhi profile, the profile whose contiguity
most closely matches the Nigerian deposits. 26 of 27 cells completed. GCF_990135775.1__Clo_Nhi failed twice, at the same mmseqs
prefilter step in annotation, and is excluded; the cell is unremarkable in size (175
contigs, 5.7 Mb), so the cause is not evident and no workaround was attempted, because
running that one cell with a different setting would make it non-comparable with the rest.

Scored over the 43 occurrences resolved in those cells, 37 plasmid-borne and 6 chromosomal.

| method | what it needs of the contig | TP | FN | FP | TN | sensitivity (95% CI) | specificity |
|---|---|---|---|---|---|---|---|
| R1, same record | a marker on the contig | 12 | 25 | 1 | 5 | 0.324 (0.196-0.485) | 5 of 6 |
| R2, within 1 kb | a marker within 1 kb | 0 | 37 | 0 | 6 | 0.000 (0.000-0.094) | 6 of 6 |
| R3, within 10 kb | a marker within 10 kb | 7 | 30 | 0 | 6 | 0.189 (0.095-0.342) | 6 of 6 |
| geNomad | enough genes to classify | 31 | 6 | 3 | 3 | 0.838 (0.689-0.923) | 3 of 6 |
| MOB-recon | whole-contig database similarity | 36 | 1 | 0 | 6 | 0.973 (0.862-0.995) | 6 of 6 |

## Paired tests, which are the right comparison here

All methods scored the same 37 plasmid-borne occurrences, so exact McNemar applies:

| comparison | discordant | p |
|---|---|---|
| MOB-recon vs geNomad | 6 against 1 | **0.1250** |
| MOB-recon vs R1 | 24 against 0 | < 0.0001 |
| geNomad vs R1 | 19 against 0 | < 0.0001 |

## The finding

**Both reference-based classifiers decisively outperform every proximity rule on known
truth, and the two classifiers are not distinguishable from each other.** The 0.973
against 0.838 gap is not established: 6 discordant occurrences one way and 1 the other,
p = 0.125. On the panel they agree on 30 of 37.

**Yet on the Nigerian collection the same two tools diverge more than twofold, 22 against
10 of 23.** Two classifiers that a degraded-closed-genome benchmark cannot tell apart
behave quite differently on real deposits.

That is this study's own central claim, applied to classifiers rather than to proximity
rules: performance measured on simulated drafts does not predict behaviour on real
assemblies. It arrives here from a direction the study did not design for.

## Correction to the earlier version of this file

An earlier version of this record, written on 20 of 27 cells, concluded that geNomad "is
the weaker classifier on both axes" and that its lower Nigerian propensity "is lower
sensitivity, not greater caution". **That overstated the evidence.** It compared
independent confidence intervals instead of testing the paired data, and the paired test
gives p = 0.125. The direction of the difference is unchanged; its significance was never
there. The claim is withdrawn.

A separate scoring error in the first pass, now fixed, had scored "correct" on a
chromosomal occurrence as a false positive rather than a true negative, which inverted
specificity for the rules and MOB-recon and pointed to the opposite conclusion again.

## Limits

- **Specificity rests on 6 chromosomal occurrences and is not interpretable.** geNomad's
  3 of 6 against MOB-recon's 6 of 6 is an observation on 6 cases, not an estimate, and
  the same objection the referee raised against the main table's specificity column
  applies here with more force.
- One profile of four, so this is not comparable in scope with the registered arms, which
  run over all 114 cells.
- Sensitivity rests on 37 plasmid-borne occurrences.
- geNomad makes a per-contig plasmid call, not a cluster assignment, so the MOB-recon row
  is its molecule_type-equivalent call, not the plasmid_cluster_assignment endpoint used
  in the main results.
- Six cells reported a non-zero exit from an mmseqs prefilter error early in the run but
  completed with full marker annotation; their outputs are indistinguishable from the
  other cells on gene count, marker enrichment (zero missing values in either group),
  hallmark count and plasmid score, so they are retained. The non-zero exit status itself
  is unexplained.

## Consequence for the manuscript

The sentence extending the limitation "to the whole family of reference-based methods"
should be replaced, not by a claim that the tools differ in quality, but by the stronger
and better-supported observation above: two classifiers indistinguishable on the benchmark
diverge on real deposits, so benchmark agreement does not license a claim about either
tool's behaviour on a real collection. Which of the two is right about the Nigerian genes
remains unknown, because that collection has no truth to check against.
