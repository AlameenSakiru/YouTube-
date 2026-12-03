# Edit settings for video 8, read by tools/edit/build.py (VIDEO=video-08).
GFX_SET = 'video8'
PALETTE = 'salt'        # warm rock greys, Lake Erie green-blue, salt-lamp amber, cold water blue
FORMAT = 'casefile'     # dissolves, chapter titles over pictures, colour grade, grain, sound bed
GRADE = 'moody'
XFADE = 0.40
CAPTIONS = False      # no burned-in captions on this one: the .srt gives viewers YouTube's own captions
LT_POS = 'top'
WM_POS = 'top'
ACC, ACC2 = (1.0, 0.72, 0.38), (0.78, 0.88, 0.90)     # salt-lamp amber, pale salt-teal

CHAPTERS = {
    2: 'Fifty-six feet', 3: 'Into the rock', 4: 'The monster in the rock', 5: 'The salt', 6: 'A city under the lake',
    7: 'Under the other lakes', 8: "Salt's one weakness", 9: 'The last time', 10: 'The bottom',
    11: 'What the water could do', 12: 'Back to the surface',
}
CHAPTER_SKIP = set()     # sections that open on a graphic get no chapter title anyway

# dramatic pauses: (section, words that end the line, extra seconds)
PAUSES = [
    (1, 'can never have', 0.4), (1, 'lost their jobs', 0.6), (1, "let's go down", 0.5),
    (2, 'at the very end', 0.5),
    (3, 'had a monster in it', 0.7),
    (4, 'has found a way past it', 0.6), (4, 'taste of salt', 0.6),
    (5, 'still sealed inside the rock', 0.6),
    (6, 'that water has got into', 0.7),
    (7, "we'll get to why at the bottom", 0.6),
    (8, 'put your guess in the comments', 0.6),
    (9, 'you were right', 0.5), (9, 'it was never mined again', 0.9),
    (10, 'will reopen', 0.5), (10, 'nothing has been proven', 0.6),
    (11, 'taken seriously', 0.5),
    (12, 'nobody can say', 0.5), (12, 'springing back today', 0.7),
]

# name captions on the pictures, keyed by image number. The scenes are AI illustrations: no claim that they show the
# real people or the real sites.
LOWER_THIRDS = {
    14: ('Jay Terrell, 1867', 'Amateur fossil hunter · illustration'),
    16: ('Dunkleosteus', 'Late Devonian, about 360 million years ago · illustration'),
    35: ('Whiskey Island mine, Cleveland', 'Cargill · illustration, not the real site'),
    48: ('Goderich, Ontario', 'Salt mine on Lake Huron · illustration'),
    59: ('Retsof, New York', '1994 · illustration, not the real site'),
    71: ('Fairport Harbor, Ohio', 'Morton Salt mine · illustration, not the real site'),
}

# camera moves for reused pictures: description keyword -> (focus x, focus y, zoom start, zoom end)
REUSE_FOCUS = [
    ('water trickling down the salt wall', (0.50, 0.45, 1.15, 1.30)), ('the silurian reef', (0.50, 0.55, 1.10, 1.24)),
    ('the salt dissolving', (0.50, 0.50, 1.20, 1.35)), ('the flooded tunnel', (0.50, 0.55, 1.15, 1.30)),
    ('the salt room and pillars', (0.50, 0.50, 1.12, 1.25)), ('the salt flat', (0.50, 0.50, 1.20, 1.10)),
    ('dunkleosteus', (0.55, 0.45, 1.20, 1.10)), ('the reef', (0.50, 0.50, 1.20, 1.10)), ('the ice sheet', (0.50, 0.40, 1.20, 1.10)),
]

