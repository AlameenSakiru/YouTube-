"""Title cards, text cards, photo labels and the depth diagram for Last Sounding video 03 (SS United States).

usage: python3 make_cards_v03.py OUT_DIR
Same house style as make_cards_v02.py. Words in quotation marks on the
typewritten slips are quoted exactly from the sources named under them (see
the script's fact check). Every figure is one the narration says.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ls_style import (W, H, INK, OX, MUTED, PANEL, PAPER, VERD, SERIF, ITALIC, COND, COND_M,
                      font, frame, paper, draw_text, text_width, wrap, sounding_x)
import make_cards as mc
from make_cards import stack, tab, lower_third
from make_cards_v02 import typed, dark, figure, slug, MONO

SECTIONS = [
    ("01", "11 NOVEMBER 2026", "Her last night"),
    ("02", "1950", "The man who dreamed her"),
    ("03", "10 JUNE 1952", "The secret trial"),
    ("04", "JULY 1952", "The record"),
    ("05", "1952–1969", "The jet age"),
    ("06", "NOVEMBER 1969", "Withdrawn"),
    ("07", "1984–2010", "Fifty-seven years of waiting"),
    ("08", "2011–2024", "The last owners"),
    ("09", "19 FEBRUARY 2025", "The last tow"),
    ("10", "NOVEMBER 2026", "Her last sounding"),
]

HAER = "JET LOWE · HISTORIC AMERICAN ENGINEERING RECORD · LIBRARY OF CONGRESS"
GOTT = "GOTTSCHO-SCHLEISNER · FEBRUARY 1953 · LIBRARY OF CONGRESS"


def typed_list(lines, source, note=None):
    """A typewritten slip without quotation marks: a list set from the records, not a quotation."""
    img = mc.base()
    size = 104
    while True:
        f = font(MONO, size)
        wrapped = [w for ln in lines for w in (wrap(ln, f, 2240) + [""])][:-1]
        if len(wrapped) * size * 1.35 < 1050 or size < 60:
            break
        size -= 6
    lh = int(size * 1.35)
    box_h = len(wrapped) * lh + 520
    x0, x1 = 520, W - 520
    y0 = (H - box_h) // 2
    sh = Image.new("L", (W, H), 0)
    ImageDraw.Draw(sh).rectangle([x0 + 30, y0 + 40, x1 + 30, y0 + box_h + 40], fill=70)
    img.paste((60, 50, 40), (0, 0), sh.filter(ImageFilter.GaussianBlur(30)))
    d = ImageDraw.Draw(img)
    d.rectangle([x0, y0, x1, y0 + box_h], fill=(246, 241, 229), outline=MUTED, width=3)
    for k in range(y0 + 150, y0 + box_h - 60, lh):
        d.line([(x0 + 60, k + 24), (x1 - 60, k + 24)], fill=(214, 222, 228), width=2)
    y = y0 + 150 + int(size * 0.2)
    for i, ln in enumerate(wrapped):
        draw_text(d, x0 + 260, y + i * lh, ln, f, (34, 32, 30))
    yb = y0 + box_h - 200
    d.rectangle([x0 + 260, yb - 20, x0 + 500, yb - 10], fill=OX)
    draw_text(d, x0 + 260, yb + 70, source, font(COND, 62), INK, tracking=10)
    if note:
        draw_text(d, x0 + 260, yb + 150, note, font(COND_M, 50), MUTED, tracking=6)
    return img


def title_card(n):
    img = mc.base()
    d = ImageDraw.Draw(img)
    sounding_x(d, W / 2, 360, 54, OX, width=18)
    draw_text(d, W / 2, 640, "Last Sounding", font(SERIF, 230), INK, align="c")
    draw_text(d, W / 2, 770, "No. 03 · SS UNITED STATES", font(COND, 76), OX, tracking=18, align="c")
    qs = ["What made this ship so special?",
          "How did the fastest liner ever built end up rusting at a pier?",
          "Why, in the end, was she sent to the bottom on purpose?"]
    for i, q in enumerate(qs[:n]):
        y = 1150 + i * 250
        draw_text(d, 560, y, str(i + 1), font(SERIF, 150), OX)
        draw_text(d, 720, y - 10, q, font(SERIF, 92), INK)
    return img


def two_sides(kicker, left, right, foot=None, heads=("", "")):
    """Two views side by side, given equal room."""
    img = mc.base()
    d = ImageDraw.Draw(img)
    draw_text(d, W / 2, 420, kicker, font(COND, 70), OX, tracking=16, align="c")
    d.rectangle([W / 2 - 150, 466, W / 2 + 150, 476], fill=OX)
    d.line([(W / 2, 640), (W / 2, 1640)], fill=MUTED, width=4)
    for k, (head, body) in enumerate(zip(heads, (left, right))):
        cx = W / 4 + k * W / 2
        y = 720
        if head:
            draw_text(d, cx, y, head, font(COND, 66), INK, tracking=12, align="c")
            y += 160
        fb = font(SERIF, 112)
        for i, ln in enumerate(wrap(body, fb, 1400)):
            draw_text(d, cx, y + 60 + i * 140, ln, fb, INK, align="c")
    if foot:
        draw_text(d, W / 2, H - 300, foot, font(COND, 64), INK, tracking=10, align="c")
    return img


def lengths():
    """Two bars to scale: Oriskany, 888 ft; the United States, about a hundred feet longer."""
    img = mc.base()
    d = ImageDraw.Draw(img)
    draw_text(d, 640, 520, "LENGTH, TO SCALE", font(COND, 70), OX, tracking=16)
    d.rectangle([640, 566, 940, 576], fill=OX)
    x0, px = 640, 2000 / 990
    for i, (name, ft, note, col) in enumerate([("USS ORISKANY", 888, "888 FT", INK),
                                               ("SS UNITED STATES", 988, "ABOUT 100 FT LONGER", OX)]):
        y = 900 + i * 520
        draw_text(d, x0, y - 40, name, font(COND, 76), col, tracking=12)
        d.rectangle([x0, y, x0 + ft * px, y + 160], fill=col + (255,))
        draw_text(d, x0 + ft * px + 50, y + 110, note, font(COND, 66), col, tracking=8)
    draw_text(d, W - 110, H - 104, "ILLUSTRATION", font(COND_M, 30), MUTED, tracking=3, align="r")
    return img


def depth_diagram():
    """Top deck about 57–60 ft, seabed about 180 ft. No picture of the wreck: levels only."""
    img = paper()
    d = ImageDraw.Draw(img, "RGBA")
    top, bot = 330, 1900                     # surface and 200 ft
    ft = lambda v: top + (bot - top) * v / 200
    for y in range(top, H - 74):
        t = min(1, (y - top) / (bot - top))
        c = tuple(int(PAPER[i] * (1 - t * 0.75) + (VERD[i] * 0.55) * t * 0.75) for i in range(3))
        d.line([(74, y), (W - 74, y)], fill=c)
    d.line([(74, top), (W - 74, top)], fill=INK, width=5)
    draw_text(d, 560, top - 30, "SURFACE", font(COND, 54), INK, tracking=10)
    sx = 520
    d.line([(sx, top), (sx, bot)], fill=INK, width=5)
    for v in range(0, 201, 20):
        y = ft(v)
        d.line([(sx - 40, y), (sx, y)], fill=INK, width=5)
        draw_text(d, sx - 60, y + 20, f"{v} FT", font(COND, 56), INK, tracking=4, align="r")
    # top deck: a band from 57 to 60 ft
    d.rectangle([sx, ft(57), W - 200, ft(60)], fill=OX + (200,))
    draw_text(d, W - 220, ft(57) - 40, "HER HIGHEST DECK · ABOUT 57–60 FT", font(COND, 82), OX, tracking=10,
              align="r")
    draw_text(d, W - 220, ft(60) + 90, "WITHIN REACH OF RECREATIONAL DIVERS", font(COND_M, 56), INK, tracking=6,
              align="r")
    d.line([(sx, ft(180)), (W - 200, ft(180))], fill=INK, width=9)
    draw_text(d, W - 220, ft(180) - 40, "THE SEABED · ABOUT 180 FT", font(COND, 82), INK, tracking=10, align="r")
    frame(img)
    draw_text(d, W - 110, H - 104, "ILLUSTRATION · TO SCALE BY DEPTH · NOT A PICTURE OF THE WRECK", font(COND_M, 30),
              MUTED, tracking=3, align="r")
    return img


def build(out):
    mc.OUT = out
    put = mc.put

    for n, date, title in SECTIONS:
        put(mc.section_title(date, title), f"cards/c00_section-{n}_{slug(date)}.png")

    # photo labels (overlays)
    labels = {
        "o_bow-2012": ("HER BOW AND NAME · PIER 82, PHILADELPHIA · JANUARY 2012", HAER),
        "o_columbus-2012": ("PIER 82, FROM COLUMBUS AVENUE · JANUARY 2012", HAER),
        "o_funnels-2012": ("HER FUNNELS AND MAST · JANUARY 2012", HAER),
        "o_super-port-2012": ("AT PIER 82 · JANUARY 2012", HAER),
        "o_super-stbd-2012": ("HER SUPERSTRUCTURE, STARBOARD SIDE · JANUARY 2012", HAER),
        "o_restaurant-2012": ("WHAT WAS LEFT: THE FIRST-CLASS RESTAURANT · 2012", HAER),
        "o_nyc-1964": ("AT HER PIER, NEW YORK · NOVEMBER 1964", "ANGELO RIZZUTO · LIBRARY OF CONGRESS"),
        "o_gibbs-1924": ("WILLIAM FRANCIS GIBBS, SECOND FROM RIGHT · 1924", "HARRIS & EWING · LIBRARY OF CONGRESS"),
        "o_lounge-1953": ("THE OBSERVATION LOUNGE", GOTT),
        "o_ballroom-1953": ("THE BALLROOM", GOTT),
        "o_staircase-1953": ("A STAIRCASE", GOTT),
        "o_foyer-1953": ("THE A DECK FOYER", GOTT),
        "o_corridor-1953": ("A CORRIDOR", GOTT),
        "o_dining-1953": ("THE FIRST-CLASS DINING ROOM", GOTT),
        "o_cabin-lounge-1953": ("THE CABIN-CLASS LOUNGE", GOTT),
        "o_stateroom-1953": ("A STATEROOM", GOTT),
        # added in the second cut
        "o_poster-1955": ("A UNITED STATES LINES POSTER · ABOUT 1955", "JOHN S. SMITH · LIBRARY OF CONGRESS"),
        "o_liberty-1943": ("A LIBERTY SHIP'S BOW BEFORE HER LAUNCH · BALTIMORE, 1943",
                           "ARTHUR S. SIEGEL · OFFICE OF WAR INFORMATION · LIBRARY OF CONGRESS"),
        "o_gibbs-detail-1924": ("WILLIAM FRANCIS GIBBS, CENTRE · 1924", "HARRIS & EWING · LIBRARY OF CONGRESS"),
        "o_name-2012": ("HER NAME, STILL ON HER HULL · PIER 82 · JANUARY 2012", HAER),
        "o_hull-2012": ("HER BOW · PIER 82, PHILADELPHIA · JANUARY 2012", HAER),
        "o_funnels-detail-2012": ("HER FUNNELS · PIER 82 · JANUARY 2012", HAER),
        "o_pier-2012": ("PIER 82, PHILADELPHIA · JANUARY 2012", HAER),
        "o_restaurant-detail-2012": ("THE FIRST-CLASS RESTAURANT, STRIPPED · 2012", HAER),
        "o_nyc-detail-1964": ("NEW YORK · NOVEMBER 1964", "ANGELO RIZZUTO · LIBRARY OF CONGRESS"),
        "o_lounge2-1953": ("THE OBSERVATION LOUNGE", GOTT),
        "o_ballroom2-1953": ("THE BALLROOM", GOTT),
        "o_cabin-cocktail-1953": ("THE CABIN-CLASS COCKTAIL ROOM", GOTT),
        "o_suite-m69-1953": ("SUITE M69", GOTT),
        "o_stateroom-s71-1953": ("STATEROOM S71", GOTT),
        "o_suite-u78-1953": ("SUITE U78", GOTT),
        "o_writing-1953": ("THE CABIN-CLASS WRITING ROOM", GOTT),
        "o_cocktail-1953": ("THE COCKTAIL ROOM", GOTT),
    }
    for name, (a, b) in labels.items():
        put(tab(a, b), f"overlays/{name}.png", rgb=False)
    put(lower_third("Last Sounding", "SUBSCRIBE · SHIPS AND THE SEA, FROM THE REAL RECORDS"),
        "overlays/o06_subscribe.png", rgb=False)
    put(lower_third("Like the film", "IF YOU THINK MORE PEOPLE SHOULD KNOW HER STORY"), "overlays/o09_like.png",
        rgb=False)

    # 01
    put(dark(["SS United States"], "1952–2026"), "cards/c01_name.png")
    for k in range(4):
        put(title_card(k), f"cards/c01_title_{k}.png")

    # 02
    put(typed("I studied engineering at night out of books. That's the way to really learn things—by yourself.",
              "WILLIAM FRANCIS GIBBS", "AS QUOTED IN HARVARD MAGAZINE, 2012"), "cards/c02_quote-gibbs.png")
    put(stack([("kicker", "1922"), ("head_s", "William and Frederic Gibbs start their own firm"), ("rule",),
               ("sub", "IT BECAME GIBBS & COX")]), "cards/c02_firm.png")
    put(stack([("kicker", "THE SECOND WORLD WAR"), ("head_s", "Destroyers · landing ships · tankers · Liberty ships"),
               ("rule",), ("sub", "THOUSANDS OF AMERICAN SHIPS, DRAWN BY HIS FIRM")]), "cards/c02_wartime.png")
    put(stack([("kicker", "THE SHIP HE REALLY WANTED"), ("head", "A liner")]), "cards/c02_liner.png")
    put(stack([("kicker", "THE FIRST THING THAT SHAPED HER"), ("head", "Fire"), ("rule",),
               ("sub", "MORRO CASTLE, 1934 · NORMANDIE, 1942")]), "cards/c02_fire.png")
    put(figure("ALUMINUM, NOT STEEL, FOR HER UPPER STRUCTURE AND FUNNELS", "8,000–10,000 tons", "SAVED",
               "ESTIMATE OF THE U.S. MARITIME ADMINISTRATION"), "cards/c02_aluminum.png")
    put(stack([("kicker", "THE SECOND THING THAT SHAPED HER"), ("head", "The Cold War"), ("rule",),
               ("sub", "ABOUT $79 MILLION · THE GOVERNMENT PAID MORE THAN TWO-THIRDS")]), "cards/c02_cold-war.png")
    put(figure("IF WAR CAME", "14,000–15,000 troops", "10,000 MILES WITHOUT STOPPING FOR FUEL",
               "MARINE LINK · U.S. NAVAL INSTITUTE PROCEEDINGS, MARCH 1970"), "cards/c02_troopship.png")

    # 03
    put(dark(["10 June 1952"], "FULL-POWER TRIAL · THE RESULT KEPT SECRET"), "cards/c03_trial.png")
    put(figure("HER TRIAL RUN · 10 JUNE 1952", "38+", "A LITTLE OVER 38 KNOTS · ABOUT 44 MILES AN HOUR"),
        "cards/c03_38-knots.png")
    put(stack([("kicker", "ONE KNOT"), ("head_s", "One nautical mile an hour"), ("rule",),
               ("sub", "THE WAY SPEED IS MEASURED AT SEA")]), "cards/c03_knot.png")
    put(stack([("kicker", "YOU MAY HEAR"), ("head", "43 knots? 45?"), ("rule",),
               ("sub", "CLAIMS THE RECORDS WE COULD CHECK DON’T PROVE")]), "cards/c03_claims.png")
    put(stack([("kicker", "A TROOPSHIP IN RESERVE"), ("head_s", "Her war never came")]), "cards/c03_no-war.png")
    put(stack([("kicker", "LATE NOVEMBER 1952"), ("head_s", "Norfolk Naval Shipyard · Dry Dock No. 8"), ("rule",),
               ("sub", "PROPELLERS OFF AND CHECKED · HULL LOOKED OVER"),
               ("note", "FROM THE SHIPYARD’S OWN HISTORY")]), "cards/c03_dry-dock.png")
    put(stack([("kicker", "BUT FIRST"), ("head_s", "The voyage that made her famous")]), "cards/c03_but-first.png")

    # 04
    put(stack([("kicker", "HER CAPTAIN"), ("head", "Harry Manning"), ("rule",),
               ("sub", "BORN IN GERMANY, 1897 · NAVIGATOR FOR AMELIA EARHART, 1937")]), "cards/c04_manning.png")
    put(stack([("kicker", "THE BLUE RIBAND"), ("head_s", "The unofficial title for the fastest Atlantic crossing"),
               ("rule",), ("sub", "FOR YEARS HELD BY EUROPEAN LINERS · ABOVE ALL, QUEEN MARY")]),
        "cards/c04_blue-riband.png")
    put(figure("EASTBOUND · JULY 1952", "3 days, 10 hours, 40 minutes",
               "ABOUT TEN HOURS FASTER THAN QUEEN MARY’S 1938 RECORD",
               "THE FIRST AMERICAN SHIP TO HOLD THE BLUE RIBAND IN ABOUT 100 YEARS"), "cards/c04_eastbound.png")
    put(typed_list(["18 July 1952", "Ticker-tape parade, Broadway",
                    "Commodore Harry Manning and the crew of the SS United States"],
                   "NEW YORK’S HONOUR FOR ITS HEROES"), "cards/c04_parade.png")
    put(stack([("kicker", "1952"), ("head", "The record still stands")]), "cards/c04_still-stands.png")
    put(stack([("kicker", "1990 · THE ARGUMENT"), ("head_s", "A new high-speed catamaran ferry crossed faster"),
               ("rule",), ("sub", "ON ITS DELIVERY TRIP · NO PAYING PASSENGERS ON BOARD")]), "cards/c04_1990.png")
    put(stack([("x",), ("kicker", "AMONG OCEAN LINERS"), ("head_s", "Still the fastest ever built")]),
        "cards/c04_fastest.png")

    # 05
    put(typed_list(["About 1,900 passengers", "About 900 crew", "Three classes: First · Cabin · Tourist"],
                   "SS UNITED STATES · 1952–1969"), "cards/c05_capacity.png")
    put(typed_list(["Harry S. Truman", "Dwight D. Eisenhower", "Senator John F. Kennedy, 1955",
                    "Bill Clinton, 1968, on his way to Oxford", "Marilyn Monroe", "Salvador Dalí"],
                   "SOME OF HER PASSENGERS"), "cards/c05_passengers.png")
    put(figure("BY 1970 · U.S. NAVAL INSTITUTE PROCEEDINGS", "900,000+", "PASSENGERS HAD TRAVELLED ON HER"),
        "cards/c05_900k.png")
    put(stack([("kicker", "OCTOBER 1958"), ("head_s", "Jet airliners begin carrying passengers across the Atlantic"),
               ("rule",), ("sub", "THREE AND A HALF DAYS BY SEA · A FEW HOURS BY AIR")]), "cards/c05_jets.png")
    put(stack([("kicker", "THE 1960s"), ("head_s", "Fewer passengers. Higher costs."), ("rule",),
               ("sub", "CREW WAGES · FUEL · STRIKES")]), "cards/c05_costs.png")
    put(stack([("kicker", "BY THE END OF THE 1960s"), ("head_s", "United States Lines was losing money on her")]),
        "cards/c05_losing.png")

    # 06
    put(stack([("kicker", "NOVEMBER 1969"), ("head_s", "Newport News"), ("rule",), ("sub", "HER USUAL YEARLY OVERHAUL")]),
        "cards/c06_overhaul.png")
    put(typed("abruptly and permanently", "U.S. NAVAL INSTITUTE PROCEEDINGS", "MARCH 1970"),
        "cards/c06_quote-abruptly.png")
    put(stack([("kicker", "JUNE 1970"), ("head_s", "Norfolk, Virginia"), ("rule",),
               ("sub", "1973: PASSED TO THE MARITIME ADMINISTRATION · STILL A RESERVE TROOPSHIP, ON PAPER")]),
        "cards/c06_norfolk.png")
    put(stack([("kicker", "1978"), ("head_s", "No further military value"), ("rule",),
               ("sub", "THE GOVERNMENT PUTS HER UP FOR SALE")]), "cards/c06_1978.png")
    put(stack([("x",), ("head", "William Francis Gibbs"), ("italic", "1886–1967"), ("rule",),
               ("sub", "HE DIED TWO YEARS BEFORE HIS SHIP WAS TAKEN OUT OF SERVICE")]), "cards/c06_gibbs.png")

    # 07
    put(typed_list(["October 1984 · Norfolk, Virginia", "Her furniture and fittings sold at auction",
                    "Thousands of lots, from chairs to artwork"], "UPI · MARITIME REPORTER"), "cards/c07_auction.png")
    put(stack([("kicker", "WHAT WAS LEFT INSIDE HER"), ("head", "Asbestos"), ("rule",),
               ("sub", "A FIREPROOF MATERIAL, BY THEN KNOWN TO BE DANGEROUS")]), "cards/c07_asbestos.png")
    put(stack([("kicker", "2003"), ("head_s", "Norwegian Cruise Line buys her"), ("rule",),
               ("sub", "A PLAN FOR CRUISES AROUND HAWAII · THE COST PROVED TOO GREAT")]), "cards/c07_ncl.png")
    put(stack([("kicker", "2009"), ("head_s", "Her owner takes bids from scrapyards")]), "cards/c07_scrap.png")

    # 08
    put(figure("FEBRUARY 2011 · SOLD TO THE SS UNITED STATES CONSERVANCY", "$3 million",
               "A SCRAPYARD HAD OFFERED NEARLY $6 MILLION", "THE MONEY GIVEN BY GERRY LENFEST"), "cards/c08_3m.png")
    put(stack([("kicker", "THE CONSERVANCY’S PRESIDENT AND CO-FOUNDER"), ("head", "Susan Gibbs"), ("rule",),
               ("sub", "GRANDDAUGHTER OF THE MAN WHO DESIGNED HER")]), "cards/c08_susan-gibbs.png")
    put(stack([("kicker", "FEBRUARY 2016"), ("head_s", "A cruise line agrees to bring her back to sea"), ("rule",),
               ("sub", "AUGUST 2016: PLAN CANCELLED"), ("note", "CONSERVANCY · MARITIME EXECUTIVE")]),
        "cards/c08_crystal.png")
    put(figure("AUGUST 2021 · PIER 82", "$850 to $1,700", "A DAY · HER RENT DOUBLED"), "cards/c08_rent.png")
    put(stack([("kicker", "JUNE 2024 · A FEDERAL COURT"), ("head_s", "No higher rent, but the lease can end"),
               ("rule",), ("sub", "SHE MUST LEAVE PIER 82 BY SEPTEMBER")]), "cards/c08_court.png")
    put(stack([("kicker", "WITH NOWHERE TO GO"), ("head_s", "Scrapped, or taken in one piece?")]),
        "cards/c08_choice.png")
    put(figure("OKALOOSA COUNTY, FLORIDA", "$1 million", "TO SINK HER AS AN ARTIFICIAL REEF",
               "OCTOBER 2024 · AND A MUSEUM ABOUT HER IN THE COUNTY"), "cards/c08_county.png")

    # 09
    put(typed("may not have suitable stability for the intended transit", "U.S. COAST GUARD · DECEMBER 2024",
              "AS REPORTED BY THE ASSOCIATED PRESS"), "cards/c09_quote-coast-guard.png")
    put(stack([("kicker", "JANUARY 2025"), ("head_s", "Tests accepted. More questions."), ("rule",),
               ("sub", "DEPARTURE DATES CAME AND WENT")]), "cards/c09_tests.png")
    put(stack([("kicker", "MOBILE, ALABAMA"), ("head_s", "An artificial reef has to be clean"), ("rule",),
               ("sub", "FUEL · OILS · MATERIALS CONTAINING PCBs")]), "cards/c09_clean.png")
    put(stack([("kicker", "AUGUST 2025"), ("head_s", "Her funnels are lifted off"), ("rule",),
               ("sub", "EACH ABOUT 65 FEET TALL · KEPT FOR THE MUSEUM")]), "cards/c09_funnels.png")
    put(stack([("kicker", "SUMMER 2026"), ("head_s", "Cleaning finished"), ("rule",),
               ("sub", "LAST STEP: A SIGN-OFF FROM THE U.S. ARMY CORPS OF ENGINEERS")]), "cards/c09_corps.png")
    put(two_sides("IN FEDERAL COURT", "Materials left in the ship could pollute the Gulf and its seafood",
                  "The project meets the standards that apply to it",
                  "6 NOVEMBER 2026 · A FEDERAL JUDGE IN PENSACOLA REFUSES TO STOP THE SINKING",
                  heads=("THE OPPONENTS", "THE COUNTY")), "cards/c09_both-sides.png")

    # 10
    put(stack([("kicker", "PLANNED FOR 12 NOVEMBER"), ("head_s", "Moved a day earlier"), ("rule",),
               ("sub", "STRONG WINDS WERE FORECAST")]), "cards/c10_moved.png")
    put(stack([("kicker", "PLANNED"), ("head_s", "Holes cut in chosen places"), ("rule",),
               ("sub", "SO SHE FLOODS AS PREDICTED · SO FISH CAN SWIM THROUGH")]), "cards/c10_holes.png")
    put(stack([("kicker", "NO EXPLOSIVES"), ("head_s", "Her own valves let the sea in"), ("rule",),
               ("sub", "11 NOVEMBER · EXTRA TANKS FILLED FIRST · A DELAY WITH A VALVE")]), "cards/c10_valves.png")
    put(depth_diagram(), "cards/c10_depth.png")
    put(stack([("kicker", "BY LENGTH"), ("head_s", "The largest artificial reef in the world"), ("rule",),
               ("sub", "THE FIRST DIVE BOATS WENT OUT WITHIN TWO DAYS")]), "cards/c10_largest.png")
    put(stack([("kicker", "17 MAY 2006"), ("head_s", "The Navy sinks the aircraft carrier Oriskany as a reef"),
               ("rule",), ("sub", "ABOUT 22 NAUTICAL MILES OFF PENSACOLA")]), "cards/c10_oriskany.png")
    put(lengths(), "cards/c10_lengths.png")
    put(stack([("kicker", "FLORIDA’S ARTIFICIAL REEFS"), ("head_s", "Old ships and concrete, sunk on purpose"),
               ("rule",), ("sub", "SOMEWHERE FOR FISH TO LIVE · SOMEWHERE FOR DIVERS AND FISHERMEN TO GO")]),
        "cards/c10_florida.png")
    put(figure("OKALOOSA COUNTY · THE WHOLE PROJECT", "About $13 million",
               "BUYING · CLEANING · TOWING · SINKING · THE MUSEUM"), "cards/c10_13m.png")
    put(stack([("kicker", "IN THE END"), ("head_s", "Not saving her or sinking her"),
               ("italic", "but sinking her, or scrapping her")]), "cards/c10_choice.png")
    put(stack([("kicker", "KEPT FOR THE MUSEUM"), ("head_s", "Her funnels · her mast · her propellers")]),
        "cards/c10_museum.png")
    put(two_sides("TWO VIEWS", "A sad end for the fastest liner ever built",
                  "The only end that kept her in one piece"), "cards/c10_views.png")
    put(dark(["11 November 2026"], "HER LAST SOUNDING · 180 FEET"), "cards/c10_last.png")


if __name__ == "__main__":
    build(sys.argv[1])
