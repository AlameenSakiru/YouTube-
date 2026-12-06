# Edit settings for video 10, read by tools/edit/build.py (VIDEO=video-10).
# A new look for the channel (not video 9's dive log, not the case file of videos 3 to 8): the SURVEY CHART.
# Graphics read like a hydrographic chart and a sonar screen: thin light headlines (Inter Display Light),
# mono data (JetBrains Mono), quotes in a book serif (Bitstream Charter), on chart-dark blue, with one accent:
# the bronze of a side-scan sonar picture. Chapter titles sit low in the middle over a sounding line,
# source tags sit bottom right, and the channel name sits top right.
GFX_SET = 'video10'
PALETTE = None          # video10.py carries its own colours
FORMAT = 'survey'
GRADE = 'moody'
XFADE = 0.45
CAPTIONS = False        # no burned-in captions: the .srt gives viewers YouTube's own captions
LT_POS = 'bottom'
WM_POS = 'top'
ACC, ACC2 = (0.93, 0.66, 0.36), (0.80, 0.88, 0.92)     # sonar bronze, chart white
END_CARD = 20.0         # the longest end screen YouTube allows

# The voice in voice/01.mp3 to 12.mp3 is the recording slowed by 4% (voice/README.md). These pauses add the rest.
CHAPTERS = {
    2: 'Shipwreck Alley', 3: 'The Ohio', 4: '12:30 a.m.', 5: 'The collision', 6: 'Out of sight',
    7: 'The queen of the lake schooners', 8: '100 square miles', 9: 'Why they stand', 10: 'The search box',
    11: 'The stern', 12: 'The rope',
}
CHAPTER_SKIP = set()

# dramatic pauses: (section, words that end the line, extra seconds)
PAUSES = [
    (1, 'should not look like this', 0.8), (1, 'sitting upright on the bottom', 0.5), (1, 'she sank in eighteen ninety four', 1.0),
    (1, 'nobody knew where she was', 0.8), (1, "and she didn't go down alone", 0.8), (1, 'found one more thing', 0.8),
    (1, 'never came home', 1.0),
    (2, 'shipwreck alley', 0.8), (2, 'begins with a rope', 1.0), (2, 'at the very end of the line', 1.0),
    (3, 'toward them', 1.0),
    (4, "the kershaw's engine failed", 0.8), (4, 'made a decision', 0.8), (4, 'they cut the ironton loose', 1.2),
    (4, 'came another ship', 1.2),
    (5, 'it was the ohio', 0.8), (5, 'it was too late', 0.8), (5, 'everyone on the ohio survived', 1.0),
    (5, 'drifted away into the dark', 1.0),
    (6, 'then the ironton sank', 1.2), (6, 'i swam to where he was', 0.8), (6, 'her captain among them', 1.5),
    (6, 'nobody knew where the ironton was', 1.0),
    (7, 'who really won', 0.6), (7, 'every one of them was saved', 0.8), (7, 'nobody knew where the ironton was', 1.0),
    (8, 'they found two lost ships', 0.6), (8, 'was the ohio', 1.0), (8, 'how is that even possible', 1.0),
    (9, 'completely covered', 0.8), (9, 'no sign of the ironton', 1.2),
    (10, 'large part of the box nothing', 1.2), (10, 'the shape of a shipwreck', 1.0), (10, 'the ironton had been found', 1.2),
    (10, 'together again', 1.0),
    (11, 'are illustrations', 0.6), (11, 'it found her lifeboat', 1.2), (11, 'still there', 1.5), (11, 'still tied to the ship', 1.5),
    (11, 'taking the yawl with her', 1.2), (11, 'could have saved five men', 1.5),
    (12, 'would you have cut the rope', 1.2),
]

# source tags on pictures (bottom right), keyed by image number, or by cue for reused pictures
LOWER_THIRDS = {
    1: ('Illustration', "Not NOAA's footage. The real footage is linked below"),
    8: ('Illustration', "The Ohio, drawn from NOAA's descriptions"),
    15: ('Illustration', 'Styled as an 1890s photograph. Not a real one'),
    26: ('Reconstruction', 'No photographs exist of that night'),
    59: ('Illustration', 'Not the real Denis Sullivan'),
    64: ('Illustration', "The Moonlight's wreck, drawn from descriptions"),
    70: ('Illustration', 'Not the real Choctaw'),
    74: ('Illustration', 'A wreck in the sea, for comparison'),
    77: ('Illustration', 'Not a photograph of the Nordmeer'),
    85: ('Illustration', 'Drawn from descriptions of BEN'),
    'seventy one years after that night': ('Next', 'The Cedarville, 1965'),
}

