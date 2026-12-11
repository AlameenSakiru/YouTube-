# Flow image prompts for video 11 (50 images). Each prompt is the scene (P) plus the look for its style (LOOK).
# Written for Google Flow: a full-sentence scene, camera terms, positive phrasing, plain ASCII.
# Accuracy rules for this video:
# - Every Great Lakes freighter here is a "laker": long and narrow, with her pilothouse and white cabins at the BOW and her
#   engine, cabins and funnel at the STERN, and a long flat deck of hatch covers between. Never a bridge in the middle,
#   never cranes on deck like an ocean ship. The one exception is the Edwin H. Gott (image 32), a much longer laker with
#   ALL her cabins and pilothouse at the stern.
# - The Arthur M. Anderson today (checked against the CC0 photos in footage/photos): dark red hull; at the bow a dark red
#   point at the stem, a broad black diagonal band on each side, then pale grey; tall white rounded cabins at the bow;
#   a long self-unloading conveyor boom lying along her deck. In 1975 she had no boom (she became a self-unloader later).
# - The Michipicoten at the end (checked against news photos of the tow, used only as a reference): a weathered hull
#   painted pale grey, almost white, streaked with rust; white cabins at the bow and stern; a long conveyor boom on deck.
#   She has no power of her own: no smoke, no lights. The tugs are small, with white wheelhouses.
# - The Lee A. Tregurtha, which saluted her, has a dark red hull; only her bow is shown, coming out of the snow.
# - The night of 10 November 1975 is a reconstruction (no photographs exist): no one is shown in the water and no one is
#   hurt; the lifeboat (image 23) is shown far off, broken and empty. People are seen from behind or small, with no faces.
# - No real person is drawn (not Captain Cooper, not Tony LaMantia, not the crews): figures are anonymous.
# - Nothing copies the real footage of the 2026 moves (WTVG, the Toledo Blade, Boatnerd, the Coast Guard).
# - No lettering anywhere: no ship names, no numbers, no logos.

NOLETTER = "A clean image with plain hulls, boats, vehicles and equipment, and no lettering, logos, names or numbers anywhere. Cinematic 16:9 wide frame."
NOSEA = "This is a cold freshwater lake harbour, so there is no coral, no seaweed, no kelp, no starfish, no crabs and no colourful fish."

LOOK = {
 "T": "Shot as a modern colour documentary photograph on a snowy late-November day on the Great Lakes: a heavy grey sky, falling snow and passing snow squalls, cold blue-grey light, muted true-to-life colour, sharp detail. People are small in the frame or seen from behind, in winter coats. " + NOLETTER,
 "M": "Shot as a modern colour documentary photograph on the Great Lakes: natural light, true-to-life colour, sharp detail. People are small in the frame or seen from behind, in hard hats, work jackets or winter coats as fits the scene. " + NOLETTER,
 "S": "A photorealistic cinematic reconstruction of the great storm of 10 November 1975 on Lake Superior, styled like 1970s colour film with fine grain: gale-force wind, huge grey-black waves with blowing spray, snow, dim cold light and deep shadows. Every ship, instrument and item of clothing is accurate for 1975: steel lake freighters with the pilothouse at the bow and the funnel at the stern, round radar screens glowing green, heavy coats and wool caps. People are seen from behind or in silhouette, with no faces. " + NOLETTER,
 "K": "Shot as a colour photograph on 1970s film: slightly faded colour, fine grain, soft grey November light on Lake Superior, everything accurate for 1975. People are small in the frame or seen from behind. " + NOLETTER,
 "Y": "Shot as a black-and-white press photograph from the early 1950s on the Great Lakes: fine grain, soft contrast, slightly soft edges. Every ship, dock, vehicle and item of clothing is accurate for 1952. People are small in the frame or seen from behind. " + NOLETTER,
 "U": "Shot as a real underwater photograph in a cold freshwater harbour on Lake Superior: murky green-brown water, short visibility, fine particles drifting, lit only by a diver's handheld lamp. Steel surfaces are dark and lightly coated with silt. " + NOSEA + " " + NOLETTER,
}

LAKER = "a long, narrow Great Lakes freighter about 700 feet long, with her pilothouse and white cabins at the bow, a long flat deck lined with hatch covers, and her engine cabins and funnel at the stern"
ANDERSON = ("a Great Lakes freighter about 770 feet long, long and narrow, with tall white rounded cabins and her pilothouse stacked at the bow, "
            "a long flat deck with a long conveyor boom lying along it, white cabins and a funnel at her stern, her hull dark red, and her bow painted with "
            "a dark red point at the stem and a broad black diagonal band on each side, then pale grey")
