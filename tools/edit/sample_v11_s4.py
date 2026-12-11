"""Second video 11 sample: the whole of section 4, "Holding our own" (about 2 minutes 15 seconds).

Built only from licensed material and our own graphics:
- the U.S. Coast Guard Marine Board report (1977, a public U.S. government document): its exact words, set on a page;
- our radar, map and caption graphics (positions labelled approximate, as the report itself says they are);
- Gary Todd's photograph of the Anderson back in Duluth in November 1975 (CC0).
The narration is not recorded yet: its words are shown as captions and timed at the narrator's usual pace.

    python3 tools/edit/sample_v11_s4.py OUT.mp4 [--still T ...]
"""
import math, os, subprocess, sys
import numpy as np
import cairo
from PIL import Image, ImageFilter, ImageEnhance, ImageOps

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
sys.path.insert(0, os.path.join(ROOT, 'tools/gfx'))
from style import W, H, INK, MUTED, AMBER, font, text, text_width, ease_out, ease_in_out, ramp  # noqa: E402
import maps  # noqa: E402
from maps import View, _poly  # noqa: E402

FPS = 30
FOOT = os.path.join(ROOT, 'video-11/footage')
NAVY = (0.03, 0.05, 0.075)
PAPER_INK = (0.12, 0.11, 0.10)
PHOS = (0.45, 1.0, 0.62)          # radar phosphor
LABEL_DOC = 'U.S. COAST GUARD MARINE BOARD REPORT, 1977 · ITS WORDS, RESET FOR THE SCREEN'

# ---------------------------------------------------------------- narration units: text, scene, pause after (s)
UNITS = [
    ("A little after seven that evening, the Anderson's first mate called the Fitzgerald about another ship ahead of them.", 'radar1', 0.3),
    ("As he was signing off, he asked one more thing.", 'radar1', 0.6),
    ("“Oh, by the way, how are you making out with your problems?”", 'doc1:0', 0.5),
    ("The Fitzgerald replied: “We are holding our own.”", 'doc1:1', 1.2),
    ("“Okay, fine,” the mate said. “I will be talking to you later.”", 'doc1:2', 0.6),
    ("This was the last transmission heard from the Fitzgerald.", 'doc1:3', 2.2),
    ("The Anderson's captain, Jesse Cooper, came back into the pilothouse just as that call ended.", 'radar2:a', 0.3),
    ("Soon the snow stopped.", 'radar2:b', 0.5),
    ("The Anderson's crew could see the lights of other ships, seventeen or eighteen miles ahead, but not the Fitzgerald, which should have been closer.", 'radar2:c', 0.3),
    ("The radar showed three targets ahead. None of them was her.", 'radar2:d', 1.0),
    ("She did not answer the radio.", 'radar2:e', 1.2),
    ("The Fitzgerald never sent a distress call.", 'doc2:0', 0.4),
    ("It was Captain Cooper who first told the Coast Guard something was wrong.", 'doc2:1', 0.8),
    ("The Anderson reached the shelter of Whitefish Bay.", 'map1:a', 0.3),
    ("At about nine o'clock, the Coast Guard asked her to turn around and go back out to search.", 'map1:b', 0.4),
    ("Its recording of that night has Captain Cooper's answer:", 'radio', 0.3),
    ("“Oh God, I don't know. That sea out there is tremendously large. If you want me to, I can but I'm not going to be making any time.”", 'radio', 1.2),
    ("She turned around, and she was back on the scene at about two in the morning.", 'map2:a', 0.3),
    ("Of the seven ships asked to help, only one other freighter, the William Clay Ford, stayed out searching through the night.", 'map2:b', 0.6),
    ("At seven minutes past eight the next morning, the Anderson's crew sighted part of one of the Fitzgerald's lifeboats, and just after nine, the other.", 'map3:a', 0.5),
    ("None of her twenty-nine crew was found.", 'map3:b', 2.4),
    ("The Coast Guard's board later called the response of the Anderson and the William Clay Ford “exemplary and worthy of special note.”", 'doc3:0', 1.0),
    ("That is what this channel does: true stories from the lakes, told from the record.", 'photo', 0.3),
    ("If that is what you come here for, subscribe, and stay for the other half of this story.", 'photo', 1.5),
]
WPS = 2.65  # words per second (the narrator's usual pace)


def timeline():
    t = 0.6; out = []
    for s, scene, pause in UNITS:
        d = len(s.split()) / WPS
        out.append((t, t + d, s, scene)); t += d + 0.35 + pause
    return out, t + 0.8


TL, DUR = timeline()


def scene_span(prefix):
    xs = [(a, b) for a, b, s, sc in TL if sc.split(':')[0] == prefix]
    return xs[0][0], xs[-1][1]


def unit_time(scene):
    for a, b, s, sc in TL:
        if sc == scene: return a, b
    raise KeyError(scene)


# scene boundaries: each scene runs from its first word to the next scene's first word
SCENES = []
for a, b, s, sc in TL:
    key = sc.split(':')[0]
    if not SCENES or SCENES[-1][0] != key: SCENES.append([key, a - (0.6 if not SCENES else 0.35), None])
