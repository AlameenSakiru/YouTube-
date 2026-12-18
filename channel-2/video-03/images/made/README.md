# Video 03 · channel-made graphics

Everything here was drawn from scratch for Last Sounding:
- **No outside material:** no GLF material, no AI imagery, no stock. Archive photos are not in this folder: they are in `../archive/`, listed with their credits in `../source-log.csv`.
- **Map data:** coastlines and depth contours from Natural Earth, which is public domain.
- **Fonts:** DM Serif Display and Barlow Condensed (SIL Open Font License); GNU FreeMono for the typewritten slips (GPL with the font exception). Copies and licences are in `channel-2/branding/fonts/`.
- **Size:** every still is 3840×2160.
- **To rebuild:** run `tools/make_maps_v03.py`, `tools/make_cards_v03.py` and `tools/make_motion_v03.py` (each file's header says how).
- **Brand sting:** `motion/v00_sting_3s.mp4` is the same one used in videos 01 and 02.
- **Sounding-line clips:** `motion/v01_sounding-line_22s.mp4` (the opening, after the bow photo) and `motion/v10_sounding-line_10s.mp4` (chapter 10). A line drops to the seabed, about 180 feet down. They show no ship, no wreck and no diver, and are labelled ILLUSTRATION.

| Folder | What's in it |
|---|---|
| `maps/` | Charts, some in steps (`_a`, `_b`, `_c`). Tows and routes are illustrations, not logged tracks. The reef is a soft circle with no coordinates. |
| `cards/` | Chapter cards (`c00_`), text, figure and quote cards, the depth diagram (`c10_depth`) and the length comparison (`c10_lengths`) |
| `overlays/` | Transparent PNGs: photo labels with credits (`o_…`), and the subscribe and like lower thirds |
| `motion/` | The brand sting and the two sounding-line clips |

`tools/shots_v03.py` says which graphic goes with each picture note in the script.
