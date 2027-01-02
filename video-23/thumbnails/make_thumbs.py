#!/usr/bin/env python3
"""Thumbnails for video 23: 1966 and 1968, two separate scenes (the owner's idea of 2 January). Pictures: the owner's 003, 004, 073, 037."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
D = os.path.dirname(os.path.abspath(__file__)); I = os.path.join(D, '..', 'images'); W, H = 1280, 720; K = 2
F = lambda s: ImageFont.truetype(os.path.expanduser('~/.fonts/jost-700.ttf'), s * K)


def cut(f, x0, y0, w, size, gamma=.8, sat=1.25, con=1.12):
    """Part of a picture: x0, y0, w as shares of its width and height; fills size (w, h)."""
    im = Image.open('%s/%s.jpg' % (I, f)).convert('RGB'); iw, ih = im.size; a = size[1] / size[0]; cw = w * iw; ch = cw * a; im = im.crop((int(x0 * iw), int(y0 * ih), int(x0 * iw + cw), int(y0 * ih + ch))).resize((size[0] * K, size[1] * K), Image.LANCZOS)
    im = im.point([int(255 * (v / 255) ** gamma) for v in range(256)] * 3); im = ImageEnhance.Color(im).enhance(sat); im = ImageEnhance.Contrast(im).enhance(con); return im.filter(ImageFilter.UnsharpMask(3, 90, 2))


def word(im, s, x, y, size, fill=(255, 255, 255), anchor='lt'):
    f = F(size); sh = Image.new('L', im.size, 0); ImageDraw.Draw(sh).text((x * K + 8, y * K + 10), s, 255, f, anchor=anchor); im.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(16)).point(lambda v: min(255, int(v * 1.5)))); ImageDraw.Draw(im).text((x * K, y * K), s, fill, f, anchor=anchor, stroke_width=7 * K // 2, stroke_fill=(8, 14, 22))


def save(im, n): im.resize((W, H), Image.LANCZOS).save('%s/%s.jpg' % (D, n), quality=94); print(n)


if __name__ == '__main__':
    # A: one above the other, both ships whole and broken
    c = Image.new('RGB', (W * K, H * K)); c.paste(cut('003', .03, .145, .94, (W, 360), .60, 1.3, 1.18), (0, 0)); c.paste(cut('004', .05, .262, .90, (W, 360), .84, 1.45, 1.14), (0, 360 * K)); ImageDraw.Draw(c).rectangle((0, 356 * K, W * K, 364 * K), fill=(245, 243, 236))
    word(c, '1966', 322, 6, 158); word(c, '1968', 322, 368, 158); save(c, 'thumb-A-stacked')
    # B: side by side, the torn end of each ship
    c = Image.new('RGB', (W * K, H * K)); c.paste(cut('073', .345, .03, .455, (640, 720), .76, 1.2, 1.12), (0, 0)); r = cut('071', .085, .12, .42, (640, 720), .84, 1.1, 1.2); t = Image.new('RGB', r.size, (236, 170, 96)); r = Image.blend(r, Image.composite(t, Image.new('RGB', r.size), r.convert('L')), .42); c.paste(r, (640 * K, 0)); ImageDraw.Draw(c).rectangle((636 * K, 0, 644 * K, H * K), fill=(245, 243, 236))
    word(c, '1966', 320, 704, 200, anchor='mb'); word(c, '1968', 960, 704, 200, anchor='mb'); save(c, 'thumb-B-side')
