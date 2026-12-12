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
