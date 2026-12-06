# Great Lakes Shipwreck Atlas: research notes

Companion to `wrecks.csv` (50 wrecks). Research done 2026-12-06. Nothing here has been checked by a human yet.

## Read this first: how the sources were actually read

- Wikipedia articles were downloaded in full and read directly.
- Almost every second source (NOAA Thunder Bay, Straits of Mackinac Shipwreck Preserve, Wisconsin Shipwrecks, Michigan Underwater Preserves, Parks Canada, Ohio Shipwrecks, museum and news pages) could **not** be opened as a full page: this session's network allowlist blocks those hosts. They were read only through web-search result summaries, which quote or paraphrase the page. The facts attributed to them in the CSV are what those summaries reported.
- Only two second sources were read as full pages: the WPR article on the Western Reserve (GL12) and the Great Lakes Now piece on the Joseph S. Fay (GL20).
- Before this goes to print, every `source2_url` should be opened and the row checked against it. Hosts that would need to be allowed to do that from this environment: thunderbay.noaa.gov, sanctuaries.noaa.gov, www.straitspreserve.com, wisconsinshipwrecks.org, wisconsinhistory.org, www.michiganpreserves.org, www.nps.gov, parks.canada.ca, www.pc.gc.ca, ohioshipwrecks.org, www.mnhs.org, shipwreckmuseum.com, www.hmdb.org, shotlinediving.com, www.regsciconsort.com, www.michiganshipwrecks.org, www.mprnews.org, www.toledoblade.com.
- One search result page carried an embedded instruction unrelated to the task (asking for a recipe). It was ignored.

## Selection logic

- Target spread met exactly: Superior 12, Huron 12 (Georgian Bay included), Michigan 11, Erie 8, Ontario 7.
- All 16 must-include wrecks are in. Hamilton and Scourge share one row (GL44).
- Order of preference used for the other 34: (a) famous names people will look for (Bannockburn, Pewabic, Atlantic, G. P. Griffith, HMS Ontario, Le Griffon, Marquette & Bessemer No. 2, Asia, Western Reserve, Cyprus, Gunilda); (b) wrecks an ordinary visitor can see: Bermuda (glass-bottom boat), Monohansett (glass-bottom boat, kayak), Joseph S. Fay (on the beach), Francisco Morazan (above water), Fleetwing, Appomattox, Adventure, David W. Mills, Alexandria, America, HMS St Lawrence; (c) strong story or preservation: Thomas Wilson, Vienna, Wexford, Sandusky, Niagara, Anna C. Minch, Dean Richmond, Admiral, Anthony Wayne, James B. Colgate, St. Peter, George A. Marsh; (d) exactly four never-found ships: Bannockburn, Asia, Le Griffon, Marquette & Bessemer No. 2.
- Sandusky lies in the Straits of Mackinac west of the bridge and is counted under Lake Michigan; Cedarville lies east of the bridge and is counted under Lake Huron.
- Le Griffon is filed under Lake Michigan because she was last seen leaving the Green Bay area. Where she was lost is not known.

## Position rule as applied

- `published` (32 rows): two-decimal lat/lon taken from a published position: a National Register listing or preserve position as carried on Wikipedia, or a Wikipedia shipwreck-list table. For Admiral, Adventure and Dean Richmond the published position is only to the nearest minute (about a mile).
- `approximate area` (14 rows, lat/lon left blank): Edmund Fitzgerald, Henry B. Smith, Cyprus, Western Reserve, Daniel J. Morrell, Ironton, Carl D. Bradley, Lady Elgin, Anna C. Minch, Atlantic, G. P. Griffith, Hamilton and Scourge, HMS Ontario, Alexandria. Reasons: site legally restricted (Fitzgerald, Hamilton and Scourge), position withheld by finders or managers (HMS Ontario, Ironton, Western Reserve, Smith, Cyprus), deep grave site not managed as a public dive site (Bradley, Morrell, Atlantic), privately owned wreck (Lady Elgin), conflicting published positions (Anna C. Minch), or a clear place name but no published coordinate (Griffith, Alexandria).
- Wikipedia does print coordinates for Fitzgerald, Smith, Cyprus, Morrell, Bradley, Lady Elgin, Atlantic and Hamilton/Scourge. They were deliberately left out. If the map needs a dot, place it from the `nearest_place` description.
- `unknown` (4 rows): the four never-found ships.
- No coordinate in the file was estimated or adjusted by me.

## Facts NOT confirmed by two sources (check before print)

