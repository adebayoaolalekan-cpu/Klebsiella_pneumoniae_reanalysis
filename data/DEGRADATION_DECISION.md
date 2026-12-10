# Repeat floor: 1500 bp primary, 500 bp sensitivity

## The decision

The primary analysis uses a 1500 bp repeat floor. The 500 bp floor the model was
built with is retained as a sensitivity arm rather than discarded. The six cells
that remain unreachable at 1500 bp are left unreachable: the N50 tolerance stays
at the plus or minus 10 percent fixed before the panel ran, and no genome is
dropped from the panel to balance the design.

This was the user's decision, taken on the evidence in
`DEGRADATION_REACHABILITY.md` and recorded here before either arm was run.

## Why the floor moved

Two measurements that have nothing to do with each other agree on 1500 bp. It
matches the repeat collapse measured from four real SKESA assemblies within 8
percent at any identity from 95 to 99, where 500 bp runs 38.5 percent high. And
it takes the registered four-profile design from 91 reachable cells to 114, where
500 bp leaves the high-N50 profile at 17 and 14 genomes of 30.

Moving it changes no gene's scoring. All 78 target gene occurrences were
relocated at both floors, following the alternative origins that a collapsed
repeat's representative contig carries: none is lost at either setting, and one
of 78 changes status, gaining its own contig rather than losing one.

## Why 500 bp is kept rather than discarded

The floor is a calibration choice, not something the protocol fixed, so the
honest treatment is to report what the choice does rather than to present one
setting as the answer. Keeping 500 bp makes the choice visible in the results.

## How the sensitivity arm must be read

The two floors are not equally comparable across the design, and the results have
to say so rather than carry a single headline number.

The low-N50 cells are 30 of 30 genomes at both floors, so there the two arms run
over the same 30 genomes and the difference is the floor alone. That is the clean
comparison.

The high-N50 cells are 27 and 27 of 30 at 1500 bp but only 17 and 14 of 30 at 500
bp, and the genomes that survive at 500 bp are the lowest-repeat genomes in the
panel. So at that profile the sensitivity arm is a low-repeat subpanel, and any
difference between floors there is partly composition rather than the floor. It
will be reported as such.

## What was produced

| Floor | Cells of 120 | Contigs with a true origin | Contigs carrying alternative origins |
|---|---|---|---|
| 1500 bp, primary | 114 | 26,961 | 1,931 |
| 500 bp, sensitivity | 91 | 21,337 | 2,079 |

Seed 42 throughout. More contigs carry alternative origins at the lower floor
despite its having 23 fewer assemblies, which is the over-collapse showing up
directly in the manifest.

N50 error across the cells that were reached, primary floor: Clo_Nlo -6.3% to
+8.1%, Clo_Nhi -7.0% to +9.6%, Chi_Nlo -5.1% to +5.1%, Chi_Nhi -7.2% to +8.0%.
Every reached cell is inside tolerance by construction, since the script refuses
to write one that is not.
