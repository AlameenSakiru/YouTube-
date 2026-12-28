"""Assemble a video from the voiceover, the Flow images and the graphics.

VIDEO=video-02 python3 build.py ...   (default video-01). Per-video settings (pauses, name captions,
reuse crops, subtitle spellings, graphics set) live in VIDEO/edit_config.py.

python3 build.py plan              work out final timings (pauses, gaps, end card) -> build/timeline.json
python3 build.py images [N..]      render image shots (motion, name and place captions)
python3 build.py graphics          render graphics clips at their final lengths
python3 build.py audio             voice track with pauses, levelled to -14 LUFS
python3 build.py subs              subtitles (.srt) with correct spellings
python3 build.py video [OUT] [--to SECONDS]   join everything into the final file
"""
import sys, os, json, re, subprocess, hashlib, math
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
VIDEO = os.environ.get('VIDEO', 'video-01')
V = os.path.join(ROOT, VIDEO)
V1 = os.path.join(ROOT, 'video-01')
BUILD = os.environ.get('BUILD_DIR', os.path.join(V, 'build'))
GFX = os.path.join(ROOT, 'tools', 'gfx')
sys.path.insert(0, GFX)
W, H, FPS, SR = 1920, 1080, 30, 48000
GAP = 0.6          # silence between sections
CARD_LEAD = 0.0    # seconds a chapter card is shown before the voice of its section starts (needs a larger GAP)
END_CARD = 16.0    # seconds the end card stays up (YouTube end screens need 5 to 20)
END_DELAY = 0.0    # > 0: the last shot (the end card) starts this many seconds after the last word, whatever its cue says
CHANNEL = os.environ.get('CHANNEL_NAME', 'Great Lakes Files')  # shown in the corner of the whole video

# dramatic pauses: (section, words that end the line, extra seconds)
PAUSES = [
    (1, 'was a wet shoe', 0.6), (1, 'coming over his foot', 0.8), (1, 'on a lake', 0.6),
    (3, 'they went back', 0.5),
    (4, 'with four words', 0.6), (4, 'dozens down at montrose', 1.0),
    (5, 'then she disappeared', 0.8), (5, 'he was forty nine', 1.0),
    (6, 'never heard of', 0.5), (6, 'meteo tsunami', 0.8),
    (8, 'and it bounced', 0.6),
    (9, 'nobody was hurt', 1.2),
    (10, 'then the water', 1.0),
    (11, 'go up', 0.8),
    (12, 'didn\'t even get that', 0.8),
]

LOWER_THIRDS = {  # image number -> (title, subtitle)
    2: ('Herbert Riederer', 'State conservation officer, 24'),
    17: ('Joseph Pecararo', 'Lifeguard captain, 24'),
    18: ('North Avenue Beach', 'Chicago'),
    28: ('Montrose Harbor', 'Chicago'),
    41: ('Michigan City, Indiana', '8:10 a.m.'),
}

# reuse shots: description keyword -> (focus x, focus y, zoom start, zoom end)
REUSE_FOCUS = [
    ('fisherman being given', (0.66, 0.50, 1.45, 1.55)), ('closer crop of the wet shoe', (0.40, 0.55, 1.40, 1.55)),
    ('wide crop of the calm lake', (0.50, 0.55, 1.12, 1.04)), ('push-in on the calm', (0.56, 0.78, 1.20, 1.40)),
    ('officer with his ticket', (0.32, 0.45, 1.55, 1.65)), ('push-in on the swell', (0.48, 0.55, 1.10, 1.35)),
    ('the calm lake again', (0.40, 0.60, 1.25, 1.15)), ('dark storm line', (0.50, 0.35, 1.35, 1.45)),
    ('officers clearing', (0.30, 0.42, 1.45, 1.55)), ('surge over the breakwater', (0.70, 0.55, 1.35, 1.45)),
    ('calm lake under a bright', (0.50, 0.50, 1.25, 1.35)), ('beach with dunes', (0.30, 0.55, 1.35, 1.25)),
    ('storm moving away', (0.55, 0.40, 1.30, 1.40)), ('hurrying off the pier', (0.45, 0.50, 1.30, 1.40)),
    ('walking back out', (0.50, 0.50, 1.30, 1.40)), ('wet shoe again', (0.40, 0.55, 1.20, 1.35)),
]


def toks(s):
    return re.sub(r"[^a-z' ]", ' ', s.lower().replace('-', ' ')).split()


