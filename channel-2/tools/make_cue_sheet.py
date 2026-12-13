"""Cue sheet: when each graphic comes up in the recorded voiceover.

usage: python3 make_cue_sheet.py SCRIPT_MD TIMING_JSON MADE_DIR OUT_MD
TIMING_JSON is the speech-recogniser output for the voiceover: a list of
{start, end, text} segments. Each picture note in the script is matched to the
first words of the narration that follows it, and gets that time.
"""
import difflib
import json
import os
import re
import sys

# picture-note keyword -> graphics in images/made/ (first match wins)
MAP = [
    ("Card: REST BAY", ["overlays/o01_rest-bay-1924.png", "maps/m02_rest-bay-porthcawl.png (alternative)"]),
    ("the only known recovered", ["check-before-use/x01_quote-vice-consul.png"]),
    ("coast of north Cornwall", ["maps/m01_north-cornwall_chart.png"]),
    ("brand sting", ["motion/v01_sting_3s.mp4", "cards/c01_placard.png"]),
    ("NH 1226", ["overlays/o02_sister-cutter-manning.png (only if the Manning photo is used)"]),
    ("ship profile", ["check-before-use/x02_ship-profile_compare-with-NH-1226.png", "overlays/o00_illustration.png"]),
    ("North Atlantic shipping lanes", ["maps/m08_north-atlantic_ice-region.png"]),
    ("Halifax, then a line south", ["maps/m09_halifax-to-key-west.png"]),
    ("REVENUE CUTTER SERVICE + LIFE-SAVING", ["cards/c02_1915-coast-guard.png"]),
    ("MIAMI BECOMES TAMPA", ["cards/c02_1916-renamed.png"]),
    ("Satterlee", ["overlays/o02_satterlee_lower-third.png (over his photo)", "cards/c02_satterlee.png (if no photo)"]),
    ("PLAN ONE, ACKNOWLEDGE", ["motion/v03_plan-one_typed.mp4", "cards/c03_plan-one.png (still)"]),
    ("SAME SHIP", ["cards/c03_same-ship.png"]),
    ("NH 106706", ["maps/m10_gibraltar-to-britain_base.png (after the photo)"]),
    ("NH 94985", []),
    ("run from Gibraltar to Britain", ["maps/m11_gibraltar-to-britain_route.png"]),
    ("merchant-ship symbols", ["motion/v03_convoy-escort_8s.mp4", "cards/c03_convoy-illustration.png (still)"]),
    ("crew photo", []),
    ("NIBLACK", ["cards/c03_niblack.png"]),
    ("convoy HG 107's route", ["maps/m12_convoy-hg107.png"]),
    ("escort symbol peels away", ["maps/m14_celtic-sea_convoy.png", "maps/m15_tampa-detached_dusk.png"]),
    ("UB-88 photos", ["overlays/o04_ub88-like-ub91.png", "maps/m20_north-sea_hamburg.png"]),
    ("U-BOAT WAR DIARY", ["cards/c04_war-diary-1930.png"]),
    ("Chart close-up", ["maps/m16_closeup_track.png", "maps/m17_closeup_2015-torpedo.png"]),
    ("track stops", ["maps/m18_closeup_track-stops.png", "cards/c04_131.png"]),
    ("THE RECORDS DISAGREE", ["check-before-use/x04_records-disagree.png"]),
    ("empty harbour mark", ["maps/m03_milford-haven_empty-harbour.png"]),
    ("front pages", []),
    ("DEEP REGRET", ["check-before-use/x05_quote-admiralty.png"]),
    ("Three numbers build", ["maps/m13_convoy-record_a.png", "maps/m13_convoy-record_b.png", "maps/m13_convoy-record_c.png"]),
    ("calendar card", ["cards/c05_46-days.png"]),
    ("SETTING THE RECORD STRAIGHT", ["check-before-use/x05_record-straight_1.png", "…_2.png", "…_3.png"]),
    ("NH 42415", ["cards/c05_ticonderoga.png"]),
    ("USS SERPENS", ["cards/c05_serpens.png", "cards/c05_tampa-ww1.png"]),
    ("SUBSCRIBE", ["overlays/o05_subscribe_lower-third.png"]),
    ("patrol area", ["maps/m19_ub91-four-ships_1.png", "…_2.png", "…_3.png", "…_4.png"]),
    ("surrendered U-boats", ["overlays/o06_surrendered-uboats.png", "maps/m20_north-sea_harwich.png"]),
    ("Bristol Channel with port names", ["maps/m04_bristol-channel_ports.png"]),
    ("BRITON FERRY", ["cards/c06_briton-ferry.png", "cards/c06_chepstow.png", "maps/m05_briton-ferry_chepstow.png"]),
    ("grave at Lamphey", ["maps/m06_lamphey.png (before or after the photo)"]),
    ("Arlington National Cemetery: NHHC", []),
    ("WMEC-902", ["check-before-use/x07_wmec-902_confirm-dates.png"]),
    ("Back to the brass plate", []),
    ("Recap card", ["cards/c07_recap_0.png", "…_1.png", "…_2.png", "…_3.png"]),
    ("their team photo", ["cards/c08_gasperados.png"]),
    ("2023 · THE TEAM", ["cards/c08_2023.png"]),
    ("Archive document textures", ["overlays/o08_illustrative-record.png"]),
    ("starting point near the convoy route", ["maps/m21_search_a_heading.png"]),
    ("dozens of small wreck symbols", ["maps/m21_search_b_charted-wrecks.png", "maps/m21_search_c_ten-targets.png"]),
    ("Depth graphic", ["cards/c08_depth-300ft.png"]),
    ("crossed out one by one", ["maps/m21_search_d_nine-misses.png", "maps/m21_search_e_target-ten.png"]),
    ("underwater images", ["cards/c08_depth-300ft.png (if no licensed footage)"]),
    ("Evidence cards", ["overlays/o09_evidence_1.png … o09_evidence_7.png, one per item as it is named"]),
    ("WEIGHT OF EVIDENCE", ["cards/c09_quote-mortimer.png"]),
    ("THE TEAM POSTS THE FIND", ["check-before-use/x09_news-timeline.png"]),
    ("29 APRIL 2026", ["cards/c09_29-april.png", "cards/c09_quote-coast-guard.png"]),
    ("LIKE THE FILM", ["overlays/o09_like_lower-third.png"]),
    ("legislation.gov.uk page", ["cards/c10_uk-order.png"]),
    ("The chart from the opening", ["motion/v10_finale_route-to-x.mp4"]),
    ("IN MEMORY OF", ["cards/c10_memorial.png", "maps/m07_finale_d_memorial.png (alternative)"]),
    ("End screen", []),
]

