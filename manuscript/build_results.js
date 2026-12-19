const {Document, Packer, Paragraph, TextRun, AlignmentType, Table, TableRow, TableCell,
       WidthType, ImageRun, ShadingType, BorderStyle} = require('docx');
const fs = require('fs');
const FONT = "Times New Roman";
const runs = (t, o = {}) => t.split(/(\{i\}.*?\{\/i\})/g).filter(x => x.length)
  .map(x => x.startsWith("{i}")
    ? new TextRun(Object.assign({text: x.slice(3,-4), font: FONT, size: 24, italics: true}, o))
    : new TextRun(Object.assign({text: x, font: FONT, size: 24}, o)));
const P  = (t, ind) => new Paragraph({children: runs(t), spacing:{line:480,before:0,after:0},
  alignment: AlignmentType.JUSTIFIED, indent: ind ? {firstLine:720} : undefined});
const H1 = (t) => new Paragraph({children: runs(t,{bold:true}), spacing:{line:480,before:240,after:120}});
const H2 = (t) => new Paragraph({children: runs(t,{italics:true}), spacing:{line:480,before:240,after:60}});
const CAP = (t) => new Paragraph({children: runs(t,{size:22}), spacing:{line:240,before:60,after:180}});

// tables: column widths must sum to the table width, and every cell needs its own
const cell = (t, w, bold) => new TableCell({
  width: {size: w, type: WidthType.DXA},
  margins: {top: 60, bottom: 60, left: 100, right: 100},
  children: [new Paragraph({children: runs(t, bold ? {bold:true, size:22} : {size:22}),
    spacing:{line:240,before:0,after:0}})]
});
const table = (rows, widths) => new Table({
  columnWidths: widths,
  width: {size: widths.reduce((a,b)=>a+b,0), type: WidthType.DXA},
  rows: rows.map((r, i) => new TableRow({
    tableHeader: i === 0,
    children: r.map((c, j) => cell(c, widths[j], i === 0))
  }))
});

const W7 = [1500,620,620,620,620,2690,2690];
const W4 = [2360,2000,2500,2500];
const W5 = [3160,1700,1000,1500,2000];
const W3 = [5360,2000,2000];
const W6 = [2600,620,620,620,620,4280];

const children = [H1("RESULTS")];
const add = (x) => children.push(x);

add(H2("Proximity rules are capped before assembly is considered"));
add(P("The rules were first applied to the closed panel itself, where no assembly error of any kind exists, to establish what they could reach in principle. Distances were measured around the circular replicon. Across all 53 plasmid-borne occurrences of {i}bla{/i}CTX-M-15 or a carbapenemase in the panel, the nearest replicon marker lay a median of 18,263 bp away, first quartile 6,686 bp, minimum 1,603 bp (Fig. 1). R2, which requires a marker within 1 kb, reached none of the 53. R3, at 10 kb, reached 14, or 26 per cent; a 20 kb window would reach 27 and 50 kb would reach 40. Replicon markers and resistance cassettes occupy different regions of a plasmid, and the registered 1 kb window does not span the gap on any plasmid in a panel of 30 diverse genomes. This is a ceiling rather than a performance estimate: on draft assemblies the rules can only do worse, because a gene and a marker separated by 10 kb must additionally land on one contig.", false));
add(new Paragraph({children:[new ImageRun({type:"png", data: fs.readFileSync(require("path").join(__dirname, "proximity_ceiling.png")),
  transformation:{width: 420, height: 324}})], spacing:{before:180, after:0},
  alignment: AlignmentType.CENTER}));
add(CAP("Fig. 1. Distance from each plasmid-borne target gene to the nearest replicon marker on its own closed replicon, across all 53 plasmid-borne target gene occurrences in the 30-genome panel. Dashed lines mark the R2 and R3 windows. The curve stops at 96 per cent, which is 51 of the 53 occurrences, because the remaining two lie on plasmids that carry no replicon marker anywhere, so no window of any width can reach them. Quartiles quoted in the text are over all 53."));

add(H2("Calibration against degraded closed genomes"));
add(P("Both arms were then applied to the degraded panel. At the primary repeat floor, 114 of the 120 genome-by-profile cells were reachable and both arms completed all of them, giving 296 scored occurrences.", true));
add(table([
 ["Method","TP","FN","FP","TN","Sensitivity (descriptive 95% CI)","Specificity (not interpretable, see legend)"],
 ["R1","58","96","4","18","0.377 (0.30 to 0.46)","0.818 (0.61 to 0.93)"],
 ["R2","0","154","0","22","0.000 (0.00 to 0.02)","1.000 (0.85 to 1.00)"],
 ["R3","35","119","0","22","0.227 (0.17 to 0.30)","1.000 (0.85 to 1.00)"],
 ["MOB-recon","146","8","3","19","0.948 (0.90 to 0.97)","0.864 (0.67 to 0.95)"]], W7));
