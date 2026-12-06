# Video 10 voice

- `full.mp3`: the user's single recording, received 6 December 2026, 847.75 s (14:08), 44.1 kHz stereo MP3 at 128 kb/s. About 168 words a minute.
- Checked against the script with pocketsphinx (`split10.py` in the session scratchpad): every section is present and in order. Section starts (s): 0.2, 52.2, 132.3, 167.3, 217.7, 278.9, 328.6, 416.4, 515.7, 631.1, 719.6, 807.3.

## Two stretches where the voice tool spoke its own sentence instead of the script

The recogniser heard "Well hello there, it's good to be back with you tonight" (not in the script) repeated:

| Where | What is missing | Cut out | Replacement asked for |
|---|---|---|---|
| 621.2 to 628.7 s (section 9, after the Atlas line) | "But in all those hundred square miles of the twenty seventeen survey," (the sentence then resumes correctly at "there was no sign of the Ironton") | 621.4 to 630.6 s | "But in all those hundred square miles of the twenty seventeen survey, there was no sign of the Ironton." |
| 782.1 to 803.1 s (section 11, right after Parry's quote) | "A hundred and twenty-five years later, the camera showed exactly what he had described. NOAA put it simply: a lifeboat that could have saved five men." | 782.4 to 803.4 s | the same two sentences |

If the replacements do not come, the fallback is to cut both stretches: the first then reads "...pinned comment. There was no sign of the Ironton.", and the second is covered by the NOAA quote card shown with a silent pause.

## Length

At 168 words a minute the voice is faster than past videos. Video 10 must be at least 15:00, so the edit adds a little more pause at the big moments and, if needed, slows the voice by 2 to 3 percent (not noticeable).

## Fixed (6 December 2026)

The user sent the two replacement clips (`fix-a.mp3`, 6.8 s; `fix-b.mp3`, 10.0 s), same voice, same loudness (mean -17 dB against -16.7 dB). Both transcribe as the script.

Spliced: full.mp3 0 to 621.5 s, then fix-a, then full.mp3 630.8 to 782.4 s, then fix-b, then full.mp3 from 803.4 s. The result (`fixed.wav`, not kept in git; rebuild with the ffmpeg command in the session log) is 834.13 s (13:54). Both joins were transcribed again and read cleanly.

Sections, cut in the silences before each section's first word (s): 0, 51.91, 131.57, 167.03, 217.40, 278.26, 328.42, 415.99, 515.06, 628.29, 716.36, 793.63, 834.13. Files `01.mp3` to `12.mp3` (192 kb/s). Word timings: `word-timings.json` (`tools/align-voice.py`, 83 to 89 percent of words aligned per section; the rest are filled in between).

Length: 13:54 of voice. To reach at least 15:00 the edit needs about 50 to 60 extra seconds: the usual dramatic pauses and end screen (about 30 s in video 9) plus longer pauses at the big moments and a slowdown of about 2 to 3 percent.

## Slowed by 4% for the edit (6 December 2026)

`01.mp3` to `12.mp3` are now the sections slowed by 4% (ffmpeg `rubberband=tempo=0.96:pitchq=quality`, pitch unchanged), cut from `fixed.wav` at the same points. The voice runs 869.3 s (14:29), about 161 words a minute, close to past videos (147 to 157). The section files at the original speed are in `original/`, with their word timings; `word-timings.json` is the same alignment with every time divided by 0.96.

Rebuild a section (n from 1 to 12, cut points above): `ffmpeg -i fixed.wav -af "atrim=START:END,asetpts=N/SR/TB,rubberband=tempo=0.96:pitchq=quality" -ar 48000 -c:a libmp3lame -b:a 192k NN.mp3`. Put the trim inside the filter, before the slowdown: an `-ss`/`-to` on the output trims after it and undoes the slowdown.

With the pauses in `../edit_config.py` (about 42 s, the longest at the lifeboat) and a 20 s end screen, the edit is 15:26.
