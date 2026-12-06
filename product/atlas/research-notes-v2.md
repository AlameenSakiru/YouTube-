# Great Lakes Shipwreck Atlas: notes on version 2

Companion to `wrecks-v2.csv`. Second pass done 2026-12-06 after more source sites were allowed. Version 1 (`wrecks.csv`, `notes.md`) is left untouched for comparison.

## What "read in full" means here

Every page cited in `wrecks-v2.csv` was downloaded and read as a whole page (or, for three National Weather Service PDFs, as extracted text). Nothing in version 2 rests on a search-result summary. Where version 1 carried a figure that only a summary supported, the figure was either confirmed on a page read in full, replaced by what that page says, or blanked.

- 42 of 50 rows now have two sources read in full. 31 rows have an official page (sanctuary, preserve, park, state historical society, museum society or research association) in `official_page_url`.
- 8 rows have only Wikipedia: Bannockburn, Gunilda, Asia, Atlantic, G. P. Griffith, Anthony Wayne, James B. Colgate, Success. Their `source2_url` is blank and `source2_read` says "not readable".
- `single_source_fields` lists, for each row, the fields that rest on one page only (nearly always Wikipedia).

## Sources that could not be used

- **ohioshipwrecks.org**: not a shipwreck site any more. Its home page now serves an online-casino site and every "shipwreck detail" page returns an empty template (all fields blank in the raw HTML). Everything version 1 took from it (Admiral's build year, length and depth; Adventure; Anthony Wayne's discovery details; the Marquette & Bessemer "never found" wording) had to be re-sourced or dropped.
- **shotlinediving.com**: excluded on the coordinator's instruction (machine-compiled records). Version 1 leaned on it for Gunilda, Asia, Bradley, Sandusky, Atlantic, Dean Richmond and HMS St Lawrence.
- **www.hmdb.org, www.michiganpreserves.org, maritimehistoryofthegreatlakes.ca**: answer 403 to automated requests. Not read. This removes the Michigan Preserves pages for Regina, Charles S. Price and Vienna and all the historical-marker texts.
- **Minnesota Historical Society**: the summary page on www.mnhs.org was read; its detailed wreck pages (depths, site plans) now live on another host that is not allowed.
- **Library of Congress newspapers**: only 1,000-character search snippets could be reached; full page text is behind a challenge page. Not used.
- News hosts used in version 1 (mprnews, nbcnews, wttw, blogto, shipwreckworld, regsciconsort, vos.noaa.gov, archaeology.org) are not on the allowlist and were replaced or dropped.

## Lake Erie, plainly

Eight well-sourced Lake Erie wrecks cannot be reached from here. No sanctuary, preserve or state site with Lake Erie wreck pages is readable. Three rows have a second source read in full: Marquette & Bessemer No. 2 and Dean Richmond (a WQLN/PBS documentary whose full transcript is on pbs.org) and Admiral (a Great Lakes Now article). Atlantic, G. P. Griffith, Anthony Wayne, James B. Colgate and Success stand on Wikipedia alone. G. P. Griffith was a first candidate for replacement but no better-sourced Erie wreck was available to put in its place, so it stays, stripped of everything not on Wikipedia. Dean Richmond and Admiral have no Wikipedia article of their own, so several of their cells are now blank rather than filled from unread pages.

## Replacements (5)

| Out | In | Lake | Why |
|---|---|---|---|
| Vienna | Emperor | Superior | Vienna's only second source was the unreadable Michigan Preserves page. Emperor has a National Park Service page and dataset; popular Isle Royale dive. |
| Cyprus | Samuel P. Ely | Superior | No readable second source for Cyprus (the Historical Society has no page for it). Ely is on the Minnesota Historical Society page; shallow wreck at the Two Harbors breakwater. |
| Wexford | Nordmeer | Huron | Wexford's only readable second source was a storm summary with no wreck details. Nordmeer has a NOAA page with GPS; museum items in Alpena. |
| Adventure | Success | Erie | Adventure rested on one line of a Wikipedia list. Success has a full Wikipedia article (still single-source). |
| Alexandria | Hartford | Ontario | No readable second source for Alexandria. Hartford has a NOAA page with GPS and wreckage that sometimes shows on a public beach. |

