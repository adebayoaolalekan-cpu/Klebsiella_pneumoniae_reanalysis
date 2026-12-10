# What any marker-proximity rule can reach, before assembly enters

The registered Arm A rules assign a resistance gene to a plasmid by its proximity to a
plasmid replicon marker: R1 on the same sequence record, R2 within 1 kb, R3 within
10 kb. This asks what those rules could achieve on closed reference genomes, where
there is no assembly error of any kind. It is a ceiling, not a performance estimate.

Computed on the 30-genome panel with `scripts/07_proximity_ceiling.py`. Distances run
around the circular replicon, so a gene near the coordinate origin is scored against
markers near the end as well.

## The ceiling

All 53 plasmid-borne occurrences of blaCTX-M-15 or a carbapenemase in the panel:

| Rule | Occurrences reached | Share |
|---|---|---|
| R2, within 1 kb | 0 of 53 | 0% |
| R3, within 10 kb | 14 of 53 | 26% |
| within 20 kb | 27 of 53 | 51% |
| within 50 kb | 40 of 53 | 75% |

![Proximity rules cap out on perfect references](proximity_ceiling.png)

Distance from each plasmid-borne target gene to the nearest replicon marker on its own
closed replicon.

Gene-to-marker distance, in bp: minimum 1,603, first quartile 6,686, median 18,263,
third quartile 39,134, maximum 129,623.

**R2 as registered cannot make a single positive assignment anywhere in this panel.**
Not because of fragmentation, not because of collapse, but because no resistance gene
in 30 diverse closed genomes sits within 1 kb of a replicon marker. The closest is
1,603 bp. Replicon markers and resistance cassettes occupy different parts of a plasmid,
and 1 kb does not span the gap.

R3 reaches about a quarter of plasmid-borne target genes on perfect sequence. On draft
assemblies it can only do worse, because a gene and a marker 10 kb apart must also land
on one contig.

Two plasmids in the panel carry a target gene and no detectable replicon marker at all.
No marker-based rule reaches those at any threshold.

## Cross-replicon sequence sharing

Separately, for all 78 target occurrences, how often is the sequence around the gene
shared with another replicon at 95 percent identity or better:

| Gene's true location | Occurrences | Context shared with another replicon |
|---|---|---|
| Chromosome | 25 | 11 (44%) |
| Plasmid | 53 | 10 (19%) |
| Both | 78 | 21 (27%) |

Median shared block 3,050 bp. In 12 of the 21, the shared sequence extends past a
450 bp insert on both sides, so no unique sequence lies within paired-end reach to
anchor the copy to one replicon. That is the structure behind the collapse recorded in
`FRAGMENTATION_PILOT.md`.

So the mechanism found in the pilot is real across the panel but not dominant: it puts
roughly one in five plasmid-borne target genes at risk, rather than most of them.

## What this does and does not say

It is a ceiling on Arm A only. Arm B does not use distance: MOB-recon assigns whole
contigs to plasmid reconstructions, so these numbers say nothing about its reach, and
the two arms do not have the same information available. That asymmetry is itself worth
reporting in the benchmark.

It depends on what PlasmidFinder detects. Markers below the 80 percent coverage and
95 percent identity thresholds are not counted, so a plasmid recorded here as having no
marker may carry a divergent one.

It is computed on this panel, not on Medugu's isolates, and panel composition was
chosen for benchmark balance rather than to represent Nigerian clinical plasmids.

It is a ceiling, so real performance on draft assemblies is lower than every figure
above, by an amount the benchmark is meant to measure.

## Why it matters for the reanalysis

Medugu et al. report no resistance gene mapped to a plasmid. The reanalysis was built
on the observation that they state no assignment rule, so the result cannot be
replicated as written. This adds something sharper: if the rule was proximity-based and
strict, a null result was close to guaranteed before their data was touched. R2 returns
nothing on perfect closed genomes. A null result under such a rule is a property of the
rule, not a finding about the isolates.

That is a statement about what the registered rules can do, derived from reference
genomes alone. It is not a claim about which rule Medugu et al. used, which remains
unknown, nor about their isolates, which have not been examined.
