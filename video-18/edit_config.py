# Edit settings for video 18, read by tools/edit/build.py (VIDEO=video-18).
# THE COUNTDOWN NEWSREEL (new look, 24 Dec 2026): white ink on dark slate like the cards of a silent film, real film of 1917,
# real photographs and newspapers, cold blue for the U-boat, warm amber for the steamer, and a plate that counts her days.
# Every shot is drawn by tools/gfx/video18.py.
GFX_SET = 'video18'
PALETTE = None
FORMAT = 'ballot'       # only for the watermark (a small dark plate, bottom right); CHAPTERS is empty
GRADE = 'none'
XFADE = 0.26
CAPTIONS = False        # the .srt gives viewers YouTube's own captions
END_CARD = 20.0         # the longest end screen YouTube allows
GAP = 2.9               # between the sections: room for a chapter card
CARD_LEAD = 2.5         # the card is up for 2.5 seconds, then the voice starts

CHAPTERS = {}
CHAPTER_SKIP = set()

# extra pauses after these words (section, words that end the line, seconds). The voice's own pauses stay.
PAUSES = [
    (1, 'the u boat is empty', 0.5), (1, 'nobody can find her', 0.5), (1, 'one year to live', 0.9), (1, "darker than the u boat's", 0.3),
    (2, 'u c ninety seven', 0.3), (2, 'destroy them', 0.5), (2, 'within a year', 0.5), (2, 'that was day one', 1.0),
    (3, "it wasn't enough", 0.3), (3, 'or abandoned', 0.5), (3, 'god with us', 0.7), (3, 'a german periscope', 0.8), (3, 'the victims of german u boats', 1.0),
    (4, 'line under this video', 0.5), (4, 'of her year was gone', 0.5), (4, 'where it had been done', 0.9),
    (5, 'none of it was true', 1.2), (5, 'she never sank a ship', 0.5), (5, 'hers was real', 0.6), (5, 'on her way there', 0.5),
    (6, 'boat built for thirty two', 0.6), (6, 'she stayed where she was', 0.8),
    (7, 'cherry avenue and weed street', 0.6), (7, 'have sent the letter', 0.5), (7, 'her year ran out', 0.7), (7, 'to find out why', 0.6),
    (8, 'july nineteen twenty one', 0.6), (8, "so that's the answer", 0.5), (8, 'way back to the sea', 0.7), (8, 'been built with', 0.5),
    (9, 'eight hundred people died', 1.4), (9, 'her name was the eastland', 1.6), (9, 'lie down in the water', 0.5),
    (10, 'in front of her guns', 0.3), (10, 'so close to the firing', 0.5), (10, 'went into the u boat', 1.6), (10, 'others said fifteen', 0.4), (10, 'four days to spare', 0.5), (10, 'the lie was in it', 1.4),
    (11, 'they had found nothing', 0.5), (11, 'before they found her', 0.5), (11, 'lying in lake michigan', 0.8),
    (12, 'where the navy put her', 0.4), (12, 'never hurt a soul', 0.4), (12, 'people died on her', 0.9), (12, "u boat that's still here", 1.1), (12, 'which one was it', 0.4),
]

LOWER_THIRDS = {}
REUSE_FOCUS = []
BW_CUES = set()

# what viewers read: spoken words -> shown text (the .srt). Matched on whole words, any case.
DISPLAY = [
    ('U C ninety-seven', 'UC-97'), ('seventh of June, nineteen twenty-one', '7th of June, 1921'), ('seventeenth of March, nineteen eighteen', '17th of March, 1918'), ('eleventh of November', '11th of November'),
    ('twenty-third of March, nineteen nineteen', '23rd of March, 1919'), ('third of April', '3rd of April'), ('twenty-seventh of April', '27th of April'), ('twenty-ninth of June', '29th of June'), ('ninth of July', '9th of July'),
    ('first of July, nineteen twenty-one', '1st of July, 1921'), ('twenty-fourth of July, nineteen fifteen', '24th of July, 1915'), ('nineteen oh three', '1903'), ('nineteen eighteen', '1918'), ('nineteen nineteen', '1919'), ('nineteen twenty-one', '1921'),
    ('nineteen twenty', '1920'), ('nineteen sixty-seven', '1967'), ('nineteen ninety-two', '1992'), ('nineteen forty-three', '1943'), ('twenty twenty-four', '2024'), ('twenty sixteen', '2016'),
    ('a hundred and eighty-five feet', '185 feet'), ('thirty-two men and fourteen mines', '32 men and 14 mines'), ('five thousand', '5,000'), ('built for thirty-two', 'built for 32'), ('twenty-four stops', '24 stops'), ('twenty-four days', '24 days'),
    ('a hundred and forty square miles', '140 square miles'), ('a hundred and fifty and three hundred feet', '150 and 300 feet'), ('fifty million dollars', '50 million dollars'), ('seventeen minutes past eight', '8:17'),
    ('seventy-one years', '71 years'), ('Seventy-seven years', '77 years'), ('thirty miles', '30 miles'), ('thirty feet', '30 feet'), ('eight hundred people', '800 people'), ('two thousand people', '2,000 people'), ('Twenty-five days', '25 days'),
]

# ambience by picture (wind, waves, rumble): the spec decides
SOUND = 'auto'          # tools/gfx/video18.py says when the projector runs, the plate turns, the paper slides and the guns fire (all synthesised)
AMB_RULES = {
    'G': [(('images/008',), (0.80, 0.70, 0.25)), (('images/023', 'images/024', 'sonar', 'depth;', 'area;'), (0.02, 0.10, 0.80)), (('images/006', 'images/018', 'images/019', 'dial;', 'deck-3062'), (0.06, 0.05, 0.50)),
          (('images/007', 'images/002', 'images/021', 'images/022', 'images/001', 'images/003', 'images/009', 'images/011', 'images/012', 'uc97-under-tow', 'lusitania', 'milwaukee', 'fish;', 'clip='), (0.26, 0.50, 0.12)),
          (('images/020',), (0.50, 0.12, 0.12)), (('map;', 'boat;', 'six;', 'two;', 'steam;'), (0.14, 0.22, 0.20)), (('end',), (0.18, 0.34, 0.15)), (None, (0.12, 0.05, 0.26))],
}
