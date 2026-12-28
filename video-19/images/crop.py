"""The owner's Flow pictures of video 19: cut off the paper borders and what doesn't belong there (modern divers, onlookers), make them twice as large.

    python3 -I video-19/images/crop.py FOLDER_WITH_THE_32_PICTURES     -> video-19/images/NNN.jpg

Boxes are x0, y0, x1, y1 in the original 1376 x 768 pixels. The repaired pictures (001, 007, 015, 016, 022, 028) are made by repair.py.
"""
import glob, os, sys
import cv2
import numpy as np
OUT = os.path.dirname(os.path.abspath(__file__)); IN = sys.argv[1]
BOX = {2: (48, 34, 1330, 726), 3: (48, 50, 1326, 722), 4: (30, 30, 1344, 736), 5: (226, 90, 1144, 664), 6: (52, 32, 1324, 716), 8: (60, 76, 1318, 690), 9: (40, 40, 1334, 728), 10: (46, 36, 1328, 724),
       11: (28, 20, 1346, 748), 12: (40, 42, 1334, 732), 13: (180, 34, 1198, 734), 14: (250, 38, 1338, 700), 17: (36, 28, 1046, 738), 18: (46, 40, 1328, 724), 19: (122, 96, 1254, 674), 20: (34, 50, 1050, 718), 21: (276, 32, 996, 732),
       23: (38, 34, 1118, 726), 24: (50, 84, 1322, 708), 25: (46, 42, 1330, 722), 26: (150, 262, 1180, 768), 27: (60, 58, 1318, 692), 29: (122, 28, 1242, 742), 30: (42, 42, 1330, 722), 31: (68, 114, 1306, 634), 32: (42, 132, 1332, 598)}


def large(i):
    """Twice the size, a little sharper: the film never shows a painting smaller than this."""
    z = cv2.resize(i, None, fx=2, fy=2, interpolation=cv2.INTER_LANCZOS4); b = cv2.GaussianBlur(z, (0, 0), 2.4); z = cv2.addWeighted(z, 1.55, b, -.55, 0); r = np.random.default_rng(19).normal(0, 2.2, z.shape[:2]).astype(np.float32); r = cv2.GaussianBlur(r, (0, 0), .8) * 1.6
    return np.clip(z.astype(np.float32) + r[..., None], 0, 255).astype(np.uint8)


if __name__ == '__main__':
    for k, (x0, y0, x1, y1) in BOX.items():
        i = cv2.imread(glob.glob(os.path.join(IN, f'{k - 1:03d}__*'))[0])
        if k == 19:                                                   # no green plants on her: six months down, 530 feet deep
            b, g, r = [c.astype(np.float32) for c in cv2.split(i)]; m = cv2.GaussianBlur(cv2.dilate(((g > r + 4) & (g > b + 14)).astype(np.float32), np.ones((5, 5), np.uint8)), (0, 0), 1.6)[..., None]; l = i.astype(np.float32).mean(2, keepdims=True); i = np.clip(i * (1 - m) + l * np.array([.86, .92, .98], np.float32) * m, 0, 255).astype(np.uint8)
        cv2.imwrite(os.path.join(OUT, f'{k:03d}.jpg'), large(i[y0:y1, x0:x1]), [1, 93])
    print(len(BOX), 'pictures')
