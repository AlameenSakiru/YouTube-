"""Version 4 of the descriptions (25 December 2026): version 3 after a second reviewer's fact check, every serious point
checked again in the original document (see sources-check.md in this folder). Chapters come from the live descriptions;
only names that said more than we know are changed. Usage: python3 -I make_texts.py LIVE.json"""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(H + '/../../..')
LIVE = {int(k): v['desc'] for k, v in json.load(open(sys.argv[1], encoding='utf8')).items()}
A = 'https://greatlakesfiles.gumroad.com/l/shipwreck-atlas'
CG = 'U.S. Coast Guard, Marine Board of Investigation report on the Edmund Fitzgerald, 1977: https://archive.org/details/DTIC_ADA049806'
NT = 'National Transportation Safety Board, letter of 1978 with its findings (report NTSB-MAR-78-3): https://www.ntsb.gov/safety/safety-recs/recletters/M78_31_32.pdf'
MI = 'https://www.michigan.gov/egle/about/organization/water-resources/submerged-lands/shipwrecks/michigan-underwater-preserves-sites'
PRES = 'Straits of Mackinac Shipwreck Preserve, the Cedarville: https://www.straitspreserve.com/shipwrecks/cedarville/'
MARAD = 'U.S. Maritime Administration, the rescue ship Weissenburg and the wreck: https://www.maritime.dot.gov/history/gallant-ship-award/mv-weissenburg'


def chapters(n, new={}, text=None):
    out = []
    for l in (text or LIVE[n]).split('\n'):
        m = re.match(r'0?(\d{1,2}:\d\d) (.+)', l)
        if m: out.append(f'{m[1]} {new.get(m[1], m[2])}')
    assert out[0].startswith('0:00') and set(new) <= {o.split(' ')[0] for o in out}, (n, out[:1], new); return '\n'.join(out)


def sheet(n): return re.search(r'(?ms)^## Description.*?```\n(.*?)\n```', open(f'{R}/video-{n:02d}/upload.md', encoding='utf8').read())[1]


T = {}
T[1] = f"""On the morning of June 26, 1954, the sun was out over Chicago and the wind was calm. Then the water at Montrose Harbor rose more than ten feet in a few minutes, and a wave swept people off a breakwater. There was no storm overhead and no earthquake.

This is the true story of that wave: the people at North Avenue Beach and Montrose Harbor, why it was called a seiche, what really caused it (a meteotsunami, a wave set off by the weather), and why it came about two hours after the storm had gone by. A study from 2016 found an average of 106 waves of this kind a year on the Great Lakes, a foot high or more, with the most on Lake Michigan. Some of them set off rip currents that can pull at swimmers for hours.

Where the sources disagree: the National Weather Service in Chicago counts eight dead, and so does the film. A NOAA report and the International Joint Commission count seven.

The 1954 and 1929 scenes in this video are AI illustrations, not photographs from the day.

{chapters(1, text=sheet(1))}

Fifty shipwrecks of these lakes on one map, with a guidebook: {A}

Sources:
National Weather Service Chicago, top weather events of the 20th century: https://www.weather.gov/lot/top20events_1900to1999
NOAA Technical Report 79 (2014), with the waves of June and July 1954: https://tidesandcurrents.noaa.gov/publications/NOS_COOPS_079.pdf
International Joint Commission, wave warnings on the Great Lakes: https://ijc.org/en/wave-warnings-alerts-meteotsunamis-great-lakes
The Lake Michigan meteotsunamis of 1954 revisited (Natural Hazards, 2014): https://link.springer.com/article/10.1007/s11069-014-1193-5
Meteotsunamis in the Laurentian Great Lakes (Scientific Reports, 2016): https://www.nature.com/articles/srep37832
University of Wisconsin-Madison, meteotsunamis can cause rip currents: https://engineering.wisc.edu/news/scientists-discover-meteotsunamis-can-cause-rip-currents/
NOAA Great Lakes Environmental Research Laboratory, a new buoy that detects meteotsunamis (2024): https://www.glerl.noaa.gov/blog/2024/08/30/new-buoy-is-detecting-meteotsunamis-in-the-great-lakes
Midwestern Regional Climate Center, Great Lakes weather: https://mrcc.purdue.edu/living_wx/greatLakes
Chicago Tribune (2019), "Freak wave" in 1954 was actually a meteotsunami: https://www.pressreader.com/usa/chicago-tribune-sunday/20190428/281522227503830
Digital Research Library of Illinois History Journal, the seiche of 1954: https://drloihjournal.blogspot.com/2017/07/the-lake-michigan-seiche-of-1954-in.html
Chicago History Today, the big wave: https://chicagohistorytoday.wordpress.com/2026/06/26/the-big-wave-6-26-1954/
Vintage Chicago Postcards, tsunami-like waves on Lake Michigan: https://www.vintagechicagopostcards.com/2020/10/killer-tsunami-like-waves-on-lake.html

#LakeMichigan #Meteotsunami #ChicagoHistory #GreatLakes"""

