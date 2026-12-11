"""A 40-second sample of the planned video 11 edit, built only from licensed material:
our own animated map, the public-domain 1975 Coast Guard radio recording, and CC0 photographs.
The narration is not recorded yet, so the lines it will say are shown as captions.

    python3 tools/edit/sample_v11.py OUT.mp4
"""
import math, os, subprocess, sys, json
import numpy as np
import cairo
from PIL import Image, ImageFilter, ImageEnhance

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
sys.path.insert(0, os.path.join(ROOT, 'tools/gfx'))
from style import W, H, INK, MUTED, AMBER, DIM, BG, font, text, text_width, ease_out, ease_in_out, ramp  # noqa: E402
import maps  # noqa: E402
from maps import View  # noqa: E402

FPS = 30
DUR = 40.0
FOOT = os.path.join(ROOT, 'video-11/footage')
RADIO = os.path.join(FOOT, 'audio/uscg-radio-1975-11-10.mp3')
RADIO_AT, RADIO_LEN = 1126.0, 6.5          # a stretch of that night's traffic (not a particular quote)
NAVY = (0.035, 0.06, 0.09)
PAPER = (0.93, 0.91, 0.87)

# Timeline (seconds)
A0, A1 = 0.0, 10.0     # map: the snow, 2:45 pm
B0, B1 = 10.0, 17.0    # the report quote
C0, C1 = 17.0, 23.5    # real radio
D0, D1 = 23.5, 31.5    # 1975 photo, Duluth
E0, E1 = 31.5, 37.5    # 2024 photo, Buffalo
F0, F1 = 37.5, 40.0    # chapter card

CAPTIONS = [  # (start, end, words): where the narration will sit
    (0.6, 4.4, 'At about a quarter to three that afternoon,'),
    (4.4, 7.8, 'it started to snow.'),
    (7.8, 9.9, 'The Fitzgerald was some sixteen miles ahead.'),
    (23.9, 27.4, 'Later that November,'),
    (27.4, 31.2, 'the Anderson was back in Duluth.'),
    (31.9, 35.0, 'The Anderson went back to work'),
    (35.0, 37.3, 'for almost fifty more years.'),
]


def lerp(a, b, f): return a + (b - a) * f


def rounded(cr, x, y, w, h, r):
    cr.new_sub_path()
    cr.arc(x + w - r, y + r, r, -math.pi / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi); cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    cr.close_path()


def tag(cr, s, x, y, alpha=1.0, color=INK):
    """Small boxed source label, as on every real photo and every drawing."""
    font(cr, 'Inter', 22, bold=True)
    w = text_width(cr, s, 1.5) + 28
    rounded(cr, x, y, w, 40, 6); cr.set_source_rgba(0, 0, 0, 0.62 * alpha); cr.fill()
    text(cr, s, x + 14, y + 28, color, alpha, tracking=1.5)


def caption(cr, t):
    for a, b, s in CAPTIONS:
        if a <= t < b:
            al = min(1, (t - a) / 0.18, (b - t) / 0.18)
            font(cr, 'Inter', 46, bold=True)
            w = text_width(cr, s)
            rounded(cr, W / 2 - w / 2 - 22, H - 168, w + 44, 70, 10)
            cr.set_source_rgba(0, 0, 0, 0.55 * al); cr.fill()
            text(cr, s, W / 2, H - 118, INK, al, 'center')


# ---------- A: the map ----------
# Positions along the route are approximate (the Coast Guard board found the logged positions too imprecise to
# reconstruct either track), so the map says so on screen.
FITZ = [(48.20, -87.20), (47.95, -86.55), (47.70, -86.05), (47.45, -85.65)]
ANDE = [(48.45, -88.10), (48.30, -87.60), (48.10, -87.05), (47.90, -86.55)]
V0, V1 = View(47.45, -86.3, 240), View(47.5, -86.25, 300)


def track(pts, f):
    seg = f * (len(pts) - 1); i = min(int(seg), len(pts) - 2); g = seg - i
    return lerp(pts[i][0], pts[i + 1][0], g), lerp(pts[i][1], pts[i + 1][1], g)


SNOW = np.random.default_rng(4).random((520, 3))


