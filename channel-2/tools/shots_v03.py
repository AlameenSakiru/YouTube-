"""Shot table for Last Sounding video 03 (SS United States), used by assemble_video.py --video=video-03.

Each entry: (a piece of the script's "> VISUAL:" note, [frames]). The first
entry whose piece appears in a note is used, so the order matters. Frames:
  S(path, overlay)    a still from video-03/images/made/
  M(path)             a clip from video-03/images/made/motion/
  A(file, desc, ov)   a photo from video-03/images/archive/ (see images/source-log.csv)
The DVIDS Norfolk Naval Shipyard photos (1952) and a U.S. Navy photo of the
Oriskany sinking (2006) aren't in yet: until they are, STAND_INS drops them
and the shot keeps its cards and charts.
"""


def S(p, ov=None):
    return ("still", p, ov)


def M(p):
    return ("motion", p, None)


def A(f, desc, ov=None):
    return ("archive", (f, desc), ov and "overlays/" + ov + ".png")


def C(name, ov=None):
    return S("cards/" + name + ".png", ov and "overlays/" + ov + ".png")


def Mp(name):
    return S("maps/" + name + ".png")


BOW = A("haer-pa647-582546.jpg", "Her bow and name, Pier 82, 2012 (HAER PA-647-49)", "o_bow-2012")
COLUMBUS = A("haer-pa647-582545.jpg", "Pier 82 from Columbus Avenue, 2012 (HAER PA-647-48)", "o_columbus-2012")
FUNNELS = A("haer-pa647-582547.jpg", "Her funnels and mast, 2012 (HAER PA-647-50)", "o_funnels-2012")
PORT = A("haer-pa647-582548.jpg", "Superstructure, port side, 2012 (HAER PA-647-51)", "o_super-port-2012")
STBD = A("haer-pa647-582549.jpg", "Superstructure, starboard side, 2012 (HAER PA-647-52)", "o_super-stbd-2012")
RESTAURANT = A("haer-pa647-582550.jpg", "The stripped first-class restaurant, 2012 (HAER PA-647-53)",
               "o_restaurant-2012")
NYC = A("loc-rizzuto-1964.jpg", "At her pier, New York, November 1964 (Angelo Rizzuto, LoC)", "o_nyc-1964")
GIBBS = A("loc-harris-ewing-1924-gibbs.jpg", "William Francis Gibbs at a Shipping Board meeting, 1924", "o_gibbs-1924")
# added in the second cut: a 1955 poster, a 1943 Liberty ship photo, and close crops of the large photos above,
# so a photo that returns is seen from a new framing
POSTER = A("loc-usl-poster-1955.jpg", "United States Lines poster, about 1955 (LoC)", "o_poster-1955")
POSTER_D = A("loc-usl-poster-1955-detail-ship.jpg", "United States Lines poster, about 1955 (crop)", "o_poster-1955")
LIBERTY = A("loc-owi-1943-liberty-ship.jpg", "Liberty ship bow before launching, Baltimore, 1943 (OWI, LoC)",
            "o_liberty-1943")
GIBBS_D = A("loc-harris-ewing-1924-gibbs-detail.jpg", "Gibbs, 1924 (crop)", "o_gibbs-detail-1924")
NAME_D = A("haer-pa647-582546-detail-name.jpg", "Her name on the hull, 2012 (crop of PA-647-49)", "o_name-2012")
HULL_D = A("haer-pa647-582546-detail-hull.jpg", "Her bow, 2012 (crop of PA-647-49)", "o_hull-2012")
FUNNELS_D = A("haer-pa647-582547-detail-funnels.jpg", "Her funnels, 2012 (crop of PA-647-50)", "o_funnels-detail-2012")
PIER_D = A("haer-pa647-582545-detail-pier.jpg", "Pier 82, 2012 (crop of PA-647-48)", "o_pier-2012")
REST_D = A("haer-pa647-582550-detail-restaurant.jpg", "The stripped restaurant, 2012 (crop of PA-647-53)",
           "o_restaurant-detail-2012")
NYC_D = A("loc-rizzuto-1964-detail-ship.jpg", "New York, 1964 (crop of the Rizzuto photo)", "o_nyc-detail-1964")


def G(f, ov):
    return A(f"loc-gottscho-1953-{f}.jpg", f"Gottscho-Schleisner, February 1953: {f}", ov)


OPEN_CARD = False  # open on her bow and the voice at once; chapter 01 has no card


