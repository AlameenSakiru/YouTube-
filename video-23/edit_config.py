# Edit settings for video 23, read by tools/edit/build.py (VIDEO=video-23).
# TWO SISTERS, ONE CLOCK (new look, 2 January 2027): film stills in two colours (the Morrell blue and on the left, the Townsend gold and on the right), one ship's clock for both,
# dark maps, drawings of the ship and her decks, pages of the 1968 report. Every shot is drawn by tools/gfx/video23.py.
GFX_SET = 'video23'
PALETTE = None
FORMAT = 'ballot'       # only for the watermark (a small dark plate, bottom right); CHAPTERS is empty
GRADE = 'none'
XFADE = 0.20
CAPTIONS = False        # the .srt gives viewers YouTube's own captions
END_CARD = 20.0         # the longest end screen YouTube allows
END_DELAY = 1.2
GAP = 2.7               # between the sections: room for the name of the part (the recording has very short pauses there)
CARD_LEAD = 2.0

CHAPTERS = {}
CHAPTER_SKIP = set()

# extra pauses after these words (section, words that end the line, seconds). The voice's own pauses stay.
PAUSES = [
    (1, 'broke in half too', 0.9), (1, 'and he hung up', 0.5), (1, 'their hands full', 0.4), (1, 'nobody answered', 1.5), (1, 'sister had broken', 0.5), (1, 'comments is enough', 0.9),
    (2, 'any other ship', 0.4), (2, 'end of the ship', 0.4), (2, 'the right hand side', 0.4), (2, 'captain about that', 0.5), (2, 'service and route specified', 0.7), (2, 'which boat it was', 0.8),
    (3, 'under this video', 0.5), (3, 'on the lake', 0.4),
    (4, 'to the other', 0.5), (4, 'gets twisted as well', 0.6), (4, 'one side', 0.4), (4, 'were anchored there', 0.5), (4, 'on the great lakes', 0.6),
    (5, 'the alarm went off', 0.7), (5, 'it should have been', 0.7), (5, 'with his coat', 0.5), (5, 'a broken pipe', 0.5), (5, 'nobody knows', 0.6), (5, 'around it and waited', 1.0), (5, "the stern didn't", 0.6), (5, 'before she sank too', 0.9), (5, 'died that tuesday', 0.6), (5, 'the only one who lived', 0.8),
    (6, 'she was overdue', 0.6), (6, 'on her sister', 0.5), (6, 'there was a crack', 0.4),
    (7, 'of the hatch', 0.5), (7, 'nobody aboard', 0.6), (7, 'into the mud', 0.5), (7, 'the same storm', 0.6), (7, 'of their kind', 0.6),
    (8, 'do with it', 0.6), (8, 'a film about her', 0.6), (8, 'less than two percent', 0.7),
    (9, 'breaks like glass', 0.6), (9, 'the middle forties', 0.8), (9, 'tear off a stamp', 0.9), (9, 'what was your guess', 0.8), (9, 'for a very long time', 0.5), (9, 'she was even built', 0.5),
    (10, 'happen to other ships', 0.5), (10, 'enough for that night', 0.6),
    (11, 'was in between', 0.6), (11, 'spain after all', 0.6), (11, 'where she broke', 0.9), (11, 'can prove it', 0.6), (11, 'before the morning', 0.5),
    (12, 'what it was like', 1.0), (12, 'very far from it', 0.7),
]

LOWER_THIRDS = {}
REUSE_FOCUS = []
BW_CUES = set()

# what viewers read: spoken words -> shown text (the .srt). Matched on whole words, any case.
DISPLAY = [
    ('the twenty-eighth of November, nineteen sixty-six', 'November 28, 1966'), ('ten minutes to midnight', '10 minutes to midnight'), ('six hundred feet of her', '600 feet of her'), ('sixty years earlier', '60 years earlier'), ('sixty years of hard work', '60 years of hard work'),
    ('Nineteen hours before', '19 hours before'), ('He was twenty-six', 'He was 26'), ('eighteen hatches', '18 hatches'), ('twenty-four feet', '24 feet'), ('about fifty rivets', 'about 50 rivets'), ('fifty miles an hour', '50 miles an hour'), ('twelve feet', '12 feet'), ('For twenty-four hours', 'For 24 hours'),
    ('two hundred and fifty to three hundred feet', '250 to 300 feet'), ('a ship of six hundred feet', 'a ship of 600 feet'), ('thirty degrees', '30 degrees'), ('twenty degrees', '20 degrees'), ('sixty-five miles an hour', '65 miles an hour'), ('twenty-five feet', '25 feet'),
    ('thirty-eight hours', '38 hours'), ('twenty-nine people', '29 people'), ('thirteen inches', '13 inches'), ('two hundred feet', '200 feet'), ('nineteen sixty-five', '1965'), ('nineteen fifty-eight', '1958'), ('a hundred miles an hour', '100 miles an hour'), ('thirty-one years old', '31 years old'),
    ('nineteen oh six', '1906'), ('After sixty years', 'After 60 years'), ('two percent', '2 percent'), ('nineteen forty-eight', '1948'), ('fifty degrees Fahrenheit', '50 degrees Fahrenheit'), ('was thirty-three', 'was 33'), ('the middle forties', 'the middle 40s'), ('if you said sixty years', 'if you said 60 years'),
    ('nineteen sixty-eight', '1968'), ('sixty years behind her', '60 years behind her'), ('sixteen old freighters', '16 old freighters'), ('Two of the sixteen', 'Two of the 16'), ('forty-five years old', '45 years old'), ('four hundred miles', '400 miles'), ('nineteen sixty-six', '1966'),
]

# ambience by picture (wind, waves, rumble)
SOUND = 'auto'          # tools/gfx/video23.py says when the clock ticks, steel creaks, paper, a knock, water or the horn are heard (all synthesised)
AMB_RULES = {
    'G': [(('=001', '=002', '=003', '=007', '=023', '=024', '=027', '=028', '=029', '=030', '=031', '=032', '=034', '=035', '=036', '=037', '=038', '=039', '=040', '=056', '=070', '=073'), (0.60, 0.60, 0.25)), (('=005', '=006', '=008', '=033', 'wind='), (0.35, 0.25, 0.20)), (('=004', '=069', '=043', '=041', '=022'), (0.35, 0.60, 0.12)),
          (('=053', '=054', '=072'), (0.02, 0.10, 0.70)), (None, (0.03, 0.02, 0.18))],
}
