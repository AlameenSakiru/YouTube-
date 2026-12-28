// Two Word files for recording a voice-over in ElevenLabs:
//   1. the spoken words and nothing else, so "select all, copy, paste" is safe;
//   2. the settings, the words to listen for, and the voice prompt.
//   node tools/build-elevenlabs-doc.js video-NN/voiceover-sections.json video-NN/elevenlabs.json TEXT.docx PROMPT.docx
const fs = require("fs"), path = require("path");
const { Document, Packer, Paragraph, TextRun, ExternalHyperlink, HeadingLevel, AlignmentType, LevelFormat, Table, TableRow, TableCell, WidthType, ShadingType, BorderStyle, VerticalAlign } = require("docx");
const [SECTIONS, OPTS, OUT_TEXT, OUT_PROMPT] = process.argv.slice(2);
const secs = JSON.parse(fs.readFileSync(SECTIONS, "utf8")).sections, o = JSON.parse(fs.readFileSync(OPTS, "utf8"));
const WPM = 173;                      // the saved narrator's real speed, measured on videos 16 and 17
const LIMIT = 10000;                  // characters in one recording, if ElevenLabs asks for shorter text
const must = (ok, why) => { if (!ok) { console.error("STOP: " + why); process.exit(1); } };

// ---- checks -------------------------------------------------------------------------------------------------
// The voice says "bow" (front of a ship) like "go" about every second time (video 19: 6 of 11), so the voice text spells it as it sounds.
// voiceover-sections.json keeps the right spelling for subtitles. More pairs: "spoken": [["regex", "as spoken"], ...] in the options file.
const spoken = [["\\bbow\\b", "bough"], ["\\bBow\\b", "Bough"], ...(o.spoken || [])].map(([a, b]) => [new RegExp(a, "g"), b]);
for (const s of secs) s.paras = s.paras.map((p) => spoken.reduce((t, [a, b]) => t.replace(a, b), p));
const paras = secs.flatMap((s) => s.paras), full = paras.join("\n");
// Two parts: "secondHalf" and "firstHalfEnds". Three or more (video 20): "starts": [first words of part 2, first words of part 3, ...].
const starts = o.starts || [o.secondHalf];
const cuts = starts.map((t) => { must(paras.filter((p) => p.startsWith(t)).length === 1, "a part must start exactly one paragraph: " + t); return paras.findIndex((p) => p.startsWith(t)); });
must(cuts.every((c, i) => c > (i ? cuts[i - 1] : 0)), "the parts are not in order");
if (o.firstHalfEnds) must(paras[cuts[0] - 1].endsWith(o.firstHalfEnds), "the first half does not end with: " + o.firstHalfEnds);
const parts = [0, ...cuts].map((c, i) => paras.slice(c, cuts[i]).join("\n"));
parts.forEach((h, i) => must(h.length < LIMIT, `part ${i + 1} has ${h.length} characters`));
const when = (w) => { const i = full.indexOf(w); must(i >= 0, "not in the text: " + w); const m = full.slice(0, i).split(/\s+/).length / WPM; return `${Math.floor(m)}:${String(Math.floor((m % 1) * 6) * 10).padStart(2, "0")}`; };
const md = fs.readFileSync(path.join(__dirname, "..", "docs", "10-voice-design-prompt.md"), "utf8");
const voice = md.split("## Prompt")[1].split("```")[1].trim();
must(voice.length > 300, "the voice prompt was not found in docs/10");