def scene_map(cr, t):
    f = (t - A0) / (A1 - A0)
    v = View.lerp(V0, V1, f)
    maps.basemap(cr, v, borders=False, labels=False)
    font(cr, 'Inter', 30, italic=True)
    x, y = v.xy(47.9, -88.2); text(cr, 'LAKE SUPERIOR', x, y, MUTED, 0.7, 'center', tracking=5)
    for name, la, lo, al in [('Michipicoten Island', 47.73, -85.75, 'left'), ('Caribou Island', 47.40, -85.83, 'right')]:
        x, y = v.xy(la, lo); font(cr, 'Inter', 22, italic=True)
        text(cr, name, x + (18 if al == 'left' else -24), y + (-14 if al == 'left' else 30), MUTED, 0.8, al)
    prog = ease_in_out(min(1, f * 1.15))
    for pts, col, name, lab_dy in [(FITZ, AMBER, 'EDMUND FITZGERALD', 48), (ANDE, INK, 'ARTHUR M. ANDERSON', -30)]:
        cr.set_line_width(3); cr.set_source_rgba(*col, 0.45); cr.set_dash([10, 8])
        p0 = v.xy(*pts[0]); cr.move_to(*p0)
        n = 40
        for k in range(1, n + 1):
            la, lo = track(pts, prog * k / n); cr.line_to(*v.xy(la, lo))
        cr.stroke(); cr.set_dash([])
        la, lo = track(pts, prog); x, y = v.xy(la, lo)
        vis = 1.0
        if col == AMBER and t > 5.2:          # lost from sight in the snow: becomes a radar blip
            vis = max(0.0, 1 - (t - 5.2) / 1.2)
            r = 14 + 26 * ((t * 0.9) % 1.0)
            cr.arc(x, y, r, 0, 2 * math.pi); cr.set_source_rgba(*AMBER, 0.55 * (1 - (t * 0.9) % 1.0)); cr.set_line_width(3); cr.stroke()
        cr.arc(x, y, 9, 0, 2 * math.pi); cr.set_source_rgba(*col, max(vis, 0.35)); cr.fill()
        font(cr, 'Inter', 24, bold=True); text(cr, name, x + 18, y + lab_dy, col, max(vis, 0.5), tracking=2)
    # snow
    s = ramp(t, 3.8, 1.6)
    if s > 0:
        for (u, w_, z) in SNOW:
            sx = (u * W + t * 40 * (0.4 + z)) % W; sy = (w_ * H + t * 140 * (0.5 + z)) % H
            cr.arc(sx, sy, 1.2 + 2.4 * z, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.55 * s * (0.4 + z)); cr.fill()
        cr.set_source_rgba(0.85, 0.88, 0.92, 0.10 * s); cr.paint()
    # clock and distance
    font(cr, 'JetBrains Mono', 54, bold=True)
    text(cr, '2:45 PM', 90, 140, INK, ramp(t, 0.3, 0.6))
    font(cr, 'Inter', 26); text(cr, '10 NOVEMBER 1975', 92, 182, MUTED, ramp(t, 0.5, 0.6), tracking=3)
    a = ramp(t, 7.6, 0.6)
    if a > 0:
        la, lo = track(FITZ, prog); x, y = v.xy(la, lo)
        font(cr, 'JetBrains Mono', 30, bold=True); text(cr, '16 MILES AHEAD', x + 22, y + 52, AMBER, a)
    tag(cr, 'DRAWN MAP · POSITIONS APPROXIMATE', 60, H - 80, ramp(t, 0.8, 0.6))


# ---------- B: the record ----------
def scene_quote(cr, t):
    cr.set_source_rgb(*NAVY); cr.paint()
    tt = t - B0
    font(cr, 'Inter', 26, bold=True); text(cr, 'FROM THE COAST GUARD MARINE BOARD REPORT, 1977', W / 2, 300, AMBER, ramp(tt, 0.2, 0.6), 'center', tracking=4)
    lines = [('"Oh, by the way, how are you making out', 1.0), ('with your problems?"', 1.0), ('"We are holding our own."', 3.2)]
    y = 430
    for s, at in lines:
        a = ramp(tt, at, 0.7)
        font(cr, 'Charter', 64 if 'holding' in s else 50, italic=True, bold='holding' in s)
        text(cr, s, W / 2, y + (30 if 'holding' in s else 0), PAPER if 'holding' in s else MUTED, a, 'center')
        y += 90 if 'holding' not in s else 0
    a = ramp(tt, 5.0, 0.8)
    cr.set_source_rgba(*AMBER, a); cr.rectangle(W / 2 - 60, 700, 120, 3); cr.fill()
    font(cr, 'Inter', 30); text(cr, 'This was the last transmission heard from the Fitzgerald.', W / 2, 770, INK, a, 'center')
    cr.set_source_rgba(0, 0, 0, max(0, 1 - tt / 0.5)); cr.paint()


# ---------- C: the real radio ----------
_WAVE = None


def radio_wave():
    global _WAVE
    if _WAVE is None:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(RADIO_AT), '-t', str(RADIO_LEN), '-i', RADIO, '-ac', '1', '-ar', '8000',
                              '-f', 'f32le', '-'], capture_output=True, check=True).stdout
        a = np.abs(np.frombuffer(raw, np.float32)); k = 8000 // FPS
        _WAVE = np.array([a[i:i + k].max() for i in range(0, len(a) - k, k)]); _WAVE /= _WAVE.max() + 1e-9
    return _WAVE


