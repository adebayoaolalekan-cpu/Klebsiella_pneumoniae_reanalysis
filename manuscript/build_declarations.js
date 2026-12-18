const {Document, Packer, Paragraph, TextRun, AlignmentType} = require('docx');
const FONT = "Times New Roman";
const runs = (t, o = {}) => t.split(/(\{i\}.*?\{\/i\})/g).filter(x => x.length)
  .map(x => x.startsWith("{i}")
    ? new TextRun(Object.assign({text: x.slice(3,-4), font: FONT, size: 24, italics: true}, o))
    : new TextRun(Object.assign({text: x, font: FONT, size: 24}, o)));
const P  = (t) => new Paragraph({children: runs(t), spacing:{line:480,before:0,after:0},
  alignment: AlignmentType.JUSTIFIED});
const H1 = (t) => new Paragraph({children: runs(t,{bold:true}), spacing:{line:480,before:240,after:120}});
const NOTE = (t) => new Paragraph({children: runs(t,{italics:true,color:"808080",size:20}),
  spacing:{line:480,before:60,after:60}});

const c = [];
const add = (x) => c.push(x);

add(H1("AUTHOR CONTRIBUTIONS"));
add(P("A.A.O. conceived the study, designed the preregistered analysis plan, wrote the analysis code, assembled the benchmark panel, performed the genomic analyses and statistical inference, and drafted the manuscript. R.O.O. contributed to the study design and to interpretation of the resistance-gene findings, and reviewed the analysis plan before the sealed phase was opened. M.A.A. contributed to the design of the fragmentation model and its validation, and verified the assembly and gene-calling procedures. C.E.C. contributed to the comparative cohort design, curated the sequence-type and metadata assignments, and checked the reference-support analysis. O.A.A. contributed to interpretation of the One Health and surveillance implications and to the framing of the discussion. All authors reviewed the manuscript, contributed to revision, and approved the submitted version."));
add(NOTE("Draft statement. Replace with the true division of work before submission; Microbial Genomics requires a contribution statement covering every listed author."));

add(H1("CONFLICTS OF INTEREST"));
add(P("The authors declare that there are no conflicts of interest."));

add(H1("FUNDING INFORMATION"));
add(P("This research received no specific grant from any funding agency in the public, commercial or not-for-profit sectors."));

if (require.main !== module) { module.exports = c; } else {
const doc = new Document({styles:{default:{document:{run:{font:FONT,size:24}}}},
  sections:[{properties:{page:{size:{width:12240,height:15840},margin:{top:1440,right:1440,bottom:1440,left:1440}}},children:c}]});
Packer.toBuffer(doc).then(b=>{require('fs').writeFileSync("Declarations.docx",b);console.log("written",b.length);});
}