T[2] = f"""Just before midnight on October 18, 1844, the wind over Lake Erie swung around to the southwest, and the lake came into Buffalo. In less than half an hour, a newspaper reported, the lower part of the city was under two to eight feet of water. New York Sea Grant puts the dead at 78.

This documentary follows that night through the reports of the time: the days of northeast wind that had driven the water up the lake, two families adrift on the two halves of a broken roof, and the steamboat Julia Palmer, which ran out of wood and burned her furniture as fuel. Then it explains what a seiche is, and why Lake Erie still does this. In November 2020 a gale lowered the water at Toledo and raised it at Buffalo. In December 2025 the National Weather Service recorded another seiche, almost eight feet, with very little damage.

All the images in this video are AI illustrations, not photographs.

{chapters(2, text=sheet(2))}

The shipwrecks of Lake Erie and the other four lakes are in our Shipwreck Atlas: {A}

Sources:
Buffalo History Gazette, the newspaper reports of October 1844: https://www.buffalohistorygazette.net/2010/09/the-lake-erie-seiche-disaster-of-1844.html
New York Sea Grant, Lake Erie seiches: https://www.seagrant.sunysb.edu/articles/r/23409
Buffalo Architecture and History, a chronology of the city: https://buffaloah.com/h/1865.html
WIVB (2026), "Sunday marks 182 years since Buffalo's worst natural disaster": https://www.wivb.com/news/local-news/sunday-marks-182-years-since-buffalos-worst-natural-disaster/
NOAA National Ocean Service, what is a seiche: https://oceanservice.noaa.gov/facts/seiche.html
National Weather Service Cleveland, the gale of November 15, 2020: https://www.weather.gov/cle/event_HighWind_Severe_20201115
National Weather Service Cleveland, Lake Erie high water: https://www.weather.gov/cle/event_20190511_Lake_HighWater
National Weather Service Buffalo, winter 2025-26, with the seiche of December 29: https://www.weather.gov/media/buf/2025_2026_WinterSummary.pdf
Midwestern Regional Climate Center and partners, winter 2026 on the Great Lakes: https://mrcc.purdue.edu/files/ClimateSummary/Quarterly/2026/GL_Winter2026_FINAL.pdf

#LakeErie #BuffaloHistory #Seiche #GreatLakes"""

