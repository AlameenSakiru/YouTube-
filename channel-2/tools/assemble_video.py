"""Assemble Last Sounding video 01 from the voiceover, the script and the graphics.

usage:
  python3 assemble_video.py VOICE_WAV TIMING_JSON WORK_DIR OUT_MP4 [--draft] [--video=video-02]

--video   which film to build (default video-01). For any other film the shot
          table, stand-ins and end-screen text come from tools/shots_vNN.py.

VOICE_WAV    the finished voiceover (section 06 already spliced in)
TIMING_JSON  transcribe_voice.py output for VOICE_WAV
WORK_DIR     scratch folder for shots and audio (can be large)
OUT_MP4      the film, 1920x1080, 30 fps, H.264 + AAC, loudness -14 LUFS

What it does
1. Finds, in the voiceover, the start of every script paragraph and sentence.
2. Adds silence: 3 s before each section (for its card), 1 s at each [PAUSE]
   (4 s at the last one, for the memorial card), and a tail for the end screen.
3. Turns each "> VISUAL:" note into a shot that runs until the next note,
   from the SHOTS table below. Stills get a slow push-in; steps dissolve.
4. Archive pictures come from video-01/images/archive/<file>. Any not there yet
   are drawn as a labelled placeholder, so re-running after downloading them
   by hand gives the finished film.
5. Writes captions (.srt) and a shot list (.md) next to OUT_MP4.
"""
import difflib
import glob
import hashlib
import importlib
import json
import math

import numpy as np
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

from PIL import Image, ImageDraw, ImageFilter, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ls_style import (W, H, INK, OX, MUTED, PANEL, SERIF, ITALIC, COND, COND_M, font, paper, frame, draw_text,
                      text_width, wrap, sounding_x, save)

VID = os.path.join(HERE, "..", "video-01")
MADE = os.path.join(VID, "images", "made")
ARCH = os.path.join(VID, "images", "archive")
FPS = 30
OW, OH = 1920, 1080
SECTION_GAP = 3.0
PAUSE_GAP = 1.0
LAST_PAUSE_GAP = 4.0
OPEN_CARD = True  # a chapter card (and 3 s of silence) before the first line
END_SCREEN_MIN = 20.0
XF = 0.5  # dissolve between steps inside a shot
VIDEO = "video-01"
MAX_SCALE = None  # cap on how far an archive photo is enlarged (None: fill the frame)
END_TITLE = "LOST SHIPS, TOLD FROM THE RECORDS"
END_LINE = "IN THE COMMENTS: DID SOMEONE IN YOUR FAMILY SERVE AT SEA IN THE FIRST WORLD WAR?"
END_BOX = "NEXT FILM"


# ---------------------------------------------------------------- shots
def S(p, ov=None):
    return ("still", p, ov)


def M(p):
    return ("motion", p, None)


def A(f, desc, ov=None):
    return ("archive", (f, desc), ov)


