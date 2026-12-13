# USCGC Tampa: existing coverage, popular claims and myths, and storytelling angles for Last Sounding's first documentary

Research date: 13 December 2026.

**Method and limits (read first)**
- youtube.com (including its oEmbed API), Google's autocomplete API (suggestqueries.google.com), history.uscg.mil, mycg.uscg.mil, taskandpurpose.com, maritime-executive.com, divernet.com and shipwrecksandseadogs.com were all outside this session's network allowlist. The page fetches failed.
- So everything below comes from **web-search extracts**, not from reading the full pages. Re-read each key page by hand before the script is locked.
- No `week.py` YouTube helper exists anywhere in `/home/user/YouTube-/`. The only YouTube tool in the repo, `tools/monitor/public_stats.py`, scrapes channel pages with a browser user-agent, which our rules forbid, so I did not use it.
- **Most YouTube view counts, lengths and upload dates could not be collected.** Where a number appears below, it comes from the earlier scan.

---

## 1. YouTube and online coverage: what already exists

### Takeaway
Tampa is not untouched on YouTube. There is at least one older video from a large established channel: The History Guy's 2021 "The U.S. Coast Guard in the Great War: USCGC Tampa". Since the 2026 find there have also been:
- a podcast-style video with the Coast Guard historian and a Gasperados diver
- two news Shorts
- at least two small-channel "FOUND / tragedy" videos
- dive footage on the diver's own channel

No long-form (20+ minute) documentary built on archive material was found. That still leaves a real gap, but the channel will not be "first".

### Cited Findings
**Videos found (views, lengths and dates not retrievable this session unless stated)**

