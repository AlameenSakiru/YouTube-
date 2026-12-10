# Great Lakes Files: what the channel's own records say, for choosing video 11 (as of 10 December 2026, 22:36 UTC)

Scope: project files only (tracker, monitoring logs, upload notes, scripts, research and docs). research_notes/ and reports/ were not read. Links are relative to this file. "Public" views are the public counter logged by the monitor script about every 2 to 3 hours. It lags Studio and sometimes freezes for hours (video 1: 3 public against 14 in Studio at 9 hours; video 8: 504 public against 856 in Studio at 8 hours), so public numbers are approximate. Values at 24/48/72 hours are linear interpolations between logged rows, computed from [tracker/public-stats.csv](../../tracker/public-stats.csv) (1,425 rows, 12 Nov to 10 Dec 22:36 UTC; LF and CRLF endings mixed, all rows parse) with the publish times in each monitoring log.

## 1. Performance table, videos 1 to 10

### Takeaway
Two videos carry the channel: video 4 (354,399) and video 3 (118,348). Both started slowly and broke out 4 to 6 days after going live. After those breakouts, the shipwreck stories (6, 7 and 10) reached 9,000 to 20,000 views and the non-wreck stories (8 and 9) reached 1,200 to 4,400. Video 10 is the strongest new video since video 4: 19,595 at about 73 hours, still gaining about 6,000 a day. Studio figures exist for only videos 1, 2, 7, 8 and 9, plus partial ones for 3 and 4.

### Cited Findings