ANDERSON_BOW = "the bow of a Great Lakes freighter, painted with a dark red point at the stem and a broad black diagonal band on each side, then pale grey, tall white rounded cabins above it"
MICHI = ("a long, narrow Great Lakes freighter about 700 feet long, her weathered hull painted pale grey, almost white, streaked with rust, "
         "white cabins and pilothouse at her bow, a long conveyor boom lying along her deck, and white cabins with a funnel at her stern")
LAKER70 = "a long 1970s Great Lakes freighter with her pilothouse and white cabins at the bow, a long flat deck of hatch covers, and her funnel at the stern"
LAKER52 = "a long Great Lakes freighter of 1952 with her pilothouse and cabins at the bow, a long flat deck of hatch covers, and her funnel at the stern"
TUG = "a small, sturdy harbour tug with a white wheelhouse"

P = {
# 1 Two horns in the snow
1: "Wide shot from a snowy riverbank of " + MICHI + ", with no smoke and no lights, being towed slowly along a narrow river by " + TUG + " far ahead of her on a long, taut line, thick snow falling, white wooded shores on both sides, a heavy grey sky. The ship fills the middle of the frame, quiet and lonely. 35mm lens.",
2: "Close shot of " + TUG + " leaning into a taut, heavy towline in falling snow, white water at her bow, and behind her the tall, plain bow of a big pale grey freighter looming out of the snow. 85mm telephoto lens.",
3: "Wide shot on a narrow river in falling snow: the huge dark red bow of a big lake freighter emerging from a snow squall and passing close alongside the pale grey side of a towed freighter in the foreground, a narrow lane of grey water between them, the rest of the passing ship hidden in the snow. 50mm lens.",
4: "Wide shot on a grey winter morning of " + ANDERSON + ", being drawn slowly by cables into a long, flooded dry-dock basin at a shipyard, high concrete walls on both sides, tall cranes above, a few workers in hard hats small on the dock walls, a thin layer of snow on the ground.",
5: "Aerial photograph on a grey winter morning of the mouth of a wide river at an industrial Great Lakes port: a shipyard with tall cranes and a long concrete dry dock holding a long lake freighter, old brick industrial buildings and bare trees along the banks, light snow on the ground, a flat grey lake beyond.",
# 2 Toledo, the first of December
6: "Wide shot of " + ANDERSON + ", tied up alone and silent at a quiet industrial dock in winter beside dark heaps of coal, no smoke from her funnel, no one on deck, snow on her hatch covers, a grey sky.",
7: "Wide shot of two small tugs nudging the bow of " + ANDERSON + " along a wide grey river in early winter, white water churning at the tugs, bare trees and industrial buildings on the bank, an overcast sky.",
8: "High-angle shot looking down into a long, empty, drained dry dock from its rim: a flat wet concrete floor, a straight row of heavy keel blocks running down the middle, stepped concrete walls, a tall crane overhead, cold winter light.",
9: "Low-angle shot in a drained dry dock looking up at the stern of a huge lake freighter standing on blocks: a giant bronze propeller and a tall steel rudder above the wet concrete floor, two workers in hard hats and orange jackets small beneath them, seen from behind, work lights on, winter.",
10: "Medium shot from behind of a ship surveyor in a white hard hat and a high-visibility jacket shining a torch along the dark red steel plates of a huge ship's hull in a drained dry dock, welded seams and paint scrapes in the beam of light, cold grey light.",
11: "Very low-angle shot from the floor of a drained dry dock looking up at " + ANDERSON_BOW + ", towering against a grey winter sky, her anchor high above, light snow falling, heavy blocks under her keel.",
# 3 Two ships, one storm
12: "Wide shot of " + LAKER70 + ", riding low in the water with a full load of iron ore, steaming out between two stone breakwaters with a small lighthouse on a grey November afternoon on Lake Superior, dark wooded hills behind the harbour.",
13: "Wide shot from the snow-covered deck of a big freighter plunging through heavy grey seas in daylight, spray flying over the rail, and far ahead on the horizon another long freighter, small and dark, half hidden by the waves, under a low grey sky.",
14: "Wide shot across a stormy lake in the afternoon as a thick wall of blowing snow sweeps over the water, a long freighter far ahead fading into white, only her dark outline still visible, grey waves with whitecaps in the foreground.",
15: "Shot from inside a 1970s freighter's pilothouse looking forward through the front windows in daylight: thick snow blowing past the glass, only the ship's own bow and the first few hatch covers visible below, then nothing but white. The window frames are dark in the foreground.",
16: "Close shot of a 1970s ship's radiotelephone set mounted in a wooden console in a dark pilothouse, its dial glowing amber, the black handset hanging on its hook, snow streaking past the window behind it, out of focus. 85mm lens, shallow depth of field.",
17: "Medium shot from behind of a ship's officer in a heavy coat and a wool cap in a 1970s pilothouse at dusk, bent over a hooded round radar screen glowing green, a radio handset held in his other hand, dark windows with snow behind.",
# 4 Holding our own
18: "Shot through the front windows of a dark 1970s pilothouse at night: snow streaking past the glass in the ship's lights, nothing visible ahead but blackness, the window frames in silhouette.",
19: "Wide shot inside a dark 1970s pilothouse at night, from behind: a man in a heavy coat and a cap stepping in through the door at the back, the green glow of a round radar screen ahead of him, the windows black, snow on the glass.",
20: "Wide shot from the open bridge wing of a freighter at night after the snow has stopped: a few tiny white lights of distant ships on the far horizon, a vast stretch of dark, empty water and white-capped waves between, a gloved hand on the rail at the edge of the frame.",
21: "Wide shot of " + LAKER70 + ", riding at anchor in a sheltered bay at night, her deck lights on, snow falling, and far beyond the dark wooded point huge white seas breaking on the open lake.",
22: "Wide shot of " + LAKER70 + ", turning back out into huge seas at night, her bow rising on a wave, a white searchlight beam from her pilothouse cutting through blowing spray and snow.",
23: "Wide shot at a grey, cold dawn from the rail of a freighter looking out over a heaving grey lake: far off on the water, the broken front half of a small lifeboat floating low among the waves, empty, nothing else in sight. Quiet and still.",
# 5 Fifty more years
24: "Wide shot of the launch of " + LAKER52 + ", at a shipyard on a river in Ohio: the huge new hull sliding sideways off the building ways into the narrow river, a great wave of water rising along her side, crowds in coats and hats lining the riverbank and the shipyard.",
25: "Wide shot of " + LAKER52 + ", being loaded with iron ore at a tall ore dock of steel and timber, a row of chutes lowered into her open hatches, ore dust in the air, men small on top of the dock.",
26: "Wide shot of a brand-new steam lake freighter of 1952, with her pilothouse at the bow and a plume of smoke from the funnel at her stern, under way on a broad river, a small crowd watching from a wooden pier in the foreground, seen from behind.",
27: "Aerial photograph looking straight down on " + LAKER + ", inside a long, narrow concrete lock chamber, only a few feet of water to spare on each side, the steel lock gates closed at both ends, a few people small on the lock walls, a summer day.",
28: "Close shot at the waterline of a lake freighter's painted dark red steel hull, clear, clean fresh water lapping against it, the paint worn but the steel smooth and sound, sunlight rippling over the plates.",
# 6 A bang on a calm morning
29: "Close shot looking down into a ship's cargo hold at a heap of small, round, dark grey iron ore pellets, each about the size of a marble, a few rolling down the slope, soft daylight falling from the open hatch above.",
30: "Wide shot at first light of " + MICHI + ", alone on glassy calm Lake Superior, the water like a mirror reflecting a pale pink and grey sky, no wind, a faint wake behind her.",
31: "Extreme wide shot on a calm lake of a small rescue boat alongside the high side of a big pale grey freighter, tiny figures in orange survival suits climbing down a ladder hung over the ship's side into the boat, seen from far off, grey morning light.",
32: "Wide shot on calm water of two lake freighters side by side: " + MICHI + ", leaning slightly to one side, and close beside her a much longer freighter with a dark red hull and all her white cabins and pilothouse at her stern, keeping pace, a grey sky.",
33: "Close shot under water in a harbour: a diver's lamp, held in a gloved hand at the edge of the frame, lights a long, jagged crack running across the dark steel plates of a ship's hull, a few small bubbles rising, murky green water all around.",
34: "Wide shot under a grey evening sky of " + MICHI + ", leaning slightly, tied up alongside a concrete harbour wall in a northern port, tall grain elevators along the shore behind her, still and quiet, no one in sight.",
# 7 Never cleared to sail
35: "Wide shot of " + MICHI + ", laid up at a shipyard pier in winter, snow on her deck and hatch covers, no smoke from her funnel, a tall crane above her, a grey sky, ice at the edges of the harbour.",
36: "Wide shot of two small tugs with white wheelhouses pulling " + MICHI + ", out of a harbour between two breakwaters on a grey late-November day, a long line from the lead tug, small grey waves, low clouds.",
37: "Aerial photograph from high above of " + TUG + ", towing " + MICHI + ", on a long line along a rugged, snow-covered, wooded shoreline, the open grey lake stretching away, snow showers in the distance.",
38: "Wide shot from behind of a small crowd of people in winter coats and hats standing in a snowy riverside park, some holding up phones and cameras, watching a long pale grey freighter being towed past on the river beyond, snow falling.",
39: "Wide shot on a narrow river in snow of " + MICHI + ", under tow, one tug at her bow and another pushing at her stern, white water at the tugs, snowy banks on both sides.",
40: "Medium-wide shot on a river in snow: the dark red bow of a big lake freighter looming out of a snow squall as it passes close by, and in the foreground the silent, pale grey hull of a towed freighter.",
41: "Wide shot of small tugs pushing " + MICHI + ", bow first toward a long scrap dock lined with heaps of rusty scrap steel and tall cranes, snow falling, the buildings and stacks of a steel mill behind, a grey sky.",
42: "Wide shot of " + MICHI + ", at rest against a scrap dock in falling snow, snow settling on her deck, two small tugs pulling away from her into the grey river, quiet.",
# 8 Too much, in the wrong place
43: "Wide shot inside the long, empty cargo hold of a big freighter, looking along rows of steel frames and walls, daylight falling in a shaft from an open hatch above, dust floating in the light.",
44: "Medium-wide shot of dark iron ore pellets pouring from the steel chutes of a tall ore dock into the open hatches of a long lake freighter, a cloud of dust rising, late afternoon light.",
# 9 The dry dock she put off
45: "Shot under water beneath a ship in murky green-brown water: a diver's lamp moving along the flat steel bottom of the hull, lighting a long scrape and a row of dents in the plates, particles drifting.",
46: "Wide shot on a grey winter morning of several long lake freighters moored side by side for the winter in a harbour, snow on their decks and hatch covers, ice forming between them, no smoke from any funnel.",
47: "Wide shot of " + LAKER + ", passing a white lighthouse on a point at sunset, the calm water reflecting orange and pink, the ship in silhouette.",
# 10 On the blocks
48: "Wide shot of " + ANDERSON + ", standing dry on rows of blocks in a drained dry dock under a grey December sky, snow on the concrete walls, workers small at the bottom of the dock.",
49: "Wide shot at dusk of " + ANDERSON + ", standing in a drained dry dock, work lights glowing along the dock walls and under her hull, snow falling softly, blue evening light.",
50: "Wide shot from behind of a person in a winter coat and a wool hat standing alone at the end of a pier, watching a long lake freighter pass close by at sunset, the water calm and golden.",
}

# Thumbnail options. The format log for video 11: no big text across the top (video 10), no big text on the left (videos 3 to 8),
# no left-right split (video 9). These leave room for a small boxed label in a corner, which I add afterwards.
THUMBS = [
 "Very low-angle shot from the floor of a drained dry dock looking up at " + ANDERSON_BOW + ", standing dry on heavy blocks, towering against a grey winter sky, light snow falling, two workers in hard hats tiny at the foot of the bow. The bow fills the centre and right of the frame; the upper left corner is plain grey sky. Dramatic, sharp, cinematic. Shot as a modern colour documentary photograph. " + NOLETTER,
 "Wide shot of " + ANDERSON + ", standing dry on blocks in a long drained dry dock at dusk, seen from the dock's rim at one end so the whole ship runs into the distance, work lights glowing under her hull, snow falling, blue evening light. The lower right corner is dark dock wall. Shot as a modern colour documentary photograph. " + NOLETTER,
 "A long Great Lakes freighter at night in a snowstorm on Lake Superior seen from far behind and above, her deck lights glowing, huge grey-black waves, and far ahead of her through the snow one faint light of another ship. The upper left corner is dark sky and snow. A photorealistic cinematic reconstruction styled like 1970s colour film. " + NOLETTER,
]
