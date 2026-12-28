# Video 20 script: sources for every claim

Title: **We Drained Green Bay. Here's What Was Hidden at the Bottom** (58 characters). Script: [voiceover-sections.json](voiceover-sections.json), recording documents [elevenlabs-paste.docx](elevenlabs-paste.docx) and [elevenlabs-prompt.docx](elevenlabs-prompt.docx). All numbers and longer notes: [research/video-20/facts.md](../research/video-20/facts.md).

**Shape:** a walk. The film opens at the empty place, walks from Death's Door to the city in a day and a night (October, three miles an hour), and then goes back to the empty place and tells where the ship went. The times of day are real: at walking pace you reach the place where the *Alvin Clark* capsized at the hour she capsized, and the reef where the *Newman* struck at the hour she struck.

## The documents, all opened

| Short name | What it is | Where |
|---|---|---|
| NOAA | Bathymetry of Lake Michigan, text and depth grid | https://www.ngdc.noaa.gov/mgg/greatlakes/lakemich_cdrom/html/geomorph.htm ; grid: https://www.ngdc.noaa.gov/mgg/greatlakes/michigan/data/netcdf/michigan_lld.grd.gz (numbers: `tools/gfx/video20_geo.py`) |
| MSU | Michigan State University, Au Train-Whitefish Channel | https://project.geo.msu.edu/geogmich/Autrain-whitefish.html |
| Boyd | Dr. Richard Boyd, one of the divers, "Salvaging the Alvin Clark", *The Anchor*, Wisconsin Maritime Museum, Fall 2018 | https://www.wisconsinmaritime.org/wp-content/uploads/2019/05/AnchorFall2018R4WEB.pdf |
| Rhude | Andreas Jordahl Rhude, who stood in the crowd, "The Mystery Ship" | https://lolcbc.org/boating-history/porthole/alvinclark/ |
| WHS | Wisconsin Shipwrecks (Wisconsin Historical Society and Wisconsin Sea Grant) | https://wisconsinshipwrecks.org/Vessel/Details/787 (*Alvin Clark*), /237 (*Newman*), /185 (*Hackley*), /211 (*Forest*), /300 (*Gilmore*), /2 (*Nichols*), /252 (*Griffon*), /314 (*Jennibel*), /629 (*W. L. Brown*); https://wisconsinshipwrecks.org/learn/DeathsDoor ; https://wisconsinshipwrecks.org/learn/ShipwrecksEverywhere |
| Report | Wisconsin Historical Society, field report 2023 and 2024, pages 14 and 15 | https://wisconsinshipwrecks.org/Files/2023-2024_Field_Report.pdf |
| Report 2025 | The same society's field report 2024 and 2025: the *Jennibel*, pages 25 to 45, citing the Door County Advocate of 1881 to 1885 and 1964, and Dr. Boyd | https://wisconsinshipwrecks.org/Files/2024-2025-Field-Report.pdf |
| Register | *Jennibel* on the National Register: press release of 26 August 2026, register page NR2847 | https://www.wisconsinhistory.org/about/media-room/jennibel-schooner-shipwreck-listed-in-the-national-register-of-historic-places/ , https://www.wisconsinhistory.org/record/national-register/NR2847/in-lake-michigan-near-the-town-of-gibraltar |
| WMHS | Wisconsin Marine Historical Society | https://wmhs.org/?p=4007 , https://wmhs.org/?p=2338 |
| AP / Tribune | Associated Press, 19 June 1985; *Chicago Tribune*, 31 December 1864 | https://chicagology.com/harbor/alvinclark/ |
| Brochure | The museum's own brochures, 1969/1978, University of Wisconsin | https://digital.library.wisc.edu/1711.dl/UHVAY7QAGBEKX8G , https://digital.library.wisc.edu/1711.dl/FZB75R4UYKRRF8D |
| LHF | Lighthouse Friends: Green Island; Pilot Island | https://www.lighthousefriends.com/light.asp?ID=632 , ?ID=640 |
| NPR | NPR on Wisconsin Public Radio, 18 December 2023 | https://www.wpr.org/news/father-and-daughter-went-fishing-what-they-found-was-152-year-old-shipwreck |
| Press-Gazette | Green Bay Press-Gazette on the Peshtigo Fire, reprinted by the National Weather Service | https://www.weather.gov/grb/peshtigofire |
| 1903 | *New York Times*, 5 October 1903, and the Steamboat Inspection Service's report for 1904, page 76 | https://www.usdeadlyevents.com/1903-oct-3-steamer-erie-l-hackley-sinks-lake-mi-storm-green-bay-green-isl-wi-11/ |
| Boyer | Notes from Dwight Boyer, *Ships and Men of the Great Lakes* | https://www.migenweb.org/downwardbound/files/hackley.html |
| BGSU | Bowling Green State University, ship data | https://greatlakes.bgsu.edu/item/436960 |
| Parkman | Francis Parkman, *The Discovery of the Great West*, 1870 | https://www.gutenberg.org/cache/epub/9997/pg9997.txt |
| WPR | Wisconsin Public Radio, 2 September 2020 and 19 May 2023 | https://www.wpr.org/animals/1b-cleanup-lower-fox-river-complete , https://www.wpr.org/shows/new-book-revisits-state-federal-fight-remove-pcbs-lower-fox-river-and-bay-green-bay |
| DNR | Wisconsin Department of Natural Resources, 2020 and 9 January 2023 | https://dnr.wisconsin.gov/newsroom/release/37611 , /65636 |
| Law | Abandoned Shipwreck Act Guidelines, National Park Service | https://www.nps.gov/articles/abandoned-shipwreck-act-guidelines.htm |
| Atlas | Our own Atlas, page of the *Griffon* | `product/atlas/guide.json` |

