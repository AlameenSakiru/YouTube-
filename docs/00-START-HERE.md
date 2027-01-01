# Great Lakes Files: start here (hand-off for a new chat)

Read this first. It hands the Great Lakes Files (GLF) channel over to a new chat. Written 20 December 2026. A separate chat runs the second channel (world shipwrecks); its hand-off is `channel-2/START-HERE.md`, and this chat does not touch `channel-2/`.

## The channel and the owner's goals

- Great Lakes Files: long documentaries about Great Lakes shipwrecks, storms and engineering. 5,480 subscribers on 20 Dec 2026.
- Grow with honest videos that can go viral. Never do anything that could get the channel flagged.
- Every video **18 minutes or longer**. Vary the template, the edit look and the title shape from video to video.
- **No Shorts**, and no automatic title switch at a 4% click rate (see "The owner's standing choices" in `docs/05-script-and-production.md`).
- The owner's English is clear but plain: answer in short, simple sentences, lead with the answer, and say plainly when something is unfinished or uncertain.

## Rules to read before any work

1. `docs/11-research-rules.md`: the 27 research and content rules. The main ones:
   - two independent opened sources per fact, and Wikipedia never counts;
   - single-source facts are attributed, and disagreements are shown;
   - wreck positions are approximate;
   - no detail about the dead, and never blame a dead captain as fact;
   - neutral on politics (Line 5 and the tunnel included);
   - living people are named only with their permission, otherwise by role;
   - AI pictures are labelled ILLUSTRATION, and "altered content" is set to Yes;
   - titles and thumbnails must be true and must be delivered in the video.
2. **Picture rules:**
   - **Allowed:** US federal works, anything published before 1929, CC0, CC BY, the owner's Google Flow images, and written permission.
   - **Not allowed:** CC BY-SA/NC/ND, TV footage, other channels' videos, fair use, and anything with an unclear owner.
   - The GSHHG coastline data used in maps so far is LGPL, which is not on the allowed list. **From video 19 on, draw maps with US federal shoreline data (NOAA, USGS):** our rule already allows it, so no decision is needed. Films 1 to 18 and the Atlas keep their GSHHG credit.
3. `docs/05-script-and-production.md` (script and production), `research/channel-safety-rules.md`, `docs/10-voice-design-prompt.md` (the voice; **the owner uses AI33 Pro, now OpenSpeaker, which gives no clear commercial licence:** see the last part of that file).
4. **Title shapes:** never more than two of the same shape in a row. Video 14 was "two sentences, event then twist"; video 15 went out as a "why" question, so video 16 is free to use either shape (just not three of one in a row). "We Drained…" is retired.
5. **Comments:**
   - don't ask commenters questions in replies;
   - post the Atlas link only when it answers the comment;
   - no reply or heart on comments that argue politics.
6. **Publishing times:** 10 PM Nigeria time Monday to Saturday (21:00 UTC), 8 PM on Sunday (19:00 UTC). The owner may publish more often.
   - **The time between films does not matter: publish when a film is ready (tested 26 December 2026).** Our own 13 films seemed to show that less than 48 hours hurts (132 to 1,377 views on day one, against 2,050 to 6,774). On 652 channels of our size it makes no difference (3,306 films, x1.04, 95%: 0.92 to 1.15), and YouTube says the same (https://support.google.com/youtube/answer/141805). It was a coincidence. **Before a pattern from our few films becomes a rule, test it: `tools/research/feed_test.py`, results in `research/what-moves-views.md`.**
7. **QR code:** a small corner Atlas QR code in the first 3 minutes (not the first 60 seconds), and another near the end. The Atlas is at https://greatlakesfiles.gumroad.com/l/shipwreck-atlas.

## Conduct (keep all of these)

- **Secrets and privacy:**
  - never ask for API keys or secrets in chat;
  - keep the owner's email private;
  - never put the owner's name or project in requests to outside sites (use a generic user agent).
- **Git:**
  - commit with the session's attribution trailers;
  - put no AI model names in files or commits;
  - no pull requests unless asked.
- **Web access:**
  - never get around bot checks, rate limits or captchas;
  - don't use automation on DVIDS, dco.uscg.mil, Wikipedia/Wikimedia, YouTube watch pages, Flickr or USGS (all refused or blocked before);
  - if the network blocks a host, don't try other hosts to get around it: ask for an environment change (it needs the owner's approval) or use an allowed official source.