SHOTS = [
    ("brass boat plate. Card: REST BAY", [A("nh41869.jpg", "Tampa's boat plate, Rest Bay, Porthcawl, 14 April 1924 (NH 41869)",
                                            "overlays/o01_rest-bay-1924.png")]),
    ("the only known recovered", [A("nh41869.jpg", "Tampa's boat plate (NH 41869)"),
                                  S("check-before-use/x01_quote-vice-consul.png")]),
    ("coast of north Cornwall", [S("maps/m01_north-cornwall_chart.png")]),
    ("brand sting", [M("motion/v01_sting_3s.mp4"), S("cards/c01_placard.png")]),
    ("NH 1226", [A("nh1226.jpg", "Tampa in harbour before the war (NH 1226)"),
                 A("uscg-2003059334.jpg", "USCGC Tampa (ex-Miami), Coast Guard photo 2003059334"),
                 A("nh46627.jpg", "Sister cutter Manning, about 1898-99 (NH 46627)", "overlays/o02_sister-cutter-manning.png")]),
    ("ship profile", [S("check-before-use/x02_ship-profile_compare-with-NH-1226.png")]),
    ("North Atlantic shipping lanes", [S("maps/m08_north-atlantic_ice-region.png")]),
    ("Halifax, then a line south", [S("maps/m09_halifax-to-key-west.png")]),
    ("REVENUE CUTTER SERVICE + LIFE-SAVING", [S("cards/c02_1915-coast-guard.png")]),
    ("MIAMI BECOMES TAMPA", [S("cards/c02_1916-renamed.png")]),
    ("Satterlee", [A("uscg-satterlee.jpg", "Captain Charles Satterlee, Coast Guard photo"), S("cards/c02_satterlee.png")]),
    ("PLAN ONE, ACKNOWLEDGE", [M("motion/v03_plan-one_typed.mp4"),
                               A("ca-1917-04-06-front-page.jpg", "A front page announcing the declaration of war, April 1917 (Chronicling America)")]),
    ("SAME SHIP", [S("cards/c03_same-ship.png")]),
    ("NH 106706", [A("nh106706.jpg", "Tampa moored at Gibraltar, 1917–18 (NH 106706)"),
                   S("maps/m10_gibraltar-to-britain_base.png")]),
    ("NH 94985", [A("nh94985.jpg", "Allied convoy in the Strait of Gibraltar, 1918 (NH 94985)")]),
    ("run from Gibraltar to Britain", [S("maps/m11_gibraltar-to-britain_route.png")]),
    ("merchant-ship symbols", [M("motion/v03_convoy-escort_8s.mp4")]),
    ("crew photo", [A("uscg-2001789209.jpg", "Tampa's crew, Coast Guard photo 2001789209")]),
    ("NIBLACK", [S("cards/c03_niblack.png")]),
    ("convoy HG 107's route", [S("maps/m12_convoy-hg107.png")]),
    ("escort symbol peels away", [S("maps/m14_celtic-sea_convoy.png"), S("maps/m15_tampa-detached_dusk.png")]),
    ("UB-88 photos", [A("nh42484.jpg", "UB-88, a UB III-class boat, 1919 (NH 42484)", "overlays/o04_ub88-like-ub91.png"),
                      S("maps/m20_north-sea_hamburg.png")]),
    ("U-BOAT WAR DIARY", [S("cards/c04_war-diary-1930.png")]),
    ("Chart close-up", [S("maps/m16_closeup_track.png"), S("maps/m17_closeup_2015-torpedo.png")]),
    ("track stops", [S("maps/m18_closeup_track-stops.png"), S("cards/c04_131.png")]),
    ("THE RECORDS DISAGREE", [S("check-before-use/x04_records-disagree.png")]),
    ("empty harbour mark", [S("maps/m03_milford-haven_empty-harbour.png")]),
    ("front pages", [A("ca-epl-1918-10-03.jpg", "Evening Public Ledger, 3 October 1918, front page (Chronicling America)"),
                     A("ca-ocala-1918-10-03.jpg", "Ocala Evening Star, 3 October 1918 (Chronicling America)"),
                     A("houston-post-1918-10-04.jpg", "Houston Post, 4 October 1918 (Portal to Texas History)")]),
    ("DEEP REGRET", [S("check-before-use/x05_quote-admiralty.png")]),
    ("Three numbers build", [S("maps/m13_convoy-record_a.png"), S("maps/m13_convoy-record_b.png"),
                             S("maps/m13_convoy-record_c.png")]),
    ("calendar card", [S("cards/c05_46-days.png")]),
    ("SETTING THE RECORD STRAIGHT", [S("check-before-use/x05_record-straight_1.png")]),
    ("NH 42415", [A("nh42415.jpg", "USS Ticonderoga (NH 42415)"), S("cards/c05_ticonderoga.png")]),
    ("USS SERPENS", [S("cards/c05_serpens.png"), S("cards/c05_tampa-ww1.png"),
                     S("check-before-use/x05_record-straight_3.png")]),
    ("SUBSCRIBE", [S("maps/m01_north-cornwall_chart.png", "overlays/o05_subscribe_lower-third.png")]),
    ("patrol area", [S("maps/m19_ub91-four-ships_1.png"), S("maps/m19_ub91-four-ships_2.png"),
                     S("maps/m19_ub91-four-ships_3.png"), S("maps/m19_ub91-four-ships_4.png")]),
    ("surrendered U-boats", [A("nh41767.jpg", "U-152 on her way to be surrendered at Harwich, 28 November 1918 (NH 41767)",
                               "overlays/o06_surrendered-uboats.png"), S("maps/m20_north-sea_harwich.png")]),
    ("Bristol Channel with port names", [S("maps/m04_bristol-channel_ports.png")]),
    ("BRITON FERRY", [S("cards/c06_briton-ferry.png"), S("maps/m05_briton-ferry_chepstow.png"),
                      S("cards/c06_chepstow.png")]),
    ("grave at Lamphey", [S("maps/m06_lamphey.png"),
                          A("uscg-2001759309.jpg", "The unknown shipmate's grave at Lamphey, Coast Guard photo 2001759309")]),
    ("Arlington National Cemetery: NHHC", [A("nh90278.jpg", "The Tampa and Seneca memorial plaque (NH 90278)"),
                                           A("arlington-cg-memorial.jpg", "Coast Guard Memorial, Arlington, Section 4")]),
    ("WMEC-902", [A("wmec-902.jpg", "Today's cutter Tampa (WMEC-902), federal photo",
                    "check-before-use/x07_wmec-902_confirm-dates.png")]),
    ("Back to the brass plate", [A("nh41869.jpg", "Tampa's boat plate (NH 41869)")]),
    ("Recap card", [S("cards/c07_recap_0.png"), S("cards/c07_recap_1.png"), S("cards/c07_recap_2.png"),
                    S("cards/c07_recap_3.png")]),
    ("their team photo", [S("cards/c08_gasperados.png")]),
    ("2023 · THE TEAM", [S("cards/c08_2023.png")]),
    ("Archive document textures", [S("cards/c08_thiesen.png")]),
    ("starting point near the convoy route", [S("maps/m21_search_a_heading.png")]),
    ("dozens of small wreck symbols", [S("maps/m21_search_b_charted-wrecks.png"),
                                       S("maps/m21_search_c_ten-targets.png")]),
    ("Depth graphic", [S("cards/c08_depth-300ft.png")]),
    ("crossed out one by one", [S("maps/m21_search_d_nine-misses.png"), S("maps/m21_search_e_target-ten.png")]),
    ("underwater images", [S("cards/c08_depth-300ft.png")]),
    ("Evidence cards", [A("nh1226.jpg", "Tampa, for comparison (NH 1226)", f"overlays/o09_evidence_{i}.png")
                        for i in range(1, 8)]),
    ("WEIGHT OF EVIDENCE", [S("cards/c09_quote-mortimer.png")]),
    ("THE TEAM POSTS THE FIND", [S("check-before-use/x09_news-timeline.png")]),
    ("29 APRIL 2026", [S("cards/c09_29-april.png"), S("cards/c09_quote-coast-guard.png")]),
    ("LIKE THE FILM", [S("cards/c09_quote-coast-guard.png", "overlays/o09_like_lower-third.png")]),
    ("legislation.gov.uk page", [S("cards/c10_uk-order.png")]),
    ("The chart from the opening", [M("motion/v10_finale_route-to-x.mp4")]),
    ("IN MEMORY OF", [S("cards/c10_memorial.png")]),
    ("End screen", [("endscreen", None, None)]),
]