def load_audio(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def silences(a, thresh_db=-38, min_len=0.08):
    hop = int(SR * 0.01); n = len(a) // hop
    rms = np.sqrt(np.mean(a[:n * hop].reshape(n, hop) ** 2, axis=1) + 1e-12)
    quiet = 20 * np.log10(rms) < thresh_db
    out = []; s = None
    for i, q in enumerate(list(quiet) + [False]):
        if q and s is None: s = i
        if not q and s is not None:
            if (i - s) * 0.01 >= min_len: out.append((s * 0.01, i * 0.01))
            s = None
    return out


# ---------------------------------------------------------------------------- plan
def n_sections():
    d = json.load(open(os.path.join(V, 'voiceover-sections.json')))
    return len(d['sections'] if isinstance(d, dict) else d)


def plan():
    shots = json.load(open(os.path.join(V, 'edit-plan.json')))
    al = json.load(open(os.path.join(V, 'voice', 'word-timings.json')))
    os.makedirs(BUILD, exist_ok=True)
    sections = []
    T = 0.35  # voice starts just after the first picture
    for sec in range(1, n_sections() + 1):
        a = load_audio(os.path.join(V, 'voice', '%02d.mp3' % sec))
        words, starts = al[str(sec)]['words'], al[str(sec)]['start']
        sil = silences(a)
        inserts = []
        for s_, phrase, extra in PAUSES:
            if s_ != sec: continue
            p = toks(phrase); k = None
            for i in range(len(words) - len(p) + 1):
                if words[i:i + len(p)] == p: k = i + len(p); break
            assert k is not None, (sec, phrase)
            target = starts[k] if k < len(starts) else len(a) / SR
            cands = [((s0 + s1) / 2, s0, s1) for s0, s1 in sil if s1 > target - 0.9 and s0 < target + 0.3]
            if not cands:
                at = len(a) / SR if k >= len(starts) else target - 0.1
            else:
                at = min(cands, key=lambda c: abs(c[0] - (target - 0.12)))[0]
            inserts.append((at, extra, k))
        inserts.sort()
        dur = len(a) / SR + sum(e for _, e, _ in inserts)
        sections.append(dict(sec=sec, start=T, raw=len(a) / SR, dur=dur, inserts=inserts))
        T += dur + GAP
    total_voice_end = sections[-1]['start'] + sections[-1]['dur']

    seq = []
    for s in shots:
        g = dict(s)
        g['T'] = 0.0 if (s['sec'] == 1 and s['t'] == 0) else shift(sections, s['sec'], s['t'], s['word'])
        seq.append(g)
    if CARD_LEAD:                                          # a card between the sections, drawn by the graphics kit ('card; n=2')
        for s in sections[1:]: seq.append(dict(sec=s['sec'], kind='G', style='-', cue='', desc='card; n=%d' % s['sec'], gid='G9%02d' % s['sec'], word=0, t=0.0, T=s['start'] - CARD_LEAD))
    if END_DELAY: seq[-1 if not CARD_LEAD else len(shots) - 1]['T'] = total_voice_end + END_DELAY
    seq.sort(key=lambda g: g['T'])
    end_T = max(total_voice_end + 1.0, seq[-1]['T'] + END_CARD)
    for a_, b_ in zip(seq, seq[1:]):
        a_['F0'] = round(a_['T'] * FPS); a_['F1'] = round(b_['T'] * FPS)
    seq[-1]['F0'] = round(seq[-1]['T'] * FPS); seq[-1]['F1'] = round(end_T * FPS)
    for g in seq:
        g['n'] = g['F1'] - g['F0']; g['dur_final'] = g['n'] / FPS
    json.dump(dict(sections=sections, shots=seq, end=end_T), open(os.path.join(BUILD, 'timeline.json'), 'w'), indent=1)
    print('length %d:%02d, %d shots, shortest %.1fs, longest %.1fs' % (end_T // 60, end_T % 60, len(seq),
          min(g['dur_final'] for g in seq), max(g['dur_final'] for g in seq)))


def shift(sections, sec, t, word):
    """Where a moment in a section lands once the pauses are added. Pauses before this word push it later."""
    s = sections[sec - 1]
    before = [(at, e) for at, e, k in s['inserts'] if k <= word]
    if before: t = max(t, max(at for at, _ in before))
    return s['start'] + t + sum(e for _, e in before)


def timeline():
    return json.load(open(os.path.join(BUILD, 'timeline.json')))


# ---------------------------------------------------------------------------- image shots
_VIG = None


def vignette():
    global _VIG
    if _VIG is None:
        y, x = np.mgrid[0:H, 0:W]
        r = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
        _VIG = (1 - (0.16 if GRADE == 'bright' else 0.28) * np.clip(r - 0.55, 0, 1) ** 1.5)[..., None].astype(np.float32)
    return _VIG


def overlay(lines_fn):
    """Render a transparent cairo overlay to an RGBA float array."""
    import cairo
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
    lines_fn(cr)
    s.flush()
    buf = np.ndarray((H, W, 4), np.uint8, s.get_data()).astype(np.float32) / 255
    rgb = buf[:, :, 2::-1]; alpha = buf[:, :, 3:4]
    return rgb, alpha  # premultiplied


def watermark_png(path):
    """The channel name, small, in the bottom-right corner, readable on bright skies too."""
    import cairo
    from style import font, text, text_width, AMBER, TEXT
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
    font(cr, TEXT, 24, bold=True)
    label = CHANNEL.upper(); tr = 4
    w = text_width(cr, label, tr); x = W - 48 - w; y = H - 40
    for dx, dy, al in ((2, 2, 0.45), (1, 1, 0.45)):
        text(cr, label, x + dx, y + dy, (0, 0, 0), al, tracking=tr)
    cr.set_source_rgba(*AMBER, 0.85); cr.rectangle(x - 18, y - 19, 5, 22); cr.fill()
    text(cr, label, x, y, (1, 1, 1), 0.72, tracking=tr)
    s.write_to_png(path)


def watermark_casefile(path):
    """Video 3: the channel name top right in mono, with a small sonar ring."""
    import cairo, math
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
    cr.select_font_face('JetBrains Mono', 0, 1); cr.set_font_size(22)
    label = CHANNEL.upper(); w = cr.text_extents(label).x_advance + 2 * len(label)
    x = W - 128 - w; y = 92 if WM_POS == 'top' else H - 70
    x0 = x
    cr.set_source_rgba(0, 0, 0, 0.45)                       # shadow, spaced exactly like the letters
    for ch in label:
        cr.move_to(x + 2, y + 2); cr.show_text(ch); x += cr.text_extents(ch).x_advance + 2
    x = x0; cr.set_source_rgba(1, 1, 1, 0.82)
    for ch in label:
        cr.move_to(x, y); cr.show_text(ch); x += cr.text_extents(ch).x_advance + 2
    cx = W - 128 - w - 26
    cr.set_source_rgba(*ACC, 0.9); cr.arc(cx, y - 8, 6, 0, 2 * math.pi); cr.fill()
    cr.set_line_width(2); cr.arc(cx, y - 8, 12, 0, 2 * math.pi); cr.stroke()
    s.write_to_png(path)


def lower_third(title, sub):
    from style import font, text, INK, MUTED, AMBER, BG, DISPLAY, TEXT
    def draw(cr):
        cr.set_source_rgba(*BG, 0.72); cr.rectangle(0, H - 250, 900, 150); cr.fill()
        cr.set_source_rgba(*AMBER, 1); cr.rectangle(0, H - 250, 10, 150); cr.fill()
        font(cr, DISPLAY, 56, bold=True); text(cr, title, 70, H - 172, INK, 1)
        font(cr, TEXT, 34); text(cr, sub, 72, H - 124, MUTED, 1)
    return overlay(draw)


def lower_third_casefile(title, sub):
    import cairo
    def draw(cr):
        g = cairo.LinearGradient(0, H - 330, 0, H); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0.02, 0.03, 0.75)
        cr.set_source(g); cr.rectangle(0, H - 330, 1100, 330); cr.fill()
        cr.select_font_face('JetBrains Mono', 0, 1); cr.set_font_size(24); cr.set_source_rgba(0.37, 0.83, 0.82, 0.95)
        cr.move_to(92, H - 214); cr.show_text(sub.upper())
        cr.select_font_face('Inter Display Black', 0, 0); cr.set_font_size(58); cr.set_source_rgba(0.95, 0.97, 0.96, 1)
        cr.move_to(88, H - 150); cr.show_text(title)
        cr.set_source_rgba(1.0, 0.54, 0.24, 1); cr.rectangle(92, H - 128, 140, 6); cr.fill()
    return overlay(draw)


def lower_third_top(title, sub):
    import cairo
    def draw(cr):
        g = cairo.LinearGradient(0, 0, 1100, 0); g.add_color_stop_rgba(0, 0, 0.02, 0.03, 0.72); g.add_color_stop_rgba(1, 0, 0.02, 0.03, 0)
        cr.set_source(g); cr.rectangle(0, 92, 1100, 170); cr.fill()
        cr.select_font_face('JetBrains Mono', 0, 1); cr.set_font_size(24); cr.set_source_rgba(*ACC2, 0.95)
        cr.move_to(92, 146); cr.show_text(sub.upper())
        cr.select_font_face('Inter Display Black', 0, 0); cr.set_font_size(58); cr.set_source_rgba(0.96, 0.97, 0.97, 1)
        cr.move_to(88, 212); cr.show_text(title)
        cr.set_source_rgba(*ACC, 1); cr.rectangle(92, 232, 140, 6); cr.fill()
    return overlay(draw)


def chapter_overlay(sec, title):
    import cairo
    def draw(cr):
        g = cairo.LinearGradient(0, 0, 0, 330); g.add_color_stop_rgba(0, 0, 0.02, 0.03, 0.7); g.add_color_stop_rgba(1, 0, 0, 0, 0)
        cr.set_source(g); cr.rectangle(0, 0, W, 330); cr.fill()
        cr.select_font_face('JetBrains Mono', 0, 1); cr.set_font_size(26); cr.set_source_rgba(*ACC, 1)
        cr.move_to(96, 128); cr.show_text('PART %02d' % sec)
        cr.set_source_rgba(*ACC2, 0.8); cr.rectangle(96, 146, 60, 3); cr.fill()
        cr.select_font_face('Inter Display Black', 0, 0); cr.set_font_size(76); cr.set_source_rgba(0.95, 0.97, 0.96, 1)
        cr.move_to(92, 228); cr.show_text(title.upper())
    return overlay(draw)


