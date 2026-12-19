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

add(H1("CONFLICTS OF INTEREST"));
add(P("The authors declare that there are no conflicts of interest."));

add(H1("FUNDING INFORMATION"));
add(P("This work received no specific grant from any funding agency."));

add(H1("ETHICAL APPROVAL AND CONSENT TO PARTICIPATE"));
add(P("This study analysed genome assemblies already deposited in public sequence archives and generated no new material from humans or animals, so no ethical approval or participant consent was sought. The Nigerian assemblies were deposited by their originators under BioProject PRJNA952997, and the reference panel and comparison cohorts were drawn from RefSeq and from public BioProjects."));

add(H1("CONSENT FOR PUBLICATION"));
add(P("Not applicable. No identifying personal details appear in this work."));

add(H1("AUTHOR CONTRIBUTIONS"));
add(P("A.A.O.: conceptualization, methodology, software, formal analysis, investigation, data curation, visualization, writing \u2013 original draft. R.O.O.: conceptualization, validation, writing \u2013 review and editing. M.A.A.: methodology, validation, writing \u2013 review and editing. C.E.C.: data curation, formal analysis, writing \u2013 review and editing. O.A.A.: supervision, writing \u2013 review and editing. All authors read and approved the submitted version."));
add(NOTE("Draft statement in CRediT terms. Replace with the true division of work before submission."));

if (require.main !== module) { module.exports = c; } else {
const doc = new Document({styles:{default:{document:{run:{font:FONT,size:24}}}},
  sections:[{properties:{page:{size:{width:12240,height:15840},margin:{top:1440,right:1440,bottom:1440,left:1440}}},children:c}]});
Packer.toBuffer(doc).then(b=>{require('fs').writeFileSync("Declarations.docx",b);console.log("written",b.length);});
}
