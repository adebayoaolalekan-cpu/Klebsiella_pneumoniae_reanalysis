# Results text for the Nigerian comparison

Agreed wording, with every figure checked against
`data/medugu_paired_resfinder2021.csv` by `scripts/26_medugu_paired.py` and
`scripts/27_medugu_clustered.py`. One figure differs from the reviewed draft: the
median length of the assigned contigs is 5,152.5 bp across the 22 assigned, not
5,144 bp, which is the median across all 23 occurrences including the unplaced
one.

---

Application of the two analytical approaches to the 16 *Klebsiella pneumoniae*
assemblies from the Medugu collection identified 23 target-gene occurrences,
comprising 15 blaCTX-M-15, four blaNDM-1, three blaOXA-48 and one blaNDM-5. The
publication-compatible proximity rules (R1 to R3) produced no plasmid
assignments, whereas MOB-recon assigned 22 occurrences to nine primary plasmid
clusters. The remaining blaNDM-5 occurrence was present on a 4,466 bp contig
labelled as chromosomal by MOB-recon; however, this contig lacked a primary
plasmid cluster, replicon marker, relaxase marker and Mash nearest neighbour, and
contained two insertion-sequence annotations. Examination of the classifier
outputs indicated that the chromosome label represented the absence of a
plasmid-cluster assignment rather than independent positive evidence of
chromosomal localisation. This occurrence was therefore classified as unplaced
rather than chromosomal.

The MOB-recon-assigned contigs ranged from 1,944 to 16,879 bp, with a median
length of 5,152.5 bp. Contig length alone did not preclude proximity-based
assignment, since a contig of this size can accommodate a replicon and a
resistance determinant together; what prevented the rules from making a call was
the absence of the relevant replicon marker on the same sequence record.
MOB-recon assigned these contigs to plasmid clusters despite that absence, which
indicates that the two approaches draw on different sequence information and
apply different classification criteria. Across genomes, which is the unit at
which the isolates were sampled, the difference in the proportion of target
occurrences receiving a plasmid-cluster assignment was 0.969, with all 16 genomes
favouring MOB-recon (exact sign-flip permutation, p = 3.05 x 10^-5; this value is
the two-sided minimum obtainable from 16 genomes). The 22 assigned occurrences
were distributed across nine primary clusters, with blaCTX-M-15 and blaNDM-1
occurring among the gene records associated with two clusters. These observations
demonstrate substantial differences in assignment behaviour between the two
approaches. Nevertheless, because closed-reference truth was unavailable for the
Nigerian assemblies, the results do not establish the accuracy of the individual
plasmid assignments, confirm the identity of the underlying plasmids, or indicate
transmission between isolates.

---

# Discussion text on the comparison between arms

Agreed wording, with the reference-support findings folded in. Figures checked
against `data/medugu_reference_support_resfinder2021.csv` by
`scripts/28_medugu_reference_support.py`.

The closed-reference benchmark demonstrated that MOB-recon achieved
substantially higher sensitivity than the publication-compatible proximity rules
under the evaluated fragmentation conditions. This advantage is attributable, at
least in part, to its ability to classify plasmid-associated contigs without
requiring resistance genes and replicon markers to occur on the same sequence
record. Application to the Nigerian clinical collection similarly demonstrated a
marked difference in assignment behaviour: MOB-recon placed 22 of 23 target-gene
occurrences into plasmid clusters, whereas none satisfied the registered
proximity rules. Nevertheless, these assignments should not be interpreted as
independent confirmation of plasmid localisation. MOB-recon relies partly on
reference plasmid sequences and their associated similarity clusters, and its
performance depends on the representation of the query plasmids within that
reference system.

Characterisation of that reference support showed the assignments to be
heterogeneous. The assigned contigs were not novel with respect to the reference
set, aligning to deposited plasmids at 99.94 per cent nucleotide identity or
better. However, each contig also aligned to between 150 and 4,864 deposited
plasmids distributed across 17 to 580 primary clusters, such that a median of
only 0.6 per cent of matching reference plasmids belonged to the cluster to which
the contig was assigned. None of the 22 gene-bearing contigs carried a replicon or
relaxase marker, and the Mash nearest-neighbour values were identical for all
contigs within a given reconstructed plasmid bin, indicating that the reference
evidence applied to the bin rather than to the individual contig. On this basis,
16 of the 22 assignments were supported by bins containing independent replicon
evidence and of a length comparable to the reference plasmids of their cluster,
whereas six, all blaCTX-M-15, were not. Although the evaluated isolates belong to
the Enterobacteriaceae, the extent to which the reference database represents
Nigerian *K. pneumoniae* plasmid diversity could not be determined, because the
installed reference table records host organism and taxon identifier but no
geographic or collection-date information.

Consequently, the Nigerian findings establish the ability of MOB-recon to
generate plasmid-cluster assignments where proximity-based rules fail, but they
do not establish the accuracy of those assignments or their correspondence to
circulating Nigerian plasmid lineages. Arm A demonstrates the limitations of
local gene-to-replicon proximity in fragmented assemblies. Arm B demonstrates the
additional classification capability provided by a reference-dependent
reconstruction approach. Neither method independently establishes the physical
location of these resistance genes in the absence of closed-genome truth.

---

# Thesis

Analytical method and assembly resolution influence the recovery and
classification of plasmid-associated resistance genes, while the reliability of
reference-dependent plasmid assignments remains conditional on the
representativeness of the reference database.
