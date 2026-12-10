# Arm B cannot run yet: the MOB-suite database is unreachable

The registered protocol names MOB-recon as Arm B. The software is now in place and
the database is not.

## What works

MOB-suite 3.1.9 installs and imports cleanly in a dedicated environment
(`mob-arm-b`, Python 3.10, pandas 1.5.3, with blast and mash). An earlier attempt
in the main benchmark environment resolved to MOB-suite 3.0.0, which is from 2020
and fails on import against pandas 2.3.3: it reads `EmptyDataError` from
`pandas.io.common`, where pandas 2 no longer keeps it. That is a version problem,
not a blocker, and the separate environment settles it.

## What does not

MOB-recon needs five reference files that the package does not ship:

| File | Status |
|---|---|
| ncbi_plasmid_full_seqs.fas | missing |
| ncbi_plasmid_full_seqs.fas.msh | missing |
| repetitive.dna.fas | missing |
| clusters.txt | missing |
| host_range_ncbi.txt | missing |

The `data.tar.gz` inside the installed package is a zero-byte placeholder. Version
3.1.9 lists exactly one download mirror, Zenodo record 10304948, and the network
allowlist refuses it. Version 3.0.0 listed two, Zenodo and
`share.corefacility.ca`, and both are refused as well. Without these files
`mob_init` cannot complete and `mob_recon` cannot be run at all.

## Why nothing here can stand in for it

`ftp.ncbi.nlm.nih.gov` is reachable, so the plasmid sequences themselves could be
fetched and a mash sketch built. The cluster assignments could not. MOB-recon's
output is a primary and secondary cluster code per contig, and those codes come
from MOB-suite's own curated clustering of plasmid sequences, which is the
published artefact the protocol compares against. Rebuilding a clustering from
NCBI sequences would produce a different method reporting under MOB-recon's name,
and the registered comparison would no longer be the one described. So no
substitute is used.

## What this does and does not hold up

Arm A needs nothing from outside: abricate 1.4.0 carries ResFinder (3,206
sequences, dated 2026-Apr-3) and PlasmidFinder (488 sequences), both already
present and pinned. Degrading the panel and running R1, R2 and R3 over it
therefore proceed as planned, and Arm B is a separate pass over the same degraded
assemblies, so none of that work is wasted or has to be repeated.

What is held up is the paired comparison, which is the point of the benchmark. The
calibration is not complete until both arms have run on the same degraded panel,
and no Nigerian outcome is inspected until it is.

## What would resolve it

Adding `zenodo.org` to the network allowlist, as `api.ncbi.nlm.nih.gov` and
`ftp.ncbi.nlm.nih.gov` were added earlier. That is the host MOB-suite's own
maintainers publish the database on, and record 10304948 is the release that
version 3.1.9 expects, so the version used in the comparison would be the one the
software pins rather than one chosen here. Opening a host opens it for both
reading and sending, which is why it is not something to do unasked.