# ---------------------------------------------------------------- frames (3840x2160 stills)

def archive_frame(f, desc):
    """A real archive picture mounted on chart paper, or a labelled placeholder."""
    img = paper()
    d = ImageDraw.Draw(img)
    path = os.path.join(ARCH, f)
    if os.path.exists(path):
        ph = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
        box_w, box_h = W - 420, H - 360
        s = min(box_w / ph.width, box_h / ph.height)
        if MAX_SCALE:
            s = min(s, MAX_SCALE)
        ph = ph.resize((int(ph.width * s), int(ph.height * s)), Image.LANCZOS)
        x, y = (W - ph.width) // 2, (H - ph.height) // 2
        shadow = Image.new("L", (ph.width + 80, ph.height + 80), 0)
        ImageDraw.Draw(shadow).rectangle([40, 40, ph.width + 40, ph.height + 40], fill=90)
        shadow = shadow.filter(ImageFilter.GaussianBlur(24))
        img.paste((40, 36, 30), (x - 30, y - 20), shadow)
        img.paste(ph, (x, y))
        d.rectangle([x - 2, y - 2, x + ph.width + 2, y + ph.height + 2], outline=INK, width=4)
        return img, True
    frame(img)
    x0, y0, x1, y1 = 420, 330, W - 420, H - 330
    for k in range(x0, x1, 60):
        d.line([(k, y0), (min(k + 30, x1), y0)], fill=MUTED, width=5)
        d.line([(k, y1), (min(k + 30, x1), y1)], fill=MUTED, width=5)
    for k in range(y0, y1, 60):
        d.line([(x0, k), (x0, min(k + 30, y1))], fill=MUTED, width=5)
        d.line([(x1, k), (x1, min(k + 30, y1))], fill=MUTED, width=5)
    cx = 640
    draw_text(d, cx, y0 + 260, "ARCHIVE PICTURE TO ADD", font(COND, 76), OX, tracking=16)
    for i, ln in enumerate(wrap(desc, font(SERIF, 110), 2300)[:3]):
        draw_text(d, cx, y0 + 470 + i * 140, ln, font(SERIF, 110), INK)
    draw_text(d, cx, y1 - 120, f"SAVE AS images/archive/{f} · THEN RE-RUN THE ASSEMBLY", font(COND_M, 56), MUTED,
              tracking=6)
    return img, False


def end_screen():
    img = frame(paper())
    d = ImageDraw.Draw(img)
    draw_text(d, W / 2, 330, "Last Sounding", font(SERIF, 170), INK, align="c")
    draw_text(d, W / 2, 440, END_TITLE, font(COND, 64), OX, tracking=16, align="c")
    # guides where YouTube's end-screen elements go (added in YouTube Studio)
    bx0, by0, bw = 420, 640, 1700
    bh = int(bw * 9 / 16)
    d.rectangle([bx0, by0, bx0 + bw, by0 + bh], outline=INK, width=6)
    draw_text(d, bx0 + bw / 2, by0 + bh / 2 + 30, END_BOX, font(COND, 90), MUTED, tracking=20, align="c")
    cx, cy, r = 2880, by0 + bh / 2, 340
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=6)
    draw_text(d, cx, cy + 30, "SUBSCRIBE", font(COND, 90), MUTED, tracking=20, align="c")
    fl = font(COND, 62)
    while text_width(fl, END_LINE, 6) > W - 400:
        fl = font(COND, fl.size - 2)
    draw_text(d, W / 2, H - 230, END_LINE, fl, INK, tracking=6, align="c")
    return img


