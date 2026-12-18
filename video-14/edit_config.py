# Edit settings for video 14, read by tools/edit/build.py (VIDEO=video-14).
# THE IDENTIFICATION: the same tested 'reconstruction' pipeline as video 13, in a new look: a dark lake-teal ground
# and a mussel-amber accent (video 13 was graphite and signal red). Inter and JetBrains Mono; quotations in Bitstream
# Charter italic. Every frame carries a source tag (ARCHIVE, DOCUMENT, DATA, DIAGRAM, RECORD, ILLUSTRATION). Every shot
# is drawn by tools/gfx/video14.py: Flow illustrations, real NOAA figures, our own maps and data graphics.
GFX_SET = 'video14'
PALETTE = None
FORMAT = 'reconstruction'
RECON_ACCENT = (0.90, 0.68, 0.27)   # mussel amber
RECON_BAND = (0.04, 0.08, 0.09)     # lake teal
RECON_DATE = (0.80, 0.83, 0.84)     # brighter dateline: readable on the bright Kingston sky
RECON_Y = 40                        # chapter title sits below the ARCHIVE / ILLUSTRATION source tag
GRADE = 'moody'
XFADE = 0.30
CAPTIONS = False        # the .srt gives viewers YouTube's own captions
END_CARD = 20.0         # the longest end screen YouTube allows

CHAPTERS = {
    2: 'Three names on a list|LAKE HURON  ·  2023',
    3: 'Time capsules|THE OLD RULE',
    4: 'The stowaways|1988 AND 1989',
    5: 'The nameboard|LAKE HURON AND LAKE MICHIGAN',
    6: 'A father and a daughter|GREEN BAY, WISCONSIN',
    7: 'All too clear|THE TWIST',
    8: 'What the crust does|WHAT IS KNOWN, AND WHAT IS NOT',
    9: 'The one lake|LAKE SUPERIOR',
    10: 'The fire|1873 TO 1895',
    11: 'Stuff in books|TODAY',
}
CHAPTER_SKIP = set()

# extra pauses after these words (section, words that end the line, seconds). The voice's own pauses stay.
PAUSES = [
    (1, 'without a single crack', 0.5), (1, "one thing they couldn't see", 0.5), (1, 'her name', 1.1),
    (1, 'a century ago', 0.6), (1, 'wreck after wreck in the great lakes', 0.8), (1, 'we have mussels', 0.3),
    (1, "it's a shipwreck", 1.2), (1, "a ship you can't simply clean", 0.8),
    (2, 'nineteen oh one', 0.6), (2, 'rip the wood to pieces', 0.6), (2, 'nobody can simply scrape clean', 1.0),
    (2, "we'll come back to it", 0.6), (2, 'teacup and all', 0.8),
    (3, 'from noah', 0.6), (3, 'dishes in the cupboards', 0.8), (3, 'from almost everything', 0.6), (3, 'could not keep out', 1.2),
    (4, 'ninety seven point seven percent', 0.8), (4, 'nearly undetectable', 0.6), (4, 'a name is not', 1.2),
    (5, 'people did by accident', 0.6), (5, 'the name starts to go', 1.0), (5, 'tears the wood off with it', 1.2),
    (5, 'never applied at all', 0.8),
    (6, 'a total loss', 0.8), (6, 'covered with quagga mussels', 1.0), (6, 'a bowl of quagga mussels', 0.8),
    (6, 'covered in mussels', 0.8), (6, 'was the measurement wrong', 0.5), (6, 'come from somewhere', 1.2),
    (7, 'turned clear', 0.3), (7, 'a good and bad scenario', 0.6), (7, "you can't read her", 1.2), (7, 'more than it seems', 0.8),
    (8, 'two warships the hamilton and the scourge', 0.6),
    (8, "it's complicated", 0.8), (8, 'have never conquered', 1.0),
    (9, 'at least for now', 0.6), (9, 'by a passing steamer', 0.6), (9, 'the paint can still be seen', 1.0),
    (9, 'the story of a fire', 1.4),
    (10, "to the water's edge", 0.6), (10, 'plus four', 0.4), (10, 'forty five', 0.8), (10, 'both clues the africa', 1.4),
    (10, 'the last we saw of her', 0.8), (10, 'eleven people had been aboard', 1.8), (10, 'the same captain hans larsen', 1.2),
    (10, 'tens of thousands of mussels', 1.0),
    (11, 'finding out could damage it', 0.8), (11, 'stuff in books', 1.2),
]

LOWER_THIRDS = {}
REUSE_FOCUS = []
BW_CUES = set()

