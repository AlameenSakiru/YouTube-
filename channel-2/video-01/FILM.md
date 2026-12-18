# Video 01 · the assembled film

**What it is:** the full film, 19:54, 1920×1080, 30 fps, sound at −14 LUFS. It's built from the voiceover, the script, the graphics in `images/made/` and the archive photos in `images/archive/`. Every shot is finished: where an archive photo is still missing, a stand-in is used (see below), so the film has no placeholders.

## Files

- **`voiceover-full.mp3`:** the voiceover with the duplicate section 05 removed (10:39.6–13:06.4 of the original) and section 06 spliced in at 10:39.6, levelled to match (−1.4 dB). On 13 December 2026 the nine re-recorded or cut lines from the fact check were spliced in (`voice-fixes/`, below). It runs 19:02. The version before that splice is in git history (commit 374d1d7).
- **`voiceover-timing.json`:** speech timings for `voiceover-full.mp3`, used to time every shot. One line was corrected by hand: the recogniser wrote "US Navy" where the script says "U.S. Navy".
- **`voice-fixes/`:** the re-recorded clips and `edits.json`, which lists each change with its times on the earlier voiceover and the words it replaced. `tools/splice_voice.py` applies the list; always run it from the earlier voiceover with the whole list, never on an already-spliced file.
- **The film, captions and shot list:** the film itself is too big for git (about 289 MB), so it is sent to you directly. Copies of its captions and shot list are kept here: `last-sounding-v01.srt` and `last-sounding-v01_shot-list.md` (film times, gaps included). Re-running the assembly rebuilds all three.

## Rebuilding

```bash
python3 -I channel-2/tools/transcribe_voice.py MODEL_DIR channel-2/video-01/voiceover-full.mp3 channel-2/video-01/voiceover-timing.json
python3 channel-2/tools/assemble_video.py VOICE.wav channel-2/video-01/voiceover-timing.json WORK_DIR OUT.mp4
```

To splice in a re-recorded line: `python3 -I channel-2/tools/splice_voice.py BASE.wav channel-2/video-01/voice-fixes/edits.json VOICE.wav channel-2/video-01/voiceover-full.mp3`, then re-transcribe. You only need to re-transcribe if the voiceover changes. Rendering takes about 15–20 minutes here.

**How the film is laid out:**
- A 3-second section card before each section, with silence added so no words are cut.
- One second of silence at each `[PAUSE]`.
- A 4-second hold on the memorial card.
- A 20-second end screen under the closing lines.
- Each "> VISUAL:" note becomes a shot that runs until the next one. The table at the top of `tools/assemble_video.py` says which graphic each note uses.

## Archive photos still to add (11)

These are optional now: each has a stand-in, set in the `STAND_INS` table in `tools/assemble_video.py`. When a photo is added to `images/archive/` under its name, the next build uses the photo instead, re-rendering only that shot. The easiest way is to send the photo in the chat with its number.

