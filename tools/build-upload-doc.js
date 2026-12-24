// One Word file with everything to paste into YouTube Studio, made from video-NN/upload.md.
//   node tools/build-upload-doc.js video-NN/upload.md OUT.docx
const fs = require("fs");
const { Document, Packer, Paragraph, TextRun, HeadingLevel, LevelFormat, AlignmentType, ShadingType, BorderStyle } = require("docx");
const [IN, OUT] = process.argv.slice(2), md = fs.readFileSync(IN, "utf8");
const must = (ok, why) => { if (!ok) { console.error("STOP: " + why); process.exit(1); } };
const part = (h) => { const m = md.split(new RegExp(`^## ${h}.*$`, "m")); must(m.length === 2, `"## ${h}" must be there once`); return m[1].split(/^## /m)[0].trim(); };
const code = (t) => { const m = t.match(/```\n([\s\S]*?)\n```/); must(m, "no text block"); return m[1]; };
const plain = (t) => t.replace(/\*\*(.+?)\*\*/g, "$1").replace(/`(.+?)`/g, "$1").replace(/(^|[^*])\*([^*]+)\*/g, "$1$2").trim();
const bullets = (t) => t.split("\n").filter((l) => /^(- |\d+\. )/.test(l)).map((l) => plain(l.replace(/^(- |\d+\. )/, "")));

const title = part("Title").split("\n")[0].trim(), second = (part("Title").match(/Second title for Test & Compare:\*\* (.+?)(?: \(\d+ characters.*)?$/m) || [])[1];
const desc = code(part("Description")), tags = part("Tags").split("\n")[0].trim(), pinned = code(part("Pinned comment")), set = bullets(part("Settings")), thumbs = bullets(part("Thumbnail"));
const order = (md.match(/\*\*Order of work:\*\* ([\s\S]*?)\n\n/) || [])[1] || "", steps = order.split(/\(\d\) /).slice(1).map((s) => plain(s).replace(/[.;,]?\s*$/, ".")), when = plain((md.match(/^\*\*Schedule.*$/m) || [""])[0].replace(/^\*\*.*?\*\*/, ""));
must(title.length <= 100, "the title is too long"); must(desc.length <= 5000, "the description is too long"); must(!/[<>]/.test(desc), "YouTube refuses < and > in a description");
const count = tags.split(",").map((t) => t.trim()).reduce((n, t) => n + t.length + (t.includes(" ") ? 2 : 0) + 1, -1); must(count <= 500, `the tags need ${count} characters`);

const FONT = "Arial", INK = "1F2933", MUTED = "5B6675", BOX = "F1F5F8", edge = { style: BorderStyle.SINGLE, size: 4, color: "C9D2DA", space: 6 };
const run = (t, x = {}) => new TextRun({ text: t, font: FONT, size: x.size ?? 22, color: x.color ?? INK, bold: x.bold });
const p = (t, x = {}) => new Paragraph({ spacing: { after: x.after ?? 120, line: 276 }, keepNext: x.keepNext, children: [run(t, x)] });
const h = (t) => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun({ text: t })] });
const li = (t, ref, inst) => new Paragraph({ numbering: { reference: ref, level: 0, instance: inst }, spacing: { after: 80, line: 276 }, children: [run(t)] });
// every line of the text is one paragraph, so copy and paste gives exactly the same lines
const box = (t) => t.split("\n").map((l, i, a) => new Paragraph({ spacing: { after: 0, line: 264 }, indent: { left: 140, right: 140 }, shading: { type: ShadingType.CLEAR, color: "auto", fill: BOX },
  border: { left: edge, right: edge, ...(i === 0 ? { top: edge } : {}), ...(i === a.length - 1 ? { bottom: edge } : {}) }, children: [run(l, { size: 20 })] }));

const kids = [new Paragraph({ heading: HeadingLevel.TITLE, children: [new TextRun({ text: "Upload text" })] }), p("Copy the grey boxes into YouTube Studio. Nothing in them needs to be changed.", { color: MUTED, after: 160 })];
if (steps.length) kids.push(h("Do it in this order"), ...steps.map((s) => li(s, "num", 1)));
if (when) kids.push(p("Publish: " + when, { bold: true }));
kids.push(h("Title"), ...box(title)); if (second) kids.push(p("", { after: 40 }), p("Second title, for Test & Compare:", { keepNext: true, after: 60 }), ...box(second));
kids.push(h("Description"), ...box(desc), h("Tags"), ...box(tags), h("Pinned comment"), ...box(pinned), h("Thumbnails, in this order"), ...thumbs.map((t) => li(t, "num", 2)), h("Settings"), ...set.map((t) => li(t, "dot")));
const doc = new Document({ title: "Upload text: " + title,
  numbering: { config: [{ reference: "num", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 460, hanging: 340 } } } }] }, { reference: "dot", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 460, hanging: 260 } } } }] }] },
  styles: { default: { document: { run: { font: FONT, size: 22, color: INK } }, title: { run: { font: FONT, size: 40, bold: true, color: INK }, paragraph: { spacing: { after: 60 } } }, heading2: { run: { font: FONT, size: 26, bold: true, color: INK }, paragraph: { spacing: { before: 300, after: 110 }, keepNext: true } } } },
  sections: [{ properties: { page: { size: { width: 12240, height: 15840 }, margin: { top: 1300, bottom: 1200, left: 1300, right: 1300 } } }, children: kids }] });
Packer.toBuffer(doc).then((b) => { fs.writeFileSync(OUT, b); console.log("wrote", OUT, "| title", title.length, "| description", desc.length, "| tags", count, "| steps", steps.length); });