| # | Title | Channel | Date | Notes |
|---|---|---|---|---|
| 1 | "The U.S. Coast Guard in the Great War: USCGC Tampa" ([youtu.be/sfohWGHj0XY](https://www.youtube.com/watch?v=sfohWGHj0XY)) | The History Guy | 2021 | TheTVDB lists it as 2021 episode 86. Its description says: "On September 26, 1918, the United States suffered its greatest naval combat loss of the First World War." It came out before the discovery. Views not retrieved. ([TheTVDB](https://thetvdb.com/series/the-history-guy-history-deserves-to-be-remembered/episodes/8742708)) |
| 2 | "The Sinking and Discovery of USCGC Tampa" ([youtu.be/M-gHHsBpYSU](https://www.youtube.com/watch?v=M-gHHsBpYSU)) | Probably *Shipwrecks and Sea Dogs* | 2026 | Video version of a podcast episode with Coast Guard historian William Thiesen and Gasperados diver Dom Robinson. The Foundation for Coast Guard History promoted it. ([Shipwrecks and Sea Dogs](https://www.shipwrecksandseadogs.com/the-sinking-and-discovery-of-the-uscgc-tampa/); [FCGH](https://fcgh.org/shipwrecks-and-sea-dogs-podcast-premiers-episode-on-the-sinking-and-discovery-of-the-uscgc-tampa/)) |
| 3 | "USCG Tampa FOUND: America's Deadliest Coast Guard Disaster" ([youtu.be/u5Ei38PjaTM](https://www.youtube.com/watch?v=u5Ei38PjaTM)) | Unknown | After Apr 2026 | The title wording repeats a doubtful superlative (see section 2). |
| 4 | "The Horrific USCGC Tampa Tragedy" ([youtu.be/GE95A6kEwCQ](https://www.youtube.com/watch?v=GE95A6kEwCQ)) | Unknown | Unknown | Its description mentions UB-91. |
| 5 | "USCGC Tampa: The Ship That Vanished With All 131 Aboard" ([youtu.be/_-v9xxqye7I](https://youtu.be/_-v9xxqye7I)) | Unknown | Nov–Dec 2026 | 7:42 long, 24 views at the earlier scan (repo report `reports/World shipwreck channel launch plan.md`). |
| 6 | "U.S.S. Tampa - Pageantry, Protection, & Patriotism" ([youtu.be/0JgsJmLbueY](https://www.youtube.com/watch?v=0JgsJmLbueY)) | Unknown | Unknown | Possibly a Tampa-local history piece. Not checked. |
| 7 | Short: "Wreckage of U.S. Coast Guard Cutter Tampa Discovered Off Cornwall, United Kingdom" ([shorts/o1KJ2HPvXRo](https://www.youtube.com/shorts/o1KJ2HPvXRo)) | Unknown | 2026 | Same title as the USCG press release, so possibly an official Coast Guard upload. Unconfirmed. |
| 8 | Short: "Divers discover the wreck of the U.S. Coast Guard cutter 'Tampa' from WWI" ([shorts/wStHr0hFw5Y](https://www.youtube.com/shorts/wStHr0hFw5Y)) | Unknown | 2026 | News Short. |

**Other coverage**
- **The divers' own footage.** Gasperados diver Dom Robinson runs the YouTube channel @DeepWreckDiver and keeps a playlist of dives from "the #Gasperados hunt for the USCG Tampa". An open.video mirror carries one of those dives, "NOT Identified - HUGE Mystery Shipwreck in 90 Metres (270 feet)", on a different, unidentified wreck. — [open.video](https://open.video/@deep-wreck-diver/v/not-identified-huge-mystery-shipwreck-in-90-metres-270-feet); [Shipwrecks and Sea Dogs](https://www.shipwrecksandseadogs.com/the-sinking-and-discovery-of-the-uscgc-tampa/); [Divernet on Robinson's channel](https://divernet.com/scuba-news/wrecks/tech-divers-solve-one-of-last-channel-u-boat-mysteries/)
- **TV news video.** An AP package ran on local US stations on 11 May 2026. — [WTVY](https://www.wtvy.com/video/2026/05/11/wreckage-us-coast-guard-ship-lost-during-wwi-has-been-found-off-coast-england-2/); [WDTV](https://www.wdtv.com/video/2026/05/11/wreckage-us-coast-guard-ship-lost-during-wwi-has-been-found-off-coast-england-2/)
  - BBC regional news and BBC *Spotlight* also covered the find. The Western Front Association page embeds the BBC video. — [Western Front Association, July 2026](https://www.westernfrontassociation.com/news/2026/july/discovery-of-uscgc-tampa/)
  - All of this is TV footage, which our rules don't allow us to use.
- **Older official Coast Guard video on its WWI role.**
  - Two 2017 centennial videos on DVIDS: convoy escort and patrol duties (DVIDS 562096) and the Coast Guard's entry into the war (DVIDS 517903). The search extract showed tiny download counts (9 and 13).
  - A five-part series, "The Fighting Coast Guard".
  - A military.com video, "Plan One, Acknowledge".
  - Sources: [DVIDS 562096](https://www.dvidshub.net/video/562096/100th-anniversary-coast-guards-convoy-escort-and-patrol-duties); [DVIDS 517903](https://www.dvidshub.net/video/517903/100th-anniversary-coast-guards-entry-into-world-war); [military.com](https://www.military.com/video/forces/coast-guard/plan-one-acknowledge-and-the-coast-guards-military-baptism-of-fire/5389480309001). These links came from search results; dvidshub.net was not opened, per the rules.
- **Same-name search clutter.** Searching "USCGC Tampa" also brings up the modern cutter, for example "USCGC Tampa (WMEC 902) returns home following 88 day multi mission Caribbean Sea patrol". The 1921 cutter (WPG-48) also shares the name. — [YouTube result](https://www.youtube.com/watch?v=Q7ARWg0Y13A); [Wikipedia WPG-48 (search result only)](https://en.wikipedia.org/wiki/USCGC_Tampa_(WPG-48))
- **No Tampa-specific UB-91 video was found.** No high-view general "Coast Guard in WWI" video was found either. The History Guy's channel has related Coast Guard episodes, including the wartime Coast Guard Auxiliary and a podcast episode pairing Tampa with USCGC Icarus. — [The History Guy site](https://thehistoryguy.com/videos/the-extraordinary-wartime-contributions-of-the-u-s-coast-guard-auxiliary/)

**Search-demand signals (indirect only)**
- The find was syndicated very widely: AP stories carried by Yahoo, WUSF, WHSV and phys.org, plus CBS, Fox Weather, Smithsonian, military.com and others. That points to a broad one-off news spike in late April to May 2026. — [phys.org](https://phys.org/news/2026-05-wreckage-coast-ship-lost-wwi.html); [Fox Weather](https://www.foxweather.com/lifestyle/sunken-wwi-ship-found-off-england-coast-solving-century-old-mystery); [military.com](https://www.military.com/coast-guard-cutter-tampa-wreck-found-off-uk-coast-after-over-100-years); [WUSF](https://www.wusf.org/local-state/2026-05-06/wreckage-coast-guard-cutter-tampa-sunk-by-u-boat-wwi-found-off-england)
- **Tampa Bay is a local audience.** Local outlets ran their own angles:
  - WFLA tied the ship's name to Gasparilla.
  - The Tampa Bay History Center explained why the find matters and has a Tampa mural outside its door.
  - Sources: [WFLA](https://www.wfla.com/news/hillsborough-county/wwi-coast-guard-ship-tampa-named-for-gasparilla-ties-found-wrecked-off-uk-coast/); [Tampa Bay 28](https://www.tampabay28.com/news/local-news/tampa-metro-west-hillsborough-county/tampa-bay-history-center-historian-explains-why-finding-the-coast-guard-cutter-tampa-wreck-matters); [Tampa Bay History Center](https://tampabayhistorycenter.org/blog/long-lost-cutter-local-memory-and-mural-outside-our-door/)

### Inferences
- **The History Guy's 2021 video is the main competitor.** It comes from an established channel and probably holds the most lifetime views on this topic. It predates the wreck find, so it cannot cover the hunt.
  - Our edge is the "lost and found" second half, plus fuller use of the Wales material (the boat plate) and the convoy record.
  - Check its length and views by hand before final positioning.
- **Most post-find uploads are short:** news Shorts, a 7-minute narration and a podcast video. A 22–35 minute documentary with archive material and a sourced, careful script would be the longest and best-sourced treatment, but only if the script sticks closely to the sources.
- **Name clutter is real.** Titles and tags should carry "1918", "WWI" or "World War I" so the film isn't buried under the modern WMEC-902 cutter.

### Gaps
- **Missing YouTube data.** For items 1–8 I could not get views, lengths, upload dates or channel names. All of youtube.com, including oEmbed, was blocked. The owner should check these by hand in a browser, or allow `www.youtube.com` for oEmbed only, or provide a YouTube Data API key.
- **No autocomplete data.** I couldn't collect autocomplete phrases for "uscgc tampa", "coast guard cutter tampa", "tampa wreck found" or "coast guard world war 1", because suggestqueries.google.com was blocked. Type these into YouTube's search box by hand and record the suggestions.
- **No Gasperados licensing data.** I could not confirm whether Gasperados or Deep Wreck Diver footage is offered for licensing.

---

## 2. Popular claims and myths, checked

### Takeaway
The core facts hold up well:
- one torpedo from UB-91 on 26 September 1918
- under three minutes to sink
- all 131 aboard lost (111 Coast Guard, 4 US Navy, 16 British)
- 18 Gibraltar convoys escorted

Several popular framings are wrong or need careful wording:
- "deadliest US naval loss of WWI"
- "found 108 years later"
- "escorted convoys without loss"
- "first" or "only" claims
- "the Seneca was lost"
- "largest loss in Coast Guard history"

### Cited Findings
**Claim A: "Largest / deadliest US naval loss of WWI."**
- Who repeats it:
  - National Geographic's headline: "the Deadliest U.S. Naval Loss of WWI". — [National Geographic](https://www.nationalgeographic.com/history/article/tampa-wwi-shipwreck-black-coast-guards)
  - The History Guy: "greatest naval combat loss". — [TheTVDB](https://thetvdb.com/series/the-history-guy-history-deserves-to-be-remembered/episodes/8742708)
  - Many news outlets: "largest single American naval combat loss of life in World War I". — [the-past.com](https://the-past.com/news/divers-find-wwi-wreck-of-us-coast-guard-cutter/); [tbbwmag](https://tbbwmag.com/2026/04/30/tampa-shipwreck-found/)
  - A news-aggregator headline: "biggest US Navy loss of World War One". — [Newswav](https://newswav.com/article/divers-find-missing-wreck-of-the-biggest-us-navy-loss-of-world-war-one-more-A2605_IKzqdr)
- What the Navy says: NHHC's H-Gram states that the **largest loss of life for the US Navy during the war was the collier USS Cyclops** (March 1918, cause unknown, not combat). — [NHHC H-Gram 013-5](https://history.navy.mil/about-us/leadership/director/directors-corner/h-grams/h-gram-013/h-013-5.html)
- Another case: NHHC's photo caption for USS Ticonderoga says it was sunk by U-152 on 30 September 1918 "with the loss of 213 lives". That is more than Tampa, and it was also enemy action. But Ticonderoga was a Navy cargo or transport ship carrying soldiers, not a combat vessel. — [NHHC NH 42415](https://www.history.navy.mil/our-collections/photography/numerical-list-of-images/nhhc-series/nh-series/NH-42000/NH-42415.html); [USNI Proceedings 1939](https://www.usni.org/magazines/proceedings/1939/february/loss-ticonderoga)
- Verdict:
  - **"Deadliest US naval loss" and "biggest US Navy loss" are wrong.**
  - "Largest naval *combat* loss" holds only if Ticonderoga is excluded as a non-combatant. The defensible wording is "the largest loss of life on a US *combat vessel* in WWI", or the Coast Guard's own, safer framing (Claim B).

**Claim B: "The Coast Guard's largest loss of the war."**
- Coast Guard history material, via search extract: Tampa's loss was the largest single loss of Coast Guard personnel in the war. The official Coast Guard WWI fact sheet lists 111 killed in action (7 commissioned officers) and 81 deaths from other causes, out of 8,835 Coast Guardsmen who served. — [USCG WWI fact sheet (PDF)](https://media.defense.gov/2017/Aug/09/2001790506/-1/-1/0/WWI%20INFO%20-%20FINAL%20AUG%208.PDF); [USCG WWI page](https://www.history.uscg.mil/Browse-by-Topic/Conflicts/World-War-I/)
- Verdict: **supported**, and the safest superlative for titles. The 111 Coast Guard dead on Tampa equal the fact sheet's whole "killed in action" total. That means almost every Coast Guardsman killed in action in WWI died on this one ship. This is my inference from two numbers; confirm with the historian's office before saying it on air.

**Claim C: "Sank in under three minutes."**
- Repeated by Task & Purpose ("sank in less than three minutes, with no survivors"), National Geographic and the Coast Guard's Long Blue Line article (per the earlier session). — [Task & Purpose](https://taskandpurpose.com/history/wwi-shipwreck-coast-guard-tampa/); [National Geographic](https://www.nationalgeographic.com/history/article/tampa-wwi-shipwreck-black-coast-guards); [USCG Long Blue Line](https://www.history.uscg.mil/Research/THE-LONG-BLUE-LINE/Article/2925474/the-long-blue-line-the-tampaa-legacy-of-courage/)
- Verdict: **supported by Coast Guard sources.** There were no survivors, so the timing must come from the German side (UB-91's log) or later reconstruction. Say "the U-boat's commander reported..." or "she sank in under three minutes, according to the Coast Guard". Don't present it as eyewitness fact.
- **The time of the attack varies:** 7:30 pm (Divernet, probably the sighting), 20:15 (Wikipedia's account based on the war diary) and 8:45 pm (Memorial Park Jacksonville). — [search extract summary of Divernet / Memorial Park](https://memparkjax.org/florida-fallen/uscgc-tampa/); NHHC DANFS, via extract: "at 1930 that evening ... the warship was spotted by UB-91". — [NHHC DANFS Tampa I](https://www.history.navy.mil/content/history/nhhc/research/histories/ship-histories/danfs/t/tampa-i.html). Avoid giving a minute-precise time on screen, or show "sighted about 7:30 pm" with its source.

**Claim D: "131 lost" vs "130 lost".**
- **131** = 111 Coast Guardsmen + 4 US Navy + 16 British (11 Royal Navy + 5 civilians, as one extract breaks it down). — [tbbwmag](https://tbbwmag.com/2026/04/30/tampa-shipwreck-found/); [the-past.com](https://the-past.com/news/divers-find-wwi-wreck-of-us-coast-guard-cutter/); [Smithsonian headline](https://www.smithsonianmag.com/history/divers-discover-the-shipwreck-of-a-world-war-i-era-coast-guard-cutter-which-vanished-with-131-sailors-on-board-in-1918-180988676/)
- NHHC DANFS, via extract: 111 Coast Guardsmen, 4 US Navy sailors and 16 passengers, also given as "115 crew members and 16 passengers". — [NHHC DANFS](https://www.history.navy.mil/content/history/nhhc/research/histories/ship-histories/danfs/t/tampa-i.html)
- **130** (only 15 British) appears in the TogetherWeServed / Roads to the Great War blog, a weaker source. — [TogetherWeServed blog](https://blog.togetherweserved.com/the-loss-of-coast-guard-cutter-uss-tampa/); [Roads to the Great War](https://roadstothegreatwar-ww1.blogspot.com/2017/05/the-loss-of-coast-guard-cutter-uss-tampa.html)
- One Quora answer inflates it to 138. Ignore it. — [Quora](https://www.quora.com/How-many-U-S-Coast-Guard-personnel-have-been-killed-in-combat-in-history)
- Verdict: **use 131**, which both the Coast Guard and NHHC give. Don't say "131 Coast Guardsmen": only 111 were Coast Guard.

**Claim E: "Only US warship lost with all hands in WWI."**
- USS Cyclops (Navy collier, March 1918) was also lost with everyone aboard, and NHHC calls it the Navy's largest loss of life of the war. — [NHHC H-Gram 013-5](https://history.navy.mil/about-us/leadership/director/directors-corner/h-grams/h-gram-013/h-013-5.html)
- Verdict: **unsafe.** It might hold for "lost with all hands to enemy action", but I found no source that states it. Don't use it.

**Claim F: "First US warship sunk in WWI."**
- The armed yacht USS Alcedo, torpedoed 5 November 1917, was the first US vessel lost. USS Jacob Jones, torpedoed 6 December 1917, was the first US destroyer lost to enemy action. — [NHHC H-Gram 013-5](https://history.navy.mil/about-us/leadership/director/directors-corner/h-grams/h-gram-013/h-013-5.html); [NHHC, sinking of Jacob Jones](https://www.history.navy.mil/browse-by-topic/wars-conflicts-and-operations/world-war-i/history/the-sinking-of-jacob-jones.html); [ABMC](https://abmc.gov/news-events/news/100th-anniversary-sinking-uss-jacob-jones)
- Verdict: **false** for Tampa. No source found makes this claim about Tampa directly; flag it if a scriptwriter reaches for it.

**Claim G: "Escorted 18 convoys without loss" / "without incident".**
- The 1918 Admiralty commendation, quoted in several places, says Tampa "acted in capacity of ocean escort to no less than 18 convoys from Gibraltar, comprising 350 vessels, with a loss of only two ships through enemy action". — [Last Stand on Zombie Island, Apr 2026](https://laststandonzombieisland.com/2026/04/28/uscgc-tampa-found/); [Maritime Executive editorial](https://maritime-executive.com/editorials/the-legacy-of-the-wwi-cutter-tampa); [USCG Long Blue Line (mycg mirror)](https://www.mycg.uscg.mil/News/Article/4490385/the-long-blue-line-the-tampaa-legacy-of-courage/)
- Some Coast Guard pieces say "without incident" or "without major incident". That refers to Tampa herself, not to the convoys' ships. — [USCG Tampa Trunk article](https://www.mycg.uscg.mil/News/Article/3597085/the-long-blue-line-happy-thanksgiving-the-tampa-trunk-artifacts-and-legacy-of-t/)
- Verdict: **"18 convoys" is supported. "Without loss" is wrong:** two ships were lost to enemy action. On the night she was sunk, she had just parted from convoy HG 107. — [NHHC DANFS via extract](https://www.history.navy.mil/content/history/nhhc/research/histories/ship-histories/danfs/t/tampa-i.html)

**Claim H: "Found 108 years later" vs "107 years".**
- Task & Purpose, Yahoo and the Smithsonian-style headlines say "108 years". — [Task & Purpose](https://taskandpurpose.com/history/wwi-shipwreck-coast-guard-tampa/); [Yahoo](https://www.yahoo.com/news/articles/wreck-coast-guard-cutter-sunk-180102755.html)
- Fox Weather, Indian Defence Review and others say "107 years". — [Fox Weather](https://www.foxweather.com/lifestyle/sunken-wwi-ship-found-off-england-coast-solving-century-old-mystery); [Indian Defence Review](https://indiandefencereview.com/divers-found-lost-american-wwi-warship-sank-131-men-on-board/)
- Verdict: from 26 September 1918 to late April 2026 is **107 years and 7 months**. "108 years" is a calendar-year count (2026 − 1918), not true elapsed time. For an honest title, use "107 years later", "a century later", or the two years "1918 / 2026".

**Claim I: Find date and how firm the identification is.**
- One account gives the find date as 26 April 2026 ("the all-volunteer British technical diving team Gasperados located a wreck believed to be the Coast Guard cutter Tampa"). A search summary attributes this to USNI's or the WFA's coverage; the exact page is unconfirmed. — [USNI Naval History, Aug 2026](https://www.usni.org/magazines/naval-history/2026/august/wreckage-coast-guard-cutter-tampa-discovered-cornwall-united)
- Another source says the divers located it "on April 29". — [search extract incl. tbbwmag/the-past](https://tbbwmag.com/2026/04/30/tampa-shipwreck-found/)
- Outlets say the Coast Guard confirmed it "on Wednesday". 29 April 2026 was a Wednesday. That is my calendar check; it fits **26 April (Sunday) as the dive and 29 April as the announcement**, but this is inference. — [military.com](https://www.military.com/coast-guard-cutter-tampa-wreck-found-off-uk-coast-after-over-100-years); [USCG press release (blocked)](https://www.news.uscg.mil/Press-Releases/Article/4472937/wreckage-of-us-coast-guard-cutter-tampa-discovered-off-cornwall-united-kingdom/)
- In July 2026 the Western Front Association still wrote that "work is still under way to confirm the identity of the wreck beyond doubt" and hoped for war-grave designation "soon". — [WFA](https://www.westernfrontassociation.com/news/2026/july/discovery-of-uscgc-tampa/)
- Evidence cited for the identification:
  - an anchor and a water-tube steam boiler
  - deck fittings compared against archive images
  - a diver *believes* he saw "Tampa" on a fire extinguisher, which they hope to photograph on a future dive
  - Sources: [Task & Purpose](https://taskandpurpose.com/history/wwi-shipwreck-coast-guard-tampa/); [military.com](https://www.military.com/coast-guard-cutter-tampa-wreck-found-off-uk-coast-after-over-100-years)
- Verdict: say "**identified by the Coast Guard as Tampa**" and attribute it. Don't claim a name was seen on the wreck.

**Claim J: depth and location.**
- Reported as "more than 300 ft", "about 320 ft" and "100 m (328 ft)", at about 50 miles off Newquay. The WFA says 50 *nautical* miles north of Newquay. — [WFA](https://www.westernfrontassociation.com/news/2026/july/discovery-of-uscgc-tampa/); [CBS News](https://www.cbsnews.com/news/shipwreck-tampa-world-wari-us-cutter-found-divers-england/)
- 1918 sources say "Bristol Channel". Use "more than 300 feet down, about 50 miles off Cornwall" and explain that "Bristol Channel" was the 1918 description.

**Claim K: "Bodies washed ashore in Wales"** (accuracy only, per the rules).
- Sources describe a small number of crew washing ashore in Pembrokeshire and being buried at Lamphey churchyard, including an "unknown shipmate" grave that the Coast Guard has photographed. The counts differ between sources. — [USCG photo: Lamphey grave](https://www.history.uscg.mil/US-Coast-Guard-Photo-Gallery/igphoto/2001759309/); [People's Collection Wales](https://www.peoplescollection.wales/items/1038486); [Lamphey War Memorial](https://ww1.wales/Pembrokeshire/Lamphey-War-Memorial/)
- Verdict: **broadly accurate, but the counts conflict.** Under the "no detail about the dead" rule, the film can at most say that very few were ever recovered, and show the Coast Guard's photo of the memorial stone. Don't give numbers or names.

**Claim L: the boat plate story.**
- On 14 April 1924 a wooden fragment with a brass plate marked "US Coast Guard boat number 718" was found on Rest Bay beach, Porthcawl, Wales. The finder's father, a local coastguard, sent it to the American Consulate in Cardiff. A US vice-consul called it "the only known recovered distinguishing part" of Tampa. NHHC photo NH 41869 shows it. — [Off the Beaten Track in Wales](https://offthebeatentrackinwales.wordpress.com/2017/05/16/brass-plate-washes-up-on-porthcawl-beach-1924/); [People's Collection Wales](https://www.peoplescollection.wales/items/548184); [NHHC DANFS](https://www.history.navy.mil/content/history/nhhc/research/histories/ship-histories/danfs/t/tampa-i.html)
- **Where the plate is now:** one account says it is in the USCG historic artifact collection; another says it went to Coast Guard Headquarters in Washington. — same sources as above
- Verdict: **supported by two or more sources**, including NHHC's own photo. Present "only known part" as the 1924 consul's statement, not as a fact in 2026.

**Claim M: common errors about the Coast Guard's WWI role.**
- "The Coast Guard had the highest casualty percentage of any US service in WWI." This is attributed to Coast Guard historian William Thiesen in news coverage, but I found no published calculation. — [search extract; see Smithsonian / Indian Defence Review](https://indiandefencereview.com/divers-found-lost-american-wwi-warship-sank-131-men-on-board/). Verdict: single-source attribution. If used at all, say "according to the Coast Guard's historian".
- "The Seneca was lost five days earlier." The Foundation for Coast Guard History memorial wording reads as if Seneca, the cutter, was lost. Seneca's men died trying to save the torpedoed steamer Wellington. — [FCGH](https://fcgh.org/united-states-coast-guard-to-honor-the-crew-of-the-uscgc-tampa-sunk-during-world-war-i/). Verdict: don't say "Seneca sank". Check the details against USCG sources before mentioning it.
- **"USS Tampa" vs "USCGC Tampa".** In wartime Tampa served under Navy control; the Lamphey stone says "USS Coast Guard Cutter Tampa". "USCGC" is the Coast Guard's own current usage. — [USCG Lamphey photo](https://www.history.uscg.mil/US-Coast-Guard-Photo-Gallery/igphoto/2001759309/); [Roads to the Great War](https://roadstothegreatwar-ww1.blogspot.com/2017/05/the-loss-of-coast-guard-cutter-uss-tampa.html). Explain once on screen; it's a nice detail, not an error to "debunk".
- **The UB-91 attribution "dispute".** One low-reliability blog says Coast Guard history "does not concede" UB-91. Coast Guard sources say UB-91's captain confirmed the sinking after the war. — [USCG Long Blue Line](https://www.history.uscg.mil/Research/THE-LONG-BLUE-LINE/Article/2925474/the-long-blue-line-the-tampaa-legacy-of-courage/); [TogetherWeServed blog](https://blog.togetherweserved.com/the-loss-of-coast-guard-cutter-uss-tampa/). Verdict: treat UB-91 as settled and ignore the blog.

### Inferences
- The safest superlative is "**the Coast Guard's largest loss of the war**". "America's deadliest naval loss" fails because of Cyclops (NHHC) and, arguably, Ticonderoga.
- "Lost with all hands" plus "131" plus "under three minutes" are all well supported and need no superlative.
- Writing "107 years" when others say "108" is a small but visible sign of accuracy. A pinned corrections comment can explain it.

### Gaps
- **Largest loss in Coast Guard history.** From memory (not verified this session), two later Coast Guard-crewed ships likely had larger losses: USS Leopold (1944) and USS Serpens (1945). Any "largest loss in Coast Guard history" claim for Tampa is therefore probably wrong. Verify before even mentioning it.
- **Missing figures.** I did not confirm Cyclops's exact toll (often given as 306) or how many of Ticonderoga's dead were Navy crew versus Army passengers.
- **Who repeats which claim on YouTube.** The video titles show only "America's Deadliest Coast Guard Disaster" (video 3) and "All 131 Aboard" (video 5). The videos' contents weren't watched.

---

## 3. Story angles: honesty and hook strength

### Takeaway
The strongest honest spine is "**lost with all hands in 1918, found by British volunteer divers in 2026**". Open with the 1924 brass plate as a cold open: the only piece of the ship anyone held for a century. Add two well-sourced amplifiers:
- **18 convoys / 350 ships** escorted
- **46 days before the Armistice**

Superlatives should be framed as Coast Guard, not US Navy, firsts.

### Cited Findings
**Angle-by-angle assessment**

1. **"Lost, then found 107 years later."** Honesty: high, if the number is 107 or the title uses the two years. Hook: strongest. It's the proven "vanished in YEAR, found N years later" shape (the U-869 example in the earlier report). Supporting facts:
   - Three-year search starting in 2023.
   - Several candidate wrecks turned out to be fishing vessels.
   - Found on the **tenth** trip.
   - Sources: [WFA](https://www.westernfrontassociation.com/news/2026/july/discovery-of-uscgc-tampa/); [Advanced Diver Magazine](https://www.advanceddivermagazine.com/tampa.html); [Maritime Executive](https://maritime-executive.com/article/volunteer-dive-team-finds-wreck-of-world-war-i-cutter-uscgc-tampa)
2. **"The Coast Guard's worst day of WWI."** Honesty: high. 26 September 1918 holds the largest single loss of Coast Guard personnel in the war, and the 111 dead equal the WWI killed-in-action total on the USCG fact sheet. — [USCG WWI fact sheet](https://media.defense.gov/2017/Aug/09/2001790506/-1/-1/0/WWI%20INFO%20-%20FINAL%20AUG%208.PDF). Hook: medium-strong for US and military audiences, weaker for general viewers.
3. **"Six weeks before the Armistice."** From 26 September to 11 November 1918 is **46 days** (my date arithmetic), so "46 days before the war ended" is exact. Honesty: high. Hook: strong emotional framing, and it ties in with Armistice and Veterans Day.
4. **"The cutter that escorted 18 convoys without loss."** Honesty: **fails as worded.** Two ships in those convoys were lost to enemy action. — [Admiralty commendation as quoted](https://laststandonzombieisland.com/2026/04/28/uscgc-tampa-found/). The honest version is "18 convoys, 350 ships, only two lost".
5. **"The British divers who found an American war grave."** Honesty: medium. War-grave designation was still pending as of July 2026, and the identity was still being confirmed beyond doubt. — [WFA](https://www.westernfrontassociation.com/news/2026/july/discovery-of-uscgc-tampa/). Use "the British volunteer divers who found a lost American cutter" unless the designation has since happened. Hook: strong, especially for UK viewers.
6. **"A brass plate washed ashore in 1924."** Honesty: high, with two or more sources plus the NHHC photo. Hook: strong mystery cold open, and it gives a real object on screen. Check the rights on NH 41869. — [NHHC DANFS](https://www.history.navy.mil/content/history/nhhc/research/histories/ship-histories/danfs/t/tampa-i.html); [People's Collection Wales](https://www.peoplescollection.wales/items/548184)
7. **"The Black Coast Guardsmen of Tampa."** National Geographic covered a project to find the Black sailors who died aboard. — [National Geographic](https://www.nationalgeographic.com/history/article/tampa-wwi-shipwreck-black-coast-guards). Honesty: high if sourced. But it moves toward individual stories of the dead, which our "no detail about the dead" rule restricts. A one-line mention at most, attributed to that research.
8. **"The ship named for a city festival."** WFLA links the name to Gasparilla. The ship was originally named Miami and renamed Tampa. — [WFLA](https://www.wfla.com/news/hillsborough-county/wwi-coast-guard-ship-tampa-named-for-gasparilla-ties-found-wrecked-off-uk-coast/); [Wikipedia via search extract](https://en.wikipedia.org/wiki/USCGC_Tampa_(1912)). Good as a short colour beat; I haven't verified the Gasparilla link beyond one outlet.

**Suggested structure for a 22–35 minute film** (dual timeline, about 28 minutes)
- **0:00–1:30, cold open.** Rest Bay, Wales, April 1924: a brass plate marked "718" turns up on the beach. "For a century, this was all anyone had." Then the 2026 dive.
- **1:30–6:00.** The Revenue Cutter Miami becomes Tampa. In 1915 the Coast Guard was formed. In April 1917 the US entered the war and the Coast Guard came under Navy control ("Plan One, Acknowledge"). — [USCG "Plan One, Acknowledge"](https://www.history.uscg.mil/Research/THE-LONG-BLUE-LINE/Article/2939273/the-long-blue-line-plan-one-acknowledge-and-the-coast-guards-military-baptism-o/)
- **6:00–12:00.** Gibraltar convoys: 18 convoys, 350 ships, two lost. Explain the U-boat threat and the Admiralty commendation.
- **12:00–16:00.** 26 September 1918: convoy HG 107, Tampa sails on alone, UB-91, one torpedo, under three minutes, no survivors. Present all timing as from German and Coast Guard records. State the toll once: 131 (111 Coast Guard, 4 US Navy, 16 British).
- **16:00–19:00.** Aftermath:
  - 46 days to the Armistice.
  - The Lamphey memorial stone (shown, not described).
  - The 1924 plate.
  - The 1999 Purple Heart recognition. — [USCG Long Blue Line](https://www.history.uscg.mil/Research/THE-LONG-BLUE-LINE/Article/2925474/the-long-blue-line-the-tampaa-legacy-of-courage/)
- **19:00–26:00.** The hunt:
  - 2023 contact with the historian's office.
  - False leads (fishing vessels).
  - The tenth trip.
  - Depth of 300+ ft and what technical diving at 100 m involves.
  - The identification evidence and what is still unconfirmed.
- **26:00–28:00.** War-grave status, how to honour a site like this, and a closing image.

Two alternatives:
- **(a) Straight chronology**, if dive stills can't be licensed. The hunt section then shrinks to about 3 minutes.
- **(b) "Three questions"**: why was she alone, what happened in three minutes, and why did it take 107 years? This works as chapter markers.

### Inferences
- Without licensed Gasperados footage, the hunt section must rely on maps, bathymetry graphics, depth-scale graphics and quoted statements. Keep it shorter than the 1917–18 sections, or the film will feel padded.
- "Lost/found" plus "18 convoys" gives a reason to care about the ship before she sinks. Losses in the niche usually come from a long front half with no stakes, so foreshadow the sinking in the first 30 seconds.

### Gaps
- **Unverified (memory only):** the 1915 Coast Guard founding date (Act of 28 January 1915) and the renaming from Miami to Tampa (1916). Check both against USCG sources.
- **Unconfirmed:** whether Gasperados will licence stills or footage.

---

## 4. Title options (8–12) and thumbnail text

### Takeaway
Lead with the 1918/2026 pair or the "107 years" gap, and put the superlatives on the Coast Guard, not on "America". Every title below avoids "deadliest US naval loss", "108 years", "without loss", and any claim that the name was seen on the wreck.

### Cited Findings (the facts each title depends on)
| # | Title | Facts it depends on (sources in section 2) |
|---|---|---|
| 1 | **A Coast Guard Cutter Vanished With All 131 Aboard in 1918. Divers Found It in 2026.** | 131 lost, all hands; 1918; found 2026 by divers (USCG, NHHC, CBS, WFA) |
| 2 | **Lost With All Hands in 1918, Found 107 Years Later: The Cutter Tampa** | 26 Sep 1918 to Apr 2026 = 107 yrs 7 mo (date arithmetic); all hands |
| 3 | **The Coast Guard's Worst Day of World War I** | Largest single Coast Guard loss of the war (USCG); single date |
| 4 | **46 Days Before the Armistice: The Last Voyage of USCGC Tampa** | 26 Sep → 11 Nov 1918 = 46 days (arithmetic); sinking date (USCG, NHHC) |
| 5 | **18 Convoys, 350 Ships, One Torpedo: The Loss of the Cutter Tampa** | Admiralty commendation numbers (quoted by three sources); a single torpedo (Wikipedia, war diary, plus Coast Guard accounts) |
| 6 | **Under Three Minutes: How a WWI Coast Guard Cutter Disappeared** | "Under three minutes" (USCG, Task & Purpose, Nat Geo) |
| 7 | **A Brass Plate Washed Ashore in 1924. The Ship Was Found in 2026.** | Rest Bay plate, 14 Apr 1924 (NHHC NH 41869, People's Collection Wales, blog); 2026 find |
| 8 | **Why Did It Take 107 Years to Find the Cutter Tampa?** | Elapsed time; search history (2023 start, tenth trip, false leads) |
| 9 | **British Volunteer Divers Found a Lost American Warship. It Took Three Years.** | Gasperados volunteers, British; 2023–2026 search (CBS, Maritime Executive, WFA) |
| 10 | **One Torpedo, No Survivors: The WWI Loss of USCGC Tampa (1918)** | Single torpedo; all lost |
| 11 | **The Coast Guard Cutter That Vanished in the Bristol Channel and Turned Up 50 Miles Off Cornwall** | 1918 "Bristol Channel" description; wreck about 50 mi off Newquay. Check that "turned up" isn't misleading. These may be the same general sea area, so this title is weaker and riskier. |

**Thumbnail text (2–4 words)**
- **"LOST 1918 · FOUND 2026"** (depends on: sinking date; find year)
- **"ALL 131 LOST"** (depends on: 131, all hands; respectful, no imagery of the dead)
- **"107 YEARS MISSING"** (depends on: elapsed time; pair it with title 2 or 8)

Alternative: "3 MINUTES". Avoid "DEADLIEST" in thumbnails.

### Inferences
- **Best pairing for click-through without overclaiming:** title 1 or 2 with the "LOST 1918 · FOUND 2026" thumbnail.
- Title 3 or 4 suits a re-title test, or the Veterans Day / Armistice re-promotion.
- Put "USCGC Tampa", "1918" and "WWI" in the first line of the description to beat the name clutter from the modern cutter.

### Gaps
- No autocomplete data, so I can't say whether viewers type "USCGC Tampa" or "Coast Guard cutter Tampa" more often. Check by hand.

---

## 5. Calendar hooks and January 2027

### Takeaway
A January 2027 release has no fixed Tampa anniversary. The honest framing is "the first long documentary since the 2026 discovery". There are two possible January tie-ins, both to verify:
- the Coast Guard's founding anniversary (28 January, from memory)
- Tampa's Gasparilla season (late January)

The big re-promotion dates later in 2027 are:
- 6 April: 110 years since the US entered WWI
- 4 August: Coast Guard birthday
- 26 September: 109th anniversary of the sinking
- 11 November: Armistice and Veterans Day

### Cited Findings
- **Fixed dates and weekdays (my calendar check):**
  - 4 Aug 2027 is a Wednesday.
  - 26 Sep 2027 is a Sunday.
  - 11 Nov 2027 is a Thursday.
- **6 April 2027** is 110 years since the US declared war and the Coast Guard came under Navy control. — [USCG "Plan One, Acknowledge"](https://www.history.uscg.mil/Research/THE-LONG-BLUE-LINE/Article/2939273/the-long-blue-line-plan-one-acknowledge-and-the-coast-guards-military-baptism-o/); [military.com video description](https://www.military.com/video/forces/coast-guard/plan-one-acknowledge-and-the-coast-guards-military-baptism-of-fire/5389480309001)
- **No 26 September 2026 anniversary ceremony was found in search results**, and no January 2027 Tampa event, book or TV documentary was found.
- The Coast Guard said it is planning to catalogue the debris, run a further underwater research and exploration effort, and designate the site a war grave. A future expedition could produce new photos (the fire extinguisher) at any time in 2027. — [Task & Purpose](https://taskandpurpose.com/history/wwi-shipwreck-coast-guard-tampa/); [WFA](https://www.westernfrontassociation.com/news/2026/july/discovery-of-uscgc-tampa/)
- **Earlier commemoration:** the Coast Guard's "Remember the Tampa" document (2019) and the 1999 Purple Heart ceremony at the Coast Guard Memorial in Arlington. — [REMEMBER THE TAMPA (PDF)](https://media.defense.gov/2020/Aug/11/2002474913/0/0/0/REMEMBER_THE_TAMPA_080919.PDF); [USCG Long Blue Line](https://www.history.uscg.mil/Research/THE-LONG-BLUE-LINE/Article/2925474/the-long-blue-line-the-tampaa-legacy-of-courage/)

### Inferences
- **Publish in January as planned.** Pin a comment and add a description line inviting updates; re-promote on 6 Apr, 4 Aug, 26 Sep and 11 Nov 2027.
- If a war-grave designation or a new expedition is announced, that is a natural moment for a Short or community post linking the film.
- A short Shorts cut of the "brass plate" story could be timed to 14 April 2027 (103 years since it washed ashore). That's a minor hook.

### Gaps
- Not verified: the Coast Guard founding date (28 Jan 1915), the Gasparilla 2027 date, and any Coast Guard or Tampa Bay History Center events planned for January 2027. All need checking by hand.

---

## 6. Competing projects a viewer may have seen (2026)

### Takeaway
Long-form 2026 competition is mainly print and podcast:
- USNI *Naval History* (August 2026)
- National Geographic
- Western Front Association
- Advanced Diver Magazine
- Shipwrecks and Sea Dogs podcast and video
- The History Guy's 2021 video

No book or TV documentary about Tampa was found.

### Cited Findings
- **USNI *Naval History*, August 2026:** "Wreckage of the Coast Guard Cutter Tampa Discovered off Cornwall, United Kingdom". — [USNI](https://www.usni.org/magazines/naval-history/2026/august/wreckage-coast-guard-cutter-tampa-discovered-cornwall-united)
- **National Geographic:** "Searching for the Black Sailors Who Perished in the Deadliest U.S. Naval Loss of WWI". — [National Geographic](https://www.nationalgeographic.com/history/article/tampa-wwi-shipwreck-black-coast-guards)
- **Western Front Association, July 2026:** news item that embeds BBC regional and *Spotlight* video. — [WFA](https://www.westernfrontassociation.com/news/2026/july/discovery-of-uscgc-tampa/)
- **Diving magazines:**
  - Advanced Diver Magazine, "Discovery of the USCGC Tampa – 131 Souls and a Silent Sea". — [Advanced Diver Magazine](https://www.advanceddivermagazine.com/tampa.html)
  - SCUBA magazine (UK) feature on the 90-metre mission. — [SCUBA magazine](http://www.scubamagazine.co.uk/news)
  - X-Ray Mag. — [X-Ray Mag](https://xray-mag.com/content/wreck-uscg-cutter-tampa-found-after-108)
- **Shipwrecks and Sea Dogs podcast and video** with the USCG historian and a Gasperados diver, promoted by the Foundation for Coast Guard History. — [FCGH](https://fcgh.org/shipwrecks-and-sea-dogs-podcast-premiers-episode-on-the-sinking-and-discovery-of-the-uscgc-tampa/)
- **The History Guy:** 2021 video plus a podcast episode pairing Tampa with Icarus. — [TheTVDB](https://thetvdb.com/series/the-history-guy-history-deserves-to-be-remembered/episodes/8742708)
- **Blogs:** The Captain's Table, "USCGC Tampa: The Cutter That Never Came Home". — [Captain's Table](http://captainstableblog.com/uscgc-tampa/)

### Inferences
- Viewers coming from the USNI, Nat Geo or podcast coverage will know the basic facts. Our value-add should be the visual archive (NHHC and USCG photos, the plate, maps), the convoy context, and the careful myth-checking (Cyclops, Ticonderoga, "107 vs 108").
- Credit the Gasperados and the Coast Guard historian's work generously in narration and description; it's both honest and good for goodwill.

### Gaps
- No confirmed 2026 book or TV documentary. A UK TV or streaming documentary in development can't be ruled out from search alone.
- I could not check whether the Gasperados or Deep Wreck Diver plan their own long-form Tampa film. If they do, it would become the main competitor and the obvious licensing partner.