| Missing photo | Stand-in used until it's added |
|---|---|
| `uscg-2003059334.jpg` (Tampa as Miami) | Dropped; shot 7 keeps NH 1226 and Manning |
| `ca-1917-04-06-front-page.jpg` | Dropped; shot 15 keeps the "Plan One" animation |
| `nh94985.jpg` (Gibraltar convoy) | `cards/c03_convoy-illustration.png` |
| `uscg-2001789209.jpg` (Tampa's crew) | `uscg-miami-crew-1913.jpg` (the crew as Miami, about 1913, with a tab saying many had moved on by 1918), then `uscg-tampa-underway.jpg` |
| `nh42484.jpg` (UB-88) | Dropped; shot 26 keeps the map |
| `ca-epl-1918-10-03.jpg`, `ca-ocala-1918-10-03.jpg`, `houston-post-1918-10-04.jpg` | Headline cards `cards/c05_headline-epl.png` and `c05_headline-ocala.png`, quoting the headlines as printed |
| `uscg-2001759309.jpg` (Lamphey grave) | Dropped; shot 47 keeps the Lamphey map |
| `nh90278.jpg` (memorial plaque, on hold for its Copyright Owner field) | Dropped; shot 48 keeps the Arlington photo |
| `wmec-902.jpg` (today's cutter) | `check-before-use/x07_wmec-902_card.png` (its 1984 date is still ⚠) |

Where to find each photo:

| Save as | What | Where |
|---|---|---|
| `uscg-2003059334.jpg` | USCGC Tampa (ex-Miami) | https://www.history.uscg.mil/Historic-Ships/igphoto/2003059334/ |
| `ca-1917-04-06-front-page.jpg` | A front page on the declaration of war, April 1917 | https://chroniclingamerica.loc.gov/lccn/sn83045211/1917-04-06/ed-1/seq-1/ |
| `nh94985.jpg` | Convoy in the Strait of Gibraltar, 1918 | https://www.history.navy.mil/our-collections/photography/numerical-list-of-images/nhhc-series/nh-series/NH-94000/NH-94985.html |
| `uscg-2001789209.jpg` | Tampa's crew | https://www.history.uscg.mil/Browse-by-Topic/Conflicts/World-War-I/igphoto/2001789209/ |
| `nh42484.jpg` | UB-88, a UB III-class boat | https://www.history.navy.mil/content/history/nhhc/our-collections/photography/numerical-list-of-images/nhhc-series/nh-series/NH-42000/NH-42484.html |
| `ca-epl-1918-10-03.jpg` | Evening Public Ledger, 3 Oct 1918 | https://chroniclingamerica.loc.gov/lccn/sn83045211/1918-10-03/ed-1/seq-1/ |
| `ca-ocala-1918-10-03.jpg` | Ocala Evening Star, 3 Oct 1918 | https://chroniclingamerica.loc.gov/lccn/sn84027621/1918-10-03/ed-1/seq-1/ |
| `houston-post-1918-10-04.jpg` | Houston Post, 4 Oct 1918 | https://texashistory.unt.edu/ark:/67531/metapth443265/m1/1/ |
| `uscg-2001759309.jpg` | The Lamphey grave | https://www.history.uscg.mil/US-Coast-Guard-Photo-Gallery/igphoto/2001759309/ |
| `nh90278.jpg` | Tampa/Seneca memorial plaque. **On hold:** a "courtesy of" item; open the NHHC page and check its Copyright Owner field. If it says Navy/NHHC or public domain, a copy is ready to use. | https://www.history.navy.mil/our-collections/photography/numerical-list-of-images/nhhc-series/nh-series/NH-90000/NH-90278.html |
| `wmec-902.jpg` | Today's cutter Tampa | https://www.dvidshub.net/ (search "USCGC Tampa WMEC-902") |

## Before publishing

- [ ] Every archive photo used has a source-log row with its rights field checked (photos added later replace their stand-ins automatically).
- [ ] Every ⚠ line in the script is confirmed or cut. The film currently uses the `check-before-use/` graphics, which depend on those lines.
- [ ] Watch the whole film once at full screen, with the captions on.
- [ ] Upload `last-sounding-v01.srt` as English captions. It's built from the script, so names are spelled correctly.
- [ ] Set the end-screen elements in YouTube Studio over the two outlined boxes (from 19:34).
- [ ] Set "Altered or synthetic content" according to START-HERE.md. The film has no AI pictures, but the narration is an AI voice.

## Archive photos already in

The Navy photos come from HyperWar's mirror of NHHC's Online Library (www.ibiblio.org), which allows automated access. They are the same Navy photographs, at about 740 pixels wide, with the mirror's caption strip cropped off. Higher-resolution scans from NHHC can replace them later under the same file names.

| File | What | Source and rights |
|---|---|---|
| `arlington-cg-memorial.jpg` | Coast Guard Memorial, Section 4, Arlington | Arlington National Cemetery website; embedded caption "US. Army photo by Rachel Larue/released": US federal work |
| `nh41869.jpg` | Tampa's boat plate, 1924 | NH 41869, "U.S. Naval Historical Center Photograph". The 1924 placard in the photo says "England"; Porthcawl is in Wales. |
| `nh1226.jpg` | Tampa in harbour before the war | NH 1226, "U.S. Naval Historical Center Photograph". Now the sharper 1280×790 copy from Divernet's report, credited there "(US Navy)": the same Navy photo |
| `nh106706.jpg` | Tampa at Gibraltar, 1917–18 (a postcard) | NH 106706, "Donation of Charles R. Haberlein Jr., 2009. U.S. Naval History and Heritage Command Photograph". A donation, not a "courtesy of" item; confirming the Copyright Owner field on the NHHC page is still worth doing. |
| `nh42415.jpg` | S.S. (later USS) Ticonderoga, Boston, 1917 | NH 42415, "U.S. Naval Historical Center Photograph" |
| `nh46627.jpg` | Sister cutter Manning, about 1898–99 | NH 46627, "U.S. Naval Historical Center Photograph". Replaces the Library of Congress Manning photo. |
| `uscg-tampa-underway.jpg` | Tampa underway, probably in wartime paint (shot 21) | Captioned "USCGC Tampa (Courtesy USCG)" in Maritime Executive's report on the find: a Coast Guard photo, so a US federal work. 643×361, as published. |
| `uscg-miami-crew-1913.jpg` | Miami's crew, about 1913 (shot 21, with a tab: MIAMI'S CREW · ABOUT 1913 · MANY HAD MOVED ON BY 1918) | Captioned "Crew of the Miami (US Coast Guard)" in Divernet's report on the find; Maritime Executive runs the same photo, credited to the Coast Guard: a US federal work. 949×609 |
| `uscg-satterlee.jpg` | Captain Charles Satterlee (shot 17, before the Satterlee card) | Captioned "(US Coast Guard)" in Divernet's report on the find: a US federal work. 1149×896 |
| `nh41767.jpg` | U-152 on her way to be surrendered at Harwich, 28 Nov 1918 | NH 41767, "U.S. Naval Historical Center Photograph". Replaces NH 43790, which isn't on the mirror. U-152 is the boat that sank USS Ticonderoga. |

The National Archives records shot now uses a channel-made card instead (`cards/c08_thiesen.png`: U.S. Coast Guard Historian's Office · William Thiesen · Atlantic Area Historian).

## Why the rest can't be fetched automatically (by Claude)

Also searched, 13 Dec 2026: uboat.net (no boat photos for UB-88 or UB-91); HyperWar (no convoy, UB-88, Coast Guard or newspaper pictures; its one WWI convoy photo, NH 93859, is a "courtesy of" item); Maritime Executive (one new Coast Guard photo, now in; the other is NH 106706 again); Military.com (press photos only, not allowed); NavSource (unreachable from this environment).

Checked 13 Dec 2026, without getting around any site's protection: the Navy's history site (NHHC) doesn't answer automated requests; the Coast Guard historian's site returns 403; the Library of Congress and Chronicling America show a "Just a moment" bot check; the Portal to Texas History shows a "Validating your request" bot check (ALTCHA); DVIDS is on the do-not-automate list; the National Archives catalog needs an API key, which NARA gives out on request by email. All of these work normally in a browser.
