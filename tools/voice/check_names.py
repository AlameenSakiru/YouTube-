"""Which way did the voice say a hard word? Tests several pronunciations of it against the recording.

    python3 -I tools/voice/check_names.py video-18 video-18/voice/names.json

names.json: [["section", "words around it, with the word as {name}, or as {name=the words in the script}", {"name": {"label": "PHONES", ...}}], ...]
One more entry, {"voss": "V AO S"}, gives the phones of other words that the dictionary lacks.
The phones are the CMU ones (AA AE AH AO AW AY B CH D DH EH ER EY F G HH IH IY JH K L M N NG OW OY P R S SH T TH UH UW V W Y Z ZH).
The recogniser is made to follow the sentence and picks the pronunciation that fits the sound best; the margin says how
clear the choice was (small: listen to it yourself). It needs VIDEO/voice/word-timings.json (tools/align-voice.py).
"""
import json, os, re, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pocketsphinx import Decoder

VD = os.path.abspath(sys.argv[1]); CHECKS = json.load(open(sys.argv[2])); MORE = {k: v for c in CHECKS if isinstance(c, dict) for k, v in c.items()}; CHECKS = [c for c in CHECKS if isinstance(c, list)]; T = json.load(open(os.path.join(VD, 'voice', 'word-timings.json')))
toks = lambda t: re.sub(r"[^a-z' ]", ' ', t.lower().replace('-', ' ')).split()


def pcm(f, a, b):
    return subprocess.run(['ffmpeg', '-v', 'error', '-ss', '%.2f' % a, '-t', '%.2f' % (b - a), '-i', f, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout


def score(raw, words, phones):
    """how well the sound fits the sentence with one fixed pronunciation of the tested word (higher is better)"""
    dec = Decoder(samprate=16000, lm=None, loglevel='FATAL'); line = []
    for w in words:
        if w.startswith('{'): dec.add_word('zz', phones, True); line.append('zz')
        else:
            if not dec.lookup_word(w):
                if w not in MORE: raise SystemExit('give the phones of "%s" in names.json: {"%s": "..."}' % (w, w))
                dec.add_word(w, MORE[w], True)
            line.append(w)
    try:
        dec.set_align_text(' '.join(line))
        for again in (0, 1):
            dec.start_utt(); dec.process_raw(raw, full_utt=True); dec.end_utt()
            if not again: dec.set_alignment()
        return sum(p.score for w in dec.get_alignment() for p in w)
    except Exception:
        return None


def one(c):
    sec, sent, alts = c; name = list(alts)[0]; words = re.sub(r'\{[^}]*\}', '{%s}' % name, sent.lower()).replace('-', ' ').split()
    plain = re.sub(r'\{(?:[^}=]*=)?([^}]*)\}', r'\1', sent.lower()).replace('-', ' ').split()
    al = T[str(int(sec))]; W = al['words']; S = al['start']; want = sum([toks(x) for x in plain], [])
    at = [i for i in range(len(W) - len(want) + 1) if W[i:i + len(want)] == want]
    if not at: return [sec, sent, 'NOT FOUND in the section']
    out = []
    for i in at:
        a = max(0, S[i] - 0.25); j = i + len(want); b = (S[j] if j < len(S) else S[-1] + 0.9) + 0.18
        raw = pcm(os.path.join(VD, 'voice', '%02d.mp3' % int(sec)), a, b); res = []
        for lab, ph in alts[name].items():
            sc = score(raw, words, ph); res.append((sc if sc is not None else -10 ** 9, lab))
        res.sort(reverse=True); m = (res[0][0] - res[1][0]) if len(res) > 1 else 0
        out.append('%02d %6.1fs  %-40s -> %-22s margin %-5d next: %s' % (int(sec), a + 0.25, sent[:40], res[0][1], m, res[1][1] if len(res) > 1 else '-'))
    return out


if __name__ == '__main__':
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(one, CHECKS): print('\n'.join(map(str, r)))
