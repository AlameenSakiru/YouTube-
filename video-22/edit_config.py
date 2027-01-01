# Edit settings for video 22, read by tools/edit/build.py (VIDEO=video-22).
# THE EVIDENCE TABLE (new look, 1 January 2027): real photos, letters, charts, blueprints and things from the court file on a dark oak table,
# the owner's colored chalk sketches for what the witnesses told, realistic paintings for the wreck today, manila tags for the words, ballots for the viewer.
# Every shot is drawn by tools/gfx/video22.py.
GFX_SET = 'video22'
PALETTE = None
FORMAT = 'ballot'       # only for the watermark (a small dark plate, bottom right); CHAPTERS is empty
GRADE = 'none'
XFADE = 0.20
CAPTIONS = False        # the .srt gives viewers YouTube's own captions
END_CARD = 20.0         # the longest end screen YouTube allows
END_DELAY = 0.0
GAP = 2.9               # between the sections: room for the tag with the title of the part
CARD_LEAD = 2.3

CHAPTERS = {}
CHAPTER_SKIP = set()

# extra pauses after these words (section, words that end the line, seconds). The voice's own pauses stay.
PAUSES = [
    (1, 'nothing to pull on', 1.0), (1, 'he wanted a souvenir', 0.6), (1, 'still on their chains', 0.5), (1, 'watched it being shut', 0.7), (1, 'one word is enough', 1.2),
    (2, 'put in an elevator', 0.4), (2, 'roof over all of hers', 0.4), (2, 'tell us about it', 1.0), (2, 'cut it the year before', 0.6),
    (3, 'usual thing to do', 0.4), (3, 'the sturgeon bay canal', 0.5), (3, 'he tied her up', 0.6), (3, 'even seen it', 0.6),
    (4, 'wake everybody up', 0.5), (4, 'valves were all right', 0.8), (4, 'water under her now', 0.6), (4, 'into the last boat', 0.6), (4, 'steal the vessel from him', 0.8), (4, 'chopped the rope', 0.8), (4, 'and she was gone', 1.6),
    (5, 'over the wreck', 0.5), (5, 'got the bends', 0.6), (5, 'squirted it on the glass', 0.6), (5, 'that it turns on', 0.5), (5, 'came to six inches', 0.7), (5, 'heavy woolen gloves', 0.7), (5, 'cut the notch for him', 0.4),
    (6, 'set that figure themselves', 0.5), (6, 'days looking for it', 0.6), (6, 'never told him to', 0.6), (6, 'and no rock', 0.6), (6, 'a surprising corroboration', 0.7), (6, 'day that they testified', 0.5), (6, 'hear the other side', 1.0),
    (7, 'seven or eight pieces', 0.5), (7, 'heard about her', 0.6), (7, 'engineer james hidden', 0.4), (7, 'water in the photographs', 0.5), (7, 'found out why', 0.9), (7, 'five inches under her', 0.6), (7, 'boats down when he did', 0.4), (7, 'probably have killed somebody', 0.5),
    (8, 'things it was for', 0.7), (8, 'still have signed it', 0.6), (8, 'done a third time', 0.6), (8, 'to tell it again', 0.6), (8, 'pay its own costs', 0.5), (8, 'been open or shut', 0.4),
    (9, 'mousetrap on the wall', 0.6), (9, 'went to the dump', 0.7), (9, 'years they still agree', 0.6), (9, 'it got that way', 0.5), (9, 'make of six inches', 0.9), (9, 'one of those divers', 1.1), (9, 'what changed it', 1.0),
]

LOWER_THIRDS = {}
REUSE_FOCUS = []
BW_CUES = set()

# what viewers read: spoken words -> shown text (the .srt). Matched on whole words, any case.
DISPLAY = [
    ('more than nine hundred pages', 'more than 900 pages'), ('fourteen pictures', '14 pictures'), ('two hundred feet', '200 feet'), ('eighteen eighty-seven', '1887'), ('In nineteen nineteen', 'In 1919'), ('Nineteen twenty-four had', '1924 had'),
    ('three hundred and fifty thousand dollars', '$350,000'), ('a hundred and twenty-five thousand', '$125,000'), ('half a million', 'half a million dollars'), ('nineteen fifties', '1950s'), ('nineteen cars', '19 cars'), ('found twenty-two', 'found 22'),
    ('three hundred feet long', '300 feet long'), ('December third', 'December 3'), ('eleven twenty-five', '11:25'), ('a thirty-pound lead', 'a 30-pound lead'), ('in nineteen twenty-five', 'in 1925'), ('eighty pounds', '80 pounds'), ('fifteen minutes', '15 minutes'), ('September fourth', 'September 4'),
    ('February, nineteen twenty-six', 'February 1926'), ('a hundred and seventy thousand dollars', '$170,000'), ('forty-five degrees', '45 degrees'), ('eleven and a half degrees', '11½ degrees'), ('seventeen holes', '17 holes'), ('forty-eight', '48'), ('February twenty-third', 'February 23'),
    ('June of nineteen twenty-seven', 'June 1927'), ('June of nineteen twenty-eight', 'June 1928'), ('September nineteenth', 'September 19'), ('twenty thirteen', '2013'), ('forty-three feet', '43 feet'), ('nineteen seventy-nine', '1979'), ('five and seven-eighths', '5⅞ inches'),
]

# ambience by picture (wind, waves, rumble): the spec decides
SOUND = 'auto'          # tools/gfx/video22.py says when paper, pencil, a knock, water, the horn or the bell are heard (all synthesised)
AMB_RULES = {
    'G': [(('file=016', 'file=017', 'file=018', 'file=026', 'file=028', 'file=029', 'file=030', 'file=neg', 'file=025', 'file=001', 'file=002', 'file=003', 'file=015'), (0.55, 0.60, 0.20)), (('file=barge', 'file=031', 'file=034', 'file=032', 'file=046', 'file=053', 'file=012', 'file=014'), (0.25, 0.40, 0.12)),
          (('file=005', 'file=033', 'file=035', 'file=036', 'file=037', 'file=038', 'file=039', 'file=040', 'file=041', 'file=042', 'file=056', 'file=057', 'file=058', 'file=059', 'file=060', 'file=061', 'file=062', 'file=063', 'file=064'), (0.02, 0.10, 0.70)), (None, (0.03, 0.02, 0.20))],
}
