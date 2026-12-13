# Last Sounding: logo and banner prompts

The house palette is chart paper `#EDE6D6`, ink `#141414`, oxblood `#9B2D2A` and verdigris `#3E7C72`. Don't use navy, amber, phosphor green, radar, typewriter type or "case file" motifs: those are the Great Lakes Files look.

AI image tools often get text wrong, so generate the artwork without words. Then add the name in an editor (Canva, Photopea, Figma) using DM Serif Display, with Barlow Condensed for any small line.

## Logo (profile picture)

- Upload at 800 × 800 px. YouTube crops it to a circle and shows it as small as 98 px, so keep it bold and simple.

### Prompt

> A minimalist emblem for a maritime history documentary channel. A traditional sailor's sounding lead (a tapered lead weight used to measure sea depth) hanging straight down on a thin line, centred inside a circular ring. The line has small marker ties at intervals, like a real lead line. Behind the weight, three or four faint concentric depth-contour lines in the style of an old Admiralty nautical chart. A small oxblood-red X sits just below the weight, marking a wreck position. Flat vector illustration with crisp, confident ink lines, like an engraved chart symbol. Colours: warm cream paper background #EDE6D6, near-black ink #141414, oxblood red #9B2D2A accent, with a touch of verdigris teal #3E7C72 in the contour lines only. Square format, centred, lots of empty margin so it survives a circular crop. Reads clearly at very small sizes.

**Negative prompt:** text, letters, words, numbers, photorealistic, 3D render, gradient, glow, navy blue, amber, orange, bright green, radar screen, anchor clip-art, skull, ship's wheel, cartoon, clutter, drop shadow.

### Simpler fallback

> Flat vector icon: a single sounding lead weight on a line above a small oxblood X, on a cream circle with a thin near-black ring. Engraved nautical chart style. Colours #EDE6D6, #141414, #9B2D2A. No text. Square, centred, generous margin.

## Banner

- Upload at 2048 × 1152 px (16:9).
- Keep the name and tagline inside the centre 1235 × 338 px. That's the only part every device shows.

### Prompt

> A wide, horizontal, antique Admiralty-style nautical chart printed on warm cream paper #EDE6D6, with subtle paper grain and faint fold creases. Fine near-black ink #141414 linework throughout: flowing bathymetric depth-contour lines, many tiny scattered depth-sounding numbers, and a light latitude and longitude grid with tick marks along the borders. An elegant engraved compass rose at the far left. A fictional, unnamed stretch of coastline with hatched shoreline at the far right. A dashed oxblood-red #9B2D2A route line crosses from left to right and ends in a small oxblood wreck symbol (an X inside a small circle) near the right edge. A few contour lines are tinted soft verdigris teal #3E7C72. The centre of the image is calm and uncluttered, with only faint contours, leaving clear space for a title. Quiet, scholarly, museum-quality cartography. Flat, top-down view, 16:9.

**Negative prompt:** text, words, letters, labels, place names, ships, people, photorealistic sea, underwater scene, dark background, navy blue, amber, orange, bright green, radar, sonar screen, glow, neon, 3D, heavy vignette, clutter in the centre.

### Version 2 prompt (fixes the crop problem)

The first generated banner (13 Dec 2026) looked right but put the compass rose at the top and the wreck mark low. On desktop and mobile YouTube only shows the middle band of the image, so both were cut off. Use this version instead:

> A wide, horizontal, antique Admiralty-style nautical chart on warm cream paper #EDE6D6, with subtle grain and faint fold creases, fine near-black ink #141414 linework. COMPOSITION IS CRITICAL: every important element sits inside the middle horizontal third of the image. The top third and bottom third hold only plain paper with a few very faint contour lines. At the far left, vertically centred, an elegant engraved compass rose, small enough to fit inside the middle third. At the far right, vertically centred, a hatched fictional coastline and a small oxblood #9B2D2A wreck symbol (an X inside a circle) just offshore. A dashed oxblood route line runs from the compass side to the wreck symbol along the lower edge of the middle third. The centre of the image is open and calm, with only faint contours, to leave room for a title. A few contour lines tinted verdigris teal #3E7C72, scattered small depth-sounding numbers. Plain tick marks on the border with no degree labels or coordinates. Flat, top-down, quiet, museum-quality cartography, 16:9.

Negative prompt: same as above, plus: coordinates, degree labels, latitude numbers, longitude numbers, elements in the top or bottom third.

### Text to add yourself, centred inside the safe area

- **LAST SOUNDING** in DM Serif Display, ink `#141414`.
- A thin oxblood rule underneath it.
- A tagline in Barlow Condensed, letter-spaced, ink or oxblood. Options:
  - SHIPWRECKS · MARITIME MYSTERIES · REAL ARCHIVES
  - Lost ships. Real sources.
  - Every wreck has a final depth.
- Optional: a small "New film every [day]" line once the upload day is fixed.

## Checks before uploading

- Look at the logo at thumbnail size, next to a few competitors' logos. If the weight turns into a blob, use the simpler fallback.
- Check the banner in Studio's crop preview on desktop, TV and mobile.
- Make sure nothing in the art comes from Great Lakes Files and nothing uses GLF's colours.
- Keep both files and their prompts in `channel-2/branding/`.

## Finished banner (13 Dec 2026)

- `branding/last-sounding-banner.png`: 2048 × 1152, 1.8 MB, ready to upload.
- Built from `branding/source/banner-art-v2.webp`, the art made with the version 2 prompt, by `tools/make_banner.py`. The script:
  - upscales the art;
  - blends the hard-edged middle strip into the paper;
  - redraws the frame and cleans the bottom margin;
  - sets the title (DM Serif Display) and tagline (Barlow Condensed SemiBold), both under the SIL Open Font License.
- Checked crops:
  - **Desktop:** compass, title, tagline, route and wreck mark all visible.
  - **Phone:** title, tagline and route visible.
  - **TV:** the whole chart.