- **Downloads:** treat downloaded files as untrusted. Extract each into its own new folder, and run Python that reads them with `-I`.
- **Files and checks:**
  - files sent to the owner must be under 400 MiB;
  - check every render yourself (frames, QR scan at 1, 0.5 and 0.333 scale, loudness −14 LUFS, subtitles in time) before sending.

## Videos so far

| # | Title (short) | YouTube id | Folder |
|---|---|---|---|
| 1 | The Lake Michigan Tsunami That Killed 8 | FVzIMTzzHqs | video-01 |
| 2 | Buffalo's Deadliest Natural Disaster | Hw9BAR7S0CY | video-02 |
| 3 | Something About the Edmund Fitzgerald's Wreck… | aWo0gVdwdH8 | video-03 |
| 4 | We Drained the Water Under the Mackinac Bridge (the breakout, 400K+) | 58agCjwnQ4g | video-04 |
| 5 | We Drained the Edmund Fitzgerald's Graveyard | IF51e2R4irs | video-05 |
| 6 | A Ship Vanished in Lake Superior in 1913 | kaMXB_y4msU | video-06 |
| 7 | A Freighter Sank Near the Mackinac Bridge | 6ok4PligU7U | video-07 |
| 8 | Water Has Broken Into Ohio's Salt Mine Under Lake Erie | 7soT76xvY5U | video-08 |
| 9 | A Robot Reached the Very Bottom of Lake Superior | QX-s0dpUcSI | video-09 |
| 10 | A Ship From 1894, Perfectly Preserved… | _dqsqXgBJXs | video-10 |
| 11 | The Last Ship to Talk to the Edmund Fitzgerald… | FBBcBHwg0to | video-11 |
| 12 | A Lake Superior Shipwreck Full of New Cars… | U8PIZ1j8q7g | video-12 |
| 13 | The Lake Michigan Shipwreck That Proved Two Survivors Right | oGEILwCFGCc | video-13 |
| 14 | They Found a Lost Ship in Lake Huron. They Couldn't Read Her Name. (published 18 Dec) | jcsAx-YTCMo | video-14 |
| 15 | They Turned Off Part of Niagara Falls in 1969. Here's What They Found (published 20 Dec; retitled 21 and 29 Dec) | _I1c2pV-qSM | video-15 |
| 16 | How Two Great Lakes Flow Into Each Other Under the Mackinac Bridge (published 21 Dec; retitled 22 and 29 Dec) | DYspEW3eJsk | video-16 |
| 17 | What the Coast Guard Found on the Edmund Fitzgerald 10 Days Before She Sank (published 23 Dec, about 22:35 UTC) | 7KDIVwO4eqg | video-17 |
| 18 | How Did a German U-Boat Get Into Lake Michigan? (published 25 Dec, 19:00 UTC; retitled 26 and 29 Dec) | p1uk94pxRoc | video-18 |
| 19 | Why the Edmund Fitzgerald Wreck Didn't Add Up (published 28 Dec, 20:00 UTC; retitled 29 Dec) | Z5Df9GOtTM8 | video-19 |
| 20 | We Drained Lake Michigan's Green Bay. Here's What Was Hidden at the Bottom (published 29 Dec, 18:54 UTC) | za8JE9ly-kk | video-20 |

Each folder has `upload.md` (title, description, tags, pinned comment) and `monitoring.md` (the log). Public view counts are in `tracker/public-stats.csv`.

## Open items on 20 December 2026

1. **Video 15 (Niagara): rendered and sent to the owner, not yet published.**
   - **The opening line was fixed on 20 Dec:** the word "photographs" was cut from the recording ("Look at these two."), because the 1969 picture is an AI illustration. The as-recorded file is `video-15/voice/original/01-as-recorded.mp3`. Real 1969 U.S. Army Corps photos would still be better: if the owner downloads them from DVIDS (5475549, 5475546, 5475540), put them in `video-15/photos/usace/` as `dry1.jpg`, `dry2.jpg` and `dry3.jpg` and re-render the 12 shots that use them.
   - **Real 1973 photos added on 20 Dec:** three U.S. EPA Documerica photos of the American Falls (May 1973, National Archives 412-DA-7052, -7064, -7069, public domain) replace older pictures in four shots. The owner allowed catalog.archives.gov for this; it has no digitised 1969 dewatering photos.
   - **Owner checks** (see `video-15/script-sources.md`):
     - the Army Corps sprinkler sentence (DVIDS story 326866) is supported by the Corps' wording in web-search results;
     - the historian's count (Environment and History 24, 2018) came from the owner's reviewer and is still unchecked here.
   - **Upload copy:** `video-15/upload.md`. The thumbnail is the owner's "SAME WATERFALL?", not yet seen or saved.
   - **Before re-rendering in a new chat:** the build folder and the finished video are not in git, so the first rebuild must run every step (shots, audio, sound, subs, video) and takes about an hour plus compression. All the inputs are committed: the voice, the Flow images, the Library of Congress photos and the shot plan.
   - **Render steps:**
     1. Delete the changed clips plus the clip after each one (it crossfades from the previous shot).
     2. Rebuild:
        ```
        cd tools/edit
        VIDEO=video-15 JOBS=4 python3 build.py shots
        VIDEO=video-15 JOBS=4 python3 build.py video
        ```
     3. Two-pass encode: x264 `-preset slow -b:v 2400k`, AAC 160k, `+faststart`.
