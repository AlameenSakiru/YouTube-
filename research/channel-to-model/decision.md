# Which channel should we learn from? (27 December 2026)

The owner asked: "do a deep research of the channel related to this channel that is doing really well right now. And let's see which one we can do better and model."

**Status: recommended, waiting for the owner's yes.** The owner's report is `report-body.html` + `build_report.py` (PDF: `Which channel should we learn from.pdf`).

## The pick

**Shaft Alley** (UC2CF-5q0NxY0bYlT18cyQTw): 4,970 subscribers, 23 films since about early November, middle film 44,500 (films 3 to 95 days old), 64% over 10,000, 45% over 50,000. Original documentaries from primary sources, 30 to 39 minutes, 8 to 31 lines of sources under each film, real photos (some CC BY-SA, which our rules don't allow).

- Titles about a ship as she is today: 11 films, middle 105,000, nine over 50,000. Found after a long time: 1 film, 269,000. Only history or technology: 10 films, middle 3,800, none over 50,000. (Coded by an independent reviewer from the titles alone, before seeing the views; with the doubtful ones switched: 105,000 against 9,650.)
- Great Lakes films: *Badger* 258,000, *St. Marys Challenger* 185,000, the Niagara scow 101,000.

**What we take:** the subject (a ship that is still there), one real daylight photo, her present state in the first minute. **What we never copy:** titles, red circles, texts, photos, their tally of what is left of a ship. **What we do better:** only the Great Lakes, each living ship next to her lost sisters, our own maps, about 20 minutes, a new Atlas part "old ships you can still visit".

## The independent check (one reviewer with the raw data, not told the pick)

Same number one, "about 60% sure". Second: Old Alignment. Third: Seafloor Files. Best rival: Top Economy 4K (four Great Lakes films at 71,000 to 106,000, but no sources, and it says "We explored").

- Living Great Lakes ships against wrecks on other channels, hand-coded from 1,895 titles: 9 of 44 films against 4 of 139 over 10,000 views (gap 18 points, 95% range 3 to 34). Against their own channels' middle film: 1.5 times better (0.9 to 3.4). He believes the direction (75%), not a big effect.
- **Forecast for one such film on our channel:** about 10,000 views after two weeks, half of the time between 3,500 and 30,000, one in seven over 50,000. Our six wrecks without the *Fitzgerald* have a middle of 14,534; film 11 (the *Anderson*, our only living ship) has 4,620.
- Similar channels mostly fail: Stokehold, Engine Order, Still Afloat, The Bow Screw, Freshwater Iron, Inland Giants: 83 films, middle 1,400, two over 50,000. 41 other channels use "why/how is this ship still" titles. Fifteen *Badger* films range from 0 to 405,000.
- Traps: winners picked afterwards fall back (the 30 best small channels: 84,000 on older films, 33,000 on newer ones); wreck films sit on tiny channels; young films mislead (our film 4: 628 views on day 3, 337,512 on day 14); the feeds hold only 15 films; impressions and clicks are not visible, so this doesn't explain our low impressions.

## The plan

19 *Edmund Fitzgerald* (script finished), **20 the *Alpena*, living ship 1**, 21 the *Alvin Clark*, **22 the *Keewatin*, living ship 2**, 23 a shipwreck, **24 the *Milwaukee Clipper*, living ship 3**. One film proves nothing. If none of the three has 10,000 views after two weeks, stop.

**Alpena, first facts** (Wisconsin Marine Historical Society, https://wmhs.org/?p=3580): laid down 1941 as the *Leon Fraser*, Great Lakes Engineering Works, launched February 1942; four sister ships scrapped, she survived "partly because someone bought her in an unsuccessful attempt to turn her into a gambling casino"; shortened by 120 feet in 1991 and turned into a cement carrier; lost her rudder twice. Every fact needs a second source. Demand: clips of her in Duluth 402,381 (August 2026) and 321,017 (October); "Why a 1942 Steam Freighter Still Sails" on Still Afloat (251 subscribers) 32,898 in four days. Photos: not searched yet (loc.gov was overloaded, api.openverse.org is not on the network list).

## Big Old Boats (UCUM0WOtnJVCmNUFkNGd-rGA), the proof for our main subject

206,000 subscribers, every recent film over 50,000. All-time: "5 Great Lakes Shipwrecks" (2:26) 883,027, "The Sinking of the SS Carl D. Bradley" 759,878, "5 Ships Trapped by the Great Lakes Storm of 1913" 677,908, "The Mystery of the SS Cyprus" 573,992, "The Horrifying SS Bannockburn Mystery" 312,055 in a month. **Idea from it:** a two-hour collection of our own seven shipwreck films (6, 7, 10, 12, 13, 14, 17) with new linking sentences, at most once every two months. YouTube's rules on repeated content (https://support.google.com/youtube/answer/1311392) aim at other people's material and at channels where films feel interchangeable; collections of one's own films are common on large channels. Files 11 to 18 are in this container; 6, 7 and 10 would have to come from the owner's Studio.

## Not for us

Channels that drain lakes (another channel's format), Ambrose Discovery (tabloid claims), Atlas One (people that look AI-made), Top Economy 4K (no sources), The Aftermath (cartoon lists, stopped).

## How to repeat it

`python3 -I tools/research/feed_test.py read FEEDS.json` (several times), then `rank FEEDS.json 'ship|wreck|lake' 15000`. Channels and names: `research/data/niche-channels.csv`. Finalists: `data/finalists.csv`. The reviewer's hand codes: `data/reviewer-codes.py` (row numbers refer to his own list, so they document the method only).
