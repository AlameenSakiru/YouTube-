# Video 02 · lines to re-record · done 14 December 2026

Checked 14 December 2026 against `voiceover-full.mp3` (20:52), by machine transcription and by timing.

The voice read "HMAS" and "USNS" as words. The transcription heard "Hamas Perth" three times and "Uson Safeguard" once. The timing agrees: the word lasts about half a second, too short for four letters. Re-record these four sentences with the letters spelled out, in the same voice and settings. Name the files as shown.

| File | At | Paste this into ElevenLabs |
|---|---|---|
| h1.mp3 | 5:56 | With her was the Australian light cruiser H M A S Perth. |
| h2.mp3 | 12:49 | In twenty thirteen, a diver from Australia, with family ties to H M A S Perth, went down to Houston and brought up several things, including a trumpet. |
| h3.mp3 | 13:30 | Working from the rescue and salvage ship U S N S Safeguard. |
| h4.mp3 | 17:43 | Then there's H M A S Perth, lying not far from Houston in the same bay. |

Everything else matched the script. Names the transcription spelled oddly (Banten, Tjilatjap, Toppers Island, Mogami, De Ruyter, Kortenaer, Evertsen) are within the range the transcriber gets wrong on its own. Listen to them once when the film is built.

## Done

All four clips were checked by transcription ("H M A S Perth", "U S N S Safeguard" read as letters) and spliced into the narration with `channel-2/tools/splice_voice.py`, using the spans in `edits.json` (times on the original recording). Each clip was levelled to the narration's loudness. Each join keeps a natural pause of 0.4 to 0.5 seconds.

- `voiceover-full.mp3` is now the corrected narration: 20:57 (1257.35 s), up from 20:52.
- The original recording is in git history, commit a0d80f0.