for i in range(len(SCENES)):
    SCENES[i][2] = SCENES[i + 1][1] if i + 1 < len(SCENES) else DUR
SCENES[0][1] = 0.0


def lerp(a, b, f): return a + (b - a) * f


def rounded(cr, x, y, w, h, r):
    cr.new_sub_path()
    cr.arc(x + w - r, y + r, r, -math.pi / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi); cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    cr.close_path()


def tag(cr, s, x, y, alpha=1.0, color=INK, align='left'):
    font(cr, 'Inter', 22, bold=True)
    w = text_width(cr, s, 1.5) + 28
    if align == 'right': x -= w
    rounded(cr, x, y, w, 40, 6); cr.set_source_rgba(0, 0, 0, 0.62 * alpha); cr.fill()
    text(cr, s, x + 14, y + 28, color, alpha, tracking=1.5)


def clock(cr, s, sub, a):
    font(cr, 'JetBrains Mono', 54, bold=True); text(cr, s, 90, 140, INK, a)
    font(cr, 'Inter', 26); text(cr, sub, 92, 182, MUTED, a, tracking=3)


def chunks(s, maxw=7):
    w = s.split(); out = []; cur = []
    for x in w:
        cur.append(x)
        if len(cur) >= maxw or x.endswith(('.', ',', ':', '?', '”')) and len(cur) >= 3:
            out.append(' '.join(cur)); cur = []
    if cur: out.append(' '.join(cur))
    return out


CAPS = []
for a, b, s, sc in TL:
    parts = chunks(s); total = sum(len(p.split()) for p in parts); t = a
    for p in parts:
        d = (b - a) * len(p.split()) / total; CAPS.append((t, t + d, p)); t += d


def caption(cr, t):
    for a, b, s in CAPS:
        if a <= t < b + 0.12:
            al = min(1, (t - a) / 0.12, (b + 0.12 - t) / 0.12)
            font(cr, 'Inter', 44, bold=True); w = text_width(cr, s)
            rounded(cr, W / 2 - w / 2 - 22, H - 170, w + 44, 68, 10); cr.set_source_rgba(0, 0, 0, 0.6 * al); cr.fill()
            text(cr, s, W / 2, H - 121, INK, al, 'center')
            return


# ---------------------------------------------------------------- radar
RNG = np.random.default_rng(11)
CLUTTER = RNG.random((900, 3))


