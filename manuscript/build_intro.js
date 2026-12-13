const {Document, Packer, Paragraph, TextRun, AlignmentType, HeadingLevel} = require('docx');
const fs = require('fs');

const FONT = "Times New Roman";
// {i}...{/i} marks text to italicise, which is how species and gene names
// are set in this journal. Splitting on the marker keeps one run per span.
const runs = (text, opts = {}) => text.split(/(\{i\}.*?\{\/i\})/g)
  .filter(x => x.length)
  .map(x => x.startsWith("{i}")
    ? new TextRun(Object.assign({text: x.slice(3, -4), font: FONT, size: 24, italics: true}, opts))
    : new TextRun(Object.assign({text: x, font: FONT, size: 24}, opts)));
const B = (text) => new Paragraph({
  children: runs(text),
  spacing: {line: 480, before: 0, after: 0},
  alignment: AlignmentType.JUSTIFIED,
  indent: {firstLine: 720}
});
const B0 = (text) => new Paragraph({
  children: runs(text),
  spacing: {line: 480, before: 0, after: 0},
  alignment: AlignmentType.JUSTIFIED
});
const H = (text) => new Paragraph({
  children: [new TextRun({text, font: FONT, size: 24, bold: true})],
  spacing: {line: 480, before: 240, after: 120}
});
const TITLE = (text) => new Paragraph({
  children: runs(text, {size: 28, bold: true}),
  spacing: {line: 480, after: 240}
});
const REF = (text) => new Paragraph({
  children: runs(text),
  spacing: {line: 480, before: 0, after: 0},
  indent: {left: 720, hanging: 720}
});

