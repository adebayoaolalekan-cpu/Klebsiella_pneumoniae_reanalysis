# Species composition of the Medugu collection, before any outcome is opened

Written in response to a review warning that the collection is mixed
Enterobacterales with a smaller strict *K. pneumoniae* subset, and that the
distinction must be preserved. The warning is well founded, and checking it
turned up three discrepancies worth settling before the Nigerian analysis runs.

Everything here comes from the paper's supplementary table joined to BioSample
records and from NCBI assembly metadata. No Nigerian assembly sequence has been
examined and no localisation outcome computed.

## Two counts, both correct

| Source | Records |
|---|---|
| paper's supplementary table joined to BioSamples (`medugu_manifest.csv`) | 49 |
| assemblies under the BioProject at NCBI (`medugu_all52_assembly_stats.csv`) | 52 |

| Species (NCBI) | Of the 49 | Of the 52 |
|---|---|---|
| *Klebsiella pneumoniae* | 16 | 16 |
| *Klebsiella quasipneumoniae* | 10 | 11 |
| *Enterobacter cloacae* | 9 | 9 |
| *Escherichia coli* | 6 | 7 |
| *Serratia ureilytica* | 4 | 4 |
| *Citrobacter freundii* | 2 | 2 |
| *Pseudomonas aeruginosa* | 1 | 1 |
| *Enterobacter hormaechei* | 1 | 1 |
| *Enterobacter bugandensis* | 0 | 1 |

So *K. pneumoniae sensu stricto* is 16 of 49 isolates, under a third of the
collection. Presenting the methodological comparison as though all 49 are
*K. pneumoniae* would misdescribe it.

## Discrepancy 1: the collection is not all Enterobacterales

NCBI identifies one isolate as *Pseudomonas aeruginosa*, which is not in the
Enterobacterales at all. The paper's table calls that same isolate
*Klebsiella pneumoniae*:

| LabID | BioSample | Paper | NCBI |
|---|---|---|---|
| 16920 | SAMN34101117 | *Klebsiella pneumoniae* | *Pseudomonas aeruginosa* |

This is the whole of the 17-versus-16 difference between the paper's
*K. pneumoniae* count and NCBI's. One of the two sources is wrong about this
isolate, and which one matters: a genus-level disagreement is more likely a
sample or label mix-up than a close-relative misidentification. It is not
resolvable from metadata and is flagged rather than decided.

## Discrepancy 2: three assemblies have no row in the paper's table

| Accession | BioSample | NCBI species |
|---|---|---|
| GCA_029848175.1 | SAMN34177920 | *Escherichia coli* |
| GCA_029848165.1 | SAMN34177918 | *Klebsiella quasipneumoniae* |
| GCA_029848155.1 | SAMN34177917 | *Enterobacter bugandensis* |

Their BioSample numbers sit in a different range from the rest, so they look like
a separate submission batch rather than omissions from a single one. None is
*K. pneumoniae*, so none affects the strict subset, but any count drawn from the
assembly set rather than the paper's table will include them.

## Discrepancy 3: *K. quasipneumoniae* is nearly as common as *K. pneumoniae*

Ten of 49 isolates are *K. quasipneumoniae*, against 16 *K. pneumoniae*. This is
the species-conflation risk the review pointed at, and it is large rather than
marginal. *K. quasipneumoniae* is routinely reported as *K. pneumoniae* by
phenotypic identification and by schemes that do not separate the complex, so a
published localisation claim about "*K. pneumoniae*" in this collection may rest
on a set that is a third *quasipneumoniae*.

That is a question the reanalysis can address directly, and it should be stated as
a question rather than an assumption: whether the published species assignment
and the genome-based one agree, isolate by isolate, is checkable from data already
in hand.

## What the benchmark used

The degradation targets were taken from the 16 assemblies NCBI identifies as
*K. pneumoniae*, which is the strict subset. The benchmark is therefore calibrated
against the right species and needs no revision. What needs care is downstream:

- Every count in the Nigerian analysis states its species basis and its
  denominator, 16 or 49 or 52.
- The primary methodological comparison is reported on the strict
  *K. pneumoniae* subset.
- Other species are reported separately if at all, never pooled into a
  *K. pneumoniae* figure.
- The *Pseudomonas aeruginosa* isolate is excluded from any Enterobacterales
  analysis and the exclusion recorded.