# camera moves for reused pictures: description keyword -> (focus x, focus y, zoom start, zoom end)
REUSE_FOCUS = [
    ('moonlight under tow again', (0.50, 0.50, 1.18, 1.06)), ('moonlight under full sail again', (0.45, 0.50, 1.10, 1.24)),
    ("the ohio's mast again", (0.50, 0.40, 1.12, 1.26)), ('sharp old timbers', (0.50, 0.55, 1.20, 1.08)),
    ("the ohio's pilothouse again", (0.50, 0.50, 1.08, 1.22)), ('robot camera going down again', (0.50, 0.55, 1.16, 1.04)),
    ('steamer towing schooner barges again', (0.50, 0.50, 1.06, 1.18)), ('the rigging again', (0.50, 0.50, 1.18, 1.32)),
    ('the anchor again', (0.50, 0.55, 1.15, 1.30)), ('the lifeboat again', (0.50, 0.60, 1.10, 1.30)),
    ('the axe and the towline again', (0.50, 0.50, 1.25, 1.12)), ('calm lake huron at dawn again', (0.50, 0.50, 1.04, 1.16)),
    ('from video 7', (0.50, 0.50, 1.15, 1.25)),
]

# what viewers read: spoken words -> shown text (the .srt). Matched on whole words, any case.
DISPLAY = [
    ('eighteen ninety-four', '1894'), ('eighteen seventy-three', '1873'), ('eighteen seventy-four', '1874'),
    ('eighteen eighty', '1880'), ('nineteen oh three', '1903'), ('nineteen fifteen', '1915'), ('nineteen sixty-six', '1966'),
    ('nineteen eighties', '1980s'), ('two thousand three', '2003'), ('two thousand eight', '2008'),
    ('the year two thousand', 'the year 2000'), ('twenty fourteen', '2014'), ('twenty seventeen', '2017'),
    ('twenty nineteen', '2019'), ('twenty twenty-one', '2021'),
    ('the twenty-fifth of September', '25 September'), ('twelve thirty in the morning', '12:30 in the morning'),
    ('a hundred and twenty-five years', '125 years'), ('a hundred and twenty-three years', '123 years'),
    ('a hundred and ninety feet', '190 feet'), ('two hundred feet', '200 feet'), ('two hundred and forty feet', '240 feet'),
    ('three hundred feet', '300 feet'), ('thirty-five feet', '35 feet'), ('twelve feet', '12 feet'), ('twelve-foot', '12-foot'),
    ('a hundred square miles', '100 square miles'), ('hundred square miles', '100 square miles'),
    ('a crew of sixteen', 'a crew of 16'), ('seven miles', '7 miles'), ('number fifteen', 'number 15'),
    ('Seventy-one years', '71 years'),
]

# ambience by picture style: style -> [(keywords or None, (wind, waves, rumble)), ...], first match wins
AMB_RULES = {
    'D': [(None, (0.0, 0.16, 0.45))],                                   # the wrecks, deep in the robot's lights
    'Q': [(None, (0.0, 0.16, 0.42))],                                   # the mussels, deep
    'O': [(None, (0.0, 0.22, 0.30))],                                   # a wreck in the sea
    'N': [(('engine room',), (0.15, 0.20, 0.35)), (('starry sky', 'open dark water'), (0.55, 0.65, 0.0)),
          (None, (0.80, 0.85, 0.0))],                                   # the night of 25 to 26 September 1894
    'Y': [(('storm', 'gale', 'heavy seas', 'dismasted'), (0.85, 0.85, 0.0)), (('newspaper', 'elevator', 'shipyard'), (0.10, 0.12, 0.05)),
          (None, (0.25, 0.40, 0.0))],                                   # the lakes in the 1870s to 1900s
    'L': [(('ice', 'storm waves'), (0.70, 0.75, 0.0)), (('calm', 'dawn', 'sunset', 'clear water'), (0.15, 0.25, 0.0)),
          (None, (0.35, 0.45, 0.0))],                                   # Lake Huron today
    'M': [(('cabin', 'screen'), (0.05, 0.08, 0.10)), (('lowered', 'craned'), (0.25, 0.35, 0.10)), (None, (0.25, 0.35, 0.03))],
    'K': [(None, (0.45, 0.55, 0.0))],                                   # the Nordmeer, 1966 to 1980s
}

# sound: extra hits on graphics (seconds after the graphic starts). Maps and diagrams get a soft ping on their own.
SOUND = dict(
    boom={'G01': [0.3], 'G07': [2.6], 'G92': [0.25]},
    ping={'G59': [0.3], 'G64': [0.4], 'G89': [0.4], 'G63': [1.7], 'G70': [1.7], 'G51': [1.9]},
    click={'G26': [0.3, 0.8, 1.3]},
)