const paras = [
"Whether an acquired resistance gene lies on a plasmid or in the chromosome decides how far that resistance can travel between lineages and between patients, and for most bacterial genomes now held in public archives that question is settled by inference rather than by observation. The inference is usually drawn from adjacency. A resistance gene and a plasmid replicon marker are found close to one another in an assembly, and the gene is reported as plasmid-borne. Short-read sequencing supplies the assemblies on which this reasoning is performed, and short-read assemblies break at repeats. The sequences that carry acquired resistance genes are themselves repeat-rich, so the adjacency on which the inference depends is precisely what the assembly is least likely to preserve. The reasoning can therefore fail before any rule is applied to it, and it fails quietly, because an assembly that has separated a gene from its replicon looks no different from one whose gene was never on a plasmid at all.",

"The stakes are clearest in the {i}Enterobacterales{/i}, which carry much of the global burden of bacterial antimicrobial resistance [1], and in {i}Klebsiella pneumoniae{/i}, which the World Health Organization has identified among the pathogens for which new treatments are most urgently needed [2]. Its importance rests only partly on the resistance it carries itself, because {i}K. pneumoniae{/i} also acts as a reservoir and vehicle for determinants that pass into other {i}Enterobacterales{/i} [3]. The genes of greatest clinical concern, the extended-spectrum beta-lactamases and the carbapenemases, are typically carried on conjugative plasmids belonging to a small number of incompatibility groups [4, 5]. Clonal expansion and plasmid dissemination leave the same signature in a collection of genomes, which is a resistance gene present in many isolates, yet they call for different responses, the first directed at transmission within a ward and the second at the mobile element and its host range [6, 7]. Telling them apart requires knowing where the gene sits.",

"Two families of method are used to place a resistance gene within a draft assembly. The first works from markers. Plasmid replicons are detected against reference databases of replication initiator sequences [8], acquired resistance determinants against databases of resistance genes [9], and a gene is then assigned to a plasmid when a replicon marker is found near it, which in practice means on the same sequence record or within some distance along it [10]. The second works from whole sequences rather than from local features. Tools such as MOB-recon group the contigs of a draft assembly by similarity to a reference set of complete plasmids, clustered at a permissive genetic distance, and report each contig as plasmid-derived or not, without requiring any marker to lie beside the gene [11]. The two approaches therefore answer one question from different information, the first from local gene order within the assembly and the second from resemblance to plasmids that have already been closed and deposited.",

"The marker approach is the more transparent of the two and also the more fragile. Reconstructing plasmids from short-read data alone is unreliable, because plasmids share repeated sequence with one another and with the chromosome, and assemblers cannot resolve those repeats [12, 13]. The consequence for localisation is specific rather than general. A contig ends where the assembler could not continue, and acquired resistance genes commonly sit within insertion sequences, transposons and integrons, which are among the structures that most often end a contig. Where the break falls between the gene and the plasmid replication region, the marker lies on another contig and no proximity rule, however it is parameterised, can reach it. Published studies seldom state the linkage rule they applied, which makes this mode of failure harder to recognise in the literature than it is in the data.",

"How such methods are validated matters as much as how they work. Validation requires material in which the true location of every gene is known, which in practice means closed genomes, or draft assemblies derived from closed genomes either by fragmenting them directly or by simulating reads and reassembling them [14, 15]. The difficulty is that a simulated draft reproduces whatever its generating model was built to reproduce. A model fitted to contig length distributions will match contig length distributions, and nothing in that fit guarantees that it also reproduces where a break falls relative to a resistance gene and its replicon, which is the single property governing whether a marker-based rule can fire at all. The same difficulty has been documented for variant calling in the {i}Mycobacterium tuberculosis{/i} complex, where in silico genomes carrying only short variants returned near-perfect recall for pipelines that recovered about 90 per cent of variants once realistic structural variation was introduced [16]. Performance measured on simulated drafts is therefore an upper bound on performance in real collections, and the size of the gap between them is not known in advance.",

"Altogether, plasmid localisation in short-read drafts rests on an inference whose central requirement has never been measured, and on methods whose reported performance derives from material that need not represent the assemblies to which they are applied. Three things are absent from the literature. No study has calibrated marker-based proximity rules against closed-genome truth and then asked whether that calibration transfers to real deposits, the rate at which real short-read assemblies preserve gene-to-replicon adjacency has not been reported, and where a reference-based classifier does assign a gene, the evidence underlying that assignment has not been characterised for collections from regions whose plasmids are thinly represented in reference databases. The gap is not hypothetical. Medugu and colleagues sequenced beta-lactam-resistant multidrug-resistant {i}Enterobacterales{/i} from six hospitals in northern Nigeria and reported that no beta-lactamase gene mapped to a plasmid, although plasmids were detected in the same isolates, and they observed that this contrasted with studies elsewhere in which {i}bla{/i}CTX-M-15 was predominantly plasmid-borne [17]. No rule linking a gene to a plasmid is stated in that report, and carbapenemases found outside mobile elements are treated there as a possible indication of stable chromosomal carriage. Whether such a result describes the isolates or the method applied to them cannot be decided from the report itself, and the distinction governs what a surveillance programme would reasonably do next.",

"This study holds that marker-based plasmid localisation in short-read draft assemblies fails not because the rules are applied carelessly but because the genomic adjacency those rules require is usually absent from the assembly, with the consequence that a negative localisation result carries no information about where a gene actually lies. We address this proposition in four parts. We first ask what proximity rules can achieve where the truth is known, calibrating three publication-compatible rules and a reference-based classifier against 30 closed {i}K. pneumoniae{/i} genomes degraded to draft contiguity, with every target gene occurrence scored against its true replicon. We then ask whether that calibration describes real material, by measuring how often a resistance gene and a plasmid replicon marker share a contig in real short-read drafts and comparing this with the rate the degradation model produces. We next ask what the two approaches do when applied to a clinical collection, reanalysing the {i}K. pneumoniae{/i} genomes of the Nigerian deposit described above under a protocol registered before any outcome was inspected. We finally ask what a reference-based assignment rests upon, characterising the reference support behind each assignment rather than accepting the output of the classifier as an observation. The study contributes a measured calibration of proximity-based plasmid localisation together with direct evidence that this calibration does not transfer to real short-read assemblies. Its specific addition to methodological knowledge is the finding that the gene-to-replicon adjacency these rules require is absent from roughly 96 to 97 per cent of resistance-gene-bearing contigs in real short-read drafts, which renders a negative proximity-based localisation result uninformative and requires that any plasmid-localisation claim drawn from a draft genome be qualified by the demonstrated capacity of that assembly to support it."
];