Kept although they were candidates for replacement: George A. Marsh (a Canadian Geographic dive report read in full confirms 12 lost of 14 and the depth) and HMS St Lawrence (Parks Canada's designation page read in full; depth, position and condition are still Wikipedia-only).

## Corrections that changed a number or a position

| Row | Field | v1 | v2 | Authority |
|---|---|---|---|---|
| Edmund Fitzgerald | depth_ft | 530 | 530-535 | GLSHS: stern name seen 535 ft down |
| Henry B. Smith | date_lost | 1913-11-10 | 1913-11-09 | National Weather Service retrospective |
| America | length_ft | 182 | 182.6 | NPS dataset (164.6 ft as built) |
| America | survivors | 48 | blank | figure was from an unread page |
| Bermuda | length_ft | 136 | 150 | NPS |
| Bermuda | depth_ft | 12-30 | 20 | NPS |
| Western Reserve | length_ft | 301 | 300 | GLSHS, WPR |
| Cedarville | length_ft | 588 | 604 | Straits Preserve (588 ft is the keel length) |
| Cedarville | lat, lon | 45.79, -84.67 | 45.7873, -84.6708 | Straits Preserve (bow) |
| Daniel J. Morrell | depth_ft | 200-220 | 220 | Wikipedia (only readable figure) |
| Ironton | length_ft | 191 | 190.9 | NOAA |
| Cornelia B. Windiate | lat, lon | 45.33, -83.33 | 45.3254, -83.2184 | NOAA (the Wikipedia longitude is about 5 miles off) |
| Cornelia B. Windiate | date_lost | 1875 | 1875-11-27 | NOAA |
| Charles S. Price | depth_ft | 47-64 | 94 | Wikipedia (only readable figure; see weak points) |
| Joseph S. Fay | depth_ft, survivors | 0-17; 13 | 0-19; blank | NOAA |
| Pewabic | lives_lost | unknown | 35 | NOAA: at least 35 of about 150 passengers |
| Monohansett | survivors | blank | 12 | NOAA |
| Carl D. Bradley | depth_ft | 360 | 360-372 | Wikipedia (60 to 62 fathoms) |
| Rouse Simmons | lives_lost | unknown | 16 | Wisconsin Shipwrecks |
| Rouse Simmons | depth_ft | 170-180 | 165-172 | Wisconsin Shipwrecks 165, Wikipedia 172 |
| Francisco Morazan | date_lost | 1960-11-29 | 1960-11-28 | NPS |
| Francisco Morazan | depth_ft | blank | 15 | NPS diving page |
| Milwaukee | lives_lost | 52 | 46 | Wisconsin Shipwrecks |
| Milwaukee | depth_ft | 90-120 | 120-125 | Wisconsin Shipwrecks |
| Appomattox | length_ft, lives_lost | 330; unknown | 319.8; none | Wisconsin Shipwrecks |
| Sandusky | lives_lost | 7 | unknown | preserve gives no number |
| Fleetwing | length_ft, depth_ft | 135; 11-25 | 135.3; 5-25 | Wisconsin Shipwrecks |
| Niagara | length_ft | 245 | 225 | Wisconsin Shipwrecks |
| Niagara | lat, lon | 43.24, -87.85 | 43.4885, -87.7748 | Wisconsin Shipwrecks (the Wikipedia point is about 17 miles too far south) |
| Anna C. Minch | lat, lon | blank | 43.7631, -86.4629 | Michigan Shipwreck Research Association (bow) |
| G. P. Griffith | depth_ft, status | 18; found 2024 (reported) | blank; unknown | the report could not be read |
| Dean Richmond | lives_lost | unknown | 18 | WQLN/PBS documentary |
| Dean Richmond | length_ft, depth_ft, found year | 238; 95-110; 1983 | blank | none is on a page read in full |
| Admiral | year_built, length_ft, depth_ft | 1907; 93; 75 | blank | came from ohioshipwrecks.org |
| Anthony Wayne | lives_lost | 38 | unknown | Wikipedia gives no death count |
| St. Peter | lat, lon | 43.31, -77.13 | blank | NOAA lists coordinates as to be announced |
| St. Peter | status, depth_ft | found 1971; 117-125 | found 1970; 120 | NOAA |
| David W. Mills | depth_ft | 12-25 | 11-17 | NOAA |
| David W. Mills | lat, lon | 43.44, -76.58 | 43.4421, -76.5835 | NOAA |
| George A. Marsh | depth_ft | 75-80 | 80-82 | Wikipedia 80 ft, Canadian Geographic 25 m |

Checks against the coordinator's list: David W. Mills confirmed (16 ft in the data box, "11 to 17 feet" in the text; "Built: 1866" in the data box against 1874 in the text and on Wikipedia, 1874 kept). Bermuda confirmed (150 ft, 20 ft). Hamilton and Scourge: the Parks Canada page says both things; its plaque text reads "Discovered ... in 1973" and its description says "discovered in their current location in 1979". 1973 is kept and the conflict recorded. Pewabic confirmed (at least 35 of an estimated 150 passengers). Carl D. Bradley: 360-372 ft is from Wikipedia; the only other readable figure is 375 ft on a radio-station page.

## Positions in version 2

- 15 rows carry a four-decimal position converted from GPS published by the managing body (`position_quality` begins "published by ..."): Cedarville, Sandusky (Straits Preserve); Windiate, Fay, Pewabic, Monohansett, Nordmeer (NOAA Thunder Bay); Rouse Simmons, Milwaukee, Appomattox, Fleetwing, Niagara (Wisconsin Shipwrecks); Anna C. Minch (MSRA); David W. Mills, Hartford (NOAA Lake Ontario).
- 18 rows keep a two-decimal position from Wikipedia ("published (Wikipedia ...)"), because the official page gives none or there is no official page.
- 13 rows are "approximate area" with no coordinate. St. Peter joined this group (NOAA withholds it); Anna C. Minch left it. Success has only a place description.
- The grave-site rule is applied as in version 1: no coordinate for Fitzgerald, Smith, Western Reserve, Morrell, Bradley, Lady Elgin, Atlantic, Hamilton and Scourge, HMS Ontario, Ironton. Where the managing body itself publishes the GPS of a wreck with lives lost (Pewabic, Windiate, Cedarville, Sandusky, Rouse Simmons, Milwaukee, Niagara, Anna C. Minch), its published position is used.

## Still weak

1. **Lake Erie as a whole** (see above): five of eight rows are Wikipedia-only and Admiral and Dean Richmond have blank dimensions and depth.
2. **Charles S. Price depth**: 94 ft is what Wikipedia's text says and is the only figure on a page read in full. Version 1 had 47-64 ft from the Michigan Preserves page (unreadable), and other unread pages said 65 to 75 ft. One of these is wrong; the preserve page must be checked by a person.
3. **Regina and Charles S. Price generally**: the only readable second sources are National Weather Service storm summaries, which confirm the loss and the date but nothing about the wreck. Depth, length, crew, discovery and preserve status are Wikipedia-only. The preserve name (Sanilac Shores) was removed because no page naming it for these wrecks could be read.
4. **Henry B. Smith, Carl D. Bradley, Daniel J. Morrell**: second sources read in full confirm the event and location only. Dimensions, depth and discovery details are Wikipedia-only.
5. **Madeira and Thomas Wilson**: the Minnesota Historical Society page confirms the story and the losses but not depth, dimensions or position. The Madeira anchor display at Split Rock and kayak access were removed from `how_to_see` because the pages behind them could not be read; they may well be true.
6. **Bermuda**: the glass-bottom boat is supported only by a general National Park Service statement that wrecks in the area can be seen from a glass-bottom cruise boat. The operator's page naming the Bermuda could not be read. Snorkel and kayak were removed.
7. **Rouse Simmons and Niagara sanctuary membership**: NOAA has no per-wreck pages for the Wisconsin sanctuary. Niagara is named in Wikipedia's sanctuary article; Rouse Simmons is supported only by NOAA's remark that Christmas trees are among the cargoes inside the sanctuary.
8. **Milwaukee**: Wisconsin Shipwrecks says 46 lost, Wikipedia 52; the Wisconsin figure is used. Its data box shows a length of 388, which looks like a slip for 338.
9. **"Never lost from view"** remains my inference for Madeira, Thomas Wilson, Bermuda, Cedarville, Charles S. Price, Monohansett, Emperor, Samuel P. Ely, Nordmeer, HMS St Lawrence and Success: no page uses those words.
10. **Dive labels** are still my classification from depth, except where a manager's own wording is quoted.
11. **Hartford**: NOAA calls the beach wreckage "believed to be from Hartford" and says the offshore wreck reported in 1971 has not been relocated.
12. **Unverified "no lives lost"**: Sweepstakes, Nordmeer and Success are inferred from the accounts, not stated.

## Row-by-row changes from version 1

- **GL01 Edmund Fitzgerald** (full page): depth 530 -> 530-535 (GLSHS: stern name seen 535 ft down)
- **GL02 Henry B. Smith** (full page): second source changed to the National Weather Service 1913 storm retrospective (read in full); date 1913-11-10 -> 1913-11-09 (NWS: sank about 6 pm on 9 November)
- **GL03 Kamloops** (full page): how_to_see now quotes the park position on diving
- **GL04 America** (full page): length 182 -> 182.6 (NPS: 164.6 ft as built, lengthened to 182.6 ft in 1910-11); survivors 48 removed (figure came from a page not read in full)
- **GL05 Madeira** (full page): kayak access and the anchor display removed from how_to_see (both came from pages not read in full); survivors and crew size now Wikipedia-only
- **GL06 Bannockburn** (not readable): no second source could be read in full; second-source URL removed
- **GL07 Thomas Wilson** (full page): Checked against the official page read in full; no change to figures.
- **GL08 Gunilda** (not readable): no second source could be read in full (Shotline Diving is not accepted as a source); lives_lost none -> unknown (Wikipedia does not state it in so many words)
- **GL09 Emperor** (full page): REPLACES Vienna. Vienna had no second source readable from here; Emperor has a National Park Service page and dataset.
- **GL10 Samuel P. Ely** (full page): REPLACES Cyprus. Cyprus had no second source readable from here; Samuel P. Ely is on the Minnesota Historical Society page and is a shallow, accessible wreck.
- **GL11 Bermuda** (full page): length 136 -> 150 and depth 12-30 -> 20 (National Park Service page read in full); snorkel and kayak removed from how_to_see; glass-bottom boat kept only as the general NPS statement; cause reworded (NPS gives no cause)
- **GL12 Western Reserve** (full page): second source is now the Great Lakes Shipwreck Historical Society release (WPR article also read in full); length 301 -> 300
- **GL13 Cedarville** (full page): length 588 -> 604 (preserve: 604 ft long, 588 ft keel); position now the preserve bow position
- **GL14 Daniel J. Morrell** (full page): second source changed to a Great Lakes Now article read in full; depth 200-220 -> 220; museum artifact added
- **GL15 Ironton** (full page): length 191 -> 190.9
- **GL16 Cornelia B. Windiate** (full page): position now NOAA GPS (differs from the Wikipedia coordinate used in v1 by about 5 miles of longitude); date_lost 1875 -> 1875-11-27 (NOAA)
- **GL17 Sweepstakes** (full page): Checked against the official page read in full; no change to figures.
- **GL18 Regina** (full page): second source changed to the National Weather Service 1913 storm retrospective (the Michigan Preserves page cannot be read); preserve name removed
- **GL19 Charles S. Price** (full page): second source changed to the National Weather Service 1913 storm pages; depth 47-64 -> 94 (the only figure on a page read in full, Wikipedia); preserve name removed; nearest place corrected to south of Lexington
- **GL20 Joseph S. Fay** (full page): survivors 13 removed (crew size is not on the NOAA page); depth 0-17 -> 0-19
- **GL21 Pewabic** (full page): lives_lost unknown -> 35 (NOAA: at least 35 of an estimated 150 passengers)
- **GL22 Monohansett** (full page): survivors 12 added (NOAA: all 12 crew rescued)
- **GL23 Nordmeer** (full page): REPLACES Wexford. Wexford had no second source readable from here beyond a storm summary; Nordmeer has a NOAA sanctuary page with GPS.
- **GL24 Asia** (not readable): no second source could be read in full (Shotline Diving is not accepted as a source)
- **GL25 Carl D. Bradley** (full page): second source changed to a National Weather Service document read in full; depth 360 -> 360-372 (Wikipedia: 60 to 62 fathoms)
- **GL26 Rouse Simmons** (full page): lives_lost unknown -> 16 and depth 170-180 -> 165-172 (Wisconsin Shipwrecks page); position now the Wisconsin Shipwrecks GPS; second source is now that page
- **GL27 Lady Elgin** (full page): second source changed to a WPR article read in full (an Illinois history journal page was also read)
- **GL28 Le Griffon** (full page): second source changed to the Wisconsin Shipwrecks page read in full
- **GL29 Francisco Morazan** (full page): date 1960-11-29 -> 1960-11-28 (National Park Service: night of 28 November); depth 15 added; snorkel removed; preserve added; hook corrected: a few hundred yards offshore, not feet
- **GL30 Milwaukee** (full page): lives_lost 52 -> 46 and depth 90-120 -> 120-125 (Wisconsin Shipwrecks page); position now its GPS
- **GL31 Appomattox** (full page): lives_lost unknown -> none; length 330 -> 319.8; position now the Wisconsin Shipwrecks GPS; snorkel removed
- **GL32 Sandusky** (full page): lives_lost 7 -> unknown (the preserve says the whole crew was lost but gives no number; the figure 7 came from Shotline Diving); position now the preserve GPS; second source is now a Wikipedia list
- **GL33 Fleetwing** (full page): length 135 -> 135.3, depth 11-25 -> 5-25, position now the Wisconsin Shipwrecks GPS; snorkel and kayak removed (not stated on a page read in full)
- **GL34 Niagara** (full page): position now the Wisconsin Shipwrecks GPS, which is about 17 miles north of the Wikipedia coordinate used in v1; length 245 -> 225
- **GL35 Anna C. Minch** (full page): position now published: Michigan Shipwreck Research Association GPS for the bow (v1 left it blank)
- **GL36 Marquette & Bessemer No. 2** (full page): second source changed to a WQLN/PBS documentary transcript read in full (ohioshipwrecks.org is no longer a shipwreck site)
- **GL37 Atlantic** (not readable): no second source could be read in full (Shotline Diving is not accepted as a source)
- **GL38 G. P. Griffith** (not readable): no second source could be read in full; the 2024 debris-field report, the 18 ft depth and the marker text were dropped because none of those pages could be read; status found 2024 -> unknown
- **GL39 Dean Richmond** (full page): sources are now the WQLN/PBS documentary transcript and a Wikipedia list; lives_lost unknown -> 18; length, depth and discovery year blanked (not given on any page read in full)
- **GL40 Admiral** (full page): second source changed to a Great Lakes Now article read in full; year built, length and depth blanked (they came from ohioshipwrecks.org, which could not be read and is no longer a shipwreck site); museum artifact added
- **GL41 Anthony Wayne** (not readable): no second source could be read in full; lives_lost 38 -> unknown (Wikipedia gives 80 to 100 aboard and about 30 survivors, no death count)
- **GL42 James B. Colgate** (not readable): no second source could be read in full; "found upside down" removed from the hook
- **GL43 Success** (not readable): REPLACES Adventure. Adventure rested on one line of a Wikipedia list plus pages that cannot be read (ohioshipwrecks.org now serves an unrelated site); Success at least has a full Wikipedia article. Still single-source.
- **GL44 Hamilton and Scourge** (full page): Checked against the official page read in full; no change to figures.
- **GL45 HMS Ontario** (full page): second source changed to a New York Sea Grant release read in full
- **GL46 St. Peter** (full page): position withdrawn: NOAA lists the coordinates as to be announced; found 1971 -> 1970 (NOAA: 14-15 August 1970); depth 117-125 -> 120; museum artifact added
- **GL47 David W. Mills** (full page): depth 12-25 -> 11-17 (NOAA); position now NOAA GPS; kayak added (NOAA: paddlers, boaters, snorkelers and divers); distance 4.5 -> 4 miles per NOAA; length 202 -> 202.3 (NOAA)
- **GL48 George A. Marsh** (full page): second source changed to a Canadian Geographic article read in full; depth 75-80 -> 80-82
- **GL49 HMS St Lawrence** (full page): second source changed to the Parks Canada designation page read in full; protected area added
- **GL50 Hartford** (full page): REPLACES Alexandria. Alexandria had no second source readable from here; Hartford has a NOAA sanctuary page with GPS and wreckage that sometimes shows on a public beach.

## Remaining conflicts, row by row

- **GL01 Edmund Fitzgerald**: Depth: Wikipedia 530 ft; Great Lakes Shipwreck Historical Society 535 ft. Both give 17 miles north-northwest of Whitefish Point.
- **GL02 Henry B. Smith**: Date: National Weather Service says she sank about 6 pm on 9 November 1913; Wikipedia says 9 or 10 November. Both place the wreck 30 miles north of Marquette.
- **GL03 Kamloops**: Depth: National Park Service 175 ft minimum, 260 ft maximum; Wikipedia more than 260 ft. Wikipedia dates the loss "on or about 7 December 1927"; NPS gives 7 December.
- **GL04 America**: Length: National Park Service 182.6 ft after lengthening (164.6 ft as built); Wikipedia infobox 183 ft and text 184 ft. Depth: NPS 2-80 ft; Wikipedia 2-85 ft. NPS says everyone aboard got off; it gives no count.
- **GL05 Madeira**: Minnesota Historical Society gives the date and "all but one of the crew saved" but no dimensions, depth or crew number; those are from Wikipedia only.
- **GL06 Bannockburn**: None recorded: only Wikipedia could be read in full.
- **GL07 Thomas Wilson**: None between the two pages read. Minnesota Historical Society confirms the date, the collision, nine of 20 crew lost and the new harbor rules; it gives no depth or dimensions.
- **GL08 Gunilda**: Date: Wikipedia gives 11 August 1911 and notes that some sources say 29 August and one says 31 August.
- **GL09 Emperor**: None between the two pages read (built 1910, 525 ft, 12 lost, 25-175 ft in both).
- **GL10 Samuel P. Ely**: Date: Minnesota Historical Society 29 October 1896; Wikipedia infobox 30 October (she sank in the early hours).
- **GL11 Bermuda**: Wikipedia list gives 1870/1883 as the loss years (sunk 1870, raised and re-sunk 1883) and no dimensions; National Park Service gives 150 ft, 20 ft of water, 15 October 1870, three lost. The v1 length of 136 ft came from a database page that could not be read.
- **GL12 Western Reserve**: Length: GLSHS and WPR 300 ft; Wikipedia text 301 ft, infobox 300 ft 7 in. Depth given only as "approximately 600 ft".
- **GL13 Cedarville**: Condition: Wikipedia says the wreck lies in two halves; the Straits of Mackinac Shipwreck Preserve says she is intact, on her starboard side, forward section about 45 degrees from fully inverted (preserve followed). Length: preserve 604 ft (588 ft keel); Wikipedia 588.3 ft. Depth: preserve 40-110 ft; Wikipedia 35-110 ft.
- **GL14 Daniel J. Morrell**: Length: Wikipedia text 602 ft, infobox 603 ft; a National Weather Service talk and a radio-station article round to 600 ft. A radio-station article puts the wreck about 30 miles northeast of Harbor Beach with the halves six miles apart; Wikipedia says five miles apart.
- **GL15 Ironton**: None between the two pages read. NOAA lists GPS and depth as to be announced and no mooring.
- **GL16 Cornelia B. Windiate**: Position: NOAA N45 19.526 W83 13.106; Wikipedia N45 19.552 W83 19.599 (NOAA used). Date: NOAA lists 27 November 1875 as the wreck date; Wikipedia gives that as the day she left Milwaukee. Depth: NOAA 180 ft in the data box and 185 ft in the text. Length: NOAA 138 ft in the data box and 139 ft in the text.
- **GL17 Sweepstakes**: None between the two pages read.
- **GL18 Regina**: Crew lost: Wikipedia gives a crew of 20; the other figures quoted in v1 came from pages not read in full. National Weather Service confirms only the loss near Port Sanilac late on 9 November 1913.
- **GL19 Charles S. Price**: Depth: Wikipedia text says 28.6 m (94 ft); v1 carried 47-64 ft from the Michigan Preserves page, which cannot be read from here, and other unread pages gave 65-75 ft. This needs checking against the preserve page. National Weather Service confirms the loss on Lake Huron on 9 November 1913 with all hands.
- **GL20 Joseph S. Fay**: Depth: NOAA data box 17 ft; NOAA text says most of the wreck lies in 19 ft, 300 yards from shore, with a section on the beach. Wikipedia says she grounded 200 yards from the lighthouse.
- **GL21 Pewabic**: Lives lost: NOAA says at least 35 drowned of an estimated 150 passengers; Wikipedia says 100 to 125. Depth: NOAA 165 ft; Wikipedia "over 160 ft" and 182 ft.
- **GL22 Monohansett**: None between the two pages read (18 ft, 23 November 1907).
- **GL23 Nordmeer**: None between the two pages read. Wikipedia says she first settled in about 22 ft; both give 40 ft today.
- **GL24 Asia**: None recorded: only Wikipedia could be read in full.
- **GL25 Carl D. Bradley**: Length: Wikipedia 639 ft; National Weather Service talk notes say "623 foot". Depth: Wikipedia 360-372 ft; a radio-station article (wgrd.com) says 375 ft, 12 miles southwest of Gull Island. Wikipedia publishes a coordinate; only the general area is given here.
- **GL26 Rouse Simmons**: Lives lost: Wisconsin Shipwrecks lists 16 (its text: the captain and an estimated 16 crew and passengers); Wikipedia's infobox says 17. Depth: Wisconsin Shipwrecks 165 ft; Wikipedia 172 ft. Length: 123.5 ft in the data box, 124.2 ft in the text. Sanctuary: NOAA's designation article lists Christmas trees among the cargoes inside the sanctuary but does not name the ship.
- **GL27 Lady Elgin**: Lives lost: WPR says at least 300; Wikipedia says about 300, with 98 saved; an Illinois history journal says about 339. Depth: WPR 50 ft; Wikipedia 50-60 ft. The passenger list was lost.
- **GL28 Le Griffon**: No confirmed wreck: Wisconsin Shipwrecks says reported discoveries in Lake Michigan and Lake Huron all lack sufficient evidence. Both pages give 18 September 1679 as the day she sailed.
- **GL29 Francisco Morazan**: Date: National Park Service says she grounded on the night of 28 November 1960; Wikipedia says 29 November; an NPS diving page says "a December 1960 snowstorm". Length: Wikipedia 234 ft 5 in; NPS diving page 246 ft. Distance offshore: NPS 300 yards. People aboard: NPS captain, 12 crew and the captain's wife; Wikipedia infobox crew of 19.
- **GL30 Milwaukee**: Lives lost: Wisconsin Shipwrecks 46; Wikipedia 52. Depth: Wisconsin Shipwrecks 120-125 ft; Wikipedia 90-120 ft. Length: Wikipedia 338 ft; the Wisconsin Shipwrecks data box shows 388. Built: launched December 1902 (both); Wisconsin Shipwrecks titles the page 1903.
- **GL31 Appomattox**: Length: 319.8 ft (Wisconsin Shipwrecks; Wikipedia hull length) vs 330 ft overall (Wikipedia).
- **GL32 Sandusky**: Date: preserve 20 September 1856 (some reports 18 September); the Wikipedia list gives "either 18 or 20 September". Depth: preserve data box 70-84 ft, text 85 ft.
- **GL33 Fleetwing**: Depth: Wisconsin Shipwrecks 5-25 ft (main section 11-13 ft); Wikipedia 10-30 ft.
- **GL34 Niagara**: Position: Wisconsin Shipwrecks N43 29.31 W87 46.490; Wikipedia N43 14 18 W87 50 43 (Wisconsin Shipwrecks used). Length: Wisconsin Shipwrecks 225 ft; Wikipedia text 245 ft, infobox 230 ft. Lives lost: Wisconsin Shipwrecks 60; Wikipedia "more than 60". Date: 24 September 1856 (Wisconsin Shipwrecks, Wikipedia infobox) vs 23 September (Wikipedia text).
- **GL35 Anna C. Minch**: Position: MSRA bow N43 45.784 W86 27.776, stern about 600 ft away; the Wikipedia coordinate plots several miles offshore (MSRA used). Length: 380 ft (both); MSRA adds a Canadian registry length of 387.1 ft. Found by a fisherman in 1940-41.
- **GL36 Marquette & Bessemer No. 2**: Date: the documentary says she left Conneaut on 7 December 1909; Wikipedia dates the loss to 8 December. People aboard: Wikipedia says 30 to 38 were lost; the documentary speaks of about 32 crew and one passenger.
- **GL37 Atlantic**: Lives lost: Wikipedia says at least 150 and perhaps as many as 300. Year built: 1848 or 1849 (both in Wikipedia).
- **GL38 G. P. Griffith**: Lives lost: Wikipedia says between 241 and 289; the ship's records were lost.
- **GL39 Dean Richmond**: None between the two pages read; the Wikipedia list gives only the date and position. v1 depth (95-110 ft), length (238 ft) and discovery year (1983) came from pages that could not be read.
- **GL40 Admiral**: Discovery: a Wikipedia list says a commercial diver found the wreck in 1969; Great Lakes Now says it was found in the 1970s.
- **GL41 Anthony Wayne**: None recorded: only Wikipedia could be read in full.
- **GL42 James B. Colgate**: Wikipedia places the sinking off Long Point and the wreck off Erieau.
- **GL43 Success**: None recorded: only Wikipedia could be read in full.
- **GL44 Hamilton and Scourge**: Lives lost: Parks Canada says more than 50 (and that fewer than a quarter of more than 70 crew survived); Wikipedia says more than 80, with 16 survivors. Discovery: Parks Canada's plaque text says 1973, its description says the wrecks were discovered in their current location in 1979. Wikipedia publishes a coordinate; only the general area is given.
- **GL45 HMS Ontario**: Lives lost: Wikipedia's text says approximately 80 and its infobox 130 believed lost; New York Sea Grant gives no figure. Discovery: Sea Grant says May 2008; Wikipedia says June 2008. Both give about 500 ft and say the position is undisclosed and the site is a war grave.
- **GL46 St. Peter**: Discovery: NOAA 14-15 August 1970; Wikipedia 1971. Depth: NOAA 120 ft; Wikipedia 117 ft. Rescue: NOAA says the tug Proctor found the captain; Wikipedia credits Life-Saving Service surfmen. Wikipedia prints a coordinate (National Register listing, address restricted); NOAA has not released one.
- **GL47 David W. Mills**: Year built: the NOAA data box says 1866 but its text, and Wikipedia, say 1874 (as Sparta). Distance from Oswego: NOAA 4 miles; Wikipedia 4.5 miles. Depth: NOAA 16 ft in the data box, 11-17 ft in the text; the boiler comes within 2 ft of the surface.
- **GL48 George A. Marsh**: Length: Wikipedia 36 m (118 ft); Canadian Geographic about 40 m. Depth: Wikipedia about 80 ft; Canadian Geographic about 25 m (82 ft). Both give 12 lost of 14 aboard and a Michigan City, 1882 build; Wikipedia's infobox says completed 1887.
- **GL49 HMS St Lawrence**: None between the two pages read. Parks Canada gives no depth, position or condition; Wikipedia says only the keel and frame ribs remained as of 2009.
- **GL50 Hartford**: Date: NOAA 11 October 1894; the Wikipedia list says the storm struck on 12 October. NOAA says divers reported the offshore wreck in about 40 ft in 1971 and that it has not been relocated; NOAA describes the beach wreckage as believed to be from Hartford.

## Rows still lacking a second source read in full

- GL06 Bannockburn (Superior): Wikipedia only (https://en.wikipedia.org/wiki/SS_Bannockburn)
- GL08 Gunilda (Superior): Wikipedia only (https://en.wikipedia.org/wiki/Gunilda)
- GL24 Asia (Huron): Wikipedia only (https://en.wikipedia.org/wiki/SS_Asia_(1873))
- GL37 Atlantic (Erie): Wikipedia only (https://en.wikipedia.org/wiki/Atlantic_(1848_ship))
- GL38 G. P. Griffith (Erie): Wikipedia only (https://en.wikipedia.org/wiki/SS_G._P._Griffith)
- GL41 Anthony Wayne (Erie): Wikipedia only (https://en.wikipedia.org/wiki/Anthony_Wayne_(steamboat))
- GL42 James B. Colgate (Erie): Wikipedia only (https://en.wikipedia.org/wiki/James_B._Colgate_(ship))
- GL43 Success (Erie): Wikipedia only (https://en.wikipedia.org/wiki/Success_(prison_ship))

## Fields resting on a single page, row by row

- GL01 Edmund Fitzgerald: year_built; protected_area
- GL02 Henry B. Smith: year_built; length_ft; depth_ft; lives_lost; survivors; status
- GL03 Kamloops: lat; lon
- GL04 America: lat; lon
- GL05 Madeira: year_built; length_ft; depth_ft; lat; lon; survivors; status
- GL06 Bannockburn: all fields (Wikipedia only)
- GL07 Thomas Wilson: length_ft; depth_ft; lat; lon; status; how_to_see (museum items)
- GL08 Gunilda: all fields (Wikipedia only)
- GL09 Emperor: lat; lon; survivors; status
- GL10 Samuel P. Ely: length_ft; lat; lon; lives_lost; survivors; how_to_see
- GL11 Bermuda: year_built; lat; lon; length_ft; depth_ft; lives_lost; date_lost; status
- GL13 Cedarville: status
- GL14 Daniel J. Morrell: year_built; length_ft; depth_ft; nearest_place; status
- GL17 Sweepstakes: lat; lon; how_to_see (museum name-board); lives_lost (inferred from the account, not stated)
- GL18 Regina: year_built; length_ft; depth_ft; lat; lon; status; protected_area; lives_lost
- GL19 Charles S. Price: year_built; length_ft; depth_ft; lat; lon; status; lives_lost
- GL21 Pewabic: status; hook (salvage years)
- GL22 Monohansett: status
- GL23 Nordmeer: survivors; lives_lost (no deaths is implied by both pages, stated by neither)
- GL24 Asia: all fields (Wikipedia only)
- GL25 Carl D. Bradley: year_built; length_ft; depth_ft; status; how_to_see (bell)
- GL26 Rouse Simmons: how_to_see (ship's wheel); protected_area
- GL27 Lady Elgin: year_built; length_ft; status; survivors
- GL28 Le Griffon: lives_lost; nearest_place
- GL29 Francisco Morazan: lat; lon; year_built
- GL30 Milwaukee: how_to_see (lifeboat)
- GL32 Sandusky: length_ft; depth_ft; how_to_see; status; survivors
- GL34 Niagara: protected_area
- GL36 Marquette & Bessemer No. 2: length_ft; lives_lost
- GL37 Atlantic: all fields (Wikipedia only)
- GL38 G. P. Griffith: all fields (Wikipedia only)
- GL39 Dean Richmond: year_built; lives_lost; nearest_place; lat; lon; hook
- GL40 Admiral: lat; lon; how_to_see (museum)
- GL41 Anthony Wayne: all fields (Wikipedia only)
- GL42 James B. Colgate: all fields (Wikipedia only)
- GL43 Success: all fields (Wikipedia only); lives_lost is inferred (she was a grounded hulk), not stated
- GL44 Hamilton and Scourge: year_built; survivors
- GL45 HMS Ontario: lives_lost; year_built
- GL48 George A. Marsh: length_ft; lat; lon; status
- GL49 HMS St Lawrence: date_lost; length_ft; depth_ft; lat; lon; status; how_to_see; lives_lost
- GL50 Hartford: length_ft; lives_lost; status; lat; lon