add(CAP("Table 1. Performance of both arms at the 1,500 bp repeat floor, over the 176 occurrences whose replicon of origin was resolved in the degraded assembly (154 plasmid-borne and 22 chromosomal) out of 296 scored across 114 degraded cells; Table 2 accounts for the remaining 120 as copy-ambiguous or not recovered. Each true occurrence is scored under up to four target profiles, so the Wilson intervals below treat repeated scorings of one occurrence as independent observations and are descriptive only; the genome-clustered intervals given in the text are the inferential ones. Specificity rests on 22 chromosomal occurrences drawn from genomes that also contribute plasmid-borne occurrences, resolved at 24.7 per cent against 74.4 per cent for plasmid-borne occurrences, and is not interpretable as a comparison between arms."));
add(P("Because each true occurrence is scored under up to four target profiles, the intervals in Table 1 are not inferential. Resampling the 30 panel genomes with replacement 10,000 times gives clustered sensitivity intervals of 0.252 to 0.508 for R1, 0.113 to 0.342 for R3 and 0.895 to 0.993 for MOB-recon, 1.4 to 1.8 times wider than the occurrence-level intervals, so the rank order of the arms is unchanged while the precision of any single figure is lower than Table 1 suggests. R2 assigned no occurrence in any genome, so its clustered interval is degenerate at zero and the rule-of-three bound of 0.019 on 154 resolved plasmid-borne occurrences is more informative."));add(P("R2 assigned nothing, as the ceiling analysis predicted. R1 and R3 recovered between a fifth and two fifths of plasmid-borne occurrences, while MOB-recon recovered almost all of them. The perfect specificity of R2 and R3 is an artefact of their silence rather than a merit, since a rule that makes no positive call cannot make a false one.", true));

add(H2("The panel is well represented in the reference database, and sensitivity does not track that"));
add(P("Because MOB-recon matches contigs against deposited plasmids, a panel whose own plasmids sit in that database would flatter it. Of the 127 plasmid replicons in the panel, 7 are present in the installed reference set under their own accession and 68 more under a different accession at 95 per cent query coverage and 99 per cent identity or better, so 72 of 127 are in the database by one route or the other and none is novel. Sensitivity does not follow that representation. Grouping the 154 resolved plasmid-borne occurrences by how well their plasmid is represented, MOB-recon's lowest sensitivity, 0.906, falls in the best-represented stratum, which holds 85 of the occurrences and all 8 of its failures, while it recovered every occurrence in the two weakest strata. Its advantage over R1 is largest where representation is weakest, +0.812 against +0.412, the opposite of what reliance on a memorised reference would produce, and R1 itself declines from 0.494 to 0.188 as representation weakens. Per-plasmid figures are in Table S5. No stratum here is unrepresented, so these data do not speak to a plasmid absent from the database altogether.", true));

add(H2("Fragmentation decides what can be localised at all"));
add(P("Before either method is asked anything, degradation determines which occurrences remain localisable, and it does so unevenly between replicon classes.", true));
add(table([
 ["True location","Resolved","Copy-ambiguous","Not recovered"],
 ["Plasmid","154","36","17"],
 ["Chromosome","22","44","23"]], W4));
add(CAP("Table 2. Resolution status of the 296 occurrences by true location. Copy-ambiguous and not-recovered occurrences are excluded from Table 1 rather than forced into a call."));
add(P("So 74.4 per cent of plasmid-borne occurrences stayed resolvable against 24.7 per cent of chromosomal ones, because chromosomal copies of these genes sit inside collapsing insertion-sequence repeat families far more often. Every specificity figure in Table 1 is therefore conditional on a small and unrepresentative set of chromosomal occurrences. Reported as end-to-end recovery over the 207 plasmid-borne occurrence-instances rather than conditionally on resolution, R1 recovered 28.0 per cent, R3 16.9 per cent, R2 none and MOB-recon 70.5 per cent.", true));