def radar(cr, t, phase):
    """A ship's radar screen, heading up. Range rings every 6 miles to 24. Illustration, not a recording."""
    cr.set_source_rgb(0.01, 0.02, 0.02); cr.paint()
    cx, cy, R = W / 2 + 220, H / 2 + 10, 455
    g = cairo.RadialGradient(cx, cy, 0, cx, cy, R)
    g.add_color_stop_rgba(0, 0.02, 0.09, 0.05, 1); g.add_color_stop_rgba(1, 0.0, 0.03, 0.02, 1)
    cr.new_sub_path(); cr.arc(cx, cy, R, 0, 2 * math.pi); cr.set_source(g); cr.fill()
    cr.set_line_width(1.4)
    for k in range(1, 5):
        cr.new_sub_path(); cr.arc(cx, cy, R * k / 4, 0, 2 * math.pi); cr.set_source_rgba(*PHOS, 0.18); cr.stroke()
        font(cr, 'JetBrains Mono', 18); text(cr, '%d' % (6 * k), cx + 8, cy - R * k / 4 + 20, PHOS, 0.35)
    cr.move_to(cx, cy); cr.line_to(cx, cy - R); cr.set_source_rgba(*PHOS, 0.45); cr.set_line_width(2); cr.stroke()  # heading flasher
    sweep = (t / 2.6) % 1.0 * 2 * math.pi
    for k in range(40):  # sweep glow
        a0 = sweep - k * 0.02
        cr.move_to(cx, cy); cr.new_sub_path(); cr.arc(cx, cy, R, a0 - math.pi / 2 - 0.02, a0 - math.pi / 2); cr.close_path()
        cr.set_source_rgba(*PHOS, 0.10 * (1 - k / 40)); cr.fill()

    def blip(dist_mi, east_mi, size, alpha, label=None, label_alpha=0.0):
        x = cx + east_mi / 24 * R; y = cy - dist_mi / 24 * R
        ang = (math.atan2(x - cx, cy - y)) % (2 * math.pi)
        since = (sweep - ang) % (2 * math.pi) / (2 * math.pi)
        glow = alpha * (0.35 + 0.65 * math.exp(-since * 3.0))
        cr.new_sub_path(); cr.arc(x, y, size, 0, 2 * math.pi); cr.set_source_rgba(*PHOS, glow); cr.fill()
        cr.new_sub_path(); cr.arc(x, y, size * 2.4, 0, 2 * math.pi); cr.set_source_rgba(*PHOS, glow * 0.18); cr.fill()
        if label and label_alpha > 0:
            font(cr, 'Inter', 24, bold=True); text(cr, label, x + 22, y + 8, PHOS, label_alpha)

    snow = 1.0
    fitz = 1.0; three = 0.0; call = 0.0
    if phase == 1:
        a, _ = unit_time('radar2:b'); snow = 1 - ramp(t, a, 2.5)
        d0, d1 = unit_time('radar2:d'); fitz = 1 - ramp(t, d0 - 0.4, 0.9); three = ramp(t, unit_time('radar2:c')[0] + 2.0, 1.2)
        call = ramp(t, unit_time('radar2:e')[0] - 0.2, 0.4)
    if snow > 0:  # sea and snow clutter
        for (u, v, z) in CLUTTER:
            r = R * (0.08 + 0.85 * u) ** 1.4; ang = v * 2 * math.pi
            x = cx + r * math.cos(ang); y = cy + r * math.sin(ang)
            cr.new_sub_path(); cr.arc(x, y, 1.0 + 1.6 * z, 0, 2 * math.pi); cr.set_source_rgba(*PHOS, 0.22 * snow * (0.3 + z) * (1 - u * 0.6)); cr.fill()
    cr.new_sub_path(); cr.arc(cx, cy, 6, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.9); cr.fill()  # own ship
    font(cr, 'Inter', 22, bold=True); text(cr, 'ANDERSON', cx + 14, cy + 34, INK, 0.8)
    if phase == 0:
        blip(9, 1.2, 7, 1.0, 'FITZGERALD, 9 MILES AHEAD', ramp(t, 1.4, 0.8))
        blip(19, -2.0, 6, ramp(t, 3.5, 0.8), 'ANOTHER SHIP, 19 MILES', ramp(t, 4.3, 0.8))
    else:
        blip(9, 1.2, 7, fitz, 'FITZGERALD' if fitz > 0.05 else None, fitz)
        for k, (d, e) in enumerate([(17.2, -3.0), (17.8, -0.4), (18.3, 2.4)]):
            blip(d, e, 6, three, None)
        if three > 0:
            font(cr, 'Inter', 24, bold=True); text(cr, 'THREE SHIPS, 17 TO 18 MILES', cx + 40, cy - R * 0.80, PHOS, three)
        if fitz < 0.4:
            x = cx + 1.2 / 24 * R; y = cy - 9 / 24 * R; a = ramp(t, d0 + 0.3, 0.6)
            cr.new_sub_path(); cr.arc(x, y, 30, 0, 2 * math.pi); cr.set_source_rgba(1, 0.75, 0.3, 0.7 * a); cr.set_dash([6, 6]); cr.set_line_width(2.5); cr.stroke(); cr.set_dash([])
            font(cr, 'Inter', 24, bold=True); text(cr, 'NOTHING', x + 44, y + 8, AMBER, a)
        if call > 0:
            e0, e1 = unit_time('radar2:e'); k = (t - e0) % 1.2 / 1.2
            font(cr, 'JetBrains Mono', 30, bold=True)
            text(cr, 'VHF: CALLING FITZGERALD', 92, 620, INK, call * (0.55 + 0.45 * (k < 0.6)))
            text(cr, 'NO REPLY', 92, 670, AMBER, ramp(t, e0 + 1.0, 0.4))
    clock(cr, '7:10 PM' if phase == 0 or t < unit_time('radar2:d')[0] else '7:20 PM', '10 NOVEMBER 1975 · THE ANDERSON\'S RADAR', 1.0)
    font(cr, 'JetBrains Mono', 26)
    for k, line in enumerate(['POSITION  25 MI NNW OF WHITEFISH PT', 'WIND      NORTHWEST, 50 KNOTS', 'WAVES     16 FEET', 'WEATHER   ' + ('SNOW' if phase == 0 or t < unit_time('radar2:b')[0] + 1.5 else 'SNOW STOPPING')]):
        text(cr, line, 92, 300 + k * 44, MUTED, 0.85)
    font(cr, 'Inter', 20); text(cr, 'Anderson\'s 7 pm weather report and position, from the Coast Guard report', 92, 300 + 4 * 44 + 6, MUTED, 0.6)
    tag(cr, 'RADAR ILLUSTRATION · DISTANCES FROM THE COAST GUARD REPORT', 60, H - 80)


# ---------------------------------------------------------------- the report, reset on a page
DOCS = {
    'doc1': ['As the Mate started to sign off, he asked, "Oh, by the way, how are you making out with your problems?" and FITZGERALD replied, '
             '"We are holding our own." The Mate replied, "Okay, fine, I will be talking to you later." This was the last transmission heard '
             'from FITZGERALD. Just as this conversation ended, at around 1910, CAPT Cooper returned to the pilothouse, and he testified that at '
             'that time ANDERSON was 25 miles north-northwest of Whitefish Point, with the radar showing FITZGERALD 9 miles ahead.',
             ['"Oh, by the way, how are you making out with your problems?"', '"We are holding our own."',
              '"Okay, fine, I will be talking to you later."', 'This was the last transmission heard from FITZGERALD.'], '28'],
    'doc2': ['FITZGERALD reported damage, but did not, at that time or in subsequent communications, indicate that it was of a serious nature '
             'or that there was any immediate concern for the safety of the vessel. No distress message was received. ¶ 11. The Marine '
             'Board concludes that the first notification that the Coast Guard received of the problem with FITZGERALD was at approximately '
             '2025 Eastern Standard Time on 10 November in a radiotelephone call from CAPT Cooper, Master of ANDERSON.',
             ['No distress message was received.', 'in a radiotelephone call from CAPT Cooper, Master of ANDERSON.'], '99'],
    'doc3': ['12. The response by the merchant vessels in the area to the Coast Guard\'s request for assistance was in keeping with the finest '
             'traditions of mariners. The response of the vessels ARTHUR M. ANDERSON and WILLIAM CLAY FORD is considered exemplary and worthy '
             'of special note. These vessels proceeded to the scene on the night of 10 November and searched under conditions of extreme '
             'weather and sea on 10 and 11 November.', ['exemplary and worthy of special note.'], '100'],
}
PW, PH = 1500, 1900   # page size in page pixels
_PAPER = None
_KEEP = []


