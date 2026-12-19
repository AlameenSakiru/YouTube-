# Monitoring video 1

Published on 12 November 2026 at about 17:45 UTC: https://youtu.be/FVzIMTzzHqs

## Who watches what

| Who | What | How |
|---|---|---|
| Me | Public views and subscribers, every 3 hours | [tools/monitor/public_stats.py](../tools/monitor/public_stats.py), logged in [tracker/public-stats.csv](../tracker/public-stats.csv) |
| You | Impressions, click rate, watch time, retention, traffic sources and search terms. These are private and only visible in YouTube Studio | Screenshots sent to me in the chat |
| You | Comments: reply to every one, especially in the first hours | YouTube Studio, Comments |

## When to send screenshots

1. **At 48 hours** (14 November, evening UTC): Analytics → **Reach** and Analytics → **Engagement**, including the retention graph.
2. **At 7 days** (19 November): the same, plus Reach → **Traffic source: YouTube search** (the words people searched to find the video).
3. **Any time** views per hour jump: Analytics → **Realtime**.

## What we change, by what the numbers show

Change one thing at a time and wait 48 hours before judging it, so we know what worked. Every change goes in the log below.

| What we see | What it means | What we do |
|---|---|---|
| Views per hour rising; "Browse features" and "Suggested videos" growing in traffic sources | YouTube is pushing it | Change nothing on video 1. Finish the follow-up video as fast as possible |
| Click rate under 4% after at least 1,000 impressions | The thumbnail or title is not making people click | Thumbnail first: switch to thumb-b or thumb-c, or run all three in Studio's Test & compare. If still low 48 hours later, change the title (backups below) |

**Updated 19 December 2026 (the owner):** no automatic switch at 4%. Judge the **Home and Suggested** click rate after the first 24 hours, with the traffic-source mix in mind (search and subscriber traffic click more than Browse, and the rate moves a lot in the first hours). Prefer Studio's Test & Compare, which picks the winner by watch time, to switching by hand. This applies to every video's monitoring file that says "same rules as video 1".

| Under 65% still watching at 30 seconds | The opening does not deliver what the thumbnail and title promised, or starts slowly | Find the exact second of the drop on the retention graph. Fix it in the next videos' openings; on video 1, Studio's Editor can trim the start if the drop is in the first seconds |
| Average view duration under about 6 minutes (40%) | The middle loses people | Find the steep drops on the retention graph and what is on screen at each one. Cut that kind of section from the next scripts. Studio's Editor can cut a section out of video 1 if one part is clearly slow |
| Very few impressions | YouTube has not tested it widely yet. This is normal for a channel's first video | Keep publishing on schedule. Every new video gives YouTube another chance to find the audience |
| Search terms we did not expect, that the video does answer | People are finding it in search | Add those words to the description in a natural sentence |

### Backup titles

Use only if the click rate stays low after a thumbnail change:

1. The Lake Michigan Tsunami That Hit Chicago on a Calm Morning (contains the exact search phrase "Lake Michigan tsunami")
2. Lake Michigan Is Hiding a Danger Most of Chicago Has Never Heard Of

### What not to do

- Do not buy views, subscribers or likes, or join "sub for sub" groups. It breaks YouTube's fake engagement policy and can cost the channel its monetization.
- Do not change a video that is working.

## Studio readings

The public view count on the channel page runs behind YouTube Studio: at about 9 hours it still showed 3 views while Studio showed 14. Studio is the true number; the public count is only used for the trend.

| Time | Hours since publishing | Views | Watch time | Average per view | Impressions | Click rate | Traffic sources | Notes |
|---|---|---|---|---|---|---|---|---|
| 13 Nov, about 02:40 UTC | 9 | 14 | 1.4 hours | about 6 minutes (40%) | 180 | 4.4% | Suggested 9, external 2, browse 1, channel page 1, search 1 | Impressions started climbing steeply at about 8 hours. Retention graph not ready yet. Suggested next to: "15 Kansas Towns Buried Under Reservoirs", "Washington, The Most Evil Tornado", a weather-forecast video ("Pattern flip"), a film soundtrack, "The Mutiny of HMS Wager". So YouTube is matching it with weather-disaster, hidden-places and sea-history viewers |
| 13 Nov, about 08:30 UTC | 15 | 40 | 4.0 hours | about 6 minutes (40%) | 647 | 3.9% | Suggested 80%, browse 5%, channel page 5%, search 5%, external 5% | Impressions still climbing; views slowing slightly. Retention graph not ready. Click rate just under 4%, but under the 1,000 impressions the rule needs |
| 13 Nov, about 18:30 UTC | 25 | 54 | (not shown) | | 1,200 | 2.8% | Suggested 43, browse 3, other 9 | Passed 1,000 impressions with the click rate under 4%: the rule says change the thumbnail first. Plan: Test & compare with the current thumbnail and two new colour ones with a face, in the style of video 2's thumbnail |
| 14 Nov, about 07:00 UTC | 37 | 82 | 8.2 hours | 6:27 (43.5%) | | | | First retention graph: about 74% still watching at 30 seconds (target 65%), a steady slide to about 35% by the halfway point, then flat to about 30% at the end, with small rewatch bumps near 4:30, 10:50 and 13:15. The video holds people; the click is the weak point. Thumbnail already switched to the film-grain lifeguard |

## Change log

| Date (UTC) | Change | Why | Result after 48 hours |
|---|---|---|---|
| 2026-11-12 17:45 | Published with thumb-a | | |
| 13–14 Nov (time to confirm) | Thumbnail: black and white "10 FEET" → colour film-grain lifeguard | Click rate 2.8% after 1,200 impressions, under the 4% rule | |
| 14 Nov (time to confirm) | Title → "The Lake Michigan Tsunami That Killed 8 in Chicago on a Calm, Sunny Morning"; tags refreshed | Same low click rate. Changed with the thumbnail as one packaging change, to save days; compare the pair against the old 2.8% | |
