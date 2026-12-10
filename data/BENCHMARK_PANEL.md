# Closed reference benchmark panel

Thirty complete *Klebsiella pneumoniae* genomes against which both arms are calibrated
before any Nigerian outcome is inspected. In a closed genome every replicon is a
separate, circularised sequence record labelled chromosome or plasmid, so the true
location of each resistance gene is not inferred, it is read off the deposit.

Retrieved from NCBI Datasets on 10 December 2026. Regenerate with
`scripts/06_select_panel.py`.

## How the pool was narrowed

| Stage | Genomes |
|---|---|
| Complete RefSeq *K. pneumoniae*, atypical excluded | 3,931 |
| Carrying at least one plasmid | 3,722 |
| Of those, African origin | 59 |
| Of those, Nigerian origin | 1 |
| Downloaded and screened (all African, plus a global spread capped at 3 per country) | 129 |
| Carrying blaCTX-M-15 or a carbapenemase, with at least one plasmid | 109 |
| Selected into the panel | 30 |

## What the panel holds

| Property | Value |
|---|---|
| Genomes | 30 |
| African origin | 17 |
| Countries | 18 |
| Sequence types | 19 distinct |
| Total plasmids | 127 |
| Distinct plasmid replicon types | 46 |
| Carbapenemase families | 10 |
| Total genome span | 174.3 Mb |
| AMR gene calls (truth table) | 581 |
| Target gene calls | 78 |

African origin: South Africa 10, Egypt 2, Ghana 2, Kenya 2, Nigeria 1.

## Why both locations matter

A benchmark drawn only from plasmid-borne target genes can measure missed plasmid
calls but not false ones, so its error profile would be half-blind. The panel was
selected to carry target genes in both places:

| Target class | On chromosome | On plasmid |
|---|---|---|
| blaCTX-M-15 | 17 | 18 |
| Carbapenemase | 8 | 35 |

Sixteen of the thirty genomes carry target genes in both locations at once, which is
the hardest case for any assignment rule: the same genome offers a true positive and
a true negative for the same question.

Carbapenemase families present: blaNDM-1, blaNDM-5, blaNDM-7, blaOXA-48, blaOXA-181,
blaOXA-232, blaKPC-2, blaKPC-3, blaKPC-21, blaIMP-4.

## Selection rules, in order

1. The single Nigerian complete genome.
2. Genomes with a chromosomal target gene, to ten, African preferred.
3. One genome per carbapenemase family present in the pool.
4. African representation to twelve.
5. Remainder chosen for new plasmid replicon types.

Each genome's `selection_reason` column records which rule admitted it. Quotas are
asserted against the achieved panel, not against counters, and the script exits
non-zero if any quota is unmet.

## Four things that qualify this panel

**The ResFinder database is not the one the protocol pins.** Gene calls use abricate
1.4.0 with its bundled ResFinder, 3,206 sequences dated 2026-Apr-3. Section 4 of the
protocol pins the 30 May 2021 release, whose two distribution points are both
unreachable from this environment. The truth table is therefore built on a later
database than registered. This affects which genes are called, not where they sit,
since location comes from the deposit's own replicon labels.

**Nigeria is represented by one genome, and it is not clinical.** GCF_056382215.1,
strain S6B, ST966, collected 2024 from a poultry farm, host *Gallus gallus*, one
plasmid, blaCTX-M-15 present twice on the chromosome and once on the plasmid. Medugu
et al. is neonatal clinical sepsis. The genome is kept because for measuring how
fragmentation separates a gene from its replicon a plasmid is a plasmid, but the
panel should not be described as containing Nigerian clinical representation, and no
inference about Nigerian clinical plasmids rests on it.

**Truth is as good as the deposit.** A gene is chromosomal or plasmid-borne here
because the submitter circularised and labelled it so. Mislabelled or
incompletely closed deposits would propagate into the truth table. All 609 replicon
records in the screened set parsed to an unambiguous chromosome or plasmid label,
with none unclear.

**Detection thresholds are fixed and arbitrary at the margin.** Resistance genes are
kept at 90 percent coverage and 95 percent identity, plasmid replicons at 80 and 95.
Hits below those are not in the truth table and cannot be scored either way.

## Files

- `benchmark_panel.csv` one row per genome: accession, strain, ST, origin, host,
  replicon counts, target gene counts by location, replicon types, selection reason.
- `benchmark_truth.csv` one row per AMR gene call: genome, replicon accession,
  replicon kind and name, gene, coordinates, coverage, identity, target class.
