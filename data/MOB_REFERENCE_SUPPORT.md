# What the 22 Nigerian plasmid-cluster assignments rest on

MOB-recon places a contig by similarity to a reference set of complete plasmids,
clustered at a permissive Mash distance. The benchmark measured its accuracy
against closed genomes; it did not test whether its reference set represents
Nigerian plasmids. This document characterises the reference support behind the
22 assignments so that strong similarity, broad cluster membership and
independent marker evidence can be told apart.

**It does not validate plasmid localisation and cannot.** The classifier and its
reference set are not independent ground truth. Nothing here converts an
assignment into a biological finding.

## 1. What the MOB-suite paper states, verified

Robertson and Nash
([2018](https://doi.org/10.1099/mgen.0.000206)) describe MOB-recon as combining
replicon and relaxase markers with a reference database of complete, clustered
plasmid sequences. Reading the paper confirms each caution attributed to it:

- The default clustering thresholds are described as heavily optimised for
  publicly available *Enterobacteriaceae* plasmids, and as possibly unsuited to
  other taxa.
- The primary clustering threshold is a deliberately permissive Mash distance of
  0.05. The authors note that the metric groups plasmids of considerably
  different size, which they regard as desirable for reconstruction, and that one
  genetic distance threshold will not partition all plasmid variability.
- The authors caution that the software "will not perform well on novel plasmids" that lack
  significant sequence similarity to the database, and that the database skews
  toward *Enterobacteriaceae*.

On the reconstruction assessment, **the paper is internally inconsistent about
the denominator, and this should be quoted carefully.** The body text states that
MOB-recon accurately reconstructed 207 of the 337 plasmids it identified, and
that plasmidSPAdes and MOB-recon identified 324 and 337 plasmids respectively.
Table 1 instead gives 337 for plasmidSPAdes and 377 for MOB-recon. The
numerators agree at 102 and 207; only the totals disagree. So the correct
reconstruction share is either 207 of 337 (61.4 percent, the text) or 207 of 377
(54.9 percent, the table). Table 1 also records, for MOB-recon, 50 plasmids split
across clusters, 36 merged into single clusters and 84 with a combination of
splits and merges.

Either way the point holds: a primary cluster assignment is not a demonstrated
reconstruction of an individual plasmid. A citation to this result should give
the text's figure and note the table's discrepancy rather than present one number
as settled.

That *K. pneumoniae* is an Enterobacteriaceae establishes taxonomic coverage, not
geographic or lineage coverage. The installed `clusters.txt` carries organism and
taxid and **no geographic or collection-date column at all**, so regional
representation cannot be assessed from the database as installed. Answering that
would require retrieving BioSample metadata for the reference accessions, which
this reanalysis did not register.

## 2. The failure mode the paper warns of is not the one operating here

All 22 assigned contigs align to deposited plasmids in the installed reference
set at near-perfect identity.

| | Minimum | Median | Maximum |
|---|---|---|---|
| Best-hit nucleotide identity | 99.94% | 100.00% | 100.00% |
| Best-hit query coverage | 81.0% | 100.0% | 100.0% |

No contig failed to align at 80 percent identity. These are not novel sequences
without database similarity, so the specific caution about novel plasmids does
not describe this collection.

## 3. But the sequence is not specific to the cluster it was assigned to

The same alignment shows why near-perfect identity settles less than it appears
to. Each contig matches a large share of the reference set.

| | Minimum | Median | Maximum |
|---|---|---|---|
| Deposited plasmids matched at 80% identity or better | 150 | 2,275 | 4,864 |
| Distinct primary clusters those plasmids belong to | 17 | 266 | 580 |
| Share of matched plasmids lying in the assigned cluster | 0.1% | 0.6% | 42.0% |

The best local-alignment hit lies in the assigned cluster for only 5 of the 22.
The three blaOXA-48 contigs are the narrowest case, matching 150 plasmids across
17 clusters with 42 percent inside the assigned cluster; every blaCTX-M-15 and
blaNDM-1 contig matches thousands across hundreds.

This is what a resistance gene in a mobile context looks like against a plasmid
database: the contig's sequence recurs across much of the deposited plasmid
population, so it carries little information about which plasmid it came from.

A caution against over-reading this: Mash distance compares whole sequences while
blastn finds local alignments, so the two are not the same quantity and a
disagreement between them is not an error by either. MOB-recon is internally
consistent with its own criterion, as section 4 shows.

## 4. The reference evidence is bin-level, not contig-level

This is the crux, and it was not obvious from the output.

In every one of the 49 cases where an assembly's primary cluster holds two or
more contigs, all contigs in that cluster carry **the same** `mash_nearest_neighbor`
and the same `mash_neighbor_distance`. The fields therefore describe the
reconstructed plasmid bin, and the gene-bearing contig inherits them. A Mash
distance of 0.0002 between a 2,537 bp contig and a reference plasmid of about
70 kb was the clue: it is not a contig-level figure.

Read at bin level, MOB-recon is coherent. All 22 bins have their Mash nearest
neighbour inside the assigned cluster, and the distances sit well under the 0.05
threshold (minimum 0.0002, median 0.0054, maximum 0.0455).

What this means for the claim being made. The evidence that a given resistance
gene is plasmid-borne is not that its contig resembles a plasmid. It is that its
contig was binned with other contigs, and that the bin collectively resembles a
reference plasmid. Whether the gene's contig belongs in that bin is the step
nothing here tests.

**No gene-bearing contig carries a marker of its own.** In 22 of 22, the contig
has neither a replicon nor a relaxase. That is an independent confirmation of the
Arm A result through a different marker database: MOB-suite's own replicon set
also finds nothing on these contigs.

## 5. Graded support: 16 stronger, 6 weaker

Grading by whether the bin carries independent marker evidence, whether its total
length is within twofold of its cluster's reference median, whether the Mash
distance is clear of the threshold, and whether the bin is more than the gene
contig alone.

| Grade | Occurrences |
|---|---|
| Stronger | 16 of 22 |
| Weaker | 6 of 22 |

The 16 stronger assignments are all four blaNDM-1 occurrences, all three
blaOXA-48 occurrences and nine of the 15 blaCTX-M-15 occurrences. Their bins
carry a replicon, 13 also a relaxase, and bin length runs 0.81 to 1.37 times the
cluster's reference median, which for clusters AA405, AA277 and AA002 means a bin
within a few percent of a typical reference plasmid of that cluster.

All six weaker assignments are blaCTX-M-15:

| Assembly | Cluster | Why |
|---|---|---|
| GCA_030234565.1 | AA553 | No replicon or relaxase in the bin; bin 0.31x the reference median; Mash 0.0363 |
| GCA_030234605.1 | AA554 | No replicon or relaxase in the bin; bin 0.33x the reference median; Mash 0.0377 |
| GCA_030239185.1 | AA277 | Bin 0.43x the reference median; Mash 0.0455, closest of all to the threshold |
| GCA_030239205.1 | AA513 | No replicon or relaxase; bin 2.33x the reference median; Mash 0.0442 |
| GCA_030239265.1 | AA513 | No replicon or relaxase; bin 2.05x the reference median; Mash 0.0404; bin is the gene contig alone |
| GCA_030239295.1 | AE971 | No replicon or relaxase; bin is the gene contig alone |

Two of these bins consist of the gene-bearing contig by itself, so there is no
bin-level evidence beyond the contig, and the contig has no marker. Cluster AA513
is worth naming separately: its commonest reference host is *Salmonella enterica*,
its reference plasmids run 7,438 to 12,391 bp, and both Nigerian contigs assigned
to it are larger than its largest reference.

## 6. Size spread within the nine clusters

The paper's caution that the permissive threshold groups plasmids of considerably
different size is present here but modest.

| Cluster | Reference plasmids | Size range | Fold | Distinct hosts | Commonest host |
|---|---|---|---|---|---|
| AA002 | 172 | 55,141 to 156,910 | 2.8 | 32 | *K. pneumoniae* |
| AA405 | 69 | 194,664 to 373,179 | 1.9 | 10 | *K. pneumoniae* |
| AA277 | 25 | 108,256 to 307,743 | 2.8 | 4 | *K. pneumoniae* |
| AA276 | 17 | 116,325 to 271,255 | 2.3 | 2 | *K. pneumoniae* |
| AA553 | 17 | 38,695 to 94,760 | 2.4 | 1 | *K. pneumoniae* |
| AA019 | 13 | 48,790 to 183,663 | 3.8 | 1 | *K. pneumoniae* |
| AA513 | 8 | 7,438 to 12,391 | 1.7 | 1 | *Salmonella enterica* |
| AA554 | 4 | 63,291 to 87,411 | 1.4 | 1 | *K. pneumoniae* |
| AE971 | 3 | 2,954 to 3,679 | 1.2 | 2 | *K. pneumoniae* |

Clusters range from 3 to 172 reference plasmids, so reference support is far
broader for some assignments than others. The installed set holds 23,240
reference plasmids in 7,282 primary clusters.

## 7. What may and may not be said

May be said:

- The assigned contigs are not novel with respect to the reference set; they
  align to deposited plasmids at 99.94 percent identity or better.
- MOB-recon's assignments follow its own criterion consistently: every bin's Mash
  nearest neighbour lies in the assigned cluster, below the 0.05 threshold.
- 16 of 22 assignments rest on a bin with independent replicon evidence and a
  length close to its cluster's reference plasmids; 6 do not, and all 6 are
  blaCTX-M-15.
- No gene-bearing contig carries a replicon or relaxase of its own, so in every
  case the plasmid evidence belongs to the bin rather than to the contig.

May not be said:

- That any of the 22 genes is physically located on a plasmid. The evidence is
  reference similarity at bin level, which is not independent of the classifier.
- That the assignments are accurate. The reference set is not ground truth, and
  the paper's own reconstruction assessment partitioned correctly in 207 of 337
  cases by its text.
- That the reference set represents Nigerian plasmid diversity. It carries no
  geography, so the question was not addressable here.
- That a cluster is a plasmid lineage, or that the 0.6 percent median specificity
  figure means the assignment is wrong. It means the contig's sequence does not
  by itself select the cluster.

## Reproducing

```
scripts/28_medugu_reference_support.py --gene-db resfinder2021
```

Writes `data/medugu_reference_support_resfinder2021.csv`, one row per assigned
occurrence with the cluster, the bin's composition and markers, the bin-level
Mash neighbour and distance, the blastn best hit with identity and coverage, the
breadth of reference matching, the cluster's reference composition, and the
support grade with its caveats.
