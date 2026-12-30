"""Step 2 for one long recording: cut it into chapter files at the pauses, slow it down if the voice was too fast, and write the time of every word.

    python3 tools/voice/split_one.py video-21 video-21/voice/original/01-as-recorded.mp3 WORK_DIR 0.95

WORK_DIR has words.json and silences.json from tools/voice/transcribe.py. The last number is the speed (1 = as recorded; videos 20 and 21
came at 188 words a minute and were slowed to 0.95). Writes VIDEO/voice/01.mp3 ..., VIDEO/voice/word-timings.json (same format as
tools/align-voice.py, more exact) and VIDEO/voice/original/cuts.json. The slowing is done AFTER cutting, in one filter with atrim:
with -ss/-to behind -i the end of every slowed chapter was lost. If a chapter has no pause before it, give the cut by hand: CUT="14=1085.375".
"""
import json, re, difflib, subprocess, os, sys
from concurrent.futures import ThreadPoolExecutor
VD, F, O, K = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3]), float(sys.argv[4])
V = os.path.join(VD, 'voice'); HAND = {int(a): float(b) for a, b in (x.split('=') for x in os.environ.get('CUT', '').split())}
d = json.load(open(os.path.join(VD, 'voiceover-sections.json'), encoding='utf8')); W = json.load(open(os.path.join(O, 'words.json'))); SIL = json.load(open(os.path.join(O, 'silences.json')))
tok = lambda t: re.sub(r"[^a-z' ]", ' ', t.replace('’', "'").lower().replace('-', ' ')).split()
dur = lambda f: float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)
a = []; first = []
for s in d['sections']:
    first.append(len(a)); a += [w for p in s['paras'] for w in tok(p)]
b = [w[0] for w in W]; M = {}
for x in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
    for k in range(x.size): M[x.a + k] = x.b + k
cuts = [0.0]
for n, f in enumerate(first[1:], 2):
    if n in HAND: cuts.append(HAND[n]); continue
    i = f; j = f - 1
    while i not in M: i += 1
    while j not in M: j -= 1
    t = W[M[i]][1] - (i - f) * .28; e = W[M[j]][2]; c = [(y - x, x, y) for x, y in SIL if e - .6 <= x and y <= t + .9]
    if not c: raise SystemExit('no pause before chapter %d (between %.2f and %.2f s): find the cut by level and give it as CUT="%d=seconds"' % (n, e, t, n))
    L, x, y = max(c); cuts.append(round(x + (y - x) * .55, 3))
D = dur(F); cuts.append(D); slow = '' if K == 1 else ',rubberband=tempo=%g:pitchq=quality:formant=preserved' % K


def cut(i):
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', F, '-af', 'atrim=start=%.3f:end=%.3f,asetpts=PTS-STARTPTS%s' % (cuts[i], cuts[i + 1], slow), '-c:a', 'libmp3lame', '-q:a', '1', os.path.join(V, '%02d.mp3' % (i + 1))], check=True)


with ThreadPoolExecutor(4) as ex: list(ex.map(cut, range(len(first))))
json.dump(dict(cuts=cuts, tempo=K), open(os.path.join(V, 'original', 'cuts.json'), 'w')); out = {}
for n, s in enumerate(d['sections'], 1):
    exp = tok(' '.join(s['paras'])); lo, hi = cuts[n - 1], cuts[n]; S = [w for w in W if lo - .05 <= w[1] < hi]; got = [w[0] for w in S]
    st = [None] * len(exp); en = [None] * len(exp); hit = 0
    for t, i1, i2, j1, j2 in difflib.SequenceMatcher(None, exp, got, autojunk=False).get_opcodes():
        if t == 'equal':
            for k in range(i2 - i1): st[i1 + k] = S[j1 + k][1] - lo; en[i1 + k] = S[j1 + k][2] - lo; hit += 1
        elif t == 'replace':                                    # heard differently: share the time between the words
            a0, b0 = S[j1][1] - lo, S[j2 - 1][2] - lo; tot = sum(len(w) for w in exp[i1:i2]); c = a0
            for k in range(i1, i2): L = (b0 - a0) * len(exp[k]) / tot; st[k] = c; en[k] = c + L; c += L
    for k in range(len(exp)):                                   # not heard at all: between its neighbours
        if st[k] is None:
            l = next((en[q] for q in range(k - 1, -1, -1) if en[q] is not None), 0.0); r = next((st[q] for q in range(k + 1, len(exp)) if st[q] is not None), hi - lo); st[k] = min(l + .02, r); en[k] = max(st[k] + .02, min(r, l + .25))
    out[str(n)] = dict(words=exp, start=[round(x / K, 3) for x in st], end=[round(x / K, 3) for x in en], heard=round(hit / len(exp), 3))
    f = os.path.join(V, '%02d.mp3' % n); want = (hi - lo) / K; print('%02d  %6.1f s (should be %6.1f)  heard %3.0f%%  %s%s' % (n, dur(f), want, 100 * hit / len(exp), s['title'], '' if abs(dur(f) - want) < .15 else '   <-- LENGTH IS WRONG'))
json.dump(out, open(os.path.join(V, 'word-timings.json'), 'w')); T = sum((y - x) / K for x, y in zip(cuts, cuts[1:])); print('%.1f s = %d:%02d, %.0f words a minute' % (T, T // 60, T % 60, len(a) / T * 60))
