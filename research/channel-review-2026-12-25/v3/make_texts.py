"""Version 3 of the descriptions (25 December 2026): independent sources only, own openings, the Atlas below the story,
corrections in the form that YouTube turns into a card at that second ("Correction:" on its own line, after the chapters).
Chapters come from the live descriptions. Usage: python3 -I make_texts.py LIVE_DESCRIPTIONS.json"""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(H + '/../../..'); LIVE = {int(k): v for k, v in json.load(open(sys.argv[1], encoding='utf8')).items()}
A = 'https://greatlakesfiles.gumroad.com/l/shipwreck-atlas'; CK = 'Sources, checked again in December 2026:'
CG = 'U.S. Coast Guard, Marine Board of Investigation report on the Edmund Fitzgerald, 1977: https://archive.org/details/DTIC_ADA049806'
NT = 'National Transportation Safety Board, report NTSB-MAR-78-3, 1978 (library copy): https://webarchive.library.unt.edu/eot2008/20090814105857/http:/uscg.mil/history/WEBSHIPWRECKS/EdmundFitzgeraldNTSBReport.pdf'
def chapters(n): return '\n'.join(l for l in LIVE[n].split('\n') if re.match(r'\d{1,2}:\d\d ', l))
def sheet(n): return re.search(r'(?ms)^## Description.*?```\n(.*?)\n```', open(f'{R}/video-{n:02d}/upload.md', encoding='utf8').read())[1]
T = {}
# 1 and 2: our own sheets, without the Wikipedia lines (their live descriptions have no sources)
for n in (1, 2): T[n] = '\n'.join(l for l in sheet(n).split('\n') if 'wikipedia' not in l.lower())
T[3] = f"""Superior Shoal is a mountain of ancient lava in the middle of Lake Superior. Its highest point stops about 21 feet below the surface. A fully loaded Edmund Fitzgerald sat about 25 feet deep.

This documentary follows the ships linked to that mountain: the SS Bannockburn, which disappeared in November 1902; the French minesweepers Inkerman and Cerisoles, lost in November 1918 and never found; and the Edmund Fitzgerald, lost on November 10, 1975. It looks at Paul Hainault's theory that the Fitzgerald grounded on the shoal, at the evidence against it, and at the other answers: the hatch covers, the great waves sailors call the three sisters, and Six Fathom Shoal near Caribou Island.

Where the sources disagree: the number of men lost on the French ships is given as 76, 78 or 79 (the film says 78), and Parks Canada gives the top of the shoal as about 7 meters, or 23 feet, below the surface. We have not been able to read Hainault's own work, so the film tells his theory second-hand.

All the images in this video are AI illustrations, not photographs. Maps and diagrams are approximate.

{chapters(3)}

Correction:
5:44 A small boat marked Cerisoles did come ashore, east of Grand Marais, Michigan.

MORE ON THE FITZGERALD
What the Coast Guard Found 10 Days Before She Sank: https://youtu.be/7KDIVwO4eqg
The Last Ship to Talk to Her Is in Dry Dock: https://youtu.be/FBBcBHwg0to
She is No. 1 in our Shipwreck Atlas, a map and guidebook of 50 wrecks: {A}

{CK}
Parks Canada, Superior Shoal: https://parks.canada.ca/amnc-nmca/on/super/info/bulletin/82
{CG}
{NT}
Lake Superior Magazine, on the Inkerman and Cerisoles: https://www.lakesuperior.com/the-lake/maritime/405-ils-sont-disparu/
Michigan Technological University, two French minesweepers in Lake Superior: https://ss.sites.mtu.edu/mhugl/2019/10/29/two-french-minesweepers-in-lake-superior/
Minnesota Public Radio, the ships still missing, among them the Bannockburn (2018): https://www.mprnews.org/story/2018/07/08/search-continues-for-undiscovered-great-lakes-shipwrecks-lake-superior
Ontario Heritage Act, on diving to protected wrecks: https://www.ontario.ca/laws/statute/90o18

#EdmundFitzgerald #LakeSuperior #Shipwreck #GreatLakes"""
T[4] = f"""We drain the Straits of Mackinac a few feet at a time and watch what appears under the Mackinac Bridge: the Rock Maze off Mackinac Island, the wreck of the SS Cedarville (1965), the Line 5 oil pipelines lying on the lake bed, the bridge's 210-foot foundations and a graveyard of ships. At the very bottom, 295 feet down, is the valley of an ancient river. On its way east, that river fell over a cliff about 100 feet high, now called Mackinac Falls.

We can't really drain the Straits, of course. Lake-bed maps, sonar and divers have shown what's down there. The images in this video are AI illustrations, not photographs. Maps and diagrams are approximate and not to scale.

{chapters(4)}

Corrections:
3:07 The Cedarville lies in one piece, on her starboard side and mostly upside down, not in two.
5:35 The same here: she is in one piece. Thanks to the viewers who pointed it out.

{CK}
Mackinac Bridge Authority, facts and figures: https://www.mackinacbridge.org/facts-figures/
Mackinac Bridge Authority, in memory of the five men who died building it: https://www.mackinacbridge.org/in-memory-of/
Mackinac Bridge, Final Geologic Report, on the drowned river valley (State of Michigan): https://www.michigan.gov/documents/deq/Final_Geological_Report_306059_7.pdf
Mackinac Island Tourism Bureau, on Mackinac Falls: https://www.mackinacisland.org/blog/post/have-you-heard-of-mackinac-falls/
State of Michigan, Line 5 overview: https://www.michigan.gov/egle/about/featured/line5/overview
National Transportation Safety Board, the anchor strike of April 1, 2018: https://www.ntsb.gov/investigations/AccidentReports/Reports/MAB1912.pdf
Straits of Mackinac Shipwreck Preserve, the Cedarville: https://www.straitspreserve.com/shipwrecks/cedarville/
Federal court decision on the Cedarville collision: Petition of Den Norske Amerikalinje A/S, 276 F. Supp. 163 (N.D. Ohio 1967)
State of Michigan, underwater preserves, with the Rock Maze: https://www.michigan.gov/egle/about/organization/water-resources/submerged-lands/shipwrecks/michigan-underwater-preserves-sites
NOAA Great Lakes Environmental Research Laboratory, currents in the Straits: https://www.glerl.noaa.gov/res/straits/

The Cedarville's own story: https://youtu.be/6ok4PligU7U
Which way the water flows under the bridge: https://youtu.be/DYspEW3eJsk
50 wrecks on one map, with a page for the Cedarville: {A}

#MackinacBridge #GreatLakes #Shipwreck #Michigan"""
T[5] = f"""At least 200 of Lake Superior's 550 known major shipwrecks lie near Whitefish Point, in the water sailors call the Graveyard of the Great Lakes. The Edmund Fitzgerald went down 17 miles from the point on November 10, 1975.

This film looks at the other shipwrecks near her, from shallow water to deep: the Saturn, lost in the gale of 1872; the Myron, whose captain drifted for about 20 hours on the roof of his pilothouse in 1919; the Vienna; the John B. Cowle; the Comet and her silver ore; and the Superior City, which took 29 lives in 1920. It ends 530 feet down with the Fitzgerald, and with the question of whether something was wrong with the ship herself.

Where the sources disagree: the film says at least 240 ships were lost near Whitefish Point; the Great Lakes Shipwreck Historical Society counts at least 200 known major wrecks. The film says eight of the Myron's crew were found the next spring; the public library in Sault Ste. Marie, Ontario, says at least five.

We can't really drain Lake Superior, of course. Divers, sonar and shipwreck records have shown what's down there. The images in this video are AI illustrations, not photographs. Maps and diagrams are approximate and not to scale. The wrecks are graves; nothing in this video shows human remains.

{chapters(5)}

Correction:
6:01 The Vienna was built in 1873 and sank on September 17, 1892.

{CK}
Great Lakes Shipwreck Historical Society, Whitefish Point: https://shipwreckmuseum.com/visit/whitefish-point-light/
Great Lakes Shipwreck Historical Society, the storm of 1872 (the Saturn and the Jupiter): https://shipwreckmuseum.com/great-storm-of-1872/
Sault Ste. Marie Public Library in SooToday, the Myron: https://www.sootoday.com/columns/remember-this/remember-this-the-sinking-of-the-ss-myron-part-2-9598549
U.S. Supreme Court, The Manitoba, 122 U.S. 97 (1887), on the loss of the Comet: https://tile.loc.gov/storage-services/service/ll/usrep/usrep122/usrep122097/usrep122097.pdf
Bowling Green State University, the Comet: https://greatlakes.bgsu.edu/item/434503
Great Lakes Vessel History (Sterling Berry), the Vienna, the John B. Cowle and the Superior City: https://www.greatlakesvesselhistory.com/
State of Michigan, Whitefish Point Underwater Preserve: https://www.michigan.gov/egle/about/organization/water-resources/submerged-lands/shipwrecks/michigan-underwater-preserves-sites
{CG}
{NT}

The Fitzgerald's own file, opened: https://youtu.be/7KDIVwO4eqg
The mountain hidden under Lake Superior: https://youtu.be/aWo0gVdwdH8
Our Shipwreck Atlas has a page for her and 49 other wrecks: {A}

#EdmundFitzgerald #LakeSuperior #Shipwreck #GreatLakes"""
T[6] = f"""For a hundred years, the best clue to the Henry B. Smith was a note in a bottle. It said the freighter had broken in two, 12 miles east of Marquette, Michigan. In May 2013, three shipwreck hunters found her in more than 500 feet of water: broken in two, but about 30 miles north of the town.

She had sailed on Sunday, November 9, 1913, with 25 men on board, into the deadliest storm in Great Lakes history. This film follows the clues, the search and what the wreck shows, and asks what really sank her: the hatches, the storm, or the decision to sail.

Where the sources disagree: the film has her leaving Marquette at about five in the afternoon. The National Weather Service has her leaving at about ten in the morning and sinking at about six that evening.

The pictures in this video are AI illustrations, not photographs or footage of the wreck. The sonar screens, maps and diagrams are illustrations, approximate and not to scale. The wreck is a grave; nothing in this video shows human remains.

{chapters(6)}

{CK}
National Weather Service, the "White Hurricane" of November 1913: https://www.weather.gov/media/greatlakes/1913Retrospective.pdf
MPR News, the wreck is identified (July 2013): https://www.mprnews.org/story/2013/07/01/100-year-old-wreck-of-henry-b-smith-found
Lake Superior Magazine, how the wreck was found: https://www.lakesuperior.com/the-lake/maritime/underwater-detectives-henry-b-smith-an-excerpt-from-the-last-laker/
HuffPost and UPI, June 2013

The Smith is No. 2 in our Shipwreck Atlas: {A}

#LakeSuperior #Shipwreck #GreatLakes"""
T[7] = f"""Two ships were coming toward each other in thick fog near the Mackinac Bridge on the morning of May 7, 1965. Each captain had a plan to pass the other safely, and neither heard the other's. About 40 minutes after the collision, the limestone freighter Cedarville was on the bottom, and 10 of her 35 men were dead.

The Coast Guard blamed her captain. A federal judge also blamed her owner, U.S. Steel. An appeals court threw that part out. This film goes through the evidence, the rescue by the German freighter Weissenburg and what the wreck looks like today, and asks who was really to blame.

In our Mackinac Bridge video we said the Cedarville lies in two halves. She is in one piece, cracked near the middle. Thank you to the divers who told us.

The pictures in this video are AI illustrations, not photographs or footage of the real ships or the wreck. The maps and diagrams are illustrations; positions marked approximate are approximate. The wreck is protected, and nothing in this video shows any of the men who died.

{chapters(7)}

Sources:
Straits of Mackinac Shipwreck Preserve, the Cedarville: https://www.straitspreserve.com/shipwrecks/cedarville/
Petition of Den Norske Amerikalinje A/S, 276 F. Supp. 163 (N.D. Ohio 1967)
United States Steel Corp. v. Fuhrman, 407 F.2d 1143 (6th Cir. 1969)
U.S. Maritime Administration: Gallant Ship Award, MV Weissenburg
L. Stephen Cox, The Cedarville Conspiracy: Indicting U.S. Steel (University of Michigan Press, 2005)
Presque Isle County Advance, Rogers City
Wisconsin Marine Historical Society

Two ships from Rogers City, the Cedarville and the Carl D. Bradley, have their own pages in our Shipwreck Atlas: {A}

#MackinacBridge #Shipwreck #GreatLakes"""
s = open(H + '/../video-14-description.txt', encoding='utf8').read().strip(); a, rest = s.split('\n\n', 1); assert A in a; w = re.search(r'WATCH NEXT\n[^\n]+\n[^\n]+\n\n', rest); assert w
rest = rest.replace(w[0], ''); i = rest.index('\n\nPictures and data:'); T[14] = rest[:i] + '\n\nAnother lost ship and her survivors, the Carl D. Bradley: https://youtu.be/oGEILwCFGCc\nA schooner still standing in Lake Huron: https://youtu.be/_dqsqXgBJXs\n50 Great Lakes wrecks on one map: ' + A + rest[i:]
for n, t in sorted(T.items()):
    assert len(t) <= 5000, (n, len(t)); assert 'ikipedia' not in t, n; assert '<' not in t and '>' not in t; assert '0:00' in t or '00:00' in t, n
    open(f'{H}/video-{n:02d}-description.txt', 'w', encoding='utf8').write(t.strip() + '\n'); print(n, len(t), '| shop link at', t.find('greatlakesfiles'), '|', t[:80].replace('\n', ' '))
about = """True stories from the Great Lakes: shipwrecks, storms, bridges, and what lies on the bottom of Superior, Michigan, Huron, Erie and Ontario.

We have told the story of the 1954 wave that hit Chicago on a calm, sunny morning, of a freighter lost in fog beside the Mackinac Bridge, and of a ship that vanished in 1913 and was found 100 years later.

Our newer films are built from court records, Coast Guard and NTSB reports, government surveys and old newspapers, with real photographs and film where we can use them. Their sources are in the descriptions. We are adding sources to our first films too, and correcting what we got wrong.

Scenes that no camera saw are AI illustrations. Maps and diagrams are simplified.

Divers, sailors, miners and lake families: your comments and corrections are always welcome. New stories every few days."""
assert len(about) <= 1000; open(H + '/about.txt', 'w', encoding='utf8').write(about + '\n'); print('About', len(about))
