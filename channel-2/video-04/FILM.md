# Video 04 · the assembled film

**What it is:** the second cut, 14:45 long, at 1920×1080 and 30 fps, with sound at about −14 LUFS (−14.8 measured). It is built from:
- the narration (`voiceover-full.mp3`, 13:47 as recorded, 13:46 after one cut, below);
- the script;
- the channel-made maps, diagrams and cards in `images/made/`;
- one public-domain U.S. Navy photo, USS Houston (NHHC NH 53586), in `images/archive/` (credit in `images/source-log.csv`). It appears twice: in chapter 03 as one of the American ships in Doorman's force, and in chapter 08.

It has 98 shots and a 3-second card before chapters 2 to 10. The film opens straight on the sounding line with the voice: no card, no silence. A 20-second end screen runs from 14:25.

**Length:** 14:45, shorter than the 17 minutes planned, because the recording runs at about 170 words a minute. That's inside the brief's 14–17 minutes. Nothing was padded to stretch it.

## The recording

I checked the recording against the script line by line.

**One line is missing:** "But why would anyone go to that much trouble?" (end of chapter 06). There's less than a second between "…out in the open." and "The simplest answer is metal." So that no re-record was needed:
- the line is taken out of `script.md`, so the captions match what is said;
- the question is now the title on the chapter 07 card, so it shows on screen in the 4 seconds of silence before "The simplest answer is metal."
- the chapter 07 name is now "Why go to that much trouble?" in the script, the card and the YouTube chapters.

To have it spoken, record that one line in ElevenLabs and send it. It can be spliced in, and the film rebuilt.

**"HMAS" was read as "Hamas".** In "the Australian cruiser HMAS Perth in 2017", the voice said the word "Hamas", not the letters H-M-A-S. The recogniser heard "Hamas" both in the full recording and in the clip on its own. That word is cut out (623.93–624.50 s in the recording, with a 40 ms gap left), so the line now says "the Australian cruiser Perth in 2017". The recogniser hears the edited line as exactly that. The script and captions say the same. The on-screen card still reads HMAS PERTH, which is correct.

**The other names are fine.** The recogniser wrote De Ruyter as "Deriter", "De Reuter" and "Derrita", which fits the usual English "de RYE-ter". It wrote Karel Doorman as "Carol Dorman", Kortenaer as "Kortenar", and "ship's bells" as "ship spells". These are its own spellings and don't affect the captions, which use the script's text. A "buzz" it heard at 13:14 disappears when that clip is transcribed on its own, so it's not in the audio. Still worth a quick listen to De Ruyter (first at 0:33) and Doorman (first at 2:17) before upload.

## Files

- **`voiceover-full.mp3`:** the narration with "Hamas" cut out. The untouched recording is in git history (commit d182d06).
- **`voiceover-timing.json`:** speech timings, used to time every shot. One correction: the recogniser cut "And the Dutch" off the first line of chapter 08 and heard "Cruises weren't the only ones." The line's text and start (9:23 in the recording) are corrected, so the chapter 08 card comes before it.
- **The film:** too big for git, so it's sent to you directly. Its captions and shot list are kept here:
  - `last-sounding-v04.srt` (captions, built from the script's text);
  - `last-sounding-v04_shot-list.md` (film times, gaps included).

## Timing fixes made with the recording

- **The opening clip** is re-timed to the real voice (`v01_sounding-line_14s.mp4`, 14 s). The line reaches the seabed as the narration says "more than sixty metres down" (about 12 s).
- **The assembler's line matcher** (`tools/assemble_video.py`) now anchors each line on the first word it actually recognises. Before, a line the recogniser half-misheard could be timed a few words early. In this film that had put the first [PAUSE] inside "But now, — they were gone." All 18 inserted silences are now checked against the audio and fall in real silence, before and after the "Hamas" cut.

## Photos (why there are so few)

About 86% of the film is cards and drawings, against 58% in film 03. That's the cost of "nothing that needs permission".
- **Australian War Memorial: not used.** It has good photos of De Ruyter, Java, Perth, Exeter, Electra and HMS Prince of Wales, marked "Copyright expired – public domain". But its terms say its conditions for commercial use apply to public-domain works too, and it charges a fee. A monetised film is commercial use. This matches the channel's earlier research note ("Not AWM").
- **U.S. Navy (NHHC) photos: allowed, but not reachable from this session.** They are U.S. government works with no conditions. history.navy.mil is blocked here, and this session can't switch to the "YouTube-" environment that allows it (Settings refuses the switch because that environment's host list is too long to show).

