# Edit settings for video 13, read by tools/edit/build.py (VIDEO=video-13).
# A new look for the channel: THE RECONSTRUCTION. Graphite ground (not the navy of videos 3 to 11), light grey
# linework, one blue-to-white scale used only for wind, signal red used only for the Bradley. Inter and JetBrains Mono;
# quotations in Bitstream Charter italic. Every frame carries a source tag top left (ARCHIVE, DOCUMENT, DATA, DIAGRAM,
# ILLUSTRATION, RECORD). Chapters as a dark band across the top with a red chapter number. Every shot is drawn by
# tools/gfx/video13.py: the real 1958 weather map and ERA5 reanalysis, real 1927 photos and pages, Flow illustrations.
GFX_SET = 'video13'
PALETTE = None
FORMAT = 'reconstruction'
GRADE = 'moody'
XFADE = 0.30
CAPTIONS = False        # the .srt gives viewers YouTube's own captions
END_CARD = 20.0         # the longest end screen YouTube allows

CHAPTERS = {
    2: 'One town|ROGERS CITY, MICHIGAN  ·  1958',
    3: 'The ship|LORAIN, OHIO  ·  1927',
    4: 'A storm crosses the continent|17 AND 18 NOVEMBER 1958',
    5: 'The last afternoon|LAKE MICHIGAN  ·  18 NOVEMBER 1958',
    6: 'The longest night|18 AND 19 NOVEMBER 1958',
    7: 'One piece or two|1958 TO 1997',
    8: 'What came home|2007 TO TODAY',
}
CHAPTER_SKIP = set()

# extra pauses after these words (section, words that end the line, seconds). The voice's own pauses stay.
PAUSES = [
    (1, 'two came home', 1.2), (1, 'one small town in michigan', 0.8), (1, 'said she broke in two', 0.8),
    (1, "we'll come to what he wrote", 0.8), (1, 'always know what is real', 0.6), (1, 'built on a quarry', 1.0),
    (2, 'the town had family aboard', 1.0), (2, 'those are always labelled', 0.8),
    (3, 'so did her last', 1.0), (3, 'some marks in it', 0.8), (3, 'when they get her fixed up', 1.2), (3, 'they will matter later', 1.2),
    (4, 'the closest rebuild of it that the records allow', 0.8), (4, 'the stronger the wind', 0.6), (4, 'at its strongest by evening', 0.8),
    (4, 'coming from behind her', 1.0),
    (5, 'each about three hundred feet long', 1.4), (5, 'a flash of flame and smoke', 1.0), (5, 'turned toward the spot', 0.8),
    (5, 'frank mays was another', 0.8), (5, 'and night was falling', 1.6),
    (6, 'driven back', 0.6), (6, 'when the morning came', 1.0), (6, 'than that', 1.8), (6, 'elmer fleming and frank mays', 1.0),
    (6, 'about fifteen hours', 1.0), (6, 'in eighteen years', 1.4),
    (7, 'broken in two', 0.8), (7, 'did not have the last word', 1.0), (7, 'structural weakness or defect', 1.0),
    (7, 'nine days before she sailed', 1.4), (7, 'never made public', 0.8), (7, 'points back at the ship herself', 1.0),
    (7, 'just as the survivors had said', 1.4), (7, 'see for yourself', 0.8),
    (8, 'the bell is rung', 0.8), (8, 'once for each of them', 1.2), (8, 'they agree about the storm', 1.0),
    (8, 'lost their fathers that day', 1.6), (8, "the bradley's bell is rung for", 2.0),
]

LOWER_THIRDS = {}
REUSE_FOCUS = []
BW_CUES = set()

