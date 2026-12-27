# What moves views, tested on channels of our size

26 December 2026, 21:45 UTC. Reason: video 18 had only 983 impressions in 26 hours, and the owner asked for a fix.

**How:** the public feeds (15 newest uploads, exact time, views) of 946 channels with 1,000 to 50,000 subscribers from our own niche searches (history, shipwrecks, Great Lakes, drained waters, engineering). Shorts left out. A film counts from day 5 to day 150, on channels with at least six such films: 7,747 films on 652 channels. Every film is compared with the middle film of its own channel. A hit has at least three times that: 18% of all films. Tool: `tools/research/feed_test.py`; channels: `research/data/niche-channels.csv`.

## Does not matter

| Idea | Films | Hits | Same channel, with against without (95%) |
|---|---|---|---|
| Less than 24 hours after the last upload | 1,444 | 18% | x1.05 (0.93 to 1.16) |
| Less than 48 hours | 3,306 | 18% | x1.04 (0.92 to 1.15) |
| Less than 72 hours | 4,519 | 18% | x1.07 (0.94 to 1.23) |
| Title starts with "Why" | 539 | 18% | x1.05 (0.83 to 1.35) |
| Starts with "How" | 337 | 15% | x1.02 (0.77 to 1.35) |
| Any question mark | 852 | 17% | x1.13 (0.96 to 1.33) |
| Two sentences | 471 | 21% | x1.11 (0.88 to 1.41) |
| Starts with a number | 617 | 17% | x0.98 (0.77 to 1.30) |

A strong film just before doesn't hurt the next one either (550 films less than 48 hours after a hit: 22% hits themselves).

## Goes with more views

| In the title | Films | Hits | Under a third of normal | Same channel (95%) |
|---|---|---|---|---|
| "without water", "drained" | 86 | 37% | 3% | x5.17 (2.54 to 9.94) |
| "inside" | 338 | 24% | 14% | x1.82 (1.26 to 2.62) |
| "found", "discovered" | 570 | 22% | 13% | x1.56 (1.26 to 1.94) |
| *Fitzgerald* | 35 | 34% | 11% | too few channels |

## Goes with fewer views

| In the title | Films | Hits | Same channel (95%) |
|---|---|---|---|
| Navy, Coast Guard, Army | 189 | 14% | x0.71 (0.48 to 1.05) |
| U-boat, submarine | 143 | 12% | x0.83 (0.58 to 1.21) |
| Starts with "The" | 996 | 16% | x0.82 (0.70 to 0.97) |
| Under 45 characters | 923 | 15% | x0.83 (0.70 to 0.99) |

## Our own channel: ships of the Great Lakes against everything else (27 December, 04:37 UTC)

| Subject | Films | Over 4,000 views |
|---|---|---|
| A Great Lakes ship: 6, 7, 10, 11, 12, 13, 14, 17 | 8 | 7 (only 13, the *Bradley*, not) |
| Something else: 8 salt mine, 9 robot, 15 Niagara, 16 currents, 18 U-boat | 5 | 1 (the salt mine, 5,292) |

Thirteen films are few, and a split like this comes up by luck about 3 times in 100. But it fits what YouTube says about its home page ("How often your audience watches a channel or topic", https://support.google.com/youtube/answer/141805), and films 1 to 5 are left out because the channel was new. **Recommended to the owner on 27 December: the next films are about ships of the Great Lakes (19 the *Fitzgerald*, 20 the *Alvin Clark*); another subject only as a planned test.**

## Added on 27 December

- **Length:** on channels with 1,000 to 20,000 subscribers, films of 10 to 45 minutes reach 10,000 views equally often (51 to 56%); 45 minutes and more 47%. Very long films only look better because big channels make them.
- **"Still" in the title:** x1.13 (0.98 to 1.29); together with a ship, train or bridge x1.28 (0.96 to 1.70). Not proven.
- **Living ships of the Great Lakes against wrecks:** see `research/channel-to-model/decision.md`.

## How to read this

- These words mostly stand for the subject. Writing "inside" on a film that shows no inside would be a lie and would not help.
- "We Drained" stays retired: another channel's format, and our safety rules forbid turning our biggest film into a series (`research/channel-safety-rules.md`, rules 1 and 13).
- The test measures views after days and weeks, not the first day, and says nothing about impressions.
- **What went wrong before:** from 13 films of our own I made the rule "48 hours between films", and from three films the rule "no more Why titles". Both were coincidences. A pattern from our own few films is an idea to test, not a rule.
