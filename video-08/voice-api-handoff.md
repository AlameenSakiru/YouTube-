# Making the video 8 voiceover through the ai33 API

This note is for a fresh session that has the user's ai33 key saved as a network secret. **Never print, echo or paste the key.** The proxy adds it to requests to `api.ai33.pro` in the `xi-api-key` header, so send that header with a dummy value, for example `xi-api-key: proxy`.

## What to make

- Text: `video-08/voiceover-sections.json`, `sections[i].paras` joined with blank lines. Section 1 becomes `01.mp3`, and so on up to `09.mp3`.
- Output folder: `video-08/voice/`.
- Voice: the same voice as videos 1 to 7, **Sawyer (Midnight Storyteller)**. Find its ID with `GET https://api.ai33.pro/v3/voices`, then confirm the name with the user before generating.
- Settings, from the user's ai33 web app screenshot (3 Dec): voice **Sawyer - Midnight Storyteller** (ElevenLabs), **speed 0.95** (the tool's default), pronunciation dictionary **None**, quality **High quality**, export transcript off. Not shown: the model behind "High quality" and the "AI controls settings" panel (stability, similarity, style). Ask the user for that panel; until then the tool uses ElevenLabs' defaults (0.5 / 0.75 / 0).
- Endpoint: the text-to-speech section of the ai33 docs. The part the user pasted covered only dubbing, speech-to-text, sound effects, voice changer and voice isolate. Ask the user for the text-to-speech section; don't guess.

## The tool

`tools/voice/ai33_tts.py` does all of this. It was tested against a fake server, not yet against ai33 itself. The text-to-speech path and the task path are guesses (`--tts-path`, `--task-path`): check them against ai33's text-to-speech docs first. Also check whether that path wants the `elevenlabs_`-prefixed voice ID from `/v3/voices` or the plain ElevenLabs ID.

```
python3 tools/voice/ai33_tts.py voices --search sawyer
python3 tools/voice/ai33_tts.py make 8 --voice-id ID --dry-run
python3 tools/voice/ai33_tts.py make 8 --voice-id ID --only 1 [--stability .. --similarity .. --style .. --speed .. --model ..]
python3 tools/voice/ai33_tts.py make 8 --voice-id ID
python3 tools/voice/ai33_tts.py make 8 --voice-id ID --only 5 --force --respell Goderich
```

## Steps

1. Make `01.mp3` only and send it to the user. Ask them to compare it with video 7's `video-07/voice/01.mp3` before making the rest.
2. Make `02.mp3` to `09.mp3`, one request per section, and poll each task until it finishes.
3. Run `python3 tools/align-voice.py` for video 8 and check that these words matched: Goderich, Retsof, Painesville, Fairport Harbor, Devonian, dolomite (see `pron` in the sections file). If one did not match, listen to it, respell it as the `pron` table shows, and redo that section only.
4. Commit the mp3s and push to branch `ccr-40348e87-m37waw`. The main session then carries on with the shot plan and the edit.
