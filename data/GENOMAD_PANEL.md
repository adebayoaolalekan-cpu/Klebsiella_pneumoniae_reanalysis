# A second classifier against closed-genome truth (referee point 5, part 2)

geNomad 1.13.0 on the degraded panel at the Clo_Nhi profile, the profile whose
contiguity most closely matches the Nigerian deposits. 20 of 27 cells completed before
the compute service stopped twice; the remaining 7 are running and these figures will be
reaffirmed or corrected against the full 27.

Scored over the 29 occurrences resolved in those cells, 24 plasmid-borne and 5 chromosomal.

| method | what it needs of the contig | TP | FN | FP | TN | sensitivity | specificity |
|---|---|---|---|---|---|---|---|
| R1, same record | a marker on the contig | 7 | 17 | 0 | 5 | 0.292 | 1.000 |
| R2, within 1 kb | a marker within 1 kb | 0 | 24 | 0 | 5 | 0.000 | 1.000 |
| R3, within 10 kb | a marker within 10 kb | 4 | 20 | 0 | 5 | 0.167 | 1.000 |
| geNomad | enough genes to classify | 19 | 5 | 2 | 3 | 0.792 | 0.600 |
| MOB-recon | whole-contig database similarity | 23 | 1 | 0 | 5 | 0.958 | 1.000 |

## The question this was run to answer

Whether geNomad's 10 of 23 on the Nigerian collection, against MOB-recon's 22 of 23, was
better calibration or lower sensitivity.

**It is lower sensitivity.** Against known truth geNomad is the weaker classifier on both
axes: less sensitive than MOB-recon, 0.792 against 0.958, and the only method in the
comparison that produces false positives, calling 2 of 5 chromosomal occurrences plasmid.
Its lower assignment propensity on the Nigerian collection therefore reflects what it
fails to detect, not caution that MOB-recon lacks. MOB-recon's advantage survives the
addition of a second classifier.

## A correction made in the course of this analysis

The first version of this table scored every method by whether its call equalled
"correct", which for a chromosomal occurrence means the method correctly withheld a
plasmid claim, a true negative. Treating that as a false positive produced a table
showing MOB-recon and all three proximity rules with specificity 0.000, and a conclusion
that geNomad was the better-calibrated tool. That was an artefact of the scoring, and it
pointed the opposite way to the corrected result. The error was caught because R2 and R3
showed 0.000 specificity here against 1.000 in the main panel table, which no real effect
would produce.

## Limits, which are substantial

- **Specificity rests on 5 chromosomal occurrences.** The same objection raised against
  the main table's specificity column, on 22 chromosomal occurrences, applies here with
  far more force. geNomad's 0.600 is 3 of 5. No weight should be placed on it, and the
  statement above that geNomad produces the only false positives is reported as an
  observation on 5 occurrences, not as an estimate.
- One profile of four, and 20 of 27 cells, so these are not comparable in scope with the
  registered arms, which run over all 114 cells.
- Sensitivity rests on 24 plasmid-borne occurrences.
- geNomad makes a per-contig plasmid call, not a cluster assignment, so the MOB-recon
  column here is its molecule_type-equivalent call and not the plasmid_cluster_assignment
  endpoint used in the main results.

## Consequence for the manuscript

The Discussion sentence extending the limitation "to the whole family of reference-based
methods" still cannot be asserted from our own data, because the two classifiers differ
markedly, by 0.792 against 0.958 on truth and 10 against 22 on the Nigerian collection.
What the data support is narrower and should replace it: reference-based classifiers vary
substantially among themselves in how often they assign, the variation tracks sensitivity
rather than caution, and the generalisation about database representation and assembly
contiguity as determinants rests on the published multi-tool benchmark rather than on this
study.
