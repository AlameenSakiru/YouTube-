# Flow image prompts for video 7. Each prompt is the scene (P) plus the look for its style (LOOK).
# Written for Google Flow: a full sentence scene, camera terms, positive phrasing, plain ASCII.
# Colour style for this video: cold grey fog and grey-green water on 7 May 1965, faded 1960s colour for Rogers City
# and the courts, green-blue water for the wreck today, clean natural light for the Straits today.
# The ships must look like the real ones (a viewer complained about video 4's Cedarville): a laker with the pilothouse
# at the very front, the funnel at the very back and a long unloading boom on deck; ocean cargo ships with their
# superstructure in the middle.

NOLETTER = "A clean image with plain, unmarked hulls, surfaces and signs, and no lettering, names or numbers anywhere. Cinematic 16:9 wide frame."

LOOK = {
 "H": "Shot as a cinematic still from a historical drama set in the Straits of Mackinac, Michigan, on a May morning in 1965: muted 1960s colour film with fine grain, thick cold grey fog, soft diffused light, grey-green water. Every ship, piece of equipment and item of clothing is accurate for the mid-1960s. People are small in the frame or seen from behind, never close up. " + NOLETTER,
 "R": "Shot as a 1960s colour photograph in northern Michigan, faded Kodachrome colours, natural light, fine grain. Every building, vehicle, piece of furniture and item of clothing is accurate for the late 1950s and the 1960s. People are small in the frame or seen from behind, never close up. " + NOLETTER,
 "U": "Shot as an underwater documentary photograph of a shipwreck in the cold, clear fresh water of the Straits of Mackinac, between 40 and 110 feet deep: green-blue water, soft daylight filtering down from above, the bright white beams of divers' lights, quagga mussels and fine silt on the rusted steel, realistic detail. Divers, if any, are small in the frame and seen from behind. " + NOLETTER,
 "B": "Shot as a modern colour documentary photograph in the Straits of Mackinac in northern Michigan, natural light, true-to-life colour, sharp detail. People are small in the frame or seen from behind. " + NOLETTER,
}

CEDAR = "a 1920s Great Lakes self-unloading freighter about 590 feet long, with a long, low grey hull, white cabins at the very front topped by a small square pilothouse with a row of windows, a long flat deck lined with square hatch covers, a long steel unloading boom lying flat along the deck, and at the very back a white deckhouse with one funnel"
LAKER = "a long Great Lakes self-unloading freighter with a grey hull, white cabins and a small pilothouse at the very front, a long deck with an unloading boom lying along it, and a deckhouse with one funnel at the very back"
TOPD = "a 1950s Norwegian ocean-going cargo ship with a tall, sharply raked, heavy steel bow, a dark hull, cargo masts and derricks on her foredeck, and a white superstructure in the middle of the ship"
WEISS = "a 1960s West German ocean-going cargo ship with a dark hull, a white superstructure in the middle of the ship, cargo derricks, and white wooden lifeboats hanging from davits"
BRIDGE = "the Mackinac Bridge, a five-mile-long suspension bridge with two tall ivory-coloured towers in the middle, a long green central suspension span between them, and long, low green steel truss approach spans running to each shore"
PILOT = "the inside of a 1960s Great Lakes freighter's pilothouse: a row of square windows across the front, a large ship's wheel, a brass engine-order telegraph, a round radar screen and a radio telephone handset on the wall, worn wooden panelling"

