"""Real pieces from the court file (National Archives, NAID 235900844, 235900845, 235900847), made small enough for the film. Usage: python3 -I prepare.py SCAN_DIR (with exh/, nar/, court/)"""
import sys, os
from concurrent.futures import ProcessPoolExecutor
import numpy as np, cv2
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
S = sys.argv[1]; D = os.path.dirname(os.path.abspath(__file__)) + '/'
DOC = {'envelope': ('exh/131', 1700), 'receipt': ('exh/057', 1700), 'verdict': ('court/234', 1900), 'order': ('exh/084', 1700), 'opinion': ('court/223', 1700), 'list62': ('exh/062', 1500), 'list63': ('exh/063', 1500), 'list65': ('exh/065', 1500), 'list66': ('exh/066', 1500),
       'letter': ('exh/054', 1700), 'letter2': ('exh/055', 1700), 'form': ('exh/002', 1700), 'coast': ('exh/112', 1700), 'assist': ('exh/107', 1700), 'suspended': ('exh/059', 1700), 'summons': ('court/271', 1700), 'insurers': ('exh/097', 1700), 'gaskin': ('exh/060', 1700), 'valve': ('exh/119', 3000), 'layout': ('exh/117', 3200),
       'basin': ('exh/127', 3200), 'ship': ('exh/123', 3600), 'chart-door': ('exh/159', 4200), 'chart-north': ('exh/161', 4200), 'chart-canal': ('exh/157', 3000), 'barge': ('exh/155', 2600), 'fellowcraft': ('exh/151', 2600), 'prints1': ('exh/153', 2800), 'prints2': ('exh/154', 2800),
       'stick': ('exh/147', 4065), 'steel': ('exh/150', 2714), 'n221': ('nar/221', 1700), 'n115': ('nar/115', 1700), 'n267': ('nar/267', 1700), 'n276': ('nar/276', 1700), 'n137': ('nar/137', 1700), 'n167': ('nar/167', 1700), 'n125': ('nar/125', 1700), 'n056': ('nar/056', 1700), 'n312': ('nar/312', 1700), 'n322': ('nar/322', 1700), 'n473': ('nar/473', 1700)}


def doc(a):
    k, (f, w) = a; im = Image.open(S + '/' + f + '.jpg'); im.draft('RGB', (w, w)); im = im.convert('RGB')
    if im.size[0] > w: im = im.resize((w, round(im.size[1] * w / im.size[0])), Image.LANCZOS)
    im.save(D + k + '.jpg', quality=86); return k


def neg(n):
    a = cv2.imread(S + '/exh/%03d.jpg' % n, 0); h, w = a.shape; m = cv2.GaussianBlur(a, (0, 0), 9); y0, y1, x0, x1 = int(h * .2), int(h * .8), int(w * .25), int(w * .75)
    ok = lambda v: 70 < v < 246
    col = [np.median(m[y0:y1, x]) for x in range(w)]; row = [np.median(m[y, x0:x1]) for y in range(h)]; c = w // 2; l = c
    while l > 0 and ok(col[l]): l -= 1
    r = c
    while r < w - 1 and ok(col[r]): r += 1
    c = h // 2; t = c
    while t > 0 and ok(row[t]): t -= 1
    b = c
    while b < h - 1 and ok(row[b]): b += 1
    p = 14; q = a[t + p:b - p, l + p:r - p]; lo, hi = np.percentile(q, (.5, 99.5)); q = np.clip((q.astype(float) - lo) / (hi - lo), 0, 1) ** .95 * 245 + 5; cv2.imwrite(D + 'neg%02d.jpg' % (n - 131), q.astype(np.uint8), [1, 92]); return n - 131, q.shape


if __name__ == '__main__':
    with ProcessPoolExecutor(6) as ex: list(ex.map(doc, DOC.items())); print(list(ex.map(neg, range(132, 146))))