**To add real ship photos (optional, about 10 minutes by hand):** open each page below in a browser. Check that the credit says "U.S. Naval History and Heritage Command Photograph", download the largest size, save it under the name given, and send the files in the chat. I'll put them in and rebuild (about 20 minutes).

| Save as | What it shows | Page | Where it goes |
|---|---|---|---|
| `nh80900.jpg` | De Ruyter, Netherlands East Indies, about 1939 | https://www.history.navy.mil/content/history/nhhc/our-collections/photography/numerical-list-of-images/nhhc-series/nh-series/NH-80000/NH-80900.html | 0:32 (before the sonar groove), 2:40 (the battle), 13:27 (the ending) |
| `nh57860.jpg` | HMAS Perth, Gatun Lake, Panama Canal, 2 March 1940 | https://www.history.navy.mil/content/history/nhhc/our-collections/photography/numerical-list-of-images/nhhc-series/nh-series/NH-57000/NH-57860.html | 2:25 (Doorman's force), 10:44 (Banten Bay) |
| `nh60813.jpg` | HMS Exeter, Balboa, Panama Canal Zone, 24 April 1934 | https://www.history.navy.mil/our-collections/photography/numerical-list-of-images/nhhc-series/nh-series/NH-60000/NH-60813.html | 9:51 (Exeter and Encounter) |

No NHHC photo of Java was found with a confirmed NH number.

## How it was checked

There is no person's ear in this check, so watch it once yourself before upload. What was checked:
- **Every picture:** one frame from the middle of each of the 137 pictures in the 98 shots, looked at in order. Each label, card and chapter title matches its line.
- **The sound:** the finished film's audio was transcribed again and compared with the script word by word. 96% of words match. The rest are the recogniser's spellings ("O16 K17", "multi beam"). No line is missing or doubled. "Hamas" is gone.
- **The file:** no black frames except the half-second fade-in, no frozen stretches, loudness −14.8 LUFS, peaks at −4.1 dB.

## Rebuilding

```bash
python3 channel-2/tools/make_maps_v04.py NATURAL_EARTH_DIR channel-2/video-04/images/made
python3 channel-2/tools/make_cards_v04.py channel-2/video-04/images/made
python3 channel-2/tools/make_motion_v04.py channel-2/video-04/images/made
python3 channel-2/tools/assemble_video.py VOICE.wav channel-2/video-04/voiceover-timing.json WORK_DIR OUT.mp4 --video=video-04
```

- **Which picture goes with which note:** `tools/shots_v04.py`.
- **Thumbnail:** `tools/thumb_v04.py` writes `thumbnail.jpg`.

## Honesty notes

- **Every map and drawing is labelled** ILLUSTRATION, DIAGRAM or RECONSTRUCTION. No map shows an exact wreck position: wreck areas are soft circles.
- **The opening sounding line** shows only a line, a depth scale in metres and the seabed at more than 60 m. No wreck and no diver are drawn.
- **The sonar pictures and seabed scenes are drawings** made from the published descriptions. They are not the survey's own images.
- **No footage.** The film uses no video from the 2016 expedition, the 2002 or 2008 dives, or TV news. Everything is channel-made, plus the one U.S. Navy photo.
- **Chuan Hong 68** is shown only as an example of the method. The narration says plainly that it isn't linked to De Ruyter or Java.
- **Who did it:** no one has been named, charged or convicted. Checked again on 19 December 2026. The film says so.
- **Thumbnail:** "UP TO 95% GONE" matches the official figure (5–15% left of the three wrecks). The picture is a drawing, not an AI picture of the wreck.