add(H2("The paired comparison"));
add(P("Because both arms judged the same occurrences, the comparison is paired. On the 154 resolved plasmid-borne occurrences, MOB-recon alone was correct in 94 discordant pairs against 6 for R1 (exact McNemar p = 2.01e-21), 146 against 0 for R2 (p = 2.24e-44) and 117 against 6 for R3 (p = 8.42e-28). On the 22 resolved chromosomal occurrences no difference reached significance. Treating the genome as the sampling unit, which is the unit actually drawn, the sensitivity advantage over R1 was +0.571 with a genome-clustered interval of +0.414 to +0.720 across 26 genomes, and the genome-level permutation p fell below the resolution floor of the test. The specificity comparison did not survive clustering, because only 7 of the 30 genomes contribute a resolved chromosomal occurrence to both arms.", true));

add(H2("Co-location in real drafts differs from the model"));
add(P("The calibration above assumes the degraded panel resembles real drafts in the respect that governs Arm A, namely whether a gene and a replicon marker land together. Measuring that directly shows it does not.", true));
add(table([
 ["Cohort","Gene contigs","Both","Rate","Genomes with any"],
 ["Nigerian {i}K. pneumoniae{/i}, 16","163","0","0.00%","0 of 16"],
 ["Same deposit, other species, 36","281","8","2.85%","8 of 36"],
 ["Other deposits, {i}K. pneumoniae{/i}, 40","304","12","3.95%","11 of 40"],
 ["Degraded panel, 114 cells","1,024","152","14.84%","not applicable"]], W5));
add(CAP("Table 3. Share of contigs carrying an acquired resistance gene that also carry a plasmid replicon marker, measured identically in every cohort."));
add(P("Real short-read drafts preserve the required adjacency for about 3 to 4 per cent of resistance-gene-bearing contigs, against 14.84 per cent in the degraded panel. The model reproduced the contig length distribution it was fitted to and did not reproduce a property nobody fitted, namely where a break falls relative to a gene and its replicon. The benchmark was therefore more favourable to the proximity rules than real assemblies are, by between 3.8 and 5.2 times, and its Arm A figures are an upper bound rather than an estimate. Contiguity does not explain the difference: within the 40-deposit cohort, assemblies below the cohort median N50 co-located at 4.73 per cent and those above it at 2.96 per cent, which is the wrong direction for a fragmentation account.", true));

add(H2("Neither arm is silent in the Nigerian collection for the same reason"));
add(P("Applied to the 16 Nigerian {i}K. pneumoniae{/i} assemblies, the two arms diverged completely. Twenty-three target gene occurrences were called, comprising 15 {i}bla{/i}CTX-M-15, four {i}bla{/i}NDM-1, three {i}bla{/i}OXA-48 and one {i}bla{/i}NDM-5, identically under both database versions.", true));
add(table([
 ["Outcome","Arm A (R1, R2, R3)","MOB-recon"],
 ["Plasmid-cluster assignment","0 of 23","22 of 23"],
 ["Positive chromosomal localisation","0","0"],
 ["No confident localisation","23 of 23","1 of 23"]], W3));
add(CAP("Table 4. Final classification of the 23 Nigerian target gene occurrences. The middle row is zero for both arms and is shown rather than omitted, because neither arm produces a positive chromosomal finding."));
add(P("Each of R1, R2 and R3 assigned nothing. The zero is not an identifier mismatch, since every sequence name in both database outputs is a real sequence in the corresponding assembly, and markers were abundant at 70 hits on 67 contigs. Nor is it a detection threshold artefact, although relaxing replicon detection to 40 per cent coverage and 70 per cent identity does move it: two of 163 gene-bearing contigs then gain a marker, one carrying a target gene, on a hit of 72.10 per cent identity lying 8,564 bp away. Nor is it fragmentation, since these assemblies are more contiguous than the degraded panel at a median N50 of 269,393 against 159,822 bp. The pooled figure for the degraded panel lies between its two N50 targets because it mixes four profiles built around two of them, each tracking its own target closely, so it reflects the mixture rather than a shortfall. Taking the genome as the sampling unit, the mean per-genome difference in the proportion of occurrences assigned was +0.9688, with all 16 genomes favouring MOB-recon and an exact permutation p of 3.05e-05, which is the smallest two-sided value 16 genomes can yield. The proportion of occurrences assigned was 0.957 with a genome-clustered interval of 0.864 to 1.000, which describes assignment propensity and is not an accuracy.", true));
add(P("Against the comparison cohorts the Nigerian collection sits at the low end of an already low distribution rather than far below a high baseline. The empirical rates predict 4.6 and 6.4 co-locating contigs for 163, against none observed, and the Fisher tests give p = 0.0475 against the deposit's other species and p = 0.0235 against the 40 unrelated deposits. Those 16 genomes comprise only 10 sequence types, with four of the five repeated types carrying identical target gene profiles, so the comparison was repeated with the sequence type as the unit and gives 0 of 10 against 11 of 33, p = 0.0432, the unit being the sequence type: the 16 Nigerian genomes collapse to 10 and the 40 comparison deposits to 33, and a type counts as positive when any of its genomes carries a co-locating contig. All three p-values are unadjusted and marginal, and none survives a Holm adjustment across the three (adjusted 0.0705, 0.0864 and 0.0864), so the case does not rest on significance. The effect sizes are more informative: the difference in the proportion carrying a co-locating contig is -27.5 percentage points by genome (95% CI -42.8 to -5.0) and -33.3 by sequence type (95% CI -50.4 to -2.4), both excluding zero. The deposit's own assembly pipeline is not the explanation, since its other 36 assemblies co-locate at the usual rate.", true));