# Stand-ins for archive photos that aren't in images/archive/ yet. A listed photo is swapped for its
# stand-in frames (an empty list drops it from its shot). Once the photo is added, it is used instead.
STAND_INS = {
    "uscg-2003059334.jpg": [],
    "ca-1917-04-06-front-page.jpg": [],
    "nh94985.jpg": [S("cards/c03_convoy-illustration.png")],
    "uscg-2001789209.jpg": [A("uscg-miami-crew-1913.jpg", "Miami's crew, about 1913 (Coast Guard photo)", "overlays/o04_crew-1913.png"),
                            A("uscg-tampa-underway.jpg", "USCGC Tampa underway (Coast Guard photo)")],
    "nh42484.jpg": [],
    "ca-epl-1918-10-03.jpg": [S("cards/c05_headline-epl.png")],
    "ca-ocala-1918-10-03.jpg": [S("cards/c05_headline-ocala.png")],
    "houston-post-1918-10-04.jpg": [],
    "uscg-2001759309.jpg": [],
    "nh90278.jpg": [],
    "wmec-902.jpg": [S("check-before-use/x07_wmec-902_card.png")],
}


def apply_stand_ins(frames):
    out, used = [], []
    for fr in frames:
        kind, src, ov = fr
        if kind == "archive" and not os.path.exists(os.path.join(ARCH, src[0])) and src[0] in STAND_INS:
            out += STAND_INS[src[0]]
            used.append(src[0])
        else:
            out.append(fr)
    return out, used


def compose(kind, src, ov):
    """Return a 3840x2160 RGB still for a frame spec, and whether it used a real picture."""
    real = True
    if kind == "still":
        img = Image.open(os.path.join(MADE, src)).convert("RGB")
    elif kind == "archive":
        img, real = archive_frame(*src)
    elif kind == "endscreen":
        img = end_screen()
    else:
        raise ValueError(kind)
    if ov:
        o = Image.open(os.path.join(MADE, ov)).convert("RGBA")
        img = img.convert("RGBA")
        img.alpha_composite(o)
        img = img.convert("RGB")
    return img, real


# ---------------------------------------------------------------- script and timing

ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen " \
       "seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
ORD = {"one": "first", "two": "second", "three": "third", "five": "fifth", "eight": "eighth", "nine": "ninth",
       "twelve": "twelfth"}


