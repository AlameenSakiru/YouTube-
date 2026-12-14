"""Title cards, text cards and overlays for Last Sounding video 02 (USS Houston).

usage: python3 make_cards_v02.py OUT_DIR
Same house style as make_cards.py. Quotes on typewritten slips are quoted
exactly from the records named under them (see the script's fact check).
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ls_style import (W, H, INK, OX, MUTED, PANEL, SERIF, ITALIC, COND, COND_M,
                      font, paper, frame, draw_text, text_width, wrap, cap_height, sounding_x, save)
import make_cards as mc
from make_cards import stack, quote_card, tab, lower_third

MONO = "FreeMono.ttf"
NIGHT = (14, 22, 30)
PALE = (236, 228, 210)

SECTIONS = [
    ("01", "10 JUNE 2014", "Someone had been there first"),
    ("02", "JUNE 1930", "A flagship"),
    ("03", "4 FEBRUARY 1942", "Under the bombs"),
    ("04", "27 FEBRUARY 1942", "The Java Sea"),
    ("05", "28 FEBRUARY 1942", "Sunda Strait"),
    ("06", "1943", "Nothing further has been heard"),
    ("07", "2013", "Never really lost"),
    ("08", "13 JUNE 2014", "What the Navy found"),
    ("09", "NOVEMBER 2016", "The other wrecks"),
    ("10", "NOVEMBER 2026", "Still standing watch"),
]


def slug(s):
    return "".join(c if c.isalnum() else "-" for c in s.lower()).strip("-").replace("--", "-")


def typed(quote, source, note=None):
    """A typewritten slip on chart paper: for words quoted from Navy records."""
    img = mc.base()
    d = ImageDraw.Draw(img)
    size = 112
    while True:
        f = font(MONO, size)
        lines = wrap("“" + quote + "”", f, 2240)
        if len(lines) * size * 1.35 < 1050 or size < 64:
            break
        size -= 6
    lh = int(size * 1.35)
    box_h = len(lines) * lh + 520
    x0, x1 = 520, W - 520
    y0 = (H - box_h) // 2
    sh = Image.new("L", (W, H), 0)
    ImageDraw.Draw(sh).rectangle([x0 + 30, y0 + 40, x1 + 30, y0 + box_h + 40], fill=70)
    sh = sh.filter(ImageFilter.GaussianBlur(30))
    img.paste((60, 50, 40), (0, 0), sh)
    d = ImageDraw.Draw(img)
    d.rectangle([x0, y0, x1, y0 + box_h], fill=(246, 241, 229), outline=MUTED, width=3)
    for k in range(y0 + 150, y0 + box_h - 60, lh):
        d.line([(x0 + 60, k + 24), (x1 - 60, k + 24)], fill=(214, 222, 228), width=2)
    y = y0 + 150 + int(size * 0.2)
    for i, ln in enumerate(lines):
        draw_text(d, x0 + 260 - (f.getlength("“") if i == 0 else 0), y + i * lh, ln, f, (34, 32, 30))
    yb = y0 + box_h - 200
    d.rectangle([x0 + 260, yb - 20, x0 + 500, yb - 10], fill=OX)
    draw_text(d, x0 + 260, yb + 70, source, font(COND, 62), INK, tracking=10)
    if note:
        draw_text(d, x0 + 260, yb + 150, note, font(COND_M, 50), MUTED, tracking=6)
    return img


def dark(lines, sub=None):
    """Black card, white serif."""
    img = Image.new("RGB", (W, H), NIGHT)
    d = ImageDraw.Draw(img)
    f = font(SERIF, 170)
    n = len(lines)
    y = H / 2 - (n - 1) * 110 + 50
    for i, ln in enumerate(lines):
        draw_text(d, W / 2, y + i * 220, ln, f, PALE, align="c")
    if sub:
        draw_text(d, W / 2, y + (n - 1) * 220 + 200, sub, font(COND, 66), (170, 160, 140), tracking=14, align="c")
    return img


def checklist(title, groups, shown):
    """Findings appear one by one. groups: list of (heading, [items])."""
    img = mc.base()
    d = ImageDraw.Draw(img)
    fk, fi = font(COND, 70), font(SERIF, 124)
    x, y = 640, 420
    draw_text(d, x, y, title, fk, OX, tracking=16)
    d.rectangle([x, y + 44, x + 300, y + 54], fill=OX)
    y += 230
    k = 0
    for head, items in groups:
        if head:
            if k >= shown:
                break
            draw_text(d, x, y, head, font(COND, 60), MUTED, tracking=12)
            y += 150
        for it in items:
            if k < shown:
                sounding_x(d, x + 40, y - 44, 30, OX, width=11)
                draw_text(d, x + 140, y, it, fi, INK)
            k += 1
            y += 175
    return img


def title_card(n):
    img = mc.base()
    d = ImageDraw.Draw(img)
    sounding_x(d, W / 2, 360, 54, OX, width=18)
    draw_text(d, W / 2, 640, "Last Sounding", font(SERIF, 230), INK, align="c")
    draw_text(d, W / 2, 770, "No. 02 · USS HOUSTON (CA-30)", font(COND, 76), OX, tracking=18, align="c")
    qs = ["Who was she, and how did she end up in Banten Bay?",
          "Why did the Navy spend years not knowing what had happened to her?",
          "Who was taking her apart, and has it stopped?"]
    for i, q in enumerate(qs[:n]):
        y = 1150 + i * 250
        draw_text(d, 560, y, str(i + 1), font(SERIF, 150), OX)
        draw_text(d, 720, y - 10, q, font(SERIF, 92), INK)
    return img


def figure(kicker, big, sub, note=None):
    items = [("kicker", kicker), ("big" if len(big) <= 5 else "head", big), ("rule",), ("sub", sub)]
    if note:
        items.append(("note", note))
    return stack(items)


def toll_card():
    img = mc.base()
    d = ImageDraw.Draw(img)
    draw_text(d, 640, 420, "HOW MANY WERE LOST?", font(COND, 80), OX, tracking=16)
    d.rectangle([640, 466, 940, 476], fill=OX)
    rows = [("“more than seven hundred”", "NAVY NEWS · JUNE 2014"),
            ("“approximately 700”", "NAVY RELEASE · AUGUST 2014"),
            ("“approximately 650”", "NAVY REPORT · AS QUOTED IN 2018"),
            ("“more than 650”", "2026")]
    for i, (q, s) in enumerate(rows):
        y = 760 + i * 300
        draw_text(d, 640, y, q, font(SERIF, 140), INK)
        draw_text(d, 640, y + 90, s, font(COND_M, 56), MUTED, tracking=8)
    draw_text(d, 640, H - 220, "IN THIS FILM: BETWEEN 650 AND 700", font(COND, 66), INK, tracking=12)
    return img


def build(out):
    mc.OUT = out
    put = mc.put

    for n, date, title in SECTIONS:
        put(mc.section_title(date, title), f"cards/c00_section-{n}_{slug(date)}.png")

    # 01
    put(dark(["Banten Bay, Java, Indonesia"], "10 JUNE 2014"), "cards/c01_banten-bay_10-june-2014.png")
    groups = [(None, ["Rows of missing rivets", "Large pieces of hull metal gone", "Most portholes gone"]),
              ("AND THE TOOLS", ["A dredge, weighted down", "A hose line from the surface", "A new hacksaw"])]
    for k in range(1, 7):
        put(checklist("WHAT THE DIVERS FOUND · JUNE 2014", groups, k), f"cards/c01_found_{k}.png")
    put(typed("a new hacksaw, which indicated recent vandalism", "U.S. NAVY REPORT, 2014",
              "AS QUOTED BY STARS AND STRIPES"), "cards/c01_quote-hacksaw.png")
    for k in range(4):
        put(title_card(k), f"cards/c01_title_{k}.png")

    # 02
    put(tab("NEWPORT NEWS, VIRGINIA", "JUNE 1930 · NH 53586"), "overlays/o02_newport-news.png", rgb=False)
    put(stack([("kicker", "1931"), ("head", "CL-30 → CA-30"), ("rule",),
               ("sub", "LIGHT CRUISER, RECLASSIFIED AS A HEAVY CRUISER")]), "cards/c02_cl30-ca30.png")
    put(tab("USS HOUSTON (CA-30)", "EARLY OR MIDDLE 1930s · NH 53588"), "overlays/o02_nh53588.png", rgb=False)
    put(tab("ANTI-AIRCRAFT PRACTICE OFF CHEFOO, CHINA", "1932–33 · NH 53590"), "overlays/o02_chefoo.png",
        rgb=False)
    put(stack([("kicker", "FLAGSHIP"), ("head", "The ship the admiral lives in"), ("rule",),
               ("sub", "HIS STAFF · HIS FLAG · HIS SIGNALS")]), "cards/c02_flagship.png")
    put(tab("OFF SAN DIEGO · OCTOBER 1935", "PRESIDENT ROOSEVELT ABOARD · NH 53582"), "overlays/o02_san-diego.png",
        rgb=False)
    put(stack([("kicker", "PRESIDENT FRANKLIN D. ROOSEVELT ABOARD"), ("head", "1934 · 1935 · 1938 · 1939"),
               ("rule",), ("sub", "FLAGSHIP OF THE U.S. FLEET · SEPTEMBER–DECEMBER 1938")]), "cards/c02_fdr.png")
    put(tab("AT ANCHOR OFF SAN PEDRO, CALIFORNIA", "18 APRIL 1935 · 80-CF-21337-1"), "overlays/o02_san-pedro.png",
        rgb=False)
    put(stack([("kicker", "NOVEMBER 1940"), ("head", "Back to Manila"), ("rule",),
               ("sub", "FLAGSHIP OF THE ASIATIC FLEET, A SECOND TIME")]), "cards/c02_manila-1940.png")
    put(lower_third("Capt. Albert H. Rooks", "U.S. NAVY · ABOUT 1940 · NH 97916"), "overlays/o02_rooks.png",
        rgb=False)

    # 03
    put(stack([("kicker", "4 FEBRUARY 1942"), ("head", "North of Bali")]), "cards/c03_north-of-bali.png")
    put(stack([("kicker", "OFFICE OF NAVAL INTELLIGENCE · COMBAT NARRATIVES"), ("head", "The Java Sea Campaign"),
               ("rule",), ("sub", "THE U.S. NAVY’S OWN ACCOUNT · 1943")]), "cards/c03_oni-1943.png")
    put(tab("TJILATJAP, JAVA · 6 FEBRUARY 1942", "HER COLOURS AT HALF-MAST · NH 82480"),
        "overlays/o03_tjilatjap.png", rgb=False)
    put(stack([("x",), ("head", "The Galloping Ghost of the Java Coast")]), "cards/c03_galloping-ghost.png")

    # 05
    put(stack([("kicker", "FROM HERE TO THE END OF THE BATTLE"), ("head_s", "The survivors’ own account"),
               ("rule",), ("note", "COMPILED BY HOUSTON’S SURVIVING OFFICERS, 1942, AND THEIR STATEMENTS OF 1945"),
               ("note", "U.S. NAVY RECORDS")]), "cards/c05_source.png")
    put(typed("Fight developed into a melee", "HOUSTON’S SURVIVING OFFICERS, 1942"), "cards/c05_quote-melee.png")
    put(dark(["USS Houston (CA-30) · HMAS Perth"], "BANTEN BAY · 1 MARCH 1942"), "cards/c05_memorial.png")
    put(tab("CAPT. ALBERT H. ROOKS", "MEDAL OF HONOR · 4–27 FEBRUARY 1942"), "overlays/o05_rooks-moh.png",
        rgb=False)

    # 06
    put(typed("Nothing further has been heard of the three ships.", "OFFICE OF NAVAL INTELLIGENCE, 1943",
              "THE JAVA SEA CAMPAIGN"), "cards/c06_quote-nothing-further.png")
    put(typed("Nothing further has been heard of the three ships.", "THE NAVY’S OWN HISTORY · 1943"),
        "cards/c06_quote-nothing-further_hold.png")
    put(figure("ABOUT 1,100 ABOARD", "368", "SURVIVED THE SINKING · EVERY ONE CAPTURED", "U.S. NAVY RECORDS"),
        "cards/c06_368.png")
    put(typed("as compiled by the group of surviving officers in Batavia, Java, about 1 June 1942",
              "U.S. NAVY RECORDS, 1945"), "cards/c06_quote-batavia.png")
    put(stack([("kicker", "FROM OCTOBER 1942"), ("head_s", "The Burma–Thailand railway · Japan"), ("rule",),
               ("sub", "ABOUT THREE AND A HALF YEARS AS PRISONERS")]), "cards/c06_prisoners.png")
    put(figure("CALCUTTA · 28 AUGUST – 7 SEPTEMBER 1945", "216", "OF HOUSTON’S SAILORS AND MARINES"),
        "cards/c06_216.png")
    put(typed("rough notes on varied types of paper, which had been hoarded and hidden by officers and men "
              "since 1 March 1942", "U.S. NAVAL LIAISON OFFICER, CALCUTTA", "9 SEPTEMBER 1945"),
        "cards/c06_quote-rough-notes.png")
    put(toll_card(), "cards/c06_how-many.png")
    put(lower_third("Last Sounding", "SUBSCRIBE · LOST SHIPS, TOLD FROM THE RECORDS"),
        "overlays/o06_subscribe.png", rgb=False)
    put(quote_card("still standing watch over Sunda Strait", "THE USS HOUSTON SURVIVORS’ ASSOCIATION"),
        "cards/c06_standing-watch.png")

    # 07
    put(typed("The ship remains sovereign property of the U.S. under customary international law",
              "U.S. NAVY NEWS, 2014"), "cards/c07_quote-sovereign.png")
    put(stack([("kicker", "NEARLY FORTY METRES DOWN"), ("head_s", "A dive site since at least the 1970s"),
               ("rule",), ("sub", "HOUSTON’S BELL AND PERTH’S, BOTH TAKEN")]), "cards/c07_dive-site.png")
    put(stack([("kicker", "2013"), ("head_s", "A trumpet, brought up from Houston"), ("rule",),
               ("sub", "LATER HANDED TO THE U.S. NAVY · NOW HELD BY ITS HISTORY COMMAND")]), "cards/c07_trumpet.png")
    put(stack([("kicker", "FOR YEARS"), ("head_s", "Reports that she was being salvaged for scrap")]),
        "cards/c07_scrap.png")
    put(stack([("kicker", "JUNE 2014"), ("head", "CARAT 2014"), ("rule",),
               ("sub", "AN ANNUAL TRAINING EXERCISE · U.S. AND INDONESIAN NAVIES")]), "cards/c07_carat.png")
    put(tab("ABOARD USNS SAFEGUARD · 11 JUNE 2014", "U.S. NAVY PHOTO · MC3 CHRISTIAN SENYK"),
        "overlays/o07_safeguard.png", rgb=False)

    # 08
    put(stack([("kicker", "USNS SAFEGUARD"), ("head_s", "Mobile Diving and Salvage Unit One"), ("rule",),
               ("sub", "COMPANY 1-5 · WITH INDONESIAN NAVY DIVERS")]), "cards/c08_mdsu1.png")
    put(stack([("kicker", "THE BRIEF"), ("head_s", "Battle damage · how she lies · her debris"), ("rule",),
               ("sub", "HAZARDS: ORDNANCE · FUEL · ANY HUMAN REMAINS")]), "cards/c08_brief.png")
    put(stack([("kicker", "WHAT THEY FOUND"), ("head_s", "Missing rivets"), ("head_s", "Large metal pieces of the hull"),
               ("head_s", "Most portholes gone on the exposed port side")]), "cards/c08_found.png")
    put(typed("The condition of the dredge indicates it has been present on site for some time, while it is still "
              "being weighed down by a rectangular metal frame and what may be an adjacent cinder block, suggesting "
              "its continued use.", "U.S. NAVY REPORT, 2014"), "cards/c08_quote-dredge.png")
    put(typed("any such ordnance must be presumed active", "U.S. NAVY REPORT, 2014"), "cards/c08_quote-ordnance.png")
    put(stack([("kicker", "AUGUST 2014"), ("head_s", "The Navy’s interim findings")]), "cards/c08_interim.png")
    put(figure("FUEL AND DIESEL OIL", "Up to 350,000 gallons", "ABOUT A QUARTER LOST IN BATTLE DAMAGE",
               "U.S. NAVY REPORT, 2014"), "cards/c08_oil.png")
    put(dark(["The divers saw no human remains."]), "cards/c08_black.png")
    put(typed("The operation produced convincing evidence that the wreck of Houston, which serves as the final "
              "resting place for hundreds of sailors, contains potentially live ordnance, is seeping oil and is "
              "also being irreparably damaged by the unauthorized disturbance of the site.",
              "U.S. NAVY FINAL REPORT · NOVEMBER 2014"), "cards/c08_quote-convincing.png")
    put(typed("conclusive evidence of a pattern of unauthorized disturbance", "U.S. NAVY · AUGUST 2014"),
        "cards/c08_quote-conclusive.png")
    put(typed("unknown persons", "U.S. NAVY REPORT, 2014"), "cards/c08_quote-unknown.png")
    put(lower_third("Like the film", "IF YOU THINK MORE PEOPLE SHOULD KNOW THIS STORY"), "overlays/o08_like.png",
        rgb=False)

    # 10
    put(figure("AMBASSADORS FUND FOR CULTURAL PRESERVATION", "$227,000", "INDONESIA AND THE UNITED STATES · TO MID-2028"),
        "cards/c10_afcp.png")
    put(stack([("kicker", "THREE COMMUNITY GROUPS"), ("head_s", "Watching over the wreck from the shore"), ("rule",),
               ("sub", "ON THE ISLANDS AND HARBOURS AROUND THE BAY")]), "cards/c10_groups.png")
    put(stack([("kicker", "EARLY NOVEMBER 2026"), ("head_s", "A plaque on the seabed beside the wreck"), ("rule",),
               ("sub", "AFTER A WREATH-LAYING AT BANDAR BAKAU JAYA HARBOUR")]), "cards/c10_plaque.png")
    put(quote_card("Placing this plaque is a promise that we will protect this war grave and ensure it remains "
                   "respected for generations to come.", "CHIEF WARRANT OFFICER CHET SCHROETER, U.S. NAVY",
                   "AS REPORTED, NOVEMBER 2026"), "cards/c10_quote-schroeter.png")
    put(stack([("kicker", "THE NOVEMBER 2026 ASSESSMENT"), ("head_s", "Results not yet published")]),
        "cards/c10_results.png")
    recap = [("WHO WAS SHE?", "She carried a president, led a fleet, and fought on when it was hopeless"),
             ("WHY DIDN’T THE NAVY KNOW?", "The only witnesses were prisoners, keeping her story on hidden paper"),
             ("WHO WAS TAKING HER APART?", "“Unknown persons”, with a dredge, a hose line and a new hacksaw")]
    for i, (k, h) in enumerate(recap):
        put(stack([("kicker", k), ("head_s", h)]), f"cards/c10_recap_{i + 1}.png")
    put(stack([("x",), ("head_s", "This is a grave"), ("italic", "and the men in it are still standing watch")]),
        "cards/c10_grave.png")
    put(stack([("kicker", "YOUR TURN"),
               ("head_s", "Leave wrecks like Houston as they are, or bring the most important pieces up?"),
               ("rule",), ("sub", "TELL US BELOW · WE READ EVERY COMMENT")]), "cards/c10_comment.png")


if __name__ == "__main__":
    build(sys.argv[1])
