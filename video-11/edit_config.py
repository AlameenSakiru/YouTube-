# Edit settings for video 11, read by tools/edit/build.py (VIDEO=video-11).
# A new look for the channel: THE RECORD (set by edit sample 2). Night navy, the ship's radar in green phosphor, the
# Coast Guard report's own words typeset in Courier on paper, quotes in Bitstream Charter, heavy capital headlines
# (Inter Display ExtraBold), mono data (JetBrains Mono), one accent: signal amber. Every picture carries a small source
# tag bottom left (REAL PHOTO, U.S. COAST GUARD VIDEO, DRAWN MAP, ILLUSTRATION). Chapters sit low in the middle:
# PART 03 OF 10. The channel name sits top right. No Flow images: real photos, the Coast Guard's video, our graphics,
# and our own illustrations from videos 3, 5, 6 and 7.
GFX_SET = 'video11'
PALETTE = None          # video11_kit.py carries its own colours
FORMAT = 'record'
GRADE = 'moody'
XFADE = 0.35
CAPTIONS = False        # no burned-in captions: the .srt gives viewers YouTube's own captions
LT_POS = 'bottom'
WM_POS = 'top'
ACC, ACC2 = (0.94, 0.64, 0.23), (0.45, 1.0, 0.62)     # signal amber, radar phosphor
END_CARD = 20.0         # the longest end screen YouTube allows

CHAPTERS = {
    2: 'Toledo, the first of December', 3: 'Two ships, one storm', 4: 'Holding our own', 5: 'Fifty more years',
    6: 'A bang on a calm morning', 7: 'Never cleared to sail', 8: 'Too much, in the wrong place', 9: 'The dry dock she put off',
    10: 'On the blocks',
}
CHAPTER_SKIP = set()

# dramatic pauses: (section, words that end the line, extra seconds). The voice's own pauses stay; these add a little.
PAUSES = [
    (1, 'and two short', 0.8), (1, 'spoken to her', 0.8), (1, 'start in toledo', 0.6),
    (2, 'twenty twenty seven could', 0.4), (2, 'one night in november', 1.0),
    (3, 'it was never seen again', 1.4), (3, 'yes both of them', 0.6), (3, 'as high as twenty five feet', 0.8),
    (4, 'we are holding our own', 1.0), (4, 'the last transmission heard from the fitzgerald', 1.6), (4, 'none of them was her', 0.6),
    (4, 'she did not answer the radio', 0.8), (4, 'making any time', 0.8), (4, 'none of her twenty nine crew was found', 1.6),
    (4, 'worthy of special note', 0.6), (4, 'the other half of this story', 0.8),
    (5, 'then came the eighth of june', 1.0),
    (6, 'the lake was calm', 0.5), (6, 'nobody was hurt', 1.0), (6, 'to say what they found', 0.8),
    (7, 'three long', 0.5), (7, 'two short', 0.8), (7, 'brought her crew home safely', 1.0),
    (8, 'it can crack', 0.5), (8, 'may have been avoided', 1.2),
    (9, 'put off for a year', 0.5), (9, 'she cracked that june', 0.8), (9, 'had put off', 0.8),
    (10, 'whether she will ever sound hers again', 1.2),
]

# source tags on reused pictures (our own illustrations from earlier videos), keyed by cue
_ILL = ('Illustration', 'from our earlier films')
LOWER_THIRDS = {
    'on the ninth of november nineteen': ('Illustration', 'not the Anderson'), 'at about five that afternoon she': _ILL,
    'through the tenth the faster fitzgerald': _ILL, 'at about a quarter to three': _ILL, 'in the words of the coast': _ILL,
    'the two captains talked by radio': ('Illustration', 'a reconstruction'), 'two vents lost or damaged and': ('Illustration', 'a reconstruction'),
    "the fitzgerald's radars were not working": _ILL, 'it was dark by half past': _ILL,
    'she turned around and she was': ('Reconstruction', 'no photographs exist of that night'), 'sighted part of one of the': ('Illustration', 'Lake Superior'),
    'that year the anderson was launched': ('Illustration', 'styled as a 1950s photograph, not a real one'),
    'she sailed for united states steel': ('Illustration', 'styled as a 1950s photograph'), 'and began life as the elton': ('Illustration', 'styled as a 1950s photograph'),
    'loaded with taconite the iron ore': ('Illustration', 'taconite pellets'), 'according to both outlets the report': ('Illustration', "a freighter's hold"),
    'damaging about a hundred and fifteen': ('Illustration', 'not the Michipicoten'), 'with her hull out of the': ('Illustration', 'not the Anderson or the Toledo dock'),
    'if that is something you didn\'t': ('Illustration', 'Whitefish Point'), 'tell us where in the comments': ('Illustration', 'Lake Superior'),
}

