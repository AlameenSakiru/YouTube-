# Video 02 · channel-made graphics

Everything here was drawn from scratch for Last Sounding:
- **No outside material:** no GLF material, no AI imagery, no stock and no archive pictures.
- **Map data:** coastlines and depth contours from Natural Earth, which is public domain.
- **Fonts:**
  - DM Serif Display and Barlow Condensed (SIL Open Font License);
  - GNU FreeMono for the typewritten quote slips (GPL with the font exception).
  - Copies and licences are in `channel-2/branding/fonts/`.
- **Size:** every still is 3840×2160.
- **To rebuild:** run `tools/make_maps_v02.py`, `tools/make_cards_v02.py` and `tools/make_motion_v02.py` (each file's header says how).
- **Brand sting:** `motion/v00_sting_3s.mp4` is the same one used in video 01.
- **Opening clip:** `motion/v01_sounding-line_22s.mp4`, a sounding line dropping to the seabed, nearly 40 metres down (`tools/make_motion_v02.py`). It stands in for dive video we don't have.

| Folder | What's in it |
|---|---|
| `maps/` | Charts, some in steps (`_a`, `_b1`…`_b5`) that build up |
| `cards/` | Chapter cards (`c00_`), text, figure and quote cards |
| `overlays/` | Transparent PNGs: photo labels, lower thirds, subscribe and like |
| `motion/` | The brand sting and the opening sounding-line clip |

`tools/shots_v02.py` says which graphic goes with each picture note in the script. How honest the charts are, and what is still missing, is in `../../FILM.md`.