# what viewers read: spoken words -> shown text (the .srt). Matched on whole words, any case.
DISPLAY = [
    ('Sharlavoy', 'Charlevoix'), ('Straits of Mackinaw', 'Straits of Mackinac'), ('Mackinaw Bridge', 'Mackinac Bridge'),
    ('nineteen fifty-eight', '1958'), ('nineteen fifty-seven', '1957'), ('nineteen fifty-nine', '1959'), ('nineteen sixty-five', '1965'),
    ('nineteen sixty', '1960'), ('nineteen twenty-seven', '1927'), ('nineteen twenty-eight', '1928'), ('nineteen forty-three', '1943'),
    ('nineteen ninety-five', '1995'), ('nineteen ninety-seven', '1997'), ('nineteen twenties', '1920s'), ('nineteen fifties', '1950s'),
    ('two thousand seven', '2007'), ('twenty twenty-six', '2026'),
    ('the eighteenth of November', '18 November'), ('the seventeenth of November', '17 November'), ('the ninth of April', '9 April'),
    ('the eighth of November', '8 November'), ('the seventh of July', '7 July'), ('the nineteenth', 'the 19th'),
    ('one o\'clock in the morning', '1 a.m.'), ('half past five', '5:30'), ('twenty to six', '5:40'), ('twenty past six', '6:20'),
    ('eight twenty-five', '8:25'), ('eight thirty-seven', '8:37'), ('ten that night', '10 that night'),
    ('Thirty-five men', '35 men'), ('Twenty-three of', '23 of'), ('twenty-three of its men', '23 of its men'), ('Thirty-three men', '33 men'),
    ('the thirty-three men', 'the 33 men'), ('the thirty-three are', 'the 33 are'), ('thirty-three times', '33 times'),
    ('about four thousand people', 'about 4,000 people'), ('four thousand people', '4,000 people'),
    ('about six hundred and forty feet long', 'about 640 feet long'), ('sixty-five feet wide', '65 feet wide'),
    ('six hundred and thirty-eight feet', '638 feet'), ('six hundred and twenty-three', '623'), ('more than six hundred feet', 'more than 600 feet'),
    ('about fifteen thousand tons', 'about 15,000 tons'), ('thirty-one years', '31 years'), ('Thirty-one years', '31 years'),
    ('fifty-two years old', '52 years old'), ('forty-three', '43'), ('twenty-six', '26'),
    ('twenty-five to thirty-five miles an hour', '25 to 35 miles an hour'), ('fifty to sixty-five miles an hour', '50 to 65 miles an hour'),
    ('sixty to sixty-five miles an hour', '60 to 65 miles an hour'), ('nine hundred and seventy-six millibars', '976 millibars'),
    ('nine hundred and seventy-three', '973'), ('about thirty miles an hour', 'about 30 miles an hour'), ('about forty-two', 'about 42'),
    ('about twenty feet', 'about 20 feet'), ('fifty to seventy-five feet', '50 to 75 feet'), ('twenty feet', '20 feet'),
    ('about forty degrees', 'about 40 degrees'), ('about fifty', 'about 50'), ('about twelve miles', 'about 12 miles'),
    ('hatch number ten', 'hatch No. 10'), ('about three hundred feet long', 'about 300 feet long'),
    ('about four and a half hours', 'about 4½ hours'), ('about fifteen hours', 'about 15 hours'), ('eighteen years', '18 years'),
    ('about three hundred and sixty feet', 'about 360 feet'), ('three hundred and thirty to three hundred and seventy-five feet', '330 to 375 feet'),
    ('roughly a hundred feet apart', 'roughly 100 feet apart'), ('one and a quarter million dollars', '$1.25 million'),
    ('number twenty-five', 'number 25'), ('more than fifty children', 'more than 50 children'), ('Six and a half years', '6½ years'),
    ('more than eighty years ago', 'more than 80 years ago'), ('nine days', '9 days'), ('two-man', 'two-man'),
]

# ambience by picture: every shot has style '-'; the spec decides (wind, waves, rumble)
_STORM = ('wx;', 'clip=1', 'clip=2', 'clip=3', 'n=11;', 'n=12;', 'n=13;', 'n=14;', 'n=15;', 'n=16;', 'n=17;', 'n=18;', 'n=19;',
          'n=20;', 'n=21;', 'n=22;', 'n=23;', 'n=24;', 'route;', 'search;', 'waves=1', 'mayday=1', 'hull; mode=break', 'hull; mode=sink',
          'subscribe=1', 'map; view=gull')
AMB_RULES = {
    '-': [(('quiet=1',), (0.0, 0.0, 0.0)), (_STORM, (1.0, 0.85, 0.15)),
          (('wreck;', 'n=29;', 'n=30;', 'n=32;'), (0.0, 0.05, 0.8)),
          (('n=31;', 'n=33;', 'n=34;', 'clip=4', 'qr', 'bell='), (0.10, 0.25, 0.0)),
          (None, (0.12, 0.10, 0.0))],
}