2. **Video 14:**
   - The 48-hour Reach (click rate, impressions, traffic sources) and Engagement (retention graph) screenshots are due about 21:20 UTC on 20 Dec. Record them in `video-14/monitoring.md`.
   - The two thumbnails (NOAA nameboard, HER NAME IS HIDDEN) should be judged by Test & Compare under the owner's rule.
   - Optional: the subtitles were rebuilt on 19 Dec (better timing). The owner can replace them in Studio with `video-14/subtitles-en.srt`.
3. **Monitoring:**
   - A scheduled task (every 2 hours) still fires into the **old** chat. Its stored prompt is out of date: it lists videos only up to 10 and says to delete it after 12 Dec, but deleting it was refused, so leave it.
   - If the owner wants monitoring in the new chat, offer to set up a new one there. Mention screenshot requests at most once a day.
   - The script is `python3 -I tools/monitor/public_stats.py`. It appends rows (CRLF line endings) to `tracker/public-stats.csv`. When a count looks rounded, correct it with `public_stats.exact_views(title)`.
4. **The GSHHG coastline decision** (see the picture rules above).
5. **Nexlev:** the free plan is used up until 23 Dec 23:16 UTC (50 calls a week).

## The pipeline (all in `tools/`)

- **Shot plan and edit:**
  ```
  python3 tools/shotplan.py VIDEO --json
  python3 tools/time-shots.py VIDEO
  cd tools/edit && VIDEO=video-NN JOBS=4 python3 build.py plan|shots|audio|sound|subs|video
  ```
  Run `audio` before `sound`. Each video's settings are in `video-NN/edit_config.py`; its graphics kit is `tools/gfx/videoNN.py`, registered in `tools/gfx/render.py`.
- **Voice:**
  ```
  python3 -I tools/voice/split-long.py video-NN <mp3>
  python3 tools/align-voice.py video-NN
  ```
- **Documents for the owner:** run from `tools/`:
  ```
  node build-voiceover-doc.js OUT.docx SECTIONS.json
  node build-flow-paste-doc.js OUT prompts.txt thumbs.txt opts.json
  ```
