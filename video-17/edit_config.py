# Edit settings for video 17, read by tools/edit/build.py (VIDEO=video-17).
# THE OPEN FILE (new look, 23 Dec 2026): real pages of the Coast Guard's file on a dark table, our marks in orange,
# one drawing of the ship that returns, real photographs, and a few illustrations in a 1970s colour-slide look.
# Every shot is drawn by tools/gfx/video17.py.
GFX_SET = 'video17'
PALETTE = None
FORMAT = 'ballot'       # only for the watermark (a small dark plate, bottom right); CHAPTERS is empty
GRADE = 'none'
XFADE = 0.26
CAPTIONS = False        # the .srt gives viewers YouTube's own captions
END_CARD = 20.0         # the longest end screen YouTube allows

CHAPTERS = {}
CHAPTER_SKIP = set()

# extra pauses after these words (section, words that end the line, seconds). The voice's own pauses stay.
PAUSES = [
    (1, 'general condition satisfactory', 0.7), (1, 'she has ten days left', 1.2), (1, 'under lock and key', 0.7), (1, 'rightly or wrongly', 0.6),
    (2, 'six days later she was gone', 0.9), (2, "what isn't written down", 0.5),
    (3, 'a whole folder about hatch fourteen', 0.4),
    (4, 'a rivet hole in the edmund fitzgerald', 0.8), (4, "it's blank", 0.6), (4, 'small box accept', 0.6), (4, 'closed with no further action', 0.6),
    (5, 'not as a result of this grounding', 0.8), (5, 'what sank her', 0.4),
    (6, 'fix it in the winter', 0.6), (6, 'it had worked', 0.8),
    (7, 'hold on to that', 0.8),
    (8, 'yes both of them', 0.4), (8, 'we are holding our own', 1.8), (8, 'twenty nine men were on board', 0.7), (8, "they weren't due until spring", 0.8),
    (9, 'heard lock and key', 0.6), (9, 'need it at the end', 0.5),
    (10, 'into the ship in any sea condition', 0.4), (10, 'in any sea condition in any sea condition', 0.9), (10, 'no line for the clamps', 1.0),
    (10, 'and the form never asked', 0.9), (10, 'like everything else', 0.6),
    (11, 'no shoal there at all', 0.4), (11, 'nobody has proved any of it', 0.6),
    (12, "it isn't in the scan", 1.1), (12, 'this case be closed', 0.8), (12, 'hatch coamings hatch covers', 0.6), (12, 'to put them there', 1.0),
    (12, 'lake superior nineteen seventy five', 1.0), (12, 'the one thing that mattered', 0.5),
]

LOWER_THIRDS = {}
REUSE_FOCUS = []
BW_CUES = set()

# what viewers read: spoken words -> shown text (the .srt). Matched on whole words, any case.
DISPLAY = [
    ('one April, nineteen seventy-six', '1 April 1976'), ('Eleven November, nineteen seventy-five', '11 November 1975'), ('Oh eight hundred', '0800'),
    ('nineteen sixty-three', '1963'), ('nineteen sixty-eight', '1968'), ('nineteen sixty-nine', '1969'), ('nineteen seventy-one', '1971'), ('nineteen seventy-two', '1972'),
    ('nineteen seventy-three', '1973'), ('nineteen seventy-four', '1974'), ('nineteen seventy-five', '1975'), ('nineteen seventy-six', '1976'), ('nineteen seventy-seven', '1977'),
    ('nineteen seventy-eight', '1978'), ('nineteen fifty-nine', '1959'), ('nineteen sixty', '1960'), ('nineteen seventy', '1970'),
    ('Four hundred and seven', '407'), ('seven hundred and twenty-nine feet', '729 feet'), ('one thousand, four hundred and twenty-eight', '1,428'),
    ('two thousand, one hundred dollars', '$2,100'), ('Twenty-six thousand tons', '26,000 tons'), ('three feet, three and a quarter inches', '3 feet 3\u00bc inches'),
    ('five hundred and thirty feet', '530 feet'), ('a hundred and seventy feet', '170 feet'), ('Thirty-six feet', '36 feet'), ('eighty-four of those welds', '84 of those welds'),
    ('sixty-eight clamps', '68 clamps'), ('hatch thirteen', 'hatch 13'), ('hatch fourteen', 'hatch 14'), ('hatch fifteen', 'hatch 15'), ('hatch sixteen', 'hatch 16'), ('hatch twenty-one', 'hatch 21'),
    ('ninth of November', '9th of November'), ('fourth of November', '4th of November'), ('eighteenth of March', '18th of March'), ('thirty-first of October', '31st of October'),
    ('twenty-nine men', '29 men'),
]

# ambience by picture (wind, waves, rumble): the spec decides
_STORM = ('images/048', 'images/049', 'images/067', 'images/062', 'images/059', 'images/012')
_WATER = ('images/052', 'images/075', 'images/045', 'images/040', 'images/077', 'images/042', 'images/009', 'images/013', 'images/014', 'images/001', 'anderson', 'images/041',
          'video-04/', 'video-07/', 'video-10/', 'tug-mist', 'video-03/images/007', 'touch;', 'prop;')
SOUND = 'auto'          # tools/gfx/video17.py says when paper slides and the pencil marks (all synthesised)
AMB_RULES = {           # (wind, waves, rumble); levels matched to videos 15 and 16
    'G': [(('q=We are holding our own',), (0.60, 0.50, 0.25)), (_STORM, (0.80, 0.70, 0.25)), (('images/076', 'images/005'), (0.55, 0.12, 0.12)), (_WATER, (0.24, 0.50, 0.12)),
          (('hulett', 'images/002', 'images/003', 'images/010', 'images/008', 'macarthur', 'lock;', 'video-05/images/066'), (0.20, 0.18, 0.32)), (('mode=wet', 'mode=give'), (0.26, 0.50, 0.20)), (('end',), (0.12, 0.22, 0.10)),
          (None, (0.10, 0.02, 0.30))],
}