T[3] = f"""Superior Shoal is a mountain of ancient lava in the middle of Lake Superior. Canada's sailing directions put its highest point about 21 feet below the surface. When the Edmund Fitzgerald left port for the last time, she sat more than 27 feet deep.

This documentary follows the ships linked to that mountain: the SS Bannockburn, which disappeared in November 1902; the French minesweepers Inkerman and Cerisoles, lost in November 1918; and the Edmund Fitzgerald, lost on November 10, 1975. One theory places her on Superior Shoal that day. The film tells it, looks at the evidence against it, and goes through the other answers: the hatch covers, the great waves sailors call the three sisters, and Six Fathom Shoal near Caribou Island. Nobody has shown that the shoal sank any of these ships.

Where the sources disagree: Parks Canada puts the top of the shoal at about 7 meters, or 23 feet. The number of men lost on the two French ships is given as 76, 78 or 79; the film says 78. On the Fitzgerald, the Coast Guard thought that water came in through hatches that didn't seal, and the NTSB that one or more hatch covers gave way. We have not been able to read the shoal theory in its author's own words, so the film tells it second-hand.

All the images in this video are AI illustrations, not photographs. Maps and diagrams are approximate.

{chapters(3, {'2:43': 'The missing Bannockburn', '8:33': 'The proposed route'})}

Corrections:
0:43 She sat deeper than we say. When she left port she drew 27 feet 2 inches at the bow and 27 feet 6 inches at the stern (U.S. Coast Guard).
5:44 Something was found: Lake Superior Magazine reports a small boat marked Cerisoles on the beach east of Grand Marais, Michigan.
8:57 Again, more than 27 feet, not 25.

MORE ON THE FITZGERALD
What the Coast Guard Found 10 Days Before She Sank: https://youtu.be/7KDIVwO4eqg
The Last Ship to Talk to Her Is in Dry Dock: https://youtu.be/FBBcBHwg0to
She is No. 1 in our Shipwreck Atlas, a map and guidebook of 50 wrecks: {A}

Sources:
Canadian Hydrographic Service, sailing directions CEN 300, Superior Shoal at 6.4 m (21 ft): https://waves-vagues.dfo-mpo.gc.ca/library-bibliotheque/chs-shc-CEN300-eng-202112-41055275.pdf
Parks Canada, Superior Shoal: https://parks.canada.ca/amnc-nmca/on/super/info/bulletin/82
{CG}
{NT}
Lake Superior Magazine, the Inkerman and Cerisoles: https://www.lakesuperior.com/the-lake/maritime/405-ils-sont-disparu/
Michigan Technological University, two French minesweepers: https://ss.sites.mtu.edu/mhugl/2019/10/29/two-french-minesweepers-in-lake-superior/
Canadian Disaster Database, the minesweepers: https://cdd.publicsafety.gc.ca/dtpg-eng.aspx?cultureCode=en-Ca&eventId=1463
MPR News (2018), the ships still missing, among them the Bannockburn: https://www.mprnews.org/story/2018/07/08/search-continues-for-undiscovered-great-lakes-shipwrecks-lake-superior
Ontario Heritage Act, on diving to protected wrecks: https://www.ontario.ca/laws/statute/90o18

#EdmundFitzgerald #LakeSuperior #Shipwreck #GreatLakes"""

