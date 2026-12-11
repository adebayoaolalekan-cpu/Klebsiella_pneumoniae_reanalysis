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

## What would close it

Adding `bitbucket.org` to the network allowlist. The repository is version
controlled, so the state as of 30 May 2021 can be checked out exactly, the
target-gene detections re-run on the degraded panel against it, and the two
detection sets compared. That comparison is the thing to do before this workflow
is applied to the Nigerian genomes, and until it is done the deviation stands
open rather than merely documented.