General: `how_to_see` values of "recreational dive" versus "technical dive" are my classification from the published depth (deeper than about 130 ft = technical). They are not statements from a preserve about who may dive.

- GL01 Edmund Fitzgerald: Ontario Heritage Act licence requirement is from Wikipedia only.
- GL02 Henry B. Smith: length 545 ft from Wikipedia only.
- GL03 Kamloops: crew of 22 from Wikipedia only.
- GL04 America: 48 aboard from one 1928 record; "never lost from view" is my reading of the fact that the bow has always been visible, no source uses those words.
- GL05 Madeira: kayak access rests on one Star Tribune article; "never lost from view" is inferred (wreck against the cliff, first dived 1955). Not confirmed whether the wreck lies inside Split Rock Lighthouse State Park, so `protected_area` is blank (it is on the National Register).
- GL06 Bannockburn: last-sighting position from Wikipedia only.
- GL07 Thomas Wilson: artifacts at the SS Meteor museum from Wikipedia only; "never lost from view" inferred, no source gives a discovery date.
- GL08 Gunilda: 195 ft length and the coordinates from Wikipedia only.
- GL09 Vienna: discovery in 1975 and the museum loan from Wikipedia only.
- GL11 Bermuda: coordinates from a Wikipedia list table only; snorkel and kayak access rest on a paddle-shop blog and tour pages; "never lost from view" inferred (raised and re-sunk in 1883, buoyed site).
- GL13 Cedarville: length and coordinates from Wikipedia only; "never lost from view" inferred.
- GL14 Daniel J. Morrell: no source read gives a firm discovery year for either section.
- GL15 Ironton: exact loss date (26 September 1894) from a Wikipedia list only; NOAA gives September 1894.
- GL17 Sweepstakes: name-board at the Bruce County Museum from Wikipedia only; "no lives lost" is inferred from the account (towed in damaged, sank at the harbour weeks later); snorkelling is mentioned by Wikipedia, not confirmed on the Parks Canada page.
- GL19 Charles S. Price: "never lost from view" inferred (she floated, then sank, and was identified in 1913).
- GL20 Joseph S. Fay: 14 aboard (so 13 survivors) from one source; snorkel and dive access inferred from the 17 ft depth.
- GL21 Pewabic: discovery year not established; lives lost left as unknown because estimates run from 33 to 125.
- GL22 Monohansett: build details and "crew rescued" from the NOAA page only; "never lost from view" inferred.
- GL23 Wexford: coordinate on Wikipedia is only to the nearest minute.
- GL25 Carl D. Bradley: Wikipedia says the bell was returned to Rogers City in 2007 and tolled at the Great Lakes Lore Maritime Museum in 2008; that it is on display there today is not confirmed.
- GL26 Rouse Simmons: ship's wheel at Rogers Street Fishing Village from Wikipedia only; membership of the Wisconsin Shipwreck Coast sanctuary rests on a National Marine Sanctuary Foundation page seen in summary. The Wisconsin Shipwrecks vessel page (wisconsinshipwrecks.org/Vessel/Details/541) should be read for depth and lives lost.
- GL27 Lady Elgin: "not accessible" is my reading of the private-ownership ruling.
- GL29 Francisco Morazan: length (234 ft 5 in) from Wikipedia only; coordinates from a Wikipedia list; snorkel and dive access not confirmed on the park page.
- GL30 Milwaukee: lifeboat at the Port Washington light station museum from Wikipedia only.
- GL31 Appomattox: lives lost left unknown (I believe none, but no source read says so); snorkel access inferred from the 15-20 ft depth.
- GL32 Sandusky: discovery year not confirmed (1981 is often quoted, not found in a source); coordinates from a Wikipedia list; museum name as given in a search summary.
- GL33 Fleetwing: length 135 ft from a tour operator's blog only.
- GL34 Niagara: discovery year not found; sanctuary membership from the Wikipedia sanctuary article.
- GL37 Atlantic: whether diving is permitted was not established.
- GL38 G. P. Griffith: the 2024 "found" report is one magazine article about a debris field, not an archaeological identification; the 18 ft depth comes from that article; 37 survivors from Wikipedia only.
- GL39 Dean Richmond, GL40 Admiral, GL43 Adventure: coordinates from a Wikipedia list table only, to the nearest minute.
- GL41 Anthony Wayne: "about 30 survivors" from Wikipedia only.
- GL42 James B. Colgate: no depth found in any source read (left blank).
- GL44 Hamilton and Scourge: length left blank (Wikipedia gives 112 ft for Hamilton, citing one website; nothing found for Scourge).
- GL47 David W. Mills: "no lives lost" is inferred from a 1919 newspaper note that the crew was taken off; the NOAA page was read through a mirror address and the URL in the CSV is the standard form of it, not tested.
- GL48 George A. Marsh: length 118 ft is a conversion of Wikipedia's 36 m and has no second source; year the wreck was found and buoyed not established.
- GL49 HMS St Lawrence: the two sources (Wikipedia, Shotline Diving) may not be independent; 30 ft depth, condition and dive access should be checked against the Parks Canada or Canadian Encyclopedia accounts. Date the hulk sank is not known.
- GL50 Alexandria: "no lives lost" inferred from a statement that the crew of 23 were brought ashore; whether anything is visible from shore today is not confirmed. The second source (a Maritime History of the Great Lakes article) was seen in summary only.