| # | Published (UTC) | Topic | Format | Title (live now; earlier titles) | Thumbnail | Length | Public views ~24 h / ~48 h | Views 10 Dec 22:36 |
|---|---|---|---|---|---|---|---|---|
| 1 | Thu 12 Nov, ~17:45 | 1954 Chicago meteotsunami | Explainer (natural disaster) | "The Lake Michigan Tsunami That Killed 8 in Chicago on a Calm, Sunny Morning". First: "Lake Michigan Has Tsunamis, and Nobody in Chicago Saw This One Coming", changed 14 Nov between 06:03 and 12:03 | B/w "10 FEET" pier and wave, swapped 13 to 14 Nov for a colour film-grain lifeguard | 14:49 | ~46 / ~87 | 609 |
| 2 | Fri 13 Nov, 20:00 | 1844 Buffalo seiche | Explainer (natural disaster) | "Buffalo's Deadliest Natural Disaster Came From Lake Erie, Not Snow" (never changed) | "78 DEAD", a family on a roof at night | 14:11 | 34 / ~148 (gap in log) | 859 |
| 3 | Wed 18 Nov, 18:12 | Superior Shoal and the Edmund Fitzgerald (Hainault theory) | Investigation | "Something About the Edmund Fitzgerald's Wreck No Longer Makes Sense". First: "Did a Hidden Mountain Sink the Edmund Fitzgerald?", changed 21 Nov between 03:03 and 06:03 | Split view: freighter above, peak below, yellow "21 FEET" with an arrow (the rules file logs it as "big text left") | 16:28 | 18 / 25 | 118,348 |
| 4 | Tue 24 Nov, 07:00 (meant for 19:00; scheduled for AM by mistake) | The Straits of Mackinac drained: bridge foundations, Line 5, the Cedarville, a drowned river | "We Drained" hypothetical descent (another channel's format, now retired) | "We Drained the Water Under the Mackinac Bridge. Here's What Was Hidden" (never changed) | "295 FT BELOW", big text on the left over the drained strait | 13:12 | 14 / 281 (305 at ~50 h in the log) | 354,399 |
| 5 | Thu 26 Nov (US Thanksgiving), 19:00 | The Fitzgerald's graveyard off Whitefish Point | "We Drained" (retired) | "We Drained the Edmund Fitzgerald's Graveyard. Here's What Was Hidden." (never changed) | "240 LOST SHIPS" over the drained graveyard (the rules log says "check; likely big text left") | 15:24 | 75 / 469 (log, 48 h) | 10,117 |
| 6 | Sun 29 Nov, ~18:13 | SS Henry B. Smith (lost in the 1913 storm, found 2013) | Investigation (single-ship mystery, a 100-year search) | "A Ship Vanished in Lake Superior in 1913. It Was Found 100 Years Later" (never changed) | "100 YEARS LOST", big text on the left over the wreck | 13:21 | ~6,800 (22-hour gap in the log: 3,814 at 10.4 h, 8,603 at 32 h) / 11,275 (log) | 18,223 |
| 7 | Wed 2 Dec, ~05:40 | SS Cedarville (1965 collision near the Mackinac Bridge) | Investigation with a verdict | "A Freighter Sank Near the Mackinac Bridge. Her Captain Took the Blame" (never changed) | "HIS FAULT?", big text on the left over ships in fog | 11:44 | ~3,970 (4,103 at 25 h) / 7,194 (Studio) | 9,466 |
| 8 | Thu 3 Dec, ~20:08 | The ancient salt sea under the lakes, and the October 2026 flooding of the Fairport Harbor mine | Journey down (geology plus a mine today) | "Water Has Broken Into Ohio's Salt Mine Under Lake Erie" since about 11:20 on 10 Dec. First: "The Great Lakes Are Hiding an Ancient Sea of Salt, and Water Has Broken Into It" | "2,000 FT BELOW", big text on the left over the lake and mine | 16:04 | 1,475 (24.5 h) / 3,098 (Studio: 2,819 in 48 h) | 4,363 |
| 9 | Sat 5 Dec, ~15:30 | The deepest point of Lake Superior: 1985 submersible, 1986 time capsule, 2026 robot | Three visits, two timelines | "A Robot Reached the Very Bottom of Lake Superior. Nobody Had Been There in 40 Years" since 6 Dec between 06:37 and 08:36. First: "People Reached the Moon Before the Very Bottom of Lake Superior" | Left/right split, "1969" over an astronaut, "1985" over the submarine | 12:51 | 474 / 760 (49 h) | 1,229 |
| 10 | Mon 7 Dec, ~21:30 (scheduled for 19:00; the time was inferred from the public "1h ago" at 22:37) | Ironton and Ohio, 1894 collision in Lake Huron; found 2017 and 2019, announced 2023 | "One night by the clock, then the search by the map" | "A Ship From 1894, Perfectly Preserved at the Bottom of Lake Huron" (never changed) | "STILL STANDING", big two-colour text across the top over a full-frame wreck | 15:26 | ~5,076 (4,907 at 23 h) / 13,338 (49 h) | 19,595 |

Sources: [tracker/public-stats.csv](../../tracker/public-stats.csv); [video-01/monitoring.md](../../video-01/monitoring.md) to [video-10/monitoring.md](../../video-10/monitoring.md); [video-01/upload.md](../../video-01/upload.md) to [video-10/upload.md](../../video-10/upload.md) for titles, backups, lengths and thumbnails; [research/channel-safety-rules.md](../../research/channel-safety-rules.md) (format, title-shape and thumbnail logs); [scripts/01-lake-michigan-tsunami.md](../../scripts/01-lake-michigan-tsunami.md) for video 1's first thumbnail.

Studio figures on record (all from the monitoring files):
- **Video 1:** at 9 h: 14 views, 180 impressions, 4.4% click rate, Suggested 9 of 14. At 15 h: 647 impressions, 3.9%, Suggested 80%. At 25 h: 1,200 impressions, **2.8%**, Suggested 43 of 54. At 37 h: average view **6:27 (43.5%)**, about 74% still watching at 30 s. YouTube placed it next to weather-disaster, hidden-places and sea-history videos. — [video-01/monitoring.md](../../video-01/monitoring.md)
- **Video 2:** at 11 h: 256 impressions, **2.3%**, Suggested 70%. At ~90 h (17 Nov): 423 views, 412 of them from YouTube recommendations; average view **2:46 (19.6%)**; 64% at 30 s; steep losses from 1:00 to 4:20, where the science and background sections sit. — [video-02/monitoring.md](../../video-02/monitoring.md)
- **Video 3:** views and watch hours only: 3.2K views and 157 h (26 Nov), 6.7K and 312 h (27 Nov), 19.8K and 917 h (28 Nov 08:19), 28.0K and 1.2K h (28 Nov 21:41), which works out to about 2:47 to 2:57 a view. No impressions, click rate or traffic sources were recorded. — [video-03/monitoring.md](../../video-03/monitoring.md). Conflict: video 5's script says video 3 "held viewers for about 7 minutes on average (about 43% of 16:28)" — [scripts/05-fitzgerald-graveyard-drained.md](../../scripts/05-fitzgerald-graveyard-drained.md); no screenshot of that figure is logged.
- **Video 4:** 8.7K views and 351 h (28 Nov 19:24); 17.6K and 742 h (28 Nov 21:39; "about 2:32 a view"). The retention screenshot from 3 Dec: average **4:27 (33%)** of 13:12; about 95% falling to 43% in the first 70 s (setup, channel intro, subscribe ask); almost flat from 43% to 30% through the descent; a slide from about 11:00 at the like/subscribe ask and the wind-down. No impressions, click rate or traffic sources. — [video-04/monitoring.md](../../video-04/monitoring.md)
- **Videos 5 and 6:** no Studio figures (video 6's screenshots "never arrived"). — [video-05/monitoring.md](../../video-05/monitoring.md), [video-07/monitoring.md](../../video-07/monitoring.md)
- **Video 7** (about 48 h): 7,194 views, 179 watch hours, **28.0K impressions, 4.9%**, **Browse 94.7%**, Suggested 1.8%. Average view **3:27 (29.5%)**; 62% at 0:30; about 33% by 1:30; about 22% at the end. — [video-07/monitoring.md](../../video-07/monitoring.md)
- **Video 8:** at about 8 h: 2.9K impressions, 5.1%, 856 views (Browse 783). At about 59 h: 3.7K views, 87.4 watch hours, **+2 subscribers**, **12.8K impressions, 5.4%**, average view **4:20 (27%)**, **Browse 95.4%**, channel pages 1.2%, end screens 0.9%, Suggested 0.7%. The log's diagnosis: "The click rate is healthy: the limit is how widely YouTube showed it, likely because the topic is new for this audience." — [video-08/monitoring.md](../../video-08/monitoring.md)
- **Video 9:** at about 15 h: 422 views, 1.9K impressions, **3.3%**, Browse 85.6%. At about 72 h: 908 views, 28.3 watch hours, **0 subscribers**, **3.9K impressions, 3.7%** overall (about 4.0% since the retitle), average view **4:45 (37%)**, "the best share of any recent video", Browse 83.6%, channel pages 5.1%, end screens 4.0%, notifications 2.9%. "The limit is impressions ... not retention." — [video-09/monitoring.md](../../video-09/monitoring.md)
- **Video 10:** no Studio figures yet; the 48-hour Reach and Engagement screenshots were requested on 9 Dec at 22:36. — [video-10/monitoring.md](../../video-10/monitoring.md)
- **Channel:** 4,520 subscribers when video 10 launched, 4,860 at 22:36 on 10 Dec. The channel passed 1,000 subscribers on 29 Nov (06:37) during video 4's breakout. — [video-10/monitoring.md](../../video-10/monitoring.md), [video-04/monitoring.md](../../video-04/monitoring.md), [tracker/public-stats.csv](../../tracker/public-stats.csv)

Title-change outcomes:
- **Video 1 (14 Nov):** changed together with the thumbnail; the "result after 48 hours" column was never filled in. — [video-01/monitoring.md](../../video-01/monitoring.md)
- **Video 3 (21 Nov):** 26 to 36 public views in the next 48 hours. "A small lift, too small to be sure of." — [video-03/monitoring.md](../../video-03/monitoring.md)
- **Video 9 (6 Dec):** the click rate rose from 3.3% to about 4.0%, but views ran at about 9 an hour both before and after the change. "Title helped a little." — [video-09/monitoring.md](../../video-09/monitoring.md)
- **Video 8 (10 Dec):** made because other channels' Fairport Harbor videos that name Ohio or Lake Erie have 189K to 375K views; the click rate was already 5.4%, so "low expectations", to be judged on 17 Dec. — [video-08/monitoring.md](../../video-08/monitoring.md). The tracker shows 4,340 at 10:36 and 4,363 at 22:36: +23 in 12 hours, against 5 to 8 an hour before the change. This is likely counter lag, so it is too early to judge. — [tracker/public-stats.csv](../../tracker/public-stats.csv)

### Inferences
- The packaging rule ("change the title or thumbnail if the click rate is under 4% after 1,000 impressions") has never produced a clear view lift on this channel. Where Studio data exists (videos 7, 8 and 9), impressions, not the click rate, set the ceiling.
- Retention share did not predict views: video 1 held 43.5% and has 609 views; video 9 held 37% and has 1,229; video 4 held 33% and has 354K.

### Gaps
- No impressions, click rate or traffic sources for videos 3, 4, 5, 6 or 10, so the two breakouts cannot be broken down by source.
- No retention graphs for videos 6, 8, 9 or 10 (only averages for 8 and 9).
- Video 3's average view is recorded two ways (about 7 minutes in the script notes; about 2:48 from Studio views and hours). Video 4 has the same problem (2:32 on 28 Nov against 4:27 on 3 Dec). Studio's processing lag during a breakout is the likely cause, but it is not confirmed.
- Video 10's exact publish time is unknown (about 21:30 by inference; scheduled for 19:00).

## 2. Growth curves: videos 3, 4, 6, 7, 9 and 10

### Takeaway
There are two patterns. The two breakouts (3 and 4) sat near zero for days, then exploded 4 to 6 days after going live, overnight in the US. Every later video peaked in its first 1 to 3 days and then decayed. Video 10 is above every video at the same age (24 to 73 hours). Its daily gain is not decaying the way videos 6 and 7 did, and on 10 Dec it gained about as many views as video 4.

### Cited Findings
Public views by age, interpolated from [tracker/public-stats.csv](../../tracker/public-stats.csv):

| Age | V3 | V4 | V6 | V7 | V8 | V9 | V10 |
|---|---|---|---|---|---|---|---|
| 3 h | 3 | 0 | 292 | 325 | 84 | 187 | 230 |
| 12 h | 10 | 2 | ~4,160 (gap) | 1,906 | 816 | ~370 (gap) | 3,159 |
| 24 h | 18 | 14 | ~6,770 (gap) | 3,969 | 1,376 | 470 | 5,076 |
| 48 h | 25 | 281 | 11,236 | 6,482 | 3,048 | 752 | 13,001 |
| 72 h | 28 | 628 | 13,406 | 8,226 | 3,845 | 885 | 19,393 |
| 5 days | 42 | 66,039 | 15,715 | 9,175 | 4,164 | 1,161 | — |
| 7 days | 1,515 | 234,591 | 17,223 | 9,373 | 4,345 | — | — |
| 10 days | 22,472 | 295,556 | 18,071 | — | — | — | — |
| 14 days | 89,499 | 337,614 | — | — | — | — | — |

Views gained in each 24-hour day of age (day 1, day 2, ...):
- V6: 6,773 / 4,463 / 2,170 / 1,196 / 1,113 / 832 / 676 / 435
- V7: 3,969 / 2,513 / 1,744 / 570 / 379 / 109 / 89 / 56
- V8: 1,376 / 1,672 / 797 / 215 / 104 / 114 / 67
- V9: 470 / 282 / 133 / 119 / 157
- **V10: 5,076 / 7,925 / 6,392**
- V4: 14 / 267 / 347 / 159 / **65,252 / 98,519 / 70,033** / 37,631
- V3: 18 / 7 / 3 / 5 / 9 / 35 / **1,438 / 1,521**, then much larger surges from day 9

Computed from [tracker/public-stats.csv](../../tracker/public-stats.csv).

- **Last 24 hours (9 Dec 22:36 to 10 Dec 22:36):** V4 +7,173; **V10 +6,257**; V3 +935; V9 +193; V5 +139; V6 +125; V8 +83; V7 +61. — [tracker/public-stats.csv](../../tracker/public-stats.csv)
- **Video 3's take-off:** 76 → 104 on the evening of 24 Nov, then 104 → 270 (00:03 to 03:03 on 25 Nov, 55 an hour) and 270 → about 1,000 by 06:03 (about 240 an hour). That was "about 6 days after publishing, 3.5 days after the retitle". Bigger surges followed on 27 to 28 Nov (646, 716, then about 1,060 an hour, overnight in the US). It passed 10,000 on 28 Nov, 50,000 on 30 Nov and 100,000 on 4 Dec, with repeated rises "alongside video 4". — [video-03/monitoring.md](../../video-03/monitoring.md)
- **What the logs say triggered video 3:** the log names no trigger; the only change was the retitle 3.5 days earlier, judged "too small to be sure of". On 25 Nov, video 3 was the top result for "edmund fitzgerald" among that week's uploads (1,187 views), and Fitzgerald videos from other channels were drawing 81K to 466K in two weeks after the 10 November anniversary. — [video-03/monitoring.md](../../video-03/monitoring.md); [research/video-05-topic-2026-11-25.md](../../research/video-05-topic-2026-11-25.md)
- **Video 4's take-off:** first pickup on 25 Nov at 21:03 (36 → 94), "likely viewers arriving from video 3's breakout". The real breakout came on 28 Nov: 861 → 1,203 (14:37) → 6,130 (16:36, about 2,470 an hour), about 4.3 days after publishing. The log notes: "A Mackinac Bridge news video ('The Mackinac Bridge Just Took a Turn Nobody Saw Coming', Infinity News, 203K in 2 days) is in search right now." The peak was about 8,490 an hour (29 Nov, 04:37 to 06:37). It passed 100K on 29 Nov, 200K on 1 Dec, 300K on 4 Dec and 350K on 10 Dec (06:36), with renewed rises in the US evening and night through 10 Dec. — [video-04/monitoring.md](../../video-04/monitoring.md)
- **Video 6** went live while video 4 was at about 99,000 views and 5,000 an hour (1,540 subscribers), and rose every check for its first 10 hours (84, 191, 370, 470, then 780 an hour). — [video-06/monitoring.md](../../video-06/monitoring.md)
- **Video 7:** "First day ends at about 4,000, steady rather than breaking out"; at 37 hours "back near its first-day pace, not a breakout". — [video-07/monitoring.md](../../video-07/monitoring.md)
- **Video 9:** behind video 8 at the same age from about 5 hours on. It was "not yet showing in YouTube search for its own title" at 14.5 hours. — [video-09/monitoring.md](../../video-09/monitoring.md)
- **Video 10:** 94, 144, 228, then 563 an hour through its first US evening and night ("Breakout signs"). "Best first day since video 4": 4,907 at 23 hours, against video 7's ~4,000, video 8's 1,861 at 26.5 hours and video 9's 474. "Best 48 hours since video 4": 13,338 at 49 hours, "nearly double video 7 at 48 hours". It climbed in the US daytime for the first time on day 2 (473 an hour at 1:30 PM New York time), and passed video 6 to become the third most-viewed video on 10 Dec at 16:36. — [video-10/monitoring.md](../../video-10/monitoring.md)

### Inferences
- Both breakouts rode a wider audience surge on their subject (Fitzgerald anniversary season; Mackinac Bridge news), and video 4's first pickup was traffic from video 3. Then the two fed each other: their surges coincide on 27 to 29 Nov, 1 Dec and 4 Dec. This is inference: no traffic-source data was captured during either breakout.
- A slow first 72 hours did not mean failure for videos 3 and 4. Under the current subscriber base, though, every later video was mostly decided by its first 1 to 3 days of Browse impressions.
- Video 10's day-3 gain (6,392) is about three times video 6's day-3 gain (2,170). If it keeps decaying more slowly than 6 and 7, it is the channel's best candidate for a third breakout, and video 11 could ride its viewers the way videos 5 and 6 rode videos 3 and 4.
- The 500K stretch target: video 4 needs about 146K more and gained about 7.2K in the last day. At that rate it needs about 20 days, which is likely longer than the time to video 14 at the recent pace of one video every 1 to 3 days. This is arithmetic, not a forecast.

### Gaps
- Interpolated 24-hour values for videos 6 and 9 fall in gaps of 22 and 9 hours where checks were missed during session restarts.
- There is no traffic-source split for any breakout day, so "what triggered it" rests on timing and log commentary, not data.

## 3. Why each video did well or badly, and which topic features predict success

### Takeaway
On this channel, success has come from Great Lakes shipwrecks tied to a famous name or a "found / still there" discovery, told to the audience built by videos 3 and 4. Failures were topics that were new to that audience (geology and a mine, deep-lake science), even with a healthy click rate, and historical natural disasters with a year in the title (before the channel had an audience). Other channels' current success on a topic did not reliably transfer. The single biggest success factor, the "We Drained" format, is banned for video 11.

### Cited Findings
What the logs say per video:
- **1 and 2:** "Videos 1 and 2 (single historical events, '1954', '1844') got a 2.3 to 2.8% click rate" — [research/video-03-topic-2026-11-14.md](../../research/video-03-topic-2026-11-14.md). Video 1 "holds people; the click is the weak point" — [video-01/monitoring.md](../../video-01/monitoring.md). Video 2 lost viewers because "the opening tells the whole story, including the 78 deaths, then stops for science and background" — [video-02/monitoring.md](../../video-02/monitoring.md).
- **3:** chosen because "a hidden place, danger, a mystery with famous lost ships ... Bannockburn and Fitzgerald are both in the news cycle". The title was changed to lead with the ship because "people search for the ship, not the shoal" — [research/video-03-topic-2026-11-14.md](../../research/video-03-topic-2026-11-14.md). It stalled for 2.5 days; the question title "may be part of why it stalled (to confirm with its Studio numbers)" — [research/video-04-working-titles-2026-11-21.md](../../research/video-04-working-titles-2026-11-21.md).
- **4:** "the month's strongest pattern, on a place with a proven audience, and nobody has made a 'We Drained' video about the Mackinac Bridge". Copies on places already done got 110 to 3,142 views, "so being first matters" — [video-04/upload.md](../../video-04/upload.md); [research/video-04-working-titles-2026-11-21.md](../../research/video-04-working-titles-2026-11-21.md).
- **5:** lifted "likely from video 3" and "likely from video 4's end screen during its breakout" — [video-05/monitoring.md](../../video-05/monitoring.md).
- **6:** published during video 4's viral surge. Built on the "vanished, then found N years later" title pattern and on video 3's audience — [video-06/monitoring.md](../../video-06/monitoring.md); [research/video-06-topic-2026-11-27.md](../../research/video-06-topic-2026-11-27.md). A viewer called it "long drawn out" — [video-07/monitoring.md](../../video-07/monitoring.md).
- **7:** click rate fine (4.9%); losses in the first 90 seconds; "steady rather than breaking out" — [video-07/monitoring.md](../../video-07/monitoring.md). The topic file had judged single-ship videos from small channels at "about 7,000 to 15,000", and said videos 6 and 7 confirm it — [research/video-09-topic-2026-12-04.md](../../research/video-09-topic-2026-12-04.md).
- **8:** click rate healthy (5.1 to 5.4%), impressions low; "likely because the topic is new for this audience (not a shipwreck)" — [video-08/monitoring.md](../../video-08/monitoring.md). It had been picked because ten other videos on the flooded mine were "nearly all winning" (46K to 230K) — [research/video-08-topic-2026-12-03.md](../../research/video-08-topic-2026-12-03.md).
- **9:** picked as "the most proven subject in the niche" (others got 195K to 771K this year and 336K in 2 days that week), with a forecast of "Realistic range: 20,000 to 150,000" — [research/video-09-topic-2026-12-04.md](../../research/video-09-topic-2026-12-04.md). Result: 1,229 at 5 days. The comparison title drew 3.3%, and impressions (3.9K in 3 days) were the limit — [video-09/monitoring.md](../../video-09/monitoring.md). The viral versions on other channels used a false "Divers Reached..." title — [video-09/monitoring.md](../../video-09/monitoring.md). Video 9 also brought in a new "dive-log" look and a new female narrator voice — [video-09/monitoring.md](../../video-09/monitoring.md); [video-09/voice-handoff.md](../../video-09/voice-handoff.md).
- **10:** chosen because the demand was "not channel-driven" (Last Known Depth TV, a small channel: 60,860 in 7 days, against 8,126 and 380 for its other videos), with "no long, careful documentary" on the story, and published while that video was still being pushed — [research/video-10-topic-2026-12-06.md](../../research/video-10-topic-2026-12-06.md); [research/video-10-competition-2026-12-07.md](../../research/video-10-competition-2026-12-07.md). The title was "built on proven words": "perfectly preserved", "found", "at the bottom of" — [scripts/10-ironton-and-ohio.md](../../scripts/10-ironton-and-ohio.md). The script itself flags a weak point: "It is a 'found after a century' story. Video 6 had the same broad shape." — [scripts/10-ironton-and-ohio.md](../../scripts/10-ironton-and-ohio.md).
- **Publish time:** "The winners went out at every hour and on every day. Publish time did not decide which of them broke out; the topic, title and thumbnail did." — [research/publish-timing-2026-11-19.md](../../research/publish-timing-2026-11-19.md). Video 4 went out at 07:00 UTC by mistake and became the biggest — [video-04/monitoring.md](../../video-04/monitoring.md).
- **Niche-wide title test** (1,467 titles, 66 small channels, 11 Nov): "Hiding/nobody talks about" 43% breakout rate, "Still" 29%, danger words 28%, a year in the title 16%, hype words 15%, **two sentences 11% (worst)** — [docs/06-niche-research.md](../../docs/06-niche-research.md). Our own two-sentence titles: video 6 (18.2K), video 7 (9.5K), video 9 after its retitle (1.2K) — [tracker/public-stats.csv](../../tracker/public-stats.csv).

### Inferences
Features that seem to predict success for us, with evidence strength:
1. **A specific Great Lakes shipwreck as the subject** (moderate). After the breakout, the wreck videos (6, 7, 10) reached 9.5K to 19.6K; the non-wreck videos (8, 9) reached 1.2K to 4.4K. That is only five videos, and topic is confounded with title, thumbnail, voice (video 9) and the date of release.
2. **A "found / still there / preserved" discovery angle, ideally a recent official find** (moderate to weak). Videos 6 and 10 are the two best videos made since the breakouts. Video 6 is confounded by video 4's viral traffic.
3. **A famous anchor name with a huge existing audience, such as the Edmund Fitzgerald or the Mackinac Bridge** (moderate as a requirement for a breakout, weak on its own). Both breakouts had one, but video 5 (Fitzgerald, about 10K) and video 7 (Mackinac Bridge, about 9.5K) did not break out.
4. **Fit with the audience that videos 3, 4 and 10 built** (moderate). Browse made up 84 to 95% of traffic on videos 7 to 9, and the video 8 log explicitly ties its low impressions to a "new for this audience" topic.
5. **A demand signal from one small channel, with no long documentary yet** (weak, n=1, video 10). Topics flooded by many copies (video 8's ten videos; video 9's dozens of copies) did not convert for us.

Features that seem to predict failure:
1. **Topics outside wrecks (geology and mining, deep-lake science), even when they are trending elsewhere** (moderate: videos 8 and 9 both ended up impression-starved).
2. **Clever comparison titles** (weak: video 9 drew 3.3%).
3. **Historical natural disasters with a year in the title** (weak: videos 1 and 2 drew 2.3 to 2.8%, but the channel had no audience then).

Not predictive: retention share; publish hour; title tweaks after launch.

Caution: the most successful video's defining features (a hypothetical "drained" premise and another channel's title template) cannot be reused (section 5).

### Gaps
- There is no controlled comparison: topic, title shape, thumbnail format, voice and look changed together on almost every video.
- Video 10's Studio data (impressions, click rate, traffic sources) is not in yet, so it is unknown whether its lead came from Browse among existing subscribers, from Suggested next to the Last Known Depth TV video, or from search.

## 4. Viewer requests and audience facts

### Takeaway
The commenters are locals, sailors, divers and lake families. They correct details, share family stories and argue over theories with a verdict. They have asked for salt mines (done in video 8, which underperformed), WWII planes in Lake Michigan, the Mackinac Bridge's history, the Straits' other wrecks, more ships "found years later", how the lakes formed, and "drain Lake Michigan" (format retired). The comment lessons cover only videos 3 to 5 (to 29 November).

### Cited Findings
- **Who is watching:** "Michiganders who have crossed the bridge for 60 years, a retired mariner, a sailor's son, people who dive the wrecks. They spot every wrong detail, and they love sharing what they know." Theory debates (the Fitzgerald: the shoal, the hatches, the hull, the waves, the captain) "brought the longest threads. The guess and verdict questions work." — [research/viewer-feedback-lessons.md](../../research/viewer-feedback-lessons.md)
- **Ideas viewers raised:** "the salt mines under Detroit and Lake Huron, left by an ancient sea (a 64-year-old Michigander subscribed over it); World War II planes in Lake Michigan; the Mackinac Bridge's own history; the Straits' other wrecks; more lost ships 'found years later'". Also an appetite for geology: "viewers added that glacial lakes drained across the Upper Peninsula; there is appetite for how the lakes formed." — [research/viewer-feedback-lessons.md](../../research/viewer-feedback-lessons.md)
- **Viewer requests such as "drain Lake Michigan"** are explicitly excluded by rule 13: "A Lake Michigan video must use a different format and title shape." — [research/channel-safety-rules.md](../../research/channel-safety-rules.md)
- **Viewers asked about the Cedarville** after video 4 — [video-07/upload.md](../../video-07/upload.md). Video 5 answered a debate in video 3's comments (the load line, the keel, the vents) — [scripts/05-fitzgerald-graveyard-drained.md](../../scripts/05-fitzgerald-graveyard-drained.md).
- **Complaints:**
  - AI pictures: "By 29 November four viewers had complained about the AI pictures, one unsubscribed over it, and the complaints grow as the videos reach people outside the core audience."
  - The AI voice.
  - Mispronunciation: "Salt Sant Marie" (three viewers; one called the channel a scam).
  - Wrong wreck condition: the Cedarville is not "in two pieces".
  - The disputed location of Superior Shoal.

  [research/viewer-feedback-lessons.md](../../research/viewer-feedback-lessons.md); [video-04/monitoring.md](../../video-04/monitoring.md)
- **Search suggestions seen while tagging video 9:** "what's at the bottom of lake michigan" and "what's at the bottom of the great lakes" ("a future video"). "bodies at the bottom of lake superior" and "lake superior never gives up her dead" are heavily searched but not used under the no-detail-about-the-dead rule. — [research/video-09-tags-2026-12-05.md](../../research/video-09-tags-2026-12-05.md)
- **Community posts drafted 9 Dec:** a video 10 poll ("Do you cut her loose?"), a quiz, an Atlas image post, and a lake poll ("Which lake should our next story come from?") marked "Only post this if the result will really decide the next video." — [research/community-posts.md](../../research/community-posts.md)
- **Subscriber conversion varies a lot by video:** video 8 brought +2 subscribers in 59 hours and video 9 brought 0 in 72 hours. Video 10's launch window gained +280 channel-wide in about 55 hours. Video 4's breakout added 149 in 2 hours at its peak. — [video-08/monitoring.md](../../video-08/monitoring.md); [video-09/monitoring.md](../../video-09/monitoring.md); [video-10/monitoring.md](../../video-10/monitoring.md); [video-04/monitoring.md](../../video-04/monitoring.md)

### Inferences
- The viewer ideas that match the success features in section 3 are "more lost ships found years later" and "the Straits' other wrecks". The salt-mine request was honoured (video 8) and did poorly, so a viewer request alone is weak evidence of demand.
- A verdict or vote structure suits the commenters, but videos 6 and 7 already used it (rule 12 asks for varied structures).

### Gaps
- No comment log exists for videos 6 to 10 apart from isolated notes ("long drawn out" on video 6; expected comments on video 10). The viewer-feedback file ends on 29 November.
- There is no record of whether any of the four community posts went up, or of their results.
- No demographic data (age, country, gender) is recorded anywhere. Video 1's placement next to weather-disaster, hidden-places and sea-history videos is the only Studio audience-affinity note.

## 5. Hard constraints for video 11

### Takeaway
Video 11 must:
- use our own format (no "We Drained");
- not be a third video in a row in video 10's format;
- avoid the big-text-across-the-top thumbnail;
- be at least 15 minutes;
- open with a reveal within about 40 seconds and no ask in the first minute;
- treat the dead as graves;
- stay neutral on politics;
- carry two sources per fact in the description;
- carry the AI disclosure.

The format and title-shape log is out of date: it stops at video 9's original title and has no row for video 10.

### Cited Findings
Format and title shape:
- **Rule 1:** "No more than two videos in a row in the same format." This covers title shape too: "no more than two videos in a row with the same title shape, and never three in a row with the same format. Check this table before choosing every title, and add a row when a video is published." — [research/channel-safety-rules.md](../../research/channel-safety-rules.md)
- **The log as written:**
  - Formats: 1 and 2 explainer; 3 investigation; 4 and 5 "We Drained"; 6 and 7 investigation; 8 journey down; 9 "(planned)" three visits.
  - Title shapes: 6 and 7 "A ship [event] in [place]. [Twist]."; 8 "plain statement of a news event with a named place" since the retitle; 9 listed as "[A] happened before [B]".

  [research/channel-safety-rules.md](../../research/channel-safety-rules.md)
- **What the log misses:**
  - Video 9's live title since 6 Dec is the two-sentence shape again ("A Robot Reached the Very Bottom of Lake Superior. Nobody Had Been There in 40 Years") — [video-09/upload.md](../../video-09/upload.md).
  - Video 10 has no row. Its title shape is "a phrase with a year and a place" ("A Ship From 1894, Perfectly Preserved at the Bottom of Lake Huron"), and its format is "one night by the clock, then the search by the map", described as new for the channel — [scripts/10-ironton-and-ohio.md](../../scripts/10-ironton-and-ohio.md).
- **"We Drained" is retired:** "another channel's format ... retire it from video 6 on". Rule 13: "Never turn the biggest video into a format", including viewer requests such as "drain Lake Michigan". — [research/channel-safety-rules.md](../../research/channel-safety-rules.md)
- **Rule 12, script structure:** "different openings (cold open, a question, a quote, the ending first), different chapter counts and lengths, different endings (verdict, open question, a return to the start, a quiet close). No fixed beat sheet reused from video to video." — [research/channel-safety-rules.md](../../research/channel-safety-rules.md)

Thumbnail:
- **Rule 11:** videos 3 to 8 all used big bold text on the left; from video 9, rotate between "a before/after split, a single object with no text, a small boxed label in a corner, a close-up face or detail, a map with one mark". The log's note for video 11: "Video 11 should not use big text across the top: pick a split, no text, a small boxed label, a close-up detail or a map with one mark." Video 10's first idea, "125 YEARS LOST", was dropped because it repeated video 6's "100 YEARS LOST". — [research/channel-safety-rules.md](../../research/channel-safety-rules.md)
- **Title and thumbnail honesty:** "must be facts the video delivers ... No disasters that did not happen, and no 'what they found will shock you'"; no death-toll numbers in titles or thumbnails (applied in video 7's check: "No shock, no death toll in the title"; thumbnail "a fact, not a shock line ... no death-toll number"). — [research/channel-safety-rules.md](../../research/channel-safety-rules.md); [research/video-07-topic-2026-12-01.md](../../research/video-07-topic-2026-12-01.md)

Length:
- Video 10 "must be at least 15:00"; its script ran "about 15 to 16 minutes (the user asked for at least 15)", and the final cut was 15:26 with the voice slowed 4% — [video-10/voice/README.md](../../video-10/voice/README.md); [scripts/10-ironton-and-ohio.md](../../scripts/10-ironton-and-ohio.md); [video-10/monitoring.md](../../video-10/monitoring.md).
- Earlier, video 8 was lengthened from 9 minutes to 14 to 15 "at the user's request", "Nothing was padded: every addition is a new reveal with its own sources" — [scripts/08-salt-sea.md](../../scripts/08-salt-sea.md).
- The kit's plan is "faceless documentaries of about 15 minutes" — [README.md](../../README.md).

Retention:
- First reveal within about 40 seconds; no channel introduction and no subscribe ask in the first minute; a "going deeper" counter and a new reveal every minute or so; asks after a payoff, in the flat middle, short; "End fast: once the last reveal is done, wrap up in under a minute." — [research/viewer-feedback-lessons.md](../../research/viewer-feedback-lessons.md)
- Do not tell the whole story up front; no science or background block in the first five minutes; something new about every minute — [research/video-03-topic-2026-11-14.md](../../research/video-03-topic-2026-11-14.md).
- The channel's own threshold is 65% still watching at 30 seconds (from video 1's monitoring rules) — [video-01/monitoring.md](../../video-01/monitoring.md).
- Losses on videos 4 and 7 were in the first 70 to 90 seconds — [video-07/monitoring.md](../../video-07/monitoring.md).

Deaths:
- "Wrecks are graves. No detail about bodies, no speculating about the crew's last moments, no blaming a dead captain as fact" — [research/viewer-feedback-lessons.md](../../research/viewer-feedback-lessons.md).
- "Deaths are told with respect: no remains, no gore, no lingering on suffering". "Use numbers as facts, not as shock" — [research/channel-safety-rules.md](../../research/channel-safety-rules.md).
- "Lake Superior never gives up her dead": "one careful sentence at most" — [research/video-09-topic-2026-12-04.md](../../research/video-09-topic-2026-12-04.md).
- Avoid repeated disturbing themes (loss) without "a cohesive story"; each video "must teach something real (history, science, how and why)" — [research/channel-safety-rules.md](../../research/channel-safety-rules.md).

Politics:
- "Politics (Line 5, the tunnel, named politicians): stay neutral in videos and replies. Never take a side" — [research/viewer-feedback-lessons.md](../../research/viewer-feedback-lessons.md).
- The community posts repeat "nothing political (no Line 5)" — [research/community-posts.md](../../research/community-posts.md).
- In ongoing news: "no guessing at the cause, no blame" — [research/video-08-topic-2026-12-03.md](../../research/video-08-topic-2026-12-03.md).
- Living people: "only what they have said or done on the record" — [research/video-09-topic-2026-12-04.md](../../research/video-09-topic-2026-12-04.md).

Sources:
- "Every video is its own researched story, with sources in the description and a fact-check table in its script notes" (rule 3) — [research/channel-safety-rules.md](../../research/channel-safety-rules.md).
- The About page promises "checked against at least two sources" — [channel/about.md](../../channel/about.md).
- Check each wreck's condition and position "against the preserve, a dive guide or a survey report as well as Wikipedia", and say "according to" when sources disagree — [research/channel-safety-rules.md](../../research/channel-safety-rules.md).
- Pronunciation table; on-screen note when spelling differs from speech — [research/viewer-feedback-lessons.md](../../research/viewer-feedback-lessons.md).

AI disclosure and images:
- "Always tick 'Altered or synthetic content: Yes' while the pictures are AI illustrations, and say so in the description" (rule 7).
- Every picture must match its line and be historically right.
- Reuse our own images at about 10% of shots or less; "Never reuse other people's footage or images".
- Real public-domain photos only where they exist, labelled.

[research/channel-safety-rules.md](../../research/channel-safety-rules.md); [research/viewer-feedback-lessons.md](../../research/viewer-feedback-lessons.md). Other channels' and agencies' footage was not used in videos 9 and 10, only linked — [video-10/upload.md](../../video-10/upload.md).

Other rules:
- Fresh calls to action for each video (rule 2).
- Honest metadata, with tags only for what is in the video (rule 6).
- No guilt or fake urgency in asks ("it helps a small channel" at most).
- Never buy views or use automated engagement (rule 10).

[research/channel-safety-rules.md](../../research/channel-safety-rules.md)

### Inferences
- Format: video 10 is a single-ship discovery story with a night-of-the-disaster half and a search half. Another single-wreck story would be allowed by rule 1 (two in a row), but it should use a visibly different structure (rule 12). Its script already flagged its theme as close to video 6's.
- Title shape: the two-sentence "A ship did X. Twist." shape is now on three of the last five videos (6, 7 and the live title of 9). It is also the niche's weakest title feature (11%). Avoiding it would reduce the "titles follow one pattern" risk. Video 10's "phrase with a year and a place" shape could be used once more under the rule, but a new shape is safer.
- Thumbnail: avoid both big text on the left (videos 3 to 8) and big text across the top (video 10). The split was used once (video 9). A single object with no text, a small boxed label, a close-up detail, or a map with one mark have not been used.

### Gaps
- The 15-minute minimum is written down only in the video 10 files. No standing rule in the rules file says it applies to every future video (the brief for this research states that it does).
- The format log needs rows for video 9's live title and for video 10. The thumbnail log has "(check; likely big text left)" for video 5 and describes video 3 differently from the video 3 monitoring file.

## 6. Topics already used, and topics researched before video 10 and rejected or postponed

### Takeaway
Used: two Lake Michigan/Erie natural disasters, three Lake Superior stories (two of them on the Fitzgerald), the Straits of Mackinac twice (drained, and the Cedarville), the salt mine under Lake Erie, the deepest point of Superior, and the Ironton in Lake Huron. The recurring rejection reasons were "flooded by small-channel copies that all fail" (WWII carriers, Morrell, Niagara for English small channels, lighthouse keepers), "only specialist channels win" (Badger, single famous ships), "cold or weak" (Soo Locks, Chicago River, lost villages, Lake Michigan "bottom"), "politics" (Line 5 tunnel) and "already done by us" (the Fitzgerald after its anniversary season). Ice-age lakes, the last dives to the Fitzgerald, the Morrell "later in the year", Niagara 1969 "if small channels start being picked up", and the caribou hunting ground under Lake Huron were left open.

### Cited Findings
Used (see the table in section 1):
- 1954 Chicago meteotsunami; 1844 Buffalo seiche — [docs/04-video-briefs.md](../../docs/04-video-briefs.md)
- Superior Shoal and the Fitzgerald — [research/video-03-topic-2026-11-14.md](../../research/video-03-topic-2026-11-14.md)
- Straits of Mackinac: bridge, Line 5, Cedarville, Mackinac Falls, drowned river — [scripts/04-mackinac-bridge-drained.md](../../scripts/04-mackinac-bridge-drained.md)
- Whitefish Point graveyard wrecks (Saturn, Allegheny, Myron, Miztec and others) — [scripts/05-fitzgerald-graveyard-drained.md](../../scripts/05-fitzgerald-graveyard-drained.md)
- Henry B. Smith and the 1913 storm — [scripts/06-henry-b-smith.md](../../scripts/06-henry-b-smith.md)
- Cedarville — [scripts/07-cedarville.md](../../scripts/07-cedarville.md)
- The salt sea; the Fairport Harbor, Detroit, Cleveland and Goderich mines; Retsof — [scripts/08-salt-sea.md](../../scripts/08-salt-sea.md)
- The deepest point of Superior: the 1985 dive, the capsule, the 2026 robot, "zombie" trout — [research/video-09-topic-2026-12-04.md](../../research/video-09-topic-2026-12-04.md)
- Ironton, Ohio and Moonlight, in the Thunder Bay sanctuary — [scripts/10-ironton-and-ohio.md](../../scripts/10-ironton-and-ohio.md)

The Atlas product lists the Ironton as wreck 15, with the Windiate (16), Pewabic (21) and Monohansett (22) in the same sanctuary — [research/video-10-topic-2026-12-06.md](../../research/video-10-topic-2026-12-06.md).

Rejected or postponed, with the numbers recorded at the time:

| Topic | When and where | Numbers then | Verdict and reason |
|---|---|---|---|
| Detroit salt mine | 13 Nov, [docs/04-video-briefs.md](../../docs/04-video-briefs.md) | Five small channels' near-identical videos got 2 to 199 views | Postponed; later folded into video 8 |
| 9,000-year-old caribou hunting ground under Lake Huron | 11 Nov brief, [docs/04-video-briefs.md](../../docs/04-video-briefs.md) | None measured | Never made; no rejection recorded |
| Niagara Falls turned off, 1969 | 21 Nov, 3 Dec, 4 Dec ([video-04 working titles](../../research/video-04-working-titles-2026-11-21.md), [video-08 topic](../../research/video-08-topic-2026-12-03.md), [video-09 topic](../../research/video-09-topic-2026-12-04.md)) | All-time about 1.2M, 670K, 586K. A Korean channel got 214K in 2 days (3 Dec), then 252K in 3 days (4 Dec). English small channels got 5,348; 2,260; 1,512; 1,026 and lower | "Too late" (21 Nov); "keep for later" / "if small channels start being picked up" |
| 1913 storm (whole storm) | Brief 5; 4 Dec table | Scary Interesting 2.6M, Big Old Boats 673K and 491K (all time); "under 15,000 for honest documentaries" this month | Weak; covered partly by video 6 |
| Soo Locks / Poe Lock, 1,000-foot freighters, Welland Canal, Isle Royale, lost villages, Christmas Tree Ship | 3 Dec and 4 Dec | "under 250,000" best; "under 25,000 for documentaries" / "under 15,000" | Weak |
| Lighthouse keepers in winter | 21 Nov, [video-04 working titles](../../research/video-04-working-titles-2026-11-21.md) | 731K and 1.3M; a dozen copies under 1,500; Stannard Rock already 604K | Too late |
| Carl D. Bradley | 27 Nov, 1 Dec | Maritime Horrors 1.56M, Big Old Boats 750K/752K | Backup; "heavily covered" |
| Lake Michigan Triangle | 27 Nov, 4 Dec | HISTORY 616K; this month 6,931; 3,169; 539 | "Mostly paranormal, too close to 'nonsensical'"; "Cold" |
| Flight 2501 | 27 Nov | Obscurities 318K | Listed only |
| SS Daniel J. Morrell | 1 Dec, [video-07 topic](../../research/video-07-topic-2026-12-01.md) | 996K, 358K, 253K all time; at least 10 small anniversary videos that month, all under 6,500 | "Flooded"; "moves to later in the year" |
| WWII aircraft carriers and planes in Lake Michigan (also a viewer idea) | 1 Dec, 3 Dec | 1.77M, 248K all time; "nine new videos, best 1,510" | "Flooded and failing ... Dropped" |
| Building the Mackinac Bridge / bridge history (also a viewer idea) | 1 Dec, 3 Dec, 4 Dec | 1.02M, 888K; 101K in 13 days; small channels 1,393, 1,171, 658. On 4 Dec, 292K in 8 days for "Just Took a Turn" ("no real news behind it"); tunnel 134K ("politics") | "Crowded; small ones fail"; "no honest new story today" |
| SS Badger | 3 Dec | 269K and 226K from enthusiast channels; small channels 252 and 3 | "Only specialist channels win" |
| Chicago River reversal | 3 Dec | 1.64M TV documentary; best English video 1,200 | Cold |
| Mackinac Island without cars | 3 Dec | 1.17M; Grand Hotel 80.5K | Travel audience, not ours |
| Ice-age lakes ("the lakes before the Great Lakes") | 4 Dec | 110,091 in 12 days; 49,807; 22,753 | "Good, smaller ceiling. A later video"; listed as a video 10 candidate |
| Fish and "predators" | 4 Dec | 380K; 218K | Wildlife channels; not ours |
| Edmund Fitzgerald (more) | 4 Dec | 1.9M (robot at the wreck); 312,871 (4 weeks); best new documentary that week 11,010 | "Anniversary season is over; we already have two". "The last dives to the Edmund Fitzgerald (the robot visits and why diving is now banned)" listed as a video 10 candidate |
| Single famous ships (Morrell, Bradley, Bannockburn, Eastland, Le Griffon, Christmas Tree Ship) | 4 Dec | Big specialist channels win (Bannockburn 288K, Big Old Boats); small channels 7,663; 6,194; 1,098; 1,470 | "Our videos 6 and 7 confirm it: about 7,000 to 15,000" |
| SS Bannockburn | 6 Dec, [video-10 topic](../../research/video-10-topic-2026-12-06.md) | Big Old Boats 653K / 291K / 257K, which is that channel's normal; others 322 to 14,838; "tiny search demand"; Wikipedia-only sources | "Withdrawn" |
| Lake Huron sinkholes | 4 Dec | Under 15,000 | Weak |
| Unchecked list from the 11 Nov briefs: Lake Michigan drownings, the Ontario villages flooded in 1958, the Sudbury crater, Lake Erie storm surges, the Line 5 pipeline, Buffalo snowstorms, the Cuyahoga River fire, the car over the side of the Mackinac Bridge, "Lake Superior never gives up its dead", the last minutes of the Fitzgerald | [docs/04-video-briefs.md](../../docs/04-video-briefs.md) | None | "None of these are checked yet" |

The 4 Dec research named three candidates for the video after video 9: "the lakes before the Great Lakes" (ice-age lakes), "the last dives to the Edmund Fitzgerald (the robot visits and why diving is now banned)", and Niagara Falls 1969 "if small channels start being picked up". Video 10 then went to the Ironton instead, after the Bannockburn was withdrawn — [research/video-09-topic-2026-12-04.md](../../research/video-09-topic-2026-12-04.md); [research/video-10-topic-2026-12-06.md](../../research/video-10-topic-2026-12-06.md).

On 4 Dec, the niche-wide picture for single ships was that "only big specialist channels win" — [research/video-09-topic-2026-12-04.md](../../research/video-09-topic-2026-12-04.md). Video 10 (19.6K at 3 days) has since beaten that ceiling.

### Inferences
- Every "flooded with copies" verdict proved right for others' small channels. Our two attempts at "hot elsewhere" subjects (videos 8 and 9) also underperformed. Topics where we would be the first or only long, careful documentary did better (videos 4 and 10).
- The postponed items that fit the success profile in section 3 (a wreck, a discovery or "still there" angle, a famous anchor) are the Morrell (anniversary demand already spent), the last Fitzgerald dives, and "found years later" wrecks. Ice-age lakes and Niagara fit the non-wreck profile that has underperformed for us.

### Gaps
- All rejection numbers are point-in-time YouTube searches (11 Nov to 7 Dec); none has been rechecked here. Most are now 1 to 4 weeks old.
- No research file covers candidates for video 11 beyond what is listed above (the one exception, research_notes/, was excluded from this review).

## 7. Audience timing

### Takeaway
Our viewers are on YouTube most from 23:00 to 03:00 UTC (6 to 10 PM in New York) every night and least from 05:00 to 13:00 UTC. The standing decision is to publish on weekdays at 19:00 UTC and at weekends at 15:00 UTC. The 10 December recheck says video 11 should go out on a weekday at 19:00 UTC. The same file found that publish time did not decide which niche videos broke out.

### Cited Findings
- **Studio's "When your viewers are on YouTube" card** (last 28 days, read 10 Dec):

  | UTC | New York | Viewers online |
  |---|---|---|
  | 23:00 to 03:00 | 6 to 10 PM | "Most (every night)" |
  | 03:00 to 05:00 | 10 PM to midnight | Falling |
  | 05:00 to 13:00 | midnight to 8 AM | Fewest |
  | 13:00 to 18:00 | 8 AM to 1 PM | Rising |
  | 18:00 to 23:00 | 1 PM to 6 PM | High |

  Weekends rise earlier (about 16:00 UTC; "Sunday afternoon in New York is already near the peak"). Monday and Tuesday start later (about 14:00 UTC). — [research/publish-timing-2026-11-19.md](../../research/publish-timing-2026-11-19.md)
- **Decision, confirmed 10 Dec:** "weekdays at 19:00 UTC ... about four hours before the nightly peak; weekends at 15:00 UTC ... Video 11: a weekday, 19:00 UTC." — [research/publish-timing-2026-11-19.md](../../research/publish-timing-2026-11-19.md)
- **Early channel data (12 to 19 Nov):** 1.8 views an hour at 6 to 9 PM Eastern and at midnight to 3 AM, against 0.5 at 6 to 9 AM. Video 1's impressions took off about 8 hours after publishing. — [research/publish-timing-2026-11-19.md](../../research/publish-timing-2026-11-19.md)
- **Breakout surges happened overnight in the US:** for example, video 4's peak of about 8,490 an hour at 04:37 to 06:37 UTC, video 3's 1,060 an hour around 00:00 to 05:00 UTC, and video 10's first-night climb to 563 an hour at 1:30 AM in New York. — [video-04/monitoring.md](../../video-04/monitoring.md); [video-03/monitoring.md](../../video-03/monitoring.md); [video-10/monitoring.md](../../video-10/monitoring.md)
- **Niche winners** "went out at every hour and on every day" — [research/publish-timing-2026-11-19.md](../../research/publish-timing-2026-11-19.md).
- **Our own actual publish times varied:** 07:00 (video 4, by mistake), 05:40 (video 7), about 21:30 (video 10, against a 19:00 schedule). — [video-04/monitoring.md](../../video-04/monitoring.md); [video-07/monitoring.md](../../video-07/monitoring.md); [video-10/monitoring.md](../../video-10/monitoring.md)
- **Scheduling note:** video 4 went out at 07:00 instead of 19:00 because it was "scheduled as 8:00 AM by mistake". From video 5 on, every upload file says to schedule for 8:00 PM in the owner's local time (GMT+1, which is 19:00 UTC) and to "Check the box says PM". — [video-04/monitoring.md](../../video-04/monitoring.md); [video-05/upload.md](../../video-05/upload.md); [video-10/upload.md](../../video-10/upload.md)

### Inferences
- A publish window of about a week from 10 Dec means Friday 11 Dec to Thursday 17 Dec. Weekdays at 19:00 UTC fit the decision. Video 8's retitle is to be judged on 17 Dec, so publishing video 11 before then mixes two changes in the same days (minor).
- Timing is a small factor compared with topic and audience fit. The schedule matters mainly for giving YouTube about four hours of testing before the 23:00 UTC peak.

### Gaps
- The audience-hours card is a 28-day aggregate read from a dark-theme screenshot description, not numbers. There is no per-video "returning versus new viewers" or geography data in the files.
