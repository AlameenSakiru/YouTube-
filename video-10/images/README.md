# Video 10 pictures

`001.jpg` to `097.jpg` are the Flow images, one per `F` shot in `../shot-plan.txt`, in order (1376x768).

`crops.json` lists pictures used cropped, as `[left, top, right, bottom]` in pixels. Each crop keeps the 16:9 shape.

| Picture | Why it is cropped |
|---|---|
| 048 | Keeps the one schooner alone. The full picture has a second ship |
| 050 | Removes a second schooner |
| 051 | Removes a lit schooner, so only the floating bag and crate are left |
| 069 | Hides a partly visible face |

| 026 | Keeps the empty starry lake. The full picture has a sailboat with two people |
| 085 | Leaves out a second boat. The lettering on the hull was painted out (see below) |

`085.jpg` is a repaired copy. Flow wrote "UNCREWED SURVEY" on the hull and in its reflection. The letters were painted over with clean hull colour from the same rows.

Better versions of 026 and 085 can be made with the prompts in `../flow/redo-026-085.txt` (line 1 is 026, line 2 is 085). This is optional, because the crops above already work. If new ones are used, remove their entries from `crops.json`.
