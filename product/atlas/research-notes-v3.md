# Great Lakes Shipwreck Atlas: notes on version 3

Companion to `wrecks-v3.csv`. Third pass, 2026-12-06: Lake Erie and the Wikipedia-only rows, using three newly allowed sites. Only the rows listed below changed from `wrecks-v2.csv`; the other 42 are identical (Dean Richmond is listed below only to record that nothing new was found for it).

## Pages read in full for this pass

- Cleveland Underwater Explorers (clueshipwrecks.org): wreck pages and dive reports for Anthony Wayne, Cortland and Dundee. The site has no page for Atlantic, Success, Admiral, Dean Richmond, G. P. Griffith or James B. Colgate.
- NOAA Mariners Weather Log, Spring/Summer 2003: article on the James B. Colgate.
- Encyclopedia of Cleveland History, "Maritime Disasters": covers G. P. Griffith, Anthony Wayne, the Cortland and Morning Star collision, Dundee, and Admiral with Cleveco, each in a sentence or two.
- Wikipedia: Cortland (1867 ship).
- Canadian Geographic, "Exploring the Great Lakes with Viking Cruises": one sentence on the Gunilda.

## Lake Erie now

All eight Erie rows have two sources read in full: Marquette & Bessemer No. 2, Cortland, G. P. Griffith, Dean Richmond, Admiral, Anthony Wayne, James B. Colgate, Dundee.

Two caveats. Admiral and Dean Richmond still have blank length and depth (and Admiral a blank build year, Dean Richmond no discovery year): none of the pages that can be read gives them. G. P. Griffith's second source is two sentences in the Encyclopedia of Cleveland History; it confirms the date, the fire, the grounding half a mile out and a toll of 250, and nothing about any wreck remains.

## Replacements (2)

| Out | In | Why |
|---|---|---|
| Atlantic | Cortland | No readable second source for Atlantic on any allowed host. Cortland has a Wikipedia article, a CLUE page and dive report, and a line in the Encyclopedia of Cleveland History. Found by CLUE in 2005; bell raised in 2006. |
| Success | Dundee | No readable second source for Success. Dundee has a CLUE page and dive report and is named in the Encyclopedia of Cleveland History; described by CLUE as a popular, very intact dive off Cleveland. |

Atlantic is one of the lake's best-known disasters. It was dropped only because nothing but Wikipedia could be read for it; it should go back in if a readable source turns up.

## Row-by-row changes from version 2

- **GL08 Gunilda**: a second page was read in full (Canadian Geographic), but it has one sentence on the wreck: sank 1911, called "the most beautiful shipwreck in the world". Everything else is still Wikipedia-only
- **GL37 Cortland**: REPLACES Atlantic. Atlantic still had no second source readable from here. Cortland has a Wikipedia article, a Cleveland Underwater Explorers page and dive report, and a mention in the Encyclopedia of Cleveland History.
- **GL38 G. P. Griffith**: second source added: Encyclopedia of Cleveland History (read in full); lives_lost unknown -> 241-289 (range)
- **GL39 Dean Richmond**: no page on the three new sites covers her; length, depth and discovery year stay blank
- **GL40 Admiral**: no page on the three new sites covers her dimensions, depth or build year, so those stay blank; the Encyclopedia of Cleveland History adds a date conflict
- **GL41 Anthony Wayne**: second source added: Cleveland Underwater Explorers wreck page and dive report (read in full); lives_lost unknown -> 40 (Encyclopedia of Cleveland History, also read in full)
- **GL42 James B. Colgate**: second source added: NOAA Mariners Weather Log article (read in full); "found upside down" restored to the hook
- **GL43 Dundee**: REPLACES Success. Success still had no second source readable from here. Dundee has a Cleveland Underwater Explorers page and dive report and is named in the Encyclopedia of Cleveland History; divers rate it among the best wrecks off Cleveland.

Numbers that changed: Anthony Wayne lives_lost unknown -> 40; G. P. Griffith lives_lost unknown -> 241-289 (given as a range because the two sources differ: 241 to 289 on Wikipedia, 250 in the Encyclopedia of Cleveland History). No other figure in a kept row changed.

## Conflicts in the changed rows

