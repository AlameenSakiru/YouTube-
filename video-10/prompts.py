# Flow image prompts for video 10. Each prompt is the scene (P) plus the look for its style (LOOK).
# Written for Google Flow: a full sentence scene, camera terms, positive phrasing, plain ASCII.
# Accuracy rules for this video:
# - Lake Huron is a cold freshwater lake: under water there is no coral, seaweed, kelp, starfish, crabs or colourful fish.
#   The deep wrecks sit on fine grey-brown silt in total darkness, lit only by a robot's lamps, with particles drifting.
# - The Ironton: a three-masted wooden schooner barge about 190 feet long (built 1873), built to be towed; she had
#   masts and sails and a small rowboat (a "yawl") at her stern. The wreck sits upright with three masts standing,
#   rigging on the spars, an anchor at her bow, and her lifeboat resting at her stern, still tied to the ship by its rope.
# - The Ohio: a wooden steam bulk freighter about 200 feet long (1870s): a small wooden pilothouse right at the bow,
#   a long flat deck with hatches, engine, cabins and one tall smokestack at the stern, short masts. The wreck sits
#   upright with masts standing fore and aft.
# - The Kershaw (steamer, about 190 feet) looks like the Ohio. The Moonlight was an elegant three-masted schooner
#   (1874), later a towed barge.
# - 1894 has no night photographs: night scenes are a cinematic reconstruction lit by oil lanterns and starlight.
#   Ships of 1894 show oil lanterns (white, red and green), never electric floodlights.
# - Nobody is shown in the water and no dead are shown. People are seen from behind or small, with no faces.
# - No picture copies NOAA's real footage. No logos, names, numbers or lettering anywhere (the Moonlight's anchor too).

NOLETTER = "A clean image with plain, unmarked hulls, vehicles, boats and equipment, and no lettering, logos, names or numbers anywhere. Cinematic 16:9 wide frame."
NOSEA = "This is a deep freshwater lake, so there is no coral, no seaweed, no kelp, no starfish, no crabs and no colourful fish."

LOOK = {
 "D": "Shot as a real underwater photograph taken by a remotely operated vehicle hundreds of feet down in cold, clear Lake Huron. The only light is the cold white light of the vehicle's own lamps: a pool of light that fades quickly into total blackness. Tiny white particles drift through the water. The old wood is dark brown and grey, sound and whole, with a thin dusting of fine silt. Muted, cold colours. " + NOSEA + " " + NOLETTER,
 "N": "A photorealistic cinematic reconstruction of a night on Lake Huron in September 1894: a clear sky full of stars, a strong wind, rough dark water with whitecaps, lit only by the warm glow of oil lanterns and faint starlight. Every ship, rope, lantern and item of clothing is accurate for 1894, with no electric lights anywhere. People are seen from behind or in silhouette, with no faces. " + NOLETTER,
 "Y": "Shot as an 1890s black-and-white dry-plate photograph with a warm sepia tone, fine grain, soft contrast and slightly soft edges. Every ship, dock, building and item of clothing is accurate for the late nineteenth century on the Great Lakes. People are small in the frame or seen from behind. " + NOLETTER,
 "L": "Shot as a modern colour landscape photograph of Lake Huron on the northeast Michigan shore: natural light, true-to-life colour, sharp detail, no people in the frame. " + NOLETTER,
 "M": "Shot as a modern colour documentary photograph of scientific work on Lake Huron off northeast Michigan in summer: natural light, true-to-life colour, sharp detail. People wear life vests and work clothes and are seen from behind or small in the frame. " + NOLETTER,
}

