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

**It changes no reported number.** Both blaCTX-M-15 occurrences in that cell are
scored copy-ambiguous, under both arms, because the contig stands for more than
one place in the closed genome. Copy-ambiguous occurrences are excluded from
every confusion matrix in both arms, so the disagreement cannot reach a
sensitivity, specificity or misassignment figure.
`scripts/21_resfinder_version_compare.py` checks this by consequence rather than
by counting differences, and exits non-zero only when a disagreement touches an
occurrence that a reported figure depends on.

## What this does and does not settle

It settles the benchmark. The rule calibration reported in
`BENCHMARK_REPORT.md` would be identical under the registered database, so the
deviation does not undermine the comparison between the arms.

It does not make the deviation disappear. The benchmark still ran on the 2026
database, which is not what the protocol registered, and that remains an
amendment matter. What has changed is that the deviation's effect is now measured
at zero on this panel rather than assumed small.

One caveat on scope. This compares detection of the eight target genes on the
degraded reference panel. It says nothing about how the two databases would
differ on the Nigerian assemblies, which carry different sequence and were never
touched here. The agreement found on 30 closed genomes is reassuring about the
target gene definitions, not a guarantee about another dataset.
