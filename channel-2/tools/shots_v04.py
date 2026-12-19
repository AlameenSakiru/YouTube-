"""Shot table for Last Sounding video 04 (the Java Sea warships), used by assemble_video.py --video=video-04.

Each entry: (a piece of the script's "> VISUAL:" note, [frames]). The first
entry whose piece appears in a note is used. Every note in this script starts
with its own key ("01a ·", "01b ·" ...), so the keys here are those.
Frames:
  C(name, overlay)  a card or drawing from video-04/images/made/cards/
  Mp(name)          a chart from video-04/images/made/maps/
  M(path)           a clip from video-04/images/made/motion/
  A(file, desc, ov) a photo from video-04/images/archive/
Every picture is channel-made, except one public-domain U.S. Navy photo of
USS Houston (NHHC NH 53586). No third-party footage or photos.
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


HOUSTON = A("nh53586.jpg", "USS Houston, 1930s (U.S. Navy photo, NHHC NH 53586)", "o08_houston")

OPEN_CARD = False  # open on the sounding line and the voice at once; chapter 01 has no card

SHOTS = [
    # 01
    ("01a ·", [M("motion/v01_sounding-line_10s.mp4")]),
    ("01b ·", [C("c01_de-ruyter-profile"), C("c01_66-years")]),
    ("01c ·", [C("c01_nov-2016"), C("c01_theo-81")]),
    ("01d ·", [C("c04_seabed-hull")]),
    ("01e ·", [C("c01_sonar-groove")]),
    ("01f ·", [C("c01_wasnt-there")]),
    ("01g ·", [C("c01_seabed-dashed"), C("c01_three-ships")]),
    ("01h ·", [C("c01_5-15-dutch")]),
    ("01i ·", [C("c10_seabed-empty"), C("c01_rope")]),
    ("01j ·", [M("motion/v00_sting_3s.mp4"), C("c01_title_1"), C("c01_title_2"), C("c01_title_3")]),
    # 02
    ("02a ·", [Mp("m01_java-sea")]),
    ("02a+ ·", [C("c02_sites-records")]),
    ("02b ·", [C("c02_sites-swapped"), C("c02_sites-gone")]),
    ("02c ·", [Mp("m01_jakarta"), C("c02_jakarta"), C("c02_certainly"), C("c02_signs")]),
    ("02d ·", [C("c02_not-wrong")]),
    ("02d+ ·", [C("c01_theo-81")]),
    # 03
    ("03a ·", [Mp("m01_java-sea")]),
    ("03b ·", [Mp("m02_battle_a")]),
    ("03c ·", [Mp("m02_battle_b"), C("c03_lost"), C("c03_doorman-lost")]),
    ("03d ·", [C("c03_915"), C("c03_toll")]),
    ("03e ·", [C("c03_crews")]),
    ("03f ·", [C("c03_theo-6")]),
    ("03g ·", [C("c04_seabed-hull"), C("c03_headline")]),
    ("03h ·", [C("c03_fund"), C("c01_nov-2016"), C("c03_first-last")]),
    # 04
    ("04a ·", [C("c04_sidescan")]),
    ("04b ·", [C("c04_found-2002"), C("c04_sonar-ship")]),
    ("04c ·", [C("c04_depth")]),
    ("04d ·", [C("c04_scale")]),
    ("04e ·", [C("c04_small-things")]),
    ("04f ·", [C("c04_2008-survey"), C("c04_seabed-hull")]),
    ("04g ·", [C("c04_there-gone")]),
    ("04h ·", [C("c04_porthole")]),
    ("04h+ ·", [C("c01_seabed-dashed")]),
    # 05
    ("05a ·", [C("c05_objects"), C("c05_museum")]),
    ("05b ·", [C("c05_joint"), C("c05_survey")]),
    ("05c ·", [C("c05_fifth")]),
    ("05d ·", [C("c05_scene")]),
    ("05e ·", [C("c05_found")]),
    ("05f ·", [C("c05_rope-plate")]),
    ("05g ·", [C("c05_two-readings")]),
    ("05h ·", [C("c01_rope")]),
    ("05h+ ·", [C("c01_title_2")]),
    # 06
    ("06a ·", [C("c01_de-ruyter-profile")]),
    ("06b ·", [C("c06_dont-raise")]),
    ("06c ·", [C("c06_method-dutch"), C("c06_step-1"), C("c06_step-2")]),
    ("06d ·", [C("c06_step-3"), C("c06_step-4")]),
    ("06e ·", [C("c06_experts")]),
    ("06f ·", [C("c06_nobody-filmed")]),
    ("06g ·", [Mp("m03_malaysia_b"), Mp("m03_malaysia_a")]),
    ("06h ·", [C("c06_grab-ship"), C("c06_shells")]),
    ("06i ·", [C("c06_again")]),
    ("06j ·", [C("c06_not-linked")]),
    ("06j+ ·", [C("c06_why")]),
    # 07
    ("07a ·", [C("c07_metals")]),
    ("07b ·", [C("c07_weight")]),
    ("07c ·", [C("c09_announced"), C("c07_iron-steel")]),
    ("07d ·", [C("c07_lbs"), C("c07_study")]),
    ("07e ·", [C("c07_radiation")]),
    ("07f ·", [C("c07_no-evidence")]),
    ("07g ·", [C("c07_honest")]),
    # 08
    ("08a ·", [Mp("m04_region_a")]),
    ("08b ·", [Mp("m04_region_b"), C("c08_exeter")]),
    ("08c ·", [C("c08_hole"), C("c08_british")]),
    ("08d ·", [C("c08_uk")]),
    ("08e ·", [Mp("m04_region_b"), C("c08_perch")]),
    ("08f ·", [Mp("m04_region_c"), Mp("m05_banten-bay"), C("c08_perth")]),
    ("08g ·", [Mp("m04_region_d"), C("c08_submarines")]),
    ("08h ·", [HOUSTON, C("c08_houston")]),
    ("08h+ ·", [C("c01_title_3")]),
    # 09
    ("09a ·", [C("c09_question")]),
    ("09b ·", [C("c09_announced")]),
    ("09c ·", [C("c09_offence")]),
    ("09d ·", [C("c09_indonesia")]),
    ("09e ·", [C("c09_letter"), C("c09_5-15")]),
    ("09f ·", [C("c09_chart")]),
    ("09g ·", [C("c09_method-people")]),
    ("09h ·", [C("c09_convicted")]),
    ("09i ·", [C("c09_honest"), C("c09_never")]),
    # 10
    ("10a ·", [C("c10_85")]),
    ("10b ·", [C("c10_seabed-empty")]),
    ("10c ·", [C("c01_sonar-groove")]),
    ("10d ·", [C("c10_sad")]),
    ("10e ·", [C("c10_quote")]),
    ("10f ·", [C("c01_de-ruyter-profile"), C("c01_seabed-dashed")]),
    ("10g ·", [C("c10_left-1"), C("c10_left-2"), C("c10_left-3"), C("c10_left-4")]),
    ("10h ·", [C("c10_dont-lift")]),
    ("10i ·", [C("c10_seabed-x")]),
    ("10j ·", [C("c10_seabed-empty")]),
    ("10k ·", [C("c10_comments")]),
    ("10k+ ·", [C("c10_subscribe")]),
    ("10l ·", [("endscreen", None, None)]),
]

STAND_INS = {}

MAX_SCALE = None
LAST_PAUSE_GAP = 3.0
END_TITLE = "No. 04 · THE JAVA SEA WARSHIPS"
END_BOX = "No. 02 · USS HOUSTON"
END_LINE = "IN THE COMMENTS: HAD YOU HEARD OF THE BATTLE OF THE JAVA SEA BEFORE THIS FILM?"
