# Video 9 voiceover: choosing a female narrator (handoff for a new session)

The user wants to try a female voice for video 9. This note is for a fresh session started after the user has saved their ai33 key in this environment's settings (Network secrets, host `api.ai33.pro`, header `xi-api-key`). **Never print, echo or paste the key.** Send the header with a dummy value (`xi-api-key: proxy`); the proxy swaps in the real key.

## Steps

1. List the voices: `python3 tools/voice/ai33_tts.py voices` (or `GET https://api.ai33.pro/v3/voices`). Keep only female voices and read each one's labels and description.
2. Shortlist three to five that fit a documentary narrator: American accent, calm, warm, a little low, described as narration, documentary, audiobook or storytelling. Not "social media", "advert", "character" or "ASMR".
3. Tell the user the shortlist with each voice's own description, and ask before spending any credits.
4. With the user's go-ahead, make **section 1 only** with each shortlisted voice (`make 9 --voice-id ID --only 1`, output to a separate folder per voice so nothing is overwritten) at speed 0.95, and send the files. The text-to-speech path in the tool is unconfirmed: check it against ai33's docs first (see `video-08/voice-api-handoff.md`).
5. The user chooses by ear. Claude cannot hear audio; it can only check words and names with `tools/align-voice.py` (Munising, Klump, Mysis, sculpin, burbot, siscowet, kiyi, Sitar, Drebert, Melnick, Blanchard, hydra).
6. Make sections 2 to 11 with the chosen voice, check the names, commit `video-09/voice/01.mp3` to `11.mp3`, and update the `voice` line in `video-09/voiceover-sections.json` and the narrator note in `research/channel-safety-rules.md`.
