# Flow image prompts for video 9. Each prompt is the scene (P) plus the look for its style (LOOK).
# Written for Google Flow: a full sentence scene, camera terms, positive phrasing, plain ASCII.
# Accuracy rules for this video:
# - The bottom of Lake Superior is NOT the sea: no coral, seaweed, kelp, starfish, crabs or colourful fish. It is a plain of
#   fine grey-brown silt and sand with scattered rocks, in total darkness, with tiny white particles drifting like snow.
# - Nothing is a frame from the real dives. The robot, the boats and the people are general illustrations: no logos, no
#   names, no faces. The real expedition's footage is not copied.
# - The 1985 submarine (Johnson Sea Link II): a big clear sphere at the front with two people in it, a frame of tubes and
#   tanks behind, about 22 feet long. No lettering on it.
# - The animals follow the science (see the descriptions below). The kiyi has never been photographed alive in its
#   habitat, so its picture is labelled as an illustration in the video.
# - The beer can has no brand: a plain can.

NOLETTER = "A clean image with plain, unmarked surfaces, vehicles, boats and equipment, and no lettering, logos, names or numbers anywhere. Cinematic 16:9 wide frame."
NOSEA = "This is a deep freshwater lake, so there is no coral, no seaweed, no kelp, no starfish, no crabs and no colourful fish."

LOOK = {
 "D": "Shot as a real underwater photograph taken by a small remotely operated vehicle about 1,300 feet down in a cold freshwater lake. The only light is the cold white light of the vehicle's own LED lamps: a pool of light that fades quickly into total blackness. Tiny white particles drift through the water like slow snow. Muted grey and brown colours. " + NOSEA + " " + NOLETTER,
 "B": "Shot as a modern colour documentary photograph on Lake Superior near Munising, Michigan, in early June: cool natural light, true-to-life colour, sharp detail. People wear outdoor jackets and life vests and are seen from behind or small in the frame. " + NOLETTER,
 "E": "Shot as a mid-1980s colour photograph on 35mm film: slightly faded colour, fine grain, soft natural light. Every person, vessel, piece of equipment and item of clothing is accurate for 1985. People are seen from behind or small in the frame. " + NOLETTER,
 "U": "Shot as a mid-1980s underwater photograph taken from a research submarine about 1,300 feet down in a cold freshwater lake: lit only by the submarine's warm yellowish floodlights, slightly soft and grainy, a pool of light fading into total blackness, tiny particles drifting in the water. " + NOSEA + " " + NOLETTER,
 "T": "Shot as a mid-1980s colour photograph on 35mm film: slightly faded colour, fine grain, soft indoor light. Any handwriting or typing in the picture is small and blurred so that it cannot be read. People are seen from behind or only their hands are shown. " + NOLETTER,
 "A": "Shot as a real underwater close-up photograph in a very deep, cold freshwater lake: one narrow beam of white light against black water, sharp detail, natural colours, tiny particles drifting. The animal is scientifically accurate. " + NOSEA + " " + NOLETTER,
 "N": "Shot as a modern colour documentary photograph aboard a fisheries research boat on Lake Superior on a grey, cool day: natural light, true-to-life colour. The crew wear orange waterproof overalls, gloves and life vests and are seen from behind, with faces hidden. " + NOLETTER,
 "M": "Shot as a 1969 colour photograph taken on the surface of the Moon during an Apollo landing: harsh, low sunlight, long sharp shadows, fine grey dust, a deep black sky. The space suit and equipment are accurate for Apollo. " + NOLETTER,
 "R": "Shot as a photorealistic natural history documentary reconstruction of the middle of North America about 1.1 billion years ago: bare dark rock and glowing lava, no plants, no animals, no people and no buildings anywhere, a hazy, smoky sky. " + NOLETTER,
 "I": "Shot as a photorealistic natural history documentary reconstruction of the last ice age in the Great Lakes region, about 20,000 years ago: cold blue-white light, vast scale, barren ground with no trees and no people. " + NOLETTER,
 "O": "Shot as a black-and-white photograph from the late 1930s: fine grain, soft contrast, everything accurate for the period, nobody in the picture. " + NOLETTER,
}