def scene_radio(cr, t):
    cr.set_source_rgb(0.02, 0.035, 0.05); cr.paint()
    tt = t - C0; w = radio_wave(); i = int(tt * FPS)
    n = 90
    for k in range(n):
        j = i - n + k
        amp = w[j] if 0 <= j < len(w) else 0
        x = W / 2 - n * 9 + k * 18; h = 8 + amp * 260
        cr.rectangle(x, H / 2 - h / 2 - 40, 10, h); cr.set_source_rgba(*AMBER, 0.25 + 0.75 * (k / n)); cr.fill()
    font(cr, 'Inter', 28, bold=True)
    text(cr, 'REAL RECORDING', W / 2, 220, AMBER, ramp(tt, 0.2, 0.5), 'center', tracking=6)
    font(cr, 'Inter', 34); text(cr, 'U.S. Coast Guard radio, the night of 10 November 1975', W / 2, 820, INK, ramp(tt, 0.4, 0.6), 'center')
    font(cr, 'Inter', 24); text(cr, 'Vincent Voice Library, Michigan State University · public domain', W / 2, 868, MUTED, ramp(tt, 0.6, 0.6), 'center')


# ---------- D/E: real photographs ----------
def load_photo(name):
    return Image.open(os.path.join(FOOT, 'photos', name)).convert('RGB')


PH1 = load_photo('arthur-m-anderson-1.jpg')                    # portrait, Duluth Nov 1975
PH2 = load_photo('arthur-m-anderson-in-buffalo-nov-2024.jpg')   # landscape, Buffalo Nov 2024