def paper():
    global _PAPER
    if _PAPER is None:
        rng = np.random.default_rng(3)
        n = rng.normal(0, 1, (PH // 2, PW // 2)).astype(np.float32)
        im = Image.fromarray(np.clip(128 + n * 9, 0, 255).astype(np.uint8)).resize((PW, PH), Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.2))
        a = np.asarray(im, np.float32) / 255.0
        yy, xx = np.mgrid[0:PH, 0:PW]; vig = 1 - 0.10 * (((xx - PW / 2) / PW) ** 2 + ((yy - PH / 2) / PH) ** 2) * 4
        base = np.stack([0.93, 0.90, 0.83]) * 255
        rgb = (base[None, None, :] * (0.94 + 0.12 * (a[..., None] - 0.5)) * vig[..., None]).clip(0, 255).astype(np.uint8)
        bgra = np.dstack([rgb[..., 2], rgb[..., 1], rgb[..., 0], np.full((PH, PW), 255, np.uint8)]).copy()
        _PAPER = cairo.ImageSurface.create_for_data(bgra, cairo.FORMAT_ARGB32, PW, PH)
        _KEEP.append(bgra)
    return _PAPER


_LAYOUT = {}


def layout(key):
    """Word boxes for a page: [(x, y, w, word, char_offset)]."""
    if key in _LAYOUT: return _LAYOUT[key]
    body = DOCS[key][0]
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 10, 10); cr = cairo.Context(surf)
    cr.select_font_face('Courier 10 Pitch', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); cr.set_font_size(44)
    space = cr.text_extents('x').x_advance
    x0, y, maxw, lh = 150, 330, PW - 300, 70
    words = []; x = x0; pos = 0
    for para in body.split(' ¶ '):
        for wd in para.split(' '):
            w = cr.text_extents(wd).x_advance
            if x + w > x0 + maxw: x = x0; y += lh
            words.append((x, y, w, wd, pos)); x += w + space; pos += len(wd) + 1
        x = x0; y += lh * 1.7
    _LAYOUT[key] = (words, space)
    return _LAYOUT[key]


def hl_ranges(key):
    body = DOCS[key][0].replace(' ¶ ', ' ')
    out = []
    for q in DOCS[key][1]:
        i = body.find(q); out.append((i, i + len(q)))
    return out


def page(cr, key, hl_prog):
    """Draw page `key` in page coordinates; hl_prog[i] in 0..1 fills highlight i word by word."""
    cr.set_source_surface(paper(), 0, 0); cr.paint()
    words, space = layout(key); rngs = hl_ranges(key)
    for i, (a, b) in enumerate(rngs):
        p = hl_prog[i] if i < len(hl_prog) else 0
        if p <= 0: continue
        sel = [w for w in words if a <= w[4] < b]
        n = max(1, int(math.ceil(p * len(sel))))
        for (x, y, w, wd, pos) in sel[:n]:
            cr.rectangle(x - 6, y - 40, w + space + 2, 56); cr.set_source_rgba(0.98, 0.78, 0.25, 0.55); cr.fill()
    cr.select_font_face('Courier 10 Pitch', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); cr.set_font_size(44)
    for (x, y, w, wd, pos) in words:
        cr.move_to(x, y); cr.set_source_rgba(*PAPER_INK, 0.92); cr.show_text(wd)
    cr.set_font_size(36); cr.move_to(PW / 2 - 20, PH - 120); cr.set_source_rgba(*PAPER_INK, 0.7); cr.show_text(DOCS[key][2])