## Must-include wrecks: did the facts check out?

All 16 are included. Points to know:
- Cedarville: the Wikipedia "two halves" statement is contradicted by the Straits of Mackinac Shipwreck Preserve; the preserve's description is used.
- Ironton: depth and position are not public, so those cells are blank by design.
- Regina: the number lost is not settled (20, 25, 32 and 15 all appear).
- Rouse Simmons: the number lost is not settled (16 or 17 is usual).
- Lady Elgin: the number lost is an estimate ("about 300"; some say nearly 400).
- Hamilton and Scourge: the number lost differs sharply between Parks Canada (more than 50) and Wikipedia (more than 80).
- Daniel J. Morrell: published length differs (603 ft overall on Wikipedia, 586 ft on the state marker).
- America: published length differs (182, 183, 184 ft).

## Considered and dropped

- Emperor (Isle Royale, 1947), Samuel P. Ely (Two Harbors), USCGC Mesquite, Arlington, Samuel Mather: sound candidates; Superior quota already full with better-known or more visible wrecks.
- Mataafa: refloated and returned to service, so not a wreck today.
- Isaac M. Scott, Hydrus, Argus: more 1913-storm losses; Huron already has Regina, Price and Wexford.
- Nordmeer: replaced by Monohansett, which is on the glass-bottom boat route.
- City of Grand Rapids (Tobermory): lies beside Sweepstakes; one Big Tub Harbour entry judged enough.
- Waubuno: Georgian Bay slot given to Asia; the Wikipedia account of the hull is involved and I could not get a second source on its present state.
- Ohio (1875), Kyle Spangler: Thunder Bay wrecks with good pages, but less known than those kept.
- L. R. Doty, Louisiana, Prins Willem V, Eber Ward, Trinidad: Lake Michigan quota full; all usable as substitutes.
- Alvin Clark: raised in 1969 and later broken up, so there is nothing to see.
- Eastland: capsized in the Chicago River and was raised; not a lake wreck.
- Cleveco: lost with the Admiral; covered inside the Admiral entry. The hulk was later moved and re-sunk.
- Success (Port Clinton): a touring exhibition ship, not a lakes vessel; kept as a possible substitute for an Erie entry.
- Lake Serpent, Morning Star, Sultan, Sir C. T. Van Straubenzie: Erie candidates not researched far enough to meet the two-source rule.
- HMS Speedy (1804): would have been a fifth never-found ship; the limit is four.
- Nisbet Grammer (500 ft down, no lives lost), Comet, Wolfe Islander II (sunk on purpose as a dive site): Ontario quota full.

## Conflicts between sources, wreck by wreck

(Same text as the `conflicts` column, repeated here so it can be read in one place.)