T[4] = f"""We drain the Straits of Mackinac a few feet at a time, in pictures, and watch what appears around the Mackinac Bridge: the Rock Maze off Mackinac Island, the wreck of the SS Cedarville (1965), the Line 5 oil pipelines on the lake bed, the piers of the bridge itself and a group of lost ships. At the bottom lies the valley of an ancient river. On its way east, says the island's tourism bureau, that river fell about 100 feet over a cliff now called Mackinac Falls.

Nobody can really drain the Straits, of course. Lake-bed maps, sonar and divers have shown what's down there. The Mackinac Bridge Authority gives 210 feet below the water for the deepest piers and 295 feet for the deepest water at midspan. The other depths in the chapter list are levels of our imaginary drain. The images in this video are AI illustrations, not photographs. Maps and diagrams are approximate and not to scale.

{chapters(4, {'1:41': 'The Cedarville'})}

Corrections:
3:07 We say that the Cedarville lies in two pieces. The preserve that looks after the wreck calls her intact, with a crack in the middle; the U.S. Maritime Administration says nearly split in half. She lies on her starboard side, mostly upside down.
5:35 The same here. Thank you to the divers who told us.

Sources:
Mackinac Bridge Authority, facts and figures: https://www.mackinacbridge.org/facts-figures/
Mackinac Bridge Authority, in memory of the five men who died building it: https://www.mackinacbridge.org/in-memory-of/
Mackinac Bridge, final geological report, on the drowned river valley: https://www.michigan.gov/documents/deq/Final_Geological_Report_306059_7.pdf
Mackinac Island Tourism Bureau, Mackinac Falls: https://www.mackinacisland.org/blog/post/have-you-heard-of-mackinac-falls/
State of Michigan, Line 5: https://www.michigan.gov/egle/about/featured/line5/overview
The pipelines' permit of 1953, buried down to about 65 feet: https://www.michigan.gov/documents/line5/Lakehead_Pipe_Line_Company_Easement_through_the_Straits_of_Mackinac_OCR_April_23_1953_695447_7.pdf
National Transportation Safety Board, the anchor strike of April 1, 2018: https://www.ntsb.gov/investigations/AccidentReports/Reports/MAB1912.pdf
{PRES}
{MARAD}
Federal court decision on the collision: Petition of Den Norske Amerikalinje A/S, 276 F. Supp. 163 (N.D. Ohio 1967)
State of Michigan, underwater preserves, with the Rock Maze: {MI}
NOAA, currents in the Straits: https://www.glerl.noaa.gov/res/straits/

The Cedarville's own story: https://youtu.be/6ok4PligU7U
Which way the water flows under the bridge: https://youtu.be/DYspEW3eJsk
50 wrecks on one map, with a page for the Cedarville: {A}

#MackinacBridge #GreatLakes #Shipwreck #Michigan"""

T[5] = f"""Of the 550 known major shipwrecks in Lake Superior, at least 200 lie near Whitefish Point, says the shipwreck museum that stands there. One of them is the Edmund Fitzgerald, lost on November 10, 1975.

This film looks at the others near her, from shallow water to deep: the Saturn, lost in the gale of 1872; the Myron, whose captain drifted for 20 hours or more on the roof of his pilothouse in 1919; the Vienna and the John B. Cowle, both sunk in collisions; the Comet, lost in 1875; and the Superior City, lost in 1920. It ends 530 feet down with the Fitzgerald, and with the question the investigators asked: how did the water get in?

Where the sources disagree: the film says at least 240 ships were lost near Whitefish Point. We found no good source for that number, so take the museum's. A report of 1919 has the Myron's captain adrift for 20 hours; the public library in Sault Ste. Marie, Ontario, says 20 to almost 40. Newspapers of 1875 give the Comet 10 or 70 tons of silver ore; the film says 70.

Nobody can really drain Lake Superior, of course. Divers, sonar and shipwreck records have shown what's down there. The depths in the chapter list are levels of our imaginary drain, not the exact depth of each wreck. The images in this video are AI illustrations, not photographs. Maps and diagrams are approximate and not to scale. Some of these wrecks are graves; nothing in this video shows human remains.

{chapters(5, {'6:59': '200 feet: the Comet', '14:22': 'What sank the Fitzgerald?'})}

Correction:
6:01 The Vienna was built in 1873. She sank in September 1892.

Sources:
Great Lakes Shipwreck Historical Society, Whitefish Point: https://shipwreckmuseum.com/visit/whitefish-point-light/
Great Lakes Shipwreck Historical Society, the storm of 1872 (the Saturn): https://shipwreckmuseum.com/great-storm-of-1872/
Sault Ste. Marie Public Library in SooToday, the Myron: https://www.sootoday.com/columns/remember-this/remember-this-the-sinking-of-the-ss-myron-part-2-9598549
Lake Superior Magazine, wrecks found by the museum, among them the Vienna: https://www.lakesuperior.com/the-lake/2016-achievement-award-winner-great-lakes-shipwreck-historical-society/
U.S. Supreme Court, The Manitoba, 122 U.S. 97 (1887), on the loss of the Comet: https://tile.loc.gov/storage-services/service/ll/usrep/usrep122/usrep122097/usrep122097.pdf
Canadian Disaster Database, the Superior City: https://cdd.publicsafety.gc.ca/dtpg-eng.aspx?cultureCode=en-Ca&eventId=1465
State of Michigan, Whitefish Point Underwater Preserve: {MI}
{CG}
{NT}

The Fitzgerald's own file, opened: https://youtu.be/7KDIVwO4eqg
The mountain hidden under Lake Superior: https://youtu.be/aWo0gVdwdH8
Our Shipwreck Atlas has a page for her and 49 other wrecks: {A}

#EdmundFitzgerald #LakeSuperior #Shipwreck #GreatLakes"""

