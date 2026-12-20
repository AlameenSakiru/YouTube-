# Edit settings for video 15, read by tools/edit/build.py (VIDEO=video-15).
# THE BALLOT: a new format for the channel. Warm paper, typewritten documents, ballot cards with tick boxes, plain
# diagrams and real photographs (Library of Congress before 1929; the U.S. Army Corps of Engineers' 1969 photographs).
# Chapters appear as a numbered paper slip, top left; source tags sit bottom left. Every shot is drawn by
# tools/gfx/video15.py.
GFX_SET = 'video15'
PALETTE = None
FORMAT = 'ballot'
GRADE = 'none'
XFADE = 0.30
CAPTIONS = False        # the .srt gives viewers YouTube's own captions
END_CARD = 20.0         # the longest end screen YouTube allows

CHAPTERS = {
    2: 'Three rockfalls|1931  ·  1954  ·  1959',
    3: 'Turning it off|QUESTION 1',
    4: 'Why water a waterfall?|THE SPRINKLERS',
    5: 'Inside the cliff|QUESTION 2',
    6: 'A waterfall on a table|QUESTION 3',
    7: 'Dear Citizen|JUNE 1973',
    8: 'What people said|1967 TO 1975',
    9: 'The verdict|23 JULY 1975',
    10: 'The falls today|AND TOMORROW',
    11: 'Your postcard|YOUR TURN',
}
CHAPTER_SKIP = set()

# extra pauses after these words (section, words that end the line, seconds). The voice's own pauses stay.
PAUSES = [
    (1, 'they show the same waterfall', 0.5), (1, 'then they installed sprinklers', 1.0), (1, 'need to water a waterfall', 0.8),
    (1, 'two words dear citizen', 0.8), (1, 'before you hear what they decided', 0.6),
    (2, 'a terrific detonation', 0.5), (2, 'and that no one was hurt', 0.6), (2, 'came to see the falls', 0.8),
    (3, 'or do you turn it off and look', 1.2), (3, 'pay for its own check up', 0.6), (3, 'stood in the open air', 1.0),
    (4, 'kept wet by sprinklers', 0.8), (4, 'the rock to change while they looked', 0.6), (4, 'helps us find the next one', 0.6),
    (4, 'still inside the cliff', 1.0),
    (5, 'is the cliff safe', 1.0), (5, 'and was still aesthetically pleasing', 0.6), (5, 'they built a second niagara', 1.0),
    (6, 'which waterfall do you want', 0.8), (6, 'majestic and exceedingly beautiful', 0.6), (6, 'five boxes on a ballot', 0.6),
    (6, 'five take it all away', 0.6), (6, 'hold on to it', 1.2), (6, 'handed to the public', 0.8),
    (7, 'being performed for you', 0.6), (7, 'leave it as it is', 1.4), (7, 'the commission finally decided', 1.0),
    (8, 'waterfall in a formal park', 0.8), (8, 'wanted the falls changed', 0.8), (8, 'what most people would expect', 1.0),
    (9, 'the answer was leave it alone', 1.4), (9, 'start with the surprise', 0.6), (9, 'helping to slow the falls down', 0.8),
    (9, 'the fundamental conclusion of this report', 0.8), (9, 'a matter of considerable conjecture', 0.6),
    (9, 'a future major rockfall', 0.8),
    (10, 'accepted by the viewing public', 0.6), (10, 'any date for a new shutdown', 0.8), (10, 'the american falls off for good', 1.0),
    (10, 'turned it off for five months', 1.0), (10, 'may one day do it forever', 1.6),
]

LOWER_THIRDS = {}
REUSE_FOCUS = []
BW_CUES = set()

# what viewers read: spoken words -> shown text (the .srt). Matched on whole words, any case.
DISPLAY = [
    ('these two photographs', 'these two'),   # 20 Dec 2026: "photographs" was cut from the recording (the 1969 picture is an illustration)
    ('Straits of Mackinaw', 'Straits of Mackinac'),
    ('nineteen sixty-nine', '1969'), ('nineteen sixty-eight', '1968'), ('nineteen sixty-seven', '1967'), ('nineteen sixty-five', '1965'),
    ('nineteen seventy-five', '1975'), ('nineteen seventy-three', '1973'), ('nineteen seventy-two', '1972'), ('nineteen seventy-one', '1971'),
    ('nineteen seventies', '1970s'), ('nineteen seventy', '1970'), ('nineteen fifty-nine', '1959'), ('nineteen fifty-four', '1954'),
    ('nineteen thirty-one', '1931'), ('twenty twenty-six', '2026'), ('twenty twenty-five', '2025'), ('twenty sixteen', '2016'),
    ('two hundred and twenty thousand', '220,000'), ('a hundred and eighty-five thousand', '185,000'),
    ('seventy thousand', '70,000'), ('five thousand', '5,000'), ('forty thousand', '40,000'), ('twelve thousand', '12,000'),
    ('two thousand years', '2,000 years'), ('nearly five thousand feet', 'nearly 5,000 feet'),
    ('eight thousand', '8,000'), ('fifteen thousand', '15,000'), ('ten million people', '10 million people'),
    ('a hundred and seventy feet', '170 feet'), ('a hundred feet', '100 feet'), ('eighty feet', '80 feet'), ('sixty feet', '60 feet'),
    ('sixty-five feet', '65 feet'), ('twenty-five and fifty feet', '25 and 50 feet'), ('twenty feet', '20 feet'),
    ('five hundred years', '500 years'), ('seven miles', '7 miles'), ('forty-six holes', '46 holes'),
    ('between one and ten million dollars', 'between $1 million and $10 million'), ('about six million dollars', 'about $6 million'),
    ('about eight point seven million dollars', 'about $8.7 million'), ('about twenty-six million dollars', 'about $26 million'),
    ('up to ten million dollars', 'up to $10 million'), ('up to fifteen million', 'up to $15 million'),
    ('ninety percent', '90%'), ('ten percent', '10%'), ('one fiftieth', 'one-fiftieth'),
    ('the twelfth of June', '12 June'), ('the twenty-fifth of November', '25 November'), ('the twenty-third of July', '23 July'),
]

# ambience by picture: every shot has style '-'; the spec decides (wind, waves, rumble)
_FALLS = ('file=frontal1905', 'file=colour1898', 'file=goat1898', 'file=belowcolour', 'file=horseshoe1880', 'file=brink',
          'file=prospect19', 'file=canadian19', 'file=gorge1905', 'n=15;', 'n=10;', 'n=11;', 'split', 'mode=normal', 'mode=future')
_DRY = ('file=dry', 'n=1;', 'n=2;', 'n=3;', 'n=4;', 'n=5;', 'n=6;', 'n=7;', 'n=8;', 'mode=dry', 'mode=power', 'left=')
_WINTER = ('winter1900', 'frostwork1890', 'icebridge1903', 'n=9;')
AMB_RULES = {
    '-': [(('quiet=1',), (0.0, 0.0, 0.0)), (_WINTER, (0.35, 0.05, 0.15)), (_FALLS, (0.05, 0.30, 0.22)), (_DRY, (0.22, 0.02, 0.04)),
          (('end',), (0.0, 0.05, 0.0)), (None, (0.04, 0.05, 0.04))],
}
