# Fragmentation pilot, and a failure mode the registered rules cannot see

A single closed genome put through simulated MiSeq sequencing and de novo assembly,
to calibrate the fragmentation model before it is built. One genome, one coverage
level, one assembler. It is a pilot, not a result, and nothing below is a finding
about Nigerian isolates.

## What was run

GCF_056382215.1, strain S6B, the only complete Nigerian *K. pneumoniae* genome:
chromosome 5,146,537 bp plus one 201,573 bp plasmid carrying IncFIB(K) and IncHI1B.
Reads simulated with ART (MiSeq v3 profile, 2 x 250 bp, 450 bp inserts, 30x, seed 42),
assembled with SKESA 2.5.1 on two cores. Gene and replicon calls by abricate 1.4.0 at
the thresholds fixed in `BENCHMARK_PANEL.md`.

The assembly is a good one: 70 contigs, 5,269,565 bp, contig N50 255,413, L50 6. It is
more contiguous than any of the 16 Medugu deposits.

## What happened to blaCTX-M-15

| | Closed reference | Assembly |
|---|---|---|
| Copies of blaCTX-M-15 | 3 | 1 |
| On the chromosome | 2 | 1 (collapsed) |
| On the plasmid | 1 | 0 |

The three copies collapsed into one contig of 9,292 bp at depth 52.6, about twice the
chromosomal depth of roughly 25 at this coverage, which is the signature of a collapsed
multi-copy repeat. That contig aligns at 100 percent identity over its whole length to
the chromosome.

Both plasmid replicon markers survived, on separate plasmid contigs of 6,185 bp and
19,892 bp. Neither carries blaCTX-M-15.

## What each rule would conclude

Rule R1 asks whether a resistance gene and a replicon marker sit on the same sequence
record. No blaCTX-M-15 hit shares a contig with any replicon marker, so R1 returns no
plasmid assignment. The truth is that one of the three copies is plasmid-borne. R1 is
wrong here, and R2 at 1 kb and R3 at 10 kb are wrong for the same reason: the plasmid
copy is not a separate sequence in the assembly at all, so no proximity threshold can
recover it.

This is not a rule failing to measure well. It is the gene's plasmid copy ceasing to
exist upstream of any rule.

## Why this bears on the registered design

The protocol scores each gene as assigned to a plasmid or not. This pilot shows a third
state that the registered scoring cannot express: the gene copy was never independently
assembled, so no rule had the chance to assign it. Scored as a simple miss, it is
counted against the rule. Scored as a separate category, it is counted against the
assembly, which is where it belongs.

A benchmark that cannot separate these two will attribute to rule choice an error that
no rule choice can change, and the primary endpoint, the discordance proportion between
Arm A and Arm B, is exactly the quantity it would distort: both arms fail together on a
collapsed gene, so they agree, and the discordance proportion is pulled toward zero by
cases where neither arm had any information to work with.

This looks like grounds for a second amendment, adding a collapse category to the
scoring and reporting it separately. It is recorded here and not acted on, because the
benchmark has not yet been run and one genome at one coverage is not evidence enough to
amend a registered endpoint.

## What it also settles about the degradation targets

Decomposing the 16 Medugu assemblies by L50, the number of contigs holding the first
half of the assembly:

| | L50 | Share of all contigs | Tail contigs |
|---|---|---|---|
| Medugu deposits, median | 8 | 4.3% | 196 |
| Medugu deposits, range | 5 to 16 | 1.6 to 7.7% | 107 to 488 |
| Simulated series, range | 13 to 443 | 8.7 to 15.5% | 136 to 2,421 |

At matched N50 the backbone agrees closely. The simulated assembly reaching N50 153,099
has L50 13; the real deposit GCA_030235965.1 at N50 151,663 has L50 12. What differs is
the tail: the real deposit carries 198 contigs beyond its backbone against 136 in the
simulation.

So a deposited assembly is a backbone of a few large contigs, which is what decides
whether a gene and a replicon are co-assembled, plus a long tail of short contigs that
inflates the count without touching the backbone. Contig count and contig N50 can
therefore vary almost independently in real deposits, which is what the independence
test in `TARGET_PROFILES.md` found, and the fragmentation model has to generate the two
components separately rather than breaking a genome uniformly.

It also supports, with evidence rather than assertion, Amendment 1's choice of contig
N50 over assembly level as the continuity measure that matters.
