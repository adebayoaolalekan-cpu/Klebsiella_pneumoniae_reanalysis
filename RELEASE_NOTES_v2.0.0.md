The complete analysis at the point of submission to *Microbial Genomics*, covering both sealed phases and the revision requested at peer review.

### Added since `benchmark-frozen`

- **Arm C.** geNomad as a second reference-based classifier, run on the Nigerian collection and on 26 of 27 cells of the degraded panel. Both classifiers beat the proximity rules decisively, the two are indistinguishable on the benchmark by exact McNemar, yet they diverge more than twofold on real deposits.
- **Reference-database circularity.** Representation of all 127 panel plasmid replicons in the MOB-suite reference database, with sensitivity stratified by reference support. Sensitivity is lowest in the best-represented stratum, which is the opposite of what memorisation predicts.
- **Clustered intervals.** Genome-clustered bootstrap confidence intervals over 10,000 resamples, and an exact McNemar treatment of every paired comparison.
- **Multiplicity.** Holm adjustment across the three primary tests, under which none survives, together with risk differences at genome and sequence-type level.
- **Model against selection.** A real-pipeline co-location test separating the effect of the model from that of panel selection.
- **Corrections.** Table 1 denominators, and the panel described as 17 named countries with one genome's country unrecorded.

### Provenance

The calibration phase remains inspectable at the tag `benchmark-frozen`, independently of later work. Every departure from the registered plan is listed in `data/DEVIATIONS.md`, including the two that went against the paper: the Holm adjustment that no p-value survives, and the geNomad result that forced a Discussion generalisation to be withdrawn.

This release is archived as **software**. The registered analysis plan is archived separately at [10.5281/zenodo.24982649](https://doi.org/10.5281/zenodo.24982649), amended at [10.5281/zenodo.25002915](https://doi.org/10.5281/zenodo.25002915).
