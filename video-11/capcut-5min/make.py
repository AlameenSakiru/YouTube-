"""A 5-minute cut of video 11 for editing in CapCut: the voice of sections 2 to 4 joined, and 50 Flow prompts timed to it.

    python3 video-11/capcut-5min/make.py OUTDIR
"""
import json, os, re, subprocess, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
V = os.path.join(ROOT, 'video-11'); OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
ns = {}; exec(open(os.path.join(V, 'prompts.py')).read(), ns)
LOOK, ANDERSON, ANDERSON_BOW, LAKER70, LAKER = ns['LOOK'], ns['ANDERSON'], ns['ANDERSON_BOW'], ns['LAKER70'], ns['LAKER']

# (start in the 5-minute voice, style, scene). Start times come from the word timings of video 11's voice.
P = [
 ('0:00', 'M', "Wide shot of " + ANDERSON + ", tied up alone and silent at a quiet industrial dock beside dark heaps of coal in late autumn, no smoke from her funnel, no one on deck, a grey sky."),
 ('0:06', 'M', "Close shot of " + ANDERSON_BOW + ", at a quiet dock, frost on the heavy mooring lines, still dark water below, a grey morning."),
 ('0:12', 'M', "Wide shot of two small tugs nudging the bow of " + ANDERSON + " along a wide grey river in early winter, white water churning at the tugs, bare trees and industrial buildings on the bank, an overcast sky."),
 ('0:20', 'M', "Wide shot on a grey winter morning of " + ANDERSON + ", being drawn slowly by cables into a long, flooded dry-dock basin at a shipyard, high concrete walls on both sides, tall cranes above, a few workers in hard hats small on the dock walls."),
 ('0:25', 'M', "Wide shot of " + ANDERSON + ", standing dry on rows of blocks in a drained dry dock, the water gone, puddles on the concrete floor, a grey winter sky, workers small at the bottom of the dock."),
 ('0:30', 'M', "High-angle shot looking down into a long drained dry dock from its rim: a huge dark red hull resting on heavy blocks, the wet concrete floor below, a tall crane overhead, cold winter light."),
 ('0:37', 'M', "Low-angle shot from the floor of a drained dry dock: workers in hard hats and orange jackets seen from behind, walking under the dark red steel bottom of a huge ship, work lights on stands."),
 ('0:44', 'M', "Low-angle shot in a drained dry dock looking up at the stern of a huge lake freighter standing on blocks: a giant bronze propeller and a tall steel rudder above the wet concrete floor, two workers small beneath them, seen from behind."),
 ('0:52', 'M', "Medium shot from behind of a ship surveyor in a white hard hat and a high-visibility jacket shining a torch along the dark red steel plates of a huge ship's hull in a drained dry dock, welded seams in the beam of light."),
 ('0:58', 'M', "Medium-wide shot from behind of an inspector in a hard hat and a plain dark jacket holding a clipboard, walking along the floor of a drained dry dock beside a towering ship's hull."),
 ('1:04', 'M', "Wide shot at dusk of " + ANDERSON + ", standing in a drained dry dock, work lights glowing along the dock walls and under her hull, snow falling softly, blue evening light."),
 ('1:12', 'M', "Very low-angle shot from the floor of a drained dry dock looking up at " + ANDERSON_BOW + ", towering against a grey winter sky, light snow falling, heavy blocks under her keel."),
 ('1:19', 'K', "Wide shot of grey Lake Superior at dusk in November, a long freighter small on the far horizon, dark clouds beginning to gather over the water."),
 ('1:24', 'K', "Wide shot of " + LAKER70 + ", riding low in the water with a full load of iron ore, steaming out between two stone breakwaters with a small lighthouse on a grey November afternoon, dark wooded hills behind the harbour."),
 ('1:32', 'K', "Wide shot of two long 1970s lake freighters on Lake Superior at dusk, one following the other a few miles behind, both riding low with ore, a cold orange light under heavy clouds."),
 ('1:39', 'K', "Wide shot of dark storm clouds building over Lake Superior in the evening, the wind rising, whitecaps spreading across the grey water, no land in sight."),
 ('1:43', 'S', "Inside a 1970s freighter's pilothouse at night, the captain seen from behind holding a black radio handset to his ear, the green glow of a round radar screen beside him, dark windows with spray on the glass."),
 ('1:48', 'S', "Wide shot at night of two freighters' deck lights far apart on a rough dark lake, both heading toward a faint dark line of wooded shore on the horizon, spray and wind."),
 ('1:55', 'S', "Wide shot from the snow-covered deck of a big freighter plunging through heavy grey seas in daylight, spray flying over the rail, and far ahead on the horizon another long freighter, small and dark, half hidden by the waves."),
 ('2:01', 'S', "Wide shot across a stormy lake in the afternoon as a thick wall of blowing snow sweeps over the water, a long freighter far ahead fading into white, only her dark outline still visible."),
 ('2:06', 'S', "Shot from inside a 1970s freighter's pilothouse looking forward through the front windows in daylight: thick snow blowing past the glass, only the ship's own bow and the first few hatch covers visible below, then nothing but white."),
 ('2:11', 'S', "Close shot of a round 1970s radar screen glowing green in a dark pilothouse, the sweep passing over one small bright dot near the top, snow clutter speckling the screen."),
 ('2:18', 'S', "Close shot of a 1970s ship's radiotelephone set in a wooden console in a dark pilothouse, its dial glowing amber, the black handset hanging on its hook, snow streaking past the window behind, out of focus."),
 ('2:24', 'S', "Wide shot of a long freighter far off in heavy grey seas in the late afternoon, leaning slightly to one side, spray bursting over her deck, snow in the air."),
 ('2:30', 'S', "Medium shot inside a 1970s freighter's engine room, big pumps running, pipes and gauges, a crewman in overalls seen from behind checking a gauge, warm work lights."),
 ('2:35', 'S', "Close shot of a dead round radar screen, dark and blank, in a dim 1970s pilothouse at dusk, the windows beyond full of snow."),
 ('2:40', 'S', "Medium shot from behind of a ship's officer in a heavy coat and a wool cap in a 1970s pilothouse at dusk, bent over a hooded round radar screen glowing green, a radio handset in his other hand."),
 ('2:47', 'S', "Wide shot at night from a freighter's bridge looking forward through rain-streaked windows: far ahead in the dark, the faint deck lights of another ship rising and falling on huge waves, snow in the beam of the searchlight."),
 ('2:53', 'S', "Wide shot of a tall lighthouse on a rocky point in a night storm, its lamp dark, huge waves breaking on the rocks below, snow blowing across the scene."),
 ('2:57', 'S', "Close shot of a ship's wind gauge cups spinning fast on top of a freighter's mast in a gale at dusk, snow streaking past, the dark sky behind."),
 ('3:06', 'S', "Wide shot at night of huge waves pouring over the long deck of a freighter, white water racing across the hatch covers in her deck lights, snow and spray in the air."),
 ('3:11', 'S', "Wide shot inside a dark 1970s pilothouse at night, a mate seen from behind standing at the front windows with a radio handset, the green radar glow beside him, snow on the glass."),
 ('3:18', 'S', "Close shot of a gloved hand holding a black 1970s radio handset with its curled cord, the green glow of a radar screen reflected on it, darkness all around."),
 ('3:25', 'S', "Wide shot at night through snow of the deck lights of a long freighter far ahead on a heaving dark lake, small and alone, the snow almost hiding her."),
 ('3:31', 'S', "Shot through the front windows of a dark 1970s pilothouse at night: snow streaking past the glass in the ship's lights, nothing visible ahead but blackness, the window frames in silhouette."),
 ('3:36', 'S', "Wide shot inside a dark 1970s pilothouse at night, from behind: a man in a heavy coat and a cap stepping in through the door at the back, the green glow of a round radar screen ahead of him."),
 ('3:42', 'S', "Wide shot from the open bridge wing of a freighter at night after the snow has stopped: a few tiny white lights of distant ships on the far horizon, a vast stretch of dark, empty water between."),
 ('3:47', 'S', "Close shot of a pair of heavy binoculars resting on a freighter's bridge-wing rail at night, wet with spray, the empty dark lake beyond."),
 ('3:52', 'S', "Close shot of a round 1970s radar screen glowing green: three small bright dots far ahead near the edge of the screen, and an empty dark space where a closer dot should be."),
 ('3:58', 'S', "Medium shot inside a 1970s pilothouse at night, a captain seen from behind speaking into a radio handset, his other hand on the console, the windows black."),
 ('4:05', 'S', "Wide shot of " + LAKER70 + ", riding at anchor in a sheltered bay at night, her deck lights on, snow falling, and far beyond the dark wooded point huge white seas breaking on the open lake."),
 ('4:12', 'S', "Medium shot of a 1970s Coast Guard radio room at night, seen from behind: an operator in a dark sweater at a desk with a microphone, radio sets with glowing dials and a reel-to-reel tape recorder turning."),
 ('4:18', 'S', "Wide shot through a pilothouse window at night of huge black seas breaking under a dark sky, white spray thrown into the ship's lights, the window frame dark in the foreground."),
 ('4:25', 'S', "Wide shot of " + LAKER70 + ", turning back out into huge seas at night, her bow rising on a wave, a white searchlight beam from her pilothouse cutting through blowing spray and snow."),
 ('4:31', 'S', "Wide shot at night of the white searchlight beams of two freighters sweeping across huge black waves, far apart, snow in the beams, nothing else in sight."),
 ('4:37', 'K', "Wide shot at a grey, cold dawn from the rail of a freighter looking out over a heaving grey lake: far off on the water, the broken front half of a small lifeboat floating low among the waves, empty, nothing else in sight. Quiet and still."),
 ('4:45', 'K', "Wide shot of the empty grey lake at dawn after the storm, the waves still high but the sky clearing a little, no ship anywhere, a cold pale light."),
 ('4:51', 'K', "Wide shot of " + LAKER70 + ", steaming slowly across a grey morning lake after a storm, seen from far away, ice on her rails, a pale sky."),
 ('4:58', 'K', "Wide shot of " + LAKER70 + ", coming home into a harbour between two long concrete piers with small lighthouses on a cold grey day, steam rising from the water."),
 ('5:03', 'M', "Wide shot of " + LAKER + ", passing a white lighthouse on a point at sunset on calm Lake Superior, the water reflecting orange and pink, the ship in silhouette."),
]
assert len(P) == 50
lines = [s + ' ' + LOOK[st] for _, st, s in P]
for l in lines: assert l.isascii()
open(os.path.join(OUT, 'flow-prompts-5min.txt'), 'w').write('\n'.join(lines) + '\n')

