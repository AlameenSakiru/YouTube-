# The Great Lakes Shipwreck Atlas (product, in progress)

A digital download to sell at $24: a wall map of about 50 wrecks, five single-lake maps, a guidebook PDF with one page per wreck, printable cards, and QR codes to the channel's videos.

## Status (6 December 2026): built, ready to upload

Build everything with `python3 build_all.py` and then `python3 build_cover.py`. Output goes to `out/` (not kept in git):

- `out/Great-Lakes-Shipwreck-Atlas.zip` (about 26 MB): the product file to upload.
- `out/cover.jpg` (1600 x 1000) and `out/cover-square.jpg` (1200 x 1200): the store cover.

What is in the zip:

| Folder | Files | Built by |
|---|---|---|
| (top) | START HERE.pdf: what is in each folder and how to print it | `build_all.py` |
| 1 Wall map | 36x24 in, 24x18 in, A1, A2; tape-together versions on 9 or 16 letter pages and 9 A4 pages | `build_map.py`, `build_tiles.py` |
| 2 Lake maps | five maps at letter, 11x17 in, A4, A3 | `build_lake_maps.py` |
| 3 Guidebook | 62 pages: cover, how to use, before you visit, overview, contents, five lake pages, 50 wreck pages, videos (QR codes), sources and credits | `build_guide.py` |
| 4 Wreck cards | 50 cards and 4 extras, nine to a page | `build_cards.py` |

Data:

- `wrecks.csv`: the checked list of 50 (Superior 12, Huron 12, Michigan 11, Erie 8, Ontario 7; four never found). Three passes: every figure was confirmed on a page read in full, replaced by what that page says, or left blank. The column `single_source_fields` names what still rests on one source.
- `guide.json`: for each wreck, the story (111 to 129 words), how to see it, what the sources do not agree on, and the sources read in full.
- `listing.md`: the store name, price, description, and the lines to say in video 10.

To change a fact: edit `wrecks.csv` or `guide.json`, then run the two build commands again. The wreck number comes from the id (GL07 is number 7) and is the same on every map, card and page.

**Update, 25 December 2026, later:** pages 8, 12 and 20 of the guidebook corrected after a fact check: the *Henry B. Smith* left Marquette at about 4 pm (not 10 am), the *Bannockburn* has a second source (MPR News), and the *Cedarville* page names the Maritime Administration's "nearly split in half". The shop text says "almost a century" for the *Smith*.

**Update, 25 December 2026:** the notes on the wreck pages were rewritten in plain words (humanizer check, `research/channel-review-2026-12-25/human-check.md`), and the shop text is new (top of `listing.md`). On Gumroad the files are separate PDFs numbered 0 to 6; this update changes numbers 1 and 6.

**Update, 24 December 2026:** on sale at Gumroad for $4.99; 40 visits and no sale so far, because almost nobody sees the link: see `sell-plan.md`. Fixed a printing mistake on guidebook page 8 (a long source name ran into the video title), and added film links for the *Ironton* and the *Carl D. Bradley* (five films now). The same day every page of every file was tested with the new `check_pages.py`: fixed the 11 x 17 lake maps (the wreck list was printed over itself), guidebook page 44, city names hidden behind numbers (Kingston, Oswego, Milwaukee), and gold rings that covered the first letter of a name. Run `check_pages.py` and `check_maps.py` after every build. New shop pictures: `python3 build_shop_images.py`. The build needs `pip install qrcode pypdfium2`.

**To do**

- Upload to the selling site (the user), then put the link in `listing.md`, the video descriptions and pinned comments.
- Before a second edition: open the two sites that refuse automated reading (hmdb.org, michiganpreserves.org) by hand to settle the Charles S. Price depth and confirm the Sanilac Shores preserve rows.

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
- Selling site: Selar (chosen 7 December 2026; Gumroad's payout to Nigeria is not sure, and Nestuge was tried first).
