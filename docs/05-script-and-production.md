# Script template and production workflow

## Script length

People speak about 150 words a minute. A 2,000–2,300 word script gives a video of about 15 minutes, which is the length the 14-day plan aims for: more minutes watched per view means fewer views needed. Only go that long if the story fills it; a padded video loses viewers. Videos over 8 minutes can carry ads in the middle once you are monetized.

The timings in the template below are for a 12-minute video. For 15 minutes, give the extra time to the story and the answer.

## Script template

| Part | Length | What it does |
|---|---|---|
| **Hook** | 0:00–0:30 | The most surprising fact or number, then a promise of what the video explains. No greeting, no "welcome to my channel". |
| **Setup** | 0:30–2:00 | Where this place is and what it looks like today. Use a map so viewers who have never been there can follow. |
| **The question** | 2:00–4:00 | The strange fact, stated plainly, and why it should not be possible. End with the question the video will answer. |
| **The story** | 4:00–8:00 | How it came to be, in two or three steps. Start each with a short line that pulls the viewer forward, such as "But that was not the strangest part." |
| **The answer** | 8:00–10:30 | The explanation or the key event. Slow down here and give the detail. |
| **Today** | 10:30–12:00 | What is there now, and what could happen next. |
| **Ask** | last 15 seconds | Ask viewers to subscribe and point to another video on screen. |

## Writing rules

- One idea per sentence. Short sentences are easier to voice and to follow, but not a string of fragments: at most 8% of the sentences have four words or fewer.
- Put a number or a name in almost every paragraph.
- Keep one thing open at all times, but let the story do it. Don't announce it ("here's the strangest part", "one more surprise", "hold on to that").
- Cut any paragraph that does not move the story forward.
- Read the script aloud before recording. Rewrite anything you stumble on.

### Rules from the independent reading of videos 15 to 18 (25 December 2026)

A reader who had not written them found the same moves in all four: an odd fact, three questions and a "So" line to open; short verdicts to close a paragraph; a balanced pair and "is on screen now" to end. Video 18 was the best, because people act in it, not reports. For the next scripts:

1. A paragraph ends on a short line only if that line adds a fact. At most three punch lines in a film.
2. Never announce a surprise, a puzzle or "one more" thing. Tell it.
3. Build each part round a person doing or saying something (a living person by role, a historical one by name where the record allows it).
4. No list of questions at the start, and no device that comes back in every chapter (the ballot, the arrows, the form, the clock). A device may be in the picture without the narrator pointing at it.
5. Name a source once in each part, and again only where sources disagree. No quotation as the last line of a paragraph, unless it is the best line there.
6. End on something the viewer can see. Keep the dry jokes and the honest admissions ("we couldn't settle why"): they are the most human lines.
7. **From video 19 on: two readers before the owner sees a script.** One fresh reader who gets only the text (where would you click away, what is hard by ear, says who?), and one checker who gets the text and the documents and reports only errors. For video 19 they found that the author had read a drawing the wrong way round and had called the middle hatch "the exact middle of the ship". Both would have been in the film.
8. Numbers that sound alike (529, 530, 540) can't be told apart by ear: keep one, show the others on the screen.
9. When there are two theories, tell both BEFORE the answer. After the answer a film has about three minutes left.
10. Every ship film: the voice text writes "bough" for the front of a ship (the tool does it by itself; subtitles keep "bow"). The voice said "bow" like "go" in 6 of 11 places in video 19, and in 5 of 16 places in videos 7 to 13, which are published. Test every recording for it: `tools/voice/bow_check.py VIDEO`. Listen for "had read" (red), too.

### Does it sound like a person? (from 25 December 2026)

Every script, description, pinned comment, shop text and Atlas page goes through this before the owner sees it:

