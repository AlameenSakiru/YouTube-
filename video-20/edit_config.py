# Edit settings for video 20, read by tools/edit/build.py (VIDEO=video-20).
# THE WALK (new look, 28 Dec 2026): NOAA's real depths of Green Bay as a painted landscape without its water, the owner's
# paintings, and drawings that look like them. One tiny walker, a yellow dot, crosses the empty bay in a day and a night, and the
# light goes with them. Every shot is drawn by tools/gfx/video20.py.
GFX_SET = 'video20'
PALETTE = None
FORMAT = 'ballot'       # only for the watermark (a small dark plate, bottom right); CHAPTERS is empty
GRADE = 'none'
XFADE = 0.24
CAPTIONS = False        # the .srt gives viewers YouTube's own captions
END_CARD = 20.0         # the longest end screen YouTube allows
END_DELAY = 3.2         # after "the firewood is still stacked in her hold" the picture stays for a moment
GAP = 3.3               # between the sections: room for a chapter page
CARD_LEAD = 2.9         # the page is up for 2.9 seconds, then the voice starts

CHAPTERS = {}
CHAPTER_SKIP = set()

# extra pauses after these words (section, words that end the line, seconds). The voice's own pauses stay.
PAUSES = [
    (1, 'took the water out', 0.7), (1, "wouldn't let go", 0.3), (1, 'front of a ship', 0.6), (1, 'nothing else', 0.6), (1, 'ship is gone', 1.2),
    (2, 'left out the water', 1.6), (2, 'are paintings', 0.5), (2, 'the other half', 0.4), (2, 'show up at all', 0.4), (2, 'where she went', 0.5),
    (3, 'ever saw her again', 0.8), (3, 'any of them', 0.4), (3, 'after that we lost her', 0.7), (3, 'under this video', 0.8),
    (4, 'bank of a river', 0.7), (4, 'in a delta', 0.5), (4, 'sign tells you so', 0.4), (4, 'drained it too', 0.5),
    (5, 'craft going ashore here', 0.5), (5, 'by a sudden storm', 0.4), (5, 'in one heap', 0.8),
    (6, 'martin knudsen', 0.3), (6, 'year to the day', 0.7), (6, 'into deep water the captain said', 0.4), (6, 'he carried to land', 0.5), (6, 'from new york', 0.3), (6, 'a single sailor', 0.6), (6, 'lake left', 0.4),
    (7, 'nothing there to notice', 0.7), (7, 'stacked with firewood', 0.5), (7, 'right way up again', 0.7), (7, 'like a roof', 0.5), (7, 'out to shipwrecks', 0.4), (7, 'back of the ship', 0.7), (7, 'but no damages', 0.5),
    (8, 'egg harbor express', 0.4), (8, "couldn't move her", 0.4), (8, 'wreckage first', 0.4), (8, 'and other wreckage', 0.5), (8, 'not among them', 0.9), (8, 'where she was lost', 0.3), (8, "wouldn't give her up", 0.4), (8, 'feet of railing', 0.6),
    (9, 'green bay octopus', 0.7), (9, 'long before', 0.3), (9, 'hoping for treasure', 0.4), (9, 'left of the ship', 0.4),
    (10, 'got here herself', 0.6), (10, 'town was gone', 0.7), (10, 'on the same night', 0.5), (10, 'put them out', 0.4), (10, 'in the tower', 0.4), (10, 'on the reef', 0.7), (10, 'never came off', 0.4),
    (11, 'are still standing', 0.7), (11, 'your house too', 0.5), (11, 'paid for it', 0.4), (11, 'turn around', 0.6), (11, 'yesterday afternoon', 0.6),
    (12, 'ship she was', 0.4), (12, 'on her side', 0.5), (12, 'the other two', 0.5), (12, 'repaired at chicago', 0.6), (12, 'anybody found her', 0.8),
    (13, 'reporting on her', 0.4), (13, 'do it anyway', 0.4), (13, 'badly hurt', 0.4), (13, 'person could eat', 0.4), (13, 'article', 0.4), (13, 'awful', 0.7), (13, 'been safe', 0.8),
    (14, 'out of the slings', 0.4), (14, 'walked on the moon', 0.4), (14, 'seventeen hours', 0.4), (14, 'blew their horns', 0.6), (14, 'go of the cables', 1.4), (14, 'the cables she floated', 2.6), (14, 'by herself', 2.6),
    (15, 'hundred of them', 0.5), (15, 'paid to keep her', 0.3), (15, 'from egg harbor', 0.4), (15, 'preserve this ship', 0.5), (15, 'she was worthless', 0.8), (15, 'summer she burned', 0.6), (15, 'my health and my life', 0.3), (15, 'out of this film', 0.6), (15, 'to rot it', 0.6), (15, 'a parking lot', 0.8), (15, 'can be found', 0.8),
    (16, 'where they are', 0.4), (16, 'anything from her', 0.5), (16, "one that's gone", 0.9), (16, 'superior cut', 0.4), (16, 'nothing else there', 0.8),
]

