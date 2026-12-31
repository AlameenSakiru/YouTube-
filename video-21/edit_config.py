# Edit settings for video 21, read by tools/edit/build.py (VIDEO=video-21).
# A MUSEUM AT NIGHT (new look, 30 Dec 2026): the owner's paintings of the wrecks and his handmade models (dioramas), one flashlight that
# finds things on the word, the lakes as the floor plan of a building, brass plates, enamel signs, a door between the rooms.
# Every shot is drawn by tools/gfx/video21.py.
GFX_SET = 'video21'
PALETTE = None
FORMAT = 'ballot'       # only for the watermark (a small dark plate, bottom right); CHAPTERS is empty
GRADE = 'none'
XFADE = 0.24
CAPTIONS = False        # the .srt gives viewers YouTube's own captions
END_CARD = 20.0         # the longest end screen YouTube allows
END_DELAY = 2.6         # after "would like to have it back" the picture stays for a moment
GAP = 3.3               # between the sections: room for the door
CARD_LEAD = 2.9         # the door is up for 2.9 seconds, then the voice starts

CHAPTERS = {}
CHAPTER_SKIP = set()

# extra pauses after these words (section, words that end the line, seconds). The voice's own pauses stay.
PAUSES = [
    (1, "weren't even broken", 0.6), (1, 'confirmed shipwreck in the great lakes', 0.5), (1, "still haven't told", 0.8), (1, 'a ticket booth', 0.5), (1, 'say where she is', 0.4),
    (2, 'do not touch', 0.6), (2, "and he can't swim", 0.4), (2, "isn't on the plan", 0.8), (2, 'on the way out', 0.7),
    (3, 'find the jet', 0.7), (3, 'before this one', 0.5), (3, 'around the lake', 0.4), (3, 'nearly five hours', 0.4), (3, 'down without them', 0.3), (3, 'with more gunpowder', 0.8), (3, 'bottom of the lake', 0.4), (3, 'and that pump', 0.7), (3, "that's a crime", 0.4),
    (4, 'before the guard did', 0.6), (4, 'under the pump', 0.5), (4, 'last man was off', 0.3), (4, 'could say exactly where', 0.8), (4, 'down into the hold', 0.6), (4, 'has it standing', 0.3), (4, 'there are two left', 1.1),
    (5, 'supposed to be in room two', 0.8), (5, 'it was blowing hard', 0.4), (5, 'even made it to lake huron', 0.7), (5, 'been in the next room', 0.9), (5, 'close by off her stern', 0.8), (5, 'you may not try', 0.6),
    (6, 'in here has no name', 0.7), (6, 'against one shipwrecked vessel', 0.7), (6, 'had gone down with her', 0.8), (6, 'war on both sides', 0.7), (6, 'sank carrying grain', 0.4), (6, 'almost twenty feet longer', 0.5), (6, 'too she said no', 0.9), (6, 'reason to keep quiet', 0.6), (6, 'without written permission', 0.6), (6, 'in it to this day', 0.4),
    (7, 'was asleep on it', 0.4), (7, 'last of the mohicans', 0.6), (7, 'of them in a hurry', 0.5), (7, 'neither pepper nor salt', 0.9), (7, 'it went and jumped', 0.8), (7, 'stroke in his life', 0.5), (7, 'hit something hard', 0.6), (7, "ned doesn't say who", 0.7), (7, 'and it was tom', 0.3), (7, 'hold anybody else', 0.5), (7, 'have picked up twelve', 0.9), (7, 'was a good many more', 0.9), (7, 'who found the titanic', 0.6),
    (8, "there's just a wall", 0.4), (8, 'this is hms ontario', 0.6), (8, 'evening a gale came up', 0.8), (8, 'made a secret of her', 0.6), (8, 'any prisoners on it', 0.7), (8, 'they saw the windows', 0.7), (8, "couldn't get inside", 0.5), (8, 'only sunk last week', 0.9),
    (9, 'cleared away what was left', 0.9), (9, 'who love her too', 0.8), (9, 'these ships or lose her', 0.9), (9, 'upright or close to it', 0.5), (9, 'us in the comments', 0.7),
]