1. `python3 tools/humanizer/check.py FILE...` : a word checker for AI phrases, our own habits with limits, and phrases that already stand in earlier films. "LOOK" means: read those lines, don't just change them.
2. Read the text aloud with the rules in `.claude/skills/humanizer/SKILL.md` ([blader/humanizer](https://github.com/blader/humanizer), MIT). Its rule "you can add a fact you know to be true" does NOT apply here: our rule of two opened sources comes first.
3. After a rewrite: `python3 tools/humanizer/check.py --facts OLD NEW`. No number, name, link or quote may get lost.

The word checker comes from [conorbronsdon/avoid-ai-writing](https://github.com/conorbronsdon/avoid-ai-writing) (MIT), commit 31c6a9a of 24 December 2026; the humanizer is version 5.0.2. This is about good writing. It hides nothing: the AI labels and "Altered content: Yes" stay.

## Title and thumbnail rules

- Decide the title and thumbnail **before** writing the script. If you cannot make a title you would click, choose another topic.
- Title: name the place first, then one hook (something hidden, dangerous, still there, or that nobody knows). One sentence, 50 to 90 characters, no hype words. The data behind this is in the niche guide.
- Thumbnail: one image, three to five words of text at most, readable at phone size.
- The thumbnail text should add to the title, not repeat it.
- **Title shapes tested on 1,914 history, ship and lake films by small channels (24 December 2026).** Good: "Why Is There a [strange thing] in [a place people know]?" (4 of 9 passed 10,000 views, against 15% of all). Weak: "Why the Navy / America built or put..." (0 of 28), "...Nobody Could Find It" (usually half the channel's normal). Titles that promise something strange you can picture **at the bottom of the lake**, or what is **still inside**, fit our own best films (4, 10, 12). Small groups: a guide, not a law.
- **"Why" titles are fine (tested 26 December 2026).** Our three "Why" films are weak, but on 652 channels of our size "Why" titles do exactly as well as others (539 films). The subject and a true, clear promise count more than the shape. Words that go with more views in our niche: "inside", "found", the *Fitzgerald*; with fewer: Navy, Coast Guard, submarines. See `research/what-moves-views.md`.
- **The thumbnail words must never answer the question that the title asks.** Video 18 had "Why Is There a German U-Boat in Lake Michigan?" with SUNK ON PURPOSE: 2.7% clicks, although people who clicked stayed 7:30.
- The video must deliver what the title promises in the first minute.

## Production workflow for each video

1. **Research (2–3 hours).** Collect facts with links in one document. Build a timeline. Save every picture with a note of where it came from and its licence.
2. **Script (2–3 hours).** Follow the template. Mark where each fact came from.
3. **Voiceover (1 hour).** Record in a quiet room, close to the microphone. Remove long pauses.
4. **Edit (3–5 hours).** Change the picture every 3–6 seconds: maps, fly-over shots, archive photographs, diagrams, key numbers as large text. Add quiet background music.
   - **Atlas QR code (from video 14, the user's rule of 16 December):** show it early, where most viewers are still watching, not only at the end. Put a small QR tag in a corner (about 300 px tall on the 1080p frame, plain black on white with its white border) for about 10 seconds, somewhere in the first 3 minutes: after the opening hook (never in the first 60 seconds, when viewers decide whether to stay), at a calm moment such as the "how this film was made" aside or a chapter change, never over a big story moment. Keep it silent or give it one short line ("the Atlas link is on screen and in the description"); don't stop the story for it. Keep the full-screen Atlas card near the end as well. Same single link both times. Studio's cards (16 Dec) show viewers stay about 5 minutes on average, so the early spot reaches far more people than the end.
   - **Atlas moment (from video 18, after the owner's question of 24 December: 149,000 views brought only 40 shop visits):** the small corner tag is not enough. Once per film, after a big scene and before minute 5, give the Atlas 10 to 12 seconds, spoken and full screen: the real wall map zooms to a wreck, its guidebook page slides in, the QR code is large (at least 400 px). The narrator says what it is and "the link is the first line under this video". Never say or show a price: films can't be changed later. After publishing, the owner adds the Link card at that moment and the Link element on the end screen (`product/atlas/sell-plan.md`).
5. **Package (1 hour).** Three thumbnail versions. Final title. A description with a two-sentence summary and your sources.
6. **Publish.** Add chapters, an end screen pointing to another video, and a pinned comment that asks viewers a question. Schedule it about 2 hours before the nightly peak on Studio's "When your viewers are on YouTube" card: 10 PM Nigeria time Monday to Saturday, 8 PM on Sunday (see [research/publish-timing-2026-11-19.md](../research/publish-timing-2026-11-19.md)).

## Upload checklist

- [ ] Title starts with the place name and is one sentence of 50 to 90 characters
- [ ] Custom thumbnail uploaded
- [ ] Description with summary and source links
- [ ] Chapters added
- [ ] End screen and cards added
- [ ] Audience set to "not made for kids"
- [ ] If the video uses realistic AI-generated voices or images of real people or events, the altered-content disclosure is ticked
- [ ] Pinned comment posted
- [ ] Atlas moment before minute 5 (spoken, full screen, large QR code) and the QR code on the end screen; both scanned from the final file

## The owner's standing choices

- **No Shorts** (the owner, 19 December 2026). Long videos only: do not suggest Shorts, cut-downs or vertical clips. A spike or dip in a retention graph is a lesson for the next long video, not material for a Short.
- **Judging a title or thumbnail** (the owner, 19 December 2026): no automatic switch at 4% click rate. Judge the Home and Suggested click rate after the first 24 hours, with the traffic-source mix in mind, and prefer Test & Compare (decided by watch time) to switching by hand.

## Using AI well

AI can help with research summaries, outlines, title ideas and a first draft. The final script should be yours: checked facts, your own structure and wording. Videos that are AI-written, AI-voiced and assembled from the same template every time are the kind YouTube's review rejects.


## Comments (1 January 2027, the owner: "most of our recent videos ... no comments")

Videos 10 to 21 asked their question only at 93 to 98% of the script; the average viewer leaves after 5 to 7 minutes. Video 4 (419,000 views) asked for a guess at 52%. So from video 22 on:
- one easy question in the first two minutes, answerable with one word (a guess, a vote);
- one question about the viewer's own life before minute 5 (a car, a ship, a place);
- the vote again in the middle, when one side has been heard; at the end: "have you changed your mind?";
- one question for people who know more than we do (sailors, engineers);
- never more than five, each in one or two sentences, never "comment for the algorithm", never a promise we don't keep;
- the pinned comment asks a different question, and the owner answers the first comments.
This is a test: compare the comments per 1,000 views of video 22 with videos 18 to 21.

## The first three minutes (2 January 2027, from video 22's retention curve)

Video 22 lost half its viewers by 0:45 and another 8 points between 2:00 and 2:30, and then almost nobody until the end. So from video 23 on:
- the title's promise is spoken in the first 10 to 15 seconds, in plain words;
- after the opening the story goes straight on with a person doing something. No launch date, builder or owner there: such facts come later, in half a sentence, where the story needs them;
- nothing slow between 0:45 and 3:00.
Test: compare the curve of video 23 at 0:45 (22: 54%), 2:30 (39%) and 3:00 (37%).

