"""Last Sounding house style: palette, fonts, paper, frame and text helpers.

Used by make_maps.py, make_cards.py and make_motion.py. Everything is drawn
here from scratch; no GLF assets. Fonts are SIL Open Font License copies in
channel-2/branding/fonts/.
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(HERE, "..", "branding", "fonts")

# Palette (see branding/logo-and-banner-prompts.md)
PAPER = (237, 230, 214)   # chart paper #EDE6D6
INK = (20, 20, 20)        # ink #141414
OX = (155, 45, 42)        # oxblood #9B2D2A
VERD = (62, 124, 114)     # verdigris #3E7C72
MUTED = (94, 90, 82)      # #5E5A52
LAND = (222, 211, 187)    # land tint on charts
PANEL = (243, 238, 226)   # #F3EEE2

W, H = 3840, 2160         # every still is UHD so the editor can push in

SERIF = "DMSerifDisplay-Regular.ttf"
ITALIC = "DMSerifDisplay-Italic.ttf"
COND = "BarlowCondensed-SemiBold.ttf"
COND_M = "BarlowCondensed-Medium.ttf"
COND_R = "BarlowCondensed-Regular.ttf"

_font_cache = {}


def font(name, size):
    key = (name, int(size))
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(os.path.join(FONT_DIR, name), int(size))
    return _font_cache[key]


def paper(w=W, h=H, seed=7, vignette=True):
    """Chart paper: flat colour, soft low-frequency mottling, gentle vignette."""
    rng = np.random.default_rng(seed)
    small = rng.normal(0, 1, (max(2, h // 90), max(2, w // 90))).astype(np.float32)
    m = Image.fromarray(((small - small.min()) / (np.ptp(small) + 1e-6) * 255).astype(np.uint8))
    m = np.asarray(m.resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(w / 400)), np.float32) / 255 - 0.5
    base = np.empty((h, w, 3), np.float32)
    base[:] = PAPER
    base += m[..., None] * 7
    if vignette:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / 1.414
        base -= (r ** 2.2)[..., None] * 16
    return Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), "RGB")


def frame(img, color=INK):
    """Double rule border, as on the banner."""
    d = ImageDraw.Draw(img)
    w, h = img.size
    s = w / 3840
    o, i = int(56 * s), int(74 * s)
    d.rectangle([o, o, w - o, h - o], outline=color, width=max(1, int(4 * s)))
    d.rectangle([i, i, w - i, h - i], outline=color, width=max(1, int(1.6 * s)))
    return img


def text_width(fnt, text, tracking=0):
    if not text:
        return 0
    return sum(fnt.getlength(c) for c in text) + tracking * (len(text) - 1)


def draw_text(d, x, y, text, fnt, fill, tracking=0, align="l"):
    """Draw text on a baseline at y, with letter spacing. align l / c / r."""
    tw = text_width(fnt, text, tracking)
    if align == "c":
        x -= tw / 2
    elif align == "r":
        x -= tw
    if tracking == 0:
        d.text((x, y), text, font=fnt, fill=fill, anchor="ls")
        return tw
    for c in text:
        d.text((x, y), c, font=fnt, fill=fill, anchor="ls")
        x += fnt.getlength(c) + tracking
    return tw


def wrap(text, fnt, max_w, tracking=0):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if text_width(fnt, t, tracking) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def cap_height(fnt):
    b = fnt.getbbox("H", anchor="ls")
    return -b[1]


def sounding_x(d, cx, cy, r, color=OX, width=None):
    """The channel's mark: an oxblood X."""
    width = width or max(2, int(r * 0.28))
    d.line([(cx - r, cy - r), (cx + r, cy + r)], fill=color, width=width)
    d.line([(cx - r, cy + r), (cx + r, cy - r)], fill=color, width=width)


def save(img, path, rgb=True):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if rgb and img.mode != "RGB":
        img = img.convert("RGB")
    img.save(path, optimize=True)
    return path