# the narration each picture goes with, from the shots list
shots = json.load(open(os.path.join(OUT, 'shots5.json'))) if os.path.exists(os.path.join(OUT, 'shots5.json')) else []
import docx
from docx.shared import Pt, RGBColor
d = docx.Document()
st_ = d.styles['Normal']; st_.font.name = 'Arial'; st_.font.size = Pt(10)
d.add_heading('Video 11, 5-minute CapCut cut: 50 Flow prompts', 0)
d.add_paragraph('Voice: anderson-5min-voiceover.mp3 (5:08), sections 2 to 4 of video 11 in your own voice. '
                'Make each image in Flow (16:9, highest quality), name it 01.png to 50.png, and in CapCut place each one at the time shown. '
                'Every picture is an illustration: put a small ILLUSTRATION label on screen and tick "Altered or synthetic content: Yes".')
d.add_paragraph('Check each image for: readable text or logos anywhere; a freighter drawn like an ocean ship (every laker has her pilothouse at the bow and her funnel at the stern); '
                'faces close up; anyone in the water or hurt. The Anderson has a dark red hull and a bow painted dark red, black and pale grey.')
for i, ((t, stl, s), full) in enumerate(zip(P, lines), 1):
    p = d.add_paragraph(); r = p.add_run('%02d   at %s' % (i, t)); r.bold = True; r.font.color.rgb = RGBColor(0x1F, 0x5A, 0x7A)
    q = d.add_paragraph(full); q.paragraph_format.left_indent = Pt(14)
d.save(os.path.join(OUT, 'flow-prompts-5min.docx'))
print('wrote 50 prompts')
