# Read this first

This is the exact research method that found the Great Lakes niche on 11 November 2026, written as a prompt you can paste into Claude. The channel it produced passed 1,000 subscribers about 18 days later, with the watch-hour mark close behind (estimated), and its fourth video passed 270,000 views in 8 days.

**No honest method can guarantee a niche will work.** What this method does guarantee is that the choice is made from measurements, not guesses: real earnings data, hundreds of real channels, and thousands of real titles, with every number traceable to a link. That is what made Great Lakes work, and it gives you the best odds there are. After that, the videos still have to be good, and luck and timing still play a part.

## What you need before you start

- **Claude Code in a cloud session**, with the network allowed to reach youtube.com (and ideally air.io, 1of10.com, tubelab.net and outlierkit.com for the earnings and niche studies). Without YouTube access the research cannot be done properly.
- **Model and effort:** Claude Opus 5.5 at **high** effort. The research takes several hours; let it run.
- **Optional but better:** a YouTube Data API key (free, from Google Cloud). It gives the same search results and view counts through YouTube's official route. Give it through the session's secure credential form, never by pasting it into the chat.
- Your answers to the questions in Step 0 of the prompt.

## How to use it

1. Start a new session and paste the whole prompt from Part 2 (everything inside the grey box).
2. Answer its Step 0 questions.
3. Let it work. It saves the raw data (a spreadsheet of every channel it measured) and a report with its top three options and a recommendation.
4. Check the proof yourself: every channel and video in the report has a link.
5. For each video after that, use the prompt in Part 3.

# Part 2: The niche research prompt

Copy everything inside the box.

```
I want to start a faceless YouTube channel and I need you to find the niche, using measurements, not opinions or "best niche" articles. Work through every step below, save your raw data as you go, and show me the numbers behind every claim. If a number is an estimate, say so. If a sample is small, say so. Never invent data.

STEP 0. Ask me first:
- Which countries should the audience be in? (Default: US, Canada, UK, Australia: the best-paying.)
- Faceless with an AI voice and AI or stock pictures, or will I record my own voice?
- How often can I publish? (Default: one well-researched video every 2 to 3 days. Daily mass-produced uploads put a channel at risk under YouTube's inauthentic-content rules.)
- What is my first target? (Example: 1,000 subscribers and 4,000 watch hours as fast as possible.)
- Any subjects I want to avoid or prefer?

STEP 1. WHAT PAYS.
Find published studies of REAL YouTube earnings (RPM: what channels actually receive per 1,000 views, from real Studio data), not advertiser CPM bids. Make a table of median RPM by category, with the sample size of each. Note which categories have tiny samples. Conclude which kinds of content pay best (long educational documentaries for a US audience paid best in my last research, $10.22 median, but check the current numbers).

STEP 2. BUILD A REAL SAMPLE OF CHANNELS.
Read at least 100 YouTube search result and topic pages across at least 100 niche keywords (history, places and geography, maritime and ships, railroads, roads and infrastructure, old trades and machines, industry and mining, disasters, engineering, nostalgia, science, space, true crime, finance, AI tools, and anything Step 1 suggests). From them, collect at least 500 channels. For every channel record: name, link, subscribers, total videos, and for its latest 30 videos the views, upload age and length. Estimate the channel's age from its oldest listed video. Save it all to a CSV.

How to read YouTube: use the YouTube Data API if a key is available (search.list with order=viewCount and publishedAfter, channels.list and videos.list for statistics). Otherwise read the public pages lightly: the search and channel pages carry their results as data inside the page (ytInitialData), with exact view counts. Pause between requests, keep the volume modest, and stop if YouTube shows a bot check. Never try to get around it.

STEP 3. WHERE SMALL CHANNELS BREAK OUT.
For each niche, count the small channels (under 20,000 subscribers, at least 3 videos longer than 8 minutes in the last 6 months) and how many of them had a video with 50,000+ views in that time. Make a table sorted by that share. A niche where many small channels break out is open; a niche where the topic pages are filled only by big channels is crowded.

STEP 4. YOUNG CHANNELS ALREADY HITTING THE TARGET.
List channels under about 3 months old that already have videos over 50,000 to 100,000 views: name, topic, age, videos, subscribers, best three videos with views. This is the proof that a new channel can do it now.

STEP 5. SUBSCRIBERS PER 100 VIEWS.
Estimate, by type of niche, how many subscribers channels gain per 100 views (subscribers divided by total visible views). Some niches get views but few subscribers, which makes the 1,000-subscriber mark much harder.

STEP 6. HOW CROWDED EACH LANE IS RIGHT NOW.
For the most promising lanes, count the new channels (under 3 months old, 30 videos or fewer). For each lane: how many have a hit (a video over 30,000 views) and how many are struggling (no hit and typical videos under 1,000 views). A lane full of struggling copycats is closing; a lane where most new channels have a hit is open.

STEP 7. WHAT TITLES WIN.
Collect at least 1,000 titles from at least 50 small channels in the promising niches. Mark a video as a breakout if it got at least 3 times its own channel's median views. Measure the breakout rate of each title feature against the baseline: "hiding" or "nobody talks about", "still", danger words, most/biggest/last/first/only, never/nobody, starting with Why or How, a year in the title, hype words (terrifying, shocking), two sentences, and length bands (under 50, 50 to 90, over 90 characters). Also list the biggest breakouts in the top niche word for word, and what they have in common (in my last research: the place name first, then one hook).

STEP 8. POLICY AND SAFETY CHECK.
Check YouTube's current monetization rules on inauthentic (mass-produced or repetitive) content and unsatisfying or off-putting content. For each option, say how a channel in that niche stays safely on the right side: its own research in every video, varied formats, no copying another channel's format or titles, honest titles, AI disclosure where required. Drop any niche whose successful channels mostly rely on invented stories or mass production.

STEP 9. THE DECISION.
Give me your top three niches. For each: why (the numbers from Steps 1 to 7), the proof (named channels and videos with links), likely pay, subscriber conversion, where free-to-use pictures and footage come from (government archives, public domain, free stock), and the risks. Recommend one, and explain what I give up by choosing it. End with a section called "What this research cannot tell you": sampling bias (topic pages show winners, so real success rates are lower), views are not watch time, ages are estimates, it is one day's snapshot, small samples.

STEP 10. SET UP FOR THE CHOSEN NICHE.
- Five channel names, with the handle availability checked on YouTube for each.
- The title rules for this niche, from Step 7, with a weak and a strong example.
- A test every topic must pass (one specific subject, a surprising fact you can prove, at least three sources with one official, enough pictures you are allowed to use).
- Ten first video ideas. For each, show proof of demand: the biggest videos on that exact subject, and what was published on it this month sorted by view count, so we choose subjects with proven demand and no big recent video.

Save the channel spreadsheet, the title spreadsheet and the full report as files, and give me a short summary at the end.
```

