# The fragmentation model

Degrades a closed reference genome to a target contig count and contig N50, tracking
where every contig came from, so that benchmark outcomes can be attributed to the
assembly rather than to the assignment rule. Built after the repeat-capacity work,
which showed that repeat structure alone cannot reach the targets.

Prototyped and validated on GCF_056382215.1, the genome whose real simulate-and-
assemble behaviour is recorded in `FRAGMENTATION_PILOT.md`.

## Three components

**Component A, repeat-associated.** The genome is self-aligned and repeat intervals of
at least 500 bp at 95 percent identity are grouped into families by mutual alignment.
Each family keeps its longest member; the other copies are removed, and the surviving
contig records their coordinates as alternative origins. Breaks fall at every repeat
boundary. The 500 bp floor is set by read geometry, not tuned: with 2 x 250 bp reads and
450 bp inserts, shorter repeats are spanned and leave no branch to fail on.

**Component B1, interior background breaks.** Breaks placed inside contigs with
probability proportional to length. These set the N50.

**Component B2, end shaving.** Short fragments taken off contig ends. These set the
contig count with little effect on N50, reproducing the short-contig tail that the
deposits carry and a clean simulation does not.

B1 is the profile-specific component, fitted to the N50 target. Component A is fixed.
B2 is a predefined end-shaving procedure run until the contig count target is met, so it
is driven by that target rather than fitted to it.

## Hitting the four profiles

Contig counts are met exactly. N50 is fitted, and the fit is seed-sensitive, which a
single-seed table hides.

Fitting B1 on one seed and reusing it across seeds, which is what an earlier version of
this file reported, gives deviations from target of:

| Profile | B1 | Worst deviation across 5 seeds |
|---|---|---|
| Clo_Nlo | 38 | -22.8% |
| Clo_Nhi | 2 | +16.4% |
| Chi_Nlo | 37 | -40.7% |
| Chi_Nhi | 1 | +10.4% |

Refitting B1 for each seed brings every profile inside roughly 10 percent:

| Profile | B1 per seed | Deviation range |
|---|---|---|
| Clo_Nlo | 38, 26, 28, 17, 27 | -0.1% to +5.1% |
| Clo_Nhi | 2, 5, 7, 12, 3 | -7.8% to +9.3% |
| Chi_Nlo | 37, 28, 27, 17, 26 | -6.1% to +2.7% |
| Chi_Nhi | 1, 1, 3, 10, 0 | -0.1% to +8.3% |

**B1 is therefore fitted per seed, not per profile, and the acceptance tolerance is
plus or minus 10 percent relative N50 deviation, fixed here before the panel runs.** A
genome-profile-seed combination outside it is flagged rather than quietly used, and all
achieved values are reported, not a representative one.

L50 runs 4 to 12 against the deposits' 5 to 16, median 8.

### The short-contig tail, measured and recalibrated

Per-sequence lengths for all 16 deposits were fetched from NCBI, which settles
what contig count actually represents in this data.

One correction before the numbers. What `sequence_reports` returns, and what
`medugu_sequence_lengths.csv` holds, is the deposited **scaffolds**, not contigs.
NCBI's `number_of_contigs` splits scaffolds at their gaps and so runs higher: 3,827
against 3,777 across the panel, the 50 difference matching `number_of_contigs`
minus `number_of_scaffolds` exactly. The held span equals NCBI's reported total to
the byte for all 16, so nothing is missing; the two figures simply count different
things. Gaps total 0 to 1,084 bp per deposit, are present in 11 of 16, and every
one sits in a sequence of 20 kb or more. The table below is therefore scaffolds,
and the tail pool, which draws only from sequences under 20 kb, is unaffected by
the distinction. The profile targets are untouched: they come from NCBI's own
`number_of_contigs` and `contig_n50`, which are in contig space, as the simulated
gapless assemblies are.

| Scaffold length | Share of all 3,777 scaffolds |
|---|---|
| under 500 bp | 54.5% |
| 500 bp to 1 kb | 8.2% |
| 1 to 2 kb | 5.7% |
| 2 to 5 kb | 8.1% |
| 5 to 10 kb | 3.9% |

The median scaffold in a Medugu deposit is 400 bp. A deposit carries a median of 118
scaffolds under 1 kb, up to 415 in one case, and everything under 10 kb together holds a
median of 3.2 percent of the assembly.

This bears directly on the nuisance-parameter question. A contig under 1 kb cannot carry
both a resistance gene of roughly 870 bp and a replicon marker of roughly 560 bp, so the
contigs that make up most of the count cannot satisfy R1 either way. The hypothesis is
still to be tested by the benchmark rather than asserted, but the mechanism now has a
measurement behind it.

It also exposed a miscalibration. B2 originally drew fragments uniformly from 300 to
5000 bp, which put four times too much sequence into the tail and made its contigs an
order of magnitude too long. B2 now samples from the real distribution, committed as
`medugu_tail_pool.txt`:

| | Contigs under 1 kb | Share of span under 10 kb | Median contig |
|---|---|---|---|
| B2 uniform, old | 28 | 13.2% | 3,318 bp |
| B2 empirical, new | 149 | 7.3% | 989 bp |
| Real deposits of comparable count | 145 to 233 | 3.2 to 8.2% | 298 to 1,398 bp |

With that change, all four profiles sit inside the plus or minus 10 percent N50
tolerance across all five seeds.

Reaching the low-N50 profiles takes many more B1 breaks than the high-N50 profiles,
while repeats contribute 13 contigs throughout. Within the model, this shows N50 can be
varied independently of repeat-associated collapse. It is not evidence about how the
real deposits acquired their N50 differences, because B1 break positions are a modelling
choice fitted to a target. The one piece of evidence that does bear on the real process
is separate: component A alone gives this genome an N50 of 698,990, where the real ART
and SKESA assembly gave 255,413 at a similar contig count. Something beyond
repeat-boundary breaking lowered the N50 of the real assembly, on this genome.