FLOOR = "the floor of a very deep lake, a flat plain of fine grey-brown silt and sand with a few small rounded boulders scattered across it"
ROV = "a compact underwater robot about the size of a large suitcase, a boxy dark grey frame with eight small thrusters, a clear dome camera at the front and bright LED lamps, trailing one thin cable"
SUB = "a small 1970s research submarine about twenty-two feet long: at its front a large clear acrylic sphere five feet across, held in a frame of white and yellow metal tubes with cylindrical tanks along the sides, small thrusters, and a jointed mechanical arm under the sphere"
SHIP = "a 1980s oceanographic research ship about 175 feet long, with a white hull, a white superstructure and a large steel A-frame crane over its stern"
CAN = "a plain aluminium drink can, dull silver and pale blue with no label and no markings, slightly crushed"
CYL = "a slender polished metal cylinder about two feet long and four inches wide, with rounded caps on both ends"
SCULPIN = "a deepwater sculpin, a small slender bottom fish about four inches long with a broad flat head, eyes on top of its head, very large fan-shaped side fins and a tapering body, mottled pale brown and grey"
MYSIS = "a tiny shrimp-like freshwater animal under an inch long, with an almost transparent glassy body, two large black eyes on short stalks, long thin feelers and a small fan tail"
BURBOT = "a burbot, a long eel-like freshwater fish about two feet long with a broad flat head, one small whisker under its chin, mottled olive-brown and yellowish skin, and long low fins running along its back and belly to a rounded tail"
SISCOWET = "a siscowet lake trout, a large, deep-bodied, very fat trout about thirty inches long, grey-green with many small pale spots, a rounded belly and a forked tail"
KIYI = "a kiyi, a small slender deepwater whitefish about ten inches long, silvery with a faint pink-purple sheen and a darker back, a large head, a very large round eye, small scales and a forked tail"
HYDRA = "tiny pale pink hydra, each one a thin stalk a few millimetres tall topped with a ring of hair-fine tentacles"

