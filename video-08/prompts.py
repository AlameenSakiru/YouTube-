# Flow image prompts for video 8. Each prompt is the scene (P) plus the look for its style (LOOK).
# Written for Google Flow: a full sentence scene, camera terms, positive phrasing, plain ASCII.
# Accuracy rules for this video:
# - Salt mines: the rock salt here is grey to light brownish-grey with faint bands, not white and glittering. Rooms are
#   wide and flat-roofed with big square pillars (room and pillar). Machines are big, low, rubber-tyred mining machines.
# - No picture claims to show the real Fairport Harbor mine or its flood: mine pictures are generic illustrations.
# - Prehistoric scenes follow the science: Dunkleosteus is stocky (2023 estimate about 13 ft) with an armoured head and
#   chest and bony jaw blades; the Silurian world had no trees, grass or land animals; Silurian reefs had no modern corals.

NOLETTER = "A clean image with plain, unmarked surfaces, vehicles and signs, and no lettering, logos, names or numbers anywhere. Cinematic 16:9 wide frame."

LOOK = {
 "L": "Shot as a modern colour documentary photograph around Lake Erie in northern Ohio, natural light, true-to-life colour, sharp detail. People are small in the frame or seen from behind. " + NOLETTER,
 "I": "Shot as a photorealistic natural history documentary reconstruction of the last ice age in the Great Lakes region, about 20,000 years ago: cold blue-white light, vast scale, barren ground with no trees and no people. " + NOLETTER,
 "V": "Shot as a photorealistic underwater natural history documentary reconstruction of a warm, shallow sea about 360 million years ago, in the Late Devonian period, over what is now Ohio: slightly murky blue-green water, soft light filtering down from above, a dark muddy sea floor, every animal scientifically accurate for the Late Devonian, with no modern fish or modern corals. " + NOLETTER,
 "S": "Shot as a photorealistic natural history documentary reconstruction of the Late Silurian period, about 420 million years ago, in a warm tropical sea: bright, hot light, clear turquoise water, and on land only bare rock and sand with no trees, no grass, no plants and no animals. " + NOLETTER,
 "M": "Shot as a modern colour documentary photograph deep underground in a rock salt mine, lit only by bright work lights, vehicle headlights and cap lamps against deep darkness. The rock salt of the walls, floor, roof and pillars is grey to light brownish-grey with faint horizontal bands, matte and rough, not white and not glittering. Fine salt dust hangs in the light beams. Miners wear hard hats with cap lamps and reflective vests and are seen from behind or small in the frame. " + NOLETTER,
 "W": "Shot as a photorealistic natural history documentary photograph of a prehistoric sea seen from just above the surface: open water to a flat horizon, soft hazy light, no land, no animals, no people and no boats. " + NOLETTER,
 "N": "Shot as a 19th-century landscape photograph, warm sepia tones, soft focus at the edges, fine grain, untouched wilderness with no people, buildings, fences or paths anywhere. " + NOLETTER,
 "H": "Shot as a 19th-century photograph, warm sepia tones, soft focus at the edges, fine grain. Every person, building, tool and item of clothing is accurate for the 1860s to 1880s around the Great Lakes. People are small in the frame or seen from behind. " + NOLETTER,
 "Y": "Shot as a 1990s colour news photograph on 35mm film in western New York, slightly faded colour, fine grain, flat overcast light. Every vehicle, piece of equipment and item of clothing is accurate for 1994 to 1996. People are small in the frame or seen from behind. " + NOLETTER,
}

ROOM = "a huge underground room cut in grey rock salt, about twenty-five feet high with a flat roof, with massive square pillars of salt standing in rows and fading into the darkness"
DUNK = "Dunkleosteus, a large, stocky armoured fish about thirteen feet long: its head and the front of its body encased in thick, dark grey bony armour plates, a large round eye set in the armour, jaws formed by sharp blades of bone instead of teeth, and behind the armour a smooth, scaleless body tapering to a shark-like tail fin"
SALTMINE_SURFACE = "a rock salt mine's surface plant: a tall steel headframe over the shaft, grey industrial buildings, a long enclosed conveyor and a huge pile of grey road salt"