T[6] = f"""On Sunday, November 9, 1913, the freighter Henry B. Smith left Marquette, Michigan, with 25 men on board, sailed into a storm on Lake Superior and disappeared. In May 2013 a team of shipwreck hunters found her, about 30 miles north of the town and more than 500 feet down.

For almost a century there was only wreckage on the beaches, and a note in a bottle that had her breaking in two 12 miles east of Marquette. The note was wrong about the place, and probably a fake. This film follows the clues, the search and what the camera saw on the wreck, and asks what sank her: the hatches, the storm, or the decision to sail. The National Weather Service calls that storm "likely the worst natural disaster to hit the Great Lakes."

Where the sources disagree: the film has her leaving at about five in the afternoon, when the last of the ore was loaded. The National Weather Service has her leaving at about four and sinking at about six that evening.

The pictures in this video are AI illustrations, not photographs or footage of the wreck. The sonar screens, maps and diagrams are illustrations, approximate and not to scale. The wreck is a grave; nothing in this video shows human remains.

{chapters(6, {'10:45': 'The hatches, the storm or the decision', '12:18': 'What do you think sank her?'})}

Sources:
National Weather Service, the "White Hurricane" of November 1913: https://www.weather.gov/media/greatlakes/1913Retrospective.pdf
MPR News (July 2013), the wreck is identified: https://www.mprnews.org/story/2013/07/01/100-year-old-wreck-of-henry-b-smith-found
Lake Superior Magazine, how the wreck was found: https://www.lakesuperior.com/the-lake/maritime/underwater-detectives-henry-b-smith-an-excerpt-from-the-last-laker/
UPI (June 2013), with the story of the note in the bottle: https://www.upi.com/Science_News/2013/06/11/Lake-Superior-shipwreck-believed-to-be-Henry-B-Smith/4331370950857/

The Smith is No. 2 in our Shipwreck Atlas: {A}

#LakeSuperior #Shipwreck #GreatLakes"""