P = {
1: "Wide, low shot across " + FLOOR + ", as two beams of white light from a small robot hovering just out of frame sweep slowly over it, the beams full of drifting particles, everything beyond them black. Quiet, eerie, 24mm lens.",
2: "Medium shot at the edge of a pool of light on " + FLOOR + ": something small and metallic gleams in the silt beside a rounded boulder, mostly buried and out of focus, so that its shape cannot be made out, the rest of the frame falling into darkness.",
3: "Medium-wide shot from the deck of a small boat on calm, foggy water as " + ROV + ", is lowered over the side on a line by two crew members seen from behind, grey fog hiding the horizon.",
4: "Close, low shot of a line of crisp astronaut bootprints in fine grey Moon dust leading away from the camera, the small blue-and-white Earth hanging in the black sky above a low grey horizon.",
5: "Wide shot of " + FLOOR + ", with " + CYL + ", lying on the silt right at the dim edge of a pool of light, small in the frame, most of the frame black water.",
6: "Close shot from above of a wooden desk where a pair of hands rolls up a typed letter beside " + CYL + ", standing open with its cap off, a desk lamp glowing at the edge of the frame.",
7: "Wide shot looking along " + FLOOR + ", from just above it, the lit silt in the foreground fading into complete blackness a few yards ahead, particles drifting. Nothing else in frame.",
8: "Aerial photograph from high above the south shore of Lake Superior on a clear day: deep blue water reaching all the way to a flat horizon, and at the bottom of the frame a rocky shoreline with dense green forest.",
9: "Wide night shot from a rocky Lake Superior shore of a huge full Moon just above the flat horizon, a path of moonlight across calm black water, dark rounded rocks in the foreground, a clear starless sky, long exposure. A night photograph with no people.",
10: "Wide shot of one astronaut in a white Apollo space suit standing on the grey lunar surface beside the spidery gold-foil lunar lander, seen from behind and small in the frame, long shadows, the black sky above.",
11: "Shot looking straight up from deep in a lake toward the surface: far above, a small dim circle of blue-green daylight, and all around and below it water darkening to pure black. No animals, no divers.",
12: "Medium-wide underwater shot of one scuba diver in a 1980s black wetsuit with a single yellow air tank, a round mask and long fins, swimming down and away from the camera through dim green lake water, bubbles rising, the water darker below.",
13: "Wide shot at dusk from a low angle on the water: " + SUB + ", hanging in silhouette from the stern crane of a research ship, a few feet above calm water, an orange and violet sky behind.",
14: "Wide shot from a distance of " + SHIP + ", lying still on calm blue Lake Superior on a bright summer day, a low forested shore faint on the horizon.",
15: "Wide shot of " + SHIP + ", moving through deep blue open ocean swell under a hazy sky, a small research submarine with a clear sphere at its front secured on the stern deck.",
16: "Three-quarter front view of " + SUB + ", sitting on the steel stern deck of a research ship, the clear sphere catching the daylight, two crew members in 1980s work clothes seen from behind beside it, lake water beyond the rail.",
17: "Shot from behind and slightly above of two people seated side by side inside a large clear acrylic sphere at the front of a small submarine, seen from behind, with panels of switches and dials beside them and dark green water outside the sphere.",
18: "Medium-wide shot inside an aircraft hangar of a 1930s Link Trainer flight simulator: a small, stubby blue-painted wooden cockpit box shaped like a toy aeroplane, with short yellow wings and a small tail, a hinged hood over the cockpit, mounted on a round pedestal base on the floor.",
19: "Medium shot on the stern deck of a research ship of " + SUB + ", with large rectangular blocks of light grey foam strapped along its frame and around its tanks, three crew members in 1980s work clothes seen from behind tightening the straps.",
20: "Wide shot from the ship's deck as " + SUB + ", is lowered by the big steel A-frame crane over the stern toward calm blue lake water, crew in orange life vests seen from behind holding guide ropes.",
21: "Wide shot of an old nylon fishing net lying draped in folds across " + FLOOR + ", its mesh pale and coated in silt, one end rising a little off the bottom, lit from the left.",
22: "Wide shot of several long, straight, parallel grooves in soft lake mud, each about three feet deep with smooth rounded edges, running side by side away from the camera like giant tire tracks until they vanish into the dark.",
23: "Medium shot from behind of a man in a 1980s windbreaker and jeans climbing down through the round top hatch of a small white and yellow research submarine on a ship's deck, one hand on the hatch rim, a crew member steadying the hatch.",
24: "Close shot of a jointed metal mechanical arm with a simple claw pushing a clear plastic sampling tube straight down into soft, pale grey-brown lake mud, a small cloud of silt rising around it.",
25: "Shot looking straight down through dark green water at a small research submarine with a clear sphere at its front sinking away below the camera, its lamps glowing, growing smaller as the water turns black around it.",
26: "Shot from inside a clear acrylic sphere at the front of a submarine, the curved edge of the sphere and part of a dark instrument panel in the foreground, looking out as floodlights reach a flat sandy lake floor a few yards below.",
27: "Wide shot of a flat plain of pale sand and silt dotted with small rounded boulders, each casting a soft shadow in the floodlights, the plain running off into blackness on every side.",
28: "Close shot just above pale sand of five or six examples of " + MYSIS + ", darting through a beam of light in different directions, black water behind them.",
29: "Wide shot on a grey, overcast morning of " + SUB + ", on the wet steel stern deck of a research ship, four crew members in 1980s rain jackets seen from behind checking it over, flat grey lake water beyond.",
30: "Close shot of two hands in grey work gloves holding " + CYL + ", level in front of the camera, a ship's steel deck and rail softly out of focus behind.",
31: "Medium shot from behind of four people in 1980s jackets and sweaters leaning over a table to sign " + CYL + ", with marker pens, its surface already covered in small blurred signatures, a plain meeting room.",
32: "Close shot from above of a wooden office desk with one typed letter on cream paper, its text blurred and unreadable, a black fountain pen resting on it, and beside it " + CYL + ", with its cap off.",
33: "Wide shot from the lake floor looking up as a small submarine's cluster of warm lamps rises away into black water above, already small, the pale sandy floor in the foreground growing dim.",
34: "Wide shot of " + FLOOR + ", in almost total darkness, the silt only just visible, a few pale particles drifting slowly down. Still and empty.",
35: "Wide aerial shot of a long, straight crack splitting a plain of bare dark rock from the foreground to the horizon, fountains of orange lava spurting along its whole length and smoke drifting sideways.",
36: "Wide shot of broad rivers and sheets of glowing orange lava spreading across a flat, barren plain of black rock, heat shimmer, a dark smoky sky.",
37: "Wide shot of an endless plain of cooled black basalt lava with a ropy, wrinkled surface and cracks, thin steam rising from it, flat grey daylight.",
38: "Wide shot inside a huge tunnel under a glacier: smooth walls and roof of glowing blue ice, and along the floor a fast, churning torrent of grey meltwater rushing over bare rock toward the camera.",
39: "Low shot at the water's edge on the Lake Superior shore on a calm clear day: cold, perfectly clear water over smooth rounded stones of red, grey and black, a forested rocky headland in the distance.",
40: "Close shot of one small, pale, flat-headed bottom fish about four inches long resting motionless on dark silt just inside the edge of a pool of light, half in shadow.",
41: "Wide shot along " + FLOOR + ", where the pool of light ends: two or three small pale shapes rest on the silt right at the limit of the light, too dim to make out clearly.",
42: "Wide shot on the working deck of a fisheries research boat on grey Lake Superior as a long green net is hauled up over a roller at the stern, water streaming from it, two crew members seen from behind guiding it in.",
43: "Extreme close-up of " + MYSIS + ", hanging in black water, side on, lit so that its glassy body and the fine detail of its legs glow.",
44: "Close shot of " + SCULPIN + ", resting on fine silt with its fan fins spread, seen from slightly above and to one side.",
45: "Medium close shot of " + BURBOT + ", lying on the bottom between two large rounded boulders, its body curved around one of them.",
46: "Medium shot of " + SISCOWET + ", gliding slowly from right to left through black water a little above a silty lake floor, lit from the front.",
47: "Medium close shot of " + KIYI + ", swimming alone in black open water, side on, its silver flank catching the light.",
48: "Medium shot from behind of one fisheries scientist in orange waterproof overalls and a knit hat standing at the rail of a research boat, looking out over wide, grey, choppy Lake Superior.",
49: "Medium shot of a section of wet green net coming over a steel rail onto a boat's deck with four large grey-green spotted lake trout caught in its mesh, gloved hands reaching in to free one.",
50: "Shot looking straight down over a boat's steel rail at dark, deep, grey-green lake water, small ripples on the surface, nothing visible below.",
51: "Close shot of hands in thick orange rubber gloves sorting several grey-green spotted lake trout in a grey plastic tray on a wet deck.",
52: "Shot from directly above of three grey-green spotted lake trout laid side by side on a plain white measuring board on a boat's deck: the top and bottom fish thick-bodied and fat, the middle fish the same length but very thin, with a large head, a hollow belly and a narrow body.",
53: "Shot from just under the surface of a lake looking straight down: pale green light near the top of the frame darkening through deep green to black at the bottom, a few bubbles, nothing else.",
54: "Wide shot at dawn of a small harbour on Lake Superior with a few work boats and fishing boats at a wooden dock, calm water, and a line of tall sandstone cliffs striped in orange, cream and brown along the shore in the distance.",
55: "Medium shot from behind of two people in dark jackets and headsets seated at a bank of glowing screens inside the small cabin of a work boat, the screens showing only dark blurred water, and through the open cabin door a small boxy underwater robot on the deck.",
56: "Medium-wide shot on a wooden dock of " + ROV + ", resting on the planks beside a large neat coil of thin cable, a grey steel research boat tied up behind it, soft morning light.",
57: "Three-quarter close view of " + ROV + ", sitting on the aluminium deck of a small work boat, water drops on its frame, calm grey lake behind.",
58: "Over-the-shoulder shot of one screen in a boat's cabin showing dark blue-black water full of small drifting white particles, the shoulders and hoods of two crew members in the foreground, seen from behind.",
59: "Wide shot from a distance of a small open aluminium work boat with a flat front ramp, alone far out on Lake Superior, rising wind raising steep grey waves and whitecaps around it, a low dark sky.",
60: "Wide shot of a grey steel research boat about fifty feet long moving slowly through thick white fog on flat grey water, its shape half dissolved in the fog.",
61: "Medium shot at water level beside a small work boat as " + ROV + ", is lowered into calm grey water and starts to sink, its cable running down from a reel on deck, thick fog all around.",
62: "Wide underwater shot of " + ROV + ", seen from above and behind as it sinks through deep blue-green water, a faint glow of daylight far above it and darkness below.",
63: "Wide shot of " + ROV + ", tiny in the middle of a frame of pure black water, two beams of white light shining downward from it, its thin cable rising straight up out of the top of the frame.",
64: "Shot looking down and forward from just above the bottom as " + FLOOR + ", comes into view in the lamps, the nearest rocks bright and the far ones only just showing.",
65: "Medium shot of three examples of " + SCULPIN + ", shooting away across fine silt in different directions, each leaving a thin wavy trail and a small puff of silt behind it.",
66: "Medium close shot of a loose cloud of dozens of examples of " + MYSIS + ", drifting through two crossing beams of white light, black water behind.",
67: "Medium close shot of a single rounded dark rock about a foot across sitting on fine silt, with a soft fringe of " + HYDRA + ", along its upper edge.",
68: "Extreme close-up of a patch of dark rock covered with " + HYDRA + ", the tentacles spread and glowing against black water.",
69: "Medium shot of a patch of clean, rounded rocks and cobbles from fist size to football size lying close together on the lake floor, dark gaps between them, fine silt around the patch.",
70: "Wide shot of a large, bare, waterlogged tree trunk about fifteen feet long lying on the silt of a deep lake floor, half sunk into it, pale and smooth with no bark.",
71: "Close shot at the edge of a pool of light on the floor of a very deep lake: the rounded end of a small metal object sticks out of fine grey-brown silt beside a rounded boulder and shines in the lamps, most of it still buried so that it is impossible to tell what it is, a fringe of " + HYDRA + ", on the boulder behind it.",
72: "Close shot on the lake floor of " + CAN + ", lying on its side half-buried in fine silt and tucked against a rounded boulder whose edge carries a fringe of " + HYDRA + ". Lit from the front by white lamps, shallow depth of field.",
73: "Very close shot on the lake floor of " + CAN + ", half-buried in silt against a rounded boulder, seen from the other side, two bright points of light from the robot's lamps reflected in its curved metal.",
74: "Wide shot of " + ROV + ", hovering a few feet above the floor of a deep lake, its thin cable stretched tight in a straight line up and away into the dark, the floor lit beneath it.",
75: "Medium shot from behind of one person in a dark knit hat and an orange waterproof jacket in the cabin of a research boat, leaning toward a screen that shows a pale silty lake floor with small rocks.",
76: "Medium shot of five examples of " + SCULPIN + ", resting close together on fine silt in a pool of light, one of them lifting off and swimming away.",
77: "Wide shot on a clear, calm early morning of a small aluminium work boat and a larger grey research boat heading out side by side from a harbour onto glassy Lake Superior, sandstone cliffs behind them.",
78: "Wide shot looking up a steep underwater slope covered with huge angular boulders the size of cars and small houses, piled on one another, lit from below, black water above.",
79: "Medium close shot of " + BURBOT + ", pressed into the dark gap under a large boulder and turning its head away from the light.",
80: "Wide, low shot across a bare, flat plain of pale grey silt with small rocks scattered on it and sharp shadows from one hard light at the side, absolute blackness above the horizon line. It looks like the surface of the Moon.",
81: "Wide shot from the shore of Lake Superior at dusk, calm water reaching to the horizon, the last orange and pink light fading on the surface, a dark line of forest on one side.",
82: "Wide shot of " + FLOOR + ", with " + CYL + ", lying far off, half covered in silt, a faint beam of light only just reaching it across the dark.",
}

