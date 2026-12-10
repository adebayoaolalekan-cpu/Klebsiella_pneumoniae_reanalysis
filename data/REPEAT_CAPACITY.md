# How many contigs repeats can account for, and what that leaves over

A claim made in passing, that most contigs in the Medugu deposits are not
repeat-derived, rested on a single detection threshold chosen without
justification. External review was right to object. This measures the threshold
dependence directly on six panel genomes, and records the two corrections it forced.

Regenerate the table with `scripts/08_repeat_capacity.py`; the counts are committed
in `repeat_capacity.csv`.

## Repeat loci by detection threshold

A locus is a merged self-alignment interval on one replicon. Each can contribute at
most two break points, so the contig ceiling is twice the locus count plus one contig
per replicon.

Maximum contigs that repeat-boundary breaks alone could produce, over six genomes:

| Threshold | Ceilings across the six | Median | Reach 175 | Reach 298 |
|---|---|---|---|---|
| 500 bp, 95% | 90, 96, 118, 125, 130, 175 | 121.5 | 1 of 6 | 0 of 6 |
| 300 bp, 95% | 100, 104, 138, 146, 147, 187 | 142 | 1 of 6 | 0 of 6 |
| 300 bp, 90% | 122, 146, 180, 188, 203, 265 | 184 | 4 of 6 | 0 of 6 |
| 200 bp, 90% | 150, 182, 218, 226, 227, 295 | 222 | 5 of 6 | 0 of 6 |
| 100 bp, 90% | 208, 272, 287, 302, 308, 381 | 294.5 | 6 of 6 | 3 of 6 |
| 100 bp, 85% | 260, 337, 338, 340, 346, 449 | 339 | 6 of 6 | 5 of 6 |

Loosening the thresholds roughly triples the ceiling. At the most permissive setting,
repeats alone could account for the whole target range. The original claim was
therefore an artefact of threshold choice, exactly as the review said.

## Which threshold the read geometry allows

The deposits are Illumina MiSeq, and the benchmark simulates 2 x 250 bp reads with
450 bp inserts. A repeat shorter than 250 bp lies inside a single read. A repeat
shorter than 450 bp lies inside a single read pair. Neither leaves an unresolved
branch for the assembler, so neither breaks a contig. Only repeats longer than roughly
450 bp are candidates.

That makes the 500 bp, 95% row the mechanistically available one, and the 100 bp rows
unavailable regardless of how many loci they find. At 500 bp the ceilings run 90 to 175,
median 121.5, against targets of 175 and 298.

So repeats sized to defeat these reads reach the lower target in one genome of six and
the upper target in none. They account for most of the lower profile and cannot account
for the upper one at all.

## Two corrections this forced

**The original claim was wrong as stated.** "Between 100 and 400 contigs are not
repeat-derived at all" asserted a mechanism from a subtraction whose result moved with
an arbitrary parameter. The defensible statement is narrower: repeats long enough for
MiSeq paired reads to fail to span are insufficient to account for the observed contig
counts, by a margin that grows with the target.

**An interim statement was also wrong.** With three genomes complete, the ceilings at
500 bp read 90, 96 and 118, and this was reported as all six falling below 175. The
completed set includes GCF_001316565.3 at exactly 175. One genome of six does reach the
lower target, and the claim of a uniform shortfall does not hold.

## What this settles about the model

The fragmentation model needs two components, and the split is now quantified rather
than assumed:

- **Repeat-associated breaks.** Breaks at boundaries of repeats longer than the insert
  size. These are the breaks that separate a resistance gene from its replicon marker,
  and they account for a median of 121.5 contigs, 41% of the upper target.
- **Background fragmentation.** Whatever produces the remainder. Candidate causes are
  uneven coverage, low-complexity sequence, local graph ambiguity and assembler
  filtering. These are candidates, not established causes: establishing them needs
  read-level and assembly-graph evidence this work has not gathered.

The second component must not be modelled as harmless short fragments by default. Its
break points are to be tracked against resistance genes, replicon markers, insertion
sequences and the sequence between a gene and its nearest marker, so that any effect on
the endpoint is measured rather than assumed away.

## Scoring: one table, not two lists

Two four-category schemes have been proposed in review, and they are orthogonal rather
than alternative. Resolution status is a property of the assembly, fixed before any arm
runs. Assignment outcome is a property of the arm. Recording them as two flat lists
would double-count, so they form one two-dimensional table, scored per method for R1,
R2, R3 and MOB-recon separately:

| | Correct | Incorrect | No assignment |
|---|---|---|---|
| Resolved | | | |
| Fragmented | | | |
| Copy-ambiguous | | | |
| Not recovered | | | |

The bottom two rows cannot produce a correct assignment by any rule, which is the point
of separating them.

## Testing whether contig count matters

The four profiles stand unchanged. Whether contig count carries information beyond N50
is tested, not assumed, by comparing Clo against Chi at each N50 level and N50 at each
count level, per method.

Two requirements follow, and neither is optional. A non-significant difference is not
evidence of no effect, so the contig-count question is settled by equivalence testing
against a margin fixed before the benchmark runs, not by failing to reject a null. And
observations cluster within genome, since the same reference contributes to all four
profiles at every seed; intervals computed as though the observations were independent
would be too narrow and would manufacture an equivalence result. Each genome-profile
combination is run under several fixed seeds so that the fragmentation realisation is
not confounded with the condition.