# Part 3: The prompt for choosing each video

This is the method used for every video after the niche was chosen. Use it each time, with your channel's name and niche filled in.

```
Research the next video for my channel [channel name, niche]. Our past videos and how they did: [list or attach]. Rules: our own formats only, honest titles, every fact checked against two sources, respect for the dead.

1. List 5 to 8 candidate subjects. For each, measure on YouTube:
   - proven demand: the biggest videos ever made on that exact subject, with views and age;
   - recent competition: what was published on it THIS MONTH, sorted by view count;
   - the gap: big proven demand and no big recent video is the best sign; a flood of small recent videos means the interest is used up;
   - fit with our audience: does it connect to our videos that did best? (Our biggest breakout's viewers are the people YouTube shows the next video to first.)
   - real photos: are there public-domain or free-licensed pictures?
2. Check what is trending in our area right now: search our main places and subjects, this month, sorted by views. A subject riding a current wave beats a better subject with no wave.
3. Pick one and explain why, with the numbers.
4. Title: check this month's top titles in our area and in our genre. Write a main title and a backup that are true, specific, place first, one hook, 50 to 90 characters, and not copied from anyone. Check the title against our safety rules and against the shape of our last two titles (no more than two in a row with the same shape).
5. Say honestly whether this video could reach our view target, based on the best videos ever made on this subject.
6. Then fact-check: every claim in the script needs two sources, and wreck or event details need an official or expert source. Cut anything with only one source or where sources disagree, or say "according to".
```

# Part 4: What actually made Great Lakes work

These lessons came from the channel's own numbers after launch. Add them to the prompt as extra rules if you like.

- **The niche set the odds; the titles and topics decided the results.** Videos in the same niche got under 800 views and over 270,000 views.
- **The breakouts came from big existing subjects with a fresh angle.** The Edmund Fitzgerald (a famous wreck, a new theory) and the Mackinac Bridge (a famous landmark, a "what's underneath" angle). Subjects people already search for, told in a way nobody had.
- **One breakout feeds the next.** Each new video was chosen to connect to the last breakout's audience, and the end screens pointed from one to the other.
- **Measure the month, not just all time.** Searching "this month, sorted by views" showed which subjects were hot (the Mackinac Bridge) and which were already flooded (the Daniel J. Morrell anniversary).
- **Replying to comments built the channel.** Locals, divers and sailors' families brought stories and corrections. Owning a mistake publicly (the Cedarville "two halves") turned it into trust.
- **Safety rules from day one:** honest titles, AI disclosure, no copied formats, a different look for each video, neutral on politics, and no detail about the dead.
- **Speed of results:** this channel reached monetization in about 18 days, but that was unusually fast. Plan for longer, and judge each video after 48 hours, changing one thing at a time.