def num2words(n, to="cardinal"):
    def card(n):
        if n < 20:
            return ONES[n]
        if n < 100:
            return TENS[n // 10] + ("" if n % 10 == 0 else " " + ONES[n % 10])
        if n < 1000:
            return ONES[n // 100] + " hundred" + ("" if n % 100 == 0 else " " + card(n % 100))
        if n < 1000000:
            return card(n // 1000) + " thousand" + ("" if n % 1000 == 0 else " " + card(n % 1000))
        return str(n)
    if to == "year":
        hi, lo = divmod(n, 100)
        if lo == 0:
            return card(hi) + " hundred"
        if 2000 <= n <= 2009:
            return card(n)
        return card(hi) + " " + (card(lo) if lo >= 10 else "oh " + card(lo))
    w = card(n)
    if to == "ordinal":
        parts = w.split()
        last = parts[-1]
        if last in ORD:
            last = ORD[last]
        elif last.endswith("y"):
            last = last[:-1] + "ieth"
        else:
            last += "th"
        w = " ".join(parts[:-1] + [last])
    return w


def _num(tok):
    m = re.fullmatch(r"(\d+)(st|nd|rd|th|s)?", tok)
    if not m:
        return [tok]
    n, suf = int(m.group(1)), m.group(2)
    if suf in ("st", "nd", "rd", "th"):
        w = num2words(n, to="ordinal")
    elif 1100 <= n <= 2099 and len(m.group(1)) == 4:
        w = num2words(n, to="year")
    else:
        w = num2words(n)
    return re.sub(r"[^a-z ]+", " ", w.replace("-", " ")).split()


def norm(s):
    s = re.sub(r"\s*[⚠✓](\s*\[[^\]]*\])?", "", s).lower().replace("’", "'")
    s = re.sub(r"(\d),(\d)", r"\1\2", s)
    s = re.sub(r"[^a-z0-9' ]+", " ", s)
    out = []
    for t in s.split():
        out += _num(t.strip("'"))
    return [t for t in out if t not in ("and", "the", "of", "a")]


def sentences(par):
    par = re.sub(r"\s*[⚠✓](\s*\[[^\]]*\])?", "", par).strip()
    parts = re.split(r"(?<=[.!?…\"”])\s+(?=[A-Z0-9\"“])", par)
    return [p.strip() for p in parts if p.strip()]


def parse_script(path):
    lines = open(path, encoding="utf-8").read().split("\n")
    a = next(i for i, l in enumerate(lines) if l.startswith("## 01 ·"))
    b = next(i for i, l in enumerate(lines) if l.startswith("## Description"))
    ev = []
    for i in range(a, b):
        l = lines[i].strip()
        if not l or l == "---":
            continue
        if l.startswith("## "):
            ev.append({"k": "section", "text": l[3:], "n": l[3:5]})
        elif l.startswith("> VISUAL:"):
            ev.append({"k": "visual", "text": l[9:].strip()})
        elif l.startswith(">"):
            continue
        elif l == "[PAUSE]":
            ev.append({"k": "pause"})
        else:
            ev.append({"k": "para", "text": l, "sents": sentences(l)})
    return ev


class Aligner:
    def __init__(self, segs):
        self.segs = segs
        self.words, self.times = [], []
        for sg in segs:
            ws = norm(sg["text"])
            for i, w in enumerate(ws):
                self.words.append(w)
                self.times.append(sg["start"] + (sg["end"] - sg["start"]) * i / max(1, len(ws)))
        self.cur = 0

    def find(self, text, n=8, window=400):
        target = norm(text)[:n]
        best, bj = 0.0, None
        for j in range(self.cur, min(len(self.words), self.cur + window)):
            r = difflib.SequenceMatcher(None, target, self.words[j:j + len(target)]).ratio()
            r -= 0.0008 * (j - self.cur)          # prefer the nearest good match
            if r > best + 1e-9:
                best, bj = r, j
        if bj is None or best < 0.5:
            return None, best
        # A partial match also scores well a word or two early, where the window still holds the
        # matched words: anchor on the first word that really matched, not the window's start.
        sm = difflib.SequenceMatcher(None, target, self.words[bj:bj + len(target)])
        first = next((m for m in sm.get_matching_blocks() if m.size), None)
        if first is not None and first.b > first.a:
            bj += first.b - first.a      # transcript has extra words in front: skip them
        self.cur = bj + 1
        return self.times[bj], best

    def snap(self, t, tol=0.9):
        """Move t to the nearest speech-segment start (a real speech onset) if close."""
        st = min(self.segs, key=lambda s: abs(s["start"] - t))
        return (st["start"], st) if abs(st["start"] - t) <= tol else (t, None)

    def gap_point(self, seg):
        """A time in the silence just before this segment."""
        i = self.segs.index(seg)
        prev_end = self.segs[i - 1]["end"] if i else 0.0
        return max(prev_end, seg["start"] - 0.15) if seg["start"] - prev_end < 0.3 else seg["start"] - 0.15


VOICE = None  # the voiceover WAV, for snapping silences inserted mid-segment to a real pause


def snap_to_silence(t, reach=0.8, floor_db=-45.0, min_len=0.12):
    """The middle of the silence nearest t (within reach), or t if there is none or no voice file."""
    if not VOICE:
        return t
    import soundfile as sf
    sr = sf.info(VOICE).samplerate
    a, _ = sf.read(VOICE, start=max(0, int((t - reach) * sr)), stop=int((t + reach) * sr), dtype="float32")
    if a.ndim > 1:
        a = a.mean(1)
    h = int(sr * 0.01)
    n = len(a) // h
    db = 20 * np.log10(np.sqrt((a[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-9)
    t0 = max(0.0, t - reach)
    best, i = None, 0
    while i < n:
        if db[i] <= floor_db:
            j = i
            while j < n and db[j] <= floor_db:
                j += 1
            if (j - i) * 0.01 >= min_len:
                mid = t0 + (i + j) / 2 * 0.01
                if best is None or abs(mid - t) < abs(best - t):
                    best = mid
            i = j
        else:
            i += 1
    return best if best is not None else t


def build_timeline(script_path, timing):
    segs = json.load(open(timing))
    ev = parse_script(script_path)
    al = Aligner(segs)
    # 1) times for paragraphs and sentences
    for e in ev:
        if e["k"] != "para":
            continue
        e["sent_t"] = []
        for k, s in enumerate(e["sents"]):
            t, score = al.find(s, n=8 if k == 0 else 6, window=400 if k == 0 else 150)
            e["sent_t"].append(t)
        t0 = e["sent_t"][0]
        if t0 is not None:
            t0s, seg = al.snap(t0)
            e["t"] = t0s
            e["seg"] = seg
            e["sent_t"][0] = t0s
        else:
            e["t"], e["seg"] = None, None
    paras = [e for e in ev if e["k"] == "para"]
    missing = [p["text"][:60] for p in paras if p["t"] is None]
    if missing:
        print("WARNING: paragraphs not found in the voiceover:", missing)

    # 2) gaps: (orig_time, seconds, kind, event index)
    gaps = []
    pauses = [i for i, e in enumerate(ev) if e["k"] == "pause"]
    for i, e in enumerate(ev):
        if e["k"] not in ("section", "pause"):
            continue
        nxt = next((x for x in ev[i + 1:] if x["k"] == "para" and x["t"] is not None), None)
        if nxt is None:
            continue
        if e["k"] == "section" and e["n"] == "01":
            if not OPEN_CARD:
                continue  # the film opens straight on its first picture and the voice: no card, no silence
            gt = 0.0
        else:
            gt = al.gap_point(nxt["seg"]) if nxt["seg"] else nxt["t"] - 0.15
            if any(sg["start"] + 0.05 < gt < sg["end"] - 0.05 for sg in segs):
                gt = snap_to_silence(gt)  # mid-segment: move the cut into the pause between sentences
        sec = SECTION_GAP if e["k"] == "section" else (LAST_PAUSE_GAP if i == pauses[-1] else PAUSE_GAP)
        e["gap"] = (gt, sec)
        gaps.append((gt, sec, e["k"], i))

    def remap(t, include_at=True):
        return t + sum(s for gt, s, _, _ in gaps if gt < t or (include_at and gt == t))

    # 3) shots
    shots = []
    for i, e in enumerate(ev):
        if e["k"] == "section":
            if "gap" not in e:
                continue
            gt, sec = e["gap"]
            st = remap(gt, include_at=False)
            cards = sorted(glob.glob(os.path.join(MADE, "cards", f"c00_section-{e['n']}_*.png")))
            shots.append({"start": st, "frames": [("still", os.path.relpath(cards[0], MADE), None)],
                          "note": e["text"], "section": e["n"]})
        elif e["k"] == "visual":
            spec = next((f for k, f in SHOTS if k in e["text"]), None)
            if spec is None:
                print("WARNING: no shot for visual:", e["text"][:80])
                continue
            nxt_i = next((j for j in range(i + 1, len(ev)) if ev[j]["k"] == "para" and ev[j]["t"] is not None), None)
            if nxt_i is None:  # a note after the last line (the end screen): starts as the voice ends
                shots.append({"start": remap(segs[-1]["end"]) + 0.5, "frames": spec, "note": e["text"]})
                continue
            t = ev[nxt_i]["t"]
            st = remap(t)
            # a [PAUSE] between this note and its narration: the picture starts with the pause
            for j in range(i + 1, nxt_i):
                if ev[j]["k"] == "pause" and "gap" in ev[j]:
                    st -= ev[j]["gap"][1]
            # a section card between: never
            shots.append({"start": max(0.0, st - 0.2), "frames": spec, "note": e["text"]})
    if shots and shots[0]["start"] < 1.0:
        shots[0]["start"] = 0.0
    # captions
    caps = []
    for e in paras:
        for s, t in zip(e["sents"], e["sent_t"]):
            if t is not None:
                caps.append((remap(t), s))
    return segs, ev, gaps, shots, caps, remap


# ---------------------------------------------------------------- audio

def build_audio(voice, gaps, total, work):
    pieces, prev = [], 0.0
    filt = []
    n = 0
    for gt, sec, _, _ in sorted(gaps):
        if gt > prev:
            filt.append(f"[0]atrim={prev:.3f}:{gt:.3f},asetpts=N/SR/TB[p{n}]")
            pieces.append(f"[p{n}]")
            n += 1
        filt.append(f"anullsrc=r=44100:cl=stereo,atrim=0:{sec:.3f}[p{n}]")
        pieces.append(f"[p{n}]")
        n += 1
        prev = gt
    filt.append(f"[0]atrim={prev:.3f},asetpts=N/SR/TB[p{n}]")
    pieces.append(f"[p{n}]")
    n += 1
    filt.append(f"{''.join(pieces)}concat=n={n}:v=0:a=1,apad,atrim=0:{total:.3f},"
                f"loudnorm=I=-14:TP=-1.5:LRA=7[o]")
    out = os.path.join(work, "audio_final.wav")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", voice, "-filter_complex", ";".join(filt),
                    "-map", "[o]", "-ar", "48000", "-ac", "2", out], check=True)
    return out


# ---------------------------------------------------------------- video

def still_stream(png, frames, zoom=0.035):
    return (f"-i {png}",
            f"scale=5760:3240,zoompan=z='1+{zoom}*on/{max(1, frames)}':x='iw/2-(iw/zoom/2)':"
            f"y='ih/2-(ih/zoom/2)':d={max(1, frames)}:s={OW}x{OH}:fps={FPS},trim=end_frame={frames},setsar=1,"
            f"format=yuv420p")


def _file_sig(path):
    if not os.path.exists(path):
        return "missing"
    h = hashlib.sha1()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _code_sig():
    """This script, minus the SHOTS and STAND_INS tables (each shot's frames are part of its signature)."""
    src = open(os.path.abspath(__file__), encoding="utf-8").read()
    for start, end in (("\nSHOTS = [", "\n]\n"), ("\nSTAND_INS = {", "\n}\n")):
        a = src.find(start)
        b = src.find(end, a)
        if a != -1 and b != -1:
            src = src[:a] + src[b:]
    return hashlib.sha1(src.encode()).hexdigest()


def shot_signature(shot, start_f, end_f, fade_in, fade_out):
    """Everything a rendered shot depends on: its pictures (by content), timing, fades and this script."""
    parts = [_code_sig(), str(end_f - start_f), str(fade_in), str(fade_out)]
    for kind, src, ov in shot["frames"]:
        parts.append(f"{kind}|{src}|{ov}")
        if kind == "archive":
            parts.append(_file_sig(os.path.join(ARCH, src[0])))
        elif kind in ("still", "motion"):
            parts.append(_file_sig(os.path.join(MADE, src)))
        if ov:
            parts.append(_file_sig(os.path.join(MADE, ov)))
    return hashlib.sha1("\n".join(parts).encode()).hexdigest()


def render_shot(idx, shot, work, start_f, end_f, fade_in=False, fade_out=False):
    nfr = end_f - start_f
    out = os.path.join(work, "shots", f"{idx:03d}.mp4")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sig = shot_signature(shot, start_f, end_f, fade_in, fade_out)
    sig_path = out + ".sig"
    if os.path.exists(out) and os.path.exists(sig_path) and open(sig_path).read() == sig:
        return out  # unchanged since the last render: reuse it
    frames = shot["frames"]
    # durations: motion keeps its own length (up to what is left), stills share the rest
    mot_len = {}
    for k, (kind, src, ov) in enumerate(frames):
        if kind == "motion":
            dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                        "csv=p=0", os.path.join(MADE, src)], capture_output=True,
                                       text=True).stdout)
            mot_len[k] = int(round(dur * FPS))
    left = nfr - sum(mot_len.values())
    n_st = len(frames) - len(mot_len)
    if left < n_st * FPS and mot_len:  # too short: trim the motion
        k0 = list(mot_len)[0]
        mot_len[k0] = max(FPS, nfr - n_st * 2 * FPS)
        left = nfr - sum(mot_len.values())
    if not n_st and mot_len:  # only motion: it fills the shot (held on its last frame)
        k0 = list(mot_len)[-1]
        mot_len[k0] += left
        left = 0
    per = [0] * len(frames)
    for k in range(len(frames)):
        per[k] = mot_len.get(k, 0)
    st_idx = [k for k in range(len(frames)) if k not in mot_len]
    for j, k in enumerate(st_idx):
        per[k] = left // len(st_idx) + (1 if j < left % len(st_idx) else 0)
    per = [p for p in per]
    xf = int(XF * FPS)
    inputs, chains = [], []
    used_real = []
    for k, ((kind, src, ov), p) in enumerate(zip(frames, per)):
        L = p + (xf if k < len(frames) - 1 else 0)
        if kind == "motion":
            inputs.append(f"-i {os.path.join(MADE, src)}")
            chains.append(f"[{k}]scale={OW}:{OH},fps={FPS},tpad=stop_mode=clone:stop_duration=600,"
                          f"trim=end_frame={L},setpts=PTS-STARTPTS,setsar=1,format=yuv420p[v{k}]")
        else:
            img, real = compose(kind, src, ov)
            used_real.append(real if kind == "archive" else None)
            png = os.path.join(work, "frames", f"{idx:03d}_{k}.png")
            os.makedirs(os.path.dirname(png), exist_ok=True)
            img.save(png)
            i_s, f_s = still_stream(png, L)
            inputs.append(i_s)
            chains.append(f"[{k}]{f_s},setpts=PTS-STARTPTS[v{k}]")
    last = "[v0]"
    acc = per[0]
    for k in range(1, len(frames)):
        chains.append(f"{last}[v{k}]xfade=transition=fade:duration={XF}:offset={acc / FPS:.4f}[x{k}]")
        last = f"[x{k}]"
        acc += per[k]
    post = []
    if fade_in:
        post.append("fade=t=in:st=0:d=0.8")
    if fade_out:
        post.append(f"fade=t=out:st={max(0, nfr / FPS - 1.5):.3f}:d=1.5")
    post.append(f"trim=end_frame={nfr},setpts=PTS-STARTPTS")
    chains.append(f"{last}{','.join(post)}[out]")
    cmd = ["ffmpeg", "-loglevel", "error", "-y"]
    for i_s in inputs:
        cmd += i_s.split(" ")
    cmd += ["-filter_complex", ";".join(chains), "-map", "[out]", "-r", str(FPS), "-c:v", "libx264", "-preset",
            "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-video_track_timescale", "15360", "-an", out]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"shot {idx}: {r.stderr[-2000:]}")
    open(sig_path, "w").write(sig)
    return out


