# Arm A makes no plasmid call in the Nigerian collection

The benchmark measured R1 at 0.377 sensitivity and 28.0 percent end-to-end
recovery. Applied to the 16 Medugu *K. pneumoniae* drafts, R1 assigns nothing.
Neither does R2 or R3. This document records that result, the checks that it is
not a defect in the pipeline, and what it means for the registered comparison.

This is a limitation finding, not an amendment. No rule definition, classifier
setting, degradation parameter or seed is changed. The benchmark stands exactly
as frozen; what changes is what may be claimed from it.

Sections 3, 3b and 5 were revised after `data/COLOCATION_COHORTS.md` measured
co-location in two comparison cohorts. The original length-weighted null in
section 3 was wrong and its "far beyond chance" conclusion is withdrawn; the
direction of the finding stands, its magnitude is smaller.

## 1. The result

Primary configuration: reconstructed 30 May 2021 ResFinder, PlasmidFinder for
markers, abricate at 80 percent coverage and 90 percent identity.

| Gene set | Occurrences | R1 plasmid | R2 plasmid | R3 plasmid | No claim |
|---|---|---|---|---|---|
| Frozen target set | 23 | 0 | 0 | 0 | 23 |
| All acquired genes | 263 | 0 | 0 | 0 | 263 |

The 2026 ResFinder bundle gives the same 23 target occurrences and the same three
zeros, so the result does not turn on the database version. Section 3b records
what happens when the marker detection threshold is relaxed, which is the one
check that moves the count off zero.

Of the 23 target occurrences, 15 are blaCTX-M-15, 4 blaNDM-1, 3 blaOXA-48 and 1
blaNDM-5. Every one of them is a gene for which plasmid carriage is the
expected and clinically relevant answer, and for every one the rules decline.

Recall that a decline is not a chromosomal call. The rules have not placed these
genes on the chromosome. They have made no claim at all.

## 2. It is not an identifier failure

The failure mode that would produce a spurious zero is a mismatch between the
sequence names in the two abricate runs, which is how the Arm B contig key was
got wrong earlier in this project. It is not what happened here.

- Every `SEQUENCE` value in both the ResFinder and the PlasmidFinder output is a
  real sequence name in the corresponding downloaded FASTA. No unknown names.
- Both runs are abricate on the same file, and spot-checking the raw tables shows
  the same `JARVIW...` accession style on both sides.
- Markers are found in quantity: 70 marker hits on 67 distinct contigs, between 1
  and 10 per assembly.
- Genes are found in quantity: 263 hits on 163 distinct contigs.

At the frozen cutoffs the two sets of contigs do not intersect once, in any of the
16 assemblies. That is a statement about those cutoffs, and section 3b tests
whether it is an artifact of them.

## 3. The separation is below the rate in comparable cohorts

**This section originally reported a length-weighted permutation null predicting
26.0 co-locating contigs, and concluded that genes and markers are segregated far
beyond chance. That null was wrong and the conclusion drawn from it is
withdrawn.** It assumed genes and markers land on contigs independently, in
proportion to contig length. Real drafts do not behave that way: both concentrate
on a minority of contigs, and replicons sit on particular ones.
`data/COLOCATION_COHORTS.md` measures the rate in real cohorts and supersedes it.

The empirical rate, measured identically on two comparison cohorts:

| Cohort | Gene contigs | Both | Rate |
|---|---|---|---|
| Medugu *K. pneumoniae*, 16 | 163 | 0 | 0.00% |
| Same deposit, other species, 36 | 281 | 8 | 2.85% |
| Other deposits, *K. pneumoniae*, 40 | 304 | 12 | 3.95% |

Applied to 163 gene-bearing contigs, those rates predict 4.6 and 6.4 co-locating
contigs, with P(observing 0) of 0.0090 and 0.0014. At genome level, 0 of 16
Medugu genomes have any co-locating contig against 8 of 36 and 11 of 40, Fisher
p = 0.0475 and 0.0235.

