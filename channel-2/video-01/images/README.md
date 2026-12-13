# Video 01 pictures: how to get them

Every picture in this film comes from one of three places:

1. **Real archive pictures** (most of the film). You download them by hand in a browser, because this cloud environment can't reach the archive sites.
2. **Pictures we make ourselves:** maps, the ship profile, evidence cards, the placard and chapter cards. These are built in code here from public-domain map data (Natural Earth), so they cost nothing and are clearly the channel's own work.
3. **Permission items:** the Gasperados' underwater images. Use these only after a written yes.

**No AI pictures of the sinking, the wreck or real people.** If an AI illustration is ever used for a general scene, it gets an ILLUSTRATION label, and the "Altered or synthetic content" box is ticked at upload.

`source-log.csv` lists every planned picture: which script section it's for, the archive, the item ID, the URL, the credit line, and columns to tick once checked and downloaded. **Fill in the log as you go.** It's your proof if a Content ID claim ever hits public-domain material.

## Step by step for the archive pictures

Do this on a computer, in a normal browser.

### 1. Navy photos (NHHC, "NH" numbers)

Items: NH 41869, NH 1226, NH 106706, NH 94985, NH 42484, NH 42488, NH 42415, NH 43790, NH 111082, NH 90278.

1. Open the item's URL from `source-log.csv`.
2. **Read the "Copyright Owner" or courtesy line under the picture before downloading.**
   - "Naval History and Heritage Command" or "U.S. Navy" means it's free to use.
   - A private person's name (for example "Courtesy of Paul H. Silverstone") means skip it, or ask that person.
3. Click the image, or its "Download" or "High resolution" link, and save the largest version.
4. Save it to `channel-2/video-01/images/archive/` with the file name from the log, for example `nh41869.jpg`.
5. In the log, set `rights_field_checked` and `downloaded` to `yes`, and paste the exact credit wording.
6. Take a screenshot of the page showing the rights line, and save it next to the image as `nh41869-rights.png`.

### 2. Coast Guard Historian's Office photos ("igphoto" numbers)

Items: 2001789209 (crew), 2003059334 (ship), 2001759309 (Lamphey grave), 2002846197 (another cutter's crew).

1. Open the URL. Each page has a "Download" button and an info panel.
2. Read the panel.
   - "Public domain" with no private donor is fine.
   - "Scanned from … family" or "Courtesy of [person]" means skip it, or get written permission.
   - Two Tampa crew photos are family scans (2002863384, 2002105742). They're **not** in this film unless the Coast Guard or the family gives a written OK.
3. Save the image and a rights screenshot, as above.
4. **Never use** the painting of the sinking (igphoto 2002905912, by John Wisinski). The Coast Guard Art Program bars commercial use without written consent.

### 3. 1918 newspaper front pages

1. Chronicling America (loc.gov): open the page URL in the log and choose "Download → JPEG" or "PDF", the largest size.
2. Portal to Texas History: open the Houston Post page and use the download options. Read the Portal's reuse terms page once.
3. These were published in 1918, so they're public domain. In the edit, crop to the headline and check the crop doesn't include a wire-service photo.

### 4. National Archives (catalog.archives.gov)

1. Search the catalog for:
   - `Tampa cutter`
   - `revenue cutter Miami`
   - `165-WW convoy`
   - `Gibraltar 1918`
   - `Signal Corps convoy 1918` (film, Record Group 111)
2. Use only items made by a federal agency. Skip anything marked as donated, newsreel, or "CBS".
3. Each item has a download button. Note its **NAID** number in the log.
4. For film, download the original file from the catalog, not a re-upload elsewhere, and mute any added music. That's the most common trigger for false Content ID claims.

### 5. Library of Congress pictures

Open each item and read the "Rights Advisory" line. "No known restrictions on publication" is fine. Anything else means skip it.

### 6. Welsh newspapers, 1919 (UB-91's tour)

Search Welsh Newspapers Online (newspapers.library.wales) for "UB 91" in 1919. These papers are pre-1930, and the National Library of Wales doesn't claim copyright in its scans; read its reuse page once to confirm. **Don't use** People's Collection Wales item 497148: it carries a non-commercial licence.

### 7. Sites you must use by hand only

These block or refuse automated downloading, so use them only in your own browser and never with a script:

- dvidshub.net
- dco.uscg.mil
- Wikimedia Commons

Commons copies must always be traced back to the original archive. Download from there, and credit there.

## Underwater images (Gasperados)

Not usable until you have a written yes. A short request email (I can draft it) should:

- say what the film is;
- say that the channel is monetized;
- ask which images and footage you may use, and how they want to be credited;
- offer to send them the finished film before it goes public.

Until you have a yes, sections 08 and 09 use our own depth graphic and evidence cards instead.

## Pictures we make here (no download needed)

These are built. They're in `made/`; see `made/README.md` for the list and `made/CUE-SHEET.md` for when each one comes up in the voiceover.

- **Maps:** 32 charts. The coastlines and depth contours come from Natural Earth (public domain), drawn in the chart-paper style. The wreck mark is roughly 50 miles off Newquay, with no coordinates, and is labelled as illustrative.
- **Cards and graphics:** the museum placard, ten section title cards, the depth scale (300+ ft), the evidence labels, timeline and name cards, the recap, lower thirds and photo labels.
- **Motion:** the 3-second sting, PLAN ONE typed out, the convoy animation and the closing route-to-X sequence.

Anything that depends on a line still marked ⚠ in the script is in `made/check-before-use/`.

## Before upload

- [ ] Every picture in the edit has a row in `source-log.csv` with `rights_field_checked = yes`.
- [ ] Every credit line is in the video description.
- [ ] Nothing from Great Lakes Files is used.
- [ ] Run YouTube's Checks before publishing.