T[7] = f"""Two ships were coming toward each other in thick fog near the Mackinac Bridge on the morning of May 7, 1965: the limestone freighter Cedarville and the Norwegian ship Topdalsfjord. They never agreed on how to pass. About 40 minutes after the collision the Cedarville was on the bottom, and 10 of her 35 men were dead.

The Coast Guard's inquiry found fault with her captain, including her speed in the fog. In 1967 a federal judge ordered her owner, U.S. Steel, to pay punitive damages as well. In 1969 an appeals court reversed that order; compensation for the men and their families was a separate matter. This film goes through the evidence, the rescue by the German freighter Weissenburg and what the wreck looks like today, and leaves the verdict to you.

In our Mackinac Bridge video we said the Cedarville lies in two halves. The preserve that looks after the wreck calls her intact, with a crack in the middle, and this film follows the preserve. The U.S. Maritime Administration says nearly split in half. Thank you to the divers who wrote to us.

The pictures in this video are AI illustrations, not photographs or footage of the real ships or the wreck. The maps and diagrams are illustrations; positions marked approximate are approximate. The wreck is protected, and nothing in this video shows any of the men who died.

{chapters(7, {'8:41': 'Captain, company or fog', '10:47': 'The bell in Rogers City'})}

Sources:
{PRES}
{MARAD}
Wisconsin Marine Historical Society, the day the Cedarville rolled over: https://wmhs.org/on-this-day-the-cedarville-rolled-over/
Presque Isle County Advance (2005), "Cedarville collides with freighter and sinks in the Straits": https://piadvance.com/2005/05/may-7-1965-cedarville-collides-with-freighter-and-sinks-in-the-straits/
Petition of Den Norske Amerikalinje A/S, 276 F. Supp. 163 (N.D. Ohio 1967): https://law.justia.com/cases/federal/district-courts/FSupp/276/163/1461226/
United States Steel Corp. v. Fuhrman, 407 F.2d 1143 (6th Cir. 1969)
L. Stephen Cox, The Cedarville Conspiracy: Indicting U.S. Steel (University of Michigan Press, 2005)

Two ships from Rogers City, the Cedarville and the Carl D. Bradley, have their own pages in our Shipwreck Atlas: {A}

#MackinacBridge #Shipwreck #GreatLakes"""


def swap(t, pairs):
    for a, b in pairs: assert t.count(a) == 1, (t.count(a), a[:70]); t = t.replace(a, b)
    return t


T[8] = swap(LIVE[8].strip(), [
    ('2,000 feet under Lake Erie, miners at Fairport Harbor, Ohio found the one thing a salt mine can never have: water. The mine was shut on October 22, 2026, and 77 people lost their jobs. So we go down there,',
     'On October 22, 2026, Morton Salt found water coming into its mine at Fairport Harbor, Ohio, 2,000 feet under Lake Erie, and water dissolves salt. The company closed the mine, and 77 people lost their jobs. So we go down there,'),
    ('Morton Salt statement on the Fairport Harbor mine, via Ideastream Public Media (Oct 2026)\nWKYC, FOX 8, News 5 Cleveland, Cleveland 19, Spectrum News, Axios Cleveland (Oct to Dec 2026)',
     'Ideastream Public Media (26 Oct 2026), with Morton Salt\'s statement: https://www.ideastream.org/environment-energy/2026-10-26/morton-salt-ceases-operations-at-fairport-harbor-mine-citing-significant-water-inflow\nIdeastream Public Media (6 Nov 2026), a geologist on the risks: https://www.ideastream.org/environment-energy/2026-11-06/could-water-intrusion-destabilize-fairport-harbors-salt-mine-geologist-explains-the-risks\nCleveland 19 (26 Oct 2026): https://www.cleveland19.com/2026/10/26/morton-salt-shuts-down-lake-county-salt-mine/\nWKYC (Oct 2026): https://www.wkyc.com/article/news/local/lake-county/morton-salt-fairport-lake-county-mine-water-intrusion-shutdown-underground-harbor/95-bc1161c9-cc4d-4883-a309-197eb6e496ac'),
    ('Whiskey Island mine; Salina Group; Retsof, New York (Wikipedia)',
     'The Associated Press (March 2026), "Beneath Lake Erie, a vast salt mine works overtime to meet winter road demands", on the Cleveland mine\nIdeastream Public Media, "Lake Erie\'s salt mines": https://www.ideastream.org/programs/newsdepth/buckeye-beat-lake-erie-s-salt-mines'),
    ('\n\nSources:\n', '\n\nThe lake above the mine has its own shipwrecks. They are in our Shipwreck Atlas, a map and guidebook: ' + A + '\n\nSources:\n')])