def portrait_frame(im, f):
    """Portrait photo in a 16:9 frame: blurred, darkened copy behind, the photo itself slowly pushing in."""
    bg = im.resize((W, int(im.height * W / im.width))).crop((0, 300, W, 300 + H)).filter(ImageFilter.GaussianBlur(30))
    bg = ImageEnhance.Brightness(bg).enhance(0.35)
    s = lerp(1.0, 1.08, ease_out(f)); ph = int(H * 0.92 * s); pw = int(im.width * ph / im.height)
    fg = im.resize((pw, ph), Image.LANCZOS)
    cy = lerp(0.0, -40, f)
    bg.paste(fg, (W // 2 - pw // 2, int(H / 2 - ph / 2 + cy)))
    return bg


def landscape_frame(im, f):
    s = lerp(1.18, 1.05, ease_in_out(f)); w = int(W * s); h = int(im.height * w / im.width)
    big = im.resize((w, max(h, int(H * s))), Image.LANCZOS)
    x = int(lerp(0, big.width - W, ease_in_out(f))); y = (big.height - H) // 2
    return big.crop((x, y, x + W, y + H))


def photo_overlays(cr, t, label, sub, t0):
    tt = t - t0
    tag(cr, label, 60, H - 80, ramp(tt, 0.5, 0.6))
    if sub:
        a = ramp(tt, 0.9, 0.7)
        font(cr, 'Inter', 32, bold=True); w = text_width(cr, sub, 1)
        rounded(cr, 44, 70, w + 40, 60, 8); cr.set_source_rgba(0, 0, 0, 0.6 * a); cr.fill()
        text(cr, sub, 64, 111, INK, a, tracking=1)


# ---------- F: chapter card ----------
def scene_chapter(cr, t):
    tt = t - F0
    im = landscape_frame(PH2, 1.0).filter(ImageFilter.GaussianBlur(18)); im = ImageEnhance.Brightness(im).enhance(0.28)
    arr = np.asarray(im, np.uint8)
    img = cairo.ImageSurface.create_for_data(np.dstack([arr[:, :, 2], arr[:, :, 1], arr[:, :, 0], np.full((H, W), 255, np.uint8)]).copy(), cairo.FORMAT_ARGB32, W, H)
    cr.set_source_surface(img, 0, 0); cr.paint()
    font(cr, 'JetBrains Mono', 28, bold=True); text(cr, 'PART 5', W / 2, 470, AMBER, ramp(tt, 0.1, 0.5), 'center', tracking=8)
    font(cr, 'Inter Display', 92, bold=True); text(cr, 'Fifty more years', W / 2, 580, INK, ramp(tt, 0.3, 0.6), 'center')
    cr.set_source_rgba(*AMBER, ramp(tt, 0.5, 0.6)); cr.rectangle(W / 2 - 60, 620, 120, 4); cr.fill()


def to_np(surface):
    buf = surface.get_data(); a = np.ndarray((H, W, 4), np.uint8, buf)
    return a[:, :, [2, 1, 0]].copy()


def frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(surf)
    if t < A1:
        scene_map(cr, t)
    elif t < B1:
        scene_quote(cr, t)
    elif t < C1:
        scene_radio(cr, t)
    elif t < E1:
        if t < D1:
            im = portrait_frame(PH1, (t - D0) / (D1 - D0)); label = 'REAL PHOTO · DULUTH, NOVEMBER 1975 · GARY TODD · CC0'
            sub = 'Back in port, after the search'; t0 = D0
        else:
            im = landscape_frame(PH2, (t - E0) / (E1 - E0)); label = 'REAL PHOTO · BUFFALO, NOVEMBER 2024 · WSROWER · CC0'
            sub = 'Her last season before the lay-up'; t0 = E0
        arr = np.asarray(im, np.uint8)
        img = cairo.ImageSurface.create_for_data(np.dstack([arr[:, :, 2], arr[:, :, 1], arr[:, :, 0], np.full((H, W), 255, np.uint8)]).copy(),
                                                 cairo.FORMAT_ARGB32, W, H)
        cr.set_source_surface(img, 0, 0); cr.paint()
        g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgba(0, 0, 0, 0, 0.45); g.add_color_stop_rgba(0.3, 0, 0, 0, 0)
        g.add_color_stop_rgba(0.75, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.55); cr.set_source(g); cr.paint()
        photo_overlays(cr, t, label, sub, t0)
    else:
        cr.set_source_rgb(*NAVY); cr.paint(); scene_chapter(cr, t)
    # cuts: quick dips between scenes, a white flash-cut into the 1975 photo (the match cut)
    for c in (A1, B1, E1):
        d = abs(t - c)
        if d < 0.25: cr.set_source_rgba(0, 0, 0, 1 - d / 0.25); cr.paint()
    if 0 <= t - D0 < 0.35: cr.set_source_rgba(1, 1, 1, 0.6 * (1 - (t - D0) / 0.35)); cr.paint()
    if t > DUR - 0.8: cr.set_source_rgba(0, 0, 0, (t - (DUR - 0.8)) / 0.8); cr.paint()
    caption(cr, t)
    font(cr, 'Inter', 20, bold=True); sw = text_width(cr, 'SAMPLE · NARRATION NOT RECORDED YET', 2)
    rounded(cr, W - 60 - sw, 18, sw + 40, 46, 6); cr.set_source_rgba(0, 0, 0, 0.5); cr.fill()
    text(cr, 'SAMPLE · NARRATION NOT RECORDED YET', W - 40, 50, MUTED, 0.9, 'right', tracking=2)
    return to_np(surf)


def sound(path):
    """Synthesised wind and low drone, a soft hit on the match cut, and the real radio, mixed to about -16 LUFS."""
    SR = 48000; n = int(DUR * SR); tt = np.arange(n) / SR
    rng = np.random.default_rng(7)
    wind = np.convolve(rng.standard_normal(n), np.ones(400) / 400, 'same')
    wind *= 0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * tt) ** 2
    drone = 0.5 * np.sin(2 * np.pi * 55 * tt) + 0.3 * np.sin(2 * np.pi * 82.4 * tt + 0.7 * np.sin(2 * np.pi * 0.07 * tt))
    env = np.ones(n)
    env[int(C0 * SR):int(C1 * SR)] = 0.15          # duck under the real recording
    bed = (wind * 3.0 * np.clip(1.2 - tt / A1, 0.35, 1.0) + drone * 0.05) * env
    hit_t = int(D0 * SR); k = np.arange(int(2.2 * SR))
    hit = np.sin(2 * np.pi * 41 * k / SR) * np.exp(-k / (0.5 * SR)) * 0.6
    bed[hit_t:hit_t + len(hit)] += hit[:max(0, min(len(hit), n - hit_t))]
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(RADIO_AT), '-t', str(RADIO_LEN), '-i', RADIO, '-ac', '1', '-ar', str(SR),
                          '-af', 'highpass=f=250,lowpass=f=3400,loudnorm=I=-18', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    r = np.frombuffer(raw, np.float32)
    s0 = int(C0 * SR); r = r[:n - s0] * np.minimum(1, np.minimum(np.arange(len(r[:n - s0])) / (0.3 * SR), (len(r[:n - s0]) - np.arange(len(r[:n - s0]))) / (0.3 * SR)))
    mix = bed * 0.08; mix[s0:s0 + len(r)] += r * 0.9
    mix *= np.minimum(1, (n - np.arange(n)) / (0.8 * SR))
    mix = np.clip(mix, -1, 1).astype(np.float32)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'loudnorm=I=-16:TP=-1.5',
                    '-ar', str(SR), path], input=mix.tobytes(), check=True)


def main(out):
    wav = out + '.wav'; sound(wav)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', wav, '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
                          '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); os.remove(wav)
    print('wrote', out)


if __name__ == '__main__':
    main(sys.argv[1])
