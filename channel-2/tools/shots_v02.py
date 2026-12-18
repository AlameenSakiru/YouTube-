"""Shot table for Last Sounding video 02 (USS Houston), used by assemble_video.py --video=video-02.

Each entry: (a piece of the script's "> VISUAL:" note, [frames]). Frames:
  S(path, overlay)    a still from video-02/images/made/
  M(path)             a clip from video-02/images/made/motion/
  A(file, desc, ov)   a photo from video-02/images/archive/
Survey photos from the 2014 Navy dive (survey-*.jpg) aren't in yet. Until they
are, STAND_INS uses the text cards and charts below, as the script allows.
"""


def S(p, ov=None):
    return ("still", p, ov)


def M(p):
    return ("motion", p, None)


def A(f, desc, ov=None):
    return ("archive", (f, desc), ov)


def C(name, ov=None):
    return S("cards/" + name + ".png", ov and "overlays/" + ov + ".png")


def Mp(name):
    return S("maps/" + name + ".png")


HULL = A("survey-hull.jpg", "U.S. Navy survey photo, 2014: Houston's hull")
SAFEGUARD = A("140611-N-NT265-824.jpg", "Wreath-laying aboard USNS Safeguard, 11 June 2014 (U.S. Navy photo)",
              "overlays/o07_safeguard.png")

