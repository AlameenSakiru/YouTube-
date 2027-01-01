# Research rules for Great Lakes Files

All the research rules in one place (collected 18 December 2026 from the channel safety rules, the fact sheets and the lessons of videos 1 to 14). Check every video against them.

## 1. Facts

1. **Two independent sources for every fact on screen.** If only one source has it, leave it out or say plainly whose claim it is ("according to Frank Mays...").
2. **Wikipedia never counts as a source.** It can point to sources, but it is never one. The same goes for wreck-listing sites (Wrecksite, Shotline Diving and similar).
3. **Independence:** two reports from the same wire service on the same day count as one source. A reprint counts as the original (Alpena News articles on Boatnerd are the Alpena News).
4. **Only what was actually opened.** Each fact sheet marks what was read in full ([O]) and what came from machine-read newspaper text ([OCR]). Every quote shown on screen is checked against the page image first. **Slides, tables and forms are always read as a picture:** in the copied text of a slide the hour stood apart from its sentence, and we had the *Henry B. Smith* leaving at 10 am instead of 4 pm (25 December).
5. **When sources disagree, the film says so,** on screen and in the description (lengths, depths, times, distances). We do not pick the most dramatic number.
6. **Never overstate.** Uncertain or unmeasured claims are attributed ("archaeologists say..."), never stated as fact, and never put in a title. "Deadliest", "worst", "first" and "only" need an official source that says so. **Chapter names and thumbnails are claims too.**
7. **Numbers carry their source and their range** ("an estimated 6,000 wrecks", "hundreds of trillions"). We drop big numbers that no source backs, even if other channels use them.
   - **When somebody doubts a number, open the original document before changing it.** On 25 December a careful fact check was right on most points, but the sailing directions, a permit of 1953 and the Coast Guard's report showed that three of the doubted numbers in our films were correct (`research/channel-review-2026-12-25/v4/sources-check.md`).
8. **Wreck positions are shown as approximate areas only.**

## 2. People and sensitive subjects

