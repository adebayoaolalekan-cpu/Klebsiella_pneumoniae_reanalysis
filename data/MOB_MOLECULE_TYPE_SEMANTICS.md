# What MOB-recon's molecule_type actually asserts

Arm B is MOB-recon's per-contig `molecule_type`. Reading the Nigerian results
made it necessary to establish what the two values of that field mean, because
the comparison with Arm A depends on it.

Across every contig report in both datasets:

| | Contigs | Carrying a plasmid cluster | Carrying a replicon | Carrying a relaxase |
|---|---|---|---|---|
| Medugu drafts, `chromosome` | 3,239 | 0 (0.0%) | 7 | 1 |
| Medugu drafts, `plasmid` | 538 | 538 (100.0%) | 75 | 22 |
| Simulated panel at 1500 bp, `chromosome` | 24,347 | 0 (0.0%) | 68 | 22 |
| Simulated panel at 1500 bp, `plasmid` | 2,614 | 2,614 (100.0%) | 531 | 289 |

`molecule_type == "plasmid"` is exactly `primary_cluster_id != "-"`, in both
datasets, without exception. `molecule_type == "chromosome"` is exactly the
absence of a cluster assignment.

**So the two values are not symmetric.** A plasmid call is positive evidence: the
contig was placed in a plasmid cluster. A chromosome call is a residual: the
contig was placed nowhere. It is not a positive identification of chromosomal
origin, and MOB-recon does not align the contig to a chromosome to produce it.

Two consequences.

**For the Nigerian comparison.** Both arms can decline, and the earlier framing
in `scripts/15_arm_b_score.py`, that Arm A can decline while Arm B "commits
either way", is wrong as a description of the mechanism. Arm A declines when it
reaches no marker. Arm B declines by writing `chromosome`. The asymmetry that is
real is in the reporting: Arm A's decline reads as a decline, and Arm B's reads
as a chromosomal claim.

**For the benchmark, as interpretation and not as a number.** MOB-recon's
specificity of 0.864 counted 19 true negatives, occurrences where a truly
chromosomal gene was labelled `chromosome`. Those are cases where MOB-recon
declined to place the contig and the decline happened to be right. The figure is
correct as computed and is not changed here. What it measures is how often a
failure to place a gene coincides with the gene being chromosomal, which is a
weaker thing than positively locating it on a chromosome, and a report of the
benchmark should say so.

A further wrinkle worth recording: 7 Medugu contigs and 68 simulated contigs
labelled `chromosome` carry a plasmid replicon anyway. MOB-recon found a replicon
on them and still could not cluster them, so by its own output a replicon-bearing
contig can end up labelled chromosome. Arm A would have called those plasmid on
R1 had a resistance gene been present on them.

No rule, setting, parameter, seed or reported quantity is changed by this
document. It records what a field means.