def scene_doc(cr, t, key, t0, t1):
    cr.set_source_rgb(0.10, 0.09, 0.08); cr.paint()
    n = len(DOCS[key][1]); prog = []
    focus = None
    for i in range(n):
        a, b = unit_time('%s:%d' % (key, i))
        p = min(1, max(0, (t - a) / max(0.4, (b - a) * 0.85))); prog.append(p)
        if t >= a - 0.4: focus = i
    words, _ = layout(key); rngs = hl_ranges(key)
    if focus is None: focus = 0
    a, b = rngs[focus]; sel = [w for w in words if a <= w[4] < b] or words[:1]
    fy = sum(w[1] for w in sel) / len(sel); fx = PW / 2
    f = (t - t0) / max(0.1, (t1 - t0))
    s = lerp(0.62, 0.78, ease_in_out(f))
    oy = H / 2 - fy * s + 40
    if not hasattr(scene_doc, 'cam') or scene_doc.key != key: scene_doc.cam = oy; scene_doc.key = key
    scene_doc.cam += (oy - scene_doc.cam) * 0.06
    cr.save(); cr.translate(W / 2 - fx * s, scene_doc.cam); cr.scale(s, s)
    cr.rectangle(14, 18, PW, PH); cr.set_source_rgba(0, 0, 0, 0.45); cr.fill()
    page(cr, key, prog); cr.restore()
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgba(0, 0.05, 0.04, 0.04, 0.85); g.add_color_stop_rgba(0.18, 0, 0, 0, 0)
    g.add_color_stop_rgba(0.82, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0.05, 0.04, 0.04, 0.9); cr.set_source(g); cr.paint()
    tag(cr, LABEL_DOC, 60, H - 80, ramp(t, t0 + 0.3, 0.5))


# ---------------------------------------------------------------- the map of Whitefish Bay
_HI = None


def hires():
    global _HI
    if _HI is None:
        sh = maps._load('gshhs', 'h')
        _HI = ([a for lvl, a in sh if lvl == 2 and len(a) > 40], [a for lvl, a in sh if lvl == 3])
    return _HI


WFP = (46.771, -84.957)            # Whitefish Point
ANDE_710 = (47.12, -85.16)         # about 25 miles NNW of Whitefish Point (report)
BAY = (46.62, -84.80)              # inside Whitefish Bay
SEARCH = (46.998, -85.11)          # centre of the search area (report's position of the loss, shown as an area only)
BOAT1 = (47.00, -84.92)            # about 9 miles east of the loss (report); approximate
BOAT2 = (46.94, -84.92)            # about 4 miles south of the first; approximate
ANCHORED = [(46.60, -84.70), (46.63, -84.74), (46.58, -84.76), (46.65, -84.68), (46.61, -84.83), (46.56, -84.71), (46.67, -84.79)]
FORD_I = 4
VMAP = View(46.86, -84.95, 820)


def basemap_hi(cr, v):
    cr.set_source_rgb(0.10, 0.14, 0.17); cr.paint()
    lakes, isl = hires()
    for a in lakes:
        _poly(cr, v.pts(a)); cr.set_source_rgb(0.17, 0.27, 0.33); cr.fill_preserve()
        cr.set_source_rgba(0.36, 0.48, 0.55, 0.9); cr.set_line_width(1.6); cr.stroke()
    for a in isl:
        _poly(cr, v.pts(a)); cr.set_source_rgb(0.10, 0.14, 0.17); cr.fill()
    g = cairo.RadialGradient(W / 2, H / 2, 200, W / 2, H / 2, W * 0.75)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.55); cr.set_source(g); cr.paint()


def path_pts(v, pts, f):
    seg = f * (len(pts) - 1); i = min(int(seg), len(pts) - 2); g = seg - i
    out = [v.xy(*p) for p in pts[:i + 1]]
    la = lerp(pts[i][0], pts[i + 1][0], g); lo = lerp(pts[i][1], pts[i + 1][1], g)
    out.append(v.xy(la, lo)); return out


def stroke_path(cr, ps, col, a, w=4, dash=None):
    cr.set_line_width(w); cr.set_source_rgba(*col, a)
    if dash: cr.set_dash(dash)
    cr.move_to(*ps[0])
    for q in ps[1:]: cr.line_to(*q)
    cr.stroke(); cr.set_dash([])


WIND = RNG.random((140, 3))


