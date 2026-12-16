# Video 13 notes

## Decisions (15 December)

- **Story:** the Carl D. Bradley (Lake Michigan, 18 November 1958), told as a reconstruction from the real records. The user said go ahead.
- **Look:** darker. The user preferred dark to the light "weather office" test, so the reconstruction keeps the same tags, data and type in a dark palette (graphite, not the navy of videos 3 to 11).
- **Flow:** the user has access and credits.
- **Real photos:** first search public-domain sources (photos published before 1931, federal Coast Guard and NOAA photos, CC BY photos of the bell, the memorial and the Sundew). Email the Alpena library and BGSU only if that search comes up short.

## Publish time (the user's rule, 15 December)

Schedule it about 2 hours before the nightly peak on Studio's "When your viewers are on YouTube" card: **10:00 PM Nigeria time** (21:00 UTC, 4 PM in New York) Monday to Saturday, or **8:00 PM** (19:00 UTC) on a Sunday. Check the box says PM. If the user sends a newer card, read it again first. Details: [research/publish-timing-2026-11-19.md](../research/publish-timing-2026-11-19.md).

## Title (if the Bradley is chosen; revised 15 December)

- **First choice:** The Carl D. Bradley and the Michigan Town That Lost 23 Men in One Night
- **Backup:** One Michigan Town Lost 23 Men When the Carl D. Bradley Went Down
- The report's "The Carl D. Bradley's Last Storm, Rebuilt From the 1958 Weather Records" was dropped. It sells the method, which nobody searches for. The method goes in the thumbnail, the first 30 seconds and the description instead.
- Why: the ship's name comes first because people search for it (the lesson of video 3). Competitors this month used "broke in two", "two men lived" and "longest ship"; nobody leads with Rogers City. It is one sentence, a new shape for the log.
- Before locking it: confirm "23 of the 33 from Rogers City" in two real sources (so far only search summaries of NOAA and NWS pages).

## Pictures: real material plus Flow images (the user's idea, 15 December)

Video 12 used only real material (photos, clippings, adverts) and our own drawings. Video 13 mixes them with Flow images:

- **Real first.** Wherever a real photo, clipping, map or document exists, use it. This answers the "not one authentic picture" complaint on video 11. Download and credit it the same way as video 12.
- **Flow fills the gaps.** Use Flow for the scenes no camera saw: the storm at night, the moment she went down, the deck and pilothouse, the wreck on the lake bed today if no free photos exist, and moody scenes between chapters. Aim for about 25 to 35 Flow images out of about 170 shots, used at the big moments.
- **How it works.** When the script is done, I write the shot plan and mark the Flow shots. I give the user a numbered prompt document (like `video-11/flow/flow-prompts.docx`). The user makes the images in Flow and sends them back named by number. I check each one before it goes in the video.
- **Accuracy.** Each ship prompt describes the real ship's layout, checked against real photos of her: a laker has her pilothouse at the bow and her funnel at the stern, with no bridge in the middle. I reject any image with the wrong ship type, modern details for the period, lettering or a mangled hull.
- **Labels and rules.** Every Flow image says ILLUSTRATION on screen, and the description says which pictures are AI. Altered or synthetic content stays Yes. No real person is drawn, there are no faces of the crew, no one is shown hurt or in the water, and there is no lettering in the images. Our labels go on top.
- If the user wants motion, a few of the key moments can be Flow video clips instead of stills. They use more Flow credits, so only for the 3 or 4 biggest moments.

## Reminder: put the Atlas link in a QR code (the user's idea, 15 December)

Show a QR code on screen that opens the Great Lakes Shipwreck Atlas page:
https://greatlakesfiles.gumroad.com/l/shipwreck-atlas

**Why it helps:** many people watch long documentaries on a TV, where they can't click a link in the description. A QR code lets them open the page on their phone without typing anything. Phone viewers can't scan their own screen, so the narration should also say the link is in the description.

**How to do it:**
- Make the code ourselves with a Python library (`segno` or `qrcode`), not an online QR site; some of those use redirect links that expire or track people. Put the plain Gumroad link inside, with no link shortener.
- Keep the code plain black on white, with a white border around it (the "quiet zone"), at least 280 px tall on the 1080p frame. It can sit on a paper tag that matches the video's look, with words like "Scan for the Atlas", but don't colour or decorate the code itself, or phones may fail to read it.
- Show it once, for about 8 to 10 seconds, at the point where the narration mentions the wreck's number in the Atlas. Not in the first minute and not in the middle of the story's big moment. Never put it in the thumbnail.
- **Changed on 16 December (the user):** from video 14, also show a small corner QR tag early, in the first 3 minutes, where most viewers still are. See docs/05-script-and-production.md, step 4. In video 13 it is shown twice: a corner tag from 2:33.6 to 2:44.8 (over the "What's real in this film" card, silent), and the full-screen Atlas card from 17:50 to 18:03.
- Narration line, for example: "scan the code on screen, or find the link in the description."
- Before uploading, test it: play the final video on a TV or monitor and scan it with a phone from about 2 metres away.

**Rules check:**
- QR codes are allowed on YouTube. The page it opens has to follow YouTube's external links policy, and a Gumroad page selling our own product does.
- It's our own product, not a sponsor, so the "paid promotion" box stays off.
- One code per video, so it doesn't feel like an advert.

**Afterwards:** compare Atlas sales for the week after video 13 with the week before, to see whether the code made a difference.
