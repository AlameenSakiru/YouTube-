"""Video 14 thumbnails: DON'T / SCRAPE IT over a Flow illustration of the mussel-crusted wreck (no ILLUSTRATION tag on
thumbnails, by the user's choice; the video labels every AI picture). Made 18 Dec 2026."""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import numpy as np
F = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
V = '/home/user/YouTube-/video-14/'


def make(src_n, out, text_at='left', crop_x=0.5, zoom=1.0, lines=("DON'T", 'SCRAPE IT')):
    src = Image.open(V + 'images/%03d.jpg' % src_n).convert('RGB')
    W0 = int(1280 * zoom); H0 = int(src.height * W0 / src.width)
    if H0 < 720: H0 = 720; W0 = int(src.width * 720 / src.height * zoom)
    im = src.resize((W0, H0), Image.LANCZOS)
    x0 = int((W0 - 1280) * crop_x); y0 = (H0 - 720) // 2
    im = im.crop((x0, y0, x0 + 1280, y0 + 720))
    im = ImageEnhance.Contrast(im).enhance(1.14); im = ImageEnhance.Brightness(im).enhance(1.10); im = ImageEnhance.Color(im).enhance(1.08)
    yy, xx = np.mgrid[0:720, 0:1280]
    if text_at == 'left': g = np.clip(1 - ((xx / 820) ** 2 + ((yy - 100) / 520) ** 2), 0, 1) * 0.62
    else: g = np.clip(1 - (((1280 - xx) / 820) ** 2 + ((yy - 100) / 520) ** 2), 0, 1) * 0.62
    a = np.asarray(im).astype(np.float32) * (1 - g[..., None]); im = Image.fromarray(a.clip(0, 255).astype(np.uint8))

    def line(txt, size, fill, x, y, squeeze=0.86, right=False):
        f = ImageFont.truetype(F, size)
        bb = f.getbbox(txt); w, h = bb[2] - bb[0] + 20, bb[3] + 30
        L = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(L); d.text((10 - bb[0], 5), txt, font=f, fill=fill)
        L = L.resize((int(w * squeeze), h), Image.LANCZOS)
        if right: x = 1280 - x - L.size[0]
        sh = Image.new('RGBA', L.size, (0, 0, 0, 0)); sh.putalpha(L.split()[3].point(lambda v: int(v * 0.9)))
        sh = sh.filter(ImageFilter.GaussianBlur(10))
        im.paste(Image.new('RGB', L.size, (0, 0, 0)), (x + 6, y + 8), sh); im.paste(L, (x, y), L)
        return L.size
    r = text_at == 'right'
    w1, h1 = line(lines[0], 150, (246, 243, 236), 40, 20, 0.84, r)
    line(lines[1], 150, (236, 178, 60), 40, 20 + h1 - 40, 0.84, r)
    im.save(out, quality=92)
    return im


if __name__ == '__main__':
    a = make(3, V + 'thumbnails/thumb-1-dont-scrape-it-stern.jpg', 'left', 0.7, 1.05)
    b = make(12, V + 'thumbnails/thumb-2-dont-scrape-it-diver.jpg', 'right', 0.0, 1.0)
    c = make(1, V + 'thumbnails/thumb-3-dont-scrape-it-wreck.jpg', 'right', 0.2, 1.0)
    s = Image.new('RGB', (1300, 520), (20, 20, 20))
    for k, im in enumerate((a, b, c)):
        s.paste(im.resize((420, 236), Image.LANCZOS), (10 + k * 430, 10)); s.paste(im.resize((246, 138), Image.LANCZOS), (10 + k * 430, 270))
        s.paste(im.resize((168, 94), Image.LANCZOS), (10 + k * 430, 420))
    s.save('/tmp/claude-0/s/729602691736/scratchpad/v14gfx/thumbs.jpg', quality=88)
