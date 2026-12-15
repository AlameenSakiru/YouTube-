# Great Lakes Files: the channel's own results, lessons and rules, for video 13 (as of 15 December 2026, 18:36 UTC)

Scope: files in this repository only (tracker, monitoring logs, upload notes, scripts, research files, reports, tools, the Atlas). No web access. Links are relative to this file.

How to read the numbers:
- "Public" views come from the public counter, logged by [tools/monitor/public_stats.py](../../tools/monitor/public_stats.py) every 2 to 3 hours into [tracker/public-stats.csv](../../tracker/public-stats.csv): 2,048 rows, 12 November to 15 December 18:36 UTC, mixed CRLF/LF, all rows parse.
- The counter lags Studio and sometimes freezes for hours. Video 1 showed 3 public views against 14 in Studio at 9 hours, and video 8 showed 504 against 856 at 8 hours ([video-01/monitoring.md](../../video-01/monitoring.md); [video-08/monitoring.md](../../video-08/monitoring.md)).
- Values at 24, 48 and 72 hours are linear interpolations between logged rows. Publish times come from each monitoring log. Video 12's publish time is only known to fall between 02:37 and 03:36 UTC on 15 December; about 03:05 is assumed.
- Studio numbers (click rate, retention, traffic) exist only where the user sent screenshots.

## 1. Performance: views, click rate, retention, traffic and subscribers; the breakouts; videos 10 to 12 at the same age

### Takeaway
The channel has about 597,000 public views and 5,270 subscribers (15 Dec 18:36 UTC).
- **Two breakouts carry it.** Video 4 (Mackinac, "We Drained") has 392,249 views and video 3 (Fitzgerald investigation) 121,791: together about 86% of all views. Both sat near zero for 4 to 6 days, then exploded in the US night, alongside a wider surge of interest in their subject. Video 4 still gains about 5,500 a day.
- **Video 10** (Ironton, "Perfectly Preserved") is the only later video to come close to a third breakout: 30,484 at about 8 days.
- **Video 11** (the Anderson) runs at about a fifth of video 10's pace at the same age.
- **Video 12** (cars on the ice) started slower than both in its first 15 hours. It launched into the US night, though, and was accelerating at the last check.

### Cited Findings

**Per-video table (public views; Studio figures in the next list)**

| # | Published (UTC) | Live title | Length | ~24 h | ~48 h | Views 15 Dec 18:36 | Gain in last ~24 h |
|---|---|---|---|---|---|---|---|
| 1 | Thu 12 Nov ~17:45 | The Lake Michigan Tsunami That Killed 8 in Chicago on a Calm, Sunny Morning | 14:49 | 46 | 87 | 646 | +8 |
| 2 | Fri 13 Nov 20:00 | Buffalo's Deadliest Natural Disaster Came From Lake Erie, Not Snow | 14:11 | 34 | gap in log (398 at 78 h) | 895 | +10 |
| 3 | Wed 18 Nov ~18:12 | Something About the Edmund Fitzgerald's Wreck No Longer Makes Sense | 16:28 | 18 | 25 | 121,791 | +495 |
| 4 | Tue 24 Nov 07:00 (meant for 19:00) | We Drained the Water Under the Mackinac Bridge. Here's What Was Hidden | 13:12 | 14 | 281 | 392,249 | +5,541 |
| 5 | Thu 26 Nov 19:00 | We Drained the Edmund Fitzgerald's Graveyard. Here's What Was Hidden. | 15:24 | 75 | 469 (log, ~49.6 h) | 10,640 | +81 |
| 6 | Sun 29 Nov ~18:13 | A Ship Vanished in Lake Superior in 1913. It Was Found 100 Years Later | 13:21 | ~6,800 (22-h gap) | 11,275 (log) | 18,588 | +51 |
| 7 | Wed 2 Dec ~05:40 | A Freighter Sank Near the Mackinac Bridge. Her Captain Took the Blame | 11:44 | 3,969 | 6,482 (Studio 7,194) | 9,768 | +42 |
| 8 | Thu 3 Dec ~20:08 | Water Has Broken Into Ohio's Salt Mine Under Lake Erie | 16:04 | 1,376 | 3,048 (Studio 2,819) | 4,979 | +57 |
| 9 | Sat 5 Dec ~15:30 | A Robot Reached the Very Bottom of Lake Superior. Nobody Had Been There in 40 Years | 12:51 | 470 | 752 | 1,521 | +11 |
| 10 | Mon 7 Dec ~21:30 | A Ship From 1894, Perfectly Preserved at the Bottom of Lake Huron | 15:26 | 5,076 | 13,001 | 30,484 | +1,534 |
| 11 | Sat 12 Dec ~22:03 | The Last Ship to Talk to the Edmund Fitzgerald Is in Dry Dock | 15:18 | 2,291 | 3,050 | 3,861 | +920 |
| 12 | Tue 15 Dec 02:37–03:36 | A Lake Superior Shipwreck Full of New Cars. Then the Lake Froze. | 18:07 | not yet (1,384 at ~15.5 h) | — | 1,384 | — |

The "last ~24 h" column runs from 14 Dec 18:37 to 15 Dec 18:36. Sources: [tracker/public-stats.csv](../../tracker/public-stats.csv) (computed); publish times, retitles and logged 48-hour figures from [video-01/monitoring.md](../../video-01/monitoring.md) to [video-12/monitoring.md](../../video-12/monitoring.md); lengths from each video's upload.md (for example [video-12/upload.md](../../video-12/upload.md), "18:07 long").

**Studio figures on record** (all from the monitoring logs):
- **Video 1** ([video-01/monitoring.md](../../video-01/monitoring.md)):
  - 9 h: 180 impressions, 4.4%.
  - 15 h: 647 impressions, 3.9%, Suggested 80%.
  - 25 h: 1,200 impressions, 2.8%.
  - 37 h: average view 6:27 (43.5%); about 74% still watching at 30 s.
  - YouTube placed it beside weather-disaster, hidden-places and sea-history videos.
- **Video 2** ([video-02/monitoring.md](../../video-02/monitoring.md)):
  - 11 h: 256 impressions, 2.3%, Suggested 70%.
  - About 90 h: 423 views (412 from YouTube recommendations), average view 2:46 (19.6%), 64% at 30 s.
- **Video 3** ([video-03/monitoring.md](../../video-03/monitoring.md)): views and watch hours only, which work out to about 2:47 to 2:57 a view (for example 28.0K views and 1.2K hours on 28 Nov). No click rate or traffic sources were ever recorded.
- **Video 4** ([video-04/monitoring.md](../../video-04/monitoring.md)):
  - 17.6K views, 742 watch hours (28 Nov).
  - Retention (3 Dec): average view 4:27 (33%) of 13:12. About 95% fell to 43% in the first 70 s (setup, channel intro and subscribe ask before the first reveal). Then almost flat from 43% to 30% through the descent, with a slide from about 11:00 at the like/subscribe ask.
  - No click rate or traffic sources were recorded.
- **Video 7** at about 48 h ([video-07/monitoring.md](../../video-07/monitoring.md)):
  - 28.0K impressions, **4.9%** click rate.
  - Browse 94.7%, Suggested 1.8%.
  - Average view 3:27 (29.5%); 62% at 0:30; about 33% by 1:30; about 22% at the end.
- **Video 8** ([video-08/monitoring.md](../../video-08/monitoring.md)):
  - 8 h: 2.9K impressions, 5.1%.
  - 59 h: 12.8K impressions, **5.4%**, average view 4:20 (27%), Browse 95.4%, **+2 subscribers**.
  - The log's diagnosis: "the limit is how widely YouTube showed it, likely because the topic is new for this audience".
- **Video 9** ([video-09/monitoring.md](../../video-09/monitoring.md)):
  - 15 h: 1.9K impressions, **3.3%**.
  - 72 h: 3.9K impressions, 3.7% overall (about 4.0% after the retitle), average view **4:45 (37%)**, "the best share of any recent video".
  - Browse 83.6%, channel pages 5.1%, end screens 4.0%; **0 subscribers**.