def watermark_log(path):
    """Video 9 (dive log): the channel name top left in serif italic, with a short yellow rule."""
    import cairo
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
    cr.select_font_face('Caladea', 1, 1); cr.set_font_size(30)
    for dx, al in ((2, 0.5), (0, 0.8)):
        cr.set_source_rgba(0, 0, 0, al) if dx else cr.set_source_rgba(1, 1, 1, al)
        cr.move_to(108 + dx, 118 + dx); cr.show_text(CHANNEL)
    w = cr.text_extents(CHANNEL).x_advance
    cr.set_source_rgba(*ACC, 0.9); cr.rectangle(110, 132, min(w, 90), 3); cr.fill()
    s.write_to_png(path)


def lower_third_log(title, sub):
    """Video 9: a small source tag bottom left (PHOTOGRAPH: NASA, ILLUSTRATION)."""
    import cairo
    def draw(cr):
        g = cairo.LinearGradient(0, H, 0, H - 260); g.add_color_stop_rgba(0, 0.01, 0.03, 0.04, 0.7); g.add_color_stop_rgba(1, 0, 0, 0, 0)
        cr.set_source(g); cr.rectangle(0, H - 260, 1120, 260); cr.fill()
        cr.set_source_rgba(*ACC, 1); cr.rectangle(108, H - 168, 12, 12); cr.fill()
        cr.select_font_face('JetBrains Mono', 0, 1); cr.set_font_size(28); cr.set_source_rgba(*ACC, 1)
        cr.move_to(134, H - 156); cr.show_text(title.upper())
        cr.select_font_face('Caladea', 1, 0); cr.set_font_size(34); cr.set_source_rgba(0.93, 0.96, 0.97, 0.95)
        cr.move_to(108, H - 108); cr.show_text(sub)
    return overlay(draw)


def chapter_overlay_log(sec, title):
    """Video 9: the chapter as a dive-log entry, bottom left: LOG 03 and the title in serif."""
    import cairo
    def draw(cr):
        g = cairo.LinearGradient(0, H, 0, H - 400); g.add_color_stop_rgba(0, 0.01, 0.03, 0.04, 0.78); g.add_color_stop_rgba(1, 0, 0, 0, 0)
        cr.set_source(g); cr.rectangle(0, H - 400, W, 400); cr.fill()
        cr.select_font_face('JetBrains Mono', 0, 1); cr.set_font_size(26); cr.set_source_rgba(*ACC, 1)
        cr.move_to(110, H - 236); cr.show_text('LOG %02d' % sec)
        cr.rectangle(110, H - 220, 64, 3); cr.fill()
        cr.select_font_face('Caladea', 0, 1); cr.set_font_size(84); cr.set_source_rgba(0.95, 0.97, 0.98, 1)
        cr.move_to(104, H - 130); cr.show_text(title)
    return overlay(draw)


def watermark_survey(path):
    """Video 10 (survey chart): the channel name top right in light caps, with a small sonar ping."""
    import cairo, math
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
    cr.select_font_face('Inter Display Light', 0, 0); cr.set_font_size(28)
    label = CHANNEL.upper(); tr = 5
    w = sum(cr.text_extents(ch).x_advance for ch in label) + tr * (len(label) - 1)
    x0 = W - 112 - w; y = 112
    for dx, col in ((2, (0, 0, 0, 0.5)), (0, (1, 1, 1, 0.82))):
        cr.set_source_rgba(*col); x = x0
        for ch in label:
            cr.move_to(x + dx, y + dx); cr.show_text(ch); x += cr.text_extents(ch).x_advance + tr
    cx, cy = x0 - 30, y - 10
    cr.set_source_rgba(*ACC, 0.95); cr.arc(cx, cy, 5, 0, 2 * math.pi); cr.fill()
    cr.set_line_width(2); cr.arc(cx, cy, 13, -0.9, 0.9); cr.stroke(); cr.arc(cx, cy, 13, math.pi - 0.9, math.pi + 0.9); cr.stroke()
    s.write_to_png(path)


def lower_third_survey(title, sub):
    """Video 10: a source tag bottom right, like a chart's source note: ILLUSTRATION over a short line of text."""
    import cairo
    def draw(cr):
        g = cairo.LinearGradient(W, H, W - 300, H - 300); g.add_color_stop_rgba(0, 0.02, 0.05, 0.08, 0.72); g.add_color_stop_rgba(1, 0, 0, 0, 0)
        cr.set_source(g); cr.rectangle(W - 1120, H - 260, 1120, 260); cr.fill()
        cr.select_font_face('Bitstream Charter', 1, 0); cr.set_font_size(34)
        sw = cr.text_extents(sub).x_advance
        cr.set_source_rgba(0, 0, 0, 0.5); cr.move_to(W - 110 - sw + 2, H - 106); cr.show_text(sub)
        cr.set_source_rgba(0.94, 0.95, 0.95, 0.96); cr.move_to(W - 110 - sw, H - 108); cr.show_text(sub)
        cr.select_font_face('JetBrains Mono', 0, 1); cr.set_font_size(26)
        lab = title.upper(); tr = 3
        lw = sum(cr.text_extents(ch).x_advance for ch in lab) + tr * (len(lab) - 1)
        x = W - 110 - lw; cr.set_source_rgba(*ACC, 1)
        for ch in lab:
            cr.move_to(x, H - 158); cr.show_text(ch); x += cr.text_extents(ch).x_advance + tr
        cr.set_line_width(2); cr.move_to(W - 110 - lw - 70, H - 167); cr.line_to(W - 110 - lw - 18, H - 167); cr.stroke()
    return overlay(draw)


def chapter_overlay_record(sec, title):
    """Video 11 (the record): the chapter low in the middle, PART 03 OF 10 in amber mono over heavy capitals."""
    import cairo
    def draw(cr):
        g = cairo.LinearGradient(0, H, 0, H - 400); g.add_color_stop_rgba(0, 0.01, 0.02, 0.03, 0.80); g.add_color_stop_rgba(1, 0, 0, 0, 0)
        cr.set_source(g); cr.rectangle(0, H - 400, W, 400); cr.fill()
        cr.select_font_face('JetBrains Mono', 0, 1); cr.set_font_size(24)
        lab = 'PART %02d OF 10' % sec; tr = 4
        lw = sum(cr.text_extents(ch).x_advance for ch in lab) + tr * (len(lab) - 1)
        x = W / 2 - lw / 2; cr.set_source_rgba(*ACC, 1)
        for ch in lab:
            cr.move_to(x, H - 250); cr.show_text(ch); x += cr.text_extents(ch).x_advance + tr
        cr.select_font_face('Inter Display ExtraBold', 0, 0); cr.set_font_size(78)
        t_ = title.upper(); tw = cr.text_extents(t_).x_advance
        cr.set_source_rgba(0, 0, 0, 0.5); cr.move_to(W / 2 - tw / 2 + 2, H - 148); cr.show_text(t_)
        cr.set_source_rgba(0.95, 0.94, 0.91, 1); cr.move_to(W / 2 - tw / 2, H - 150); cr.show_text(t_)
        cr.set_source_rgba(*ACC, 1); cr.rectangle(W / 2 - 40, H - 118, 80, 4); cr.fill()
    return overlay(draw)


