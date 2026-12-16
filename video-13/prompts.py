# Flow prompts for video 13 (the Carl D. Bradley, 18 November 1958): 34 images, 4 short clips, 2 thumbnail options.
# Each prompt is the scene (P) plus the look for its style (LOOK). Written for Google Flow: full sentences, camera terms,
# positive phrasing, plain ASCII. Run: python3 video-13/prompts.py  -> video-13/flow/*.txt
#
# Accuracy rules for this video:
# - The Carl D. Bradley (1927) was a Great Lakes self-unloader about 638 feet long: a long, narrow, low hull, tall white
#   cabins stacked at the very BOW with the pilothouse on top, a long flat deck of hatch covers, a long steel unloading
#   boom lying along the deck from just behind the bow cabins, and a white deckhouse with ONE funnel at the very STERN.
#   Never a bridge in the middle, never cranes like an ocean ship. Checked against the 1927 Marine Review photos.
# - The Christian Sartori was a German ocean-going motor ship: her bridge and superstructure near the stern, cargo masts.
# - The cutter Sundew: a 180-foot Coast Guard buoy tender, black hull, white superstructure, one mast and a buoy boom.
# - Wrecks are graves: no one is shown in the water, no one is hurt, nobody's face is seen. The two survivors appear only
#   as two tiny figures far away on a raft at dawn. The break-up is never shown up close (diagrams do that).
# - 1958 details: wool coats and caps, 1950s cars and buildings, no modern equipment. No lettering anywhere.
import os

NOLETTER = "A clean image with plain, unmarked hulls, buildings, signs and equipment, and no lettering, logos, names or numbers anywhere. Cinematic 16:9 wide frame."
NOSEA = "This is a cold freshwater lake, so there is no coral, no seaweed, no kelp, no starfish, no crabs and no colourful fish."

LOOK = {
 "N": "A photorealistic cinematic reconstruction of a November gale on Lake Michigan in 1958, shot on muted 1950s colour film: cold blue-grey light, heavy low cloud, failing daylight, fine film grain, deep shadows. Everything is accurate for 1958. People are seen from behind or far away, with no faces. " + NOLETTER,
 "T": "Shot as a 1950s colour photograph on slightly faded film in northern Michigan in late autumn: soft overcast light, muted colours, fine grain, everything accurate for 1958. People are small in the frame or seen from behind. " + NOLETTER,
 "Y": "Shot as a black-and-white press photograph from the 1940s or 1950s: fine grain, soft contrast, natural light. Everything is accurate for the period. People are small in the frame or seen from behind, with no faces. " + NOLETTER,
 "R": "Shot as a 1990s colour photograph on film: natural daylight, slightly warm colour, fine grain. People are small in the frame or seen from behind. " + NOLETTER,
 "U": "Shot as a real underwater photograph deep in cold, dark Lake Michigan, lit only by the cold white lamps of a small robot, tiny particles drifting through the light, black water beyond. " + NOSEA + " " + NOLETTER,
 "M": "Shot as a modern colour documentary photograph in northeast Michigan: soft natural light, true-to-life muted colour, sharp detail, no people in the frame. " + NOLETTER,
}

BRADLEY = ("a 1920s Great Lakes self-unloading freighter about 640 feet long, long, narrow and low, with a dark grey hull, tall white cabins "
           "stacked three decks high at the very front with a small pilothouse on top, a long flat deck lined with square hatch covers, a long "
           "steel unloading boom lying flat along the deck from just behind the front cabins, and at the very back a white deckhouse with one funnel")
LAKER = "a long Great Lakes freighter with a dark grey hull, white cabins and a small pilothouse at the very front, a long flat deck, and a white deckhouse with one funnel at the very back"
SUNDEW = "a 180-foot Coast Guard buoy tender of the 1940s with a black hull, a white superstructure amidships, one tall mast and a buoy-handling boom forward"
SARTORI = "a 1950s ocean-going motor freighter about 300 feet long with a dark hull, her white bridge and superstructure near the stern, and two cargo masts with booms"