So the deficit is real and statistically supported, but it is a shortfall of
about five expected events rather than twenty-six. The defensible statement is
that co-location is intrinsically uncommon in real short-read drafts, and that
this collection sits at the bottom of the observed range.

## 3b. Relaxing the marker threshold moves it off zero, barely

The remaining way to get a spurious zero is detection: a replicon could sit beside
a resistance gene and fall below the frozen 80 percent coverage and 90 percent
identity. PlasmidFinder was therefore re-run at 40 percent coverage and 70 percent
identity, far looser than anyone would type a replicon at. The frozen settings
remain primary; this is a sensitivity analysis.

| | Frozen cutoffs | 40% / 70% |
|---|---|---|
| Marker-bearing contigs | 67 | 87 |
| Gene-bearing contigs with a marker | 0 of 163 | 2 of 163 |
| Target-gene occurrences with a marker on the contig | 0 of 23 | 1 of 23 |
| Expected at the other-deposits cohort rate of 3.95% | 6.4 | 6.4 |
| P(observing the count shown) at that rate | 0.0014 | 0.034 |

So the zero is not entirely a property of the cutoffs, and the earlier wording
"never" was too strong. Two contigs gain a marker. The honest form is that
co-location is almost absent rather than absent. Against the empirical rate of
3.95 percent in comparable drafts, 2 of 163 is still below expectation but only
modestly so.

Both gained hits are worth seeing, because a count alone would hide what they rest
on.

- `GCA_030239185.1`, contig `JARWIO010000056.1`, 11,820 bp, carrying blaCTX-M-15
  and tet(A). Marker `IncFII(pECLA)_1_pECLA` at 88.76 percent coverage and
  **72.10 percent identity**. The gap to blaCTX-M-15 is 8,564 bp, so this would
  satisfy R1 and R3 but not R2.
- `GCA_030239245.1`, contig `JARVIL010000066.1`, 4,762 bp, carrying aph(3'')-Ib,
  aph(6)-Id and sul2. Marker `IncQ1_1` at 66.46 percent coverage and 100 percent
  identity. No frozen-target gene on this contig, so it does not touch the target
  set at all.

Only the first bears on the 23 target occurrences, and it bears on them weakly.
An IncFII replicon called at 72 percent identity is not a replicon
identification; it is a distant similarity to one, well under the identity any
PlasmidFinder usage would accept. Reporting R1 as making one plasmid call in this
collection would mean resting that call on it.

**Stated at both thresholds, which is how it should be reported.** At the frozen
cutoffs R1, R2 and R3 each assign 0 of 23. At 40 percent coverage and 70 percent
identity R1 assigns 1 of 23, R2 assigns 0 and R3 assigns 1, and the single call
depends on a 72 percent identity hit. Against the benchmark's 0.377 sensitivity
and 28.0 percent end-to-end recovery, both readings say the same thing.

## 4. The drafts are contiguous, which makes it worse

If the real assemblies were simply shattered, the zero would be unremarkable.
They are not. They are more contiguous than the simulated panel.

| | Contigs, median (range) | N50, median (range) |
|---|---|---|
| Real Medugu drafts, n=16 | 208 (110 to 495) | 269,393 (115,640 to 385,547) |
| Simulated panel at 1500 bp, n=114 | 236 (175 to 298) | 159,822 (142,021 to 308,096) |

The simulated panel was never fitted to Medugu's N50. B1 was fitted per seed to
each panel genome's own real SKESA contig count and N50, and MODEL_VALIDATION.md
section 1 already records that the model fragments more aggressively than SKESA
does, biasing the benchmark toward under-stating how often either arm resolves a
gene. Both facts point the same way: by contiguity the real drafts are the easier
problem, and R1 still scores zero on them against 0.377 on the harder one.

What the numbers show instead is that contiguity is unevenly distributed within
each assembly. The chromosome assembles into long contigs, and the fraction that
carries resistance genes does not.