add(H2("What the assignments rest on"));
add(P("The 22 assignments were then characterised rather than accepted. Every assigned contig aligns to deposited plasmids at 99.94 to 100 per cent identity with 81 to 100 per cent query coverage, so none is a novel sequence lacking database representation. Their sequence does not select the cluster assigned: each matches 150 to 4,864 deposited plasmids, median 2,275, spanning 17 to 580 primary clusters, with a median of 0.6 per cent of matches in the assigned cluster and the best local alignment inside it for 5 of the 22. None of the 22 gene-bearing contigs carries a replicon or relaxase of its own, which confirms the Arm A result independently through a second marker database. The Mash nearest neighbour and distance are identical for every contig within a bin, in all 49 bins holding two or more contigs, so the reference evidence belongs to the bin and the gene-bearing contig inherits it. Graded on bin marker evidence, bin length against the cluster's reference median, Mash distance from the 0.05 threshold and whether the bin exceeds the gene contig alone, 16 of the 22 assignments are stronger and 6 weaker, all six weaker being {i}bla{/i}CTX-M-15 and two resting on the gene-bearing contig alone.", true));

add(H2("A second classifier agrees on the benchmark and diverges on the deposits"));
add(P("geNomad was applied to the degraded panel and to the Nigerian assemblies. Over the 43 occurrences resolved in the 26 completed panel cells, 37 plasmid-borne and 6 chromosomal, both reference-based classifiers recovered far more than any proximity rule.", true));
add(table([
 ["Method","TP","FN","FP","TN","Sensitivity (95% CI)"],
 ["R1, same record","12","25","1","5","0.324 (0.196 to 0.485)"],
 ["R2, within 1 kb","0","37","0","6","0.000 (0.000 to 0.094)"],
 ["R3, within 10 kb","7","30","0","6","0.189 (0.095 to 0.342)"],
 ["geNomad","31","6","3","3","0.838 (0.689 to 0.923)"],
 ["MOB-recon","36","1","0","6","0.973 (0.862 to 0.995)"],
], W6));
add(CAP("Table 5. Both arms and geNomad on the degraded panel at the Clo_Nhi profile, over the 43 occurrences resolved in 26 of 27 cells. geNomad makes a per-contig plasmid call, so its row is not comparable with the plasmid-cluster endpoint used in Table 1. Specificity rests on 6 chromosomal occurrences and is not interpretable."));
add(P("Exact McNemar on the 37 plasmid-borne occurrences, which every method scored, separates the classifiers from the rules but not from each other: MOB-recon against R1, 24 discordant occurrences to none, p < 0.0001; geNomad against R1, 19 to none, p < 0.0001; MOB-recon against geNomad, 6 to 1, p = 0.125, the two agreeing on 30 of 37. On the Nigerian collection the same two tools diverged. geNomad called 10 of the 23 target occurrences plasmid-derived against MOB-recon's 22, the two agreeing on 9, and called 62 of the 163 gene-bearing contigs plasmid."));

if (require.main !== module) { module.exports = children; } else {
const doc = new Document({
  styles: {default: {document: {run: {font: FONT, size: 24}}}},
  sections: [{properties:{page:{size:{width:12240,height:15840}, margin:{top:1440,right:1440,bottom:1440,left:1440}}}, children}]
});
Packer.toBuffer(doc).then(b => {fs.writeFileSync(require("path").join(__dirname, "Results_plasmid_localisation.docx"), b); console.log("written", b.length);});
}
