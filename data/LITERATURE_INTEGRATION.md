# Literature integration from the supplied folder

47 PDFs were staged from `Klebsiella pneumoniae reanalysis materials`, triaged by
title, and the relevant ones read. About 17 were already cited. Ten references were
added and one was read and rejected. Every DOI below resolved through Crossref to the
paper named, and none is retracted.

## Papers that changed what the manuscript claims

**Teixeira et al. 2025, Brief Bioinform 26:bbaf589.** Benchmarked 13 plasmid detection
and reconstruction tools against hybrid-assembly ground truth across Enterobacterales
and Enterococcus. Three findings bear on this study.

1. About 97 per cent of bacterial genome assemblies in the public domain come from
   short-read data. Added to the Introduction as the scale of what these methods are
   applied to.
2. The two major determinants of accurate plasmid detection are representation in
   plasmid databases and assembly contiguity. This is independent confirmation of the
   two constraints the Discussion identifies, reached by a different route, and it
   moves that limitation from one tool to the whole family of reference-based methods.
3. Plasmids carrying resistance genes are more fragmented than those without them, and
   were harder to reconstruct for three of the four reconstruction tools tested. This
   is the mechanism this study measures directly as a co-location rate.

This paper also **narrowed the novelty claim**. The Introduction previously said no
study had calibrated marker-based proximity rules against closed-genome truth. Tools
have in fact been benchmarked repeatedly. The claim now distinguishes benchmarking
software packages from calibrating the publication-compatible reasoning itself, and
from measuring co-location in real deposits, which remain unaddressed.

**Johnson et al. 2023, Microb Genom 9:e001024.** Long-read-only assemblers (Canu, Flye,
Miniasm, Raven) are prone to missing plasmids, mostly those under 10 kb, while the
short-read-first hybrid assembler Unicycler recovered 100 per cent of 33 plasmids.
This **corrected the Conclusion**, which had recommended "long-read or hybrid
sequencing". It now recommends hybrid assembly rather than long reads alone. The
correction is not academic for these data: cluster AE971, to which one gene was
assigned, holds only reference plasmids of 2,954 to 3,679 bp.

**Arredondo-Alonso et al. 2017 (already cited as ref 17).** Reading it in full supplied
a figure the manuscript had not used: replicon-based prediction (PlasmidFinder) against
148 plasmids in 42 closed genomes gave precision 1.0 and recall 0.36, with the shortfall
attributed to reference database contents and de novo contig length. Those are the two
causes this study isolates. The Discussion now reports this, while stating plainly that
the quantity counted there is a plasmid and not a gene occurrence, so 0.36 is not
interchangeable with our R1 sensitivity of 0.377.

**David et al. 2020, PNAS 117:25043.** Carbapenemase genes in K. pneumoniae spread by at
least three routes: one epidemic plasmid across many lineages (blaOXA-48-like), many
plasmids across many lineages (blaVIM, blaNDM), and many plasmids within one lineage
(blaKPC); surveillance tracking chromosomal lineages alone is incomplete. Added to the
Introduction as the reason localisation matters. It also supports a new observation in
the Discussion: all three blaOXA-48 occurrences here were assigned to one cluster,
which is the pattern the epidemic pOXA-48-like plasmid would produce. This is reported
as a consistency check and explicitly not as evidence, since a classifier matching a
database in which that plasmid is heavily represented returns the same answer either way.

## Papers added as context

- **Afolayan et al. 2021, Clin Infect Dis 73:S308.** 141 Klebsiella from three Nigerian
  sentinel hospitals. Nigeria is not short of genomes; the untested part is the reasoning.
- **Ramirez et al. 2019, Front Microbiol 10:2182.** Small K. pneumoniae plasmids as
  neglected contributors to resistance. Supports the AE971 point in the Conclusion.
- **Antipov 2016 (plasmidSPAdes), Schwengers 2020 (Platon), Zhu 2023 (Plasmer),
  Camargo 2023 (geNomad).** Cited as a group so the Introduction represents the tool
  landscape honestly rather than implying only two methods exist.

## Read and rejected

**Kawa et al. 2023, Trop Med Infect Dis 8:500.** Same group as the source publication,
reporting from Yola, Nigeria. It labels genes by family ("plasmid-mediated quinolone
resistance") rather than localising them, which is standard nomenclature and not a
localisation claim, so reading it as one would misrepresent that group. With Medugu and
Afolayan already supplying Nigerian context, a third reference earned no place. Removed
from the reference list rather than wedged in.

## Also fixed while editing

- References 25 (Mash) and 26 (MLST scheme) were in the list but cited nowhere. Both
  are now cited in Methods, where the clustering distance and the typing scheme are used.
- Species names in seven reference titles were not italicised. Corrected.
- References renumbered throughout in order of first appearance; list now runs to 28.
