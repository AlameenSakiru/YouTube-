"""Cut one long voiceover recording into section files.

    python3 -I tools/voice/split-long.py video-12 video-12/voice/original/full-recording.mp3

Reads the section texts from VIDEO/voiceover-sections.json, recognises the words in the recording
(pocketsphinx, in one-minute chunks), lines them up with the script, and cuts at the silence
between the last word of one section and the first word of the next. Writes VIDEO/voice/01.mp3 ...
and prints, per section, how much of the script was matched, so a skipped or repeated passage shows up.
"""
import json, os, re, subprocess, sys, difflib
from concurrent.futures import ProcessPoolExecutor
from pocketsphinx import Decoder

VD = os.path.abspath(sys.argv[1])
SRC = os.path.abspath(sys.argv[2])
d = json.load(open(os.path.join(VD, 'voiceover-sections.json')))
secs = d['sections'] if isinstance(d, dict) else d
CH = 60.0


def toks(t):
    return re.sub(r"[^a-z' ]", " ", t.lower().replace("-", " ")).split()


def dur(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                                capture_output=True, text=True).stdout)


def chunk(a):
    i, start = a
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(start), "-t", str(CH + 2), "-i", SRC,
                          "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
    dec = Decoder(samprate=16000); dec.start_utt(); dec.process_raw(pcm, full_utt=True); dec.end_utt()
    out = []
    for s in dec.seg():
        w = re.sub(r"\(\d+\)$", "", s.word)
        if w.startswith('<') or w.startswith('[') or w in ('<sil>',):
            continue
        t0 = start + s.start_frame / 100.0
        if t0 >= start + CH and i < 10 ** 6:  # the overlap belongs to the next chunk
            continue
        out.append((w, t0, start + (s.end_frame + 1) / 100.0))
    return i, out


def silences(f):
    err = subprocess.run(["ffmpeg", "-v", "info", "-i", f, "-af", "silencedetect=noise=-40dB:d=0.35", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", err)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
    return list(zip(st, en))


if __name__ == '__main__':
    total = dur(SRC)
    starts = [k * CH for k in range(int(total // CH) + 1)]
    with ProcessPoolExecutor() as ex:
        res = sorted(ex.map(chunk, list(enumerate(starts))))
    rec = [w for _, ws in res for w in ws]
    script, owner = [], []
    for k, s in enumerate(secs):
        for p in s['paras']:
            for t in toks(p):
                script.append(t); owner.append(k)
    sm = difflib.SequenceMatcher(None, [w for w, _, _ in rec], script, autojunk=False)
    tmap = {}
    for a, b, n in sm.get_matching_blocks():
        for j in range(n):
            tmap[b + j] = (rec[a + j][1], rec[a + j][2])
    sil = silences(SRC)
    first = [owner.index(k) for k in range(len(secs))]
    last = [len(owner) - 1 - owner[::-1].index(k) for k in range(len(secs))]

    def t_after(i, lim):
        for j in range(i, lim + 1):
            if j in tmap:
                return tmap[j][0]
        return None

    def t_before(i, lim):
        for j in range(i, lim - 1, -1):
            if j in tmap:
                return tmap[j][1]
        return None

    cuts = [0.0]
    for k in range(1, len(secs)):
        end_prev = t_before(last[k - 1], first[k - 1])
        start_k = t_after(first[k], last[k])
        cand = [(s0, s1) for s0, s1 in sil if end_prev - 1.0 <= (s0 + s1) / 2 <= start_k + 0.5]
        if cand:
            s0, s1 = max(cand, key=lambda x: x[1] - x[0])
            cuts.append(round((s0 + s1) / 2, 2))
        else:
            cuts.append(round((end_prev + start_k) / 2, 2))
        print('section %02d starts near %.2f (prev ends %.2f, silences in gap %d)' % (k + 1, start_k, end_prev, len(cand)))
    cuts.append(total)
    out = os.path.join(VD, 'voice')
    report = []
    for k in range(len(secs)):
        f = os.path.join(out, '%02d.mp3' % (k + 1))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(cuts[k]), "-to", str(cuts[k + 1]), "-i", SRC,
                        "-c:a", "libmp3lame", "-b:a", "192k", "-ar", "44100", f], check=True)
        n = sum(1 for o in owner if o == k)
        m = sum(1 for j in range(first[k], last[k] + 1) if j in tmap)
        report.append((k + 1, secs[k]['title'], round(cuts[k + 1] - cuts[k], 1), n, round(100.0 * m / n)))
    print('\nfile  title                       seconds  words  matched%')
    for r in report:
        print('%02d    %-27s %7.1f  %5d  %5d' % r)
    print('recognised words: %d, script words: %d, total %.1f s' % (len(rec), len(script), total))
    print('\nPassages that differ (5+ script words, or 6+ heard words). The recogniser often mishears names;')
    print('look for long runs of script words with nothing heard (skipped) or heard words with no script (repeated):')
    for tag, a0, a1, b0, b1 in sm.get_opcodes():
        if tag == 'equal' or ((b1 - b0) < 5 and (a1 - a0) < 6):
            continue
        t = rec[a0][1] if a0 < len(rec) else total
        print('%-7s %7.1fs  sec %02d\n   script: %s\n   heard : %s' % (
            tag, t, owner[min(b0, len(owner) - 1)] + 1, ' '.join(script[b0:b1])[:200],
            ' '.join(w for w, _, _ in rec[a0:a1])[:200]))