- **GL08 Gunilda**: Date: Wikipedia gives 11 August 1911 and notes that some sources say 29 August and one says 31 August.
- **GL37 Cortland**: Date: Wikipedia and the Encyclopedia of Cleveland History 21 June 1868; CLUE 20 June (the collision was at night). Depth: CLUE 60 ft; Wikipedia 70 ft. Length: 174 ft in CLUE and Wikipedia's text; Wikipedia's infobox says 243 ft. Lives lost on the Cortland: Wikipedia says two; CLUE's report mentions the mate. Morning Star losses differ (Wikipedia at least 30; Encyclopedia of Cleveland History 23).
- **GL38 G. P. Griffith**: Lives lost: Wikipedia says between 241 and 289; the Encyclopedia of Cleveland History says 250. Place: the Encyclopedia describes a run for shore from seven miles off Willoughby, ending on a shoal half a mile out; Wikipedia places the memorial at Willowick.
- **GL39 Dean Richmond**: None between the two pages read; the Wikipedia list gives only the date and position. v1 depth (95-110 ft), length (238 ft) and discovery year (1983) came from pages that could not be read.
- **GL40 Admiral**: Date: Wikipedia 2 December 1942; Encyclopedia of Cleveland History 3 December. Discovery: a Wikipedia list says a commercial diver found the wreck in 1969; Great Lakes Now says it was found in the 1970s.
- **GL41 Anthony Wayne**: Date: Wikipedia 28 April 1850; CLUE 27 April; Encyclopedia of Cleveland History 18 April. Length: Wikipedia 156.5 ft; CLUE 155 ft. Lives lost: Encyclopedia of Cleveland History says 40 killed; Wikipedia gives no count but says 80 to 100 were aboard and about 30 survived, which would mean more. Depth 50 ft and discovery in 2006 by a CLUE member agree.
- **GL42 James B. Colgate**: Length: Wikipedia 308 ft; NOAA Mariners Weather Log 320 ft. Wikipedia places the sinking off Long Point; both place the wreck off Erieau (NOAA: about 12 miles southwest). No depth is given on either page.
- **GL43 Dundee**: Date: CLUE 11 September 1900; Encyclopedia of Cleveland History dates the storm to 10 September; a Wikipedia list says 9 November 1900, which neither supports. Depth: CLUE 70 ft on the data card, 68 ft in the dive report. Length: 211 ft on the card, 210 ft in the report.

## Still single-source

Whole rows resting on Wikipedia alone:
- GL06 Bannockburn: nothing found on canadiangeographic.ca, wpr.org, greatlakesnow.org, pbs.org, shipwreckmuseum.com, parks.canada.ca, nps.gov or archive.org.
- GL24 Asia: same result.
- GL08 Gunilda: a second page was read in full, but it only says she sank in 1911 and has been called the most beautiful shipwreck in the world. Length, depth, position, discovery and the loss date are Wikipedia-only. `source2_read` says "full page (passing mention only)".

Fields resting on a single page in the Erie rows:
- GL36 Marquette & Bessemer No. 2: length_ft; lives_lost
- GL37 Cortland: lives_lost; how_to_see (museum display today)
- GL38 G. P. Griffith: year_built; length_ft; survivors; status; how_to_see
- GL39 Dean Richmond: year_built; lives_lost; nearest_place; lat; lon; hook
- GL40 Admiral: lat; lon; how_to_see (museum)
- GL41 Anthony Wayne: lat; lon; survivors; nearest_place (distance); hook (National Register listing)
- GL42 James B. Colgate: lat; lon; lives_lost (crew size)
- GL43 Dundee: year_built; length_ft; depth_ft; lives_lost; nearest_place; lat; lon (Wikipedia list)

Blank because no page read in full gives them:
- GL39 Dean Richmond: length_ft, depth_ft, year found.
- GL40 Admiral: year_built, length_ft, depth_ft.
- GL42 James B. Colgate: depth_ft.
- GL36 Marquette & Bessemer No. 2: depth and position (never found).
- GL38 G. P. Griffith: depth; status is "unknown".

Other points to check by hand:
- Cortland's bell: CLUE says it went to the Great Lakes Historical Society at Vermilion for preservation and display in 2006. That society now runs the National Museum of the Great Lakes in Toledo; whether the bell is on show there today was not confirmed.
- Dundee's position is from a Wikipedia list (to the nearest minute) whose date for the loss (9 November 1900) is wrong against both other sources; the position agrees with CLUE's "14 miles off Rocky River".
- Anthony Wayne: three different April 1850 dates (18, 27, 28). The row keeps 28 April.
- Single-source fields for the unchanged rows are as listed in `notes-v2.md`.
