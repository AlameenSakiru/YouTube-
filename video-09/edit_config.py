# Edit settings for video 9, read by tools/edit/build.py (VIDEO=video-09).
# A new look for the channel: the DIVE LOG (not the case-file template of videos 3 to 8).
GFX_SET = 'video9'
PALETTE = None          # video9.py carries its own colours
FORMAT = 'log'          # dive-log chapter titles (bottom left, serif), small source tags, channel name top left
GRADE = 'moody'
XFADE = 0.40
CAPTIONS = False        # no burned-in captions: the .srt gives viewers YouTube's own captions
LT_POS = 'bottom'
WM_POS = 'top'
ACC, ACC2 = (1.0, 0.80, 0.26), (0.74, 0.88, 0.94)     # the submarine's yellow, lamp white-blue

CHAPTERS = {
    2: 'Closer than the Moon', 3: 'Nineteen eighty-five', 4: 'The capsule', 5: 'A crack in the continent',
    6: 'What lives in the dark', 7: 'The zombie fish', 8: 'The robot', 9: 'Thirteen hundred feet',
    10: "What it didn't find", 11: 'Twenty thirty-seven',
}
CHAPTER_SKIP = set()

# dramatic pauses: (section, words that end the line, extra seconds)
PAUSES = [
    (1, 'something made of metal', 0.6), (1, 'twelve of them', 0.5), (1, 'why almost nobody has ever been here', 0.5),
    (2, 'we reached this in nineteen eighty five', 0.6), (2, 'no diver ever has', 0.5),
    (3, 'then its lights found the bottom', 0.6), (3, 'sixteen years after the first footsteps on the moon', 0.8),
    (4, "there's just one problem", 0.4), (4, 'nobody came back', 0.8),
    (5, 'then it stopped', 0.5), (5, 'one hundred and ninety one years', 0.6),
    (6, 'nobody had ever seen one alive in its own home', 0.7),
    (7, 'somebody had to go down and look', 0.7),
    (8, 'and the robot went over the side', 0.6),
    (9, 'the robot moves in', 0.8), (9, "it's a beer can", 0.8),
    (10, 'the dive was over', 0.5), (10, 'than the shore of the lake', 0.8),
    (11, 'there is a beer can', 0.5), (11, 'more questions than answers', 0.6),
]

# source tags on pictures (bottom left), keyed by image number, or by cue for the NASA photographs
LOWER_THIRDS = {
    'people walked on the moon before': ('Photograph: NASA', 'Apollo 11, July 1969'),
    'we reached the moon in nineteen': ('Photograph: NASA', 'The Apollo 11 lunar module, July 1969'),
    'more like the surface of the': ('Photograph: NASA', 'Apollo 11, July 1969'),
    3: ('Illustration', 'Not footage of the real 2026 expedition'),
    4: ('Illustration', 'Nobody has seen the time capsule since the 1980s'),
    11: ('Illustration', 'The Johnson Sea Link II, drawn from its description'),
    45: ('Illustration', 'The kiyi has never been filmed alive in its home'),
    70: ('Illustration', "Drawn from the expedition's description"),
    80: ('Illustration', 'Where the capsule lies is not known'),
}

# camera moves for reused pictures: description keyword -> (focus x, focus y, zoom start, zoom end)
REUSE_FOCUS = [
    ('glint', (0.55, 0.58, 1.20, 1.42)), ('the cylinder on the lake floor', (0.62, 0.62, 1.15, 1.32)),
    ('the 1985 view', (0.50, 0.55, 1.12, 1.24)), ('trout on the measuring board', (0.50, 0.50, 1.10, 1.22)),
    ('the submarine again', (0.50, 0.50, 1.18, 1.06)), ('the robot again', (0.50, 0.50, 1.18, 1.06)),
    ('the sculpins again', (0.50, 0.55, 1.10, 1.20)), ('the can again', (0.50, 0.55, 1.25, 1.10)),
    ('the bootprint again', (0.55, 0.45, 1.05, 1.18)), ('from video 8', (0.50, 0.50, 1.15, 1.25)),
]

