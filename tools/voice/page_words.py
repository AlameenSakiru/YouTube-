#!/usr/bin/env python3
"""Where does every word stand on the pages shown in a film? For the yellow marker (tools/gfx/video19.py, hl = the words).

    python3 tools/voice/page_words.py research/video-19      -> research/video-19/words.json
"""
import json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import cv2
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools', 'gfx'))
import video19 as V


def read(job):
    key, im, k = job; big = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC); h, w = big.shape[:2]
    o = subprocess.run(['tesseract', '-', '-', '--psm', '6', 'tsv'], input=cv2.imencode('.png', big)[1].tobytes(), capture_output=True, env=dict(os.environ, OMP_THREAD_LIMIT='1')).stdout.decode('utf8', 'replace'); r = []
    for l in o.split('\n')[1:]:
        c = l.split('\t')
        if len(c) == 12 and c[11].strip(): x, y, a, b = map(int, c[6:10]); r.append([c[11].strip(), round(x / w, 4), round(y / h, 4), round((x + a) / w, 4), round((y + b) / h, 4), c[2] + '.' + c[3] + '.' + c[4]])
    return key, r


jobs = [(f'talk{p}', cv2.cvtColor(V.scan(p), cv2.COLOR_RGB2GRAY), 2.2) for p in range(334, 350)] + [(f'report{p}', cv2.cvtColor(V.report_page(p), cv2.COLOR_RGB2GRAY), 1.4) for p in (39, 46, 49, 51, 52, 53, 54, 98)]
with ThreadPoolExecutor(4) as ex: R = dict(ex.map(read, jobs))
json.dump(R, open(os.path.join(ROOT, sys.argv[1], 'words.json'), 'w'), ensure_ascii=False, separators=(',', ':')); print({k: len(v) for k, v in R.items()})