def lower_third_record(title, sub):
    """Video 11: the same small source tag as the graphics, bottom left: ILLUSTRATION · FROM VIDEO 3."""
    import cairo
    def draw(cr):
        s_ = (title + ' · ' + sub).upper() if sub else title.upper()
        cr.select_font_face('Inter', 0, 1); cr.set_font_size(22); tr = 1.5
        w = sum(cr.text_extents(ch).x_advance for ch in s_) + tr * (len(s_) - 1) + 28
        x, y, r = 60, H - 260 + 180, 6
        cr.new_sub_path(); cr.arc(x + w - r, y + r, r, -1.5708, 0); cr.arc(x + w - r, y + 40 - r, r, 0, 1.5708)
        cr.arc(x + r, y + 40 - r, r, 1.5708, 3.1416); cr.arc(x + r, y + r, r, 3.1416, 4.7124); cr.close_path()
        cr.set_source_rgba(0, 0, 0, 0.62); cr.fill()
        cr.set_source_rgba(0.93, 0.91, 0.87, 1); xx = x + 14
        for ch in s_:
            cr.move_to(xx, y + 28); cr.show_text(ch); xx += cr.text_extents(ch).x_advance + tr
    return overlay(draw)


def watermark_record(path):
    """Video 11: the channel name top right in small heavy capitals, with an amber dot."""
    import cairo, math
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
    cr.select_font_face('Inter Display SemiBold', 0, 0); cr.set_font_size(24)
    label = CHANNEL.upper(); tr = 4
    w = sum(cr.text_extents(ch).x_advance for ch in label) + tr * (len(label) - 1)
    x0 = W - 90 - w; y = 84
    for dx, col in ((2, (0, 0, 0, 0.5)), (0, (1, 1, 1, 0.8))):
        cr.set_source_rgba(*col); x = x0
        for ch in label:
            cr.move_to(x + dx, y + dx); cr.show_text(ch); x += cr.text_extents(ch).x_advance + tr
    cr.set_source_rgba(*ACC, 0.95); cr.arc(x0 - 22, y - 8, 6, 0, 2 * math.pi); cr.fill()
    s.write_to_png(path)


def chapter_overlay_morgue(sec, title):
    """Video 12 (the morgue): the chapter as a newspaper banner across the top: a paper strip, double rules, the title in
    a heavy news serif and a typed dateline under it. CHAPTERS values may carry a dateline after a '|'."""
    import cairo
    title, _, dateline = title.partition('|')
    def draw(cr):
        cr.set_source_rgba(0.93, 0.905, 0.84, 0.94); cr.rectangle(0, 0, W, 230); cr.fill()
        cr.set_source_rgba(0, 0, 0, 0.25); cr.rectangle(0, 230, W, 6); cr.fill()
        ink = (0.10, 0.09, 0.08)
        for y, w_ in ((38, 3), (45, 1.2), (196, 1.2), (203, 3)):
            cr.set_source_rgba(*ink, 1); cr.set_line_width(w_); cr.move_to(120, y); cr.line_to(W - 120, y); cr.stroke()
        cr.select_font_face('Liberation Serif', 0, 1); cr.set_font_size(84)
        t_ = title.upper(); tw = cr.text_extents(t_).x_advance
        cr.set_source_rgba(*ink, 1); cr.move_to(W / 2 - tw / 2, 132); cr.show_text(t_)
        if dateline:
            cr.select_font_face('Courier 10 Pitch', 0, 1); cr.set_font_size(26)
            dw = cr.text_extents(dateline).x_advance
            cr.set_source_rgba(0.74, 0.12, 0.09, 1); cr.move_to(W / 2 - dw / 2, 176); cr.show_text(dateline)
    return overlay(draw)


def watermark_morgue(path):
    """Video 12: the channel name typed on a small paper slip, bottom right."""
    import cairo
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
    cr.select_font_face('Courier 10 Pitch', 0, 1); cr.set_font_size(22)
    label = CHANNEL.upper(); w = cr.text_extents(label).x_advance + 30
    x, y = W - 56 - w, H - 84
    cr.set_source_rgba(0, 0, 0, 0.30); cr.rectangle(x + 4, y + 5, w, 40); cr.fill()
    cr.set_source_rgba(0.95, 0.93, 0.86, 0.92); cr.rectangle(x, y, w, 40); cr.fill()
    cr.set_source_rgba(0.10, 0.09, 0.08, 1); cr.move_to(x + 15, y + 27); cr.show_text(label)
    s.write_to_png(path)


def chapter_overlay_recon(sec, title):
    """Video 13 (the reconstruction): a dark band across the top, the chapter number small, the title in Inter, a
    letter-spaced dateline under it. CHAPTERS values may carry a dateline after a '|'."""
    import cairo
    title, _, dateline = title.partition('|')
    def draw(cr):
        y0 = RECON_Y; bh = 250 + y0
        g = cairo.LinearGradient(0, 0, 0, bh); g.add_color_stop_rgba(0, *RECON_BAND, 0.92)
        if y0: g.add_color_stop_rgba(0.72, *RECON_BAND, 0.62)   # keeps the dateline readable on bright skies
        g.add_color_stop_rgba(1, *RECON_BAND, 0)
        cr.set_source(g); cr.rectangle(0, 0, W, bh); cr.fill()
        cr.select_font_face('Inter', 0, 1); cr.set_font_size(18)
        lab = 'CHAPTER %d' % (sec - 1)
        x = 120
        for ch in lab:
            cr.set_source_rgba(*RECON_ACCENT, 1); cr.move_to(x, 92 + y0); cr.show_text(ch); x += cr.text_extents(ch).x_advance + 3
        cr.set_font_size(64); cr.set_source_rgba(0.91, 0.93, 0.93, 1); cr.move_to(118, 160 + y0); cr.show_text(title)
        if dateline:
            cr.set_font_size(18); x = 122
            for ch in dateline:
                cr.set_source_rgba(*RECON_DATE, 1); cr.move_to(x, 200 + y0); cr.show_text(ch); x += cr.text_extents(ch).x_advance + 2.6
    return overlay(draw)


def chapter_overlay_ballot(sec, title):
    """Video 15 (the ballot, cinematic): a dark fade across the top, PART 03 in red, the title in Charter bold,
    a letter-spaced line under it. CHAPTERS values may carry a line after a '|'."""
    import cairo
    title, _, sub = title.partition('|')
    def draw(cr):
        g = cairo.LinearGradient(0, 0, 0, 330); g.add_color_stop_rgba(0, 0.043, 0.075, 0.09, 0.9)
        g.add_color_stop_rgba(0.7, 0.043, 0.075, 0.09, 0.55); g.add_color_stop_rgba(1, 0.043, 0.075, 0.09, 0)
        cr.set_source(g); cr.rectangle(0, 0, W, 330); cr.fill()
        cr.select_font_face('JetBrains Mono', 0, 1); cr.set_font_size(20); xx = 120
        for ch in 'PART %02d' % (sec - 1):
            cr.set_source_rgba(0.878, 0.333, 0.231, 1); cr.move_to(xx, 104); cr.show_text(ch); xx += cr.text_extents(ch).x_advance + 3
        cr.select_font_face('Bitstream Charter', 0, 1); cr.set_font_size(68); cr.set_source_rgba(0.894, 0.925, 0.933, 1)
        cr.move_to(116, 180); cr.show_text(title)
        cr.set_source_rgba(0.878, 0.333, 0.231, 1); cr.rectangle(120, 204, 64, 4); cr.fill()
        if sub:
            cr.select_font_face('Inter', 0, 1); cr.set_font_size(18); xx = 120
            for ch in sub:
                cr.set_source_rgba(0.663, 0.737, 0.757, 1); cr.move_to(xx, 244); cr.show_text(ch); xx += cr.text_extents(ch).x_advance + 2.6
    return overlay(draw)