LOWER_THIRDS = {}
REUSE_FOCUS = []
BW_CUES = set()

# what viewers read: spoken words -> shown text (the .srt). Matched on whole words, any case.
DISPLAY = [
    ('five hundred feet', '500 feet'), ('June of two thousand eight', 'June of 2008'), ('seventeen eighty', '1780'), ('seventy feet', '70 feet'), ('thirty-five years', '35 years'), ('eighty minutes', '80 minutes'), ('eighteen years', '18 years'),
    ('December, twenty twenty-six', 'December 2026'), ('twenty twenty-six', '2026'), ('nineteen sixty-two', '1962'), ('fifty feet', '50 feet'), ('first of August, eighteen eighty', '1st of August, 1880'), ('two thousand kegs', '2,000 kegs'), ('that same year, eighteen eighty', 'that same year, 1880'),
    ('a hundred and seventy feet', '170 feet'), ('nineteen seventy-five', '1975'), ('twenty ten', '2010'), ('twenty twenty-one', '2021'), ('thirty-six known wrecks', '36 known wrecks'), ('eighteen seventy-five', '1875'), ('sixteen thousand bushels', '16,000 bushels'), ('twenty-one thousand', '21,000'),
    ('nineteen eighty-six', '1986'), ('a hundred and eighty feet', '180 feet'), ('a hundred and ten years', '110 years'), ('two thousand three', '2003'), ('a hundred feet', '100 feet'), ('eighteen thirty-four', '1834'), ('seventeen ninety-nine', '1799'), ('War of eighteen twelve', 'War of 1812'), ('eighteen eighteen', '1818'),
    ('nameless eighteen thirties schooner', 'nameless 1830s schooner'), ('fifty-six feet', '56 feet'), ('twenty feet longer', '20 feet longer'), ('twenty eleven', '2011'), ('fifth of September, twenty thirteen', '5th of September, 2013'), ('a hundred and fifty years', '150 years'),
    ('seventh of August, eighteen thirteen', '7th of August, 1813'), ('three hundred feet', '300 feet'), ('nineteen seventy-three', '1973'), ('seven hundred and fifty meters', '750 meters'), ('May of seventeen eighty', 'May of 1780'), ('twenty-two guns', '22 guns'), ('thirty-first of October', '31st of October'), ('thirty miles', '30 miles'),
    ('eighty-eight', '88'), ('a hundred and twenty', '120'), ('some thirty of them', 'some 30 of them'), ('early nineteen seventies', 'early 1970s'), ('two thousand two', '2002'), ('two hundred square miles', '200 square miles'), ('a hundred and five years', '105 years'), ('nineteen sixty-nine', '1969'), ('twenty-five years', '25 years'),
]

# ambience by picture (wind, waves, rumble): the spec decides
SOUND = 'auto'          # tools/gfx/video21.py says when a door, steps, a click, paper or the sonar are heard (all synthesised)
AMB_RULES = {
    'G': [(('file=016', 'file=023', 'file=024', 'file=030', 'file=044', 'file=045', 'file=048', 'file=049'), (0.85, 0.70, 0.30)), (('file=006', 'file=014', 'file=015', 'file=017', 'file=022', 'file=029', 'file=038', 'file=039', 'file=040', 'file=042', 'file=043', 'file=047', 'file=050', 'file=054', 'file=055', 'tally', 'grain'), (0.35, 0.50, 0.14)),
          (('file=001', 'file=003', 'file=004', 'file=005', 'file=007', 'file=008', 'file=013', 'file=019', 'file=020', 'file=021', 'file=025', 'file=026', 'file=028', 'file=031', 'file=033', 'file=037', 'file=046', 'file=052', 'file=053', 'file=058', 'file=060', 'mosaic', 'sonar', 'rope'), (0.02, 0.10, 0.70)), (None, (0.05, 0.03, 0.34))],
}
