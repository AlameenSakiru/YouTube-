# Edit settings for video 7, read by tools/edit/build.py (VIDEO=video-07).
GFX_SET = 'video7'
PALETTE = 'cedar'       # May 1965 fog: fog greys, grey-green water, fog-lamp amber for the Cedarville
FORMAT = 'casefile'     # dissolves, chapter titles over pictures, colour grade, grain, sound bed
GRADE = 'moody'
XFADE = 0.40            # a little quicker than video 6: tighter pacing
CAPTIONS = True
LT_POS = 'top'
WM_POS = 'top'
ACC, ACC2 = (1.0, 0.63, 0.22), (0.74, 0.86, 0.88)     # fog-lamp amber, fog grey-teal

CHAPTERS = {
    2: 'The Straits', 3: 'Full speed in fog', 4: 'Two plans', 5: 'Run for the beach',
    6: 'The Weissenburg', 7: 'What the wreck shows', 8: 'Three suspects', 9: 'Your verdict',
}
CHAPTER_SKIP = {2, 8, 9}  # these sections open on a graphic or a picture reused from video 4, not a heading

# dramatic pauses: (section, words that end the line, extra seconds)
PAUSES = [
    (1, 'going at full speed', 0.4), (1, "it wasn't the same plan", 0.8), (1, 'were dead', 0.9),
    (1, 'threw that part out', 0.5),
    (2, 'had been through this before', 0.4), (2, 'from rogers city', 0.7),
    (3, 'she kept going at full speed', 0.6), (3, 'hold on to that question', 0.4), (3, 'the topdalsfjord', 0.5),
    (4, "heard the other's plan", 0.6), (4, 'below the waterline', 0.7), (4, 'sent out a mayday', 0.6),
    (5, 'turned him down', 0.6), (5, 'is gone', 0.4), (5, 'rolled over onto her right side and sank', 1.0),
    (5, 'had cost lives', 0.7),
    (6, 'ten were not', 0.9), (6, 'its sailors to the lakes', 0.6),
    (7, "didn't break in two", 0.5), (7, 'setting us straight', 0.4), (7, 'their men were lost', 0.8),
    (8, 'license for a year', 0.4), (8, 'meant as a punishment', 0.5), (8, 'the families stood', 0.5),
    (8, 'did the damage', 0.6),
    (9, 'the men of the cedarville', 0.9),
]

# name captions on the pictures, keyed by image number (the scenes are AI illustrations, so no claim that they
# show the real people or the real ship)
LOWER_THIRDS = {
    1: ('Cedarville', 'Self-unloading freighter · 7 May 1965 · illustration'),
    11: ('Rogers City, Michigan', 'Home of the limestone fleet · illustration'),
    13: ('Carl D. Bradley', 'Lake Michigan · 18 Nov 1958 · illustration'),
    20: ('Weissenburg', 'West German freighter · illustration'),
    21: ('Topdalsfjord', 'Norwegian freighter · illustration'),
    22: ('Capt. Martin Joppich', 'Master of the Cedarville · illustration'),
    45: ('Straits of Mackinac', 'Today'),
    46: ('Cedarville', 'The wreck today · 40 to 110 ft · illustration'),
}

# camera moves for reused pictures: description keyword -> (focus x, focus y, zoom start, zoom end)
REUSE_FOCUS = [
    ('the wreck under water, divers beside her', (0.50, 0.55, 1.15, 1.28)), ("the norwegian ship's bow far off", (0.50, 0.45, 1.20, 1.35)),
    ('the german freighter standing by', (0.55, 0.50, 1.15, 1.28)), ('the captain at the window', (0.50, 0.45, 1.12, 1.25)),
    ('the crack near her middle', (0.50, 0.50, 1.20, 1.35)), ('the cedarville at full speed in fog', (0.50, 0.50, 1.18, 1.32)),
    ('the norwegian bow bursting out of the fog', (0.55, 0.45, 1.15, 1.30)), ('the 1960s courtroom', (0.50, 0.40, 1.10, 1.22)),
    ("the norwegian ship's bow in the fog", (0.50, 0.45, 1.25, 1.40)), ('the collision in the fog', (0.50, 0.50, 1.18, 1.32)),
    ('the courtroom', (0.50, 0.40, 1.15, 1.28)), ("a ship's shape in the fog", (0.50, 0.50, 1.20, 1.35)),
    ('the mackinac bridge at dawn', (0.50, 0.50, 1.04, 1.16)),
    ('the wreck on her side again', (0.40, 0.50, 1.18, 1.32)),
]

# what viewers read: spoken words -> shown text (captions and the .srt). Matched on whole words, any case.
DISPLAY = [
    ('Mackinaw Bridge', 'Mackinac Bridge'), ('Straits of Mackinaw Shipwreck Preserve', 'Straits of Mackinac Shipwreck Preserve'),
    ('Straits of Mackinaw', 'Straits of Mackinac'),
    ('the seventh of May, nineteen sixty-five', 'May 7, 1965'), ('nineteen sixty-five', '1965'),
    ('nineteen fifty-eight', '1958'), ('nineteen sixty-nine', '1969'), ('almost six hundred feet long', 'almost 600 feet long'),
    ('ten of her thirty-five men', '10 of her 35 men'), ('thirty-five men', '35 men'), ('about forty minutes', 'about 40 minutes'),
    ('about fifty miles', 'about 50 miles'), ('Thirty-three of her thirty-five men', '33 of her 35 men'),
    ('twenty-three of them', '23 of them'), ('about fourteen thousand tons', 'about 14,000 tons'),
    ('about four miles', 'about 4 miles'), ('just over two miles', 'just over 2 miles'),
    ('twenty-five past ten', '10:25'), ('two miles short', '2 miles short'), ('Twenty-five men', '25 men'),
    ('seven years', '7 years'), ('a little over three miles', 'a little over 3 miles'),
    ('about a hundred and ten feet', 'about 110 feet'), ('about forty', 'about 40'), ('four counts', '4 counts'),
    ('Forty years', '40 years'),
]

# sound: extra hits on graphics (seconds after the graphic starts)
SOUND = dict(
    boom={'G04': [0.1], 'G05': [0.2], 'G26': ['half'], 'G29': ['half'], 'G34': ['half'], 'G39': ['half'], 'G40': [0.6],
          'G54': [0.2, 'half'], 'G59': [0.2]},
    ping={'G24': [0.8, 2.0], 'G45': [0.3], 'G17': [0.8]},
    click={'G09': [2.0, 2.5], 'G68': [2.0, 2.5], 'G44': [1.4]},
    bell={'G67': [0.2]},
)
