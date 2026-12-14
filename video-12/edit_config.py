# Edit settings for video 12, read by tools/edit/build.py (VIDEO=video-12).
# A new look for the channel: THE MORGUE, a newspaper's clippings library. Cream newsprint and black ink, real 1926-29
# clippings underlined in red pencil, 1920s news-serif headlines (Liberation Serif Bold), quotes in Bitstream Charter
# italic, typed source slips (Courier 10 Pitch) bottom left, chapters as a newspaper banner across the top with a typed
# dateline, the channel name on a small typed slip bottom right. Every shot is a graphic (tools/gfx/video12.py); the real
# photos, wire photos, ads and clippings are drawn by that module with their source slips.
GFX_SET = 'video12'
PALETTE = None
FORMAT = 'morgue'
GRADE = 'moody'
XFADE = 0.30
CAPTIONS = False        # the .srt gives viewers YouTube's own captions
END_CARD = 20.0         # the longest end screen YouTube allows

CHAPTERS = {
    2: 'Miles per hour|DETROIT · AUTUMN 1926',
    3: 'Keweenaw Point|LAKE SUPERIOR · 30 NOVEMBER 1926',
    4: 'Twenty-nine men|THE KEWEENAW SHORE · DECEMBER 1926',
    5: 'Frozen fast|DECEMBER 1926',
    6: 'Then the lake froze|WINTER 1927',
    7: 'What the lake kept|1927 TO TODAY',
    8: 'Fog off Port Washington|LAKE MICHIGAN · 31 OCTOBER 1929',
    9: 'Still in the hold|1929 TO TODAY',
    10: 'Two ships, two cargoes|',
}
CHAPTER_SKIP = set()

# dramatic pauses: (section, words that end the line, extra seconds). The voice's own pauses stay; these add a little.
PAUSES = [
    (1, 'and her cargo with her', 0.6), (1, 'it froze around her', 1.2), (1, 'the cargo it kept', 1.0), (1, 'autumn of nineteen twenty six', 0.8),
    (2, 'decidedly cheaper', 0.6), (2, 'aboard the city of bangor', 0.8), (2, 'tip of the keweenaw peninsula', 0.8),
    (3, 'one of the worst storms in years', 0.6), (3, 'high and dry on the shore', 1.0), (3, 'fast in a sheet of ice', 0.8),
    (3, 'twenty nine men could not', 1.2),
    (4, 'barren of all but animal life', 0.8), (4, 'and the men who had come off her', 0.8), (4, 'no lives were lost in either wreck', 1.4),
    (4, 'how a small channel keeps going', 0.6),
    (5, 'had been lost', 0.6), (5, 'something had held', 1.2), (5, 'at the start of a lake superior winter', 0.6), (5, 'made its own road', 1.2),
    (6, 'the salvage crews used it', 0.8), (6, 'onto the ice of lake superior', 1.0), (6, 'eight miles across the ice', 1.0),
    (6, 'return to a detroit factory', 0.6), (6, 'driven across the ice', 1.4),
    (7, 'cut up for scrap during the second world war', 0.6), (7, 'was not so lucky', 1.4),
    (8, 'the stock market crashed', 0.8), (8, 'the marquette answered with one', 1.0), (8, 'behind the middle of the ship', 0.8),
    (8, 'no time to launch her lifeboats', 1.2), (8, 'had gone under', 0.8), (8, "the senator's captain among them", 1.6),
    (8, 'nine people had died', 1.0),
    (9, 'with her cargo still aboard', 0.8), (9, 'known to exist', 1.0),
    (10, 'the lake kept her cargo', 1.0), (10, 'more than four hundred feet down', 1.2), (10, 'tell us in the comments', 0.6),
]

LOWER_THIRDS = {}
REUSE_FOCUS = []
BW_CUES = set()

# what viewers read: spoken words -> shown text (the .srt). Matched on whole words, any case.
DISPLAY = [
    ('Soo Saint Marie', 'Sault Ste. Marie'), ('Saint Marys River', 'St. Marys River'),
    ('nineteen twenties', '1920s'), ('nineteen twenty-six', '1926'), ('nineteen twenty-seven', '1927'), ('nineteen twenty-eight', '1928'),
    ('nineteen twenty-nine', '1929'), ('eighteen ninety-six', '1896'), ('nineteen-oh-nine', '1909'), ('twenty fifteen', '2015'),
    ('twenty twenty-one', '2021'),
    ('the twenty-seventh of November', '27 November'), ('the thirtieth of November', '30 November'), ('the second of December', '2 December'),
    ('the sixth of December', '6 December'), ('the first of December', '1 December'), ('the sixth of March', '6 March'),
    ('the thirty-first of October', '31 October'), ('the twenty-second', 'the 22nd'), ('the twenty-ninth', 'the 29th'),
    ('two hundred and forty-eight', '248'), ('two hundred and fifty thousand dollars', '$250,000'), ('seven hundred and fifty dollars', '$750'),
    ('a hundred and twenty thousand bushels', '120,000 bushels'), ('a hundred and forty ships', '140 ships'), ('a hundred and forty cars', '140 cars'),
    ('two thousand sailors', '2,000 sailors'), ('forty ships', '40 ships'), ('a million dollars', '$1 million'),
    ('two hundred and forty-one', '241'), ('two hundred and forty-nine', '249'), ('two hundred and sixty-eight', '268'),
    ('about two hundred and fifty', 'about 250'), ('more than two hundred new cars', 'more than 200 new cars'), ('around two hundred', 'around 200'),
    ('twenty-eight men', '28 men'), ('Twenty-nine men', '29 men'), ('twenty-seven people', '27 people'), ('twenty-seven aboard', '27 aboard'),
    ('two hundred feet', '200 feet'), ('four hundred feet', '400 feet'), ('twenty miles', '20 miles'), ('fifteen miles', '15 miles'),
    ('twelve feet', '12 feet'), ('four miles long', '4 miles long'), ('forty minutes', '40 minutes'), ('twelve hours', '12 hours'),
    ('Chrysler Fifty', 'Chrysler "50"'), ('Fifty coupe', '"50" coupe'), ('S O S', 'SOS'), ('fifty miles an hour', '50 miles an hour'),
    ('number thirty', 'number 30'), ('fifty wrecks', '50 wrecks'), ('Eighteen of them', '18 of them'),
]

# ambience by picture style: B = the City of Bangor, 1926-27; S = the Senator, 1929; X = now
AMB_RULES = {
    'B': [(('storm', 'driven-ashore', 'deck-cars'), (1.0, 0.85, 0.0)), (('lifeboats', 'forest', 'ice-', 'shore-ice'), (0.65, 0.25, 0.0)),
          (('photo;',), (0.35, 0.10, 0.0)), (None, (0.15, 0.10, 0.0))],
    'S': [(('fog', 'whistles'), (0.10, 0.55, 0.0)), (('wreck', 'rov', 'depth'), (0.0, 0.05, 0.8)), (('photo;',), (0.15, 0.35, 0.0)),
          (None, (0.08, 0.15, 0.0))],
    'X': [(None, (0.05, 0.10, 0.0))],
}

# sound: extra hits on graphics (seconds after the graphic starts). Maps and diagrams get a soft ping of their own.
SOUND = dict(
    boom={'G40': ['mid'], 'G136': ['mid']},
    click={'G11': [0.3], 'G141': [0.4, 1.0, 1.6], 'G144': [0.4, 1.4]},
)
