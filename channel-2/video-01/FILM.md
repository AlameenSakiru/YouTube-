# Video 01 · the assembled film

**What it is:** the full film, 20:16, 1920×1080, 30 fps, sound at −14 LUFS. It's built from the voiceover, the script and the graphics in `images/made/`. 54 of its 71 shots are finished. The other 17 need archive photos (18 still to add; the Arlington memorial photo is in) that can't be downloaded automatically (see below); they show labelled placeholders until you add the photos.

## Files

- **`voiceover-full.mp3`:** the voiceover with the duplicate section 05 removed (10:39.6–13:06.4 of the original) and section 06 spliced in at 10:39.6, levelled to match (−1.4 dB). It runs 19:24.
- **`voiceover-timing.json`:** speech timings for `voiceover-full.mp3`, used to time every shot.
- **The film, captions and shot list:** the film itself is too big for git (273 MB), so it is sent to you directly. Copies of its captions and shot list are kept here: `last-sounding-v01.srt` and `last-sounding-v01_shot-list.md` (film times, gaps included). Re-running the assembly rebuilds all three.

## Rebuilding

```bash
python3 -I channel-2/tools/transcribe_voice.py MODEL_DIR channel-2/video-01/voiceover-full.mp3 channel-2/video-01/voiceover-timing.json
python3 channel-2/tools/assemble_video.py VOICE.wav channel-2/video-01/voiceover-timing.json WORK_DIR OUT.mp4
```

You only need to re-transcribe if the voiceover changes. Rendering takes about 15–20 minutes here.

**How the film is laid out:**
- A 3-second section card before each section, with silence added so no words are cut.
- One second of silence at each `[PAUSE]`.
- A 4-second hold on the memorial card.
- A 20-second end screen under the closing lines.
- Each "> VISUAL:" note becomes a shot that runs until the next one. The table at the top of `tools/assemble_video.py` says which graphic each note uses.

## Archive photos still to add (18)

Download each one by hand, following `images/README.md` and checking its rights field. Save it in `images/archive/` under the name below, add its row to `source-log.csv`, then re-run the assembly. Only shots whose pictures changed are re-rendered (each shot keeps a `.sig` file in the work folder), so adding a photo takes a minute or two, not a full render. Photos are mounted on chart paper automatically, at any size or shape.

| Save as | What | Where |
|---|---|---|
| `nh41869.jpg` | Tampa's boat plate, Rest Bay, 1924 (opening, section 07) | NHHC NH 41869 |
| `nh1226.jpg` | Tampa in harbour before the war (section 02, evidence cards) | NHHC NH 1226 |
| `uscg-2003059334.jpg` | USCGC Tampa (ex-Miami) | USCG Historian's Office |
| `loc-99614841.jpg` | Sister cutter Manning | Library of Congress 99614841 |
| `ca-1917-04-06-front-page.jpg` | A front page on the declaration of war, April 1917 | Chronicling America |
| `nh106706.jpg` | Tampa at Gibraltar, 1917–18 | NHHC NH 106706 |
| `nh94985.jpg` | Convoy in the Strait of Gibraltar, 1918 | NHHC NH 94985 |
| `uscg-2001789209.jpg` | Tampa's crew | USCG Historian's Office |
| `nh42484.jpg` | UB-88, a UB III-class boat | NHHC NH 42484 |
| `ca-epl-1918-10-03.jpg` | Evening Public Ledger, 3 Oct 1918 | Chronicling America |
| `ca-ocala-1918-10-03.jpg` | Ocala Evening Star, 3 Oct 1918 | Chronicling America |
| `houston-post-1918-10-04.jpg` | Houston Post, 4 Oct 1918 | Portal to Texas History |
| `nh42415.jpg` | USS Ticonderoga | NHHC NH 42415 |
| `nh43790.jpg` | Surrendered U-boat at Plymouth, 1918 | NHHC NH 43790 |
| `uscg-2001759309.jpg` | The Lamphey grave | USCG Historian's Office |
| `nh90278.jpg` | Tampa/Seneca memorial plaque | NHHC NH 90278 |
| `wmec-902.jpg` | Today's cutter Tampa | DVIDS or uscg.mil (by hand) |
| `nara-records.jpg` | NARA catalogue cards or 1918 deck-log pages | catalog.archives.gov |

## Before publishing

- [ ] All archive photos are in, the film is re-rendered, and every photo has a source-log row with its rights field checked.
- [ ] Every ⚠ line in the script is confirmed or cut. The film currently uses the `check-before-use/` graphics, which depend on those lines.
- [ ] Watch the whole film once at full screen, with the captions on.
- [ ] Upload `last-sounding-v01.srt` as English captions. It's built from the script, so names are spelled correctly.
- [ ] Set the end-screen elements in YouTube Studio over the two outlined boxes (from 19:56).
- [ ] Set "Altered or synthetic content" according to START-HERE.md. The film has no AI pictures, but the narration is an AI voice.

## Archive photos already in

| File | What | Source and rights |
|---|---|---|
| `arlington-cg-memorial.jpg` | Coast Guard Memorial, Section 4, Arlington (shot 48) | Arlington National Cemetery website; embedded caption "US. Army photo by Rachel Larue/released": US federal work |

## Why the rest can't be fetched automatically

Checked 13 Dec 2026, without getting around any site's protection: the Navy's history site (NHHC) doesn't answer automated requests; the Coast Guard historian's site returns 403; the Library of Congress and Chronicling America show a "Just a moment" bot check; the Portal to Texas History shows a "Validating your request" bot check (ALTCHA); DVIDS is on the do-not-automate list; the National Archives catalog needs an API key, which NARA gives out on request by email. All of these work normally in a browser.
