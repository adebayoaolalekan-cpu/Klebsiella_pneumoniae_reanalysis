const {Document, Packer, Paragraph, TextRun, AlignmentType} = require('docx');
const fs = require('fs');
const FONT = "Times New Roman";
const runs = (t, o = {}) => t.split(/(\{i\}.*?\{\/i\}|\{s\}.*?\{\/s\})/g).filter(x => x.length)
  .map(x => x.startsWith("{i}") ? new TextRun(Object.assign({text:x.slice(3,-4),font:FONT,size:24,italics:true},o))
          : x.startsWith("{s}") ? new TextRun(Object.assign({text:x.slice(3,-4),font:FONT,size:24,superScript:true},o))
          : new TextRun(Object.assign({text:x,font:FONT,size:24},o)));
const P  = (t,ind) => new Paragraph({children:runs(t),spacing:{line:480,before:0,after:0},
  alignment:AlignmentType.JUSTIFIED, indent: ind?{firstLine:720}:undefined});
const PL = (t,sz) => new Paragraph({children:runs(t,sz?{size:sz}:{}),spacing:{line:480,before:0,after:0}});
const H1 = (t) => new Paragraph({children:runs(t,{bold:true}),spacing:{line:480,before:240,after:120}});
const TITLE = (t) => new Paragraph({children:runs(t,{size:28,bold:true}),spacing:{line:480,after:240}});
const NOTE = (t) => new Paragraph({children:runs(t,{size:20,italics:true}),spacing:{line:240,before:60,after:180}});

const c = [];
const add = x => c.push(x);

add(TITLE("Gene-to-replicon co-location as a limit on marker-based plasmid localisation in short-read {i}Klebsiella pneumoniae{/i} assemblies"));
add(PL("Abass Adebayo Olalekan{s}1,*{/s}, Rebecca O. Ogundeji{s}1{/s}, M. A. Akinsanya{s}1{/s}, C. E. Chukwu{s}1{/s} and O. A. Alagbe{s}2{/s}"));
add(PL(""));
add(PL("{s}1{/s} Department of Natural Science Education, Lagos State University of Education, Lagos, Nigeria", 22));
add(PL("{s}2{/s} Tai Solarin Federal University of Education, Ijagun, Ogun State, Nigeria", 22));
add(PL("{s}*{/s} Correspondence: Abass Adebayo Olalekan", 22));
add(NOTE("Author order, affiliation wording, contributions and the corresponding address need your confirmation. Department names beyond the first author's are assumed from institution and should be corrected."));
add(PL("Keywords: plasmid localisation; draft genome assembly; antimicrobial resistance; {i}Klebsiella pneumoniae{/i}; benchmarking; Nigeria", 22));

add(H1("ABSTRACT"));
add(P("Whether an acquired resistance gene lies on a plasmid decides how far that resistance can spread, and in short-read drafts the question is usually settled by inference from adjacency, a resistance gene and a replicon marker found near one another. We asked what that inference delivers. Three publication-compatible proximity rules and the reference-based classifier MOB-recon were calibrated against 30 closed {i}K. pneumoniae{/i} genomes degraded to draft contiguity, so the true replicon of all 78 target gene occurrences remained known. On the closed genomes themselves, before any assembly error, a 1 kb rule reached none of 53 plasmid-borne occurrences and a 10 kb rule reached 14, the nearest marker lying a median of 18,263 bp away. On degraded assemblies, sensitivity was 0.377 for the same-contig rule against 0.948 for the classifier, a genome-clustered paired difference of +0.571. We then measured the adjacency itself in real assemblies: it is present for 2.85 and 3.95 per cent of gene-bearing contigs in two cohorts against 14.84 per cent in the simulated panel, so the benchmark flatters the rules 3.8 to 5.2 times. Applied to 16 Nigerian {i}K. pneumoniae{/i} genomes under a preregistered protocol, the rules assigned none of 23 target occurrences while the classifier assigned 22. Those assignments rest on bin-level reference similarity, with no gene-bearing contig carrying a marker of its own. A second classifier, geNomad, could not be distinguished from MOB-recon on the degraded panel yet assigned 10 of the 23 Nigerian occurrences against 22, so agreement on the benchmark did not predict behaviour on real deposits. Negative localisation results from proximity rules are therefore uninformative about gene location.", false));

add(H1("DATA SUMMARY"));
add(P("The analysis plan was registered before any outcome of the Nigerian collection was inspected, archived at DOI 10.5281/zenodo.24982649. All code, intermediate data and the documents recording each decision are available at github.com/adebayoaolalekan-cpu/Klebsiella_pneumoniae_reanalysis, with the calibration phase preserved under the tag benchmark-frozen so that the sealed state can be inspected independently of later work. Every reported figure is regenerated from files in that repository by a named script, and a self-check script verifies 26 invariants over the analysis outputs.", false));
add(P("The Nigerian assemblies are those of BioProject PRJNA952997, deposited by Medugu and colleagues and reanalysed here without modification. The reference panel comprises 30 complete {i}K. pneumoniae{/i} genomes from RefSeq, listed with their accessions in Table S1. The two comparison cohorts comprise the 36 non-{i}K. pneumoniae{/i} assemblies of the same BioProject and 40 {i}K. pneumoniae{/i} drafts drawn one per deposit from 40 unrelated BioProjects, the latter listed in Table S3 with each assembly's deposit, assembler, sequencing platform and N50; the Nigerian deposit is listed in Table S2. Resistance genes were called against the ResFinder release registered in the protocol, reconstructed at a named repository commit and checksummed, with the current release retained as a documented sensitivity option. The supplementary deviation record classifies every departure from the registered protocol, every correction made after the calibration was frozen and every analysis that was not registered, including those added during revision.", true));

if (require.main !== module) { module.exports = c; } else {
const doc = new Document({styles:{default:{document:{run:{font:FONT,size:24}}}},
  sections:[{properties:{page:{size:{width:12240,height:15840},margin:{top:1440,right:1440,bottom:1440,left:1440}}},children:c}]});
Packer.toBuffer(doc).then(b=>{fs.writeFileSync("FrontMatter_plasmid_localisation.docx",b);console.log("written",b.length);});
}

add(H1("IMPACT STATEMENT"));
add(P("Most bacterial genomes in public archives are short-read drafts, and a large literature infers from them whether resistance genes are plasmid-borne, a judgement that shapes infection control and surveillance. We show that the adjacency this inference requires is absent from roughly 96 to 97 per cent of resistance-gene-bearing contigs in real short-read assemblies, so these rules frequently return nothing, and their silence is readily misread as evidence of chromosomal carriage. A published Nigerian collection illustrates the cost: its authors reported that no beta-lactamase mapped to a plasmid and noted the conflict with the wider literature, and we show this is what the method produces regardless of where the genes are. We also show that a common simulation approach overstates what these rules achieve four- to fivefold, which matters for anyone benchmarking plasmid tools on simulated drafts. Reference-based classifiers assign where rules cannot, but on database similarity rather than observation.", false));