## Validation against the real assembly

The pilot ran ART and SKESA on this genome and produced a 9,292 bp contig carrying a
collapsed blaCTX-M-15, with both plasmid replicon markers on separate contigs and no
same-contig association for rule R1.

The model, from the closed sequence alone, produces a 9,335 bp contig carrying the same
collapsed gene, with the markers on separate contigs and R1 failing. The contig lengths
differ by 43 bp.

**The collapse-loss comparison in an earlier version of this file was wrong, and the
agreement it claimed was an artefact of comparing two different quantities.** The
78,545 bp figure is the total assembly-length deficit, reference length minus assembly
length. That mixes collapsed repeats with sequence the assembler simply failed to
recover.

Separating them by aligning every contig back to the reference:

| Quantity | Value |
|---|---|
| Total assembly-length deficit | 78,545 bp |
| Reference sequence absent from the assembly entirely | 24,986 bp |
| Attributable to repeat collapse | 53,559 bp |

The model drops 74,163 bp to collapse against the real 53,559 bp, so it **over-collapses
by about 38 percent**, not agreeing to within 6 percent.

### Threshold sensitivity, and why the over-collapse does not move the endpoint

Sweeping both parameters against the measured 53,559 bp:

| Setting | Collapsed | vs real |
|---|---|---|
| 95%, 500 bp (original) | 74,163 | +38.5% |
| 95%, 1500 bp | 57,496 | +7.4% |
| 97%, 1500 bp | 53,853 | +0.5% |
| 99%, 1500 bp | 53,446 | -0.2% |
| 99.5%, 500 bp | 50,666 | -5.4% |

The repeat-length threshold does the work, not identity: 1500 bp lands within 8 percent
at any identity from 95 to 99. That is consistent with SKESA resolving repeats well
above the nominal insert size.

**The thresholds have not been refitted, because the benchmark outcome does not depend
on them.** Scoring the pilot genome's three gene occurrences across all fifteen
combinations of 500 to 3000 bp and 95 to 99 percent gives an identical result every
time: the plasmid copy copy-ambiguous, one chromosomal copy copy-ambiguous, one
fragmented, no plasmid call from R1. The gene sits in a 9,335 bp repeat at high
identity, far above any threshold tested, so it collapses regardless.

The over-collapse is therefore in short or divergent repeats that carry no target gene.
It matters for describing the model and not for the endpoint on this genome.

Three further closed genomes have since been assembled the same way, spanning 44 to 86
repeat loci and 2 to 8 replicons. The model over-collapses on all four, by 9 to 54
percent, and never under-collapses: the direction belongs to the 500 bp threshold rather
than to one genome's architecture, and the size of the error varies threefold, so no
single refitted value would correct it everywhere. The thresholds stay at 500 bp and 95
percent. `MODEL_VALIDATION.md` carries that work, including what the over-collapse does
to the benchmark (it makes the problem harder for both arms in the same direction, so it
does not bias the comparison between them), the one genome whose contig count and N50
targets are not jointly reachable, and the out-of-sample test of the tail below.

## Pilot outcome, four profiles by five seeds

Scored as resolution status crossed with R1 outcome, 60 gene occurrences in total:

| Resolution | R1 outcome | True location | n |
|---|---|---|---|
| Copy-ambiguous | No assignment | Chromosome | 20 |
| Copy-ambiguous | No assignment | Plasmid | 20 |
| Fragmented | No assignment | Chromosome | 20 |

An earlier version reported this as R1 being correct on 0 of 60, which was wrong twice
over.

It is not 60 independent tests. It is three gene occurrences from one repeat
architecture, re-evaluated across 20 model outputs. The same collapsed contig represents
both the chromosomal and the plasmid-derived copies, so those are not independent
predictions either.

And 20 of the 60 were scored wrongly. For a binary question of whether a gene is on a
plasmid, declining to call a chromosomal gene a plasmid gene is the right answer. The
scoring placed those in an undifferentiated no-assignment bucket instead of counting them
as correct declines.

The defensible statement is: across 20 profile-by-seed outputs, this genome consistently
produced a copy-ambiguous configuration in which R1 made no plasmid assignment, and the
one truly plasmid-borne occurrence was never recovered. These are repeated evaluations of
a single genomic failure configuration, not an accuracy estimate.

The benchmark reports three things separately: whether the gene was resolved enough to
localise at all, assignment accuracy among resolvable occurrences, and end-to-end
recovery from closed genome through assembly to assignment.

## Three limitations to carry forward

**Collapse is profile-independent by construction.** Component A does not vary with the
profile, so copy-ambiguity cannot differ between profiles in this model. In a real
assembly, coverage influences whether a repeat collapses, and lower coverage would
plausibly collapse more. The benchmark therefore cannot detect a profile effect on
collapse, and any such effect in real data would be invisible to it. This is a property
of the model, not a finding, and it should be stated wherever the collapse rates are
reported.

**Background breaks are a mechanism-free placeholder.** B1 and B2 reproduce the observed
length distribution without claiming to know what produces it. Uneven coverage,
low-complexity sequence, graph ambiguity and assembler filtering are candidates;
establishing which would need read-level and graph evidence not gathered here.

**N50 is matched, the break positions are not.** The model places background breaks at
random. A real assembler places them where coverage and graph structure dictate. Two
assemblies with identical N50 can separate genes from markers at different rates, so
agreement on summary statistics is weaker evidence than agreement on the collapse
behaviour reported above.
