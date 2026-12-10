# Fragmentation pilot, and a resolution failure upstream of the assignment rules

One closed genome through simulated MiSeq sequencing and de novo assembly, to
calibrate the fragmentation model before it is built. One genome, one coverage level,
one assembler. It is a pilot, not a result, and nothing here is a finding about
Nigerian isolates or about why Medugu et al. reported no plasmid mappings.

This file was revised after external review. Section 7 records what changed and why.

## What was run

GCF_056382215.1, strain S6B, the only complete Nigerian *K. pneumoniae* genome:
chromosome 5,146,537 bp plus one 201,573 bp plasmid carrying IncFIB(K) and IncHI1B.
Reads simulated with ART (MiSeq v3 profile, 2 x 250 bp, 450 bp inserts, 30x, seed 42),
assembled with SKESA 2.5.1 on two cores. Gene and replicon calls by abricate 1.4.0 at
the thresholds in `BENCHMARK_PANEL.md`.

The assembly has 70 contigs, 5,269,565 bp, contig N50 255,413, L50 6. It has fewer
contigs than all 16 Medugu deposits, whose counts run 112 to 496, but its N50 sits
inside their range of 115,640 to 385,547, with 8 of the 16 higher. It is a
low-contig-count assembly of intermediate N50, not one that is more contiguous by
every measure.

## Where blaCTX-M-15 sits in the reference

Three copies, all at 100 percent coverage and identity to the ResFinder allele:

| Replicon | Coordinates |
|---|---|
| Chromosome | 1,002,795 - 1,003,670 |
| Chromosome | 4,455,404 - 4,456,279 |
| Plasmid | 139,408 - 140,283 |

## What the assembly made of them

The assembly contains one blaCTX-M-15 hit, on a 9,292 bp contig at depth 52.6. That
contig aligns at 100 percent identity:

| Target | Span | Length |
|---|---|---|
| Chromosome | 1,001,112 - 1,010,403 | 9,292 bp, full |
| Chromosome | 4,448,671 - 4,457,962 | 9,292 bp, full, reverse |
| Plasmid | 137,725 - 140,753 | 3,029 bp, partial |

So the repeat is a 9,292 bp sequence present twice on the chromosome, of which a
3,029 bp sub-segment is also present on the plasmid. blaCTX-M-15 lies 1,683 bp into
that shared segment.

Depth confirms this structure rather than an equal three-copy collapse. Single-copy
backbone contigs in this assembly sit at 22.4. If two full chromosomal copies and one
3,029 bp plasmid segment all contribute, the predicted mean multiple over the contig is
(6,263 x 2 + 3,029 x 3) / 9,292 = 2.33. Observed is 52.6 / 22.4 = 2.35.

The plasmid copy of blaCTX-M-15 therefore did contribute reads, but has no independent
representation in the assembly, and the contig carrying the gene cannot be assigned to
one replicon from the assembly alone.

## What each rule concludes, and why

No blaCTX-M-15 hit shares a contig with any replicon marker. Both plasmid markers
survive, on separate plasmid contigs of 6,185 bp and 19,892 bp, neither carrying the
gene. R1 therefore returns no plasmid assignment, and R2 at 1 kb and R3 at 10 kb return
the same, because no proximity threshold can recover an association that the assembled
sequence does not represent.

Arm B is not assumed to fail identically. MOB-recon groups contigs into plasmid
reconstructions and so has information the three rules lack; whether that lets it
assign a gene whose contig is indistinguishable from chromosomal sequence is an
empirical question for the benchmark, not something to assert here.

## Why this bears on the registered endpoint

The protocol scores a gene as plasmid-assigned or not. It has no state for a gene whose
assembled sequence cannot be attributed to a replicon at all. Scored as a plain
negative, such a case is charged to the assignment rule when it belongs to the assembly.