FLOOR = "the floor of a deep lake, a flat plain of fine grey-brown silt"
ROV = "a compact underwater robot about the size of a large suitcase, a boxy dark frame with small thrusters, a dome camera and bright lamps, trailing one thin cable"
IRONTON = "a three-masted wooden schooner barge about 190 feet long, with a plain dark wooden hull, a bluff bow with a long bowsprit, three wooden masts with gaff booms, a small wooden deckhouse near the stern and a row of cargo hatches along her deck"
WRECK = "the wreck of a three-masted wooden schooner about 190 feet long, sitting perfectly upright on " + FLOOR + ", her three wooden masts still standing, old rope rigging hanging from the spars, her deck, hatches and fittings in place"
OHIO = "a wooden steam freighter of the 1870s about 200 feet long: a long, low black wooden hull, a small square wooden pilothouse and cabin right at the bow, a long flat deck with a row of cargo hatches, cabins and one tall black smokestack at the stern, and two short wooden masts"
OHIOWRECK = "the wreck of an 1870s wooden steam freighter sitting upright on " + FLOOR + ", a small square wooden pilothouse at her bow and a wooden mast still standing behind it"
STEAMER = "a wooden steamer of the 1890s about 190 feet long, with a small pilothouse at the bow and one tall black smokestack at the stern"
SCHOONER = "an elegant three-masted wooden schooner of the 1870s about 205 feet long, with a white hull, tall raked masts and a long bowsprit"
LANTERNS = "oil lanterns glowing white, red and green"
STORM = "a fifty-foot white aluminium research boat with a small cabin forward and an open work deck at the stern with an A-frame crane"
BEN = "a small uncrewed survey boat about twelve feet long, with a squat, low hull, a short mast of antennas and sensors, and nobody on board"
AUV = "a bright yellow torpedo-shaped robot submarine about six feet long"
YAWL = "a small open wooden rowboat about sixteen feet long"

