# Is Arm A's silence the pipeline or the isolates

Exploratory, post hoc, outside the registered protocol. The registered analysis
found that no Medugu *K. pneumoniae* contig carries both an acquired resistance
gene and a plasmid replicon marker, so R1 cannot fire. That left two
explanations: the deposit's assembly pipeline, or those 16 isolates.

**The answer is mostly neither, and the question turned out to rest on a null I
had got wrong.** Co-location is rare in all real short-read drafts, at about 3 to
4 percent. The Medugu *K. pneumoniae* sit at the bottom of that range rather than
far below a high baseline.

## 1. The deposit

BioProject PRJNA952997, submitter IFAIN_CEPHIED, released 2023-06-08. All 52
assemblies are Illumina MiSeq, assembled with **CLC Genomics Workbench v.
21.0.4**. CLC is an uncommon choice in bacterial genomics, where the SPAdes
family dominates, so a pipeline effect was a plausible mechanism rather than a
bare possibility.

## 2. Two cohorts

| Cohort | Holds constant | Varies |
|---|---|---|
| Same deposit, other species, n=36 | pipeline, platform, submitter, laboratory | isolates and species |
| Other deposits, *K. pneumoniae*, n=40 | species, assembly level, contiguity band | deposit, pipeline, isolates |

The second cohort was selected before any outcome was seen, by species, GenBank
origin, draft assembly level, Illumina-only sequencing with no long reads, and
scaffold N50 inside the Medugu *K. pneumoniae* observed range of 115,640 to
385,547. One assembly was taken per deposit, from 1,108 eligible deposits, by a
seeded shuffle, to maximise pipeline diversity. Its assemblers: SPAdes 27, CLC 3,
Unicycler 2, Velvet 2, SOAPdenovo 2, and one each of Shovill, Newbler, A5 and
SKESA.

Worth noting from building that cohort: among 12,043 GenBank *K. pneumoniae*
drafts the median scaffold N50 is 353,947, and only 15.9 percent sit at or below
the Medugu median. Most current *K. pneumoniae* deposits are long-read or hybrid
with N50 in the megabases, so the Medugu assemblies are in the lower sixth for
contiguity among short-read-era drafts.

## 3. The measurements

Share of contigs carrying an acquired resistance gene that also carry a plasmid
replicon marker. Same two databases, same abricate settings, every cohort.

| Cohort | Gene contigs | Both | Rate | 95% CI | Genome-clustered 95% |
|---|---|---|---|---|---|
| Medugu *K. pneumoniae*, 16 | 163 | 0 | 0.00% | 0.00 to 2.30% | 0.00 to 0.00% |
| Same deposit, other species, 36 | 281 | 8 | 2.85% | 1.45 to 5.52% | 1.18 to 4.79% |
| Other deposits, *K. pneumoniae*, 40 | 304 | 12 | 3.95% | 2.27 to 6.77% | 2.00 to 6.04% |
| Simulated panel at 1500 bp, 114 | 1,024 | 152 | 14.84% | for contrast | not a real cohort |

At genome level, which is the unit that was sampled:

| Cohort | Genomes | With at least one co-locating contig | Share |
|---|---|---|---|
| Medugu *K. pneumoniae* | 16 | 0 | 0.0% |
| Same deposit, other species | 36 | 8 | 22.2% |
| Other deposits, *K. pneumoniae* | 40 | 11 | 27.5% |

Fisher exact, Medugu against each: p = 0.0475 against the same deposit's other
species, p = 0.0235 against the other deposits. Significant, and only just.

## 3b. The two cohorts differ in independence, not only in rate

The genome-level test treats the Medugu 16 as 16 independent draws. They are not:
they come from one deposit and one isolate collection. MLST, scheme klebsiella,
mlst 2.35.0:

| Cohort | Genomes | Sequence types | STs per genome | Genomes in a repeated ST |
|---|---|---|---|---|
| Medugu *K. pneumoniae* | 16 | 10 | 0.62 | 11 of 16 |
| Other deposits, *K. pneumoniae* | 40 | 33 | 0.82 | 13 of 40 |

The Medugu repeats are ST147 three times, then ST14, ST25, ST429 and ST1788
twice each. Four of those five repeated STs carry an identical target-gene
profile across their members: ST147 all blaCTX-M-15 with blaNDM-1, ST1788 both
blaCTX-M-15 with blaOXA-48, ST429 and ST25 both blaCTX-M-15 alone. Only ST14
differs internally. Shared lineage with shared resistance-gene content is what
non-independence looks like here.

The comparison cohort is diverse by construction, one assembly per deposit, so
treating correlated genomes as independent inflates the Medugu side specifically.
Repeating the test with the ST as the unit:

| Unit | Medugu | Other deposits | Fisher p |
|---|---|---|---|
| Genome | 0 of 16 | 11 of 40 | 0.0235 |
| Sequence type | 0 of 10 | 11 of 33 | 0.0432 |

Collapsing to ST treats same-ST genomes as fully redundant, which is
conservative; the genome count treats them as fully independent, which they are
not. The honest reading is the range, and **the ST-level value is the one to
quote as the bound: p = 0.043.** The finding survives at both units but narrowly,
and one further clonal collapse would carry it past 0.05.

This matters for how section 5's conclusion is worded. The difference is
directionally consistent and nominally significant at both units, but it is
fragile, and it should be reported with its p-value and its unit rather than as a
bare claim of significance. The comparison against the deposit's other species,
at p = 0.0475 per genome, is weaker still and would not survive any correction
for having made two comparisons.

## 4. The pipeline is largely exonerated