LOWER_THIRDS = {}
REUSE_FOCUS = []
BW_CUES = set()

# what viewers read: spoken words -> shown text (the .srt). Matched on whole words, any case.
DISPLAY = [
    ('fifty-nine years', '59 years'), ('nineteen sixty-seven', '1967'), ('below fifty feet', 'below 50 feet'), ('a hundred feet', '100 feet'), ('six hundred thousand places', '600,000 places'), ('seventy feet', '70 feet'), ('two hundred yards', '200 yards'), ('seventy-three miles', '73 miles'),
    ('eighteenth of September, sixteen seventy-nine', '18th of September, 1679'), ('fourteen men', '14 men'), ('thirty-five miles', '35 miles'), ('nineteen twenties', '1920s'), ('ten thousand and five thousand years', '10,000 and 5,000 years'), ('highway M twenty-eight', 'highway M-28'),
    ('eighty feet', '80 feet'), ('nineteen oh six', '1906'), ('seventeen twenty-eight', '1728'), ('twenty-eighth of October, eighteen ninety-one', '28th of October, 1891'), ('seventeenth of October', '17th of October'), ('twenty-eighth of October again', '28th of October again'), ('eighteen thirty-seven', '1837'), ('nineteen fourteen', '1914'),
    ('ninety-five feet', '95 feet'), ('seventeenth of September, eighteen eighty-one', '17th of September, 1881'), ('nineteen fifty-nine', '1959'), ('nineteen sixty-four', '1964'), ('a hundred and ten feet', '110 feet'), ('seventy-nine feet', '79 feet'), ('third of October, nineteen oh three', '3rd of October, 1903'), ('nineteen people aboard', '19 people aboard'),
    ('nineteen seventy-nine', '1979'), ('thirty-eight feet', '38 feet'), ('twenty-third of August, twenty twenty-three', '23rd of August, 2023'), ('eighth of October, eighteen seventy-one', '8th of October, 1871'), ('thirteen miles', '13 miles'), ('twelve hundred people', '1,200 people'), ('eight hundred of them', '800 of them'),
    ('twenty-first of October, eighteen eighty-six', '21st of October, 1886'), ('nineteen sixties', '1960s'), ('seven hundred thousand pounds', '700,000 pounds'), ('seventeen years', '17 years'), ('seventy miles', '70 miles'), ('eighteen sixty', '1860'), ('eighteen forty-six', '1846'), ('twenty-ninth of June, eighteen sixty-four', '29th of June, 1864'),
    ('a hundred and three years', '103 years'), ('forty degrees', '40 degrees'), ('fifteen or twenty minutes', '15 or 20 minutes'), ('three thousand three hundred dives', '3,300 dives'), ('a hundred and five years', '105 years'), ('Fifty years later', '50 years later'), ('nineteen sixty-nine', '1969'), ('eight inches', '8 inches'),
    ('A hundred turns', '100 turns'), ('seventeen hours', '17 hours'), ('twenty-ninth of July', '29th of July'), ('ten twenty-four', '10:24'), ('nineteen seventy-six', '1976'), ('nineteen seventy', '1970'), ('nineteen eighty-four', '1984'), ('nineteen eighty-seven', '1987'), ('twenty-five years', '25 years'), ('nineteen ninety-four', '1994'),
    ('seventeenth of September', '17th of September'), ('eighteen eighty-one', '1881'), ('two hundred and fifty years', '250 years'), ('About thirty years', 'About 30 years'), ('nineteenth century', '19th century'), ('Dellie W', 'Dellie W.'),
    ('nineteen eighty-eight', '1988'), ('August of twenty twenty-six', 'August of 2026'), ('a hundred and forty-five years', '145 years'),
]

# ambience by picture (wind, waves, rumble): the spec decides
SOUND = 'auto'          # tools/gfx/video20.py says when paper, footsteps, a bell or the sonar are heard (all synthesised)
AMB_RULES = {
    'G': [(('light=smoke', 'images/033', 'images/034', 'images/035', 'images/036', 'images/053'), (0.75, 0.10, 0.60)), (('light=storm', 'images/028', 'squall;', 'wheel;', 'images/042', 'images/015', 'images/016', 'images/009'), (0.90, 0.70, 0.30)),
          (('light=night', 'images/037', 'moon', 'jen;'), (0.42, 0.06, 0.14)), (('stand;', 'dig;', 'look=tunnels', 'crane;', 'images/002', 'images/003', 'images/004', 'images/023', 'images/044', 'turn;', 'fates;'), (0.02, 0.10, 0.70)),
          (('lv=0;', 'images/001', 'images/006', 'images/008', 'images/029', 'images/031', 'sail;', 'size;', 'rise;', 'dock;', 'images/048', 'images/049', 'images/050', 'images/056'), (0.32, 0.55, 0.12)),
          (('fly;', 'card;', 'images/005', 'images/007', 'images/010', 'images/013', 'images/014', 'images/018', 'images/040', 'images/057'), (0.62, 0.04, 0.10)), (('end',), (0.35, 0.40, 0.15)), (None, (0.12, 0.10, 0.18))],
}