- **Videos 5, 6, 10 and 12:** no Studio figures (video 6's screenshots "never arrived"). For video 10 the 48-hour screenshots were requested on 9 Dec and are not logged ([video-07/monitoring.md](../../video-07/monitoring.md); [video-10/monitoring.md](../../video-10/monitoring.md)).
- **Video 11:** only one Studio note, at 1 h 21 min: 228 views, "ranked 4 of the last 10 videos at the same age". The 48-hour Reach and Engagement screenshots were wanted on 14 Dec 22:36 and are not logged ([video-11/monitoring.md](../../video-11/monitoring.md)).

**Subscribers** (public counter, rounded to 3 significant figures). All from [tracker/public-stats.csv](../../tracker/public-stats.csv) and the logs:
- 1,080 on 29 Nov 06:37, during video 4's breakout ([video-04/monitoring.md](../../video-04/monitoring.md)).
- 3,030 on 1 Dec.
- 4,010 on 4 Dec ([video-08/monitoring.md](../../video-08/monitoring.md)).
- "5K" on 12 Dec 06:36.
- 5,270 on 15 Dec 18:36.
- At each launch: video 10, 4,520; video 11, about 5,050; video 12, 5,250.
- Conversion varies widely: video 8 brought +2 in 59 h; video 9, 0 in 72 h; video 4's peak, +149 in 2 h ([video-08/monitoring.md](../../video-08/monitoring.md); [video-09/monitoring.md](../../video-09/monitoring.md); [video-04/monitoring.md](../../video-04/monitoring.md)).

**The two breakouts: what is known about why**
- **Video 3:**
  - Published 18 Nov as "Did a Hidden Mountain Sink the Edmund Fitzgerald?". It had 26 views in 2.5 days and was retitled on 21 Nov ("a small lift, too small to be sure of").
  - The breakout began on 25 Nov 03:03, "about 6 days after publishing, 3.5 days after the retitle": 104 → 270 → about 1,000 in 6 hours.
  - Later surges: about 1,060 an hour (28 Nov); 50,000 on 30 Nov; 100,000 on 4 Dec; 120,014 on 12 Dec.
  - It surged repeatedly "alongside video 4". — [video-03/monitoring.md](../../video-03/monitoring.md)
  - Context: on 25 Nov video 3 was the top result for "edmund fitzgerald" among that week's uploads, at 1,187 views. — [research/video-05-topic-2026-11-25.md](../../research/video-05-topic-2026-11-25.md)
  - The topic had been picked from what was breaking out for small channels, after videos 1 and 2 drew a 2.3 to 2.8% click rate. The title was changed to lead with the ship because "people search for the ship, not the shoal". — [research/video-03-topic-2026-11-14.md](../../research/video-03-topic-2026-11-14.md)
- **Video 4:**
  - Published by mistake at 07:00 UTC (2 AM US Eastern). It had 2 to 20 views in its first 35 hours.
  - First pickup on 25 Nov ("likely viewers arriving from video 3's breakout"). The breakout came on 28 Nov: 1,203 → 6,130 in 2 hours.
  - Peak of about 8,490 an hour on 29 Nov. It passed 100K on 29 Nov, 300K on 4 Dec and 370K on 12 Dec.
  - The log notes that a Mackinac Bridge news video ("The Mackinac Bridge Just Took a Turn Nobody Saw Coming", 203K in 2 days) "is in search right now". — [video-04/monitoring.md](../../video-04/monitoring.md)
  - Chosen because it was "the month's strongest pattern, on a place with a proven audience, and nobody has made a 'We Drained' video about the Mackinac Bridge". Copies on places already done got 110 to 3,142 views: "being first matters". — [video-04/upload.md](../../video-04/upload.md); [research/video-04-working-titles-2026-11-21.md](../../research/video-04-working-titles-2026-11-21.md)
  - The earlier channel brief (10 Dec) found no traffic-source data for either breakout day, so "what triggered it rests on timing and log commentary, not data". — [research_notes/Video 11 topic research 2/own_channel_brief.md](../Video%2011%20topic%20research%202/own_channel_brief.md)
- **Spill-over:**
  - Video 5 was lifted "likely from video 3" and "video 4's end screen" ([video-05/monitoring.md](../../video-05/monitoring.md)).
  - Video 6 launched during video 4's viral surge and rose every check for 10 hours (84 → 780 an hour) ([video-06/monitoring.md](../../video-06/monitoring.md)).

**Video 10**
- "Best first day since video 4" (4,907 at 23 h) and "Best 48 hours since video 4" (13,338 at 49 h). It passed 30,000 by 15 Dec. — [video-10/monitoring.md](../../video-10/monitoring.md)
- Chosen because the demand was "not channel-driven" (a small channel's Ironton video had 60,860 in 7 days) and because there was "no long, careful documentary" on it. — [research/video-10-topic-2026-12-06.md](../../research/video-10-topic-2026-12-06.md); [research/video-10-competition-2026-12-07.md](../../research/video-10-competition-2026-12-07.md)

**Videos 10, 11 and 12 at the same age** (public views, interpolated from [tracker/public-stats.csv](../../tracker/public-stats.csv)):

| Age | Video 10 (from US evening) | Video 11 (from US evening) | Video 12 (from 10 PM New York, into the night) |
|---|---|---|---|
| 3 h | 230 | 220 | 196 |
| 6 h | 730 | 884 | 405 |
| 9 h | 2,043 | 1,588 | 638 |
| 13 h | 3,277 | 1,779 | 989 (the log says 1,038 at "about 13 hours") |
| 15 h | 3,485 | 1,843 | ~1,290 (1,384 at ~15.5 h) |
| 24 h | 5,076 | 2,291 | — |
| 48 h | 13,001 | 3,050 | — |
| ~68 h | ~18,700 | 3,861 | — |

- **Video 11 log:**
  - "First full day: 2,299 public views, about 43% of video 10's first day".
  - It "Slowed to 14 an hour in the US evening, when it should rise", read as "Weak recommendation so far".
  - At 48.5 h it had 3,089 against video 10's 13,300. — [video-11/monitoring.md](../../video-11/monitoring.md)
- **Video 12 log:** 1,038 at about 13 h, "rising steadily through the US morning (60, 84, 71, 87, 94 [an hour])". "Videos 10 and 11 passed 1,000 at about 7 hours, but both started in the US evening; this one started at 10 PM New York time, into the night." — [video-12/monitoring.md](../../video-12/monitoring.md)
- **Video 12's latest pace:** the tracker shows +346 between 16:36 and 18:36 UTC, about 173 an hour, its fastest yet. — [tracker/public-stats.csv](../../tracker/public-stats.csv)

### Inferences
- **The engine:** video 4 (65.7% of channel views) and video 3 (20.4%) are still the engine. Video 10 is a distant third, the only post-breakout video to stay above 1,000 views a day after a week.
- **Video 11's weak run** is consistent with the earlier briefs' risk list:
  - it is not a wreck;
  - it came 2 weeks after the news;
  - a competitor asked the same question as its thumbnail;
  - it overlaps the channel's two existing Fitzgerald videos.

  This is not confirmed by Studio data.
- **Video 12** cannot yet be judged against 10 and 11. Its launch hour differs, and the US evening of 15 Dec is "the real test" per its log.
- **Click rate does not set the ceiling:** where Studio data exists (videos 7 to 9), impressions do. Video 8 had a healthy 5.4% and still stalled, and retention share did not predict views (video 1: 43.5% and 646 views; video 4: 33% and 392K). Packaging alone is unlikely to make video 13 "premium" in the algorithm's eyes. Topic fit with the audience built by videos 3, 4 and 10 matters more.

### Gaps
- No impressions, click rate or traffic sources exist for videos 3, 4, 5, 6, 10 or 12, and almost none for 11. Why the breakouts happened (Browse versus Suggested versus Search) is unknown.
- There are no retention graphs for 6, 8 (graph), 9 (graph), 10, 11 or 12.
- Video 3's average view is recorded two ways (about 7 minutes in video 5's script notes; about 2:48 from views and hours), per the earlier brief.
- Video 8's retitle (10 Dec) is to be judged on 17 Dec. So far it gains about 2 to 3 an hour, against 5 to 8 before the change.
- The YPP application or acceptance status is not recorded anywhere. Watch hours were only estimated, at "about 4,500" on 29 Nov ([video-04/monitoring.md](../../video-04/monitoring.md)). The 1 Feb 2027 rule change is in [README.md](../../README.md).

## 2. What worked and what failed: titles, thumbnails, formats, openings, pictures and voice (with viewer feedback)

### Takeaway
What worked:
- Shipwreck stories tied to a famous name, or to a "found / still there / preserved" discovery.
- A strong reveal inside the first 40 seconds.
- Real, labelled photos.

What failed:
- Topics new to this audience (geology and a mine; deep-lake science), even with a healthy click rate.
- Comparison titles.
- Slow openings with early asks.
- Pictures viewers judged inauthentic: the AI pictures, and on video 11, "not one authentic picture".

Title and thumbnail patterns:
- Two-sentence titles are the niche's weakest title shape (11% breakout rate). The channel has used them four times.
- Big text on a thumbnail has run on videos 10, 11 and 12 in a row. The test of that on video 12 is unresolved.

### Cited Findings

**Titles**

| Video | Title shape | Result |
|---|---|---|
| 1 | "The [place] [event] That [fact]" (retitled with the thumbnail on 14 Nov; outcome never logged) | 646 |
| 2 | "[Place]'s [superlative] came from X, not Y" | 895 |
| 3 | Curiosity statement, "Something About X No Longer Makes Sense" (retitled from a question) | 121.8K |
| 4, 5 | "We Drained X. Here's What Was Hidden." (another channel's format; retired) | 392K and 10.6K |
| 6, 7 | Two sentences: "A ship [event] in [place]. [Twist]." | 18.6K and 9.8K |
| 8 | A plain news statement with a named place (retitled 10 Dec from "The Great Lakes Are Hiding an Ancient Sea of Salt, and Water Has Broken Into It") | 5.0K |
| 9 | Two sentences (retitled 6 Dec from "People Reached the Moon Before the Very Bottom of Lake Superior") | 1.5K |
| 10 | "A [thing] from [year], [state] at [place]" | 30.5K |
| 11 | "The last [ship] to [do X] is [where she is now]" | 3.9K |
| 12 | Two sentences: "A [place] [thing]. Then [twist]." | 1.4K at 15 h |

Sources: [research/channel-safety-rules.md](../../research/channel-safety-rules.md) (format and title-shape log); [tracker/public-stats.csv](../../tracker/public-stats.csv).

- **Retitles have never given a clear lift:**
  - Video 3: "too small to be sure of".
  - Video 9: the click rate rose from 3.3% to about 4.0%, but views ran at about 9 an hour before and after; "Title helped a little".
  - Video 1: never judged.
  - Video 8: pending.

  [video-03/monitoring.md](../../video-03/monitoring.md); [video-09/monitoring.md](../../video-09/monitoring.md); [video-01/monitoring.md](../../video-01/monitoring.md); [video-08/monitoring.md](../../video-08/monitoring.md)
- **Niche-wide title test** (1,467 titles, 66 small channels): breakout rates by title feature. "The biggest breakouts in the Great Lakes region all start with the place name." — [docs/06-niche-research.md](../../docs/06-niche-research.md)

  | Title feature | Breakout rate |
  |---|---|
  | "Hiding" / "nobody talks about" | 43% |
  | "Still" | 29% |
  | Danger words | 28% |
  | Most / biggest / last / first / only | 26% |
  | Never / nobody / no one | 26% |
  | Starts with Why or How | 22% |
  | A year in the title | 16% |
  | Hype words | 15% |
  | Two sentences | 11% (the worst) |
- **Video 12's title** was rebuilt on 15 Dec to start with "Lake Superior shipwreck", YouTube's top suggestion for the topic. — [video-12/upload.md](../../video-12/upload.md)
- **Words other channels already use** (listed as words to avoid in the video 11 research): "final voyage", "towed to scrap", "the end of a legend", "what really happened", "new chapter", "no longer makes sense", "shouldn't exist", "we drained", "divers reached". — [reports/Video 11 topic research 2.md](../../reports/Video%2011%20topic%20research%202.md)
- **Video 9's other-channel versions** went viral with a false "Divers Reached…" title (it was a robot). The channel's honest version did not. — [video-09/monitoring.md](../../video-09/monitoring.md)

**Thumbnails** (from the thumbnail format log, [research/channel-safety-rules.md](../../research/channel-safety-rules.md), and the monitoring logs)

| Video | Format | Click rate where known |
|---|---|---|
| 1 | B/w "10 FEET", swapped for a colour film-grain lifeguard | 2.8% before the swap |
| 2 | "78 DEAD", a family on a roof at night | 2.3% at 11 h |
| 3 to 8 | Big text on the left over a scene ("21 FEET", "295 FT BELOW", "240 LOST SHIPS", "100 YEARS LOST", "HIS FAULT?", "2,000 FT BELOW"). Both breakouts used this format | Video 7: 4.9%; video 8: 5.1 to 5.4% |
| 9 | Left/right split, "1969" over an astronaut, "1985" over the submarine | 3.3 to 3.7% |
| 10 | "STILL STANDING", big two-colour text across the top, over the wreck | Not recorded |
| 11 | Big two-colour text on the right, "WILL SHE / SAIL AGAIN?", over the Anderson's bow (a CC0 photo, AI-enhanced sky) | Not recorded |
| 12 | Big two-colour text on the right, "8 MILES / ON ICE", over an illustration (labelled ILLUSTRATION), with the made-up "1926" painted off the grille. Test & Compare against two real 1927 photos with small labels | Results not logged |

- **The log's instruction for video 13:** "decide from this test whether big text still wins". — [research/channel-safety-rules.md](../../research/channel-safety-rules.md); [video-12/upload.md](../../video-12/upload.md)
- **Every thumbnail from video 4 to video 12** is logged as "the user's" design. — [video-04/monitoring.md](../../video-04/monitoring.md) to [video-12/upload.md](../../video-12/upload.md)

**Formats, structures and openings**

| Video | Format | Views (15 Dec) | What the logs say |
|---|---|---|---|
| 1, 2 | Explainers | Weak | Video 1 "holds people; the click is the weak point". Video 2's opening "tells the whole story, including the 78 deaths, then stops for science and background", with steep losses from 1:00 to 4:20 |
| 3 | Investigation | Breakout | See section 1 |
| 4, 5 | "We Drained" descents | 392K; 10.6K | Retired |
| 6, 7 | Single-ship investigations, the second with a verdict | 18.6K; 9.8K | A viewer called video 6 "long drawn out". Video 7's tighter cut "did not raise retention: the losses are in the first 90 seconds" |
| 8 | A journey down through rock | 5.0K | Starved of impressions |
| 9 | Three visits, two timelines | 1.5K | Best recent retention share (37%), but few impressions |
| 10 | A wreck found standing, with a reveal at the stern ("one night by the clock, then the search by the map") | 30.5K | — |
| 11 | Two ships in one week, told ending first, with a return to the start | 3.9K | — |
| 12 | Two ships, two cargoes, told from the newspapers of the time ("the morgue": real clippings and photos, no AI images) | Early | — |

Sources: [video-01/monitoring.md](../../video-01/monitoring.md); [video-02/monitoring.md](../../video-02/monitoring.md); [video-07/monitoring.md](../../video-07/monitoring.md); [research/channel-safety-rules.md](../../research/channel-safety-rules.md); [reports/Video 11 topic research 2.md](../../reports/Video%2011%20topic%20research%202.md).

- **Rules taken from video 4's retention graph:** "The first reveal within about 40 seconds. No channel introduction and no subscribe ask in the first minute"; "a counter and a new reveal every minute or so"; "Asks after a payoff"; "End fast". — [research/viewer-feedback-lessons.md](../../research/viewer-feedback-lessons.md)
- **Single-ship videos from small channels** were measured at "about 7,000 to 15,000"; "Our videos 6 and 7 confirm it". Only big specialist channels win with single ships (Bannockburn: 288,125 for Big Old Boats). — [research/video-09-topic-2026-12-04.md](../../research/video-09-topic-2026-12-04.md)

**Pictures**
- **Complaints about AI pictures:**
  - "Could have at least found a correct picture of the Cedarville" and "horrible AI graphics".
  - "By 29 November four viewers had complained about the AI pictures, one unsubscribed over it, and the complaints grow as the videos reach people outside the core audience."

  [research/viewer-feedback-lessons.md](../../research/viewer-feedback-lessons.md)
- **Video 11** drew a "not one authentic picture" complaint, which is the reason video 13 puts real material first. This is despite video 11 using CC0 photos, a Coast Guard still and report pages. — [video-13/notes.md](../../video-13/notes.md); [video-11/upload.md](../../video-11/upload.md)
- **Video 11 had no new AI images.** The user "cannot reach Google Flow" on 12 Dec, so the 50 Flow slots were filled with images reused from videos 3, 5, 6 and 7 (21 of about 165 shots), plus real material and graphics. — [video-11/flow/README.md](../../video-11/flow/README.md); [video-11/shot-plan.txt](../../video-11/shot-plan.txt)
- **Video 12 had no AI images at all:** 176 graphics drawn from 31 real photos, 29 clippings, 5 newspaper pages and 6 photo splits, plus 35 labelled drawings, 26 maps, 25 cards, 11 quotes and 2 telegrams. — [video-12/shot-plan.txt](../../video-12/shot-plan.txt); [video-12/upload.md](../../video-12/upload.md)

**Voice**
- **Narrators used:**
  - Videos 1 to 8: the stock voice "Sawyer". Video 8's monitoring log calls it "the first video with the user's own voice", which conflicts with its voice file note.
  - Video 9: a female voice.
  - Videos 10 to 12: a designed voice ("calm, deep, Upper Midwest").

  [video-08/voiceover-sections.json](../../video-08/voiceover-sections.json); [docs/10-voice-design-prompt.md](../../docs/10-voice-design-prompt.md); [video-12/voiceover-sections.json](../../video-12/voiceover-sections.json); [video-08/monitoring.md](../../video-08/monitoring.md)
- **Complaints:** viewers criticised the AI voice. Mispronunciations caught: "Salt Sant Marie" on video 3 (three viewers; one "called the channel a scam") and "Isle Royaaaal" on video 11 (first comment). — [research/viewer-feedback-lessons.md](../../research/viewer-feedback-lessons.md); [video-11/monitoring.md](../../video-11/monitoring.md)

**Viewer feedback: who watches and what they ask for**
- **Who watches:** "Locals and people who know the lakes", divers, a retired mariner, a sailor's son. "They spot every wrong detail, and they love sharing what they know." Theory debates with a verdict "brought the longest threads".
- **Ideas raised:**
  - salt mines (done as video 8, which underperformed);
  - WWII planes in Lake Michigan;
  - the Mackinac Bridge's history;
  - the Straits' other wrecks;
  - more lost ships "found years later";
  - "something older" (video 4 viewer, 14 Dec);
  - "the Savona and 'another ship that sank off the Apostle Islands in September 1913' with 12 sailors" (video 12 viewer, 15 Dec; "not yet checked against sources").

  [research/viewer-feedback-lessons.md](../../research/viewer-feedback-lessons.md)
- **Corrections viewers made:**
  - The Cedarville is "upside down and split but still pretty much intact", not "in two pieces" (video 4).
  - The position of Superior Shoal (video 3).

  [video-04/monitoring.md](../../video-04/monitoring.md); [research/viewer-feedback-lessons.md](../../research/viewer-feedback-lessons.md)

### Inferences
- **What best predicts reach on this channel:** a specific Great Lakes wreck with a found / preserved / still-there angle, from an Atlas-grade source base. Of the post-breakout videos, the best performers are 10 (30.5K) and 6 (18.6K), and both fit this. Videos 8, 9 and 11 strayed from wrecks or from a single lost ship, and all three under-delivered.
- **A real look builds trust but does not guarantee reach.** Video 12's all-real look answers the authenticity complaint, but it is too early to say whether it helps reach.
- **Premium, as viewers read it here,** means accuracy and real material: correct ships, correct names, real photos and documents. Spectacle is secondary. The commenters are experts who punish wrong details.
- **Big text is on a run.** Video 13 inherits three big-text thumbnails in a row (10, 11, 12) and two right-side big-text ones in a row (11, 12). Unless video 12's Test & Compare shows big text clearly winning, video 13's thumbnail should be text-free or carry only a small label.

### Gaps
- The Test & Compare results for videos 11 and 12 are not logged.
- No comment log exists for videos 6 to 12 beyond isolated notes.
- Atlas sales after the in-video plugs (videos 10 to 12) are not recorded anywhere.

## 3. Binding rules for video 13

### Takeaway
Video 13 must:
- use a new format (not a third paired-ship film after videos 11 and 12);
- use a title shape other than two sentences;
- use a thumbnail format other than big text on the right (and ideally no big text at all);
- use a new look;
- run 18 minutes or more;
- put the first reveal within about 40 seconds, with no ask in the first minute;
- use only PD, CC0 or CC BY material;
- check two sources per fact, with a fact-check table;
- carry a pronunciation table;
- label every AI picture ILLUSTRATION and tick "Altered or synthetic content: Yes";
- show no bodies or last moments;
- stay neutral on politics;
- not use "We Drained".

### Cited Findings
**Format and title shape:**
- **Rule 1:** "No more than two videos in a row in the same format." This covers the title shape too: "no more than two videos in a row with the same title shape, and never three in a row with the same format." — [research/channel-safety-rules.md](../../research/channel-safety-rules.md)
- **The log's row for video 12:** its title shape is two sentences, "A [place] [thing] [with X]. Then [twist]." (like videos 6 and 7), and "video 13 must use a different title shape". Its format is "Two ships, two cargoes", and video 11 was "Two ships, one week". — [research/channel-safety-rules.md](../../research/channel-safety-rules.md)
- **Rule 12:** "Vary the script structure ... different openings (cold open, a question, a quote, the ending first), different chapter counts and lengths, different endings (verdict, open question, a return to the start, a quiet close). No fixed beat sheet." — [research/channel-safety-rules.md](../../research/channel-safety-rules.md)
- **Rules 13 and 1:** "Never turn the biggest video into a format." "We Drained" is retired, "including viewer requests such as 'drain Lake Michigan'". — [research/channel-safety-rules.md](../../research/channel-safety-rules.md)

**Thumbnail:**
- **Rule 11:** "Vary the thumbnail format, not just the picture ... rotate formats: a before/after split, a single object with no text, a small boxed label in a corner, a close-up face or detail, a map with one mark." — [research/channel-safety-rules.md](../../research/channel-safety-rules.md)

**Look:**
- **Rule 4:** "Change the look a little each time (graphics set, colours, title cards)." — [research/channel-safety-rules.md](../../research/channel-safety-rules.md)
- **Rule 5:** "Reuse our own images sparingly (about 10% of shots or less)." — [research/channel-safety-rules.md](../../research/channel-safety-rules.md)

**Honesty and AI disclosure:**
- **Rule 7:** "Always tick 'Altered or synthetic content: Yes' while the pictures are AI illustrations, and say so in the description."
- **The unsatisfying-content table:** "Every picture must match the line it plays under and be historically right"; "The title and thumbnail must be facts the video delivers"; no "what they found will shock you"; no guilt in the asks.
- **The pre-publish question:** "would a viewer finish it knowing something true they did not know before, and would they feel the title was honest?"

  All three from [research/channel-safety-rules.md](../../research/channel-safety-rules.md).
- **For video 13 specifically:** every Flow image is labelled ILLUSTRATION on screen, and the description says which pictures are AI. — [video-13/notes.md](../../video-13/notes.md)
- **The About text is out of date.** It still says "The pictures are AI illustrations, not photographs or footage", which is no longer true since videos 11 and 12. Rule 14 asks for a specific, accurate channel description. — [channel/about.md](../../channel/about.md); [research/channel-safety-rules.md](../../research/channel-safety-rules.md)

**Respect for the dead:**
- "wrecks are graves. No detail about bodies, no speculating about the crew's last moments, no blaming a dead captain as fact." — [research/viewer-feedback-lessons.md](../../research/viewer-feedback-lessons.md)
- Use "numbers as facts, not as shock". — [research/channel-safety-rules.md](../../research/channel-safety-rules.md)
- Flow images for video 13: "No real person is drawn, there are no faces of the crew, no one is shown hurt or in the water, and there is no lettering in the images." — [video-13/notes.md](../../video-13/notes.md)
- Heavily searched phrases are deliberately not used: "bodies at the bottom of lake superior" and "lake superior never gives up her dead". — [research/video-09-tags-2026-12-05.md](../../research/video-09-tags-2026-12-05.md)

**Politics:** "stay neutral in videos and replies. Never take a side, never reply to digs at politicians or the state." This covers Line 5, the tunnel and named politicians. — [research/viewer-feedback-lessons.md](../../research/viewer-feedback-lessons.md)

**Licences:**
- "U.S. government works (public domain ...), Creative Commons CC0 and CC BY material (credited; avoid CC BY-SA), and anything a creator has given written permission for. Never use TV, newspaper or other channels' footage without written permission, and never rely on 'fair use'." — [research/channel-safety-rules.md](../../research/channel-safety-rules.md)
- The working verdict key also bars NC and ND. It treats material published in the US in 1930 or earlier as public domain. Unpublished archive prints are treated as "Ask permission". — [video-12/research/photos.md](../../video-12/research/photos.md)

**Sources:**
- "Facts are checked against at least two sources, and the sources are listed in every video description." — [channel/about.md](../../channel/about.md)
- Every script has "a fact-check table in its script notes" (rule 3). Wikipedia "never counts as one of the two sources", and same-day reports from one wire service count as one source. — [research/channel-safety-rules.md](../../research/channel-safety-rules.md); [video-12/research/facts.md](../../video-12/research/facts.md)
- A wreck's condition and position must be checked "with the preserve, dive guides or survey reports, not only Wikipedia", using "according to" where sources disagree. — [research/viewer-feedback-lessons.md](../../research/viewer-feedback-lessons.md)

**Length:** "18 minutes or longer from video 12 on. Plan about 2,900 to 3,000 words of narration (the narrator reads about 165 words a minute before pauses), with the extra time spent on new reveals in the middle of each story." — [research/channel-safety-rules.md](../../research/channel-safety-rules.md)

**Pronunciation:**
- "every script gets a pronunciation table and spells tricky names the way they are said"; "listen to every section for mispronounced names before editing". — [research/channel-safety-rules.md](../../research/channel-safety-rules.md)
- A name spelled differently from how it is said is shown on screen once, for example "MACKINAC (SAID 'MACKINAW')". — [research/viewer-feedback-lessons.md](../../research/viewer-feedback-lessons.md)
- Video 12's table has 12 entries (Keweenaw, Soo, Duluth, Calumet …) with respellings. — [video-12/voiceover-sections.json](../../video-12/voiceover-sections.json)

**Other standing rules:**
- Fresh calls to action for each video (rule 2).
- Honest tags (rule 6).
- Keep proof of how each video was made (rule 15).
- Never buy engagement (rule 10).

[research/channel-safety-rules.md](../../research/channel-safety-rules.md)

### Inferences
- **Format:** videos 11 and 12 are both two-ship pairings, so a third paired-ship film would break "never three in a row with the same format". Video 13 should be a single subject or a genuinely different structure.
- **Title:** the title shape must not be two sentences. That shape has now appeared on four of twelve videos (6, 7, 9 and 12), and it scores worst in the niche test. Shapes the channel has not used, and that score well in the niche test, include a place-first "[Lake/place] is still …", "hiding / nobody …" phrasing, and a "Why/How …" title. Each must be literally true.
- **Look:** video 13's look must differ from all seven used so far (section 5). It should also stay clear of the look reserved for the planned second channel, so the two channels never read as one template. That reserved look is chart paper, Admiralty-style charts, a museum placard title card, ship's-log chapter cards, engraving-style illustrations, and oxblood and verdigris colours ([reports/World shipwreck channel launch plan.md](../../reports/World%20shipwreck%20channel%20launch%20plan.md)).
- **Video 12's 18:07 cut** is the only benchmark for the 18-minute rule. Earlier lessons warn that extra length must come from new reveals, not slower pacing (video 6, "long drawn out").

### Gaps
- The format log has no row for video 13 yet, and video 12's row is still marked "(planned, 18 Dec)", though video 12 went out on 15 Dec.
- No written rule says how many Flow images may appear per video. The only guidance is the video 13 note (about 25 to 35 of about 170 shots) and rule 5's 10% reuse cap.

## 4. Decisions already made for video 13

### Takeaway
Already settled:
- **Pictures:** real material first (photos, clippings, maps, documents) and Flow AI images only for scenes no camera saw. That means about 25 to 35 of about 170 shots, plus optionally 3 or 4 Flow video clips for the biggest moments. Every Flow image is labelled ILLUSTRATION and checked for ship accuracy.
- **QR code:** one plain QR code to the Atlas, 8 to 10 seconds long, shown when the narration names the wreck's Atlas number.
- **Publish time:** 2 hours before the nightly peak. That is 21:00 UTC Monday to Saturday (10:00 PM in the user's GMT+1 time) or 19:00 UTC on Sunday.

Not settled: the topic, date, title, thumbnail and look.

### Cited Findings
- **Pictures** (all from [video-13/notes.md](../../video-13/notes.md)):
  - "Video 12 used only real material ... Video 13 mixes them with Flow images."
  - "Real first. Wherever a real photo, clipping, map or document exists, use it."
  - "Flow fills the gaps ... the storm at night, the moment she went down, the deck and pilothouse, the wreck on the lake bed today if no free photos exist, and moody scenes between chapters. Aim for about 25 to 35 Flow images out of about 170 shots, used at the big moments."
- **The Flow workflow** (also [video-13/notes.md](../../video-13/notes.md)):
  - "When the script is done, I write the shot plan and mark the Flow shots. I give the user a numbered prompt document (like video-11/flow/flow-prompts.docx). The user makes the images in Flow and sends them back named by number. I check each one."
  - Accuracy: "a laker has her pilothouse at the bow and her funnel at the stern ... I reject any image with the wrong ship type, modern details for the period, lettering or a mangled hull."
  - Motion: "a few of the key moments can be Flow video clips instead of stills. They use more Flow credits, so only for the 3 or 4 biggest moments."
- **QR code** (also [video-13/notes.md](../../video-13/notes.md)):
  - It links to https://greatlakesfiles.gumroad.com/l/shipwreck-atlas.
  - It is made locally with `segno` or `qrcode`, plain black on white with a quiet zone, at least 280 px tall at 1080p, and may sit on a paper tag matching the look.
  - It is shown once, for 8 to 10 s, "at the point where the narration mentions the wreck's number in the Atlas". It is "Not in the first minute and not in the middle of the story's big moment. Never put it in the thumbnail."
  - The narration says "scan the code on screen, or find the link in the description".
  - Before upload, test it from 2 m on a TV.
  - Paid promotion stays off; there is one code per video.
  - Afterwards, compare Atlas sales for the week before and after.
- **Publish time:**
  - "Schedule it about 2 hours before the nightly peak ... 21:00 UTC, 4 PM in New York, Monday to Saturday, or 19:00 UTC on a Sunday. Check the box says PM." — [video-13/notes.md](../../video-13/notes.md)
  - The peak is midnight to about 4 AM GMT+1 (6 to 10 PM New York). On Sundays it starts at 10 PM GMT+1. — [research/publish-timing-2026-11-19.md](../../research/publish-timing-2026-11-19.md)
  - The same file's evidence: in the niche, "Publish time did not decide which of them broke out; the topic, title and thumbnail did." Video 4, the biggest, went out at 07:00 UTC by mistake. — [research/publish-timing-2026-11-19.md](../../research/publish-timing-2026-11-19.md); [video-04/monitoring.md](../../video-04/monitoring.md)
- **The thumbnail inherits a pending test:** "Video 13: decide from this test whether big text still wins" (video 12's Test & Compare). — [research/channel-safety-rules.md](../../research/channel-safety-rules.md)

### Inferences
- **Flow access is the biggest production risk to the notes' plan.** On 12 Dec the user "cannot reach Google Flow", and video 11 shipped without any new AI images ([video-11/flow/README.md](../../video-11/flow/README.md)). Confirm access before building the plan around 25 to 35 Flow images, and keep a fallback in the style of video 12 (drawn scenes plus real material).
- **The QR code favours an Atlas wreck.** Its placement rule ("when the narration mentions the wreck's number in the Atlas") implies the subject should be one of the Atlas's 50 wrecks, or the narration needs another natural Atlas moment (section 6).
- **The publish date is the user's call.** The user published videos 11 and 12 earlier than planned (Saturday night; Tuesday 03:00 UTC), so the agreed time only holds if the user schedules it ([video-11/monitoring.md](../../video-11/monitoring.md); [video-12/monitoring.md](../../video-12/monitoring.md)).

### Gaps
- No publish date, topic, title, thumbnail or look is set for video 13 in any file.
- Whether the user can currently reach Flow, and which Flow plan or credits they have, is not recorded since 12 Dec. Video 1's README asks to "Check that your Flow plan allows the images to be used in monetized YouTube videos" ([video-01/README.md](../../video-01/README.md)).

## 5. Production capability: what the pipeline already does, the looks used so far, and what would be new

### Takeaway
A complete, code-driven pipeline already exists:
- voice alignment and shot timing to the word;
- about 170 shots per video;
- animated Cairo graphics in seven distinct looks;
- real-photo pans with source slips, and newspaper clippings with OCR-found red-pencil underlines;
- maps from real coastline data, drawn cutaways and moving weather (clouds, fog, waves, snow, god rays, particles);
- a fully synthesised sound bed, subtitles, an end card and a watermark.

Never yet used in a published video:
- Flow video clips (motion);
- a QR code;
- real archival moving footage or real archival audio in the final cut;
- licensed music;
- a deliberate, labelled mix of real material and new AI images.

### Cited Findings
**Build pipeline** ([tools/edit/build.py](../../tools/edit/build.py) header and code):
- Commands: `plan` (timings, pauses, gaps, end card) → `images` (motion, name and place captions) → `graphics` → `audio` ("voice track with pauses, levelled to -14 LUFS") → `subs` ("subtitles (.srt) with correct spellings") → `video`.
- 1920×1080, 30 fps.
- Per-video settings live in `VIDEO/edit_config.py`:
  - `FORMAT` ('casefile', 'log', 'survey', 'record', 'morgue');
  - `GRADE` ('moody' or 'bright');
  - `XFADE` dissolves;
  - `CAPTIONS` (burned-in, word by word);
  - a depth meter (`DEPTH_KEYS`);
  - `CHAPTERS` with a dateline;
  - `PAUSES` (dramatic pauses at exact words);
  - `LOWER_THIRDS`;
  - `DISPLAY` (spoken-to-written spellings for the .srt);
  - `AMB_RULES` (ambience per shot style);
  - `END_CARD` up to 20 s.

  Example: [video-12/edit_config.py](../../video-12/edit_config.py).
- **Sound:** "Everything is synthesised here (ffmpeg noise generators and numpy), so there are no outside sound files to license": wind, waves, rumble, a drone, horn, ping, boom, bell, click and tick, ducked under the voice. — [tools/edit/sound.py](../../tools/edit/sound.py)
- **No music:** the music folder holds only "Upload your music files into this folder" ([video-01/music/README.md](../../video-01/music/README.md)). The early workflow doc suggested "quiet background music" ([docs/05-script-and-production.md](../../docs/05-script-and-production.md)).
- **Supporting tools** (each file's docstring):
  - [tools/align-voice.py](../../tools/align-voice.py): word timings.
  - [tools/time-shots.py](../../tools/time-shots.py): time shots to the voice.
  - [tools/shotplan.py](../../tools/shotplan.py): plan lines `kind|style|cue|description`. Kinds: F = Flow image, F? = optional, R = reuse, V<k>:<n> = an image from video k, G = graphic.
  - [tools/gfx-times.py](../../tools/gfx-times.py): animation steps keyed to spoken phrases.
  - [tools/write-flow-prompts.py](../../tools/write-flow-prompts.py), [tools/build-flow-paste-doc.js](../../tools/build-flow-paste-doc.js), [tools/build-image-prompts.js](../../tools/build-image-prompts.js): Flow prompt documents.
  - [tools/build-voiceover-doc.js](../../tools/build-voiceover-doc.js).
  - [tools/voice/ai33_tts.py](../../tools/voice/ai33_tts.py): TTS via ai33 (ElevenLabs voices).
  - [tools/voice/split-long.py](../../tools/voice/split-long.py): cut one long recording into sections.
  - Thumbnail makers: [tools/make-thumbnail.py](../../tools/make-thumbnail.py), [tools/edit/thumb_v11.py](../../tools/edit/thumb_v11.py), [tools/edit/thumb_v12.py](../../tools/edit/thumb_v12.py).
  - [tools/research/fetch_source.py](../../tools/research/fetch_source.py): approved-host source reader.
- **Graphics renderer:** [tools/gfx/render.py](../../tools/gfx/render.py) renders a contact sheet (`preview`) or one H.264 clip per graphic (`clips`). It chooses a module with `GFX_SET` (video2 … video12). Video 13 needs a new `elif` and a new module/kit.

**The Flow prompt workflow** (video 11):
- [video-11/prompts.py](../../video-11/prompts.py) holds a `LOOK` dictionary, one film/photo style per letter, and scene prompts `P`.
- Each look is a period-accurate photographic description: "1970s colour film", "early 1950s press photograph", "underwater ... murky green-brown ... lit only by a diver's handheld lamp".
- Shared clauses: `NOLETTER` (no lettering), `NOSEA` (no coral or seaweed in fresh water), and exact ship descriptions checked against CC0 photos (the Anderson's bow paint; a laker's layout).
- Accuracy rules head the file: no real person, no faces, no one in the water, a 1975 reconstruction labelled as such.
- Outputs: [video-11/flow/](../../video-11/flow/) holds `flow-prompts.docx/.txt/.csv` and `flow-thumbnails.txt`. A 5-minute CapCut variant with 50 timed prompts is in [video-11/capcut-5min/make.py](../../video-11/capcut-5min/make.py).

**Graphic types in the latest kit** ([tools/gfx/video12_kit.py](../../tools/gfx/video12_kit.py); [tools/gfx/video12.py](../../tools/gfx/video12.py)):
- Real photo with a slow push/pan, an old-tone grade and a typed source slip.
- Newspaper clipping, with the key phrase found in the OCR text and underlined in red pencil.
- Whole newspaper pages; two-photo splits.
- Drawn maps: GSHHS coastline, places, an animated route, a compass, a red cross for the wreck.
- Card (big number or words); quote on newsprint; wire/telegram form; stamps; timeline; calendar; desk; title; Atlas plug; end card.
- Ink-drawn scenes: storm, ship driven ashore, deck cargo, shore ice, lifeboats, forest, hull cutaways, fog and whistles, collision, lakebed wreck, ROV and laser.
- Moving textures added for video 12: clouds, fog drift, sea, god rays, particles, ship lights, smoke. The commit reads "richer drawn scenes (moving clouds, fog, waves, pines, lit windows, light underwater)" (git commit 7c21f40, 15 Dec 2026; kit in [tools/gfx/video12_kit.py](../../tools/gfx/video12_kit.py)).

**Looks used so far** (module docstrings in [tools/gfx/](../../tools/gfx/) and the edit configs):

| Video | Look |
|---|---|
| 1 | Default style ([style.py](../../tools/gfx/style.py)) over Flow images styled as 1954 b/w press photos ([tools/write-flow-prompts.py](../../tools/write-flow-prompts.py)) |
| 2 | Its own graphics set ([video2.py](../../tools/gfx/video2.py)) |
| 3 | THE CASE FILE: blurred dark backdrops, a sonar frame with corner brackets and coordinates, heavy display type, sonar cyan and ship-light orange ([video3.py](../../tools/gfx/video3.py)) |
| 4 | The case file in sky blue and gold, a sandy drained lake bed, a depth meter and burned-in captions ([video4.py](../../tools/gfx/video4.py); [video-04/edit_config.py](../../video-04/edit_config.py)) |
| 5 | The case file in slate blue, signal orange and ice blue, with a depth meter ([video5.py](../../tools/gfx/video5.py)) |
| 6 | The case file in storm navy, frost blue and lamplight amber ([video6.py](../../tools/gfx/video6.py)) |
| 7 | The case file in fog greys, amber and red ([video7.py](../../tools/gfx/video7.py)) |
| 8 | The case file plus THE DESCENT, a cross-section with depth and time counters, in salt white, amber and cold blue ([video8.py](../../tools/gfx/video8.py)) |
| 9 | THE DIVE LOG: serif headlines (Caladea), mono data, deep black, lamp white, a yellow accent and a depth rail ([video9.py](../../tools/gfx/video9.py)) |
| 10 | THE SURVEY CHART: chart-dark blue, a neatline border, thin light headlines, drawn side-scan sonar and point cloud, a bronze accent ([video10_kit.py](../../tools/gfx/video10_kit.py)) |
| 11 | THE RECORD: night navy, a green-phosphor radar, Coast Guard report pages in Courier, signal amber, source tags ([video11_kit.py](../../tools/gfx/video11_kit.py)) |
| 12 | THE MORGUE: cream newsprint, black ink, 1920s news serif, typed slips, red pencil, ink drawings ([video12_kit.py](../../tools/gfx/video12_kit.py)) |

- **Burned-in captions:** on in videos 4 and 6, off from video 8 (the .srt is used instead) ([video-04/edit_config.py](../../video-04/edit_config.py); [video-06/edit_config.py](../../video-06/edit_config.py); [video-08/edit_config.py](../../video-08/edit_config.py)).
- **Shot mix by video:**
  - Video 10: 97 Flow images, 103 graphics, 12 reuses and 1 image from video 7.
  - Video 11: 144 graphics and 21 images reused from videos 3, 5, 6 and 7.
  - Video 12: 176 graphics, no AI images.

  [video-10/shot-plan.txt](../../video-10/shot-plan.txt); [video-11/shot-plan.txt](../../video-11/shot-plan.txt); [video-12/shot-plan.txt](../../video-12/shot-plan.txt)
- **The planned second channel's look:** chart paper `#EDE6D6`, ink, oxblood `#9B2D2A`, verdigris `#3E7C72`, an editorial serif plus a condensed sans, Admiralty-style charts, a museum placard title card, ship's-log chapter cards, and one non-photoreal engraving or gouache illustration style. — [reports/World shipwreck channel launch plan.md](../../reports/World%20shipwreck%20channel%20launch%20plan.md)
- **A "paper-chart (explainer-animation)" style test frame** exists for a possible Short. — [research/style-tests/](../../research/style-tests/)

**Real material: what was gathered, and what never reached a final cut**
- **The Coast Guard's 1975 radio recordings** (32.5 min, public domain, from the Vincent Voice Library) were downloaded for video 11. "Captain Cooper's line was not found" by speech recognition. The recording was used in edit sample 1 ([tools/edit/sample_v11.py](../../tools/edit/sample_v11.py)); no reference to it was found in video 11's final edit config. — [video-11/footage/README.md](../../video-11/footage/README.md); [video-11/edit_config.py](../../video-11/edit_config.py)
- **The same README planned more:** "Real sound: ... real horn salutes from the Creative Commons clips if the creators agree", "a gentle depth effect on the strongest photos", and "Match cuts: an illustration of a scene cuts to the real photo of the same ship". It also drafted a permission message to CC-BY YouTube creators. No reply is recorded. — [video-11/footage/README.md](../../video-11/footage/README.md)
- **Video 12's photo research method** is reusable for video 13: loc.gov / Chronicling America OCR, Flickr licence checks, a verdict key, and a publication-date test. — [video-12/research/photos.md](../../video-12/research/photos.md); [video-12/footage/dl_np.py](../../video-12/footage/dl_np.py); [video-12/footage/dl_alto.py](../../video-12/footage/dl_alto.py)

### Inferences
**New for the channel, and already within reach of the existing code:**
- Flow video clips cut into the timeline (the shot plan would need a clip kind; `build.py` currently renders stills and graphics).
- The QR code on a paper tag.
- A real-audio moment: a PD radio recording or a ship's horn, with the words on screen.
- A deliberate match cut from an ILLUSTRATION to the real photo of the same ship.
- Parallax on real photos; no implementation was found by a code search.
- A brand-new look built as a `video13_kit.py`.

**Premium headroom:**
- Licensed music: none is used, and any track would need a licence that fits the PD/CC0/CC BY rule.
- A 3D-feeling wreck reconstruction from real survey data, where a public-domain dataset exists.
- Real moving archive film.

**Looks to avoid repeating:** dark-navy, amber and phosphor-green schemes (the case file, the dive log, the survey chart, the record), and the cream-newsprint morgue. A genuinely new look must also differ from the second channel's reserved chart-paper/oxblood look.

### Gaps
- No file records whether YouTube's own Audio Library music would satisfy the channel's licence rule. The rule as written lists only PD, CC0, CC BY and written permission.
- It is not confirmed from the build files whether the final video 11 contained any real 1975 radio audio.
- No Flow video clip has ever been made for this channel, so cost, length and quality are untested.

## 6. The product: the Great Lakes Shipwreck Atlas, and which of its wrecks the videos have not covered

### Takeaway
The Atlas covers 50 wrecks: Superior 12, Huron 12, Michigan 11, Erie 8, Ontario 7. Only four have had a full video: Edmund Fitzgerald, Henry B. Smith, Cedarville and Ironton. Five more were mentioned in passing. That leaves 41 wrecks with Atlas pages that no video has told.

The strongest unused angles match what worked:
- found or still standing: Western Reserve (found 2024), Kamloops, Regina, Cornelia B. Windiate, Hamilton and Scourge, HMS Ontario;
- still visible: Francisco Morazan, Joseph S. Fay;
- "something older", as a viewer asked: HMS Ontario (1780), Le Griffon (1679), Hamilton and Scourge (1813).

### Cited Findings
- **The product:**
  - "A digital download to sell at $24: a wall map of about 50 wrecks, five single-lake maps, a guidebook PDF with one page per wreck, printable cards, and QR codes to the channel's videos."
  - The list is "Superior 12, Huron 12, Michigan 11, Erie 8, Ontario 7; four never found".
  - "The wreck number comes from the id (GL07 is number 7) and is the same on every map, card and page."

  [product/atlas/README.md](../../product/atlas/README.md)
- **Store and plugs:**
  - First listed on Selar (7 Dec), at $24, with an optional $19 launch price until 31 Dec. Now linked on Gumroad. — [product/atlas/listing.md](../../product/atlas/listing.md); [video-13/notes.md](../../video-13/notes.md)
  - Plugged in video 10 ("the first video with the Atlas link"), video 11 ("The Edmund Fitzgerald is No. 1") and video 12 ("The car ferry Milwaukee ... is No. 30"). — [video-10/monitoring.md](../../video-10/monitoring.md); [video-11/upload.md](../../video-11/upload.md); [video-12/upload.md](../../video-12/upload.md)
- **Atlas wrecks the videos have covered**, from a search of each video's script, voiceover file and upload notes for each Atlas name ([scripts/](../../scripts/); [product/atlas/wrecks.csv](../../product/atlas/wrecks.csv)):
  - **As the subject:**
    - GL01 Edmund Fitzgerald (videos 3, 5, 11);
    - GL02 Henry B. Smith (video 6);
    - GL13 Cedarville (videos 4 and 7);
    - GL15 Ironton (video 10).
  - **In passing:**
    - GL06 Bannockburn (video 3's side story);
    - GL23 Nordmeer (video 10's shallow-water contrast);
    - GL25 Carl D. Bradley (video 7, Rogers City context);
    - GL30 Milwaukee (video 12's Atlas plug);
    - GL32 Sandusky (video 4's list of Straits wreck depths).
- **Not yet covered (41 wrecks).** Each hook is the Atlas's own text ([product/atlas/wrecks.csv](../../product/atlas/wrecks.csv)).
  - **Superior:**
    - GL03 Kamloops: vanished December 1927 with 22, "stayed missing for 50 years", found off Isle Royale in 1977.
    - GL04 America: a 1928 Isle Royale mail boat, "bow still rests only a few feet under the surface", no deaths.
    - GL05 Madeira: 1905 storm, Gold Rock Point, "best surviving example of a schooner-barge".
    - GL07 Thomas Wilson: a whaleback sunk in minutes off the Duluth canal in 1902, with 9 lost.
    - GL08 Gunilda: a millionaire's steam yacht, 1911, "sits upright and almost untouched, with gilding still on" her. Single-source: all fields except the year are Wikipedia-only.
    - GL09 Emperor: Isle Royale, 1947, 12 lost.
    - GL10 Samuel P. Ely: 1896, the Two Harbors breakwater, all ten crew rescued as townspeople watched.
    - GL11 Bermuda: 1870, Munising, intact in 20 ft.
    - GL12 Western Reserve: one of the first steel freighters, broke in two in 1892 with 26 or 27 lost. "When she was found in 2024 the bow section was lying on top of the stern", at 600 ft.
  - **Huron:**
    - GL14 Daniel J. Morrell: broke in two in 1966, halves about five miles apart, one survivor of 29.
    - GL16 Cornelia B. Windiate: "Long believed lost in Lake Michigan, she was found by divers in 1986 in Lake Huron, sitting upright with her masts still standing".
    - GL17 Sweepstakes: glass-bottom tour boats pass over her.
    - GL18 Regina: 1913 storm, "found upside down in 1986".
    - GL19 Charles S. Price: 1913, "found floating upside down ... the 'mystery ship'". Her depth is in conflict between sources.
    - GL20 Joseph S. Fay: hull on the beach by Forty Mile Point Lighthouse.
    - GL21 Pewabic: 1865 collision with her sister ship, copper salvage "for more than a century".
    - GL22 Monohansett: burned in 1907, all 12 saved.
    - GL24 Asia: 123 lost in 1882, not found. Wikipedia-only.
  - **Michigan:**
    - GL26 Rouse Simmons: the Christmas Tree Ship, 1912.
    - GL27 Lady Elgin: about 300 lost in 1860.
    - GL28 Le Griffon: La Salle's ship, 1679, never found.
    - GL29 Francisco Morazan: "rusting hull still stands above the water" off South Manitou Island.
    - GL31 Appomattox: one of the largest wooden ships, off a Milwaukee beach.
    - GL33 Fleetwing.
    - GL34 Niagara: a palace steamer burned in 1856.
    - GL35 Anna C. Minch: Armistice Day storm, 1940.
  - **Erie:**
    - GL36 Marquette & Bessemer No. 2: a car ferry that "vanished on a routine crossing in December 1909", never found.
    - GL37 Cortland.
    - GL38 G. P. Griffith: an 1850 fire, 241 to 289 lost.
    - GL39 Dean Richmond: "Rumored for decades to be a treasure ship", upside down.
    - GL40 Admiral and the Cleveco barge, 1942.
    - GL41 Anthony Wayne: an 1850 boiler explosion, found 2006.
    - GL42 James B. Colgate: the "Black Friday" storm of 1916; the captain was the single survivor, on a raft.
    - GL43 Dundee.
  - **Ontario:**
    - GL44 Hamilton and Scourge: War of 1812 schooners, "filmed ... upright about 300 feet down, masts standing".
    - GL45 HMS Ontario: a 1780 Revolutionary War warship, "found in 2008 almost intact with both masts standing ... the oldest confirmed" (truncated in the CSV).
    - GL46 St. Peter.
    - GL47 David W. Mills: ran aground in forest-fire smoke, 1919.
    - GL48 George A. Marsh.
    - GL49 HMS St Lawrence: "The only Royal Navy ship of the line ever launched and sailed entirely on fresh water".
    - GL50 Hartford: "in 2020 a large hull section believed to be hers appeared on the beach".
- **Sourcing limits flagged in the Atlas itself:**
  - "Still Wikipedia-only: Bannockburn, Asia; Gunilda's second source is one sentence."
  - "Charles S. Price depth is 94 ft on Wikipedia against 47 to 64 ft from a preserve page that could not be read."
  - Several Lake Erie wrecks "stand on Wikipedia alone": Atlantic, G. P. Griffith, Anthony Wayne, James B. Colgate, Success.

  [product/atlas/README.md](../../product/atlas/README.md); [product/atlas/research-notes-v2.md](../../product/atlas/research-notes-v2.md)

### Inferences
- **Best fit with what worked** (a found / preserved / still-standing wreck, ideally a recent official find, in the Atlas so the QR moment is natural, and on the source-rich lakes Superior and Huron):
  - GL12 Western Reserve: found 2024, a striking "bow on top of the stern" fact.
  - GL03 Kamloops: lost 50 years.
  - GL16 Cornelia B. Windiate: "wrong lake" for 111 years, standing masts.
  - GL18/19 Regina and Charles S. Price: the 1913 storm's "mystery ship". This links to video 6, so check the overlap.
- **Answers to "something older":** GL45 HMS Ontario and GL44 Hamilton and Scourge. Both are standing, masted wrecks found by survey. They would also be the channel's first Lake Ontario story. No video has told a Lake Ontario or Lake Erie wreck: Lake Erie appears only in video 2's 1844 seiche and video 8's salt mine.
- **Death-heavy subjects:** GL27, GL38 and GL24 (hundreds lost) are risky under the "repeatedly using disturbing themes" concern. They need extra care, or should be avoided for a "premium" release.
- **Weak source bases:** GL06, GL24, GL08 and most Lake Erie rows. They would need fresh two-source research before scripting.
- **The 15 Dec viewer suggestion** (the Savona, and a September 1913 Apostle Islands loss) is not an Atlas wreck. The QR moment would then need a different Atlas tie-in.

### Gaps
- No Atlas sales figures (Selar or Gumroad) are recorded, so the plugs' effect is unknown.
- Whether the Atlas is live on Gumroad as of 15 Dec is not stated in the Atlas files: [product/atlas/listing.md](../../product/atlas/listing.md) still names Selar. The Gumroad link appears in [video-12/upload.md](../../video-12/upload.md) and [video-13/notes.md](../../video-13/notes.md).
- The coverage check was a name search of scripts, voiceover files and upload notes. A wreck shown only in a picture or a map label would not have been caught.