P = {
1: ("Wide shot of a small northern Michigan harbor town in late November 1958: modest wooden houses and a white church steeple along a low "
    "shore, grey Lake Huron beyond a long stone breakwater, a few warm lights in windows at dusk, bare trees.", "T"),
2: ("Wide shot of a 1950s limestone loading harbor on a flat shore: tall steel conveyor gantries and long piles of pale crushed stone, and "
    + LAKER + ", tied up beneath the loading conveyors, pale dust in the air, an overcast sky.", "T"),
3: ("Medium-wide shot from behind of four sailors in 1950s wool jackets and knit caps carrying canvas duffel bags along a stone dock toward the "
    "long dark grey hull of a lake freighter at dusk, her white front cabins lit, puddles on the dock.", "T"),
4: ("Inside a modest 1950s kitchen at dusk, seen from behind, a woman in a cardigan stands at the window with her back to the camera, looking out "
    "over a grey lake where the lights of a long freighter pass far away on the horizon.", "T"),
5: ("Wide shot of " + BRADLEY + ", tied up at a stone loading dock in late November, light snow flurries, a grey lake beyond, smoke from her funnel.", "T"),
6: ("Wide shot of " + LAKER + ", moving slowly into a brand-new concrete canal lock chamber in summer 1943, small crowds watching along the lock "
    "walls, flags on poles, an industrial riverside town behind.", "Y"),
7: ("Low-angle shot in a 1950s dry dock looking up at the flat steel bottom plating of a long lake freighter resting on rows of wooden keel blocks, "
    "one worker in overalls and a cap seen from behind shining a flashlight along a seam in the plates, puddles on the concrete floor.", "Y"),
8: ("Close shot of a ship captain's cabin desk at night in 1958: a fountain pen resting on a sheet of writing paper with no writing visible, "
    "a brass desk lamp casting warm light, a round porthole beside it showing a dark lake.", "N"),
9: ("Wide shot at night of a 1950s steel mill on the shore of Lake Michigan: tall smokestacks and blast furnaces glowing orange, steam drifting, "
    "the glow reflected on black water, an empty industrial dock in the foreground.", "N"),
10: ("Wide side view at night of " + BRADLEY + ", riding high and empty with a wide band of dark red bottom paint showing above the waterline, "
     "tied at an industrial dock under floodlights, a strong wind tugging at a flag.", "N"),
11: ("Low-angle shot of a Coast Guard station's tall white signal mast against a dark, racing November sky, two red triangular pennants flying "
     "stiff in a strong wind, one above the other.", "N"),
12: ("Wide shot of open Lake Michigan under a low grey sky in late afternoon, steep grey waves with white spray streaking off their crests, "
     "no land and no ships anywhere.", "N"),
13: ("Wide shot from a distance of " + BRADLEY + ", running north along a low, dark wooded shore on a grey November morning, rough water with "
     "whitecaps, spray at her bow.", "N"),
14: ("View from the roof of the stern deckhouse of " + BRADLEY + ", looking forward along her long deck of hatch covers toward the tall white front "
     "cabins far ahead, big grey waves rolling up alongside from behind, dusk, no people on deck.", "N"),
15: ("Wide shot at dusk of " + BRADLEY + ", moving steadily across big following seas, her long deck level, lights on in her front cabins and "
     "stern deckhouse, spray blowing off the wave tops.", "N"),
16: ("Inside the pilothouse of a 1950s lake freighter at dusk, seen from behind, two officers in dark wool coats and caps stand at the front "
     "windows, a large wooden ship's wheel, brass instruments and a round radar screen glowing green, a grey heaving sea outside.", "N"),
17: ("View through the rear windows of a lake freighter's pilothouse at dusk, looking down the full length of her long deck: hatch covers in a "
     "long row, a long steel unloading boom lying along the deck, the stern deckhouse far away with its lights on, grey seas on both sides, no people.", "N"),
18: ("Wide shot from a distance at dusk of " + SARTORI + ", pitching in heavy grey seas, her lights on, spray bursting over her bow.", "N"),
19: ("Wide shot of a dark, empty lake under the last grey light of a November dusk, heavy seas and blowing spray, nothing on the water.", "N"),
20: ("Wide shot at night of " + SUNDEW + ", heading out between two harbor piers into big breaking waves, her searchlight on, spray bursting over "
     "the pier ends, a small lighthouse on the pier.", "N"),
21: ("Wide shot at night of a small 36-foot Coast Guard motor lifeboat with a white hull at the end of a harbor channel, huge waves breaking over the "
     "pier ends ahead of it, the boat turning back toward the harbor lights.", "N"),
22: ("Wide shot at night over a dark, stormy lake: several bright parachute flares hang in the sky, lighting the whitecaps below with a cold "
     "white glow, the small lights of a plane far away.", "N"),
23: ("Close shot at night of heavy dark waves rolling under a black sky, faint light catching their crests, nothing else in the frame.", "N"),
24: ("Wide shot at grey dawn from the deck of " + SUNDEW + ", looking out over rolling grey water: far away, a small orange life raft with two tiny "
     "figures in dark coats sitting on it, a low wooded island on the horizon, the cutter's rail in the foreground.", "N"),
25: ("A 1958 public hearing in a small-town hall: a long table of Coast Guard officers in dark uniforms seen from behind, a single empty witness "
     "chair facing them, townspeople in coats on folding chairs, tall windows with grey winter light.", "Y"),
26: ("A 1959 government office: a heavy wooden desk with a thick typed report lying open under a lamp, the typing too small to read, a fountain "
     "pen, an American flag on a stand in the corner, an empty leather chair.", "Y"),
27: ("Inside the cabin of a 1959 survey ship: a technician in a work shirt seen from behind watches a paper sonar recorder drawing dark wavy "
     "lines on a moving roll of paper, a grey lake through a porthole.", "Y"),
28: ("A small yellow two-person research submarine sitting in a cradle on the deck of a work boat on a calm grey lake, two crew members in life "
     "vests seen from behind, a crane above it.", "R"),
29: ("Underwater shot of a small remotely operated vehicle with two bright lamps descending into dark green lake water, its thin cable trailing up "
     "into the gloom, particles drifting.", "U"),
30: ("The torn end of a long steel ship hull section standing upright on grey silt, jagged steel plates catching the white light of a robot's lamps, "
     "the rest of the hull fading into darkness, no people.", "U"),
31: ("Wide shot of a small Lake Huron harbor at dusk today: a stone breakwater with a small light at its end, calm grey water, a few houses with "
     "warm windows along the shore.", "M"),
32: ("An old bronze ship's bell still mounted on a bracket on the steel deck of a sunken lake freighter, lightly coated with fine silt, lit by a "
     "single lamp, dark water beyond.", "U"),
33: ("An old bronze ship's bell hanging on a dark wooden stand in a small maritime museum, warm display lighting, a dark background, nobody in "
     "the room.", "M"),
34: ("A plain, low granite memorial stone on the grass of a lakeside park at dusk, its face turned away from the camera, calm grey Lake Huron "
     "beyond, a flagpole, bare trees.", "M"),
}