SHOTS = [
    ("diver descending a shot line", [M("motion/v01_sounding-line_22s.mp4"),
                                      A("survey-descent.jpg", "U.S. Navy survey photo, 2014: a diver on the shot line")]),
    ("Survey stills, one per sentence", [C(f"c01_found_{k}") for k in range(1, 7)]),
    ("Hold on the hacksaw still", [A("survey-hacksaw.jpg", "U.S. Navy survey photo, 2014: the hacksaw"),
                                   C("c01_quote-hacksaw")]),
    ("Title card: LAST SOUNDING", [M("motion/v00_sting_3s.mp4")] + [C(f"c01_title_{k}") for k in range(4)]),
    ("NH 53586, Houston new in 1930. Slow", [A("nh53586.jpg", "Houston new, 1930 (NH 53586)", "overlays/o02_newport-news.png"),
                                            C("c02_cl30-ca30")]),
    ("NHHC NH 53588. Map card", [A("nh53588.jpg", "Houston in the 1930s (NH 53588)", "overlays/o02_nh53588.png"),
                                 Mp("m01_pacific_1931")]),
    ("NH 53590", [A("nh53590.jpg", "5-inch guns in AA practice off Chefoo, 1932-33 (NH 53590)", "overlays/o02_chefoo.png"),
                  C("c02_flagship")]),
    ("NH 53582", [A("nh53582.jpg", "Off San Diego, October 1935 (NH 53582)", "overlays/o02_san-diego.png"),
                  C("c02_fdr")]),
    ("80-CF-21337-1", [A("80-cf-21337-1.jpg", "Off San Pedro, 18 April 1935 (80-CF-21337-1)", "overlays/o02_san-pedro.png"),
                       C("c02_manila-1940"), A("nh97916.jpg", "Captain Albert H. Rooks (NH 97916)")]),
    ("NH 97916", [A("nh97916.jpg", "Captain Albert H. Rooks (NH 97916)", "overlays/o02_rooks.png")]),
    ("the Philippines, Borneo, Java, Timor", [Mp("m02_east-indies_1942")]),
    ("4 FEBRUARY 1942 · NORTH OF BALI", [C("c03_north-of-bali"), C("c03_oni-1943")]),
    ("NH 82480", [A("nh82480.jpg", "Tjilatjap, 6 February 1942 (NH 82480)", "overlays/o03_tjilatjap.png")]),
    ("Darwin to Koepang", [Mp("m03_darwin-timor_convoy")]),
    ("GALLOPING GHOST", [C("c03_galloping-ghost")]),
    ("Allied ships in a line", [Mp("m04_java-sea_a")]),
    ("Names appear one by one", [Mp(f"m04_java-sea_b{k}") for k in range(1, 6)]),
    ("Houston's marker moves west", [Mp("m04_java-sea_c1_to-priok"), Mp("m04_java-sea_c2_to-priok")]),
    ("Tandjong Priok, then a dotted line", [Mp("m05_priok-to-sunda")]),
    ("the source on screen is the survivors", [C("c05_source")]),
    ("TOPPERS ISLAND", [Mp("m06_night_a"), Mp("m06_night_b_toppers"), Mp("m06_night_c_banten")]),
    ("Fight developed into a melee", [C("c05_quote-melee"), Mp("m06_night_c_banten")]),
    ("Nothing moves", [Mp("m06_night_c_banten")]),
    ("Black card, white serif: USS HOUSTON", [C("c05_memorial"),
                                              A("nh97916.jpg", "Captain Albert H. Rooks (NH 97916)", "overlays/o05_rooks-moh.png"),
                                              C("c05_memorial")]),
    ("1943 ONI Combat Narrative", [C("c03_oni-1943"), C("c06_quote-nothing-further")]),
    ("THE NAVY'S OWN HISTORY · 1943", [C("c06_quote-nothing-further_hold"), C("c06_368")]),
    ("Batavia, Java, about 1 June 1942", [C("c06_quote-batavia"), C("c06_prisoners")]),
    ("rough notes on varied types", [C("c06_216"), C("c06_quote-rough-notes")]),
    ("HOW MANY WERE LOST", [C("c06_how-many")]),
    ("Subscribe card", [C("c06_how-many", "o06_subscribe"), C("c06_standing-watch")]),
    ("soft circle about a mile", [Mp("m07_banten-bay")]),
    ("sovereign property", [C("c07_quote-sovereign"), C("c07_dive-site")]),
    ("brass trumpet is NOT shown", [C("c07_trumpet"), C("c07_scrap")]),
    ("photo of USNS Safeguard", [C("c07_carat"), SAFEGUARD]),
    ("Card: USNS SAFEGUARD · MOBILE DIVING", [C("c08_mdsu1"),
                                             A("survey-buoy.jpg", "U.S. Navy survey photo, 2014: marking the wreck"),
                                             SAFEGUARD, C("c08_brief")]),
    ("MISSING RIVETS · LARGE METAL", [A("survey-hull-damage.jpg", "U.S. Navy survey photo, 2014: missing rivets and portholes"),
                                     C("c08_found")]),
    ("dredge if it exists", [A("survey-dredge.jpg", "U.S. Navy survey photo, 2014: the dredge"), C("c08_quote-dredge")]),
    ("presumed active", [A("survey-ordnance.jpg", "U.S. Navy survey photo, 2014: ordnance"),
                         C("c08_quote-ordnance"), C("c08_interim")]),
    ("surface sheen", [A("survey-sheen.jpg", "U.S. Navy survey photo, 2014: oil on the surface"), C("c08_oil")]),
    ("Plain black card", [C("c08_black")]),
    ("\"convincing evidence\" sentence", [C("c08_quote-convincing"), C("c08_quote-conclusive"), C("c08_quote-unknown")]),
    ("Like card", [C("c08_quote-unknown", "o08_like")]),
    ("names from chapter 04 reappear", [Mp("m09_java-sea-2016_3"), Mp("m09_java-sea-2016_4")]),
    ("Perth's marker in Banten Bay", [Mp("m08_banten-bay_perth")]),
    ("Then a text card: COMMUNITY WATCH", [HULL, Mp("m10_banten-bay_watch")]),
    ("BANTEN BAY · NOVEMBER 2026", [Mp("m10_banten-bay_2026"), C("c10_afcp"), C("c10_groups"), C("c10_plaque")]),
    ("Chet Schroeter", [C("c10_quote-schroeter"), C("c10_results")]),
    ("NH 53586 again", [A("nh53586.jpg", "Houston new, 1930 (NH 53586)"), HULL] +
     [C(f"c10_recap_{k}") for k in range(1, 4)]),
    ("survey image of the hull, holding", [HULL, C("c10_grave")]),
    ("Comment prompt card", [C("c10_comment")]),
    ("End screen from about", [("endscreen", None, None)]),
]

# Survey photos still to add. Until then each is swapped for these frames (an empty list drops it).
STAND_INS = {
    "survey-descent.jpg": [],
    "survey-hacksaw.jpg": [],
    "survey-buoy.jpg": [],
    "survey-hull-damage.jpg": [],
    "survey-dredge.jpg": [],
    "survey-ordnance.jpg": [],
    "survey-sheen.jpg": [],
    "survey-hull.jpg": [Mp("m11_banten-bay_x")],
}

MAX_SCALE = 4.8   # the 400 px Safeguard photo stays framed, not blown up to full screen
END_TITLE = "No. 02 · USS HOUSTON (CA-30)"
END_BOX = "No. 01 · USCGC TAMPA"
END_LINE = "IN THE COMMENTS: LEAVE WRECKS LIKE HOUSTON AS THEY ARE, OR BRING THE MOST IMPORTANT PIECES UP?"
