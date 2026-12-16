// Assembles the five drafted sections into one submission manuscript.
// It requires the section scripts rather than copying their text, so the
// assembled file cannot drift out of step with the sections.
const {Document, Packer, Paragraph, TextRun, AlignmentType, PageNumber,
       Footer, LineNumberRestartFormat} = require('docx');
const fs = require('fs'), path = require('path');

const front = require('./build_front.js');
const intro = require('./build_intro.js');          // {intro, refs}
const methods = require('./build_methods.js');
const results = require('./build_results.js');
const discussion = require('./build_discussion.js');
const declarations = require('./build_declarations.js');

const FONT = "Times New Roman";
const children = [
  ...front,
  ...intro.intro,
  ...methods,
  ...results,
  ...discussion,
  ...declarations,
  ...intro.refs
];

const footer = new Footer({children: [new Paragraph({
  alignment: AlignmentType.CENTER,
  children: [new TextRun({children: [PageNumber.CURRENT], font: FONT, size: 20})]
})]});

const doc = new Document({
  styles: {default: {document: {run: {font: FONT, size: 24}}}},
  sections: [{
    properties: {
      page: {size: {width: 12240, height: 15840},
             margin: {top: 1440, right: 1440, bottom: 1440, left: 1440}},
      // continuous line numbering, which this journal asks for at submission
      lineNumbers: {countBy: 1, restart: LineNumberRestartFormat.CONTINUOUS, distance: 360}
    },
    footers: {default: footer},
    children
  }]
});
Packer.toBuffer(doc).then(b => {
  const out = path.join(__dirname, "Manuscript_plasmid_localisation_full.docx");
  fs.writeFileSync(out, b);
  console.log("written", out, b.length, "bytes");
});