def fmt_srt(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def write_srt(caps, path, total):
    out, n = [], 1
    for i, (t, s) in enumerate(caps):
        end = caps[i + 1][0] - 0.05 if i + 1 < len(caps) else min(total, t + 6)
        end = min(end, t + max(2.0, len(s) / 14))
        # split at clause breaks first, then pack into caption-sized chunks (two lines of 42)
        pieces = []
        for cl in re.split(r"(?<=[,;:])\s+", s):
            while len(cl) > 84:
                cut = cl.rfind(" ", 0, 80)
                pieces.append(cl[:cut])
                cl = cl[cut + 1:]
            pieces.append(cl)
        chunks, cur = [], ""
        for pc in pieces:
            if cur and len(cur) + 1 + len(pc) > 84:
                chunks.append(cur)
                cur = pc
            else:
                cur = (cur + " " + pc).strip()
        if cur:
            chunks.append(cur)
        span = end - t
        tot = sum(len(c) for c in chunks)
        tt = t
        for c in chunks:
            d = span * len(c) / tot
            words = c.split()
            l1, l2 = c, ""
            if len(c) > 42:
                def cost(k):
                    l1_ = " ".join(words[:k])
                    over = max(len(l1_), len(c) - len(l1_)) > 42
                    return abs(len(l1_) - len(c) / 2) - (8 if l1_.endswith((",", ";", ":")) else 0) + (99 if over else 0)
                best = min(range(1, len(words)), key=cost)
                l1, l2 = " ".join(words[:best]), " ".join(words[best:])
            out.append(f"{n}\n{fmt_srt(tt)} --> {fmt_srt(tt + d)}\n{l1}" + (f"\n{l2}" if l2 else "") + "\n")
            n += 1
            tt += d
    open(path, "w", encoding="utf-8").write("\n".join(out))


def configure(video):
    """Point the build at another film: its folders, and its shot table from tools/shots_vNN.py."""
    global VIDEO, VID, MADE, ARCH, SHOTS, STAND_INS, MAX_SCALE, END_TITLE, END_LINE, END_BOX, LAST_PAUSE_GAP, OPEN_CARD
    VIDEO = video
    VID = os.path.join(HERE, "..", video)
    MADE = os.path.join(VID, "images", "made")
    ARCH = os.path.join(VID, "images", "archive")
    if video != "video-01":
        cfg = importlib.import_module("shots_v" + video.split("-")[-1])
        SHOTS, STAND_INS = cfg.SHOTS, cfg.STAND_INS
        MAX_SCALE = getattr(cfg, "MAX_SCALE", None)
        END_TITLE = getattr(cfg, "END_TITLE", END_TITLE)
        END_LINE = getattr(cfg, "END_LINE", END_LINE)
        END_BOX = getattr(cfg, "END_BOX", END_BOX)
        LAST_PAUSE_GAP = getattr(cfg, "LAST_PAUSE_GAP", LAST_PAUSE_GAP)
        OPEN_CARD = getattr(cfg, "OPEN_CARD", True)


def main(voice, timing, work, out_mp4, draft=False):
    global VOICE
    os.makedirs(work, exist_ok=True)
    VOICE = voice
    segs, ev, gaps, shots, caps, remap = build_timeline(os.path.join(VID, "script.md"), timing)
    voice_len = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                      "csv=p=0", voice], capture_output=True, text=True).stdout)
    last_speech = remap(segs[-1]["end"])
    shots.sort(key=lambda s: s["start"])
    for s in shots:
        frames, used = apply_stand_ins(s["frames"])
        if frames:
            s["frames"], s["stand_in_for"] = frames, used
    end_start = shots[-1]["start"]
    total = max(last_speech + 3.0, end_start + END_SCREEN_MIN)
    total = math.ceil(total * FPS) / FPS
    # frame boundaries; drop or merge shots that would be too short
    clean = []
    for s in shots:
        if clean and s["start"] - clean[-1]["start"] < 1.2:
            clean[-1]["frames"] = list(clean[-1]["frames"]) + list(s["frames"])
            clean[-1]["note"] += " + " + s["note"]
        else:
            clean.append(dict(s))
    shots = clean
    bounds = [int(round(s["start"] * FPS)) for s in shots] + [int(round(total * FPS))]
    bounds[0] = 0
    print(f"film {total / 60:.2f} min, {len(shots)} shots, voice {voice_len / 60:.2f} min, {len(gaps)} gaps")

    audio = build_audio(voice, gaps, total, work)
    base = os.path.splitext(out_mp4)[0]
    write_srt(caps, base + ".srt", total)

    # shot list
    with open(base + "_shot-list.md", "w", encoding="utf-8") as f:
        f.write(f"# Video {VIDEO[-2:]} · shot list (as assembled)\n\n| # | Start | Length | Picture | Script note |\n|---|---|---|---|---|\n")
        for i, s in enumerate(shots):
            pics = []
            for kind, src, ov in s["frames"]:
                if kind == "archive":
                    have = os.path.exists(os.path.join(ARCH, src[0]))
                    pics.append(f"archive/{src[0]}" + ("" if have else " **(placeholder)**"))
                elif kind == "endscreen":
                    pics.append("end screen")
                else:
                    pics.append(src)
                if ov:
                    pics[-1] += f" + {ov}"
            a, b = bounds[i] / FPS, bounds[i + 1] / FPS
            ts = f"{bounds[i] // (60 * FPS)}:{int((bounds[i] % (60 * FPS)) / FPS * 10) / 10:04.1f}"
            if s.get("stand_in_for"):
                pics.append("(stand-in until " + ", ".join("archive/" + x for x in s["stand_in_for"]) + " is added)")
            f.write(f"| {i + 1} | {ts} | {b - a:.1f}s | {'<br>'.join(pics)} | "
                    f"{s['note'][:110].replace('|', '/')} |\n")

    if draft:
        print("draft: timeline only")
        return
    jobs = []
    with ThreadPoolExecutor(max_workers=4) as ex:
        for i, s in enumerate(shots):
            jobs.append(ex.submit(render_shot, i, s, work, bounds[i], bounds[i + 1], i == 0, i == len(shots) - 1))
        files = [j.result() for j in jobs]
    lst = os.path.join(work, "concat.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in files))
    vid = os.path.join(work, "video.mp4")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid],
                   check=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", vid, "-i", audio, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out_mp4],
                   check=True)
    print("wrote", out_mp4)


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    for x in sys.argv[1:]:
        if x.startswith("--video="):
            configure(x.split("=", 1)[1])
    main(*a[:4], draft="--draft" in sys.argv)