def watermark_ballot(path):
    """Video 15: the channel name, letter-spaced, small and misty, bottom right."""
    import cairo
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
    cr.select_font_face('Inter', 0, 1); cr.set_font_size(15)
    label = CHANNEL.upper(); w = sum(cr.text_extents(c).x_advance + 2.6 for c in label)
    x = W - 56 - w; y = H - 44
    cr.set_source_rgba(0.043, 0.075, 0.09, 0.55); cr.rectangle(x - 12, y - 22, w + 24, 34); cr.fill()
    for c in label:
        cr.set_source_rgba(0.85, 0.89, 0.9, 0.85); cr.move_to(x, y); cr.show_text(c); x += cr.text_extents(c).x_advance + 2.6
    s.write_to_png(path)


def watermark_recon(path):
    """Video 13: the channel name, letter-spaced, small and light, bottom right."""
    import cairo
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
    cr.select_font_face('Inter', 0, 1); cr.set_font_size(15)
    label = CHANNEL.upper(); w = sum(cr.text_extents(c).x_advance + 2.6 for c in label)
    x = W - 56 - w; y = H - 44
    cr.set_source_rgba(*RECON_BAND, 0.55); cr.rectangle(x - 12, y - 22, w + 24, 34); cr.fill()
    for c in label:
        cr.set_source_rgba(0.75, 0.78, 0.81, 0.85); cr.move_to(x, y); cr.show_text(c); x += cr.text_extents(c).x_advance + 2.6
    s.write_to_png(path)


def chapter_overlay_survey(sec, title):
    """Video 10: the chapter low in the middle, over a sounding line with depth ticks: CHART 03 OF 12."""
    import cairo
    def draw(cr):
        g = cairo.LinearGradient(0, H, 0, H - 400); g.add_color_stop_rgba(0, 0.02, 0.05, 0.08, 0.78); g.add_color_stop_rgba(1, 0, 0, 0, 0)
        cr.set_source(g); cr.rectangle(0, H - 400, W, 400); cr.fill()
        cr.select_font_face('JetBrains Mono', 0, 1); cr.set_font_size(24)
        lab = 'CHART %02d OF 12' % sec; tr = 4
        lw = sum(cr.text_extents(ch).x_advance for ch in lab) + tr * (len(lab) - 1)
        x = W / 2 - lw / 2; cr.set_source_rgba(*ACC, 1)
        for ch in lab:
            cr.move_to(x, H - 250); cr.show_text(ch); x += cr.text_extents(ch).x_advance + tr
        cr.select_font_face('Inter Display Light', 0, 0); cr.set_font_size(88)
        tw = cr.text_extents(title).x_advance
        cr.set_source_rgba(0, 0, 0, 0.45); cr.move_to(W / 2 - tw / 2 + 2, H - 148); cr.show_text(title)
        cr.set_source_rgba(0.95, 0.96, 0.96, 1); cr.move_to(W / 2 - tw / 2, H - 150); cr.show_text(title)
        L = max(tw, 520) / 2 + 60; y = H - 112
        cr.set_source_rgba(*ACC2, 0.75); cr.set_line_width(2); cr.move_to(W / 2 - L, y); cr.line_to(W / 2 + L, y); cr.stroke()
        k = 0
        xx = W / 2 - L
        while xx <= W / 2 + L + 0.1:
            h_ = 14 if k % 5 == 0 else 7
            cr.move_to(xx, y); cr.line_to(xx, y + h_); cr.stroke(); xx += 24; k += 1
        cr.set_source_rgba(*ACC, 1); cr.arc(W / 2, y, 6, 0, 6.2832); cr.fill()
    return overlay(draw)


_GRAIN_IMG = None


def grade(a, i):
    """Video 3 look: cool blue-green shadows, warm highlights, gentle contrast, moving film grain."""
    global _GRAIN_IMG
    x = a / 255.0
    lum = (x[..., :1] * 0.3 + x[..., 1:2] * 0.59 + x[..., 2:] * 0.11)
    sh = np.clip(1 - lum * 1.8, 0, 1); hi = np.clip((lum - 0.55) * 2.2, 0, 1)
    x = x + sh * np.array([-0.018, 0.010, 0.022], np.float32) + hi * np.array([0.03, 0.012, -0.02], np.float32)
    x = np.clip((x - 0.5) * 1.06 + 0.5, 0, 1)
    if _GRAIN_IMG is None:
        rng = np.random.default_rng(11)
        _GRAIN_IMG = [rng.normal(0, 1, (H, W, 1)).astype(np.float32) for _ in range(6)]
    return np.clip(x * 255 + _GRAIN_IMG[i % 6] * 3.5, 0, 255)


_LUT = None


def grade_bright(a, i):
    """Video 4 look: lighter mid-tones, a little more colour and contrast, fine grain."""
    global _LUT, _GRAIN_IMG
    if _LUT is None:
        x = np.arange(256, dtype=np.float32) / 255
        y = x ** 0.92
        y = y + 0.06 * np.sin(np.pi * (y - 0.5)) * (1 - np.abs(2 * y - 1))   # gentle S-curve
        _LUT = np.clip(y * 255, 0, 255).astype(np.float32)
    lum = a[..., :1] * 0.3 + a[..., 1:2] * 0.59 + a[..., 2:] * 0.11
    a = lum + (a - lum) * 1.14
    a = _LUT[np.clip(a, 0, 255).astype(np.uint8)]
    if _GRAIN_IMG is None:
        rng = np.random.default_rng(11)
        _GRAIN_IMG = [rng.normal(0, 1, (H, W, 1)).astype(np.float32) for _ in range(6)]
    return np.clip(a + _GRAIN_IMG[i % 6] * 2.0, 0, 255)


def motion(g):
    """(focus x, focus y, zoom0, zoom1) for a shot."""
    if g['kind'] == 'R' or re.match(r'V\d$', g['kind']):
        for key, m in REUSE_FOCUS:
            if key in g['desc'].lower(): return m
        return (0.5, 0.5, 1.30, 1.40)
    h = int(hashlib.md5(str(g['img']).encode()).hexdigest(), 16)
    zin = h % 2 == 0
    z = (0.08 + min(g['dur_final'], 12) * 0.008) if GRADE == 'bright' else (0.06 + min(g['dur_final'], 12) * 0.006)
    fx = 0.5 + ((h >> 3) % 7 - 3) * 0.015; fy = 0.5 + ((h >> 6) % 5 - 2) * 0.012
    return (fx, fy, 1.0 if zin else 1.0 + z, 1.0 + z if zin else 1.0)


def load_image(n, src=None):
    src = src or V
    cf = os.path.join(src, 'images', 'crops.json')
    crops = json.load(open(cf)) if os.path.exists(cf) else {}
    im = Image.open(os.path.join(src, 'images', '%03d.jpg' % n)).convert('RGB')
    if '%03d' % n in crops: im = im.crop(tuple(crops['%03d' % n]))
    w, h = im.size
    if w / h > 16 / 9: nw = int(h * 16 / 9); im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    else: nh = int(w * 9 / 16); im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
    im = im.resize((2560, 1440), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 55, 2))
    return im


