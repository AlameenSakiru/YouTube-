"""Cut and re-order chapters of the recorded voice by word numbers. The recording itself is never changed:
the first run keeps it as voice/original/NN-recorded.mp3 and word-timings-recorded.json, and every run starts from those.
VIDEO=video-17 python3 recut_voice.py      reads voice/recut.json: {"5": [[first word, last word, pause after (s), speed], ...], ...}
Writes voice/NN.mp3, word-timings.json and the new text in voiceover-sections.json (old text kept as paras_recorded)."""
import json, os, shutil, subprocess
import numpy as np
V = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), os.environ['VIDEO']); O = os.path.join(V, 'voice', 'original'); SR = 44100
os.makedirs(O, exist_ok=True); p = lambda *a: os.path.join(V, *a)
if not os.path.exists(os.path.join(O, 'word-timings-recorded.json')): shutil.copy(p('voice', 'word-timings.json'), os.path.join(O, 'word-timings-recorded.json'))
rec = json.load(open(os.path.join(O, 'word-timings-recorded.json'))); now = json.load(open(p('voice', 'word-timings.json'))); cuts = json.load(open(p('voice', 'recut.json')))


def load(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()


def silence(x, a, b):
    """The longest quiet stretch between two moments (seconds)."""
    h = SR // 200; q = x[int(a * SR):int(b * SR)].mean(1); r = 20 * np.log10(np.sqrt((q[:len(q) // h * h].reshape(-1, h) ** 2).mean(1)) + 1e-7) < -44; best = (0, 0); i = 0
    while i < len(r):
        j = i
        while j < len(r) and r[j]: j += 1
        if j - i > best[1] - best[0]: best = (i, j)
        i = max(j, i + 1)
    return a + best[0] / 200, a + best[1] / 200


for sec, parts in cuts.items():
    src = os.path.join(O, '%02d-recorded.mp3' % int(sec))
    if not os.path.exists(src): shutil.copy(p('voice', '%02d.mp3' % int(sec)), src)
    x = load(src); W, T = rec[sec]['words'], rec[sec]['start']; L = len(x) / SR; out, words, starts, at = [], [], [], 0.0
    for a, b, pause, speed in parts:
        s = 0.0 if a == 0 else max(0, silence(x, T[a - 1], T[a] + 0.12)[1] - 0.035)
        e = L if b == len(W) - 1 else silence(x, T[b], T[b + 1] + 0.12)[0] + 0.05
        y = x[int(s * SR):int(e * SR)].copy(); k = int(0.008 * SR); m = int(0.03 * SR)
        if a: y[:k] *= np.linspace(0, 1, k)[:, None]
        if e < L: y[-m:] *= np.linspace(1, 0, m)[:, None]
        if speed != 1: y = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'atempo=%.4f' % speed, '-f', 'f32le', '-'], input=y.astype(np.float32).tobytes(), capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
        words += W[a:b + 1]; starts += [round(at + max(0, T[i] - s) / speed, 3) for i in range(a, b + 1)]; out += [y, np.zeros((int(pause * SR), 2), np.float32)]; at += len(y) / SR + pause
        print('  chapter %s: words %d to %d, %.1f s | ...%s | %s...' % (sec, a, b, len(y) / SR, ' '.join(W[max(0, b - 4):b + 1]), ' '.join(W[a:a + 4])))
    z = np.concatenate(out); f = p('voice', '%02d.mp3' % int(sec))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '320k', f], input=z.astype(np.float32).tobytes(), check=True)
    now[sec] = dict(now[sec], words=words, start=starts); print('chapter', sec, 'was %.1f s, now %.1f s' % (L, len(z) / SR))
json.dump(now, open(p('voice', 'word-timings.json'), 'w'))