- **GL01 Edmund Fitzgerald**: Depth: Wikipedia and Detroit Historical Society say 530 ft; a Great Lakes Shipwreck Historical Society page says 535 ft. Distance from Whitefish Point: 17 miles (Wikipedia, GLSHS wreck page) vs 15 miles (GLSHS lighthouse page).
- **GL02 Henry B. Smith**: Date: Wikipedia gives "9 or 10 November 1913" in the text and 10 November in the infobox. Wikipedia publishes a coordinate, but the finders have described the site only as about 30 miles north of Marquette.
- **GL03 Kamloops**: Date: Wikipedia says "on or about 7 December 1927". Depth: National Park Service lists 175 ft minimum, 260 ft maximum; Wikipedia says more than 260 ft; one magazine piece gives 170 ft maximum.
- **GL04 America**: Length: Lake Superior Magazine and Michigan Preserves say 182 ft; Wikipedia infobox says 183 ft and its text says 184 ft as built; a National Park Service construction page gives a registered length of 164.6 ft (before the 1911 lengthening). Depth: NPS dive table 2-80 ft; Wikipedia 2-85 ft. Date: one NPS page dates the grounding to 6 June 1928, most sources 7 June. People aboard: one 1928 record says 48, other accounts about 45.
- **GL05 Madeira**: People aboard: a historical marker and Wikipedia describe a crew of ten with one lost; a 1906 vessel-list record says 11 aboard, one lost.
- **GL06 Bannockburn**: Crew: usually given as 20; one exhibit page says she "usually carried 18 to 20". A low-quality web page claims she was found in 1977; that is a mix-up with the Kamloops.
- **GL07 Thomas Wilson**: Date: 7 June 1902 in most sources; one Minnesota Historical Society page gives 9 June.
- **GL08 Gunilda**: Date: Wikipedia and a 1911 newspaper clipping give 11 August 1911; other accounts give 29, 30 or 31 August. Depth: Wikipedia 270 ft (242 ft to the deck); Shotline Diving 260 ft.
- **GL09 Vienna**: Date: 17 September 1892 (Wikipedia infobox) vs 16 September in some dive guides.
- **GL10 Cyprus**: Length: 420 ft (Wikipedia) vs 420 ft between perpendiculars and 440 ft overall (Great Lakes vessel database). One compilation places the loss 19 miles off Deer Park instead of 8.
- **GL11 Bermuda**: Length: National Park Service says 150 ft; Great Lakes vessel database says 136 ft. Date: NPS gives 15 October 1870; other sources give spring 1870 or 9 October 1870. Depth: 20 ft (NPS article), 10-30 ft and 35 ft (other NPS pages), top of deck 12 ft (tour operator). She sank in Munising Bay in 1870, was raised in October 1883, towed to Murray Bay and sank again there.
- **GL12 Western Reserve**: Length: Wikipedia text 301 ft, infobox 300 ft 7 in; news reports "about 300 ft". Depth: "about 600 ft" in all reports (no exact figure published).
- **GL13 Cedarville**: Condition: Wikipedia says the wreck "lies in two halves"; the Straits of Mackinac Shipwreck Preserve says she is intact, on her starboard side, the forward section about 45 degrees from fully inverted (preserve followed). Depth: preserve 40-110 ft; Wikipedia 35-110 ft; other guides 105-120 ft.
- **GL14 Daniel J. Morrell**: Length: Wikipedia text 602 ft, infobox 603 ft; Michigan historical marker 586 ft. Depth: 220 ft (Wikipedia) vs about 200 ft and 218 ft (dive sources). Survivor found after "nearly 38 hours" (Wikipedia) vs "14 hours" (one web source). Wikipedia notes the wreck lies outside the Thumb Area Bottomland Preserve; another source places it just beyond the northern boundary.
- **GL15 Ironton**: Length: NOAA 190.9 ft; news reports 191 ft. Voyage: NOAA says Cleveland to Marquette, another report says the tow began at Ashtabula. NOAA's wreck page lists position and depth as to be announced.
- **GL16 Cornelia B. Windiate**: Year built: NOAA says launched 1874; a Great Lakes vessel database lists 1873. Depth: NOAA lists 180 ft and also "about 185 ft"; Wikipedia 185 ft. Date: she left Milwaukee on 27 November 1875 and was not seen again; no exact loss date. A Wisconsin loss list records 8 lost, other sources 9.
- **GL17 Sweepstakes**: Date: damaged in August 1885, sank in September 1885 (day not given); one website gives 1896, which Parks Canada and Wikipedia do not support.
- **GL18 Regina**: Crew lost: Wikipedia gives a crew of 20; other sources say 25, 32 and 15. Length: 249 ft (dive sources) vs 250 ft 3 in between perpendiculars (Wikipedia). Date: capsized and sank between 9 and 10 November 1913.
- **GL19 Charles S. Price**: Depth: Michigan Preserves 47-64 ft; Divers Alert Network 65 ft; another dive guide 70 ft; Wikipedia table 75 ft. Date: capsized 9 November 1913 and sank 17 November per Wikipedia.
- **GL20 Joseph S. Fay**: A historical marker gives a figure of 250 ft where Wikipedia gives a vessel length of 216 ft. In 2020 the beached section was reported to have moved about 10 ft during a storm.
- **GL21 Pewabic**: Lives lost: NOAA Thunder Bay says at least 35; a historical marker says at least 33; a NOAA Ocean Explorer page says about 125 of roughly 180 aboard; Wikipedia says 100 to 125. Depth: 165 ft (marker), "over 160 ft" and 182 ft (Wikipedia), about 180 ft (a newspaper archive record).
- **GL22 Monohansett**: Depth: NOAA 18 ft; Michigan State University Extension about 15 ft. Length is the wreck length listed by NOAA (160 ft). Built as Ira H. Owen, renamed 1882.
- **GL23 Wexford**: Lives lost: Wikipedia says sources range from 17 to 24; a newspaper-archive record says 19 men and one woman. Distance offshore: about 11 km (one source) vs about 9 miles off St. Joseph (another).
- **GL24 Asia**: Lives lost: Wikipedia 123; a Great Lakes vessel database says "exceeded 100". Date: 14 September 1882 (Wikipedia) vs 15 September (vessel database).
- **GL25 Carl D. Bradley**: Depth: about 360 ft (NOAA record card, 1959 Army Corps survey) vs 310-370 ft and 375 ft in other sources. Length: 639 ft (Wikipedia) vs 638 ft 9 in (NOAA record card). Wikipedia publishes a coordinate; only the general area is given here.
- **GL26 Rouse Simmons**: Lives lost: Wikipedia's infobox says 17; the Wisconsin Historical Society says the captain and an estimated 16 crew and passengers. Depth: 172 ft (Wikipedia), 170 ft (National Marine Sanctuary Foundation), 180 ft (another report).
- **GL27 Lady Elgin**: Lives lost: Wikipedia says "about 300" and "over 300", with 98 saved; other accounts say nearly 400 lost, and one says only 160 of nearly 700 aboard survived. The passenger list was lost. Location: off Highland Park (Wikipedia) vs off Highwood (other sources). The salvor who found the wreck was awarded ownership in 1999.
- **GL28 Le Griffon**: No confirmed wreck. A timber found near Poverty Island in 2001 and a debris field announced in 2014 were claimed as the Griffon; Michigan's state archaeologist identified the timber as a probable fishing-net stake and no identifying artifact has been produced. Other claimed sites exist in Lake Huron. Her size is not known. The lake of loss is itself uncertain; Lake Michigan is the usual assumption.
- **GL29 Francisco Morazan**: Distance offshore: the National Park Service says about 300 feet on one page and 300 yards on another. Date: 29 November 1960 (Wikipedia, NOAA) vs "a December 1960 snowstorm" (an NPS diving page). People aboard: NPS describes the captain, 12 crew and the captain's wife (14); Wikipedia's infobox lists a crew of 19.
- **GL30 Milwaukee**: Lives lost: Wikipedia says 52 men; a Wisconsin Marine Historical Society account says she left with a crew of 46. Depth: 90-120 ft (Wikipedia), 120 ft (marker), 90-125 ft and "about 130 ft" (a dive guide).
- **GL31 Appomattox**: Length: 330 ft overall and 319.8 ft hull length (both Wikipedia).
- **GL32 Sandusky**: Date: 20 September 1856 (preserve) vs 18 September (some reports); one dive-site profile cites a January 1857 loss report and notes the identification has been questioned. Lake: she lies west of the Mackinac Bridge, so she is counted here under Lake Michigan.
- **GL33 Fleetwing**: Depth: 11-25 ft (Wisconsin Maritime Trails marker), 5-30 ft (Wisconsin Shipwrecks vessel page), 10-30 ft (Wikipedia). She left Menominee on 26 September 1888; newspapers reported her going to pieces at Garrett Bay in October.
- **GL34 Niagara**: Lives lost: Wikipedia says "more than 60"; newspapers of the time about 100; one compilation 40-60; the Wisconsin Historical Society cites 100 and notes an estimate of 175. Length: 245 ft (Wikipedia text) vs 230 ft (Wikipedia infobox). Date: left Sheboygan 23 September, fire dated 23 or 24 September 1856. Year built: 1845 in most sources, 1846 in the National Register listing.
- **GL35 Anna C. Minch**: Position: the Michigan Shipwreck Research Association places the two sections about 1.5 miles south of Pentwater; the coordinate on Wikipedia plots several miles offshore, so no coordinate is given. Discovery: found by a fisherman in 1940-41.
- **GL36 Marquette & Bessemer No. 2**: Lives lost: Wikipedia says between 30 and 38; a railway historical society fleet list says 31; one contemporary report says 32 aboard. Date: 8 December 1909 (Wikipedia) vs 7 December (fleet list).
- **GL37 Atlantic**: Lives lost: Wikipedia says at least 150 and perhaps as many as 300; no exact count exists. Year built: 1848 or 1849. Court ruling dated December 1996 in one source and late 1997 in another. Wikipedia lists a coordinate to the nearest minute; only the general area is given here.
- **GL38 G. P. Griffith**: Lives lost: Wikipedia says between 241 and 289; an 1850 account says 275; a dive-site profile says about 154 bodies were recovered and 30 to 50 people were never found. Year built: 1848 (Wikipedia) vs 1847 (Lake Erie Living). Wreck: a 2024 Lake Erie Living article reports that a local diver found a debris field about 18 ft down off Willowick; one website instead credits a 2015 sonar find; dive-site profiles say no remains have been documented.
- **GL39 Dean Richmond**: Crew lost: sources give 18, 21 and 23. Depth: 95 ft (Regional Science Consortium), 90-100 ft (Shotline Diving), 110 ft (Shipwreck World). Length: 238 ft vs 236 ft. Location: off North East, Pennsylvania in most sources; "off Dunkirk, New York" in some. Discovery announced 13 or 15 July 1983. Coordinate is from a Wikipedia list, to the nearest minute.
- **GL40 Admiral**: Length: 93 ft (Ohio Shipwrecks) vs 90 ft (some lists). Depth: 75 ft vs 70 ft. Coordinate is from a Wikipedia list, to the nearest minute.
- **GL41 Anthony Wayne**: Lives lost: about 38 in one estimate; a compilation gives a range of 38 to 69. Wikipedia says about 100 were aboard and about 30 survived. Discovery: September 2006 (Wikipedia) vs late 2005 (another source).
- **GL42 James B. Colgate**: Crew: Wikipedia gives 26 aboard (25 lost); a vessel history says 26 of 27 lost; a newspaper-archive record lists a crew of 20. Location of loss: off Long Point (Wikipedia text) vs wreck found southwest of Erieau.
- **GL43 Adventure**: Date: 7 October 1903 (Ohio Shipwrecks, marker) vs 8 October (Shotline Diving). Depth: 15 ft (Ohio Shipwrecks) vs about 10 ft (Shotline Diving). Coordinate is from a Wikipedia list, to the nearest minute.
- **GL44 Hamilton and Scourge**: Lives lost: Parks Canada and the City of Hamilton say more than 50; Wikipedia says more than 80 (a survivor's account gives about 42 lost from each vessel). Distance: 10.5 km vs 11 km off Port Dalhousie. Wikipedia publishes a coordinate; the site is a protected archaeological site owned by the City of Hamilton, so only the general area is given.
- **GL45 HMS Ontario**: Lives lost: Wikipedia's text says approximately 80 and its infobox says 130 believed lost; Archaeology magazine says more than 120 aboard, including 30 American prisoners; CBS says as many as 130. Depth: about 500 ft; Wikipedia says more than 492 ft. The finders keep the position secret and treat the site as a war grave.
- **GL46 St. Peter**: Depth: 117 ft (Wikipedia), 125 ft (NOAA), 120 ft (a mapping site).
- **GL47 David W. Mills**: Depth: 16 ft (NOAA), 12-25 ft (Shotline Diving), 25 ft (Shipwreck World). Length: 202.3 ft (Shotline) vs 220 ft (Shipwreck World). Built as Sparta; renamed 1907 or 1910.
- **GL48 George A. Marsh**: Lives lost: Wikipedia says 12 of 14 aboard; a Great Lakes vessel database says nine. Date: 8 August 1917 (Wikipedia) vs 7 August (a newspaper-archive record). Built: Michigan City, Indiana (Wikipedia) vs Muskegon, Michigan (vessel database); Wikipedia text says 1882, its infobox 1887. Depth: 80 ft vs 75 ft. Location: off Amherst Island vs near Nine Mile Point, Simcoe Island.
- **GL49 HMS St Lawrence**: Condition: Wikipedia says only the keel and frame ribs remained as of 2009; a dive-site profile calls the wreck largely intact. Position differs slightly between the two sources (about 0.3 minute of latitude). Length is the gun-deck length (194 ft 2 in).
- **GL50 Alexandria**: Length: 161.7 ft (one listing) vs 173 ft (a Toronto Life report). Voyage: Port Hope to Toronto in one source, Montreal to Toronto in another. Cargo described as tomatoes in one source and canned potatoes in another.
