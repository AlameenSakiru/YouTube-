"""Build the Last Sounding YouTube banner from the generated chart art.

- Upscales the art to 2048 x 1152.
- Blends the hard-edged middle strip into the paper above and below.
- Redraws the chart frame over the full height.
- Sets the title and tagline inside YouTube's 1235 x 338 safe area.

Usage:
    python3 make_banner.py ART FONT_DIR OUT_PNG [PREVIEW_DIR]

FONT_DIR must hold DMSerifDisplay-Regular.ttf and BarlowCondensed-SemiBold.ttf
(both SIL Open Font License, from github.com/google/fonts).
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 2048, 1152
SAFE_W, SAFE_H = 1235, 338
INK = (20, 20, 20)
OXBLOOD = (155, 45, 42)

# Edges of the generated middle strip, in the original 1672 x 941 art.
BAND_TOP, BAND_BOT = 304, 653
FRAME = 26  # width in px (output scale) of the frame kept from the paper


def build(art_path, font_dir, out_path, preview_dir=None):
    src = Image.open(art_path).convert("RGB")
    sw, sh = src.size
    k = H / sh
    art = src.resize((W, H), Image.LANCZOS)

    # Paper-only base: stretch the plain top and bottom paper over the full height.
    top = src.crop((0, 0, sw, BAND_TOP - 3)).resize((W, H // 2), Image.LANCZOS)
    bot = src.crop((0, BAND_BOT + 4, sw, sh)).resize((W, H - H // 2), Image.LANCZOS)
    base = Image.new("RGB", (W, H))
    base.paste(top, (0, 0))
    base.paste(bot, (0, H // 2))

    # Feathered mask: show the chart strip, fade it out at its hard edges.
    bt, bb = round(BAND_TOP * k), round(BAND_BOT * k)
    t0, t1 = bt + 4, bt + 44    # top fade (stays above the compass)
    b0, b1 = bb - 58, bb - 4    # bottom fade (stays below the wreck mark)
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    for y in range(H):
        if y <= t0 or y >= b1:
            a = 0
        elif y < t1:
            a = (y - t0) / (t1 - t0)
        elif y > b0:
            a = (b1 - y) / (b1 - b0)
        else:
            a = 1
        a = a * a * (3 - 2 * a)  # smoothstep
        md.line([(0, y), (W, y)], fill=round(255 * a))
    out = Image.composite(art, base, mask)

    # Restore a continuous frame on the left and right edges.
    out.paste(base.crop((0, 0, FRAME, H)), (0, 0))
    out.paste(base.crop((W - FRAME, 0, W, H)), (W - FRAME, 0))

    # The art has garbled marks below the bottom frame line: replace that margin
    # with the clean top margin, flipped.
    margin = 11
    out.paste(out.crop((0, 0, W, margin)).transpose(Image.FLIP_TOP_BOTTOM), (0, H - margin))

    # Title and tagline, centred in the safe area, above the route line.
    d = ImageDraw.Draw(out)
    title_font = ImageFont.truetype(os.path.join(font_dir, "DMSerifDisplay-Regular.ttf"), 118)
    tag_font = ImageFont.truetype(os.path.join(font_dir, "BarlowCondensed-SemiBold.ttf"), 30)

    def spaced(text, font, top, tracking, fill):
        """Draw letter-spaced text, centred, with the glyph tops at `top`. Returns (width, bottom)."""
        widths = [d.textlength(c, font=font) for c in text]
        total = sum(widths) + tracking * (len(text) - 1)
        l, t, r, b = d.textbbox((0, 0), text, font=font)
        y = top - t
        x = (W - total) / 2
        for c, w in zip(text, widths):
            d.text((x, y), c, font=font, fill=fill)
            x += w + tracking
        return total, top + (b - t)

    tw, title_bottom = spaced("LAST SOUNDING", title_font, 452, 5, INK)
    rule_y = title_bottom + 20
    d.line([(W / 2 - 70, rule_y), (W / 2 + 70, rule_y)], fill=OXBLOOD, width=3)
    _, tag_bottom = spaced("SHIPWRECKS  \u00b7  MARITIME MYSTERIES  \u00b7  REAL ARCHIVES", tag_font, rule_y + 18, 5, OXBLOOD)
    print("title bottom", title_bottom, "tagline bottom", tag_bottom)

    out.save(out_path, optimize=True)
    print("saved", out_path, out.size, f"{os.path.getsize(out_path) / 1e6:.2f} MB", "title width", round(tw))

    if preview_dir:
        # Desktop shows full width x middle 423/1440 of the height; phones show the safe area.
        dh = round(H * 423 / 1440)
        out.crop((0, (H - dh) // 2, W, (H + dh) // 2)).save(os.path.join(preview_dir, "preview-desktop.png"))
        l, t = (W - SAFE_W) // 2, (H - SAFE_H) // 2
        out.crop((l, t, l + SAFE_W, t + SAFE_H)).save(os.path.join(preview_dir, "preview-mobile.png"))
        tv = out.copy()
        ImageDraw.Draw(tv).rectangle([l, t, l + SAFE_W, t + SAFE_H], outline=(0, 160, 255), width=3)
        tv.save(os.path.join(preview_dir, "preview-tv-with-safe-area.png"))


if __name__ == "__main__":
    build(*sys.argv[1:5])