For the primary endpoint the effect is specific: where neither arm has enough
information, both return no assignment and therefore agree, so the discordance
proportion is pulled toward zero by cases that carry no information about either method.
Agreement between the arms cannot be read as evidence of correct localisation until
assembly resolution has been established separately.

### Candidate Amendment 2

Record an assembly-resolution status for every known gene occurrence, before either arm
is applied:

| Status | Definition |
|---|---|
| Resolved | The gene-containing sequence has an identifiable replicon origin |
| Fragmented | Gene and relevant replicon marker are on separate contigs |
| Copy-ambiguous | The gene's sequence is shared across replicons and not independently represented |
| Not recovered | The gene is not detected in the assembly |

Then report three things rather than one: end-to-end performance over all known
occurrences; assignment performance among resolved occurrences; and the frequency of
each resolution status. The registered discordance endpoint is still reported, alongside
its resolution-stratified counterpart.

One hazard has to travel with that scheme. Conditioning on resolved occurrences is
conditioning on an outcome, and resolution is not independent of the thing being
measured: genes in repeat-rich contexts are both less likely to be resolved and, for
blaCTX-M-15 and the carbapenemases, more likely to be plasmid-borne. The conditional
figure is therefore computed on a subset enriched for easy cases and will flatter both
arms. It must be reported beside the resolution frequencies, never alone.

This is recorded as a candidate and not enacted. One genome at one coverage establishes
a mechanism, not its frequency, and the benchmark has not run.

## What the deposits' length distributions do and do not show

Decomposing the 16 Medugu assemblies by L50, the number of contigs holding the first
half of the assembly:

| | L50 | Share of all contigs | Contigs beyond L50 |
|---|---|---|---|
| Medugu deposits, median | 8 | 4.3% | 196 |
| Medugu deposits, range | 5 to 16 | 1.6 to 7.7% | 107 to 488 |

A small number of large contigs accounts for half of each assembly, while a much larger
number of short contigs makes up the rest. Matched at N50 near 152 kb, one simulated
assembly (L50 13, 136 contigs beyond L50) and one deposit, GCA_030235965.1 (L50 12, 198
beyond), agree closely on the large-contig fraction and differ in the short-contig tail.
That is a single pair, not a distribution, and the comparison is worth no more than its
n of one.

This suggests contig count and contig N50 capture different aspects of the length
distribution, which is why matching both may not reproduce the distribution that governs
gene localisation. It does not demonstrate that the large-contig fraction determines
whether a gene and a replicon are co-assembled: that needs the actual positions of
genes, replicon markers and repeat-associated breakpoints, which this pilot has not
examined. N50 and L50 are also two readings of the same ordered length distribution and
are not independent measures of assembly quality.

The independence test in `TARGET_PROFILES.md` should be read the same way. Spearman rho
of -0.187 at n = 16, p = 0.49, means no monotonic association was detected. At that
sample size the test has little power, so it does not establish that the two measures
vary independently. The four crossed profiles stand as pre-specified stress-test
conditions, which is all they need to be.

## 7. What external review changed

- The claim that three copies collapsed was replaced by the structure the alignment
  shows: two full chromosomal copies and one 3,029 bp plasmid sub-segment. The reviewer
  was right that a depth ratio near 2 does not support an equal three-copy collapse, and
  checking it produced the sharper account above.
- Language saying the plasmid copy ceased to exist was wrong and is gone. The copy is in
  the source and in the reads; what it lost is independent representation in the
  assembly.
- The description of the simulated assembly as more contiguous than any Medugu deposit
  was false. It has fewer contigs than all 16, but 8 of the 16 have a higher N50.
- The assertion that contig count and N50 vary independently in real deposits was
  withdrawn to what the test supports.
- The claim that the backbone decides co-assembly was withdrawn to description.
- The scoring proposal was replaced by the reviewer's four-state resolution scheme with
  three reported outcomes, which is better specified than the single extra category
  proposed here before.
- The selection-bias hazard in conditioning on resolved cases was added; it was in
  neither the original note nor the review.
