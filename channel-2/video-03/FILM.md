# Video 03 · the assembled film (second cut)

**What it is:** the second cut, 20:53 long, at 1920×1080 and 30 fps, with sound at −14 LUFS. It is built from:
- the narration (`voiceover-full.mp3`, 19:57),
- the script,
- the channel-made graphics in `images/made/`,
- the Library of Congress pictures in `images/archive/` (credits in `images/source-log.csv`).

**What changed from the first cut:**
- **It opens on her bow photo, with the voice at once.** There's no chapter card and no 3 seconds of silence before the first line any more. The sounding line now drops as the narration says "went under".
- **New pictures:**
  - eight more of the 1953 interiors;
  - a 1955 United States Lines poster of her at sea (labelled as a poster);
  - a 1943 government photo of a Liberty ship.
- **Close crops of the large photos** (her name on the hull, her funnels, the pier, Gibbs) are used where a photo comes back, so no picture appears more than twice. The full bow photo opens and closes the film on purpose.
- **The long text-card stretches now share their time with a picture** that fits the words.

It has 99 shots, a 3-second card before chapters 2 to 10, and a 20-second end screen from 20:33.

## Files

- **`voiceover-full.mp3`:** the narration as recorded. I checked it line by line against the script: no lines missing or doubled, and the hard names (Okaloosa, Tuzla, Sevastopol, Riband, Dalí, Lenfest, Gibbs, Manning) are spoken right.
- **`voiceover-timing.json`:** speech timings, used to time every shot. I corrected seven words the recogniser misheard: "sink her", "maiden voyage", "Crew wages", "Departure dates", "Oriskany", "at sea", "Tuzla". I also removed a false "(buzzer)" at 0:33, which is silence in the recording.
- **The film:** too big for git, so it's sent to you directly. Its captions and shot list are kept here:
  - `last-sounding-v03.srt` (captions, built from the script's text, so names are spelled right);
  - `last-sounding-v03_shot-list.md` (film times, gaps included).
- **Not recorded:** the mid-film subscribe line and the closing comment question aren't in the narration. They are on screen only: the subscribe card at about 10:04 and the question on the end screen. That's fine as is; record them only if you want them spoken.

## Rebuilding

```bash
python3 channel-2/tools/make_maps_v03.py NATURAL_EARTH_DIR channel-2/video-03/images/made
python3 channel-2/tools/make_cards_v03.py channel-2/video-03/images/made
python3 channel-2/tools/make_motion_v03.py channel-2/video-03/images/made
python3 channel-2/tools/assemble_video.py VOICE.wav channel-2/video-03/voiceover-timing.json WORK_DIR OUT.mp4 --video=video-03
```

- **Which picture goes with which note:** `tools/shots_v03.py`.
- **Small 1953 interior photos:** the Gottscho-Schleisner scans are only about 536 px wide, so they are shown framed on the dark background, not stretched to full screen.

## Photos still to add (by hand)

None of these could be downloaded here: DVIDS is on the do-not-automate list, and navy.mil isn't reachable from this session. To add one, save it into `images/archive/` under the name below and run the assembly again. Sending it here in the chat works too. Check each credit first: it must say U.S. Navy, or "public domain" on DVIDS.

| Save as | What it shows | Where | Used until it's added |
|---|---|---|---|
| `dvids-7524091.jpg` | The ship at Norfolk Naval Shipyard, November 1952 (DVIDS images 7524091–7524095, from the shipyard's "Our Yard History: Docking the Liner SS United States") | 2:34 | The Newport News chart |
| `dvids-7524093.jpg` | Her hull in Dry Dock 8, 28 November 1952 | 5:08 | The dry-dock text card |
| `navy-oriskany-2006.jpg` | The carrier Oriskany going down off Pensacola, 17 May 2006 (U.S. Navy) | 18:10 | The Oriskany card and the Pensacola–Destin chart |

**Where to look:**
- https://www.dvidshub.net/image/7524091 to 7524095, and the article https://www.dvidshub.net/news/433766.
- For the Oriskany, search DVIDS or navy.mil for "Oriskany reef 2006".

At 5:08 the narration says "The shipyard's photographs from that week show her out of the water…". Until the DVIDS photo is in, that line plays over a text card. That's honest, but the dry-dock photo is the one most worth adding.

## Honesty notes

- **Every chart is labelled ILLUSTRATION.** None shows the reef's exact position: the reef and the Oriskany are drawn as soft circles, not points.
- **Routes:** the Delaware River and tow-to-Mobile routes are drawn along open water, but they are not the tugs' tracks.
- **The opening sounding line and the depth diagram** show only a line, a depth scale and the seabed at about 180 ft (top deck about 57–60 ft). No wreck and no diver are drawn.
- **Footage:** there is no footage of the sinking in the film. News and TV footage isn't allowed, and no federal photos of the sinking were found. If the Coast Guard or DVIDS publishes some, it can replace the opening sounding line.
- **Thumbnail:** a real 2012 HAER photo of her bow, not an AI picture of the wreck.
