# Does everything we wrote sound like a person?

**Checked on 25 December 2026** for the owner, who asked for the best "humanize" repository and a check of everything.

## The tools

| Repository | Stars on 25 Dec 2026 | What it is | How we use it |
|---|---|---|---|
| [blader/humanizer](https://github.com/blader/humanizer) 5.0.2, MIT | 84,274 | Editing rules in plain text, 26 patterns of AI writing with before and after | **The best one.** Installed as a skill of this project: `.claude/skills/humanizer/` |
| [conorbronsdon/avoid-ai-writing](https://github.com/conorbronsdon/avoid-ai-writing), commit 31c6a9a, MIT | 7,037 | A word checker with a score, and a guard that no fact gets lost in a rewrite | `tools/humanizer/patterns.js` and `validate.js` |

Both were read before use. The first is text only. The second only reads files: no network, nothing sent anywhere.

**Left out on purpose:** tools that promise to beat AI detectors or plagiarism checks (for example Turnitout-Humanizer). They swap words at random, which breaks facts, and hiding AI use is not what we want.

**What this is not:** it does not hide that we use AI. The AI labels, the notes in the descriptions and "Altered content: Yes" stay. YouTube allows AI tools; it does not allow mass-produced, generic films.

## What was checked

64 texts, 62,885 words: 18 scripts, 18 descriptions (live ones for 3 to 17), 18 pinned comments, our reply texts, the About text, the shop page, the Atlas (guide and extra pages), and the new texts of today.

## Results

**1. The word checker: clean.** 55 of 64 texts score 0 of 100, the rest 1 to 3. For comparison, a paragraph of obvious AI text scores 83 with 19 findings. Our nine findings are harmless ("beacon" is the real radio beacon at Whitefish Point).

**2. By eye it found what the checker missed:**

- **Video 14's live description** is not the one in our sheet. It reads like a rewrite by another AI tool ("But this Lake Huron shipwreck was only the beginning", "The Fire That Changed Everything") and says the thumbnail is a NOAA photograph, which is wrong. New text: `video-14-description.txt`.
- **Video 18** (tonight): three questions in a row in the description, the same move as in video 17's, and "Three honest notes" in the pinned comment, the same words as video 17's "Two honest notes". Both rewritten.
- **The About text** said all pictures are AI illustrations. Since video 11 the films also show real photographs, documents and film. New text: `about.txt`.
- **Video 5's description:** "all three were waiting for her" told plainly.
- **Video 9's description:** "not what anyone expected" replaced by what the robot's lights really caught.

**3. Our own habits, counted.** Very short sentences and punch-line endings, by film:

| Film | Sentences of 1 to 4 words | Paragraphs that end on a punch line |
|---|---|---|
| 1 | 33% | 45% |
| 2 to 6 | 17 to 22% | 22 to 31% |
| 7 to 11 | 9 to 14% | 17 to 29% |
| **12** | **3%** | **9%** |
| 13 to 16 | 6 to 8% | 8 to 21% |
| 17 | 18% | 30% |
| 18 | 7% | 17% |

Video 17 fell back into the choppy style of the first films. Video 19 must not.

## The independent reader: scripts 15 to 18

A reader who had not written the texts, with the humanizer's rules in hand:

- **18: "a person telling a story", with jokes and opinions.** Three small cuts suggested; the film is finished, so they stay.
- **17: "the best material, the most mannered delivery".** Short verdict lines sound like a crime trailer.
- **15 and 16: good stories told like a presentation.** Hardly any people in them.

Counted by the reader (15 / 16 / 17 / 18): paragraphs that open with And, But or So 24 / 13 / 26 / 2; paragraphs that end on a quotation 18 / 0 / 12 / 7; suspense by announcement 6 / 7 / 6 / 5; orders to the viewer 8 / 12 / 11 / 2; named people 0 / 0 / 0 / 6.

The six rules that follow from it are in `docs/05-script-and-production.md`, and the ones that can be counted are in `tools/humanizer/check.py`.

## The independent reader: the Atlas and the shop page

- **The 50 stories: "read naturally, like a careful person writing".** The small notes under them sounded generated: "judged from that figure" on 20 pages, "rests on Wikipedia alone" on 12, "could not be read" on 13.
- **64 edits** in `guide.json`, `extra.json`, `wrecks.csv` and `build_guide.py`; the facts checked page by page with the fact guard. The notes now say "Only Wikipedia gives her length" or "We could not open the preserve's own page". The heading "What the sources do not agree on" is now "What is less certain", because it also holds facts that only one source gives. The Charles S. Price page no longer contradicts itself.
- **The shop page:** "COSTS LESS THAN LUNCH" and four of the five "right now" lines are out, "You can walk up to part of a shipwreck" is exact, and the three extra pages are named. New text: `shop.txt`.
- The reader found no sources for three pages; they are there, my text copy had lost them.

New files for Gumroad: "1 Guidebook (62 pages).pdf" and "6 Extra pages, ships from our newest films.pdf" (built by `build_guide.py` and `build_extra.py`). The other five files stay.

## What the owner has to do

Everything to paste is in `v3/Texts to paste, version 3.docx` (made from `fixes.json` by `tools/build-paste-doc.js`), video 18's texts in `video-18/upload-text.docx`.