CLIPS = {
1: "An 8-second locked-off wide shot at dusk of " + BRADLEY + ", moving steadily away across big following grey seas, spray blowing off the wave tops, her lights coming on. Slow, natural motion. Muted 1950s colour film look, fine grain. No people visible. " + NOLETTER,
2: "An 8-second wide shot at dusk across a stormy lake through blowing spray and snow: far away on the horizon, the small lights of a long ship; for a moment a dull orange glow lights the spray far away, then fades, and only dark water is left. Slow, quiet, distant. Muted 1950s colour film look. No people. " + NOLETTER,
3: "An 8-second shot at night from the deck of " + SUNDEW + ": a searchlight beam sweeps slowly across heavy dark waves and blowing spray, finding nothing. Muted 1950s colour film look, fine grain. No faces. " + NOLETTER,
4: "An 8-second wide shot of grey first light over a calm Lake Huron at dawn, low clouds lifting, a long low shoreline far away, gentle swell, very slow natural motion. Modern documentary look. No people. " + NOLETTER,
}

THUMBS = [
 "Low-angle wide shot at dusk of " + BRADLEY + ", heading into huge grey waves on Lake Michigan, spray exploding over her bow, her front cabin windows lit, a dark sky with a thin band of last light, the ship small in the lower third of the frame with open dark sky above. Muted 1950s colour film look. No people. " + NOLETTER,
 "Wide shot of " + BRADLEY + ", seen from far away across a dark stormy lake at dusk, a single light at her bow, the sky heavy and dark, the ship small and alone in the lower third of the frame. Muted 1950s colour film look. No people. " + NOLETTER,
]


if __name__ == '__main__':
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'flow')
    os.makedirs(out, exist_ok=True)
    lines = [P[n][0] + ' ' + LOOK[P[n][1]] for n in sorted(P)]
    open(os.path.join(out, 'flow-prompts.txt'), 'w').write('\n'.join(lines) + '\n')
    open(os.path.join(out, 'flow-clips.txt'), 'w').write('\n'.join(CLIPS[n] for n in sorted(CLIPS)) + '\n')
    open(os.path.join(out, 'flow-thumbnails.txt'), 'w').write('\n'.join(THUMBS) + '\n')
    print(len(lines), 'image prompts,', len(CLIPS), 'clips,', len(THUMBS), 'thumbnails')
