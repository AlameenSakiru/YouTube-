# Edit settings for video 19, read by tools/edit/build.py (VIDEO=video-19).
# THE FOLDOUT (new look, 27 Dec 2026): a science magazine of the 1970s. Cream paper with two folds, flat printed colors, big soft
# letters, paintings, pen drawings from the file that draw themselves, the official drawings printed in color, and a yellow tape
# measure of 729 feet that fills up from chapter to chapter. Every shot is drawn by tools/gfx/video19.py.
GFX_SET = 'video19'
PALETTE = None
FORMAT = 'ballot'       # only for the watermark (a small dark plate, bottom right); CHAPTERS is empty
GRADE = 'none'
XFADE = 0.24
CAPTIONS = False        # the .srt gives viewers YouTube's own captions
END_CARD = 20.0         # the longest end screen YouTube allows
END_DELAY = 2.4         # after "all 729 feet of her" the whole ship stays for a moment
GAP = 2.9               # between the sections: room for a chapter page
CARD_LEAD = 2.5         # the page is up for 2.5 seconds, then the voice starts

CHAPTERS = {}
CHAPTER_SKIP = set()

# extra pauses after these words (section, words that end the line, seconds). The voice's own pauses stay.
PAUSES = [
    (1, 'hundred and twenty nine', 0.0), (1, 'floor of a lake', 0.5), (1, "got there it wasn't", 0.6), (1, 'part that was missing', 0.6), (1, 'treat it like one', 0.4),
    (2, 'one thing down there', 0.5), (2, 'describe the marble', 0.5), (2, 'for spilled cargo', 0.4), (2, "sure it's a dog", 0.9),
    (3, 'middle of the ship', 0.4), (3, 'nothing was missing', 0.5),
    (4, 'seen her go', 0.6), (4, 'the vessel itself', 0.6), (4, 'at least one diver', 0.7), (4, 'nobody in it', 0.5), (4, 'sent the machine', 0.5),
    (5, 'left in subscribe', 0.4), (5, 'upside down as well', 0.2), (5, 'milwaukee', 0.7), (5, 'read it off her stern', 0.5),
    (6, 'sit in the lake', 0.5), (6, 'marked pilothouse window', 0.7), (6, 'robot was sitting on it', 0.4), (6, 'to nine it stops', 0.7),
    (7, 'the rudder is straight', 0.3), (7, 'have to find it first', 0.6), (7, 'supper at the back', 0.4), (7, 'still in one piece', 0.4),
    (8, 'taken for spilled cargo', 0.5), (8, 'them had a number', 0.5), (8, 'eleven', 0.8), (8, 'the middle one', 0.5),
    (9, 'there are two stories', 0.5), (9, 'than the ship was', 0.4), (9, 'at the bottom', 0.0), (9, 'and not before', 0.4),
    (10, "didn't come up again", 0.6), (10, 'below the waves', 0.4), (10, 'on top of it', 0.7), (10, 'or underneath it', 0.4),
    (11, "didn't realize it", 0.5), (11, "coast guard's report", 0.4), (11, "the bell wasn't", 0.5), (11, 'had noticed the bell', 0.4), (11, 'they ring it', 0.6),
    (12, 'everything on it', 0.4), (12, 'she was left alone', 0.6),
    (13, 'on better days', 0.6), (13, 'in a single line', 0.4), (13, 'feet of her', 0.8),
]

LOWER_THIRDS = {}
REUSE_FOCUS = []
BW_CUES = set()

# what viewers read: spoken words -> shown text (the .srt). Matched on whole words, any case.
DISPLAY = [
    ('Curve Three', 'CURV III'), ('N T S B', 'NTSB'), ('seven hundred and twenty-nine', '729'), ('five hundred and twenty-nine', '529'), ('two hundred and seventy-six', '276'), ('two hundred and fifty-three', '253'), ('two-hundred-foot', '200-foot'),
    ('Two hundred feet', '200 feet'), ('nearly forty feet', 'nearly 40 feet'), ('nineteen seventy-six', '1976'), ('nineteen seventy-five', '1975'), ('nineteen sixty-six', '1966'), ('nineteen eighty', '1980'), ('nineteen ninety-five', '1995'), ('two thousand and six', '2006'),
    ('tenth of November', '10th of November'), ('thirteenth of November', '13th of November'), ('thirteenth of December', '13th of December'), ('twentieth of May', '20th of May'), ('Fourth of July', '4th of July'), ('twenty-eight men', '28 men'), ('Seventeen miles', '17 miles'),
    ('three hundred feet', '300 feet'), ('eighty times', '80 times'), ('forty-five witnesses', '45 witnesses'), ('twenty minutes', '20 minutes'), ('Twenty-nine men', '29 men'), ('twelve dives', '12 dives'), ('fifteen degrees', '15 degrees'),
    ('twenty-seven feet, two inches', '27 feet, 2 inches'), ('The mud stands at twenty-eight', 'The mud stands at 28'), ('There were twenty-one, numbered', 'There were 21, numbered'), ('twenty-one hatches', '21 hatches'), ('Number eighteen is', 'Number 18 is'),
    ('hatch one', 'hatch 1'), ('hatch six', 'hatch 6'), ('hatch seven', 'hatch 7'), ('hatch nine', 'hatch 9'), ('hatch eighteen', 'hatch 18'), ('hatch twenty-one', 'hatch 21'), ('Twenty-six thousand tons', '26,000 tons'), ('fifty-six hours', '56 hours'), ('twenty-nine names', '29 names'), ('thirty years', '30 years'),
]

# ambience by picture (wind, waves, rumble): the spec decides
SOUND = 'auto'          # tools/gfx/video19.py says when paper, pencil, tape measure, sonar and the old projector are heard (all synthesised)
AMB_RULES = {
    'G': [(('images/027', 'images/002', 'images/024', 'images/025', 'story;'), (0.85, 0.70, 0.25)), (('images/003', 'images/004', 'images/018', 'images/032'), (0.40, 0.45, 0.12)), (('images/011',), (0.25, 0.35, 0.18)),
          (('images/001', 'images/009', 'images/010', 'images/012', 'images/014', 'images/015', 'images/016', 'images/017', 'images/019', 'images/020', 'images/022', 'images/023', 'images/028', 'images/029', 'images/030', 'images/031', 'sink;', 'wreck;', 'sonar;', 'curv;', 'circle;', 'roll;', 'mode=tv'), (0.02, 0.12, 0.70)),
          (('film;',), (0.12, 0.28, 0.30)), (('map;',), (0.14, 0.24, 0.18)), (('end',), (0.10, 0.22, 0.15)), (None, (0.06, 0.05, 0.22))],
}
