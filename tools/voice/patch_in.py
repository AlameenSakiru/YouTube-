#!/usr/bin/env python3
"""Put paragraphs that were recorded again into the chapters of a voiceover.

    python3 tools/voice/patch_in.py VIDEO PATCH.json PATCH.mp3 "a0-b0,a1-b1,..."

PATCH.json: [{"chapter": 1, "old": "the paragraph as it stands in the script"}, ...], in the order of the recording.
The list of times says roughly where each paragraph lies in PATCH.mp3 (seconds). Each new paragraph takes the place of the old
one from its first to its last sound; the pauses before and after stay as they were. It gets the loudness of the rest of its chapter.
Writes VIDEO/voice/NN.mp3 again. Run tools/align-voice.py and tools/voice/bow_check.py afterwards.
"""
import json, os, re, subprocess, sys
import numpy as np
VD = os.path.abspath(sys.argv[1]); V = os.path.join(VD, 'voice'); SR = 44100; H = 220
n = lambda s: re.sub(r"[^a-z' ]", ' ', s.lower().replace('-', ' ')).split()


def pcm(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()


def level(x): y = x[np.abs(x).max(1) > .02]; return 20 * np.log10(np.sqrt(np.mean(y * y)))


def pauses(x, thr=-48, least=.16):
    """Every real pause of the recording: (first, last sample)."""
    m = x.mean(1); k = len(m) // H; e = 20 * np.log10(np.sqrt(np.mean(m[:k * H].reshape(k, H) ** 2, 1)) + 1e-9); r = np.where(e < thr)[0]
    g = np.split(r, np.where(np.diff(r) > 1)[0] + 1) if len(r) else []; o = [(int(q[0]) * H, int(q[-1] + 1) * H) for q in g if len(q) * H / SR >= least]
    return ([(0, 0)] if not o or o[0][0] > 0 else []) + o + ([(len(x), len(x))] if not o or o[-1][1] < k * H else [])


def speech(x, a, b, reach=.75):
    """The first and last sound of the paragraph between about a and b seconds. It starts where a pause ends and ends where a pause starts:
    the longest pause close to a and to b is taken, so no word is ever cut."""
    Z = pauses(x); near = lambda at: max((q for q in Z if q[0] / SR - reach < at < q[1] / SR + reach), key=lambda q: (q[1] - q[0] if q[1] > q[0] else SR) - .35 * abs((q[0] + q[1]) / 2 - at * SR), default=None)
    p, q = near(a), near(b)
    if p is None or q is None: raise SystemExit(f'no pause near {a:.2f} or {b:.2f} s')
    return p[1], q[0]


def limit(x, top=.985):
    p = np.abs(x).max(1); w = int(.004 * SR); q = np.pad(p, w, 'edge'); m = np.lib.stride_tricks.sliding_window_view(q, 2 * w + 1)[:len(p)].max(1); g = np.minimum(1, top / np.maximum(m, 1e-6)); k = np.hanning(w + 2)[1:-1]
    return x * np.convolve(np.pad(g, w, 'edge'), k / k.sum(), 'same')[w:-w][:len(x), None]


J = json.load(open(sys.argv[2])); P = pcm(sys.argv[3]); B = [tuple(float(v) for v in q.split('-')) for q in sys.argv[4].split(',')]; AL = json.load(open(os.path.join(V, 'word-timings.json'))); C = {}
for q, (a, b) in zip(J, B): C.setdefault(q['chapter'], []).append((q, a, b))
for ch, L in sorted(C.items()):
    f = os.path.join(V, f'{ch:02d}.mp3'); X = pcm(f); w, s = AL[str(ch)]['words'], AL[str(ch)]['start']; R = []
    for q, a, b in L:
        t = n(q['old']); k = next(i for i in range(len(w) - len(t) + 1) if w[i:i + len(t)] == t); o = speech(X, s[k] - .15, (s[k + len(t)] if k + len(t) < len(s) else len(X) / SR) - .15); R.append((o, speech(P, a - .1, b + .1))); print(f'   old {o[0] / SR:.2f} to {o[1] / SR:.2f}, new {R[-1][1][0] / SR:.2f} to {R[-1][1][1] / SR:.2f}')
    keep = np.ones(len(X), bool)
    for (o0, o1), _ in R: keep[o0:o1] = False
    rest = level(X[keep]); before = len(X) / SR; pre, post = int(.03 * SR), int(.08 * SR)
    for (o0, o1), (p0, p1) in sorted(R, reverse=True):
        y = P[max(0, p0 - pre):p1 + post].copy(); g = rest - level(P[p0:p1]); g = float(np.clip(g, -2.5, 2.5)); y = limit(y * 10 ** (g / 20)); r = int(.012 * SR); y[:r] *= np.linspace(0, 1, r)[:, None]; y[-r:] *= np.linspace(1, 0, r)[:, None]
        X = np.concatenate([X[:max(0, o0 - pre)], y, X[o1 + post:]]); print(f'chapter {ch:2}: {(o1 - o0) / SR:5.2f} s out, {(p1 - p0) / SR:5.2f} s in, {g:+.1f} dB')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '192k', f], input=X.astype(np.float32).tobytes(), check=True); print(f'chapter {ch:2}: {before:.1f} s -> {len(X) / SR:.1f} s, peak {np.abs(X).max():.2f}')