T[9] = swap(LIVE[9].strip(), [
    ('What it found at the very bottom was not what anyone expected.',
     "At 390 metres, nearly 1,300 feet, its lights caught a glint of metal in the silt, Canadian Geographic reports. It wasn't the capsule."),
    ('Canadian Geographic, "Exploring \'Superior Maximus,\' the deepest point in the Great Lakes" (June 2026)',
     'Canadian Geographic, "Exploring \'Superior Maximus,\' the deepest point in the Great Lakes" (June 2026): https://canadiangeographic.ca/articles/superior-maximus/'),
    ('for the first time in 40 years" (June 2026, updated July 2026)',
     'for the first time in 40 years" (June 2026, updated July 2026): https://www.wpr.org/news/researchers-explore-the-deepest-part-of-lake-superior'),
    ('Wikipedia: J. Val Klump; Lake Superior; Midcontinent Rift System; Kiyi; Deepwater sculpin; Mysis diluviana',
     'National Park Service, Lake Superior geology, on the rift: https://www.nps.gov/articles/000/lake-superior-geology.htm\nU.S. Geological Survey, the kiyi and its deep-water eyes: https://www.usgs.gov/news/yule-contributes-study-coregonus-kiyi-deep-water-vision-evolution'),
    ('\n\nSources:\n', '\n\nLake Superior\'s shipwrecks are in our Shipwreck Atlas, a map and guidebook of 50 wrecks: ' + A + '\n\nSources:\n')])
T[10] = swap(LIVE[10].strip(), [
    ('are simplified drawings, and the wreck positions on the maps are approximate, because NOAA does not publish them.', 'are simplified drawings, and the wreck positions on the maps are approximate.'),
    ('a wooden ship from 1894 sits upright on the bottom with her three masts still standing.', 'a wooden ship lost in 1894 sits upright on the bottom with her three masts still standing.'),
    ('NOAA Thunder Bay National Marine Sanctuary: Ironton; Ohio', 'NOAA Thunder Bay National Marine Sanctuary, the Ironton: https://thunderbay.noaa.gov/shipwrecks/ironton.html\nThe Ohio: https://thunderbay.noaa.gov/shipwrecks/ohio.html\nThe Choctaw: https://thunderbay.noaa.gov/shipwrecks/choctaw.html'),
    ('Wisconsin Shipwrecks: Moonlight (1874)\nWikipedia: SS Ohio (1875); Moonlight (ship); SS Choctaw; Robert Ballard; Thunder Bay National Marine Sanctuary\n', 'Wisconsin Historical Society, survey record of the schooner Moonlight (1874): https://wisconsinshipwrecks.org/Vessel/Details/441\n')])