9. **No detail about the dead:** no remains, no gore, no lingering on suffering. Deaths are told with respect.
10. **Never blame a dead captain as fact.** Give what each inquiry found, including disagreements (for example, the Bradley's Board against the Commandant).
11. **Stay neutral on politics:** Line 5, pipelines, the tunnel, climate arguments, ballast-water policy. Facts only, no side taken, no reply or heart on comments that argue them.
12. **Living people** (viewers, families, divers) are named only with their permission.

## 3. Pictures, film and sound

13. **Allowed:** U.S. federal government work (public domain: NOAA, Coast Guard, Library of Congress, National Archives, USGS, NPS), works published before 1929, CC0, CC BY (with credit), the user's own Flow images, and written permissions.
14. **Not allowed:** CC BY-SA, NC or ND; TV footage; other channels' videos; "fair use" as a reason; anything with an unclear owner.
15. **Every picture's source and licence is recorded** (credits file) and credited in the description.
16. **AI pictures** are labelled ILLUSTRATION on screen, must be historically right (ship type, era, layout, place), never show the crew's faces or people hurt or in the water, and "Altered or synthetic content" is always Yes.

## 4. Titles, thumbnails and metadata

17. **The title and thumbnail must be true, and the video must deliver them.** No shock that the film does not back ("what they found will shock you").
18. **Tags only for what is in the video.** Research them for every film with `tools/research/yt_suggest.py` (what people really type), title question first, and **always put in one common spelling mistake** ("edward fitzgerald ship"): YouTube Help says that tags are useful for misspelled words and otherwise "play a minimal role". At most 500 characters, with 2 more counted for every tag that has a space. No other channels' names, no popular but unrelated topics. **Never copy a tag list from another video:** on 25 December video 3 turned out to carry another channel's name, "funeral report" and "consumer forensics". When the owner opens a video in Studio, ask for its tags and check them.
19. **Vary the format and the title shape:** never more than two in a row of either. "We Drained..." is retired (another channel's format), **with one exception: video 20, "We Drained Green Bay" (the owner's decision, 28 December 2026, after counting 37 first "We drained" films about a place: 29 of them passed 10,000 views, `research/video-20/decision.md`).** One film, not a series; the film itself has its own shape (a walk) and says openly that the draining is arithmetic.
    - **No picture in more than two films** (the storm pictures of the *Fitzgerald* are in four: videos 3, 5, 11 and 17).
    - **Descriptions (the owner's decision, 25 December):** each one opens in its own way (a fact, a scene, a date; not the same question-and-link pattern) and the shop link stands below the story. Only when the narrator says "the first line under this video" (video 18) does the link come first.
    - **No Wikipedia in a description,** not even in old ones: rule 2. The sources listed are the ones we opened.
    - **Corrections in YouTube's own format:** after the chapters, "Correction:" on a line of its own, then the time and the reason (`6:01 The Vienna...`). YouTube then shows a "View corrections" card at that second ([help page](https://support.google.com/youtube/answer/57404?hl=en)).
    - **No two thumbnails with the same words or the same layout** (video 8's "2,000 FT BELOW" copied video 4's "295 FT BELOW").
    - **After publishing, compare the live description with our sheet:** the sources, the AI note and the hashtags must be there, because the channel's About section promises them. Hashtags only for what is in the film: YouTube may remove a video for unrelated ones. (Lessons of 25 December, `research/channel-review-2026-12-25/review.md`.) The check is `tools/monitor/live_texts.py`; it reads several copies of the feed, because YouTube keeps old ones around for a while.

## 5. Choosing a topic

20. **Measure demand,** using YouTube autocomplete, how early a phrase is suggested, and views of the top results.
21. **Judge by recent uploads, not all-time hits.** Look at what videos on the topic earned in the last 12 months (the lesson of 17 December: the 1913 storm's 2.6 million views were old videos from big channels).
22. **Check crowding in Nexlev's live search before choosing a title.** Most topics are copied by low-effort AI channels within weeks, so a topic must have real material that we can show and they cannot.
23. **Learn from our own channel:** what our viewers clicked and watched (Studio's Reach and Engagement tabs).
24. **Every video at least 18 minutes, with its own researched story** and a fact table in its notes.
    - **For a film about a place: go through the complete official wreck list of that place, and this year's additions to the National Register, BEFORE writing.** For Green Bay the first script missed the *Jennibel*, a schooner that still stands on the bottom with her cargo and that explains the whole story of the *Alvin Clark*. The owner's question "is that the best?" brought her to light (28 December 2026). For Wisconsin: https://wisconsinshipwrecks.org/vessel lists 792 ships with the body of water.

## 6. How the research is done

25. **Never work around a website's bot checks, captchas or rate limits.** No automated fetching of Wikipedia or Wikimedia, and no fetching of YouTube watch pages.
26. **If the network blocks a site,** ask the user to approve access, or use another official source. Never try other routes around the block.
27. **Never put the user's personal details** (name, email, channel) in requests to outside sites.
28. **Before a film says "nobody knows", "they haven't said" or "still", search the news again,** above all for a find of the last weeks. (30 December 2026: the finders' release about the *Tom Boy* was silent about her gunpowder; two weeks of newspapers said that it is still in her hold.)

## Thumbnail formats (the owner, 1 January 2027: "we are basically still using same thumbnail format")

Before a thumbnail is sent, put the last twelve live ones and the new one side by side. The pictures of videos 4 to 21 are nearly all the same format: one dark painting and two or three big words in white and yellow capitals. So from video 22 on: no white-and-yellow words two films in a row, no words that an older thumbnail has (SUNK ON PURPOSE was on video 18 and was offered again for video 22: a mistake), and each film gets its own format. Formats to choose from: half and half (video 22), a real photo with a paper tag, one object very large on a plain colour, a map with one mark, a cutaway, a document with one line marked, no words at all. Judge a new format by its click rate, and keep what wins.
