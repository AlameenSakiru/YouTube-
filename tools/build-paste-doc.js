// A Word file with short steps and grey boxes to paste into YouTube Studio, made from a JSON file.
//   NODE_PATH=$(npm root -g) node tools/build-paste-doc.js IN.json OUT.docx
// IN.json: { title, intro, parts: [ { h, steps: [..], boxes: [ { label, text } | { label, file } ] } ] }   (file: next to IN.json)
const fs = require("fs"), path = require("path");
const { Document, Packer, Paragraph, TextRun, HeadingLevel, LevelFormat, AlignmentType, ShadingType, BorderStyle } = require("docx");
const [IN, OUT] = process.argv.slice(2), spec = JSON.parse(fs.readFileSync(IN, "utf8"));
const FONT = "Arial", INK = "1F2933", BOX = "F1F5F8", edge = { style: BorderStyle.SINGLE, size: 4, color: "C9D2DA", space: 6 };
const run = (t, x = {}) => new TextRun({ text: t, font: FONT, size: x.size ?? 22, color: INK, bold: x.bold });
const p = (t, x = {}) => new Paragraph({ spacing: { before: x.before ?? 0, after: x.after ?? 120, line: 276 }, keepNext: x.keepNext, children: [run(t, x)] });
const li = (t, n) => new Paragraph({ numbering: { reference: "num", level: 0, instance: n }, spacing: { after: 80, line: 276 }, children: [run(t)] });
// every line of the text is one paragraph, so copy and paste gives exactly the same lines
const box = (t) => t.split("\n").map((l, i, a) => new Paragraph({ spacing: { after: 0, line: 264 }, indent: { left: 140, right: 140 }, shading: { type: ShadingType.CLEAR, color: "auto", fill: BOX },
  border: { left: edge, right: edge, ...(i === 0 ? { top: edge } : {}), ...(i === a.length - 1 ? { bottom: edge } : {}) }, children: [run(l, { size: 20 })] }));
const kids = [new Paragraph({ heading: HeadingLevel.TITLE, children: [new TextRun({ text: spec.title })] }), p(spec.intro, { after: 200 })];
spec.parts.forEach((s, k) => {
  kids.push(new Paragraph({ heading: HeadingLevel.HEADING_2, pageBreakBefore: !!s.newPage, children: [new TextRun({ text: s.h })] }), ...(s.steps || []).map((t) => li(t, k + 1)));
  for (const b of s.boxes || []) kids.push(p(b.label, { bold: true, keepNext: true, before: 120, after: 80 }), ...box(b.file ? fs.readFileSync(path.join(path.dirname(IN), b.file), "utf8").trimEnd() : b.text));
});
const doc = new Document({ title: spec.title,
  numbering: { config: [{ reference: "num", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 460, hanging: 360 } } } }] }] },
  styles: { default: { document: { run: { font: FONT, size: 22, color: INK } }, title: { run: { font: FONT, size: 40, bold: true, color: INK }, paragraph: { spacing: { after: 100 } } }, heading2: { run: { font: FONT, size: 27, bold: true, color: INK }, paragraph: { spacing: { before: 300, after: 110 }, keepNext: true } } } },
  sections: [{ properties: { page: { size: { width: 12240, height: 15840 }, margin: { top: 1300, bottom: 1200, left: 1300, right: 1300 } } }, children: kids }] });
Packer.toBuffer(doc).then((b) => { fs.writeFileSync(OUT, b); console.log("wrote", OUT, b.length, "bytes"); });