def scene_map(cr, t, part, t0, t1):
    v = VMAP; basemap_hi(cr, v)
    font(cr, 'Inter', 30, italic=True)
    x, y = v.xy(47.30, -85.55); text(cr, 'LAKE SUPERIOR', x, y, MUTED, 0.6, 'center', tracking=5)
    for nm, (la, lo), dx, dy, al in [('Whitefish Point', WFP, -22, 34, 'right'), ('Whitefish Bay', (46.50, -84.58), 0, 0, 'center')]:
        x, y = v.xy(la, lo); font(cr, 'Inter', 24, italic=True); text(cr, nm, x + dx, y + dy, MUTED, 0.85, al)
    # wind from the northwest
    ws = 1.0 if part != 'map3' else 0.5
    for (u, w_, z) in WIND:
        sx = (u * W + t * 90 * (0.6 + z)) % W; sy = (w_ * H + t * 60 * (0.6 + z)) % H
        cr.move_to(sx, sy); cr.line_to(sx + 26 + 30 * z, sy + 16 + 18 * z); cr.set_source_rgba(1, 1, 1, 0.08 * ws); cr.set_line_width(1.5); cr.stroke()
    ANDE_RUN = [ANDE_710, (46.95, -85.02), (46.78, -84.92), BAY]
    BACK = [BAY, (46.78, -84.93), (46.93, -85.02), SEARCH]
    if part == 'map1':
        a0, a1 = unit_time('map1:a'); b0, b1 = unit_time('map1:b')
        f = ease_in_out(min(1, (t - t0) / (a1 - t0 + 0.8)))
        ps = path_pts(v, ANDE_RUN, f); stroke_path(cr, ps, INK, 0.75, 4, [12, 8])
        x, y = ps[-1]; cr.new_sub_path(); cr.arc(x, y, 10, 0, 2 * math.pi); cr.set_source_rgba(*INK, 1); cr.fill()
        font(cr, 'Inter', 26, bold=True); text(cr, 'ARTHUR M. ANDERSON', x + 20, y - 18, INK, 1)
        u = ramp(t, b0 + 2.4, 1.2)
        if u > 0:  # the turn back out
            ps2 = path_pts(v, BACK, ease_in_out(u) * 0.55); stroke_path(cr, ps2, AMBER, 0.95, 5)
            x, y = ps2[-1]; cr.new_sub_path(); cr.arc(x, y, 8, 0, 2 * math.pi); cr.set_source_rgba(*AMBER, 1); cr.fill()
            font(cr, 'Inter', 28, bold=True); text(cr, 'BACK OUT TO SEARCH', x + 22, y + 10, AMBER, u)
        clock(cr, '9:00 PM' if t > b0 - 0.2 else '8:45 PM', '10 NOVEMBER 1975', 1.0)
    else:
        ps = [v.xy(*p) for p in ANDE_RUN]; stroke_path(cr, ps, INK, 0.25, 3, [10, 8])
        ps2 = [v.xy(*p) for p in BACK]; stroke_path(cr, ps2, AMBER, 0.6, 4)
        cx, cy = v.xy(*SEARCH)
        r = 115 + 6 * math.sin(t * 1.3)
        cr.new_sub_path(); cr.arc(cx, cy, r, 0, 2 * math.pi); cr.set_source_rgba(*AMBER, 0.10); cr.fill_preserve()
        cr.set_source_rgba(*AMBER, 0.55); cr.set_dash([10, 8]); cr.set_line_width(2.5); cr.stroke(); cr.set_dash([])
        font(cr, 'Inter', 26, bold=True); text(cr, 'SEARCH AREA', cx, cy - r - 18, AMBER, 0.95, 'center')
        x, y = v.xy(SEARCH[0] + 0.02, SEARCH[1] - 0.05)
        cr.new_sub_path(); cr.arc(x, y, 9, 0, 2 * math.pi); cr.set_source_rgba(*INK, 1); cr.fill()
        font(cr, 'Inter', 24, bold=True); text(cr, 'ANDERSON', x - 18, y - 18, INK, 1, 'right')
        if part == 'map2':
            a0, a1 = unit_time('map2:a'); b0, b1 = unit_time('map2:b')
            for i, (la, lo) in enumerate(ANCHORED):
                x, y = v.xy(la, lo)
                if i == FORD_I:
                    f = ease_in_out(ramp(t, b0 + 3.6, 3.0))
                    la2 = lerp(la, SEARCH[0] - 0.03, f); lo2 = lerp(lo, SEARCH[1] + 0.07, f); x, y = v.xy(la2, lo2)
                    al = 1.0
                    font(cr, 'Inter', 24, bold=True); text(cr, 'WILLIAM CLAY FORD', x - 18, y + 8, INK, ramp(t, b0 + 3.0, 0.6), 'right')
                else:
                    al = 1 - 0.75 * ramp(t, b0 + 2.6, 1.0)
                cr.new_sub_path(); cr.arc(x, y, 7, 0, 2 * math.pi); cr.set_source_rgba(*INK, al * ramp(t, b0, 0.6)); cr.fill()
            if t > b0:
                font(cr, 'Inter', 26, bold=True); x, y = v.xy(46.645, -84.60)
                text(cr, 'SEVEN SHIPS ASKED TO HELP', x, y, INK, ramp(t, b0 + 0.6, 0.6))
            clock(cr, '2:00 AM', '11 NOVEMBER 1975', 1.0)
        else:
            a0, a1 = unit_time('map3:a'); b0, b1 = unit_time('map3:b')
            for k, ((la, lo), lab, at) in enumerate([(BOAT1, '8:07 AM · PART OF A LIFEBOAT', a0 + 1.0), (BOAT2, 'JUST AFTER 9 · THE OTHER', a0 + 5.0)]):
                al = ramp(t, at, 0.6); x, y = v.xy(la, lo)
                cr.new_sub_path(); cr.arc(x, y, 12, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, al); cr.set_line_width(3); cr.stroke()
                font(cr, 'Inter', 24, bold=True); text(cr, lab, x + 24, y + 9, INK, al)
            clock(cr, '8:07 AM' if t < a0 + 5.0 else '9:05 AM', '11 NOVEMBER 1975', 1.0)
            d = ramp(t, b0 + 0.5, 3.0); cr.set_source_rgba(0, 0, 0, 0.75 * d); cr.paint()
    tag(cr, 'DRAWN MAP · POSITIONS APPROXIMATE', 60, H - 80)