// ---- look ---------------------------------------------------------------------------------------------------
const FONT = "Arial", INK = "1F2933", MUTED = "5B6675", LINE = "C9D2DA", BOX = "F1F5F8", W = 9360;
const run = (t, x = {}) => new TextRun({ text: t, font: FONT, size: x.size ?? 22, color: x.color ?? INK, bold: x.bold });
const para = (t, x = {}) => new Paragraph({ spacing: { after: x.after ?? 120, line: 276 }, keepNext: x.keepNext, children: [].concat(t).map((c) => (typeof c === "string" ? run(c, x) : c)) });
const h2 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun({ text: t })] });
const step = (t) => new Paragraph({ numbering: { reference: "steps", level: 0 }, spacing: { after: 80, line: 276 }, children: [run(t)] });
const edge = { style: BorderStyle.SINGLE, size: 4, color: LINE, space: 8 };
const box = (t) => new Paragraph({ spacing: { before: 60, after: 200, line: 276 }, indent: { left: 180, right: 180 }, keepLines: true, shading: { type: ShadingType.CLEAR, color: "auto", fill: BOX }, border: { top: edge, bottom: edge, left: edge, right: edge }, children: [run(t)] });
const rule = { style: BorderStyle.SINGLE, size: 4, color: LINE }, none = { style: BorderStyle.NONE, size: 0, color: "FFFFFF" };
const cell = (t, w, head) => new TableCell({
  width: { size: w, type: WidthType.DXA }, verticalAlign: VerticalAlign.CENTER, margins: { top: 70, bottom: 70, left: 110, right: 110 },
  borders: { top: rule, bottom: rule, left: none, right: none }, shading: head ? { type: ShadingType.CLEAR, color: "auto", fill: BOX } : undefined,
  children: [new Paragraph({ spacing: { after: 0 }, children: [run(t, { bold: head })] })],
});
const table = (widths, head, rows) => new Table({
  width: { size: widths.reduce((a, b) => a + b), type: WidthType.DXA }, columnWidths: widths,
  rows: [...(head ? [new TableRow({ tableHeader: true, cantSplit: true, children: head.map((t, i) => cell(t, widths[i], true)) })] : []),
    ...rows.map((r) => new TableRow({ cantSplit: true, children: r.map((t, i) => cell(t, widths[i])) }))],
});
const styles = { default: {
  document: { run: { font: FONT, size: 22, color: INK } },
  title: { run: { font: FONT, size: 40, bold: true, color: INK }, paragraph: { spacing: { before: 0, after: 80 }, keepNext: true } },
  heading2: { run: { font: FONT, size: 26, bold: true, color: INK }, paragraph: { spacing: { before: 280, after: 100 }, keepNext: true } },
} };
const page = { page: { size: { width: 12240, height: 15840 }, margin: { top: 1440, bottom: 1300, left: 1440, right: 1440 } } };
const save = (doc, out) => Packer.toBuffer(doc).then((b) => { fs.writeFileSync(out, b); console.log("wrote", out); });

// ---- 1. the words, and nothing else ---------------------------------------------------------------------------
let n = 0;
const words = secs.flatMap((s) => s.paras.map((p, i) => new Paragraph({
  spacing: { before: i === 0 && n > 0 ? 240 : 0, after: 160, line: 300 }, pageBreakBefore: cuts.includes(n++), widowControl: true, children: [run(p, { size: 24 })],
})));
save(new Document({ title: `Video ${o.video} voice text`, styles, sections: [{ properties: page, children: words }] }), OUT_TEXT);

// ---- 2. the prompt ----------------------------------------------------------------------------------------------
const HELP = "https://elevenlabs.io/docs/help-center/legal/can-i-publish-the-content-i-generate-on-the-platform";
save(new Document({
  title: `Video ${o.video} ElevenLabs prompt`, styles,
  numbering: { config: [{ reference: "steps", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 460, hanging: 460 } } } }] }] },
  sections: [{ properties: page, children: [
    new Paragraph({ heading: HeadingLevel.TITLE, children: [new TextRun({ text: `ElevenLabs prompt: video ${o.video}` })] }),
    para(o.title, { color: MUTED, size: 24, after: 200 }),
    h2("What to do"),
    step(`Open the other file, “Video ${o.video} voice text, FINAL”. Select all of it, copy it, and paste it into ElevenLabs.`),
    step("Choose your saved narrator, the same voice as always."),
    step("Use the settings below, and make one recording."),
    step("Listen for the words in the table. If one sounds wrong, change the spelling and record that part again."),
    step("Send me the MP3 in our chat."),
    h2("Settings"),
    table([3200, 3200], null, [["Speed", "0.95"], ["Stability", "55%"], ["Similarity", "75%"], ["Style", "0 to 10%"], ["Speaker boost", "On"]]),
    h2("How it should sound"),
    para(o.sound),
    para("Don’t add pauses. I put those in when I edit."),
    h2("Words to listen for"),
    table([2500, 2560, 2700, 1600], ["In the text", "Should sound like", "Type this instead", "About when"], o.words.map((w) => [w[0], w[1], w[2], when(w[0])])),
    h2("If it says the text is too long"),
    para(parts.length === 2 ? `Make two recordings. The first ends with “${o.firstHalfEnds}” The second starts with “${starts[0]}”, which is at the top of a new page in the text file.`
      : `Make ${["", "", "", "three", "four", "five"][parts.length]} recordings. ${starts.map((t, i) => `The ${["second", "third", "fourth", "fifth"][i]} starts with “${t}”`).join(" ")} Each of them stands at the top of a page in the text file.`),
    h2("Check your plan before you record"),
    para(["It must be a paid plan. ElevenLabs says that its free plan ", new ExternalHyperlink({ link: HELP, children: [new TextRun({ text: "can’t be used for anything commercial", font: FONT, size: 22, color: "1F5A7A", underline: {} })] }), ", and that includes a YouTube channel that earns money. If you are on the free plan, tell me first."]),
    h2("Only if your saved voice is lost"),
    para("Make it again in Voice Design. Paste this as the description:", { keepNext: true }),
    box(voice),
    para("Use this as the preview text:", { keepNext: true }),
    box(o.preview),
  ] }],
}), OUT_PROMPT);
console.log(`words ${full.split(/\s+/).length}, parts ${parts.map((h) => h.length).join(" and ")} characters`);
