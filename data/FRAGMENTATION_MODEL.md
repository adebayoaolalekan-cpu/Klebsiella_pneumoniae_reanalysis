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

Only B1 is tuned per profile. Component A is fixed and B2 runs until the count is met.

## Hitting the four profiles

On the pilot genome, with the repeat threshold fixed at 500 bp:

| Profile | B1 breaks | Contigs | N50 achieved | N50 target | Error | L50 |
|---|---|---|---|---|---|---|
| Clo_Nlo | 38 | 175 | 159,323 | 151,653 | 5.1% | 11 |
| Clo_Nhi | 2 | 175 | 307,459 | 281,174 | 9.3% | 5 |
| Chi_Nlo | 37 | 298 | 155,823 | 151,653 | 2.7% | 12 |
| Chi_Nhi | 1 | 298 | 284,260 | 281,174 | 1.1% | 4 |

L50 runs 4 to 12 against the deposits' 5 to 16, median 8, so the large-contig fraction
is in the observed range rather than merely the summary statistics matching.

The B1 column is itself a result. Reaching the low-N50 profiles takes 37 to 38
background breaks; reaching the high-N50 profiles takes 1 to 2. Repeats contribute 13
contigs in every case. On this genome the observed N50 range is therefore set mostly by
background fragmentation, not by repeat structure.

## Validation against the real assembly

The pilot ran ART and SKESA on this genome and produced a 9,292 bp contig carrying a
collapsed blaCTX-M-15, with both plasmid replicon markers on separate contigs and no
same-contig association for rule R1.

The model, from the closed sequence alone, produces a 9,335 bp contig carrying the same
collapsed gene, with the markers on separate contigs and R1 failing. The contig lengths
differ by 43 bp.

Collapse loss agrees too: the model drops 74,163 bp, 1.39 percent of the genome, where
the real assembly lost 78,545 bp, 1.47 percent.

## Pilot outcome, four profiles by five seeds

Scored as resolution status crossed with R1 outcome, 60 gene occurrences in total:

| Resolution | R1 outcome | True location | n |
|---|---|---|---|
| Copy-ambiguous | No assignment | Chromosome | 20 |
| Copy-ambiguous | No assignment | Plasmid | 20 |
| Fragmented | No assignment | Chromosome | 20 |

R1 is correct on 0 of 60. Two of the three gene occurrences are copy-ambiguous in every
run. The result does not move across profiles or seeds.

This genome is an extreme case and should not be read as a benchmark result: its only
plasmid-borne target lies inside a repeat shared with the chromosome, so no assembly
could resolve it. It is reported because it is the genome with a real assembly to check
against.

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