- **Edit looks used so far:**
  - case file / record (early videos);
  - reconstruction (video 13);
  - identification puzzle with NOAA footage (video 14);
  - cinematic "ballot" (video 15: full-screen pictures, a dark misty-blue grade, quotes typed over pictures, a paper ballot card).
  
    - moving water (video 16: NOAA GLERL's modelled currents redrawn as moving trails, dark and clean, kit tools/gfx/video16.py).

    - the open file (video 17: the real inspection forms, pages and highlights, kit tools/gfx/video17.py);
    - countdown newsreel (video 18: a DAYS LEFT plate in the corner, chapter cards, white-ink drawings on slate, real photographs and the 1917 film, kit tools/gfx/video18.py).

  Use a different look for video 19.
- **Check the shots before joining them** (both read the finished clips):
  - `python3 tools/humanizer/check.py FILE...` before the owner sees a script, description or comment: does it sound like a person? (docs/05, "Does it sound like a person?")
  - `VIDEO=video-NN python3 -I tools/edit/check_empty.py` lists shots that show only the background for too long. In video 18 it found six quotes and the answer card starting on an empty screen for 2 to 6 seconds. Start a quote on its first words and keep a picture up until then.
  - `VIDEO=video-NN python3 -I tools/edit/check_motion.py /path/prefix` puts the start, middle and end of every drawn shot on contact sheets: labels cut off, titles crossing, map edges.
  - `VIDEO=video-NN python3 -I tools/edit/check_still.py 0 4` (and 1 4, 2 4, 3 4 at the same time) lists shots in which nothing moves for 3 seconds or longer. Video 20 had 22 of them; now every drawing comes slowly closer (`PUSH` in `tools/gfx/video20.py`). Do this from the start in the next kit.
  - Each clip carries the fade from the shot before it. After changing a shot, render **the next one too**, or, when only the fade is old, `python3 build.py refade G12 G13` (a few seconds each).

**Channel to learn from (27 December 2026, recommended, waiting for the owner's yes):** Shaft Alley: old ships that are still there. As every second film, not a switch: 20 "We Drained Green Bay" with the *Alvin Clark* as its last part (28 December, after the owner's "let us leverage on what is working", waiting for the owner's yes: `research/video-20/decision.md`), then the *Alpena*, 23 the *Keewatin*, 25 the *Milwaukee Clipper*, with shipwrecks in between. Reasons, forecast and stop rule: `research/channel-to-model/decision.md`.

**Video 21 (31 December 2026: the owner's voice and 61 pictures are in, the film, 22:36, is rendered):** "Great Lakes Shipwrecks So Perfect Nobody Is Allowed to Touch Them", a walk through a museum at night with a flashlight, six rooms, each with a ship and a guard. Script `video-21/voiceover-sections.json`, sources `video-21/script-sources.md` and `research/video-21/facts.md`, title research `research/video-21/title-30-dec.md`, look = the owner's 61 pictures (paintings of wrecks, photographs of models; repaired and made brighter with `tools/gfx/video21_retouch.py`) and the kit `tools/gfx/video21.py` (flashlight, floor plan of the lakes, brass plates, signs, court paper), shot plan `video-21/shot-plan.txt`, upload texts `video-21/upload.md` (built by `video-21/upload/make_upload.py`), thumbnails `video-21/thumbnails/make_thumbs.py`. New voice tools: `tools/voice/transcribe.py` and `tools/voice/split_one.py` cut one long recording into chapters by themselves.
What we learned: (1) dark paintings and a flashlight together are too dark for a phone; the paintings of wrecks were lifted to a mean brightness of 47 of 255 (`tone`), and the empty water was smoothed first (`quiet`), because the light shows every JPEG block. (2) A wrong name can be cut out of the voice when the sentence stands without it: "off Presque Isle, Michigan" became "off Michigan", no new recording. (3) The ship without a name had one picture and ten shots: next time order two or three views of every main ship. Repaired on the same day without new pictures: a drawing to scale (`depth`), a name plate that turns over and is blank, one very close crop with its own fine grain (`board` in the retouching tool), the floor plan, an empty chair. Seven different scenes instead of ten times the same painting. (The eight extra prompts in `video-21/flow/flow-prompts-2.txt` were not needed.) (4) Compare every picture with the words that are spoken over it: two "unbroken" windows had holes, there were people on a deck where nobody may dive, and the *Walter B. Allen* had two standing masts while the voice says that one has fallen. Don't let such a thing pass because it is only one picture; the owner asked twice whether this is the best, and it wasn't yet.

**Video 20 (28 December 2026: the finished film, 25:49, was sent to the owner):** "We Drained Green Bay. Here's What Was Hidden at the Bottom", a walk across the empty bay in a day and a night. Script `video-20/voiceover-sections.json`, sources `video-20/script-sources.md` and `research/video-20/facts.md`, look = the owner's 57 oil paintings (repaired with `tools/gfx/video20_retouch.py`: mountains out, signatures out) and a floor drawn from NOAA's grid (`tools/gfx/video20_land.py`), shot plan `video-20/shot-plan.txt`, upload texts `video-20/upload.md` (run `python3 video-20/upload/make_upload.py LINK_OF_VIDEO_19` first). Two thumbnails for the A/B test. The diver of the *Alvin Clark* stays unnamed, everywhere. Size of the film: `CRF=24.3 PRESET=medium` in `finish.py seg` gives 393 MiB; the limit for sending is 400.

**Video 22 (1 January 2027: the finished film, 26:55, was sent to the owner):** "A Ship Carrying New Cars Sank in Lake Michigan. Then Came the Trial.", the steamer *Lakeland*, shape "the evidence table". Script `video-22/voiceover-sections.json`, sources `video-22/script-sources.md`, upload texts `video-22/upload.md`, graphics kit `tools/gfx/video22.py`, shot plan `video-22/shot-plan.txt`. The final file is made with `VIDEO=video-22 python3 tools/edit/fit.py OUT.mp4 385` (two passes, one size). First film with five questions for the viewers spread over the whole film: compare its comments per 1,000 views with videos 18 to 21.

**Video 19 (25 December 2026: script version 4, checked against the documents by an independent checker, 236 claims):** the missing middle of the *Edmund Fitzgerald*, "200 Feet of the Edmund Fitzgerald Are Missing. The Navy Filmed the Rest." Script `video-19/voiceover-sections.json` and `voiceover-script.docx`, sources `video-19/script-sources.md`, decision and numbers `research/video-19/decision.md` (the top part counts; the robot idea is dropped), picture prompts `video-19/flow/`. **Look for the pictures: paintings like the foldout in an old science magazine, the hand drawings from the file, and a bar of 729 feet that fills up (the narrator never points at it).** In every drawing of the wreck the piece with the ROUND end is the stern and the piece with the hatches is the bow (compare figure 6 of the Coast Guard report). Look at video 17 after 72 hours (26 December, 21:00 UTC) before fixing the order with plan B, the *Alvin Clark*.

**Video 18 (24 December 2026: script version 3, the owner's recording and pictures are in, the look "countdown newsreel" is approved; the finished film, 18:35, was sent on 24 December):** the German U-boat UC-97 in Lake Michigan. Upload text, thumbnails and comment rules: `video-18/upload.md`. Sources: `video-18/script-sources.md` and `video-18/photos/SOURCES.md`. Look: `tools/gfx/video18.py`, `video-18/shot-plan.txt`. **Before it goes public:** "6 Extra pages, ships from our newest films.pdf" (with page GL53, UC-97) must be on Gumroad, because the narrator says she has a page "from today". Add the film's link to the page later (`FILMS` in `product/atlas/build_extra.py`). Title: "Why Is There a German U-Boat in Lake Michigan?" (the rerun of 24 December replaced the older title). Numbers, facts, sources, free pictures, film shape and backups are in `research/video-18/decision.md`. **Video 19 (researched 25 December 2026, waiting for the owner's yes):** the Navy robot that went inside the *Fitzgerald* in 1976, told with the Coast Guard's slide talk and its 76 hand-drawn slides. Title: "A Navy Robot Went Inside the Edmund Fitzgerald in 1976. Here's What It Saw." Everything is in `research/video-19/decision.md`; the talk is in `research/video-19/pages/`, the official wreck drawings in `research/video-19/drawings/`. **Video 20:** the *Alvin Clark*, raised in 1969 and lost on land (same file, plan B).

**Video 17 (title agreed 23 December 2026: "What the Coast Guard Found on the Edmund Fitzgerald 10 Days Before She Sank"):** the owner's recording (21:40, word for word) and all 14 Flow pictures arrived on 23 December; the film is built from `video-17/shot-plan.txt` (193 shots, 21:49 after the slow middle was cut) with `tools/gfx/video17.py` and assembled with `tools/edit/finish.py`; upload text and three thumbnails are in `video-17/upload.md` and `video-17/thumbnails/`. The first finished film (22:26) was sent to the owner on 23 December at about 21:10 UTC, and the faster second version (21:49) later the same evening, after every shot, the sound timing, the chapter joins and both QR codes were checked. The owner published it on 23 December at about 22:35 UTC: https://youtu.be/7KDIVwO4eqg (log in `video-17/monitoring.md`). It is built on the Coast Guard's sealed inspection file for the *Edmund Fitzgerald* (National Archives, NAID 580061499, public domain). Everything is in `research/video-17/decision.md`: the numbers, the page-by-page facts, the film's shape, the title and the thumbnail idea. The *Tom Boy* was set aside the same day.

**Channel check of 25 December 2026** (which videos look like one template, and what to do): `research/channel-review-2026-12-25/review.md`. Nothing should be removed; video 5 gets a new title and thumbnail; the descriptions of videos 3, 4, 5 and 14, the About text and the Gumroad page get new texts, all in one Word file in the same folder (**"v4/Texts to paste, version 4.docx"**; versions 2 and 3 are out of date. The facts: `v3/sources-check.md` for the check without Wikipedia, `v4/sources-check.md` for the answer to the fact check the owner sent). The humanizer check of everything is in `human-check.md` there. **All live since 25 December, 10:43 UTC** (videos 1 to 10 and 14, tags and About; the table is at the end of `review.md`); only Gumroad is left.
