# Video 01 · channel-made graphics

Everything here was drawn from scratch for Last Sounding. There is no GLF material, no AI imagery, no stock and no archive pictures. The coastlines and depth contours come from Natural Earth (public domain). The fonts are DM Serif Display and Barlow Condensed (SIL Open Font License); copies and licences are in `channel-2/branding/fonts/`.

- **Size:** every still is 3840×2160 (UHD), so you can push in and it stays sharp on a 1080p or 4K timeline. The clips are 3840×2160, 30 fps, H.264.
- **When each one comes up:** see `CUE-SHEET.md`.
- **To rebuild:** run `tools/make_maps.py`, `tools/make_cards.py`, then `tools/make_motion.py` (each one's header says how).

## Folders

| Folder | What's in it | How to use it |
|---|---|---|
| `maps/` | Charts, often in steps (`_a`, `_b`, `_c` …) | Cut or dissolve between the steps to build the chart up |
| `cards/` | Full-frame text cards on chart paper | Use as they are |
| `overlays/` | Transparent PNGs: photo labels, lower thirds, evidence labels | Lay them over the archive photo |
| `motion/` | Short clips | Drop them on the timeline |
| `check-before-use/` | Cards that depend on a line still marked ⚠ | Don't use until the line is confirmed (see below) |

## What's honest about the charts

- **The wreck:** its exact position has not been published. The X sits about 50 miles NNW of Newquay. It is labelled "ABOUT 50 MILES OFF NEWQUAY · POSITION ILLUSTRATIVE · NOT PUBLISHED" and gives no coordinates.
- **Convoy routes, Tampa's track, the U-boat marker and the search chart's wrecks and targets** are illustrations, and each chart says so.
- **Real positions** are marked as such:
  - UB-91's logged position for Tampa, 50°40'N 6°19'W.
  - Hebburn, 51°40'N 7°13'W.
  - Baldersby and Hirano Maru are placed from uboat.net's wording ("9 miles E½S of Codling Bank LV" and "200 miles S of Ireland") and marked APPROX.

## Check before use

| File | Depends on |
|---|---|
| `x01_quote-vice-consul.png` | Checked 13 Dec 2026: now quotes the NH 41869 caption, confirmed live |
| `x02_ship-profile_compare-with-NH-1226.png` | A simplified outline (one funnel, two masts). Compare it with photo NH 1226 and don't use it if the shape is wrong |
| `x04_records-disagree.png` | Checked 13 Dec 2026: 20:15 (U-boat log) and 20:45 (convoy hydrophone and radio operators) both have two sources |
| `x05_quote-admiralty.png` | The Admiralty wording in the Coast Guard WWI narrative |
| `x05_record-straight_1–3.png` | Cyclops line checked 13 Dec 2026 (NH 41869 caption). Still open: the Admiralty "two lost" wording |
| `x07_wmec-902_confirm-dates.png` | Checked 13 Dec 2026: commissioned 16 March 1984 (Coast Guard history) |
| `x07_wmec-902_card.png` | Year checked 13 Dec 2026 (1984). Full-card stand-in used while there is no WMEC-902 photo |
| `x09_news-timeline.png` | Checked 13 Dec 2026: "assessing" removed; 26 April and the British reports are confirmed |

## The voiceover (fixed)

The first recording, `On_the_fourteenth_of.mp3` (20:25), had section 05 twice and no section 06. Section 06 was generated separately from `video-01/voiceover-section-06.txt` and spliced in at 10:39.6, where the duplicate began; the duplicate was cut. The result is `video-01/voiceover-full.mp3` (19:24), with its timing in `video-01/voiceover-timing.json`. `CUE-SHEET.md` uses those times.