# what viewers read: spoken words -> shown text (captions and the .srt). Matched on whole words, any case.
DISPLAY = [
    ('Mackinaw Bridge', 'Mackinac Bridge'),
    ('the twenty-second of October, twenty twenty-six', 'October 22, 2026'), ('the twenty-second of October', 'October 22'),
    ('early December, twenty twenty-six', 'early December 2026'), ('twenty twenty-three', '2023'),
    ('the twelfth of March, nineteen ninety-four', 'March 12, 1994'), ('January, nineteen ninety-six', 'January 1996'),
    ('nineteen ninety-four', '1994'), ('nineteen sixty-two', '1962'), ('nineteen sixty', '1960'),
    ('eighteen sixty-seven', '1867'), ('eighteen sixty-six', '1866'), ('eighteen eighty-six', '1886'),
    ('twenty thirteen to twenty fourteen', '2013–14'), ('twenty thirteen', '2013'), ('twenty nineteen', '2019'),
    ('Two thousand feet', '2,000 feet'), ('two thousand feet', '2,000 feet'), ('seventy-seven', '77'),
    ('four hundred and twenty million', '420 million'), ('fifty-six feet', '56 feet'), ('Fifty-six feet', '56 feet'),
    ('twenty thousand years', '20,000 years'), ('fifteen thousand years', '15,000 years'),
    ('three hundred and sixty and four hundred million', '360 and 400 million'), ('almost thirty feet', 'almost 30 feet'),
    ('about thirteen', 'about 13'), ('eighteen hundred feet', '1,800 feet'), ('seventy feet', '70 feet'),
    ('sixteen hundred feet', '1,600 feet'), ('twenty-five thousand cubic kilometers', '25,000 cubic kilometers'),
    ('twenty-five feet', '25 feet'), ('Thirty miles', '30 miles'), ('thirty miles', '30 miles'), ('four miles', '4 miles'),
    ('four minutes', '4 minutes'), ('seventy degrees', '70 degrees'), ('a hundred miles', '100 miles'),
    ('eighty percent', '80%'), ('six hundred thousand tons', '600,000 tons'), ('about three hundred people', 'about 300 people'),
    ('a thousand feet', '1,000 feet'), ('a hundred and ten years', '110 years'), ('three point six', '3.6'),
    ('three hundred miles', '300 miles'), ('fifty-five hundred gallons', '5,500 gallons'),
    ('twenty thousand gallons', '20,000 gallons'), ('two hundred feet', '200 feet'), ('sixteen billion gallons', '16 billion gallons'),
    ('three miles', '3 miles'), ('eight hundred tons', '800 tons'), ('two hundred and fifty-three', '253'), ('ten days', '10 days'),
    ('six Ohio counties', '6 Ohio counties'),
]

# ambience by picture style: style -> [(keywords or None, (wind, waves, rumble)), ...], first match wins
AMB_RULES = {
    'M': [(('water', 'flood', 'trickl', 'dissolv'), (0.02, 0.30, 0.50)), (None, (0.04, 0.0, 0.55))],     # salt mine today
    'Y': [(('pouring', 'flooded', 'water on the floor'), (0.04, 0.80, 0.50)),
          (('tunnel', 'fallen rock', 'pumps', 'loader', 'miners'), (0.04, 0.05, 0.55)), (None, (0.30, 0.0, 0.08))],  # Retsof
    'V': [(None, (0.0, 0.65, 0.30))],                                   # under the Devonian sea
    'S': [(('under water', 'reef'), (0.0, 0.60, 0.25)), (('salt flat', 'crust', 'gypsum'), (0.35, 0.10, 0.0)),
          (None, (0.25, 0.55, 0.0))],                                   # the Silurian sea
    'W': [(None, (0.25, 0.60, 0.0))],                                   # the open prehistoric sea
    'I': [(('meltwater', 'melting'), (0.45, 0.50, 0.10)), (None, (0.70, 0.0, 0.25))],   # the ice
    'H': [(None, (0.30, 0.35, 0.0))],                                   # the 1800s shores
    'N': [(None, (0.18, 0.15, 0.0))],                                   # the salt spring in the forest
    'L': [(('under water',), (0.0, 0.60, 0.20)), (('night', 'snow', 'winter', 'highway', 'road', 'street'), (0.45, 0.0, 0.05)),
          (('boat', 'lake erie', 'shore', 'lakeside', 'harbour', 'water'), (0.25, 0.55, 0.0)), (None, (0.20, 0.10, 0.0))],
}

# sound: extra hits on graphics (seconds after the graphic starts)
SOUND = dict(
    boom={'G01': [5.4], 'G15': [0.2], 'G49': [0.2], 'G54': [2.8], 'G55': [1.7], 'G65': [0.1], 'G66': [1.4], 'G74': [6.4],
          'G75': [0.5]},
    ping={'G04': [1.6], 'G17': [0.3], 'G40': [0.4], 'G61': [0.2]},
    click={'G26': [5.6, 6.1], 'G41': [1.6]},
)