| Contigs carrying | n | q1 | Median | q3 |
|---|---|---|---|---|
| Any acquired gene | 263 | 3,231 | 8,832 | 26,285 |
| A replicon marker | 70 | 4,052 | 7,551 | 19,359 |
| A frozen-target gene | 23 | 3,409 | 5,144 | 11,527 |

A target gene sits on a contig of about 5 kb in an assembly whose N50 is 269 kb,
roughly one fiftieth. The markers sit on short contigs too. Both the genes and
the replicons live in the shattered fraction of an otherwise contiguous assembly,
and they land on different pieces of it.

Nothing here says the contigs are too short in principle to hold both: plasmid
backbones commonly place a replicon and a resistance cassette within a few
kilobases, and the contigs are a few kilobases. What decides the outcome is where
the assembler broke, and resistance genes sit in the repeat-rich mobile contexts
that an assembler cannot resolve.

## 5. Where the simulated panel differs, and what it costs

The same two counts, measured the same way on both sides with the same databases
and the same abricate settings:

| | Gene-bearing contigs | Marker-bearing contigs | Both | Share |
|---|---|---|---|---|
| Simulated panel, 114 cells | 1,024 | 484 | 152 | 14.8% |
| Real Medugu drafts, 16 | 163 | 67 | 0 | 0.0% |

The degradation model reproduced the quantity it was fitted to, contig length
distribution, and did not reproduce a quantity nobody fitted: where a gene and a
replicon marker fall relative to a break.

`data/COLOCATION_COHORTS.md` places that gap better than this comparison alone
can. Real short-read drafts co-locate at 2.85 to 3.95 percent, so the model
over-states co-location roughly fourfold against real data in general, not merely
against this one collection. That is the broader and better supported statement.

Two candidate causes, neither tested here, and the data cannot separate them:

- The benchmark panel's closed genomes were selected by target-gene profile, so
  their plasmids are well characterised ones, which may place replicons and
  resistance genes closer together than field isolates do.
- The real assemblies came from the depositors' own pipeline while the simulated
  reads were assembled with SKESA. Assemblers differ in where they break at the
  repeats that flank mobile resistance genes.

**The consequence for the registered comparison.** The benchmark's Arm A figures
are an upper bound on this collection, not an estimate for it. R1's 0.377
sensitivity and 28.0 percent end-to-end recovery describe simulated drafts in
which genes and markers co-locate 14.8 percent of the time. In the target
collection they co-locate in 0 of 163 gene-bearing contigs at the frozen cutoffs
and 2 of 163 at cutoffs no one would type a replicon at, and R1 recovers nothing
or, on that weak evidence, one occurrence of 23. The benchmark was therefore
generous to Arm A, and the measured paired advantage of +0.571 is a floor rather
than a ceiling for these data.

It also means the benchmark cannot calibrate Arm A quantitatively here. It can
say that proximity rules are insensitive, which the Nigerian data confirm in the
strongest form available, zero. It cannot convert a count of Arm A plasmid calls
in this collection into an estimate of true plasmid carriage, because there are no
calls to convert.

## 6. What this does not establish

- Nothing about Arm B, which had not finished when this was written.
- Nothing about the true plasmid location of these 23 genes. The rules' silence is
  evidence about the rules, not about the genes.
- Nothing about specificity. A method that never calls plasmid cannot be wrong in
  the direction the benchmark measured as false positives, and reporting its
  perfect specificity here would be meaningless.
- Nothing about collections other than this one, or about pipelines other than the
  one that produced these assemblies.

## Reproducing

```
scripts/25_medugu_arm_a.py --gene-db resfinder2021
scripts/25_medugu_arm_a.py --gene-db resfinder2026
scripts/25_medugu_arm_a.py --gene-db resfinder2021 --all-genes
```

The threshold sensitivity in section 3b re-runs PlasmidFinder at `--mincov 40
--minid 70` into `.cache/medugu_abricate/*.plasmidfinder_loose.tsv` and recomputes
the co-occurrence counts and the null against those calls.

Outputs `data/medugu_arm_a_calls_resfinder2021.csv` and siblings, one row per
occurrence with the contig, its length, the nearest marker and the gap to it.