# camera moves for reused pictures: description keyword -> (focus x, focus y, zoom start, zoom end)
REUSE_FOCUS = [
    ('framed on the dry right side', (0.80, 0.55, 1.55, 1.65)), ('emerging from fog', (0.40, 0.50, 1.08, 1.20)),
    ('grey morning lake', (0.45, 0.50, 1.10, 1.22)), ('snow squall racing', (0.55, 0.45, 1.05, 1.18)),
    ('pilothouse window', (0.55, 0.45, 1.06, 1.16)), ('rising waves at night', (0.45, 0.50, 1.18, 1.06)),
    ('empty grey lake from the shore', (0.50, 0.45, 1.04, 1.14)), ('sliding sideways', (0.45, 0.45, 1.08, 1.20)),
    ('loading at an ore dock', (0.55, 0.45, 1.06, 1.18)), ('rocky lake superior shore', (0.45, 0.55, 1.05, 1.15)),
    ('pellets close up', (0.50, 0.55, 1.20, 1.08)), ("bottom plates", (0.55, 0.50, 1.06, 1.18)),
    ('whitefish point at sunset', (0.45, 0.55, 1.04, 1.14)), ('winter dry dock', (0.55, 0.50, 1.08, 1.20)),
    ('shore at sunset', (0.50, 0.50, 1.04, 1.14)),
]

BW_CUES = {'that year the anderson was launched', 'she sailed for united states steel', 'and began life as the elton'}

# what viewers read: spoken words -> shown text (the .srt). Matched on whole words, any case.
DISPLAY = [
    ('Soo Saint Marie', 'Sault Ste. Marie'), ('Saint Marys River', 'St. Marys River'),
    ('nineteen fifty-two', '1952'), ('nineteen seventy-five', '1975'), ('nineteen sixty-six', '1966'),
    ('two thousand and three', '2003'), ('twenty eleven', '2011'), ('twenty twenty-four', '2024'), ('twenty twenty-six', '2026'),
    ('twenty twenty-seven', '2027'), ('the first of December', '1 December'), ('the tenth of November', '10 November'),
    ('the ninth of November', '9 November'), ('the twenty-seventh of November', '27 November'), ('the eighth of June', '8 June'),
    ('the eleventh of December', '11 December'), ('the thirtieth', 'the 30th'), ('fifty-eight knots', '58 knots'),
    ('twenty-five feet', '25 feet'), ('sixteen miles', '16 miles'), ('seventeen or eighteen miles', '17 or 18 miles'),
    ('twenty-nine crew', '29 crew'), ('seven minutes past eight', '8:07'), ('about two in the morning', 'about 2 in the morning'),
    ('a hundred and thirteen percent', '113 percent'), ('twenty-two thousand tons', '22,000 tons'), ('six hundred tons', '600 tons'),
    ('a hundred and fifteen feet', '115 feet'), ('fifty-five inches', '55 inches'), ('thirteen feet', '13 feet'),
    ('fifteen degrees', '15 degrees'), ('four hundred and fifty miles', '450 miles'), ('seventy-four years', '74 years'),
    ('seventy-two years', '72 years'), ('seventy-four-year-old', '74-year-old'), ('fifty-one years', '51 years'),
    ('crew of twenty-two', 'crew of 22'), ('fourteen years', '14 years'), ('five-year survey', 'five-year survey'),
]

# ambience by picture style (reused pictures carry their style in the plan)
AMB_RULES = {
    'S': [(None, (1.0, 0.9, 0.0))],                                       # the night of 10 November 1975
    'K': [(None, (0.45, 0.55, 0.0))],                                     # November 1975 by day
    'Y': [(None, (0.10, 0.20, 0.0))],                                     # the early 1950s
    'M': [(('pellets', 'hold'), (0.05, 0.05, 0.25)), (('sunset', 'shore'), (0.2, 0.35, 0.0)), (None, (0.15, 0.25, 0.05))],
}

# sound: extra hits on graphics (seconds after the graphic starts). Maps and diagrams get a soft ping on their own;
# the salute graphics get a synthesised horn (tools/edit/sound.py).
SOUND = dict(
    boom={'G29': [2.8], 'G59': [0.2], 'G89': [0.1], 'G111': [0.1]},
    ping={'G07': [0.5, 0.9], 'G43': ['mid'], 'G124': ['mid']},
    click={'G38': [1.2, 2.4, 3.6], 'G32': [0.3, 2.8]},
)
