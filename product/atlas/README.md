# The Great Lakes Shipwreck Atlas (product, in progress)

A digital download to sell at $24: a wall map of about 50 wrecks, five single-lake maps, a guidebook PDF with one page per wreck, printable cards, and QR codes to the channel's videos.

## Status (6 December 2026)

**Done**

- `wrecks.csv`: the checked list of 50 (Superior 12, Huron 12, Michigan 11, Erie 8, Ontario 7; four never found). Three passes: every figure was confirmed on a page read in full, replaced by what that page says, or left blank. The column `single_source_fields` names what still rests on one source.
- `build_map.py`: the wall map (any size). `python3 build_map.py out/wall-map/wall-map-36x24in.pdf 36 24`
- `build_lake_maps.py`: five single-lake maps for a home printer. `python3 build_lake_maps.py out/lake-maps/lake-maps-letter.pdf 11 8.5`
- Print files are written to `out/` (not kept in git; rebuild with the two commands above): wall map at 36x24 in, 24x18 in, A1, A2; lake maps at letter, 11x17 in, A4, A3.

**To do**

- Guidebook PDF (one page per wreck: facts, story, how to see it, sources), wreck cards, QR codes to the videos, cover image, product description, and the zip to upload.
- A page for the selling site.

**Research record**

- `research-notes-v3.md` (Lake Erie pass), `research-notes-v2.md` (31 corrections, 5 replacements), `research-notes.md` and `wrecks-draft.csv` (first draft: do not build from it).
- Still Wikipedia-only: Bannockburn, Asia; Gunilda's second source is one sentence. Charles S. Price depth is 94 ft on Wikipedia against 47 to 64 ft from a preserve page that could not be read.
- Sources that could not be used: shotlinediving.com (machine-compiled), hmdb.org, michiganpreserves.org, greatlakeships.org and maritimehistoryofthegreatlakes.ca (refuse automated reading), ohioshipwrecks.org (now an unrelated site), mnhs.gitlab.io (login).
- On the maps, wrecks without a published position are drawn as rings from the place description (the `AREA` table in `build_map.py`). Those are for drawing only and are not positions.

## Rules for this product

- Two sources per fact, as in the videos. Where sources disagree, say "according to".
- Positions only where a public source publishes them. Grave sites and withheld positions (for example the Edmund Fitzgerald, Hamilton and Scourge) are shown as a general area only.
- Deaths: a count only. No names and no detail.
- "Recreational dive" and "technical dive" in the draft are sorted by depth (about 130 ft), not statements from a preserve. The guidebook must say so, and must tell readers to check local rules before visiting any wreck.
- Selling site: Selar or Nestuge (Gumroad's payout to Nigeria is not sure).