P = {
1: "Epic wide shot from low on the water of " + CEDAR + ", steaming fast through thick grey fog on flat water, her outline soft and grey in the mist, a white bow wave, the rest of the world hidden. 35mm lens.",
2: "Low close shot from the water of the grey steel bow of a long lake freighter cutting fast through flat, grey-green water in thick fog, a white bow wave curling away, the rest of the ship lost in the mist. Telephoto lens.",
3: "Wide shot across flat grey water in thick fog, the faint dark outline of a large ship just visible far away in the mist, barely more than a shadow, an eerie stillness.",
4: "Wide shot of " + PILOT + ", an officer in a 1960s work jacket and cap seen from behind holding the radio telephone handset to his ear, the windows completely white with fog.",
5: "Wide shot of empty, flat grey water in thick fog, a single orange-and-white ring buoy and a wooden oar floating on the surface, nothing else in sight, a quiet and sombre mood.",
6: "Wide interior shot from the back of a plain 1960s government hearing room, three United States Coast Guard officers in dark blue uniforms seated at a long wooden table at the far end, a few men in suits seen from behind on wooden chairs in the foreground, tall windows, flat daylight, a serious mood.",
7: "Wide interior shot from the back of a 1960s American federal courtroom, rows of empty wooden benches in the foreground, the judge's high wooden bench far away at the front with an American flag beside it, wood panelling, tall windows, a serious mood.",
8: "Wide shot looking forward along the deck of " + CEDAR + " from her stern, the long row of hatch covers and the unloading boom leading toward her small lit pilothouse at the very front, thick grey fog all around, the pilothouse windows glowing faintly.",
9: "Aerial wide shot on a clear summer day of " + BRIDGE + ", spanning the deep blue Straits of Mackinac between two forested shores, a lake freighter passing far below it.",
10: "Wide shot from a shoreline of a thick bank of white fog rolling low over cold, calm water toward the tall towers of " + BRIDGE + ", the towers rising out of the fog, soft spring morning light.",
11: "Wide shot of a busy limestone shipping harbour on Lake Huron in the 1960s, " + LAKER + ", tied up at a long concrete loading dock, conveyor belts carrying pale crushed limestone, and a huge pale-grey quarry with terraced walls behind the harbour, bright overcast day.",
12: "Wide shot of a small Michigan lakeside town in spring in the 1960s, modest wooden houses with front porches along a quiet street, a white church steeple, bare trees just coming into leaf, the grey lake visible at the end of the street.",
13: "Wide shot at night from a distance of " + LAKER + ", plunging through enormous storm waves on Lake Michigan in November 1958, white water bursting over her deck, rain and spray blowing sideways through the glow of her deck lights.",
14: "Wide shot at dawn of " + CEDAR + ", steaming out of a small harbour past the end of a concrete breakwater with a small white light on it, low mist on the calm water, a pale spring sky.",
15: "Wide side-on shot of " + CEDAR + ", loaded deep and low in the water, her hatch covers closed, steaming through grey early-morning light with mist thickening on the water around her.",
16: "Shot from inside a 1960s freighter's pilothouse looking forward through a row of square windows, the long deck and hatch covers in front fading into thick white fog after a short distance, a ship's wheel in the foreground.",
17: "Close shot of the brass steam whistle on the funnel of a 1960s lake freighter blowing a thick plume of white steam into grey fog, condensation dripping from the metal.",
18: "Close shot of a 1960s wooden judge's bench with a wooden gavel resting on a neat stack of blank typed court papers, a brass desk lamp, soft window light, shallow depth of field.",
19: "Wide shot of " + PILOT + ", an officer in a 1960s work jacket seen from behind leaning over the round radar screen, its green sweep showing several glowing blips, the windows white with fog.",
20: "Wide shot in thick grey fog of " + WEISS + ", heading toward the camera at a distance, her shape faint in the mist, a pale bow wave, her lifeboats hanging on their davits.",
21: "Wide shot in thick grey fog of the tall, sharply raked bow of " + TOPD + ", looming far off, dark and indistinct, a faint bow wave below it, menacing.",
22: "Wide shot of " + PILOT + ", a captain in a dark 1960s uniform jacket and peaked cap seen from behind, standing at the fogged front windows with the radio telephone handset held to his ear, waiting, tense.",
23: "Wide interior shot of the bridge of " + TOPD + ", an officer in a dark 1950s merchant navy uniform seen from behind speaking into a radio telephone handset, large windows white with fog, brass instruments and a wooden wheel.",
24: "Wide shot in thick fog of " + TOPD + ", moving slowly through flat grey water, only a small ripple at her bow, her masts and derricks faint in the mist.",
25: "Wide shot from the deck of a long grey lake freighter looking out over the rail as the enormous dark, sharply raked bow of an ocean cargo ship bursts out of the thick fog only a short distance away, heading straight for the side of the ship, terrifying scale.",
26: "Close shot from above of white water boiling and churning at the stern of a dark-hulled cargo ship as her propeller goes hard into reverse, grey fog over the water.",
27: "Wide shot from a distance in thick grey fog of the tall, sharply raked bow of " + TOPD + ", striking the side of " + LAKER + ", near the middle of the long grey hull, steel plates buckling, spray bursting up, no people visible.",
28: "Close shot of bent and twisted steel railings and buckled deck plates at the edge of a grey freighter's deck, scraped paint, fog drifting past.",
29: "Wide shot from behind of several 1960s crewmen in work clothes struggling to pull a huge canvas tarpaulin down over the side of a grey freighter's hull, grey water churning far below, thick fog all around.",
30: "Wide shot from behind of 1960s crewmen hurrying along the long deck of a grey lake freighter in thick fog, pulling bulky orange life jackets over their work clothes, hatch covers beside them.",
31: "Wide shot in fog of " + WEISS + ", standing close by on flat grey water, her white lifeboats swung out over the side on their davits, ready to lower, small figures at her rail.",
32: "Close shot of a heavy anchor chain roaring out of the hawse pipe at the bow of a grey lake freighter, the anchor plunging into grey water with a splash, rust flakes flying, fog.",
33: "Close shot of a heavy anchor chain pulled bar-tight from the bow of a grey lake freighter down into the grey water, the steam windlass on the foredeck straining, spray, fog.",
34: "Wide shot from a distance in thick fog of " + CEDAR + ", low in the water at the bow, grey water washing over her foredeck around the pilothouse, her stern riding high, moving slowly.",
35: "Wide shot from behind of a group of 1960s sailors in bulky orange life jackets gathered on the deck of a grey lake freighter, tilted slightly, waiting near the rail, thick fog.",
36: "Wide shot of a white steel lifeboat hanging from its davits, swung out over the side of a grey lake freighter above grey water, the ropes taut, thick fog beyond.",
37: "Wide shot from far away in thick grey fog of a long grey lake freighter rolling over onto her side, her deck tilting up toward the sky, water pouring off her, a dark, sombre moment, no people visible.",
38: "Wide shot of flat grey water in thick fog where a ship has just gone down, slow rings of ripples spreading out, a few pieces of floating wood, nothing else, a heavy silence.",
39: "Wide shot of a white wooden lifeboat being lowered on ropes down the dark side of an ocean cargo ship toward grey water, sailors in it seen from behind, thick fog.",
40: "Wide shot from behind of sailors in a white wooden lifeboat rowing into thick grey fog, oars dipping into flat water, nothing visible ahead of them.",
41: "Wide shot from behind of a lookout in a 1960s seaman's jacket at the rail of a cargo ship, his arm stretched out pointing into the grey fog over the water.",
42: "Wide shot from behind of sailors in a white wooden lifeboat leaning over the side and reaching down toward a man in an orange life jacket in the grey water beside the boat, his arm raised to grab their hands, alive and holding on, fog, urgent.",
43: "Wide shot of a white wooden lifeboat alongside the dark hull of an ocean cargo ship, a rope ladder hanging down the side to it, the fog beginning to thin, pale light.",
44: "Wide shot of the empty concrete breakwater of a small Lake Huron harbour on a grey spring day in 1965, calm grey water, no ships, a quiet, sad stillness.",
45: "Wide shot today of calm blue water in the Straits of Mackinac, a small white dive boat tied to a white mooring buoy, divers' flags on its stern, " + BRIDGE + " far away on the horizon.",
46: "Underwater wide shot of the enormous rusted hull of a long freighter lying on its side on the lake bed, its upturned flat bottom forming a wall of steel covered in mussels, two small divers with lights hovering beside it.",
47: "Underwater shot of a diver seen from behind gliding slowly along the flat, upturned bottom plates of a sunken freighter, rows of rivets and mussels, green-blue water, light filtering from above.",
48: "Underwater shot looking along the upward-facing side of a long sunken freighter covered in mussels and silt, the hull stretching away into green gloom, shafts of daylight from the surface.",
49: "Underwater wide shot of a long sunken freighter lying in one piece on the lake bed, fading away into green-blue gloom, the small lights of divers far along her hull.",
50: "Underwater close shot of a crack running across the rusted steel plates of a sunken ship's hull, mussels growing along its edges, lit by a diver's white light, green water beyond.",
51: "Wide shot at sunset of calm water in the Straits of Mackinac, a single white mooring buoy floating in the foreground, " + BRIDGE + " far away on the horizon, orange and purple sky.",
52: "Wide interior shot from the back of a 1960s American federal appeals courtroom, rows of empty wooden benches, a long raised wooden bench at the front with three tall empty leather chairs, wood panelling, tall windows, a solemn mood.",
53: "Close shot of a plain, closed hardcover book with a blank dark cover lying on a wooden table beside a stack of old typed papers and a pair of reading glasses, soft lamp light.",
54: "Wide shot today of a small lakeside park on Lake Huron, a dark polished stone memorial with a large old ship's anchor resting beside it on the grass, the calm blue lake behind, the stone's face turned away from the camera, a quiet morning.",
55: "Wide shot of a large old brass ship's bell hanging from a wooden frame inside a small maritime museum, soft window light falling on it, a quiet, respectful mood.",
56: "Wide shot at dusk of " + BRIDGE + ", the last wisps of fog lifting off the water, its lights coming on, a modern Great Lakes freighter passing beneath the central span.",
57: "Wide shot at sunset from the shore of the Straits of Mackinac, " + BRIDGE + " on the right of the frame, calm water reflecting an orange and purple sky, the left half of the frame open sky and water.",
}

THUMBS = [
 "Wide shot in thick grey fog of the enormous, sharply raked dark bow of a 1950s ocean cargo ship bursting out of the mist straight toward the side of a long grey Great Lakes freighter with her small pilothouse at the very front, a white bow wave, the moment before a collision. The left third of the frame is soft grey fog. High contrast, cinematic, historically accurate for 1965. " + NOLETTER,
 "Split view at the waterline: above the water, " + BRIDGE + " at dawn with a pale sky; below the waterline, in green-blue water, the rusted hull of a long sunken freighter lying on its side on the lake bed, lit by a diver's light. High contrast, vivid, cinematic. " + NOLETTER,
 "Wide shot of the inside of a 1960s freighter pilothouse, a captain seen from behind holding a radio telephone handset, and through the fogged front windows the huge dark bow of another ship looming out of the fog. The right third of the frame is fog. High contrast, cinematic, historically accurate for 1965. " + NOLETTER,
]