T[14] = f"""In June 2023 two filmmakers, exploring Lake Huron by remote camera, found a wooden ship about 280 feet down and remarkably intact. Canadian Geographic reports that an unbroken teacup lay in the sand beside her. They couldn't read her name, because quagga mussels had covered her stern.

This film follows how the team worked out who she probably was without scraping her clean: from her size, and from the coal on the lake bed around her. It also shows how the same mussels are hiding the names of shipwrecks across the Great Lakes, and why fewer of them live in Lake Superior.

How this film was made: real footage, photographs and reports are labelled ARCHIVE or DOCUMENT (the underwater footage is NOAA's, from other Thunder Bay wrecks, shown without sound); maps and charts drawn by us from real figures are labelled DATA or DIAGRAM. Pictures of scenes no camera recorded are illustrations made with Google Flow and labelled ILLUSTRATION. The real footage of this wreck belongs to the filmmakers, Inspired Planet Productions, whose documentary is "All Too Clear". Living people are named by their role only. We leave out the exact site; all wreck positions in the film are approximate areas.

{chapters(14, {'0:00': 'A ship with no name to read', '1:31': 'Three missing ships', '3:24': 'Why cold, fresh water keeps old ships', '5:00': 'How the mussels arrived', '6:41': 'The nameboard of the Kyle Spangler', '8:29': 'A father and daughter find a wreck', '10:59': 'Why the water got so clear', '12:37': 'What mussels do to a wreck', '14:30': 'Why mussels spread less widely in Lake Superior', '16:33': 'A fire, and a longer ship', '18:41': 'What is lost with the names'})}

Where the sources disagree: the year 1989 is agreed for the first quagga mussels in the region, but not the place. The Africa left Ashtabula on October 4 or 5, 1895. NOAA expects that mussels weaken wrecks, but says the long-term effect is still unclear. The wreck is likely the Africa; that is not confirmed.

Another lost ship and her survivors, the Carl D. Bradley: https://youtu.be/oGEILwCFGCc
A schooner still standing in Lake Huron: https://youtu.be/_dqsqXgBJXs
50 Great Lakes wrecks on one map: {A}

Pictures and data:
Underwater footage: NOAA, "Earth is Blue" (Thunder Bay National Marine Sanctuary, February 2020), public domain: https://sanctuaries.noaa.gov/earthisblue/wk273-tbnms-invasive-mussels.html
Library of Congress, no known restrictions, loc.gov/item/ plus: 2016808279 Ashtabula; 2016796621 Kingston; 2016814720 lumber barge; 2016817876 Marquette; 2016801773 Harbor Point; 2019633041 Owen Sound; 2016647669 Chicago, 1871. None shows the Africa, the Severn or the G.L. Newman.
Kyle Spangler nameboard (2011), anchor (2008) and site drawing, mussel maps of Lake Michigan: NOAA, public domain.
Coastlines: GSHHG (Wessel and Smith, 1996), GNU LGPL v3: https://github.com/GenericMappingTools/gshhg-gmt

Sources:
Canadian Geographic (6 Oct 2023): https://canadiangeographic.ca/articles/documentary-filmmakers-find-1895-steamship-wreck-in-lake-huron/
The Associated Press via Michigan Public (25 Sept 2023): https://www.michiganpublic.org/environment-climate-change/2023-09-25/historians-race-to-find-great-lakes-shipwrecks-before-quagga-mussels-destroy-the-sites
NOAA, Thunder Bay condition report: https://sanctuaries.noaa.gov/science/condition/tbnms/pressures.html
Wisconsin Historical Society, field report 2023-24: https://wisconsinshipwrecks.org/Files/2023-2024_Field_Report.pdf
Great Lakes Shipwreck Historical Society, the Tom Boy: https://shipwreckmuseum.com/the-black-powder-captain-and-the-wreck-of-the-tom-boy/
Great Lakes Now, Lake Superior's few mussels: https://www.greatlakesnow.org/2025/09/10/as-mussels-ravage-great-lakes-whitefish-lake-superior-survives-for-now/

#GreatLakes #Shipwrecks #LakeHuron"""

for n, t in sorted(T.items()):
    t = t.strip(); assert 'ikipedia' not in t, n; assert '<' not in t and '>' not in t, n; assert '\n0:00 ' in t, n
    assert t.find('greatlakesfiles') > t.find('\n0:00 ') or n == 10, n
    print(n, len(t), 'TOO LONG' if len(t) > 5000 else '', '|', t[:90].replace('\n', ' ')); open(f'{H}/video-{n:02d}-description.txt', 'w', encoding='utf8').write(t + '\n')
about = """True stories from the five Great Lakes: shipwrecks, storms, bridges, mines, and what lies on the bottom of Superior, Michigan, Huron, Erie and Ontario.

We have told the story of the 1954 wave that hit Chicago on a calm, sunny morning, of a freighter lost in fog beside the Mackinac Bridge, and of a ship that vanished in 1913 and was found almost a century later.

We work from historical records, scientific studies and accident investigations, and list our sources in the newer descriptions. We are adding sources and corrections to our first films too.

Our films combine archive photographs and film, simplified maps and AI illustrations.

Divers, sailors, miners, researchers and lake families: your comments and corrections are always welcome."""
assert len(about) <= 1000; open(H + '/about.txt', 'w', encoding='utf8').write(about + '\n'); print('About', len(about))