# ---------------------------------------------------------------- Cooper's answer
def scene_radio(cr, t, t0, t1):
    cr.set_source_rgb(0.02, 0.03, 0.04); cr.paint()
    a, b = TL[[sc for _, _, _, sc in TL].index('radio') + 1][:2]
    font(cr, 'Inter', 26, bold=True); text(cr, 'COAST GUARD RADIO RECORDING · 10 NOVEMBER 1975, ABOUT 9 PM', W / 2, 250, AMBER, ramp(t, t0 + 0.2, 0.5), 'center', tracking=3)
    lines = ['"Oh God, I don\'t know.', 'That sea out there is tremendously large.', 'If you want me to, I can,', 'but I\'m not going to be making any time."']
    span = b - a
    for i, s in enumerate(lines):
        at = a + span * i / len(lines)
        al = ramp(t, at, 0.5)
        font(cr, 'Inter', 56 if i == 1 else 48, italic=True, bold=(i == 1))
        text(cr, s, W / 2, 420 + i * 92, INK if i == 1 else MUTED, al, 'center')
    font(cr, 'Inter', 30, bold=True); text(cr, 'CAPTAIN JESSE COOPER, ARTHUR M. ANDERSON', W / 2, 860, INK, ramp(t, a + 0.8, 0.6), 'center', tracking=2)
    tag(cr, 'FINISHED VIDEO: HIS REAL VOICE HERE · TRANSCRIPT: MICHIGAN PUBLIC', W - 60, H - 80, ramp(t, t0 + 0.6, 0.5), AMBER, 'right')


# ---------------------------------------------------------------- the 1975 photograph, old-film look
_PH = None