# what viewers read: spoken words -> shown text (the .srt). Matched on whole words, any case.
DISPLAY = [
    ('Noah says', 'NOAA says'), ("Noah's", "NOAA's"), ('Noah wrote', 'NOAA wrote'), ('Noah notes', 'NOAA notes'), ('Noah lists', 'NOAA lists'),
    ('Noah cites', 'NOAA cites'), ('Noah makes', 'NOAA makes'), ('a Noah scientist', 'a NOAA scientist'), ('A Noah scientist', 'A NOAA scientist'),
    ('from Noah', 'from NOAA'), ('Noah', 'NOAA'),
    ('Straits of Mackinaw', 'Straits of Mackinac'),
    ('Two hundred and eighty feet', '280 feet'), ('two hundred and ninety-five feet', '295 feet'), ('Two hundred and ninety-five feet', '295 feet'),
    ('three hundred feet', '300 feet'), ('a hundred and eighty-five feet', '185 feet'), ('a hundred and fifty feet', '150 feet'),
    ('a hundred and thirty-five feet', '135 feet'), ('eight to twenty feet', '8 to 20 feet'), ('about twenty feet', 'about 20 feet'),
    ('forty-five metres', '45 metres'), ('forty-one metres', '41 metres'), ('Forty-one metres', '41 metres'), ('four metres', '4 metres'),
    ('Forty-five', '45'), ('thirteen feet', '13 feet'), ('fifty-foot', '50-foot'),
    ('more than two thousand kegs', 'more than 2,000 kegs'), ('one thousand two hundred and seventy tons', '1,270 tons'),
    ('twenty twenty-three', '2023'), ('twenty twenty-six', '2026'), ('twenty twenty-five', '2025'), ('twenty eleven', '2011'), ('twenty ten', '2010'),
    ('two thousand three', '2003'), ('two thousand eight', '2008'), ('two thousand eleven', '2011'), ('two thousand', '2000'),
    ('nineteen eighty-eight', '1988'), ('nineteen eighties', '1980s'), ('nineteen ninety-two', '1992'), ('nineteen thirty', '1930'),
    ('nineteen oh one', '1901'), ('eighteen eighty-three', '1883'), ('eighteen ninety-five', '1895'), ('eighteen forty-eight', '1848'),
    ('eighteen eighty-one', '1881'), ('eighteen seventy-one', '1871'), ('eighteen seventy-three', '1873'), ('eighteen eighty-six', '1886'),
    ('eighteen eighty', '1880'), ('eighteen sixty', '1860'),
    ('the eighth of October', '8 October'), ('the sixteenth of December', '16 December'), ('the first of August', '1 August'),
    ('ninety-eight percent', '98%'), ('ninety-seven point seven percent', '97.7%'),
    ('four hundred and thirty-seven trillion', '437 trillion'), ('about six thousand', 'about 6,000'),
    ('at least a hundred', 'at least 100'), ('forty to fifty', '40 to 50'), ('a million dollars', '$1 million'),
    ('about twenty milligrams', 'about 20 milligrams'), ('averages twelve', 'averages 12'), ('six-year-old', '6-year-old'),
    ('one hundred per cent', '100 per cent'), ('fifty Great Lakes wrecks', '50 Great Lakes wrecks'),
    ('Twenty years ago, even fifteen years ago', 'Twenty years ago, even 15 years ago'),
]

# ambience by picture: every shot has style '-'; the spec decides (wind, waves, rumble)
_UNDER = ('n=1;', 'n=2;', 'n=3;', 'n=5;', 'n=7;', 'n=8;', 'n=9;', 'n=12;', 'n=13;', 'n=14;', 'n=18;', 'n=19;', 'n=20;', 'n=21;',
          'n=22;', 'n=23;', 'n=31;', 'clip=1', 'clip=2', 'flow:1', 'flow:3', 'flow:13', 'flow:31')
_STORM = ('n=24;', 'n=28;', 'n=29;', 'clip=3', 'flow:28', 'flow:24')
_SHORE = ('n=4;', 'n=6;', 'n=10;', 'n=11;', 'n=15;', 'n=16;', 'n=17;', 'n=25;', 'n=27;', 'n=30;')
AMB_RULES = {
    '-': [(('quiet=1',), (0.0, 0.0, 0.0)), (_STORM, (0.9, 0.8, 0.1)), (_UNDER, (0.0, 0.04, 0.55)),
          (_SHORE, (0.10, 0.30, 0.0)), (('n=26;',), (0.05, 0.05, 0.3)), (('qr', 'end'), (0.0, 0.10, 0.0)),
          (None, (0.06, 0.08, 0.10))],
}