P = {
1: "Wide, low shot across the floor of " + ROOM + ", a single bright lamp beam cutting through the dark from the left, and a thin stream of water creeping across the dry salt floor toward the camera, glistening in the light. Ominous, quiet, 24mm lens.",
2: "Close shot of a thin trickle of water running down a rough grey rock-salt wall, the wet streak glistening and darker than the dry salt around it, lit by a single lamp beam from the side, shallow depth of field.",
3: "Aerial photograph looking straight down at the calm grey-green surface of Lake Erie far from shore, gentle ripples and soft light, one small white boat tiny in the frame.",
4: "Wide shot of a blinding white salt flat stretching to the horizon, shallow pools of pale brine reflecting a hot, hazy sun, a dark line of reef far off where the sea begins, heat shimmer.",
5: "Wide shot from the water of a small open fishing boat on calm Lake Erie in early morning, a low, flat shoreline faint and hazy on the horizon, soft golden light on the water.",
6: "Shot looking straight down over the side of a small boat into the green water of Lake Erie, shafts of sunlight slanting down and fading into murky green depths.",
7: "Underwater shot of the soft, silty floor of Lake Erie about fifty feet down, murky green light, fine mud and sand, scattered small striped mussel shells, a few particles drifting.",
8: "Epic wide shot of the edge of an enormous continental ice sheet, a towering wall of white and blue ice hundreds of feet high stretching across the horizon, barren grey rocky ground and boulders in front of it, a cold pale sky.",
9: "Wide, low shot across smooth, polished grey bedrock carved with long, deep, parallel grooves and scratches left by moving ice, the dirty blue-white edge of a glacier towering in the background, cold light.",
10: "Wide aerial shot of a melting ice sheet's front, braided meltwater rivers pouring out from under the ice across wide plains of grey gravel and clay into muddy brown lakes, a grey sky.",
11: "Close shot of a natural cliff face of dark grey-black shale, its thin flaky layers stacked like pages of a book, some flakes broken off at the bottom, soft daylight.",
12: "A photograph taken from just above the water of a warm, calm, empty sea stretching to the horizon in every direction, gentle swells, a hazy pale sky and a soft sun, no land, no animals and nothing under the surface shown. A real photograph, not a diagram, not an illustration, no labels.",
13: "Underwater shot in murky blue-green water, the dark, shadowy silhouette of a huge, heavy-headed armoured fish emerging from the gloom toward the camera, only its outline visible, menacing.",
14: "Wide shot of a pebbly Lake Erie beach below low cliffs of dark grey shale in 1867, a man in a dark 1860s frock coat and hat, seen from behind, bending to examine the rock at the foot of the cliffs, the lake calm beyond.",
15: "Close shot of large, dark, fossilised bone plates embedded in a slab of grey-black shale on a beach, a hand in an 1860s coat cuff resting a small geologist's hammer beside them.",
16: "Underwater shot of " + DUNK + ", swimming straight toward the camera through slightly murky water, its armoured head and open bony jaws filling the centre of the frame, powerful and menacing.",
17: "Underwater close side view of the armoured head of Dunkleosteus, a prehistoric fish, its jaws slightly open: the jaw edges are smooth, continuous plates of sharp-edged bone that close like a pair of shears, with a single small bony point at the very front of each jaw and no rows of teeth, thick dark armour plates around a large round eye.",
18: "Underwater action shot of " + DUNK + ", lunging with its jaws open at a smaller, fleeing armoured fish, a burst of silt and bubbles, motion blur, no blood.",
19: "Underwater side-on wide shot of " + DUNK + ", gliding slowly above the dark muddy sea floor, its stocky, heavy body clearly visible from armoured head to tail.",
20: "Underwater wide shot of three slim early sharks, each about five feet long with broad triangular fins, a blunt snout and a tall crescent-shaped tail, swimming past in a loose group through blue-green water.",
21: "Wide shot of a river valley today, a shallow river running over flat rock between tall cliffs of dark grey shale, autumn trees in orange and gold along the top of the cliffs, soft daylight.",
22: "Wide shot inside a dim natural history museum hall, a huge armoured fossil fish skull with bony jaw blades mounted in a glass case under spotlights, a few visitors seen from behind, quiet and reverent.",
23: "Close shot of the wall of a limestone quarry, thick layers of grey limestone and tan dolomite stacked in bands, small fossil shells visible in the rock, bright daylight.",
24: "Underwater shot of an ancient reef in clear, sunlit, shallow water, built from honeycomb corals, horn-shaped corals and layered sponge mounds, with sea lilies on long stalks swaying among them, no modern corals and no fish.",
25: "Extreme close-up of a rough wall of grey rock salt, small cube-shaped crystal faces catching the beam of a lamp, faint bands in the salt, deep shadows.",
26: "Wide shot of a tall freshly cut face of grey rock salt in a salt mine, faint horizontal bands running across it, lit by work lights, a large mining machine parked small at its foot for scale.",
27: "Wide shot from a barren rocky shore of bare grey rock and sand looking out over a warm, shallow, turquoise tropical sea, a hazy sun high in the sky, the land completely bare with no plants of any kind.",
28: "Aerial wide shot of an endless shallow turquoise sea spread over flat land, sandbars and pale shallows visible through the clear water, a hazy horizon, bright tropical light.",
29: "Underwater wide shot of a Silurian reef in clear, sunlit, shallow water: honeycomb-shaped corals, horn-shaped corals, layered sponge mounds and sea lilies on long stalks, small lamp shells on the sea floor, no fish and no modern corals.",
30: "Aerial shot of a narrow channel cutting through a long reef, bright seawater flowing through the gap into a calm, pale, shallow lagoon behind the reef, hot hazy light.",
31: "Wide shot of a shallow lagoon drying under a blazing sun, its edges crusted with white salt, cracked crust spreading inward, the remaining water pale and still, barren land beyond.",
32: "Macro shot of clear, blade-shaped gypsum crystals growing in a shallow pool of warm brine, sunlight shining through them, tiny bubbles on the crystals.",
33: "Wide shot of a vast flat expanse of white layered salt crust as a thin, glassy sheet of seawater spreads back over it from the distance, reflecting the hazy sky.",
34: "Extreme macro shot of a clear, cube-shaped salt crystal backlit against darkness, tiny trapped drops of liquid and little bubbles visible inside it like frozen specks, glowing softly.",
35: "Wide shot of " + SALTMINE_SURFACE + " on the shore of Lake Erie beside a harbour, a grey winter sky, the lake calm.",
36: "Shot looking straight up a deep, round, concrete-lined mine shaft from its bottom, steel guide rails and cables running up the walls, a tiny circle of daylight far above, dark and vertiginous.",
37: "Wide shot in a salt mine of a large, low mining machine with a long, flat cutting arm reaching forward at floor level, cutting a deep horizontal slot along the bottom of a grey salt face, salt dust flying in its headlights.",
38: "Wide shot in a salt mine of a rubber-tyred drilling rig with two long hydraulic drill booms boring holes into a grey salt face, two miners in hard hats and reflective vests standing well back, seen from behind.",
39: "Wide shot from far back down a long salt mine tunnel of a thick cloud of grey salt dust billowing out of a mine room just after a blast, work lights glowing through the dust, nobody nearby.",
40: "Wide shot of a large, low-profile underground loader with a big front bucket scooping into a pile of broken grey salt chunks, its headlights blazing, a big underground haul truck waiting behind it.",
41: "Epic wide shot of " + ROOM + ", lit by work lights, a single miner in a hard hat and reflective vest standing tiny in the middle of the frame for scale, seen from behind.",
42: "Wide, dim shot of an empty underground room cut in grey rock salt, massive square salt pillars, a thin film of still water covering the floor and reflecting the pillars and a single distant light, silent and eerie.",
43: "Wide shot down a long, straight underground main tunnel cut in grey rock salt, a conveyor belt running along one side and disappearing to a vanishing point far away, lights spaced along the roof.",
44: "Wide shot of an underground workshop carved out of grey rock salt, a large plain grey mining loader partly assembled under bright work lights, its huge wheels and bucket on stands beside it, mechanics seen from behind.",
45: "Wide shot from behind of a lone miner in a hard hat with a cap lamp and reflective vest walking along a quiet, dry tunnel cut in grey rock salt, warm light, fine dust hanging in the beam.",
46: "Wide night shot of huge mountains of grey road salt at a lakeside dock under bright floodlights, front loaders working at their foot, snow falling through the light, the dark lake beyond.",
47: "Wide shot of a white pickup truck with its headlights on driving along a wide, flat underground road through a vast tunnel cut in grey rock salt, huge salt pillars on both sides, darkness beyond the lights.",
48: "Wide shot at sunset of " + SALTMINE_SURFACE + " beside a harbour on the shore of Lake Huron, a long lake freighter tied up at the dock, the sky orange and the lake calm.",
49: "Wide shot of a natural salt spring in an untouched old forest, clear brine seeping out over flat stones that are crusted white with salt, a white-tailed deer drinking at the edge, soft morning light through the trees. Wilderness only: no people, no buildings, no fences and no paths.",
50: "Wide shot in 1866 of a tall wooden oil-drilling derrick with a small steam engine and a wooden shed beside it, on the bluffs above the shore of Lake Huron, a few workmen in 1860s clothes seen from behind, the lake grey beyond.",
51: "Wide shot in 1886 of a wooden drilling derrick by an industrial lakeshore, brick factory buildings and tall smoking chimneys behind it, workmen in 1880s clothes seen from behind, a hazy sky.",
52: "Wide night shot of a plain orange salt truck with its amber lights flashing, driving along a snowy highway and spreading a fan of road salt from the back, snow falling in its headlights.",
53: "Low shot at night of car headlights on a wet, salted winter road, slush and salt spray kicking up from the tyres, dirty snowbanks along the sides, orange streetlights.",
54: "Wide interior shot of a large round salt storage dome, its wooden walls curving up to a peak, the pile of grey road salt inside low and nearly gone, a single loader parked, daylight through the door.",
55: "Extreme macro shot of a chunk of grey rock salt sitting in clear water, its edges rounding and dissolving, swirls of denser salty water curling away from it, lit from the side against a dark background.",
56: "Close shot of the side of a massive pillar of grey rock salt in a mine, its face slightly bulging outward, fine cracks running across it, lit by a lamp from below, deep shadows.",
57: "Wide shot of a brine well in a grassy field today: a small cluster of steel valves and pipes rising out of the ground inside a low fence, a pipeline running away across the field, overcast sky.",
58: "Wide shot of a dark, flooded salt mine tunnel, black still water filling it, the beam of a single lamp reflecting on the surface, the tunnel disappearing into darkness.",
59: "Wide shot in early spring 1994 of " + SALTMINE_SURFACE + ", set in a broad green valley of farmland with fields and woods, overcast sky.",
60: "Wide shot from behind of a group of 1990s miners in hard hats with cap lamps and coveralls walking into a wide tunnel cut in grey rock salt, their lamps lighting the way.",
61: "Wide shot of a salt mine room where part of the roof has fallen, huge broken slabs of grey rock piled across the floor, dust hanging in the beam of a single lamp, nobody present.",
62: "Wide shot of water pouring in a thick stream from a jagged crack in the roof of a salt mine tunnel, splashing onto the grey salt floor and spreading, lit by a lamp, nobody present.",
63: "Wide shot of large pumps and thick steel pipes laid along a salt mine tunnel, water covering the floor, hoses running into the dark, 1990s equipment, work lights.",
64: "Wide shot of a truck-mounted drilling rig working in a snow-covered farm field in a valley, its mast raised, 1990s pickup trucks parked nearby, workers small in the frame.",
65: "Wide shot of a large underground loader working at a grey salt face, its headlights blazing, water spreading across the floor of the tunnel behind it, 1990s, urgent.",
66: "Wide shot of the silent, shut-down surface buildings of a salt mine in a farm valley, the headframe and buildings standing empty under a heavy grey sky, bare trees.",
67: "Wide shot of a large, round sinkhole about two hundred feet wide that has opened in a farm field, steep sides of broken earth, muddy water at the bottom, a rural road and a fence line nearby, overcast sky.",
68: "Close shot of a long, jagged crack running diagonally up the brick wall of an old rural building, the mortar broken along it.",
69: "Wide shot of a white farmhouse with a front porch in the countryside, a well casing with a small cap standing in the yard, bare trees, overcast early spring.",
70: "Wide shot from behind of two scientists in field jackets lowering a sampling device into a monitoring well in a grassy field, a pickup truck with equipment parked nearby, overcast.",
71: "Wide shot of " + SALTMINE_SURFACE + " on a grey winter shore of Lake Erie, the lake dark and choppy beyond, light snow on the ground, overcast sky.",
72: "Wide shot of an empty tunnel cut in grey rock salt, several mining vehicles parked in a line with nobody around, the work lights still on, silent.",
73: "Wide shot of an empty steel mine elevator cage standing open at the bottom of a shaft, light falling from far above, the salt tunnel in front of it empty.",
74: "Wide shot at dusk of a mine's tall steel headframe and grey buildings, a few pickup trucks parked in a gravel lot in front, an overcast sky, lights coming on.",
75: "Wide shot of the stone steps and columns of a county courthouse in winter, snow along the steps, bare trees, overcast sky, a few people far off seen from behind.",
76: "Wide shot of a university campus in autumn, old stone buildings with tall windows, a lawn covered in fallen leaves, students small and seen from behind.",
77: "Wide shot from behind of a geologist in a hard hat with a bright headlamp examining a wet, dark patch on a grey rock-salt wall in a mine, holding a notebook.",
78: "Wide shot of a quiet lakeside neighbourhood on the Lake Erie shore on a calm day, houses among trees, a small beach and the lake blue and still beyond.",
79: "Wide shot of the main street of a small Ohio town in winter, snow on the roofs and sidewalks, a plain snowplough truck passing, overcast sky.",
80: "Wide shot from behind of a miner in a hard hat shining a bright handheld light up at the flat roof of a room in grey rock salt, steel rock bolts with square plates set in rows in the roof.",
81: "Aerial wide shot at golden hour of a Great Lakes shoreline, calm water glowing in the low sun, forests, small towns and farmland along the shore, a vast lake to the horizon.",
}

THUMBS = [
 "A dramatic cutaway view: at the top, the calm grey-green surface of Lake Erie with a tiny boat; below it, layer upon layer of dark rock; and at the very bottom, far below, a huge underground room cut in grey rock salt with massive pillars, lit by work lights, with water flooding in across the floor. The left third of the frame is dark rock. High contrast, cinematic. " + NOLETTER,
 "Wide shot deep in a salt mine: water pouring from a crack in the flat roof of a huge room cut in grey rock salt, massive pillars, a single miner in a hard hat with a cap lamp seen from behind, standing small in the beam of light, tense. The right third of the frame is dark. High contrast, cinematic. " + NOLETTER,
 "Underwater shot of Dunkleosteus, a huge stocky prehistoric armoured fish with a dark plated head and bony jaw blades, swimming toward the camera out of murky blue-green water. The left third of the frame is dark water. High contrast, cinematic, scientifically accurate. " + NOLETTER,
]
