# Video 13 notes

## Publish time (the user's rule, 15 December)

Schedule it about 2 hours before the nightly peak on Studio's "When your viewers are on YouTube" card: **10:00 PM Nigeria time** (21:00 UTC, 4 PM in New York) Monday to Saturday, or **8:00 PM** (19:00 UTC) on a Sunday. Check the box says PM. If the user sends a newer card, read it again first. Details: [research/publish-timing-2026-11-19.md](../research/publish-timing-2026-11-19.md).

## Reminder: put the Atlas link in a QR code (the user's idea, 15 December)

Show a QR code on screen that opens the Great Lakes Shipwreck Atlas page:
https://greatlakesfiles.gumroad.com/l/shipwreck-atlas

**Why it helps:** many people watch long documentaries on a TV, where they can't click a link in the description. A QR code lets them open the page on their phone without typing anything. Phone viewers can't scan their own screen, so the narration should also say the link is in the description.

**How to do it:**
- Make the code ourselves with a Python library (`segno` or `qrcode`), not an online QR site; some of those use redirect links that expire or track people. Put the plain Gumroad link inside, with no link shortener.
- Keep the code plain black on white, with a white border around it (the "quiet zone"), at least 280 px tall on the 1080p frame. It can sit on a paper tag that matches the video's look, with words like "Scan for the Atlas", but don't colour or decorate the code itself, or phones may fail to read it.
- Show it once, for about 8 to 10 seconds, at the point where the narration mentions the wreck's number in the Atlas. Not in the first minute and not in the middle of the story's big moment. Never put it in the thumbnail.
- Narration line, for example: "scan the code on screen, or find the link in the description."
- Before uploading, test it: play the final video on a TV or monitor and scan it with a phone from about 2 metres away.

**Rules check:**
- QR codes are allowed on YouTube. The page it opens has to follow YouTube's external links policy, and a Gumroad page selling our own product does.
- It's our own product, not a sponsor, so the "paid promotion" box stays off.
- One code per video, so it doesn't feel like an advert.

**Afterwards:** compare Atlas sales for the week after video 13 with the week before, to see whether the code made a difference.
