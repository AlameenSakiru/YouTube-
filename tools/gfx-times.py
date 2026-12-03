"""When key words land inside each graphic, for the graphics modules' TT(gid, i, default).

    python3 tools/gfx-times.py video-08      VIDEO/gfx-cues.json -> VIDEO/gfx-times.json

gfx-cues.json maps a graphic to the phrases its animation steps wait for, in the order the module reads them:
{"G01": ["the mine was shut", "seventy seven"], ...}. Each time is seconds from the start of the graphic (its cue word)
to the first word of the phrase, searched in that section's words from the cue on. A phrase not found gives null,
and the module falls back to its default.
"""
import json, os, re, sys

VD = os.path.abspath(sys.argv[1])
plan = json.load(open(os.path.join(VD, 'edit-plan.json')))
al = json.load(open(os.path.join(VD, 'voice', 'word-timings.json')))
cues = json.load(open(os.path.join(VD, 'gfx-cues.json')))


def toks(t):
    return re.sub(r"[^a-z' ]", " ", t.lower().replace("-", " ")).split()


out, missing = {}, []
for s in plan:
    if s['kind'] != 'G' or s['gid'] not in cues: continue
    sec = al[str(s['sec'])]; w, st = sec['words'], sec['start']; a = s['word']
    times = []
    for ph in cues[s['gid']]:
        p = toks(ph); hit = None
        for k in range(a, len(w) - len(p) + 1):
            if w[k:k + len(p)] == p: hit = k; break
        if hit is None: times.append(None); missing.append((s['gid'], ph)); continue
        times.append(round(st[hit] - st[a], 2))
    out[s['gid']] = times
json.dump(out, open(os.path.join(VD, 'gfx-times.json'), 'w'), indent=1)
print('%d graphics timed' % len(out))
for g, ph in missing: print('not found:', g, ph)
