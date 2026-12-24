"""Sort collected YouTube videos into subjects, so that subjects can be compared by the same rules (video 18 rerun, 24 December 2026).

    from topic_table import topic, ci
    topic("Why Is There a WWII Submarine in Lake Erie?")  ->  'A submarine or U-boat in a place Americans know'
    ci(hits, films)                                       ->  the likely range of a share (95%)

Collect the videos with yt_harvest.py and the channel sizes with yt_channels.py first. Compare each film with its own
channel's middle video ("times normal"), and always count the misses as well as the hits.
"""
import math, re


def ci(k,n):
    if not n: return (0,0)
    z=1.96; p=k/n; d=1+z*z/n; c=p+z*z/(2*n); h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n)); return ((c-h)/d,(c+h)/d)
R=lambda s: re.compile(s,re.I)
LAKES=r'great lakes|lake (superior|michigan|huron|erie|ontario)|mackinac|duluth|chicago|detroit|milwaukee|welland|soo locks|isle royale|whitefish point'
PLACE=r'chicago|michigan|wisconsin|great lakes|lake (superior|michigan|huron|erie|ontario)|potomac|alaska|delaware|new jersey|louisiana|north carolina|texas|gulf of mexico|argentina|river|america had it|museum'
BAD=R(r'gameplay|minecraft|roblox|beamng|war thunder|world of warships|movie|osrs|ambience|asmr|cruise ship|camping|kayak|magnet|song|lightfoot|cover|lyrics|karaoke|react|toy|model|lego|shane gillis|polar express|1225|weather|snow squall|casting for|fishing report|how to catch|real estate|full episode')
def topic(t):
    if BAD.search(t): return None
    if re.search('fitzgerald',t,re.I): return 'Edmund Fitzgerald: the wreck itself' if re.search(r"wreck|inside|div(er|ers|ed|ing)|bottom|bell|footage|drone|rov\b|what.?s left|drain|without water|3d|down there|decompos|robot|submersible|camera",t,re.I) else 'Edmund Fitzgerald: her story, crew, theories'
    if re.search(r'u-?boat|submarine|german sub|nazi sub|uc-?97|u-505',t,re.I): return 'A submarine or U-boat in a place Americans know' if re.search(PLACE,t,re.I) else 'Other submarine and U-boat stories'
    if re.search(r'(milwaukee|bessemer|pere marquette 18).{0,60}(sank|wreck|vanish|lost|disappear|train|ferry|mystery|no\. ?2)|car ferry.{0,60}(sank|wreck|vanish|lost|mud|found|disappear)|(ship|ferry).{0,50}(whole trains?|full of train|railroad cars|railcars|train cars)',t,re.I): return 'Wrecks that carried trains'
    if re.search(r"drain(ed|ing)? |without water|pulling the plug",t,re.I) and re.search(r'lake|river|canal|sea|ocean|bay|ontario|erie|huron|michigan|superior|chicago|sound|atlantic',t,re.I): return '"We drained..." / without water'
    if re.search(r'(locomotive|train|railcar)',t,re.I) and re.search(r'lost|sunken|underwater|bottom|vanish|river|lake|creek|buried',t,re.I): return 'Lost trains and locomotives'
    if re.search(r'(plane|bomber|jet|aircraft|airliner|flight \d+|f-89|dauntless|kinross)',t,re.I) and re.search(r'lake|bottom|great lakes',t,re.I): return 'Planes and jets lost in lakes'
    if re.search(LAKES,t,re.I):
        if re.search(r'salmon|trout|whitefish|lamprey|smelt|walleye|carp|\bfish\b|mussel|sturgeon|perch',t,re.I): return 'Great Lakes fish and invaders'
        if re.search(r'hiding something|nobody (talks|expected|saw)|no one (talks|expected)',t,re.I): return '"Hiding something nobody talks about"'
        if re.search(r'(why|almost).{0,40}(nobody|no one).{0,20}(live|wants)|no big cit|so empty|completely empty|other side of',t,re.I): return 'Why almost nobody lives there (maps)'
        if re.search(r'wreck|sank|sunk|sinking|vanish|lost ship|missing ship|ghost ship|went down|schooner',t,re.I): return 'Other Great Lakes wrecks'
        if re.search(r'freighter|laker|footer|1,?000-?foot|badger|ferry|steamship|ship|tug|icebreaker|lock|canal|vessel',t,re.I): return 'Working ships, locks and canals'
    return None