P = {
1: "Wide shot in black water as two beams of cold white light from a small robot just out of frame reach forward through drifting particles, and at the far end of the beams the dark, blunt shape of a wooden ship's bow and bowsprit takes form out of the blackness. Eerie, quiet, 24mm lens.",
2: "Low-angle shot looking up as the wooden bow of " + WRECK + ", rises into a pool of light above the camera, her long wooden bowsprit reaching out overhead into the dark.",
3: "Wide side view of " + WRECK + ", lit from one side by lamps so that her hull and masts glow against total blackness, the far end of the ship fading into the dark.",
4: "Shot looking straight up the length of a tall wooden mast standing upright on a sunken ship, old ropes and blocks hanging from it, the top of the mast disappearing into black water, particles drifting through the light.",
5: "Close shot of old rope rigging and round wooden pulley blocks hanging from a wooden spar on a sunken ship, lightly dusted with silt, particles drifting in a beam of light against black water.",
6: "Medium shot of a large iron anchor with curved arms hanging against the dark wooden bow of a sunken ship, its chain running up into a round hole in the bow, lit by lamps against black water.",
7: "Shot looking along the deck of " + WRECK + ": square wooden hatches, a wooden capstan and deck fittings all in place under a thin dusting of fine silt, the light fading into the dark at the far end.",
8: "Medium shot of " + OHIOWRECK + ": the pilothouse windows are dark empty frames, the woodwork whole under a thin layer of silt, lit by lamps from the left, black water all around.",
9: "Low-angle shot from the deck of " + OHIOWRECK + ", looking up a wooden mast standing straight into black water, lit from below by a lamp.",
10: "Wide shot of the rounded wooden stern and rudder of " + WRECK + ", at the very edge of a pool of light, and beyond the stern, half in darkness on the silt, a small dark shape that cannot be made out at all.",
11: "Wide shot as the lights of a robot move back from " + WRECK + ", the ship growing smaller and dimmer, her three masts fading into total blackness.",
12: "Aerial photograph in early morning of the wide blue water of Thunder Bay on Lake Huron, a long low wooded shoreline curving around it, small islands, soft golden light, calm water.",
13: "Wide shot of grey, choppy Lake Huron under an overcast sky, waves rolling toward a low point of dark evergreen forest, a small white lighthouse tower far away on the point.",
14: "Shot looking down from a small boat into clear, shallow green-blue water at the bleached wooden ribs and planks of an old shipwreck lying on a pale sandy and rocky bottom a few feet below the surface, sunlight rippling over it.",
15: "Close shot of the side of an old sunken wooden ship in cold, clear water: thick wooden planks and iron fastenings sharp and whole, lit by one lamp, the water beyond black.",
16: "Wide shot of " + IRONTON + ", moored alongside a long wooden dock at a Great Lakes port, her sails furled on the booms, wooden warehouses behind, a few men small on the dock.",
17: "Wide shot from the shore of " + STEAMER + ", towing " + IRONTON + ", across a calm lake on a bright day, a long thick towline sagging between them, smoke drifting from the steamer's stack.",
18: "Wide shot of a wooden schooner barge loaded low in the water alongside a tall wooden ore dock with chutes, heaps of iron ore, men small on the dock, a calm harbour.",
19: "Wide shot from a distance of " + STEAMER + ", towing two three-masted schooner barges one behind the other in a line across the open lake, towlines between them, dark smoke trailing from her stack.",
20: "Medium-wide shot of a three-masted schooner barge under tow on a breezy day with two of her sails set to help, the towline rising from her bow out of the frame, small waves.",
21: "Wide shot of " + STEAMER + ", steaming out between two wooden piers of a Lake Erie harbour, two empty three-masted schooner barges following behind her on towlines, riding high in the water, a lighthouse on the pier.",
22: "Wide side view of " + IRONTON + ", under tow on open water, riding high and empty with her hull well out of the water, her three masts bare, the towline rising from her bow.",
23: "Wide shot of " + SCHOONER + ", sailing with every sail set across a bright, breezy lake, white canvas glowing in the sun, a small wake behind her.",
24: "Medium-wide shot of " + SCHOONER + ", heeling over in a fresh wind, every sail full, spray flying from her bow, sailors small on her deck.",
25: "Wide shot of the same kind of elegant three-masted wooden schooner, now older, her paint worn and her sails furled, being towed on a long towline behind " + STEAMER + ", on a grey day.",
26: "Wide three-quarter view of " + OHIO + ", steaming toward the camera across the open lake, a white bow wave, smoke from her stack at the stern.",
27: "Shot from the stern looking forward along the deck of " + OHIO + ": a long row of square wooden hatch covers, the small pilothouse at the far end at the bow, a sailor small near the pilothouse.",
28: "Medium-wide shot of a stream of grain pouring from a long wooden spout out of a tall wooden grain elevator into the open hatch of a wooden ship at a dock, dust in the air, men small at the hatch.",
29: "Wide shot from low over the water of a vast clear night sky full of stars over a dark, rough lake, whitecaps faintly visible in the starlight, no ships, no moon.",
30: "Close shot at night of a wave breaking over the side of a wooden ship, spray lit warm orange by an oil lantern hanging on the rail, black water beyond.",
31: "Wide shot at night across rough dark water of the small lights of a steamer far away on the horizon, " + LANTERNS + ", stars above, waves in the foreground.",
32: "Medium shot in the engine room of a wooden steamer in 1894 at night, a large iron steam engine stopped, steam leaking from a pipe, lit by a single oil lantern, an engineer seen from behind.",
33: "Wide shot at night of " + STEAMER + ", drifting without power in rough water, a thin wisp of smoke from her stack, her " + LANTERNS + ", waves slapping her side.",
34: "Shot at night from the stern of a wooden steamer looking back as the bow of a three-masted schooner barge looms very close behind it in the lantern light, the towline slack between them, rough water.",
35: "Medium shot at night from behind of three sailors in 1890s oilskins and caps at the bow of a wooden schooner beside an oil lantern, a thick towline running forward over the rail into the dark.",
36: "Close shot at night of a sailor's hands raising a heavy axe over a thick hemp towline stretched across a wet wooden rail, lit by an oil lantern, rain-like spray in the air. The man's face is outside the frame.",
37: "Wide shot at night of " + IRONTON + ", alone and drifting in a rough sea, her bare masts dark against a sky full of stars, one small lantern at her stern, no other ship in sight.",
38: "Medium shot at night from behind of sailors in 1890s oilskins hauling hard on ropes on the pitching wooden deck of a schooner, lit by a swinging oil lantern, spray in the air.",
39: "Medium shot at night of a small upright steam boiler and winch on the deck of a wooden schooner, firelight glowing through its open door, steam rising into the wind, a sailor's hands at a valve.",
40: "Shot at night from the deck of a schooner of the lights of a steamer suddenly close ahead out of the darkness, " + LANTERNS + ", a white bow wave, rough water between them.",
41: "Wide shot at night from just behind the bow of a schooner as " + OHIO + ", crosses close in front of it from right to left, her lanterns glaring, her dark side towering, rough water.",
42: "Shot at night from the deck of a wooden schooner of the dark wooden side of a steamer filling the whole frame only yards away, lantern light on her planks, spray between them.",
43: "Close shot at night of the bow of a wooden schooner striking the side of a wooden steamer, planks splintering and timbers bursting, spray flying in the lantern light. No people in the frame.",
44: "Wide shot at night of " + OHIO + ", sinking stern first, low in the water, waves washing over her deck, her lanterns still lit, rough water all around. No people visible.",
45: "Wide shot at night from behind of two wooden lifeboats with sailors in oilskins rowing hard away from a sinking steamer, a lantern in one boat, rough water.",
46: "Medium shot at night of the dark wooden side of a three-masted schooner lit by oil lanterns, a wooden lifeboat full of sailors alongside, a rope ladder hanging down the hull, seen from a little distance.",
47: "Close shot at night of a wooden ladder floating alone on dark, rough water, faintly lit by a distant lantern. Nobody in the frame.",
48: "Wide shot at dawn of a tall white lighthouse tower on a rocky Lake Huron shore, pink and gold light in the sky, calm water.",
49: "Wide shot at night of the dark silhouette of " + IRONTON + ", drifting away from the camera into the blackness, one small light fading, rough water, stars.",
50: "Close shot at night of an oil lantern lowered on a rope over the bow of a wooden schooner, its light falling on splintered timbers and a gaping hole in the bow just above the waterline.",
51: "Very wide shot at night of open, rough dark water to the horizon under the stars, with no lights anywhere, and a small three-masted schooner far away, low in the water, alone.",
52: "Medium shot at night from behind of sailors in oilskins around " + YAWL + ", hanging from the stern of a wooden schooner, lantern light, rough water below.",
53: "Wide shot at night of the tops of three wooden masts slipping under rough dark water, a swirl of white foam where the ship has gone, faint starlight. Nobody in the frame.",
54: "Close shot at night of a canvas sailor's bag and a small wooden box floating close together on dark, rough water in faint grey light. Nobody in the frame.",
55: "Wide shot at grey dawn from far away of " + STEAMER + ", slowing on a lake littered with floating timbers, a small rowboat being lowered from her side.",
56: "Wide shot inside an 1890s newspaper office: a large iron printing press, stacks of blank paper, type cases and hanging lamps, men small and seen from behind at the far end.",
57: "Wide shot of a long modern Great Lakes freighter passing on grey Lake Huron under an overcast sky, its plain hull and bridge at the stern.",
58: "Wide shot of " + STORM + ", on calm Lake Huron, two researchers in life vests seen from behind working on the open deck beside instrument cases.",
59: "Medium shot of a small white quadcopter drone in flight a few feet above the open deck of a research boat on the lake, a researcher seen from behind holding its controller.",
60: "Medium shot of " + AUV + ", hanging from a small crane at the stern of a research boat just above calm water, a researcher in a life vest guiding it, seen from behind.",
61: "Wide shot of the wreck of a steel steamer lying upright on " + FLOOR + ", her rounded hull plates and a deckhouse lit by lamps against total blackness.",
62: "Medium shot of " + OHIOWRECK + ", seen from slightly above and in front, the lights of a robot on her pilothouse and the mast rising behind it into the dark.",
63: "Wide shot of " + BEN + ", moving slowly across glassy Lake Huron in morning light, a faint wake behind it.",
64: "Wide shot at dawn of " + STORM + ", lying still on calm Lake Huron, its deck lights on, a pale sky.",
65: "Medium shot inside the small cabin of a research boat at dusk from behind a researcher looking at a computer screen filled with bands of colour like a depth map, red, yellow, green and blue, with no writing on the screen, the window dark blue.",
66: "Medium shot of " + ROV + ", being lowered on its cable from the stern of a research boat into calm water, two researchers in life vests seen from behind.",
67: "Medium shot of the bow of " + WRECK + ", lit by the twin lamps of a small robot just in front of it: the bowsprit reaching out and an iron anchor hanging at the bow, black water all around.",
68: "Wide shot of a Coast Guard icebreaking tug about 140 feet long on calm Lake Huron, with a black hull and a white superstructure, plain and unmarked, a pale summer sky.",
69: "Medium shot of a large yellow and black underwater robot about the size of a small car hanging from a crane over the side of a ship, two crew members in hard hats and life vests seen from behind guiding it.",
70: "Close tracking shot along the side of a sunken wooden ship: thick planks, wooden pegs and iron fastenings passing through a moving pool of white light, black water beyond.",
71: "Wide shot looking up from the deck of " + WRECK + ", at three wooden masts standing in a row and rising into black water, lit from below.",
72: "Medium shot of the rounded wooden stern and large wooden rudder of " + WRECK + ", a pool of light moving across it toward the dark silt beyond.",
73: "Wide shot on " + FLOOR + ", of " + YAWL + ", resting upright on the silt close behind the stern of a sunken three-masted wooden ship, an old rope running from the rowboat's bow up to the ship's stern, lit by a robot's lamps, black water all around. Quiet and still.",
74: "Close shot of an old rope rising from the bow of a small wooden rowboat on the lake floor up to the stern rail of a sunken wooden ship above it, lightly coated in silt, particles drifting in the light.",
75: "Wide shot of calm Lake Huron at dawn, the water like glass, a pale pink and blue sky, a low dark shoreline far away.",
76: "Wide shot in a gale of " + SCHOONER + ", her paint worn and her sails furled, driven ashore on a rocky Lake Superior beach, big waves breaking white around her hull.",
77: "Very wide shot from far away in a gale of a three-masted schooner barge riding very low in the water, a steamer pulled close alongside her, rough grey waves, a dark island on the horizon.",
78: "Medium shot of a large old anchor with a wooden stock and iron arms lying on " + FLOOR + ", lit by lamps, plain and unmarked, black water beyond.",
79: "Aerial photograph at sunset of Thunder Bay on Lake Huron, the bay glowing orange and gold, a wooded shoreline and small islands, the open lake reaching to the horizon.",
}