# what viewers read: spoken words -> shown text (the .srt). Matched on whole words, any case.
DISPLAY = [
    ('thirteen hundred and thirty feet', '1,330 feet'), ('Thirteen hundred feet', '1,300 feet'), ('thirteen hundred feet', '1,300 feet'),
    ('the thirtieth of July', '30 July'), ('the sixth of June', '6 June'), ('the seventh of June', '7 June'),
    ('June of twenty twenty-six', 'June 2026'), ('early December, twenty twenty-six', 'early December 2026'),
    ('nineteen sixty-nine', '1969'), ('nineteen eighty-five', '1985'), ('nineteen eighties', '1980s'),
    ('twenty thirty-seven', '2037'), ('twenty twenty-six', '2026'), ('twenty twenty-five', '2025'),
    ('twenty twenty-four', '2024'), ('twenty fifteen', '2015'),
    ('two hundred and forty thousand miles', '240,000 miles'), ('nearly two hundred and fifty feet', 'nearly 250 feet'),
    ('more than seven hundred feet', 'more than 700 feet'), ('less than five hundred feet', 'less than 500 feet'),
    ('about thirty-five miles', 'about 35 miles'), ('Thirty-five miles', '35 miles'), ('thirty-five miles', '35 miles'),
    ('forty times', '40 times'), ('thirty-nine degrees', '39 degrees'), ('three hundred feet', '300 feet'),
    ('twenty-two feet', '22 feet'), ('five feet across', '5 feet across'), ('three feet deep', '3 feet deep'),
    ('one hundred and fifty', '150'), ('forty-fifth parallel', '45th parallel'),
    ('one point one billion years', '1.1 billion years'), ('twelve hundred miles', '1,200 miles'),
    ('six hundred and sixty feet', '660 feet'), ('one hundred and ninety-one years', '191 years'),
    ('seven hundred and fifty meters', '750 meters'), ('twenty-four hundred feet', '2,400 feet'), ('twenty knots', '20 knots'),
    ('three hundred and thirty feet', '330 feet'), ('nine hundred and twenty feet', '920 feet'),
    ('eleven hundred and fifty feet', '1,150 feet'), ('forty-five minutes', '45 minutes'),
    ('an hour and fifteen minutes', 'an hour and 15 minutes'), ('three in every hundred', '3 in every 100'),
    ('twenty in every hundred', '20 in every 100'), ('twenty miles long', '20 miles long'), ('nearly twenty miles', 'nearly 20 miles'),
    ('Twelve of them', '12 of them'), ('forty years', '40 years'), ('Sixteen years', '16 years'), ('sixteen years', '16 years'),
    ('eleven years', '11 years'), ('twenty years', '20 years'),
]

# ambience by picture style: style -> [(keywords or None, (wind, waves, rumble)), ...], first match wins
AMB_RULES = {
    'D': [(None, (0.0, 0.18, 0.45))],                                   # the bottom, in the robot's lights
    'U': [(None, (0.0, 0.18, 0.45))],                                   # the bottom in 1985
    'A': [(None, (0.0, 0.16, 0.40))],                                   # the animals of the deep
    'B': [(('fog',), (0.20, 0.35, 0.0)), (('wind', 'whitecaps'), (0.70, 0.75, 0.0)), (('cabin', 'screen'), (0.08, 0.10, 0.10)),
          (None, (0.30, 0.45, 0.0))],                                   # Lake Superior today
    'E': [(('under', 'sinking', 'diver'), (0.0, 0.25, 0.35)), (None, (0.30, 0.45, 0.05))],   # 1985 on deck
    'T': [(('lake floor',), (0.0, 0.18, 0.45)), (None, (0.02, 0.0, 0.02))],                   # the capsule, indoors
    'N': [(None, (0.35, 0.55, 0.0))],                                   # fisheries boat
    'M': [(None, (0.0, 0.0, 0.04))],                                    # the Moon: near silence
    'R': [(None, (0.25, 0.0, 0.55))],                                   # the rift
    'I': [(None, (0.55, 0.40, 0.20))],                                  # the ice
    'O': [(None, (0.04, 0.0, 0.04))],                                   # a 1930s hangar
}

# sound: extra hits on graphics (seconds after the graphic starts)
SOUND = dict(
    boom={'G14': [0.9], 'G24': [0.2], 'G49': [0.2], 'G73': [0.2]},
    ping={'G01': [0.3], 'G06': [2.0], 'G23': [0.2], 'G63': [1.2], 'G66': [0.3]},
    click={'G69': [0.45], 'G70': [0.45], 'G71': [0.45]},
)
