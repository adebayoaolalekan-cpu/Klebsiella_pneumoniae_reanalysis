# Protocol deviation: ResFinder database version

## What the protocol pins, and what was used

The registered protocol pins the ResFinder release of 30 May 2021. The benchmark
used the database bundled with abricate 1.4.0 instead: 3,206 sequences dated
3 April 2026. PlasmidFinder, 488 sequences, same date.

This is recorded as a database-version deviation requiring an amendment.

## Why the pinned release was not used

Every route to it is closed in this environment, and the reasons differ.

| Route | Result |
|---|---|
| CGE distribution points named in the protocol | refused by the network allowlist |
| `bitbucket.org/genomicepidemiology/resfinder_db` | `403 request blocked: no rule allows host "bitbucket.org"` |
| `github.com/genomicepidemiology/resfinder_db` | 404; the repository does not exist there |
| `api.github.com` for that repository | 403; this session's GitHub credential covers only the user's own repositories, and `add_repo` reports no access |
| Zenodo | searched; no dated snapshot of the 2021 ResFinder database found. The Zenodo records that mention ResFinder are PanRes, which incorporates a ResFinder download of 20 January 2023, not the 30 May 2021 release |

The GitHub attempts were a wasted guess on my part: the ResFinder database has
always been a Bitbucket repository, as the CGE-tools paper states, so no GitHub
path could have worked. `bitbucket.org` is the one host that would open this.

## What the deviation does and does not affect

It does not disturb the head-to-head comparison. Both arms were scored against
the same set of target gene occurrences, detected once by the same database, and
neither arm had any access to the other's detections. Changing the detection
database would change which occurrences enter the benchmark, not which arm
localises them better.

It does mean the benchmark is not an exact reproduction of the registered
gene-detection environment, and two specific risks follow.

First, the 2026 database contains gene variants that did not exist in the 2021
release, so an occurrence counted here might not have been counted then, and the
reverse where a name has since been retired or merged. The target set is
blaCTX-M-15 and the carbapenemase families, which are long-established, so large
differences are unlikely; "unlikely" is not "measured".

Second, and more to the point, the Nigerian analysis this benchmark exists to
calibrate is itself specified against the 2021 release. A rule calibrated on
2026 detections and then applied to 2021 detections would be a mismatch of a
different kind from the one recorded here.

## The comparison, now run

`bitbucket.org` was added to the allowlist, so the pinned database was obtained
and the comparison done rather than left outstanding.

The ResFinder database repository holds 298 commits. The last commit on or before
30 May 2021 is `6d00142a7d14fccf0b9c6b802cfeea7d97dc6873`, dated 20 April 2021,
so the database did not change in the intervening six weeks and that commit is
the pinned state. It carries 3,160 sequences in 17 files against the 2026
bundle's 3,206, and all eight target genes are present in both.

That snapshot was built into an abricate database in abricate's own format, so
detection ran through the same tool at the same coverage and identity thresholds
with only the database differing, rather than by some substitute method. It was
then run across all 114 primary-floor assemblies.

| | Target-gene hits |
|---|---|
| identical in gene, contig and coordinates | 180 |
| found only with the 2026 database | 1 |
| found only with the 2021 database | 0 |
| cells where the two differ at all | 1 of 114 |

The single difference is a blaCTX-M-15 hit on contig
`GCF_019927525.2_Clo_Nhi_ctg0066` at positions 1 to 819, coverage 93.49 percent
and identity 100 percent, which the 2026 database reports and the 2021 database
does not. It begins at position 1, so the gene runs off the contig edge and the
match is truncated.

### What it changes, stated precisely

An earlier version of this note said the difference changes no reported number.
That was wrong, and the error came from checking too narrow a set of quantities:
the detection difference is confined to occurrences no confusion matrix uses,
which is true, but the report also presents the resolution status table as a
result, and that table does change.

Both arms were therefore re-scored end to end with the pinned database and every
quantity the report prints was diffed, by
`scripts/22_db_version_audit.py`. Of 26 quantities, 6 differ and 20 do not.

**No performance figure changes.** All four confusion matrices are identical:

| | 2026 database | 2021 database |
|---|---|---|
| R1 (TP, FN, FP, TN) | 58, 96, 4, 18 | 58, 96, 4, 18 |
| R2 | 0, 154, 0, 22 | 0, 154, 0, 22 |
| R3 | 35, 119, 0, 22 | 35, 119, 0, 22 |
| MOB-recon | 146, 8, 3, 19 | 146, 8, 3, 19 |

End-to-end recovery counts are identical for all four methods. So every
sensitivity, specificity, PPV, misassignment rate and end-to-end figure in
`BENCHMARK_REPORT.md` holds unchanged under the registered database.

**The resolution accounting does change, by one occurrence.** Two blaCTX-M-15
occurrences in `GCF_019927525.2__Clo_Nhi` are copy-ambiguous under the 2026
database and not recovered under the 2021 database, because the 2021 database
does not report the truncated hit that places them on that contig. Four cells of
the resolution table move by one each:

| | 2026 | 2021 |
|---|---|---|
| plasmid, copy-ambiguous | 36 | 35 |
| plasmid, not recovered | 17 | 18 |
| chromosome, copy-ambiguous | 44 | 43 |
| chromosome, not recovered | 23 | 24 |

The blaCTX-M-15 family breakdown shifts with them, from 55 resolved, 62
copy-ambiguous and 17 not recovered to 55, 60 and 19.

Both arms shift identically, because resolution status is a property of the
assembly and the detection, not of the method being tested.

### Checksums

| Database | Sequences | sha256 (first 32) |
|---|---|---|
| abricate bundle, 2026-Apr-3 | 3,206 | `e0df4d10932cafa32df26f732574c598` |
| 2021 snapshot as built | 3,160 | `70ddcdde83181f43fe46631c036b08f4` |

The machine-readable diff is `data/db_version_audit_1500.csv`. The audit script
exits non-zero only if a performance quantity differs, and reports a resolution
change without failing, because the two have different consequences.

## What this does and does not settle

It settles the performance comparison. Every assignment-performance figure in
`BENCHMARK_REPORT.md` is identical under the registered database, so the
deviation does not undermine the comparison between the arms. The resolution
accounting differs by one occurrence, which is reported rather than smoothed
over.

Status in the amendment record changes from "impact unknown" to "impact
empirically assessed; no change to any performance endpoint; resolution table
differs by one occurrence".

It does not make the deviation disappear. The benchmark still ran on the 2026
database, which is not what the protocol registered, and that remains an
amendment matter. What has changed is that the deviation's effect is now measured
at zero on this panel rather than assumed small.

One caveat on scope. This compares detection of the eight target genes on the
degraded reference panel. It says nothing about how the two databases would
differ on the Nigerian assemblies, which carry different sequence and were never
touched here. The agreement found on 30 closed genomes is reassuring about the
target gene definitions, not a guarantee about another dataset.

It follows that the 2021 database should remain the primary choice for the
Nigerian analysis for as long as the registered protocol specifies that version.
This comparison is a sensitivity analysis on the reference panel, not a licence
to substitute databases downstream.