THUMBS = [
 "A split image in two equal halves, left and right, divided by a clean vertical line. LEFT HALF: a small 1970s research submarine with a large clear acrylic sphere at its front, lit by warm yellow floodlights, hovering just above a dark silty lake floor in black water, with the faded colour and grain of a 1980s photograph. RIGHT HALF: a compact boxy modern underwater robot with a dome camera and bright cold white LED lamps hovering just above the same dark lake floor, sharp and modern. Both face the centre line. High contrast, cinematic. " + NOLETTER,
 "One object alone in the dark: a slender polished metal cylinder with rounded caps lying on the silty floor of a very deep lake, caught in a single narrow beam of white light from the upper right, tiny particles drifting in the beam, everything else pure black water. The cylinder sits in the lower centre of the frame and the upper left corner is empty black. High contrast, cinematic, no coral and no seaweed. " + NOLETTER,
 "A split image in two equal halves, top and bottom, divided by a clean horizontal line. TOP HALF: an astronaut's bootprint in fine grey Moon dust under harsh sunlight with a black sky. BOTTOM HALF: the dark silty floor of a very deep lake in black water, lit by two beams of white light from a small boxy underwater robot hovering above it, tiny particles drifting in the beams. High contrast, cinematic, no coral and no seaweed. " + NOLETTER,
]
