"""Turn a Last Sounding script.md into voiceover-sections.json for the voice doc.

Narration = every line in a "## NN ·" section that is not a picture note (">"),
blank, or "---". [PAUSE] lines become paragraph breaks (the pause is added in
the edit). ⚠ marks are dropped. Numbers and codes are rewritten for the ear
using the REPLACE list in the meta file.

Usage: python3 script_to_voice.py SCRIPT.md META.json OUT.json
META.json holds video, title, folder, voice, pronNote, pron, done, titles,
dirs and replace ([[old, new], ...], applied in order).
"""
import json
import re
import sys

script, meta_path, out = sys.argv[1:4]
meta = json.load(open(meta_path))
text = open(script).read()
body = text.split("\n## 01 ·", 1)[1]
body = "## 01 ·" + body.split("\n---\n\n## Description", 1)[0]

sections = []
for line in body.splitlines():
    if line.startswith("## "):
        sections.append({"paras": []})
        continue
    s = line.strip()
    if not s or s.startswith(">") or s == "---" or s == "[PAUSE]":
        continue
    s = re.sub(r"\s*[⚠✓](\s*\[[^\]]*\])?", "", s).strip()
    for old, new in meta["replace"]:
        s = s.replace(old, new)
    sections[-1]["paras"].append(s)

assert len(sections) == len(meta["titles"]) == len(meta["dirs"]), (len(sections), len(meta["titles"]))
left = [m.group(0) for sec in sections for p in sec["paras"] for m in re.finditer(r"\d+", p)]
if left:
    sys.exit(f"digits left after replace: {left}")

for sec, t, d in zip(sections, meta["titles"], meta["dirs"]):
    sec["title"], sec["dir"] = t, d
out_data = {k: meta[k] for k in ("video", "title", "folder", "voice", "pronNote", "pron", "done", "checkFirst", "lengthNote") if k in meta}
out_data["sections"] = [{"title": s["title"], "dir": s["dir"], "paras": s["paras"]} for s in sections]
json.dump(out_data, open(out, "w"), indent=1, ensure_ascii=False)
print("sections", len(sections), "words", sum(len(p.split()) for s in sections for p in s["paras"]))