NUMWORDS = {}


def norm(s):
    s = s.lower().replace("’", "'")
    s = re.sub(r"[^a-z0-9' ]+", " ", s)
    return s.split()


def mmss(t):
    return f"{int(t // 60)}:{int(t % 60):02d}"


def main(script, timing, made, out):
    segs = json.load(open(timing))
    words, times = [], []
    for sg in segs:
        ws = norm(sg["text"])
        for i, w in enumerate(ws):
            words.append(w)
            times.append(sg["start"] + (sg["end"] - sg["start"]) * i / max(1, len(ws)))

    lines = open(script, encoding="utf-8").read().split("\n")
    start = next(i for i, l in enumerate(lines) if l.startswith("## 01 ·"))
    stop = next(i for i, l in enumerate(lines) if l.startswith("## Description"))
    cues, section = [], None
    cursor = 0
    for i in range(start, stop):
        l = lines[i]
        if l.startswith("## "):
            section = l[3:].strip()
            n = section.split(" ")[0]
            cues.append(["section", section, i, [f"cards/c00_section-{n}_*.png"]])
        elif l.startswith("> VISUAL:"):
            files = None
            for k, f in MAP:
                if k in l:
                    files = f
                    break
            cues.append(["visual", l[len("> VISUAL:"):].strip(), i, files if files is not None else ["(no match)"]])

    def next_narration(i):
        for j in range(i + 1, stop):
            t = lines[j].strip()
            if t and not t.startswith(">") and not t.startswith("##") and t != "[PAUSE]" and t != "---":
                return t
        return ""

    out_rows = []
    for kind, text, i, files in cues:
        target = norm(re.sub(r"\s*[⚠✓](\s*\[[^\]]*\])?", "", next_narration(i)))[:9]
        best, best_j = 0, None
        for j in range(cursor, min(len(words), cursor + 900)):
            r = difflib.SequenceMatcher(None, target, words[j:j + len(target)]).ratio()
            if r > best:
                best, best_j = r, j
        if best_j is not None and best > 0.5:
            cursor = best_j
            t = times[best_j]
        else:
            t = None
        out_rows.append((t, kind, text, files, best))

    with open(out, "w", encoding="utf-8") as f:
        f.write("# Video 01 · graphics cue sheet\n\n")
        f.write(f"Times come from the recorded voiceover (`{os.path.basename(timing)}`), matched by a speech "
                "recogniser to the first words after each picture note. They are accurate to a second or two. "
                "\"Into the section\" is counted from the section's first line, so it stays right when sections "
                "are re-recorded or moved, or when you add holds in the edit.\n\n")
        f.write("Files are in `video-01/images/made/`. Anything in `check-before-use/` depends on a line still "
                "marked ⚠ in the script: don't use it until that line is confirmed.\n\n")
        f.write("| Time in the recording | Into the section | Script note | Graphic |\n|---|---|---|---|\n")
        sec_t = None
        for t, kind, text, files, score in out_rows:
            ts = mmss(t) if t is not None else "not recorded"
            if kind == "section":
                sec_t = t
                f.write(f"| **{ts}** | **+0:00** | **{text}** (section card) | {', '.join(files)} |\n")
                continue
            rel = "+" + mmss(t - sec_t) if (t is not None and sec_t is not None) else "?"
            if False:
                pass
            else:
                note = text.replace("|", "/")
                if len(note) > 140:
                    note = note[:137] + "…"
                fl = "<br>".join(files) if files else "archive picture only (see images/README.md)"
                f.write(f"| {ts} | {rel} | {note} | {fl} |\n")
    print("wrote", out, len(out_rows), "cues;", sum(1 for r in out_rows if r[0] is None), "unmatched")


if __name__ == "__main__":
    main(*sys.argv[1:5])