## Chapter by chapter

| Claim | Sources |
|---|---|
| **1 The net.** Fall of 1967 (late October in Boyd, November in the others), trawler *Dellie W.*, net caught off Chambers Island; the man from Egg Harbor had a bar and took divers to wrecks | Boyd 5; Brochure; WHS; Rhude |
| He followed the line to 100 feet, the net was round the front of the ship; black below 50 feet, sight 3 to 4 feet, lamps | Boyd 5; Brochure ("forward mast, bowsprit and catheads") |
| Upright, in one piece, both masts up, loading marks still showing; dives with more people on 6 November | Boyd 5; Rhude; WMHS |
| The chart gave only a depth (105 feet) | Rhude |
| In the middle of the bay, flat mud today | Boyd 4 ("mid-Green Bay", map: just west of Chambers Island); NOAA grid: 104 to 112 feet there |
| **2 Taking out the water.** More than 600,000 soundings, Corps of Engineers and NOAA | NOAA |
| She stood about 70 feet tall: depth 105 to 115 feet, masts to 40 feet below the surface; 58% of the bay is shallower than 65 feet, 63% than 70 | Boyd, Rhude, Brochure; NOAA grid |
| Lines 200 to 600 metres apart near shore, about 2,000 in the open lake | NOAA |
| 73 miles from Death's Door to the river mouth in a straight line, about 77 by the way we walk; a day and a night at three miles an hour, with the times of day in facts.md | NOAA grid; our sum |
| Most of the ships in the film were lost in October: 8, 3, 28, 17, 28 and 21 October; not the *Griffon* and the *Jennibel* (September) and the *Alvin Clark* (June) | WHS |
| **3 One gun.** 18 September 1679, one shot, furs for the creditors, built that year by the Niagara River; La Salle with fourteen men in four canoes a day later; the storm that night, shouting in the dark | Parkman; WHS /252; Hennepin quoted at washingtonisland.com |
| Claims in Lake Michigan and Lake Huron, none with enough evidence | WHS /252 |
| **4 A river on the floor.** Channel from Little Bay de Noc across the floor of Green Bay and round Washington Island to a delta; on charts since the 1920s; low lake shown from bottom mud (Hough 1955), dry floor with shallow lakes and channels; outlet of Lake Superior; ice in the St. Marys River; "possibly catastrophic at times" | NOAA; MSU |
| A mile wide; west bank below Escanaba 80 to 90 feet high (eight stories); 35 miles | NOAA grid (`video20_geo.py`) |
| 10,000 to 5,000 years ago; M-28 and its sign | MSU |
| The low lake drained by the channel under the Mackinac Bridge | NOAA ("The Mackinac Channel ... which drained Lake Chippewa") |
| **5 Death's Door.** About 80 feet deep; current with the wind; "certain destruction awaits the craft going ashore" (1906) | NOAA grid (79 feet); WHS Death's Door, word for word |
| A French name with "mort" in 1728; the legend and its oldest versions | WHS Death's Door |
| **6 Three ships on one rock.** *Forest* 28 October 1891, five people safe at the lighthouse; *Gilmore* 17 October 1892; *Nichols* 28 October 1892, snow, both anchors | WHS /211, /300, /2, ShipwrecksEverywhere; LHF |
| Knudsen on the ledge, "A single misstep would have carried us into deep water", father and cook carried | The captain of the *Nichols*, in LHF, word for word. Another account (WHS ShipwrecksEverywhere) has the crew leap onto the wreck of the *Forest* |
| Sixteen people, about a week; provisions; silver and gold medals | WHS /300; LHF |
| About 24 sailing ships 1837 to 1914; no sailor's life in the nineteenth century, thanks to local people, ships, lighthouse and lifesaving crews | WHS Death's Door |
| **7 A net between two masts.** The *Jennibel*, 95 feet, upright and leaning 11 to 20 degrees, cordwood stacked in the hold | Report 2025, pages 35 to 41; WHS /314; Register |
| 17 September 1881, morning, Death's Door, squall; crew on the upturned hull; tug from Plum Island; towed upside down; righted herself as she sank | Report 2025, page 32; WHS /314; Register |
| November 1959, net cut loose; the diver from Chicago, sonar of the Second World War, almost two years; both masts standing, the net "stretched across the two masts creating an overhead canopy"; Door County, the tavern in Egg Harbor; salvage rights | Report 2025, pages 33 and 34 |
| August 1964, former partner and a second man, at night, cables round bow and stern, a salvage company's crane, mud and wood, the after cable tore the stern; court: guilty, no value could be named, costs but no damages | Report 2025, pages 34 and 35 (Door County Advocate 1964; Boyd) |
| **8 The Egg Harbor Express.** 79 feet; upright in 110 feet; boiler, engine, red bricks | BGSU; WHS /185 |
| "Egg Harbor Express" | Boyer |
| 3 October 1903, about 5:45 p.m., 19 aboard, Menominee to Egg Harbor, squall within the hour | WHS; Boyer; 1903 (federal report: "about one hour out") |
| The purser's account and his words; the captain stayed in the pilot house; all night in the cold; the *Sheboygan* about 7 a.m. | 1903, word for word |
| Eight alive of nineteen; three women lost, all the rescued were men | WHS; 1903 (federal report: eleven lost; newspaper: "three of whom were women", "all men"); Boyer's list |
| Found late 1979 by a sonar left running; fall of 1981 cables; for the museum; rudder and 38 feet of rail | WHS /185 |
| **9 The Green Bay octopus.** 23 August 2023; he thought of the *Hackley*; five (NPR) or six (Report); the octopus; "best matches", "likely"; sand; surveyed May 2024; award April 2024; treasure | WHS /237; Report; NPR |
| **10 The night of the smoke.** 8 October 1871, 9 p.m., lumber, blind (two masts or three: no number in the film); light by day; crew about a week in the lighthouse | WHS /237; Report; LHF |
| Peshtigo gone in an hour, 1,200+ dead, 800 of them in Peshtigo, deadliest wildfire, little notice because of Chicago | Press-Gazette; NPR |
| 13 miles from Green Island to Peshtigo | Map; our sum (12.7) |
| Red line, embers, the oldest children, Mary and the light; Frank born on the island, later keeper there | LHF (one source) |
| **11 The long night to the city.** The steamer with two standing masts: *W. L. Brown*, 21 October 1886, iron, crew in the lifeboat, explosion, engine in another boat; "the two masts remain intact and upright" (undated, so the film names the list) | WHS /629 |
| Carbonless copy paper; nearly 700,000 pounds, mid-1950s to 1971; from 2004, 17 years; more than $1 billion, paid by the companies responsible; about 90% less in the river's water and mud than in 2006 | WPR; DNR |
| **12 Five in the afternoon.** Bowl of 1860; sailor's bag with a laundry stencil; name, ship, newspaper | Boyd 5 and 8; Rhude (Michael Cray) |
| 1846, near Detroit, named after the owner's son | Boyd 4; WHS; WMHS; BGSU |
| Wednesday 29 June 1864, about 5 p.m., for Oconto, empty, under full sail; "such as we seldom get in this quarter", trees, water; captain, mate and one more; the other two picked up by a brig (the newspaper's words are only in the source, not in the film) | WHS (Green Bay Advocate, 7 July 1864); Rhude; Brochure; Boyd; BGSU (3 lost) |
| Talk of raising her | WHS (an attempt that failed), Boyd 5 (plans that came to nothing) |
| "subsequently raised and repaired at Chicago" | Tribune, word for word |
| **13 Nineteen fathoms.** The name; Cronkite and Kuralt | Boyd 6 and 8 |
| Mud, landing craft, 8-inch pipe, one diver at a time, 15 to 20 minutes, 40 degrees, about 3,300 dives, no serious accident, volunteers | Boyd 4 to 7; Rhude; WHS |
| Compass, binoculars; writing desk, clay pipes, three pennies; the cheese, Kraft, "awful" | Boyd 7 and 8; Rhude |
| The letter of 26 February 1969 | Rhude, word for word. Ice until April: Brochure |
| The vote in the first winter, engineers and salvage experts against it, advice from everywhere, up to "absolute suggestions that the entire crew was feeble minded" | Brochure, read from the scan; the film says it in its own words |
| **14 The week of the Moon.** One cable and a crane: the *Jennibel* in 1964; hand winches on purpose | Report 2025; Brochure |
| Masts out, six cables, water jet; 100 turns = 5 inches; 17 hours; towed to Marinette | Boyd 8 and 9; Brochure; Rhude (six cables; 4 a.m. to 9 p.m.) |
| Moon landing 20 July 1969; lift 20 July (Boyd) or 23 July (Rhude) | NASA; the film says "in the same week" |
| 29 July, 10:24, four cranes, bowsprit, cheers and horns; thousands (4,000, 15,000 or 20,000); pumped out; two hours later afloat by herself | Rhude; Boyd 9; Brochure; WMHS; BGSU |
| **15 What the air did.** Drying tent; open June 1970, Menominee, below the interstate bridge | Boyd 10; Rhude; WHS |
| The boy and the pirate ship, more than 100 wrecks | WMHS |
| Visitors thinned out; *Vasa* with national support; no grants; offered to the town and to other ports; "we can't get a dime to preserve this ship" (1976) | Boyd 9 and 10; Rhude, word for word |
| Oldest documented vessel afloat | WHS; AP |
| Michigan's tax tribunal 1984: cut the taxes, no full exemption, worthless | AP; BGSU (hearings in May 1984) |
| June 1985: fire, arrest that night, charged with arson, the quotation, said he had lit it, the lawyer's doubt | AP, word for word; fire also WMHS |
| Sold 1987 to local investors; gravel; rot in 25 years; bulldozer and landfill 1994; parking lot | WHS; Rhude; Boyd 10; WMHS |
| **16 Putting the water back.** Law of 1988, wrecks to the states; Wisconsin leaves them in place | Law; Boyd 11 (note of the State Archaeologist) |
| *Jennibel* on the National Register, 10 August 2026; nothing may be taken | Register |
| Three lifts since the 1960s: *Jennibel* 1964 broke, *Alvin Clark* 1969 came up, *Hackley* 1981 stayed | Report 2025; Boyd; WHS /185 |
| 145 years: 1881 to 2026; the firewood is still stacked in her hold | Report 2025, page 43 |


## The two readers, 28 December 2026

- **Viewer** (only the text): 8 out of 10 for version 1, 8.5 for version 5 ("record it: yes"), **9 for version 8 with the *Jennibel*** ("Better. The diver now has a past"); the last swaps are in version 9. Worked in: no "like" line after "She floated", a shorter river, the smoke in a chapter of its own (not under "octopus"), no initials, a clearer sentence about the three women, a shorter Atlas moment, why the diver has no name.
- **Fact checker** (66 paragraphs against all documents): 25 points, all looked up again and worked in, among them: the canoes left a day after the *Griffon*; the vote came before the letter; 17 hours instead of 20; the "most devastating" fire is a newspaper's sentence, not the Weather Service's; 90% less in the river, not in the bay; the lumps are not metal but its oxides; the walk has to start at half past nine.

- **Second fact checker**, for the new parts (the *Jennibel*, the shorter Hackley, the night, the end): 12 points, all worked in, among them: two men came that night, and more than one cable; the sonar only "registered a target" in the vicinity of the *Hackley*; the *Jennibel* was on her way out of the bay; the cleaned-up chemicals are partly still there under caps, so the film doesn't say that they are gone; the walk goes west and a little south.

## What only one source says, and how the film says it

The Drews' night (Lighthouse Friends); the purser's account (his own words to the newspapers); the letter about the wood (printed by Rhude); the vote (the museum's brochure); the boy and the pirate ship (WMHS, his own story); Knudsen on the ledge (the captain's own words). The film names the person or the paper in each case, except for the Drews, whose source is on screen.