This is the clearest result. The same CLC pipeline, the same platform, the same
submitter and the same laboratory produced 36 other assemblies that co-locate at
2.85 percent of gene-bearing contigs and in 22.2 percent of genomes, close to the
3.95 percent and 27.5 percent seen across 40 unrelated deposits. Had the pipeline
destroyed gene-to-replicon adjacency, its other assemblies would show near zero
too. They do not.

Contiguity does not explain the difference either. Within the other-deposits
cohort, assemblies below the cohort median N50 co-locate at 4.73 percent and
those above it at 2.96 percent, so if anything the less contiguous assemblies
co-locate slightly more. The direction is wrong for a fragmentation explanation.

## 5. Nor is it purely those 16 isolates

Within the deposit there is species structure, and the Klebsiella are the low
end of it.

| Species in the deposit | Assemblies | Gene contigs | Both | Rate | Target-gene contigs | Both |
|---|---|---|---|---|---|---|
| *K. pneumoniae* (the registered 16) | 16 | 163 | 0 | 0.00% | 23 | 0 |
| *K. quasipneumoniae* | 11 | 114 | 1 | 0.88% | 16 | 0 |
| *E. cloacae* | 9 | 74 | 6 | 8.11% | 16 | 0 |
| *E. coli* | 7 | 58 | 1 | 1.72% | 9 | 1 |
| *C. freundii* | 2 | 16 | 0 | 0.00% | 2 | 0 |
| *S. ureilytica* | 4 | 11 | 0 | 0.00% | 0 | 0 |
| Others, one each | 3 | 8 | 0 | 0.00% | 1 | 0 |

The deposit's *K. quasipneumoniae*, its closest relative to the registered 16,
sit at 0.88 percent and at zero for target genes, while its *E. cloacae* reach
8.11 percent. So holding the pipeline fixed and changing species moves the rate,
and holding species fixed and changing the pipeline also moves it. Both
directions point away from zero, and the registered 16 are the joint low point.

For the eight target genes specifically, the contrast is sharpest: 0 of 23 in the
Medugu *K. pneumoniae* against 6 of 30, or 20 percent, in *K. pneumoniae* from
other deposits.

## 6. The null I had wrong, and the correction

`ARM_A_NON_TRANSFER.md` originally reported a length-weighted permutation null
that predicted 26.0 co-locating contigs for the Medugu set, against 0 observed,
with no draw of 2,000 reaching the observed value. On that basis it stated that
genes and replicon markers are segregated far beyond chance.

**That null was wrong, and these cohorts supersede it.** It assumed genes and
markers land on contigs independently, in proportion to contig length. Real
drafts do not behave that way: both concentrate on a minority of contigs, and
replicons sit on particular ones. The empirical rate in comparable real cohorts
is 2.85 to 3.95 percent, which for 163 gene-bearing contigs predicts 4.6 to 6.4,
not 26.

| | Expected co-locating contigs | P(observing 0) |
|---|---|---|
| Length-weighted null, as first reported | 26.0 | < 0.0005 |
| Same deposit, other species, rate | 4.6 | 0.0090 |
| Other deposits, *K. pneumoniae*, rate | 6.4 | 0.0014 |

The deficit is real and it is statistically supported, but it is a shortfall of
about five expected events rather than twenty-six. The claim that the two classes
of feature are segregated far beyond chance is withdrawn. What stands is that
co-location is intrinsically uncommon, and that this collection sits at the
bottom of the observed range.

## 7. The degradation model, restated more defensibly

The earlier statement was that the model reproduced contig length and failed to
reproduce co-location, comparing its 14.84 percent with Medugu's zero. These
cohorts allow a better comparison. Real drafts co-locate at 2.85 to 3.95 percent,
so the model over-states co-location roughly fourfold against real data in
general, not merely against this one collection.

That matters for reading the benchmark. R1's measured sensitivity of 0.377 and
28.0 percent end-to-end recovery were obtained on drafts whose co-location rate
is about four times what real short-read drafts show. The benchmark was therefore
generous to Arm A against any real collection, which is a broader and better
supported statement than the one it replaces.

## 8. What this supports

- Proximity rules are weak in real short-read drafts generally, because the
  adjacency they require is present for only about 3 to 4 percent of
  gene-bearing contigs.
- The Medugu deposit's assembly pipeline is not the explanation for Arm A's
  silence, since the same pipeline's other 36 assemblies co-locate at the usual
  rate.
- The registered 16 sit below comparable cohorts, p = 0.0235 per genome and
  p = 0.0432 per sequence type against other deposits, with species structure
  within the deposit pointing the same way for Klebsiella. The result is nominally
  significant at both units and fragile at both.
- The central conclusion does not depend on resolving pipeline against isolates,
  because the rate is low in every real cohort measured.

Not supported:

- That the 16 isolates are biologically unusual. They comprise 10 sequence types,
  not 16 independent isolates, and with about five expected events chance remains
  a contributor; the conservative test gives p = 0.0432.
- Any claim of significance stated without its unit. The same comparison gives
  0.0235 per genome and 0.0432 per sequence type.
- Any claim about segregation far beyond chance. Withdrawn, see section 6.
- Anything about species other than those measured, or about long-read
  assemblies, which were excluded by design.

## Reproducing

```
mlst --scheme klebsiella   # over both K. pneumoniae cohorts, into .cache/mlst_cohorts
scripts/31_colocation_lineage.py
scripts/29_colocation_cohort.py --accessions data/medugu_other36_accessions.txt \
    --tag deposit_other36 --download --call --stat
scripts/29_colocation_cohort.py --accessions data/cohort_other_deposits_accessions.txt \
    --tag other_deposits --download --call --stat
scripts/30_colocation_compare.py
```

Cohort selection is recorded in `data/cohort_other_deposits_selection.csv` with
each assembly's deposit, assembler, platform and N50. Per-assembly counts are in
`data/colocation_deposit_other36.csv` and `data/colocation_other_deposits.csv`.
