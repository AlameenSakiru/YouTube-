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
| `x01_quote-vice-consul.png` | The exact wording in DANFS |
| `x02_ship-profile_compare-with-NH-1226.png` | A simplified outline (one funnel, two masts). Compare it with photo NH 1226 and don't use it if the shape is wrong |
| `x04_records-disagree.png` | The 20:45 convoy time (single-source) |
| `x05_quote-admiralty.png` | The Admiralty wording in the Coast Guard WWI narrative |
| `x05_record-straight_1–3.png` | The Cyclops line (H-Gram 013) and the Admiralty "two lost" wording |
| `x07_wmec-902_confirm-dates.png` | WMEC-902's commissioning year |
| `x09_news-timeline.png` | The 26–28 April timeline and the Coast Guard's "assessing" wording |

## The voiceover needs one fix before the edit

The recording `On_the_fourteenth_of.mp3` (20:25) has **section 05 twice and no section 06**:

- 8:12–10:39: section 05, "A week of silence" (keep this one).
- 10:39–13:06: section 05 again, word for word (cut this; it runs from 10:39.6 to 13:06.4).
- Section 06, "The U-boat that came to Wales" (UB-91's other victims, the surrender at Harwich, Briton Ferry, Chepstow), was never generated.

To fix it, generate section 06 alone in ElevenLabs with the same voice and settings. The text is in `video-01/voiceover-section-06.txt` (229 words, about 1½ minutes). Insert it at 10:39.6, where the duplicate began. The finished voiceover will run about 19½ minutes.
