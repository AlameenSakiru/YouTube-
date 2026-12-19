# Video 04 · the assembled film

**What it is:** the first cut, 14:45 long, at 1920×1080 and 30 fps, with sound at about −14 LUFS (−14.8 measured). It is built from:
- the narration (`voiceover-full.mp3`, 13:47);
- the script;
- the channel-made maps, diagrams and cards in `images/made/`;
- one public-domain U.S. Navy photo, USS Houston (NHHC NH 53586), in `images/archive/` (credit in `images/source-log.csv`).

It has 98 shots and a 3-second card before chapters 2 to 10. The film opens straight on the sounding line with the voice: no card, no silence. A 20-second end screen runs from 14:25.

**Length:** 14:45, shorter than the 17 minutes planned, because the recording runs at about 170 words a minute. That's inside the brief's 14–17 minutes. Nothing was padded to stretch it.

## The recording

I checked the recording against the script line by line.

**One line is missing:** "But why would anyone go to that much trouble?" (end of chapter 06). There's less than a second between "…out in the open." and "The simplest answer is metal." So that no re-record was needed:
- the line is taken out of `script.md`, so the captions match what is said;
- the question is now the title on the chapter 07 card, so it shows on screen in the 4 seconds of silence before "The simplest answer is metal."
- the chapter 07 name is now "Why go to that much trouble?" in the script, the card and the YouTube chapters.

To have it spoken, record that one line in ElevenLabs and send it. It can be spliced in, and the film rebuilt.

**Everything else is there, in order.** The recogniser wrote some names its own way (Derrita, Dorman, Hamas Perth). That doesn't touch the captions, which use the script's text, so names are spelled right. I can't hear how the names are pronounced, so give them a quick listen before upload: De Ruyter (first at 0:33) and Doorman (first at 2:17).

## Files

- **`voiceover-full.mp3`:** the narration as recorded.
- **`voiceover-timing.json`:** speech timings, used to time every shot. One correction: the recogniser cut "And the Dutch" off the first line of chapter 08 and heard "Cruises weren't the only ones." The line's text and start (9:23 in the recording) are corrected, so the chapter 08 card comes before it.
- **The film:** too big for git, so it's sent to you directly. Its captions and shot list are kept here:
  - `last-sounding-v04.srt` (captions, built from the script's text);
  - `last-sounding-v04_shot-list.md` (film times, gaps included).

## Timing fixes made with the recording

- **The opening clip** is re-timed to the real voice (`v01_sounding-line_14s.mp4`, 14 s). The line reaches the seabed as the narration says "more than sixty metres down" (about 12 s).
- **The assembler's line matcher** (`tools/assemble_video.py`) now anchors each line on the first word it actually recognises. Before, a line the recogniser half-misheard could be timed a few words early. In this film that had put the first [PAUSE] inside "But now, — they were gone." All 18 inserted silences are now checked against the audio and fall in real silence.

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