def film_photo(f, t):
    global _PH
    if _PH is None:
        im = Image.open(os.path.join(FOOT, 'photos/arthur-m-anderson-1.jpg')).convert('L')
        _PH = ImageOps.autocontrast(im, cutoff=1)
    s = lerp(1.0, 1.10, ease_out(f)); ph = int(H * 1.18 * s); pw = int(_PH.width * ph / _PH.height)
    fg = _PH.resize((pw, ph), Image.BILINEAR)
    weave = (math.sin(t * 13.1) * 1.5, math.sin(t * 9.7) * 1.2)
    canvas = Image.new('L', (W, H), 18)
    bg = _PH.resize((W, int(_PH.height * W / _PH.width))).crop((0, 400, W, 400 + H)).filter(ImageFilter.GaussianBlur(28))
    canvas.paste(ImageEnhance.Brightness(bg).enhance(0.35), (0, 0))
    canvas.paste(fg, (int(W / 2 - pw / 2 + weave[0]), int(H / 2 - ph / 2 - lerp(60, 140, f) + weave[1])))
    a = np.asarray(canvas, np.float32)
    rng = np.random.default_rng(int(t * FPS))
    a = a * (0.96 + 0.04 * math.sin(t * 31)) + rng.normal(0, 9, a.shape)
    yy, xx = np.mgrid[0:H, 0:W]; vig = 1 - 0.55 * (((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2) * 2.2
    a = (a * vig).clip(0, 255)
    rgb = np.stack([a * 1.0, a * 0.97, a * 0.90], -1).clip(0, 255).astype(np.uint8)
    for _ in range(int(rng.integers(0, 3))):   # dust
        x, y = rng.integers(0, W), rng.integers(0, H); rgb[max(0, y - 2):y + 2, max(0, x - 2):x + 2] = 230
    return rgb


def scene_photo(cr, t, t0, t1):
    f = (t - t0) / (t1 - t0)
    rgb = film_photo(f, t)
    bgra = np.dstack([rgb[..., 2], rgb[..., 1], rgb[..., 0], np.full((H, W), 255, np.uint8)]).copy()
    img = cairo.ImageSurface.create_for_data(bgra, cairo.FORMAT_ARGB32, W, H); _KEEP[1:] = [bgra]
    cr.set_source_surface(img, 0, 0); cr.paint()
    tag(cr, 'REAL PHOTO · THE ANDERSON BACK IN DULUTH, NOVEMBER 1975 · GARY TODD · CC0', 60, H - 80, ramp(t, t0 + 0.6, 0.6))


# ---------------------------------------------------------------- frame
def frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(surf)
    for key, t0, t1 in SCENES:
        if t0 <= t < t1 or (key == SCENES[-1][0] and t >= t0): break
    if key == 'radar1': radar(cr, t, 0)
    elif key == 'radar2': radar(cr, t, 1)
    elif key.startswith('doc'): scene_doc(cr, t, key, t0, t1)
    elif key.startswith('map'): scene_map(cr, t, key, t0, t1)
    elif key == 'radio': scene_radio(cr, t, t0, t1)
    else: scene_photo(cr, t, t0, t1)
    for _, c0, _ in SCENES[1:]:    # short dips to black between scenes
        d = abs(t - c0)
        if d < 0.22: cr.set_source_rgba(0, 0, 0, 1 - d / 0.22); cr.paint()
    if t < 0.6: cr.set_source_rgba(0, 0, 0, 1 - t / 0.6); cr.paint()
    if t > DUR - 1.0: cr.set_source_rgba(0, 0, 0, (t - (DUR - 1.0)) / 1.0); cr.paint()
    caption(cr, t)
    font(cr, 'Inter', 20, bold=True); sw = text_width(cr, 'SAMPLE · NARRATION NOT RECORDED YET', 2)
    rounded(cr, W - 60 - sw, 18, sw + 40, 46, 6); cr.set_source_rgba(0, 0, 0, 0.5); cr.fill()
    text(cr, 'SAMPLE · NARRATION NOT RECORDED YET', W - 40, 50, MUTED, 0.9, 'right', tracking=2)
    a = np.ndarray((H, W, 4), np.uint8, surf.get_data())
    return a[:, :, [2, 1, 0]].copy()


# ---------------------------------------------------------------- sound (all synthesised; no outside audio)
def sound(path):
    SR = 48000; n = int(DUR * SR); tt = np.arange(n) / SR; rng = np.random.default_rng(5)
    def span(key):
        xs = [(a, b) for k, a, b in SCENES if k.startswith(key)]
        return xs
    def env_for(keys, fade=0.6):
        e = np.zeros(n)
        for k, a, b in SCENES:
            if any(k.startswith(x) for x in keys):
                i0, i1 = int(a * SR), int(b * SR); e[i0:i1] = 1
        k = int(fade * SR); ker = np.ones(k) / k
        return np.convolve(e, ker, 'same')
    noise = rng.standard_normal(n)
    wind = np.convolve(noise, np.ones(300) / 300, 'same') * (0.7 + 0.3 * np.sin(2 * np.pi * 0.09 * tt) ** 2) * 4.0
    gust = np.convolve(rng.standard_normal(n), np.ones(60) / 60, 'same') * 0.6
    storm = (wind + gust) * env_for(['radar', 'map1', 'map2']) * 0.9
    drone = (0.5 * np.sin(2 * np.pi * 49 * tt) + 0.35 * np.sin(2 * np.pi * 73.4 * tt + 0.5 * np.sin(2 * np.pi * 0.05 * tt))) * 0.06
    room = np.convolve(rng.standard_normal(n), np.ones(40) / 40, 'same') * 0.25 * env_for(['doc'])   # quiet room tone under the pages
    mix = storm + drone + room
    # radar: a soft tick each sweep
    for k, a, b in SCENES:
        if k.startswith('radar'):
            for s in np.arange(a, b, 2.6):
                i = int(s * SR); m = np.arange(int(0.08 * SR))
                tick = np.sin(2 * np.pi * 1400 * m / SR) * np.exp(-m / (0.012 * SR)) * 0.10
                mix[i:i + len(m)] += tick[:max(0, min(len(m), n - i))]
    # VHF static under "She did not answer the radio"
    e0, e1 = unit_time('radar2:e'); i0, i1 = int((e0 - 0.3) * SR), int((e1 + 1.0) * SR)
    st = rng.standard_normal(i1 - i0); st = np.convolve(st, [1, -0.6], 'same') * 0.10
    st *= np.minimum(1, np.minimum(np.arange(len(st)) / (0.2 * SR), (len(st) - np.arange(len(st))) / (0.3 * SR)))
    mix[i0:i1] += st
    # a low hit and then near-silence after "the last transmission"
    for key in ('doc1:3', 'map3:b'):
        a, b = unit_time(key); i = int(b * SR); m = np.arange(int(3.0 * SR))
        hit = (np.sin(2 * np.pi * 36 * m / SR) + 0.3 * np.sin(2 * np.pi * 72 * m / SR)) * np.exp(-m / (0.9 * SR)) * 0.35
        mix[i:i + len(m)] += hit[:max(0, min(len(m), n - i))]
    # soft pad (D minor, add 9) under the photo
    a, b = [(x, y) for k, x, y in SCENES if k == 'photo'][0]
    i0 = int(a * SR); m = np.arange(n - i0); pad = np.zeros(len(m))
    for f0 in (146.8, 174.6, 220.0, 329.6):
        pad += np.sin(2 * np.pi * f0 * m / SR + 0.3 * np.sin(2 * np.pi * 0.2 * m / SR)) + 0.3 * np.sin(2 * np.pi * f0 * 2.003 * m / SR)
    pad *= np.minimum(1, m / (2.5 * SR)) * 0.025
    mix[i0:] += pad
    mix *= np.minimum(1, (n - np.arange(n)) / (1.0 * SR))
    mix = np.clip(mix * 0.5, -1, 1).astype(np.float32)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-',
                    '-af', 'lowpass=f=9000,loudnorm=I=-20:TP=-2', '-ar', str(SR), path], input=mix.tobytes(), check=True)


def main(out):
    wav = out + '.wav'; sound(wav)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', wav, '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
                          '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); os.remove(wav)
    print('wrote', out, '%.1f s' % DUR)


if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[2] == '--still':
        for t in sys.argv[3:]:
            Image.fromarray(frame(float(t))).save(sys.argv[1] % float(t), quality=85)
    else:
        main(sys.argv[1])
