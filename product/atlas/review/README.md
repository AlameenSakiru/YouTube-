# Review of the Atlas, 6 December 2026

Requested by the user before launch ("check for any mistakes... a very deep check").

## Fact check (three independent reviewers, wrecks 1-17, 18-34, 35-50)

Every CSV field buyers see and every sentence of each story, "how to see it" text and card line was checked again against pages read in full. 109 problems were found and fixed. The findings, with the evidence for each, are in `factcheck-A.json`, `factcheck-B.json` and `factcheck-C.json`; `apply_fixes.py` applied them, with the wording changes in `overrides-*.json`.

| Type | Count | Examples |
|---|---|---|
| Wrong | 9 | Kamloops and Emperor were built for other companies than stated; Bannockburn's nickname; the Minch was found four days after the storm, not "that winter"; Price status (rediscovered 1916) and missing preserve; Rouse Simmons toll |
| Death tolls shown as exact when sources say "at least", "about" or disagree | 17 | Pewabic now "at least 35 (estimates up to 125)"; Lady Elgin "about 300 or more"; Milwaukee "46 to 52"; Anthony Wayne "38 to 70" |
| Unsupported (no readable source) | 21 | Admiral museum and survey claims; Morrell museum exhibit; Asia "never located" and "Byng Inlet" |
| Overstated | 13 | "most visited dive site" (NPS says "most popular"); Hartford beach section "believed to be" hers |
| Contradictions inside a page | 11 | Kamloops "cannot be seen" vs a dive site; Joseph S. Fay departure date |
| Close copying of a source (10+ identical words) | 6 | Asia, Henry B. Smith, Pewabic, Emperor, George A. Marsh, Marquette & Bessemer No. 2: rewritten |
| Missing access warnings | 7 | Isle Royale dive permits and the America's 10 am to noon closure; David W. Mills boiler hazard; Hartford "do not walk on it"; South Manitou ferry; Bradley as a grave |
| Imprecise | the rest | dates that were departures or last sightings, depths, rig types, positions described |

Not readable from this environment, so nothing rests on them now: Great Lakes Now (Cloudflare check; not bypassed), michiganpreserves.org, hmdb.org.

## Mechanical checks (repeatable: `python3 check_maps.py`, plus the warnings printed by `build_cards.py`, `build_lake_maps.py` and `build_guide.py`)

- Fonts embedded in every PDF; every character used is in the fonts.
- All QR codes decode to the right links, and the three videos and the channel exist.
- Contents and lake-page page numbers match the real pages.
- Every wreck is labelled on every map (Cortland, Nordmeer and HMS St Lawrence were unlabelled on some maps before); labels that had to move have a line to their marker.
- Every published position plots in the lake (six sit a fraction of a mile onto land in the shoreline data, which is too coarse for harbors; not visible at map scale).
- Card and list text fits its space; card values shrink to fit.
- Researcher notes no longer show in buyer-facing fields; American spelling throughout (Big Tub Harbour kept as a place name).
- Wall map: outer border removed (no bleed, so a border would be trimmed unevenly); legend explains rings and colors.
- Licence wording made consistent (household or one classroom); PDF titles set.
- Listing: "seven" wrecks can be seen without diving (Fleetwing is a shore-entry dive, not visible from shore); "about a dozen" have museum pieces; the beach example is the Joseph S. Fay; the video 10 line is only to be used if every wreck named is in the atlas.

## Known limits that remain (stated on the pages)

- Bannockburn and Asia rest on Wikipedia alone; Gunilda's second source is one sentence.
- Bannockburn's last-sighting distances in the source (80 miles off Keweenaw Point, 40 off Isle Royale) cannot both be true; the ring is placed on her course 40 miles off Isle Royale.
- Rings for wrecks without a public position are drawn from the place description and are not positions.
