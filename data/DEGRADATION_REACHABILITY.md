# The registered design is not fully reachable, and the repeat floor is why

Plan step 5 degrades all 30 panel genomes to all four target profiles. Run at the
500 bp repeat floor the model had been using, it produced 91 of the 120 cells.

## Where the failures are

Every failure sits on the high-N50 profile, target 281,174 bp, which is the
observed upper quartile. Both low-N50 profiles came out 30 of 30 at every setting
tested. At 500 bp, 28 of the 29 failures were N50 too low, by as much as 47
percent.

That is a ceiling rather than a tuning miss. Component A breaks at every repeat it
detects, and after those breaks the surviving contigs cap what any N50 can be.
A genome whose repeat-broken N50 is 148 kb cannot be brought to 281 kb by later
breaks, which only lower it further.

It follows directly from the over-collapse measured in `MODEL_VALIDATION.md`. The
model breaks at more repeats than SKESA does, by 9 to 54 percent of collapsed
sequence across four genomes, so it drives N50 below what a real assembly of the
same genome reaches, and part of the observed upper quartile is out of reach for
that reason alone.

**This corrects a claim made earlier in `FRAGMENTATION_MODEL.md`**, that the
benchmark outcome does not depend on the thresholds. That was established for
which contig a gene lands on, on one genome. It was never established for whether
the design's cells are reachable, and they are not.

## Reachability against the repeat floor

| Repeat floor | Cells of 120 | Clo_Nhi | Chi_Nhi |
|---|---|---|---|
| 500 bp | 91 | 17/30 | 14/30 |
| 1000 bp | 100 | 22/30 | 18/30 |
| 1500 bp | 114 | 27/30 | 27/30 |
| 2000 bp | 113 | 28/30 | 25/30 |
| 3000 bp | 109 | 25/30 | 24/30 |

1500 bp is the peak. It is also the value that matched the collapse measured from
four real assemblies within 8 percent at any identity from 95 to 99, where 500 bp
ran 38.5 percent high. Two measurements with nothing to do with each other agree
on it.

## Moving the floor does not move the scoring

Every one of the 78 target gene occurrences was relocated at both floors. A gene
sits either on its own contig or, where its repeat copy was collapsed, on the
representative contig of its family as an alternative origin.

| Repeat floor | On its own contig | Carried as an alternative origin | Lost |
|---|---|---|---|
| 500 bp | 61 | 17 | 0 |
| 1500 bp | 62 | 16 | 0 |

Nothing is lost at either setting. One occurrence of 78 changes status,
blaCTX-M-15 at position 31,849 in GCF_019928405.2, and it changes from being
carried as an alternative origin to sitting on its own contig, which is more
information rather than less. So the floor governs how fragmented the simulated
assemblies are, not what any gene is scored as.

An earlier count in this session reported 17 of 78 target genes as unlocatable.
That was a fault in the lookup, which did not follow alternative origins. The
corrected figure is zero at both floors.

## What is still unreachable at 1500 bp

Six cells across four genomes, and they fail in both directions:

| Genome | Cell | N50 error | Component-A contigs |
|---|---|---|---|
| GCF_001316565.3 | Clo_Nhi, Chi_Nhi | -17.0%, -20.7% | 78 |
| GCF_001644765.1 | Clo_Nhi, Chi_Nhi | -10.9%, -11.9% | 55 |
| GCF_062101965.1 | Clo_Nhi | +11.4% | 60 |
| GCF_020407015.2 | Chi_Nhi | +11.6% | 39 |

Two cannot reach the N50 because their repeat load breaks them too far. Two
overshoot, because at 175 contigs they cannot be broken down to 281 kb without
pushing the count past its budget. So the four are not simply the high-repeat end
of the panel: the panel median is about 44 component-A contigs, and one of the
four sits below it. Any bias from their absence is not monotonic in repeat load.

Four of the six miss by 11 to 12 percent against a tolerance of 10 percent.

## What dropping them would cost

| | Genomes | Cells | African | STs | Countries | Carbapenemase families | Target occurrences |
|---|---|---|---|---|---|---|---|
| All 30 | 30 | 120 | 17 | 19 | 18 | 10 | 78 |
| The 26 kept | 26 | 104 | 15 | 18 | 16 | 10 | 68 |

All ten carbapenemase families survive. Two African isolates go, one from Kenya
and one from South Africa, both blaNDM-1 carriers. blaCTX-M-15 goes from 17
chromosomal and 18 plasmid occurrences to 14 and 17.
