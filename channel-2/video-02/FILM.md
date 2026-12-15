# Video 02 · the assembled film (first cut)

**What it is:** the first full cut of the film, 22:00 long, at 1920×1080 and 30 fps, with sound at −14 LUFS. It is built from:
- the narration (`voiceover-full.mp3`, with the four HMAS/USNS lines already spliced in),
- the script,
- the channel-made graphics in `images/made/`,
- the Navy photos in `images/archive/`.

It runs shorter than the script's estimate of 26–27 minutes because the narration itself is 20:57. That is still over the 18-minute minimum.

Every shot is filled. None of the 2014 dive photos are in yet, so where the script asks for one, the film uses the text card or chart the script names as the fallback (listed below). Each photo replaces its stand-in when added.

## Files

- **`voiceover-full.mp3`:** the narration, 20:57, with the four corrected lines spliced in. The original recording is in git history (commit a0d80f0). The splice list is `voice-fixes/edits.json`.
- **`voiceover-timing.json`:** speech timings for `voiceover-full.mp3`, used to time every shot. I corrected one line by hand: the recogniser wrote "US Navy" where the script says "U.S. Navy" (start of section 06).
- **The film:** too big for git, so it's sent to you directly. Its captions and shot list are kept here:
  - `last-sounding-v02.srt` (captions, built from the script's text, so names are spelled right);
  - `last-sounding-v02_shot-list.md` (film times, gaps included).

## Rebuilding

```bash
python3 channel-2/tools/make_maps_v02.py NATURAL_EARTH_DIR channel-2/video-02/images/made
python3 channel-2/tools/make_cards_v02.py channel-2/video-02/images/made
python3 channel-2/tools/make_motion_v02.py channel-2/video-02/images/made
python3 channel-2/tools/assemble_video.py VOICE.wav channel-2/video-02/voiceover-timing.json WORK_DIR OUT.mp4 --video=video-02
```

- **Which picture goes with which note:** `tools/shots_v02.py`. `assemble_video.py` reads it when given `--video=video-02`.
- **Gaps in the narration:**
  - a 3-second chapter card before each chapter, with silence added so no words are cut;
  - one second of silence at each `[PAUSE]` (four seconds at the last one);
  - a 20-second end screen after the last line.
- **Where a pause falls mid-sentence:** if a `[PAUSE]` lands inside a stretch of continuous speech, the silence goes into the nearest real gap in the voice, so no word is clipped. This happens twice in this film: after "…of the three ships." and before "The divers saw no human remains."

## 2014 dive photos still to add (8)

The four that matter most are `survey-hull.jpg`, `survey-hull-damage.jpg`, `survey-dredge.jpg` and `survey-hacksaw.jpg`.

All of these are U.S. Navy work (MDSU-1 and NHHC, June 2014). Before using any of them, check that its credit says U.S. Navy. To add one, save it into `images/archive/` under the name below and run the assembly again; only that shot is re-rendered. Sending it here in the chat works too.

| Save as | What it shows | Where it goes (film time) | Used until it's added |
|---|---|---|---|
| `survey-descent.jpg` | A diver going down the shot line | Opening, 0:03 | Left out; the sounding-line clip fills the shot (see below) |
| `survey-hacksaw.jpg` | The hacksaw | 0:58 | Quote card: "a new hacksaw, which indicated recent vandalism" |
| `survey-buoy.jpg` | Divers marking the wreck with buoys | 14:00 | Left out; the shot keeps the MDSU-1 card, the Safeguard photo and the brief |
| `survey-hull-damage.jpg` | Missing rivets and portholes | 14:43 | The "What they found" text card |
| `survey-dredge.jpg` | The dredge | 15:09 | The dredge quote card |
| `survey-ordnance.jpg` | Ordnance on the seabed | 15:38 | The "presumed active" quote card |
| `survey-sheen.jpg` | Oil on the surface | 16:11 | The 350,000-gallon card |
| `survey-hull.jpg` | Houston's hull | 18:42, 20:22, 21:00 | The Banten Bay chart with the channel's X (no coordinates) |

**Where to look for them (download by hand):** I searched again on 15 December 2026. None of these photos are on a site this session may download from:
- **DVIDS:** "CARAT 2014 Indonesia" photos, Banten Bay, June 2014, marked public domain. Search results point to images 1416989, 1417103, 1417148 and 1417202, e.g. https://www.dvidshub.net/image/1417148/carat-2014-indonesia. One shows MDSU-1 preparing a boat for the survey dive; another shows a Navy diver at the wreck site. DVIDS is on the do-not-automate list.
- **NHHC's image gallery** (the "Dive on Houston" posts), e.g. https://usnhistory.navylive.dodlive.mil/Recent/Image-Gallery/igphoto/2002769526. It is not on this session's allowlist, and it runs on the same platform that refused us before.
- **The NHHC report itself:** "The Galloping Ghost of the Java Coast: A Cursory Site Assessment of WWII Heavy Cruiser USS Houston", on tDAR: https://core.tdar.org/document/433818. It probably holds the underwater photos (hull, dredge, hacksaw). tDAR needs a free sign-in to download, which only you can do.
- **What I checked and ruled out:** the 2014 news pages that can be reached here (Stars and Stripes, Military.com, Maritime Executive, Divernet) carry only 1940s photos, the trumpet, and the one Safeguard wreath-laying photo already in the film. None carries an underwater survey photo.

When you save one, check its credit says U.S. Navy (or "public domain" on DVIDS) before using it.

**The opening:** the six "what the divers found" lines (0:25) stay as text cards by design. If you'd rather show a photo for each find, say which, and I'll put them there as well.

## The opening: no dive video, so a sounding line

There is no 2014 dive video we can use: the Navy published stills and news stories, and no footage turned up. The opening shot (0:03–0:25) is the channel-made clip `images/made/motion/v01_sounding-line_22s.mp4` (`tools/make_motion_v02.py`):
- a sounding line drops through dark water and lands on the seabed, nearly 40 metres down, as the narration says "USS Houston";
- the channel's X marks the spot, with "USS HOUSTON (CA-30) · LOST 1 MARCH 1942 · NEARLY 40 METRES";
- the "Banten Bay, Java, Indonesia · 10 June 2014" card is on screen from the start.

It shows no diver and no wreck, and is labelled ILLUSTRATION. If Navy footage or a survey photo of the descent turns up later, it goes in straight after the clip.

The script also asks for the sound of water under the opening. There is none yet: the film has narration only.

## Archive photos already in

All of these are U.S. federal works, and each is listed with its credit in `images/source-log.csv`.

The Navy photos come from HyperWar's mirror of NHHC's Online Library (www.ibiblio.org). They are about 740 px wide, with the mirror's caption strip cropped off. Higher-resolution scans from NHHC can replace them later under the same file names. None of them is a "courtesy of" item.

| File | What |
|---|---|
| `nh53586.jpg` | Houston new, 1930 |
| `nh53588.jpg` | Houston in the early or middle 1930s (also the thumbnail picture) |
| `nh53590.jpg` | 5-inch guns in anti-aircraft practice off Chefoo, 1932–33 |
| `nh53582.jpg` | Off San Diego, October 1935, President Roosevelt aboard |
| `80-cf-21337-1.jpg` | At anchor off San Pedro, 18 April 1935 (National Archives) |
| `nh82480.jpg` | Tjilatjap, 6 February 1942, colours at half-mast. Shown whole, with its caption only. |
| `nh97916.jpg` | Captain Albert H. Rooks, about 1940 |
| `140611-N-NT265-824.jpg` | Wreath-laying aboard USNS Safeguard, 11 June 2014 (MC3 Christian Senyk). Only 400 px wide, so it's shown framed and smaller, never full screen. |

## What's honest about the charts

- **No coordinates for the wreck.** Every chart is labelled ILLUSTRATION. The Banten Bay charts have no graticule. Houston and Perth are soft circles, placed "about a mile off the coast" as NHHC puts it. The final X has no coordinates either.
- **The 1931 Pacific route** follows DANFS: New York, the Canal Zone, Hawaii, Manila. It is labelled "NOT A LOGGED TRACK".
- **Approximate positions:** the Java Sea ship lines, the Japanese advance arrows, the Timor convoy line and the Toppers Island light are all illustrations. The night chart says "POSITIONS APPROXIMATE".
- **Ship lists:** the names on the Java Sea lists (lost in 1942, gone by 2016) are a panel on the chart, not placed at wreck positions.

## Typewritten quote cards

Quotes on typewritten slips are words from Navy records, quoted exactly as in the script's fact check. The typeface is GNU FreeMono (licence in `branding/fonts/LICENSE-FreeMono.txt`).

## Before publishing

- [ ] Add the 2014 survey photos above, checking each credit, and add each one to `images/source-log.csv`.
- [ ] Check the November 2026 assessment results. If they're out, update chapters 09–10 and the pinned comment.
- [x] The four corrected lines in the film, checked by measurement (not by ear) on 15 December 2026, at 6:09 (HMAS Perth), 13:18 (2013 diver), 14:04 (USNS Safeguard) and 18:22 (HMAS Perth). In each:
  - the recogniser hears "HMAS" / "USNS" correctly;
  - loudness is within 0.6 dB of the lines around it;
  - the pauses at the joins are 0.4–0.5 s;
  - there are no clicks.
  - H1 starts with a short breath (−35 dB), as 23 of the narration's own pauses do.
- [ ] Still worth one listen by ear at those four times.
- [ ] Watch the whole film once at full screen, with captions on.
- [ ] Upload `last-sounding-v02.srt` as English captions.
- [ ] In YouTube Studio, set the end-screen elements over the two outlined boxes (from 21:40): video 01 on the left, subscribe on the right.
- [ ] Set "Altered or synthetic content" to Yes: the narration is an AI voice. There are no AI pictures.