# Thumbnail options: a new thumbnail format for the channel (the format log in research/channel-safety-rules.md):
# one dark, full-frame image with the subject low in the frame and open dark space above for a short line of text.
THUMBS = [
 "Low-angle underwater photograph in black water of the wreck of a three-masted wooden schooner sitting perfectly upright on the floor of a deep lake, all three masts standing and rising into the dark, lit from the lower left by one strong beam of white light from a small robot, particles drifting. The ship fills the lower two thirds of the frame and the upper third is empty black water. High contrast, cinematic, no coral and no seaweed. " + NOLETTER,
 "Underwater photograph in black water of two old wooden shipwrecks sitting upright side by side on the floor of a deep lake, a three-masted schooner on the left and a wooden steamer with a pilothouse at its bow on the right, both with masts standing, each lit by its own pool of white light, darkness between them. The ships sit low in the frame and the top half is black. High contrast, cinematic, no coral and no seaweed. " + NOLETTER,
 "Underwater photograph of a small wooden rowboat resting on the silt behind the stern of a sunken wooden ship, a rope from the rowboat rising to the ship, lit by a single beam of white light in black water, particles drifting. The rowboat sits in the lower centre of the frame with empty black water above. High contrast, cinematic, no coral and no seaweed. " + NOLETTER,
]