def image_producer(g):
    """f(i) -> frame i of an image shot (float RGB array), i may run past the shot for dissolves."""
    src = os.path.join(ROOT, 'video-%02d' % int(g['kind'][1])) if re.match(r'V\d$', g['kind']) else None
    im = load_image(g['img'], src); sw, sh = im.size
    fx, fy, z0, z1 = motion(g)
    vig = vignette(); n = g['n']
    def f(i):
        fl = i / max(n - 1, 1)
        fs = fl * fl * (3 - 2 * fl) * 0.5 + fl * 0.5 if fl <= 1 else fl
        z = z0 + (z1 - z0) * fs
        cw, ch = sw / z, sh / z
        cx = min(max(fx * sw, cw / 2), sw - cw / 2); cy = min(max(fy * sh, ch / 2), sh - ch / 2)
        fr = im.transform((W, H), Image.EXTENT, (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2), Image.BILINEAR)
        a = np.asarray(fr, np.float32) * vig
        if GRADE == 'bright': a = grade_bright(a, i)
        elif FORMAT in ('casefile', 'log', 'survey', 'record'): a = grade(a, i)
        if g.get('cue') in BW_CUES:
            lum = a[..., :1] * 0.3 + a[..., 1:2] * 0.59 + a[..., 2:] * 0.11
            a = np.repeat(lum, 3, axis=2) * np.array([1.0, 0.98, 0.93], np.float32)
        return a
    return f


def graphic_producer(g):
    import render as R
    d = g['dur_final']
    fn = lambda i: R.frame(g['gid'], i / FPS, d, i).astype(np.float32)
    fn.raw = lambda i: R.frame(g['gid'], i / FPS, d, i)          # untouched bytes: for frames with nothing on top
    return fn


def producer(g):
    return graphic_producer(g) if g['kind'] == 'G' else image_producer(g)


_OVL = None


def phrase_time(tl, al, sec, phrase):
    w = al[str(sec)]['words']; p = toks(phrase)
    for k in range(len(w) - len(p) + 1):
        if w[k:k + len(p)] == p:
            return shift(tl['sections'], sec, al[str(sec)]['start'][k], k)
    raise KeyError((sec, phrase))


def overlays_for():
    """(captions, depth meter) for this video, or None where switched off."""
    global _OVL
    if _OVL is not None: return _OVL
    import overlays as O
    tl = timeline(); al = json.load(open(os.path.join(V, 'voice', 'word-timings.json')))
    cap = dep = None
    end_T = tl['shots'][-1]['T']
    if CAPTIONS:
        secs = json.load(open(os.path.join(V, 'voiceover-sections.json')))
        secs = secs['sections'] if isinstance(secs, dict) else secs
        words = O.caption_words(tl, secs, al, shift, DISPLAY)
        cap = O.Captions(O.caption_chunks(words), hide=[(end_T - 0.1, 1e9)])
    if DEPTH_KEYS:
        keys = [(phrase_time(tl, al, s_, ph), d_, r_) for s_, ph, d_, r_ in DEPTH_KEYS]
        a = phrase_time(tl, al, *DEPTH_SHOW[0]) - 0.2; b = phrase_time(tl, al, *DEPTH_SHOW[1])
        hide = []
        seq = tl['shots']
        for k, g in enumerate(seq):
            if g.get('gid') in DEPTH_HIDE:
                hide.append((g['T'], seq[k + 1]['T'] if k + 1 < len(seq) else 1e9))
        dep = O.Depth(keys, a, b, max_depth=DEPTH_MAX, hide=hide)
    _OVL = (cap, dep)
    return _OVL


