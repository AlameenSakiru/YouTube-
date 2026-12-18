# Last Sounding narrator: ElevenLabs voice design prompt

Use this once to create the channel's voice in ElevenLabs (Voices → Add a new voice → Voice Design), then keep that same voice for every Last Sounding film.

**It must sound clearly different from Great Lakes Files.** GLF uses an American male: a deep, gravelly, Upper Midwest baritone (see `docs/10-voice-design-prompt.md`), and used Sawyer before that. Last Sounding uses a British male, with a lighter and more precise sound and a different rhythm. That keeps the two channels from looking like one network to YouTube or to viewers.

## Prompt (paste into "Describe the voice")

```
A measured British male narrator in his mid-fifties, with a clear, warm mid-range baritone and a neutral southern English accent. He tells true stories about ships and the sea like a museum curator walking you through an archive late in the evening: precise, unhurried and quietly serious, with restrained emotion and a hint of wonder, never dramatic, never salesy, never like a movie trailer. Even pace with natural pauses at full stops, crisp consonants, soft breaths, a slight lift at the end of a question. Studio-quality recording in a dry, quiet room: no music, no background noise, no echo.
```

## Preview text (paste into the preview box)

It uses the real opening and the hardest names, so you hear them before you commit to the voice.

```
On the fourteenth of April, nineteen twenty-four, a piece of wood washed up at Rest Bay, near Porthcawl, on the coast of South Wales. Fixed to it was a small brass plate. It came from the United States Coast Guard cutter Tampa, sunk by the German submarine U B ninety-one under Kapitänleutnant Wolf Hans Hertwig. Her wreck lies about fifty miles off Newquay, Cornwall.
```

## Choosing the voice

1. Generate three previews. Then regenerate each two or three times, because Voice Design gives a different result every time.
2. Keep the one that sounds like a person telling you something true, not announcing it. Reject anything breathy, theatrical or "trailer".
3. Check that it says these correctly:
   - Porthcawl: porth-COWL
   - Newquay: NEW-key
   - Hertwig: HAIRT-vig
   - Kapitänleutnant: kap-ee-TAIN-loyt-nant
4. Save it with the name **Last Sounding Narrator**. Use only that voice from now on.

## Settings for every film

| Setting | Value | Why |
|---|---|---|
| Model | Eleven Multilingual v2 | The steadiest for long narration. Eleven v3 is more expressive but drifts more between sections. |
| Stability | 55% | High enough that all 10 sections sound like one person |
| Similarity | 75% | Keeps the designed voice's character |
| Style exaggeration | 0% | The facts carry the drama |
| Speaker boost | On | Clearer voice |
| Speed | 0.92 | About 150 words a minute, a documentary pace |
| Output | MP3, 44.1 kHz, 192 kbps or better | Best quality for the edit |

## Recording tips

- Generate one section at a time from `video-01/voiceover-script.docx`. Paste only the shaded text.
- If one word is wrong, fix its spelling with the doc's "Words to listen for" table and regenerate that paragraph only.
- Don't add pause tags or sound effects. Pauses, sea sounds and music are added in the edit.
- Name the files 01.mp3 to 10.mp3 and put them in `channel-2/video-01/voice/`.

## Rules

- Never describe or imitate a real, named person's voice.
- The channel's About section and every video description say the narration is an AI-generated voice. Never present the narrator as a human historian.