SHOTS = [
    # 01
    ("Sounding-line opening", [BOW, M("motion/v01_sounding-line_22s.mp4")]),
    ("Text card: \"SS UNITED STATES", [C("c01_name")]),
    ("New York pier, November 1964 (Angelo", [NYC]),
    ("observation lounge, ballroom", [G("observation-lounge", "o_lounge-1953"), G("ballroom", "o_ballroom-1953")]),
    ("Pier 82 from Columbus Avenue", [COLUMBUS]),
    ("Three questions appear", [C("c01_title_1"), C("c01_title_2"), C("c01_title_3")]),
    ("Sting. Title card.", [M("motion/v00_sting_3s.mp4"), C("c01_title_3")]),
    # 02
    ("Harris & Ewing): William Francis Gibbs", [GIBBS]),
    ("Typed quote slip (FreeMono)", [C("c02_quote-gibbs")]),
    ("Card: 1922", [C("c02_firm")]),
    ("the firm's wartime ships", [C("c02_wartime"), LIBERTY]),
    ("the ship he really wanted", [C("c02_liner"), POSTER]),
    ("Map: Newport News, Virginia", [Mp("m01_newport-news"),
                                     A("dvids-7524091.jpg", "Norfolk Naval Shipyard, November 1952 (DVIDS 7524091)")]),
    ("Card: FIRE", [C("c02_fire")]),
    ("staircase, A deck foyer, corridor", [G("staircase", "o_staircase-1953"), G("a-deck-foyer", "o_foyer-1953"),
                                           G("corridor", "o_corridor-1953")]),
    ("aluminium funnels and mast", [FUNNELS, C("c02_aluminum")]),
    ("THE COLD WAR", [C("c02_cold-war"), PORT]),
    ("If war came: 14,000", [C("c02_troopship")]),
    # 03
    ("Dark card: 10 June 1952", [C("c03_trial"), POSTER_D]),
    ("Figure card: a little over 38 knots", [C("c03_38-knots")]),
    ("one knot = one nautical", [C("c03_knot"), NYC_D]),
    ("Trial run, 10 June 1952", [C("c03_claims")]),
    ("her war never came", [C("c03_no-war")]),
    ("28 November 1952", [A("dvids-7524093.jpg", "Norfolk Naval Shipyard, Dry Dock 8, 28 November 1952 (DVIDS)"),
                          C("c03_dry-dock"), C("c03_but-first")]),
    # 04
    ("New York to Bishop Rock, the route", [Mp("m02_atlantic_a")]),
    ("Captain Harry Manning ·", [C("c04_manning")]),
    ("THE BLUE RIBAND:", [C("c04_blue-riband")]),
    ("the eastbound record", [Mp("m02_atlantic_b")]),
    ("Card: 3 days, 10 hours", [C("c04_eastbound")]),
    ("the westbound record", [Mp("m02_atlantic_c")]),
    ("18 July 1952 · Ticker-tape", [C("c04_parade")]),
    ("the record still stands", [C("c04_still-stands")]),
    ("Card: 1990", [C("c04_1990")]),
    ("the fastest ocean liner ever built", [C("c04_fastest"), POSTER]),
    # 05
    ("New York, 1964 (Rizzuto); observation lounge", [G("cocktail-room", "o_cocktail-1953"),
                                                      G("observation-lounge", "o_lounge-1953")]),
    ("About 1,900 passengers", [C("c05_capacity")]),
    ("first-class dining room, cabin lounge, stateroom", [G("first-class-dining-room", "o_dining-1953"),
                                                          G("cabin-lounge", "o_cabin-lounge-1953"),
                                                          G("stateroom-u141", "o_stateroom-1953")]),
    ("Passengers included", [C("c05_passengers"), G("suite-u78", "o_suite-u78-1953"),
                             G("ballroom-2", "o_ballroom2-1953")]),
    ("more than 900,000", [C("c05_900k"), G("stateroom-s71", "o_stateroom-s71-1953")]),
    ("October 1958: the first jet", [C("c05_jets")]),
    ("fewer passengers, higher costs", [C("c05_costs"), G("observation-lounge-2", "o_lounge2-1953")]),
    ("United States Lines, losing", [C("c05_losing")]),
    # 06
    ("November 1969 · Newport News", [C("c06_overhaul")]),
    ("abruptly and permanently withdrawn", [C("c06_quote-abruptly")]),
    ("Subscribe card", [C("c06_quote-abruptly", "o06_subscribe"), C("c06_norfolk")]),
    ("1978: the Navy says", [C("c06_1978")]),
    ("Library of Congress photo, 1924: Gibbs", [GIBBS_D, C("c06_gibbs")]),
    # 07
    ("her port side at Pier 82", [PORT]),
    ("October 1984 · Norfolk", [C("c07_auction"), G("cabin-cocktail-room", "o_cabin-cocktail-1953")]),
    ("Card: asbestos", [C("c07_asbestos")]),
    ("Chart: 1992–1996", [Mp("m03_tow-1992-96_a"), Mp("m03_tow-1992-96_b")]),
    ("the stripped first-class restaurant", [RESTAURANT]),
    ("Map: Philadelphia, Delaware River", [Mp("m03_tow-1992-96_c"), Mp("m04_pier-82")]),
    ("Card: 2003 · Norwegian", [C("c07_ncl"), G("suite-m69", "o_suite-m69-1953")]),
    ("2009: her owner takes bids", [C("c07_scrap")]),
    # 08
    ("Figure card: February 2011", [C("c08_3m"), HULL_D]),
    ("Susan Gibbs, the designer", [C("c08_susan-gibbs")]),
    ("her bow at Pier 82", [NAME_D]),
    ("Feb 2016: a cruise line", [C("c08_crystal"), REST_D]),
    ("rent doubled", [C("c08_rent"), PIER_D]),
    ("June 2024: a federal court", [C("c08_court")]),
    ("scrapped, or taken in one piece", [C("c08_choice")]),
    ("Map: Okaloosa County", [Mp("m07_okaloosa"), C("c08_county")]),
    # 09
    ("may not have suitable stability", [C("c09_quote-coast-guard")]),
    ("tests accepted, January 2025", [C("c09_tests"), STBD]),
    ("Chart: the Delaware River from Pier 82", [Mp("m05_delaware")]),
    ("Chart: the tow from Philadelphia, down", [Mp("m06_tow-to-mobile_a"), Mp("m06_tow-to-mobile_b")]),
    ("Like ask", [C("c09_clean", "o09_like")]),
    ("August 2025: her funnels", [FUNNELS, C("c09_funnels")]),
    ("cleaning finished · waiting", [C("c09_corps")]),
    ("both sides on screen", [C("c09_both-sides")]),
    # 10
    ("Chart: Mobile to the reef site", [Mp("m08_last-tow"), C("c10_moved")]),
    ("holes cut in chosen places", [C("c10_holes"), HULL_D]),
    ("no explosives · her own valves", [C("c10_valves")]),
    ("Sounding-line motion returns", [M("motion/v10_sounding-line_10s.mp4")]),
    ("depth diagram", [C("c10_depth")]),
    ("the largest artificial reef in the world, by length", [C("c10_largest")]),
    ("aircraft carrier Oriskany going down", [A("navy-oriskany-2006.jpg", "USS Oriskany going down, 17 May 2006 (U.S. Navy)"),
                                              C("c10_oriskany"), Mp("m09_oriskany")]),
    ("Card: Oriskany, 888 feet", [C("c10_lengths")]),
    ("Florida's artificial reefs", [C("c10_florida")]),
    ("her superstructure, starboard side", [STBD]),
    ("about $13 million", [C("c10_13m")]),
    ("sink her, or scrap her", [C("c10_choice")]),
    ("her funnels. Card: kept for the museum", [FUNNELS_D, C("c10_museum")]),
    ("Card: two views", [C("c10_views")]),
    ("Final photo: the Library of Congress photo", [NYC]),
    ("Dark card: 11 November 2026", [C("c10_last")]),
    ("her bow and name", [BOW]),
    ("Dark card: SS United States", [C("c01_name")]),
    ("End screen from about", [("endscreen", None, None)]),
]

# Photos still to download by hand. Until then each is dropped from its shot (an empty list).
STAND_INS = {
    "dvids-7524091.jpg": [],
    "dvids-7524093.jpg": [],
    "navy-oriskany-2006.jpg": [],
}

MAX_SCALE = 3.4   # the small 1953 interiors (about 536 px) stay framed, not blown up to full screen
LAST_PAUSE_GAP = 2.0
END_TITLE = "No. 03 · SS UNITED STATES"
END_BOX = "No. 02 · USS HOUSTON"
END_LINE = "IN THE COMMENTS: SHOULD SHE HAVE BEEN SAVED, OR WAS A REEF THE RIGHT END FOR HER?"
