# Edit settings for video 16, read by tools/edit/build.py (VIDEO=video-16).
# THE INSTRUMENT LOG, moving-water look (the user's choice, 21 Dec 2026): dark and clean, NOAA GLERL's own model of
# the Straits currents redrawn as moving water, real photographs in natural colour, clean animated diagrams.
# Chapters are opened by instrument cards drawn in the shot plan (no overlay from build.py). Every shot is drawn by
# tools/gfx/video16.py.
GFX_SET = 'video16'
PALETTE = None
FORMAT = 'ballot'       # only for the watermark (a small dark plate, bottom right); CHAPTERS is empty
GRADE = 'none'
XFADE = 0.30
CAPTIONS = False        # the .srt gives viewers YouTube's own captions
END_CARD = 20.0         # the longest end screen YouTube allows

CHAPTERS = {}
CHAPTER_SKIP = set()

# extra pauses after these words (section, words that end the line, seconds). The voice's own pauses stay.
PAUSES = [
    (1, 'one current on top of the other', 0.6), (1, 'you could both be right', 0.6), (1, 'two lanes one channel', 0.8),
    (1, 'how deep you look', 0.8),
    (2, 'deepest part of the straits', 0.6), (2, 'on balance leaves out', 0.8),
    (3, 'the meters were lost', 0.8), (3, 'one above the other', 0.8),
    (4, 'see the whole channel at once', 0.8),
    (5, 'deep layer west', 0.6), (5, 'about half', 0.6), (5, 'make the next one', 0.6),
    (6, 'then came november', 0.6), (6, 'so the water went', 0.5), (6, 'passes right through it', 1.0),
    (7, 'where a measurement comes from', 0.8),
    (8, 'a particular hour could look different', 0.8),
    (9, 'across the rest of the channel', 0.8),
    (10, 'all in the same passage', 1.0),
    (11, 'a subject for further study', 1.0),
    (12, 'which way does the water go', 0.8), (12, 'all you\'ve changed is the depth', 1.2),
]

LOWER_THIRDS = {}
REUSE_FOCUS = []
BW_CUES = set()

# what viewers read: spoken words -> shown text (the .srt). Matched on whole words, any case.
DISPLAY = [
    ('Straits of Mackinaw', 'Straits of Mackinac'),
    ('nineteen sixty-two', '1962'), ('nineteen sixty-three', '1963'), ('nineteen sixty-seven', '1967'),
    ('nineteen seventy-three', '1973'), ('nineteen seventy-six', '1976'), ('nineteen seventy-seven', '1977'),
    ('nineteen forty-four', '1944'), ('nineteen ninety-three', '1993'),
    ('twenty thirteen', '2013'), ('twenty fourteen', '2014'), ('twenty seventeen', '2017'),
    ('one hundred and seventy-nine', '179'), ('a hundred and thirty-seven years', '137 years'), ('it was sixty-nine', 'it was 69'),
    ('about eighty-five thousand', 'about 85,000'), ('about eighty thousand', 'about 80,000'), ('sixteen hundred', '1,600'),
    ('three million', '3 million'), ('ten centimeters', '10 centimeters'), ('seventy centimeters', '70 centimeters'),
    ('a hundred and ten', '110'), ('twenty-one temperature sensors', '21 temperature sensors'), ('forty meters', '40 meters'),
    ('twenty meters', '20 meters'), ('sixteen-millimeter', '16-millimeter'), ('seventy meters', '70 meters'),
    ('six kilometers', '6 kilometers'), ('a hundred kilometers', '100 kilometers'), ('eight thousand years', '8,000 years'),
    ('twenty-six hours', '26 hours'), ('three point three days', '3.3 days'), ('a hundred and thirty-six days', '136 days'),
    ('five centimeters', '5 centimeters'), ('twenty hours', '20 hours'), ('fifty years', '50 years'),
    ('seventeen times', '17 times'), ('fourteen times', '14 times'), ('a hundred meters', '100 meters'),
    ('two and a half miles', '2.5 miles'), ('a hundred days', '100 days'), ('the ninth of August', '9 August'),
    ('the fifteenth of November', '15 November'), ('the first of November', '1 November'), ('four inches', '4 inches'),
]

# ambience by picture (wind, waves, rumble): every shot has style '-'; the spec decides
_ICE = ('file=iss2005', 'file=uscg1944', 'mode=ice', 'mode=swing')
_WATER = ('flow;', 'layers;', 'file=landsat', 'file=iss2018', 'file=ferry1900', 'file=wawatam1912', 'radar', 'seesaw', 'slosh')
AMB_RULES = {
    '-': [(('quiet=1',), (0.0, 0.0, 0.0)), (_ICE, (0.30, 0.04, 0.10)), (_WATER, (0.05, 0.16, 0.06)),
          (('end',), (0.0, 0.05, 0.0)), (None, (0.03, 0.05, 0.03))],
}