def render_shot(job):
    g, prev = job
    out = os.path.join(BUILD, 'clips', 'S%04d.mp4' % g['F0'])
    if os.path.exists(out) and os.path.getsize(out) > 1000: return out
    cur = producer(g); n = g['n']
    pf = producer(prev) if (prev is not None and XFADE > 0) else None
    k = int(XFADE * FPS) if pf else 0
    lt = None
    key = g['img'] if g['kind'] == 'F' and g.get('img') in LOWER_THIRDS else g.get('cue') if g.get('cue') in LOWER_THIRDS else None
    LT_Y = (40, 300) if LT_POS == 'top' else (H - 340, H - 90)
    LT_X = slice(W - 1120, W) if FORMAT == 'survey' else slice(0, 1120)
    if FORMAT == 'record': LT_Y = (H - 260, H)
    if key is not None and g['kind'] != 'G':
        lt = (lower_third_record if FORMAT == 'record' else lower_third_survey if FORMAT == 'survey' else lower_third_log if FORMAT == 'log' else lower_third_top if LT_POS == 'top'
              else lower_third_casefile if FORMAT == 'casefile' else lower_third)(*LOWER_THIRDS[key])
        lt = (lt[0][LT_Y[0]:LT_Y[1], LT_X], lt[1][LT_Y[0]:LT_Y[1], LT_X])
    lt0 = 4.0 if (g.get('chapter') and (LT_POS == 'top' or FORMAT in ('log', 'survey', 'record'))) else 0.6
    cap, dep = overlays_for() if (CAPTIONS or DEPTH_KEYS) else (None, None)
    T0 = g['F0'] / FPS
    ch = None
    if g.get('chapter'):
        if FORMAT == 'morgue':
            ch = chapter_overlay_morgue(g['sec'], g['chapter']); ch = (ch[0][:340], ch[1][:340])
        elif FORMAT == 'reconstruction':
            ch = chapter_overlay_recon(g['sec'], g['chapter']); ch = (ch[0][:340], ch[1][:340])
        elif FORMAT == 'ballot':
            ch = chapter_overlay_ballot(g['sec'], g['chapter']); ch = (ch[0][:340], ch[1][:340])
        elif FORMAT in ('log', 'survey', 'record'):
            ch = (chapter_overlay_record if FORMAT == 'record' else chapter_overlay_survey if FORMAT == 'survey' else chapter_overlay_log)(g['sec'], g['chapter'])
            ch = (ch[0][H - 400:], ch[1][H - 400:])
        else:
            ch = chapter_overlay(g['sec'], g['chapter']); ch = (ch[0][:340], ch[1][:340])
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', os.environ.get('CLIP_PRESET', 'medium'), '-crf', os.environ.get('CLIP_CRF', '18'), '-pix_fmt', 'yuv420p', out],
                         stdin=subprocess.PIPE)
    raw = getattr(cur, 'raw', None) if lt is None and cap is None and dep is None and g['F0'] != 0 and not g.get('last') else None
    for i in range(n):
        t = i / FPS
        if raw is not None and i >= k and (ch is None or t > 4): p.stdin.write(np.ascontiguousarray(raw(i)).data); continue
        a = cur(i)
        if lt is not None:
            al = min(1, max(0, (t - lt0) / 0.4)) * min(1, max(0, (min(g['dur_final'], lt0 + 4.9) - t) / 0.4))
            if al > 0:
                r = a[LT_Y[0]:LT_Y[1], LT_X] / 255
                a[LT_Y[0]:LT_Y[1], LT_X] = (r * (1 - lt[1] * al) + lt[0] * al) * 255
        if ch is not None:
            al = min(1, max(0, (t - 0.35) / 0.4)) * min(1, max(0, (min(g['dur_final'] - 0.3, 3.6) - t) / 0.4))
            if al > 0:
                cy = slice(H - 400, H) if FORMAT in ('log', 'survey', 'record') else slice(0, 340)
                r = a[cy] / 255
                a[cy] = (r * (1 - ch[1] * al) + ch[0] * al) * 255
        if i < k:
            w = (i + 1) / (k + 1); w = w * w * (3 - 2 * w)
            a = pf(prev['n'] + i) * (1 - w) + a * w
        if cap is not None or dep is not None:
            import overlays as O
            T = T0 + t
            if cap is not None and cap.at(T) is not None:
                a = O.composite(a, [cap.draw], T, (0, H - 262, W, H))
            if dep is not None and dep.alpha(T) > 0:
                a = O.composite(a, [dep.draw], T, (W - 230, 190, W - 20, 810))
        if g['F0'] == 0: a = a * min(1, i / (0.5 * FPS))
        if g.get('last'): a = a * min(1, (n - 1 - i) / (1.2 * FPS))
        p.stdin.write(np.clip(a, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
    return out


def render_image_shot(g):
    return render_shot((g, None))


def images(only=None):
    tl = timeline(); os.makedirs(os.path.join(BUILD, 'clips'), exist_ok=True)
    jobs = [g for g in tl['shots'] if g['kind'] != 'G' and (not only or g.get('img') in only)]
    if only:
        for g in jobs:
            out = os.path.join(BUILD, 'clips', 'S%04d.mp4' % g['F0'])
            if os.path.exists(out): os.remove(out)
    with Pool(4) as pool:
        for k, out in enumerate(pool.imap_unordered(render_image_shot, jobs)):
            if k % 10 == 0: print('image clips', k + 1, '/', len(jobs), flush=True)


def refade_one(job):
    """Only the fade at the start of a finished clip is drawn again (the shot before it has changed)."""
    g, prev = job; out = os.path.join(BUILD, 'clips', 'S%04d.mp4' % g['F0']); new = out[:-4] + '.new.mp4'; k = int(XFADE * FPS); cur, pf = producer(g), producer(prev); n = g['n']
    d = subprocess.Popen(['ffmpeg', '-v', 'error', '-threads', '1', '-i', out, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-pix_fmt', 'yuv420p', new], stdin=subprocess.PIPE)
    for i in range(n):
        b = d.stdout.read(W * H * 3); assert len(b) == W * H * 3, (g['gid'], i)
        if i < k: w = (i + 1) / (k + 1); w = w * w * (3 - 2 * w); b = np.clip(pf(prev['n'] + i) * (1 - w) + cur(i) * w, 0, 255).astype(np.uint8).tobytes()
        p.stdin.write(b)
    p.stdin.close(); p.wait(); d.stdout.close(); d.wait(); os.replace(new, out); return out


def refade(names):
    """refade G10 G11 ...: after a change of the shots before them, without rendering these again."""
    seq = timeline()['shots']; jobs = [(g, seq[k - 1]) for k, g in enumerate(seq) if k and g.get('gid') in names]
    with Pool(int(os.environ.get('JOBS', '4'))) as pool:
        for k, out in enumerate(pool.imap_unordered(refade_one, jobs)):
            if k % 10 == 0: print('fades', k + 1, '/', len(jobs), flush=True)


def shots(only=None):
    """Render every shot (images and graphics) with dissolves from the shot before."""
    tl = timeline(); os.makedirs(os.path.join(BUILD, 'clips'), exist_ok=True)
    seq = tl['shots']
    first = {}
    for g in seq:
        if g['kind'] != 'G' or FORMAT in ('record', 'morgue', 'reconstruction', 'ballot'): first.setdefault(g['sec'], g['F0'])
    jobs = []
    for k, g in enumerate(seq):
        g = dict(g)
        if first.get(g['sec']) == g['F0'] and g['sec'] in CHAPTERS and g['sec'] not in CHAPTER_SKIP and (g['kind'] != 'G' or FORMAT in ('record', 'morgue', 'reconstruction', 'ballot')):
            g['chapter'] = CHAPTERS[g['sec']]
        g['last'] = k == len(seq) - 1
        prev = seq[k - 1] if k > 0 else None
        if only and g['F0'] not in only and g.get('gid') not in only and g.get('img') not in only: continue
        if only:
            out = os.path.join(BUILD, 'clips', 'S%04d.mp4' % g['F0'])
            if os.path.exists(out): os.remove(out)
        jobs.append((g, prev))
    with Pool(int(os.environ.get('JOBS', '4'))) as pool:
        for k, out in enumerate(pool.imap_unordered(render_shot, jobs)):
            if k % 10 == 0: print('shots', k + 1, '/', len(jobs), flush=True)


# ---------------------------------------------------------------------------- graphics
def render_graphic(g):
    out = os.path.join(BUILD, 'clips', 'S%04d.mp4' % g['F0'])
    if os.path.exists(out) and os.path.getsize(out) > 1000: return out
    import render as R
    d = g['dur_final']; last = g is None
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', out],
                         stdin=subprocess.PIPE)
    for i in range(g['n']):
        fr = R.frame(g['gid'], i / FPS, d, i)
        if g.get('last'):
            fade = min(1, (g['n'] - 1 - i) / (1.2 * FPS)); fr = (fr * fade).astype(np.uint8)
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()
    return out


def graphics():
    tl = timeline(); os.makedirs(os.path.join(BUILD, 'clips'), exist_ok=True)
    jobs = [g for g in tl['shots'] if g['kind'] == 'G']
    jobs[-1]['last'] = tl['shots'][-1]['F0'] == jobs[-1]['F0']
    with Pool(4) as pool:
        for k, out in enumerate(pool.imap_unordered(render_graphic, jobs)):
            if k % 10 == 0: print('graphic clips', k + 1, '/', len(jobs), flush=True)


# ---------------------------------------------------------------------------- audio
def audio():
    tl = timeline()
    total = np.zeros(int(tl['end'] * SR) + SR, np.float32)
    for s in tl['sections']:
        a = load_audio(os.path.join(V, 'voice', '%02d.mp3' % s['sec']))
        pieces, last = [], 0
        for at, extra, _ in s['inserts']:
            k = int(at * SR); pieces += [a[last:k], np.zeros(int(extra * SR), np.float32)]; last = k
        pieces.append(a[last:])
        b = np.concatenate(pieces)
        o = int(s['start'] * SR); total[o:o + len(b)] += b
    total = total[:int(tl['end'] * SR)]
    fade = int(1.2 * SR); total[-fade:] *= np.linspace(1, 0, fade)
    raw = os.path.join(BUILD, 'voice-raw.wav'); out = os.path.join(BUILD, 'voice.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', raw], input=total.tobytes())
    m = subprocess.run(['ffmpeg', '-hide_banner', '-i', raw, '-af', 'loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    js = json.loads(m[m.rindex('{'):m.rindex('}') + 1])
    af = ('loudnorm=I=-14:TP=-1.0:LRA=11:measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:'
          'measured_thresh={input_thresh}:offset={target_offset}:linear=true').format(**js)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', af + ',aresample=48000', '-ac', '2', out])
    print('audio', out)


# ---------------------------------------------------------------------------- subtitles
DISPLAY = [
    ('saysh', 'seiche'), ('Saysh', 'Seiche'), ('meteo-tsunamis', 'meteotsunamis'), ('meteo-tsunami', 'meteotsunami'),
    ('Meteo-tsunami', 'Meteotsunami'), ('Noah', 'NOAA'),
    ('June twenty-sixth, nineteen fifty-four', 'June 26, 1954'), ('July sixth, nineteen fifty-four', 'July 6, 1954'),
    ('July fourth, nineteen twenty-nine', 'July 4, 1929'), ('July fourth, two thousand three', 'July 4, 2003'),
    ('April, twenty eighteen', 'April 2018'), ('June, twenty twenty-five', 'June 2025'),
    ('Nineteen twenty-nine. Nineteen fifty-four. Two thousand three.', '1929. 1954. 2003.'),
    ('nineteen fifty-four', '1954'), ('Nineteen fifty-four', '1954'), ('twenty sixteen', '2016'),
    ('three hundred and seven miles', '307 miles'), ('one hundred and six', '106'), ('twelve hundred feet', '1,200 feet'),
    ('forty-five inch', '45-inch'), ('Twelve million', '12 million'), ('Seven thirty.', '7:30.'), ('Ten past eight.', '8:10.'),
    ('Nine thirty.', '9:30.'), ('sixty miles an hour', '60 miles an hour'),
]


# per-video settings override the video 1 defaults above
GFX_SET = 'video1'
PALETTE = None
FORMAT = 'classic'      # 'casefile' (video 3): dissolves, chapter titles, new captions, grade, grain, sound bed
XFADE = 0.0             # seconds of dissolve between shots
CHAPTERS = {}           # section -> chapter title shown over its first picture
CHAPTER_SKIP = set()
GRADE = 'moody'         # 'bright' (video 4): lighter, cleaner, more colour
CAPTIONS = False        # burned-in word-by-word captions
LT_POS = 'bottom'       # where name captions go: 'bottom' or 'top'
WM_POS = 'bottom'       # where the channel name goes
ACC, ACC2 = (1.0, 0.54, 0.24), (0.37, 0.83, 0.82)
DEPTH_KEYS = []         # depth meter: (section, phrase, feet, seconds)
DEPTH_SHOW = None
DEPTH_HIDE = set()
DEPTH_MAX = 295
SOUND = None
AMB_RULES = {}          # per-video ambience: style -> [(keywords or None, (wind, waves, rumble)), ...]
BW_CUES = set()         # reused pictures shown in black and white, by cue
RECON_ACCENT = (1.0, 0.29, 0.2)   # 'reconstruction' chapter number colour (video 13: signal red)
RECON_BAND = (0.07, 0.08, 0.09)   # 'reconstruction' chapter band and watermark ground (video 13: graphite)
RECON_DATE = (0.61, 0.64, 0.68)   # 'reconstruction' dateline colour
RECON_Y = 0                       # 'reconstruction' chapter text moved down by this many pixels (clears a source tag above it)
_cfg = os.path.join(V, 'edit_config.py')
if os.path.exists(_cfg):
    exec(open(_cfg).read())
os.environ['GFX_SET'] = GFX_SET
if PALETTE:
    import style, palettes
    palettes.apply(PALETTE)


def subs():
    tl = timeline(); al = json.load(open(os.path.join(V, 'voice', 'word-timings.json')))
    secs = json.load(open(os.path.join(V, 'voiceover-sections.json')))
    secs = secs['sections'] if isinstance(secs, dict) else secs
    def disp(s):
        for a, b in sorted(DISPLAY, key=lambda r: -len(r[0])):
            s = re.sub(r'(?<![\w-])' + re.escape(a) + r'(?![\w-])', b, s, flags=re.I)
        return s.replace('...', '\u2026')
    cues = []
    for s in tl['sections']:
        sec = s['sec']; starts = al[str(sec)]['start']
        text_ = ' '.join(secs[sec - 1]['paras'])
        sents = re.findall(r'[^.?!]+(?:\.\.\.|[.?!]+)["\u201d]?\s*', text_ + ' ')
        merged = []   # an initial or a short title is not a sentence end: "the G. L. Newman", "the U.S. side", "St. Ignace"
        for se in sents:
            if merged and re.search(r'(?:^|[\s.])(?:[A-Z]|St|Mr|Mrs|Dr|Capt|Lt|No)\.\s*$', merged[-1]): merged[-1] += se
            else: merged.append(se)
        sents = merged
        k = 0
        for se in sents:
            se = se.strip()
            # a long sentence is split at its commas into lines of up to 84 characters;
            # each line starts on its own first word (19 Dec 2026: a 7-second cap on the whole
            # sentence used to squeeze long sentences, so the lines ran ahead of the voice)
            parts = re.split(r'(?<=,) ', se) if len(disp(se)) > 84 else [se]
            groups, cur = [], []
            for p_ in parts:
                if cur and len(disp(' '.join(cur + [p_]))) > 84: groups.append(cur); cur = [p_]
                else: cur.append(p_)
            groups.append(cur)
            off = k
            for g in groups:
                txt = ' '.join(g)
                t0 = starts[min(off, len(starts) - 1)]
                cues.append([shift(tl['sections'], sec, t0, off), disp(txt), sec])
                off += len(toks(txt))
            k += len(toks(se))
    last = tl['sections'][-1]
    for i, c in enumerate(cues):
        # the last line: at least until the voice stops (video 14's last line runs past the end-card start + 4 s)
        nxt = cues[i + 1][0] if i + 1 < len(cues) else max(tl['end'] - END_CARD + 4, last['start'] + last['dur'] + 0.3)
        c.append(max(min(nxt - 0.05, c[0] + 7.0), c[0] + 0.6))
        if i + 1 < len(cues) and cues[i + 1][0] < c[3] + 0.02: cues[i + 1][0] = c[3] + 0.02   # never overlap
    def fmt(x):
        ms = int(round(x * 1000)); return '%02d:%02d:%02d,%03d' % (ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000)
    lines = ['%d\n%s --> %s\n%s\n' % (i + 1, fmt(T0), fmt(T1), txt) for i, (T0, txt, sec, T1) in enumerate(cues)]
    out = os.path.join(V, 'subtitles-en.srt'); open(out, 'w').write('\n'.join(lines))
    print('subtitles', len(cues), 'cues ->', out)


# ---------------------------------------------------------------------------- final
def video(out, to=None):
    tl = timeline()
    lst = os.path.join(BUILD, 'concat.txt')
    with open(lst, 'w') as f:
        for g in tl['shots']:
            if to and g['T'] >= to: break
            f.write("file '%s'\n" % os.path.join(BUILD, 'clips', 'S%04d.mp4' % g['F0']))
    vid = os.path.join(BUILD, 'video-only.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', vid], check=True)
    wm = os.path.join(BUILD, 'watermark.png'); (watermark_recon if FORMAT == 'reconstruction' else watermark_ballot if FORMAT == 'ballot' else watermark_morgue if FORMAT == 'morgue' else watermark_record if FORMAT == 'record' else watermark_survey if FORMAT == 'survey' else watermark_log if FORMAT == 'log'
                                              else watermark_casefile if FORMAT == 'casefile' else watermark_png)(wm)
    aud = os.path.join(BUILD, 'mix.wav') if os.path.exists(os.path.join(BUILD, 'mix.wav')) else os.path.join(BUILD, 'voice.wav')
    end_card_start = tl['shots'][-1]['T']
    cmd = ['ffmpeg', '-v', 'error', '-y', '-i', vid, '-i', wm, '-i', aud,
           '-filter_complex', "[0:v][1:v]overlay=0:0:enable='lt(t,%.2f)'[v]" % end_card_start,
           '-map', '[v]', '-map', '2:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
           '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart']
    if to: cmd += ['-t', str(to)]
    subprocess.run(cmd + [out], check=True)
    print('wrote', out)


if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'plan': plan()
    elif m == 'images': images([int(x) for x in sys.argv[2:]] or None)
    elif m == 'graphics': graphics()
    elif m == 'refade': refade(set(sys.argv[2:]))
    elif m == 'shots': shots(set(x if x.startswith('G') else int(x) for x in sys.argv[2:]) or None)
    elif m == 'sound':
        import sound
        tl_ = timeline(); al_ = json.load(open(os.path.join(V, 'voice', 'word-timings.json')))
        depth_T = [phrase_time(tl_, al_, s_, ph) for s_, ph, _, _ in DEPTH_KEYS]
        sound.AMB_RULES = AMB_RULES
        sound.make(tl_, V, BUILD, SOUND, depth_T)
    elif m == 'audio': audio()
    elif m == 'subs': subs()
    elif m == 'video':
        to = None; args = sys.argv[2:]
        if '--to' in args: i = args.index('--to'); to = float(args[i + 1]); args = args[:i] + args[i + 2:]
        video(args[0] if args else os.path.join(V, VIDEO + '.mp4'), to)