const refs = [
"1. Antimicrobial Resistance Collaborators. Global burden of bacterial antimicrobial resistance in 2019: a systematic analysis. Lancet 2022;399:629-655. doi:10.1016/S0140-6736(21)02724-0",
"2. Tacconelli E, Carrara E, Savoldi A, Harbarth S, Mendelson M, et al. Discovery, research, and development of new antibiotics: the WHO priority list of antibiotic-resistant bacteria and tuberculosis. Lancet Infect Dis 2018;18:318-327. doi:10.1016/S1473-3099(17)30753-3",
"3. Wyres KL, Holt KE. Klebsiella pneumoniae as a key trafficker of drug resistance genes from environmental to clinically important bacteria. Curr Opin Microbiol 2018;45:131-139. doi:10.1016/j.mib.2018.04.004",
"4. Rozwandowicz M, Brouwer MSM, Fischer J, Wagenaar JA, Gonzalez-Zorn B, et al. Plasmids carrying antimicrobial resistance genes in Enterobacteriaceae. J Antimicrob Chemother 2018;73:1121-1137. doi:10.1093/jac/dkx488",
"5. Carattoli A. Resistance plasmid families in Enterobacteriaceae. Antimicrob Agents Chemother 2009;53:2227-2238. doi:10.1128/AAC.01707-08",
"6. Wyres KL, Lam MMC, Holt KE. Population genomics of Klebsiella pneumoniae. Nat Rev Microbiol 2020;18:344-359. doi:10.1038/s41579-019-0315-1",
"7. Pitout JDD, Nordmann P, Poirel L. Carbapenemase-producing Klebsiella pneumoniae, a key pathogen set for global nosocomial dominance. Antimicrob Agents Chemother 2015;59:5873-5884. doi:10.1128/AAC.01019-15",
"8. Carattoli A, Zankari E, Garcia-Fernandez A, Voldby Larsen M, Lund O, et al. In silico detection and typing of plasmids using PlasmidFinder and plasmid multilocus sequence typing. Antimicrob Agents Chemother 2014;58:3895-3903. doi:10.1128/AAC.02412-14",
"9. Bortolaia V, Kaas RS, Ruppe E, Roberts MC, Schwarz S, et al. ResFinder 4.0 for predictions of phenotypes from genotypes. J Antimicrob Chemother 2020;75:3491-3500. doi:10.1093/jac/dkaa345",
"10. Orlek A, Stoesser N, Anjum MF, Doumith M, Ellington MJ, et al. Plasmid classification in an era of whole-genome sequencing: application in studies of antibiotic resistance epidemiology. Front Microbiol 2017;8:182. doi:10.3389/fmicb.2017.00182",
"11. Robertson J, Nash JHE. MOB-suite: software tools for clustering, reconstruction and typing of plasmids from draft assemblies. Microb Genom 2018;4:e000206. doi:10.1099/mgen.0.000206",
"12. Arredondo-Alonso S, Willems RJ, van Schaik W, Schurch AC. On the (im)possibility of reconstructing plasmids from whole-genome short-read sequencing data. Microb Genom 2017;3:e000128. doi:10.1099/mgen.0.000128",
"13. Schurch AC, Arredondo-Alonso S, Willems RJL, Goering RV. Whole genome sequencing options for bacterial strain typing and epidemiologic analysis based on single nucleotide polymorphism versus gene-by-gene-based approaches. Clin Microbiol Infect 2018;24:350-354. doi:10.1016/j.cmi.2017.12.016",
"14. Souvorov A, Agarwala R, Lipman DJ. SKESA: strategic k-mer extension for scrupulous assemblies. Genome Biol 2018;19:153. doi:10.1186/s13059-018-1540-z",
"15. Huang W, Li L, Myers JR, Marth GT. ART: a next-generation sequencing read simulator. Bioinformatics 2012;28:593-594. doi:10.1093/bioinformatics/btr708",
"16. Le Meur A, Rodriguez de la Vega RC, Zein-Eddine R, Refregier G. Maketube: improving the benchmark of variant calling in clonal bacteria using realistic in silico genomes, the case of Mycobacterium tuberculosis. Microb Genom 2026;12:001829. doi:10.1099/mgen.0.001829",
"17. Medugu N, Tickler IA, Duru C, Egah R, James AO, et al. Phenotypic and molecular characterization of beta-lactam resistant multidrug-resistant {i}Enterobacterales{/i} isolated from patients attending six hospitals in Northern Nigeria. Sci Rep 2023;13:10306. doi:10.1038/s41598-023-37621-z",
"18. Ondov BD, Treangen TJ, Melsted P, Mallonee AB, Bergman NH, et al. Mash: fast genome and metagenome distance estimation using MinHash. Genome Biol 2016;17:132. doi:10.1186/s13059-016-0997-x",
"19. Diancourt L, Passet V, Verhoef J, Grimont PAD, Brisse S. Multilocus sequence typing of Klebsiella pneumoniae nosocomial isolates. J Clin Microbiol 2005;43:4178-4182. doi:10.1128/JCM.43.8.4178-4182.2005"
];

const introChildren = [H("INTRODUCTION")];
paras.forEach((p, i) => introChildren.push(i === 0 ? B0(p) : B(p)));
const refChildren = [H("REFERENCES")];
refs.forEach(r => refChildren.push(REF(r)));
const children = [
  TITLE("Proximity-based plasmid localisation is uninformative in short-read draft assemblies of {i}Klebsiella pneumoniae{/i}"),
  B0("Working title. The introduction below follows a downward funnel and a problem, gap and solution structure."),
  ...introChildren, ...refChildren
];

if (require.main !== module) { module.exports = {intro: introChildren, refs: refChildren}; } else {
const doc = new Document({
  styles: {default: {document: {run: {font: FONT, size: 24}}}},
  sections: [{
    properties: {page: {size: {width: 12240, height: 15840}, margin: {top: 1440, right: 1440, bottom: 1440, left: 1440}}},
    children
  }]
});
Packer.toBuffer(doc).then(b => {fs.writeFileSync("Introduction_plasmid_localisation.docx", b); console.log("written", b.length, "bytes");});
}
