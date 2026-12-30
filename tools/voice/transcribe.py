"""Step 1 for one long recording: every word with its time (Vosk), and the list of pauses. Then prints what differs from the script.

    python3 tools/voice/transcribe.py video-21 video-21/voice/original/01-as-recorded.mp3 WORK_DIR

Writes WORK_DIR/words.json and WORK_DIR/silences.json (used by tools/voice/split_one.py). Takes about two minutes for 20 minutes of voice.
Differences like "gale / gail" are only spelling; look for missing sentences, repeated words and wrong numbers.
"""
import json, subprocess, sys, re, os, difflib
from concurrent.futures import ProcessPoolExecutor
VD, F, O = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
MD = '/tmp/claude-0/s/729602691736/scratchpad/vosk/model/vosk-model-en-us-0.22-lgraph'   # alphacephei.com/vosk/models
N = 8


def run(*c): return subprocess.run(c, capture_output=True, text=True)


def part(x):
    from vosk import Model, KaldiRecognizer, SetLogLevel
    a, b = x; SetLogLevel(-1); r = KaldiRecognizer(Model(MD), 16000); r.SetWords(True); W = []
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', '%.3f' % a, '-t', '%.3f' % (b - a), '-i', F, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], stdout=subprocess.PIPE)
    while True:
        d = p.stdout.read(8000)
        if not d: break
        if r.AcceptWaveform(d): W += json.loads(r.Result()).get('result', [])
    W += json.loads(r.FinalResult()).get('result', [])
    return [[w['word'], round(w['start'] + a, 3), round(w['end'] + a, 3), round(w['conf'], 3)] for w in W]


def compare(W):
    tok = lambda t: re.sub(r"[^a-z' ]", ' ', t.replace('’', "'").lower().replace('-', ' ')).split()
    d = json.load(open(os.path.join(VD, 'voiceover-sections.json'), encoding='utf8')); a = []; c = []
    for n, s in enumerate(d['sections'], 1):
        for p in s['paras']: t = tok(p); a += t; c += [n] * len(t)
    b = [x[0] for x in W]; m = difflib.SequenceMatcher(None, a, b, autojunk=False); same = sum(x.size for x in m.get_matching_blocks())
    print('script %d words, heard %d, the same %.1f%%' % (len(a), len(b), 100 * same / len(a)))
    for t, i1, i2, j1, j2 in m.get_opcodes():
        if t != 'equal': print('%7.1f ch%d  script [%s]  heard [%s]  after: %s' % (W[min(j1, len(W) - 1)][1], c[min(i1, len(c) - 1)], ' '.join(a[i1:i2]), ' '.join(b[j1:j2]), ' '.join(a[max(0, i1 - 3):i1])))


if __name__ == '__main__':
    os.makedirs(O, exist_ok=True); D = float(run('ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', F).stdout)
    e = run('ffmpeg', '-v', 'info', '-i', F, '-af', 'silencedetect=n=-38dB:d=0.35', '-f', 'null', '-').stderr
    st = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', e)]; en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', e)]
    S = list(zip(st, en + [D] * (len(st) - len(en)))); json.dump(S, open(os.path.join(O, 'silences.json'), 'w')); cuts = [0.0]
    for i in range(1, N): a, b = min(S, key=lambda x: abs((x[0] + x[1]) / 2 - D * i / N)); cuts.append((a + b) / 2)
    cuts.append(D)
    with ProcessPoolExecutor(4) as ex: W = [w for x in ex.map(part, list(zip(cuts, cuts[1:]))) for w in x]
    json.dump(W, open(os.path.join(O, 'words.json'), 'w')); print('%.1f s, %d pauses' % (D, len(S))); compare(W)
