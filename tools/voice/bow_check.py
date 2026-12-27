#!/usr/bin/env python3
"""Does the voice say "bow" (front of a ship) like "cow" (right) or like "go" (wrong)?

    python3 tools/voice/bow_check.py video-19 [MODEL_DIR]

Needs VIDEO/voice/word-timings.json (tools/align-voice.py), VIDEO/voice/01.mp3 ... and a Vosk model that accepts a small
grammar (vosk-model-en-us-0.22-lgraph). The recogniser may only choose between "beau" and "bough" in the same sentence.
On video 19 it agreed in all 11 places with tools/voice/check_names.py and with the measured vowel (first formant about
550 Hz for "go", 750 Hz for "cow").
"""
import json, os, subprocess, sys
from vosk import Model, KaldiRecognizer, SetLogLevel
SetLogLevel(-1)
VD = os.path.abspath(sys.argv[1]); V = os.path.join(VD, 'voice')
M = Model(sys.argv[2] if len(sys.argv) > 2 else '/tmp/claude-0/s/729602691736/scratchpad/vosk/model/vosk-model-en-us-0.22-lgraph')
T = json.load(open(os.path.join(V, 'word-timings.json'))); wrong = 0
for sec in sorted(T, key=int):
    W, S = T[sec]['words'], T[sec]['start']; f = os.path.join(V, f'{int(sec):02d}.mp3')
    for k, w in enumerate(W):
        if w not in ('bow', 'bough'): continue
        i, j = max(0, k - 3), min(len(W), k + 3); a = max(0, S[i] - .1); e = (S[j] if j < len(S) else S[-1] + .6) + .05
        say = lambda x: ' '.join(x if q in ('bow', 'bough') else q for q in W[i:j])
        d = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{a:.2f}', '-t', f'{e - a:.2f}', '-i', f, '-ac', '1', '-ar', '16000',
                            '-af', 'apad=pad_dur=0.3', '-f', 's16le', '-'], capture_output=True).stdout
        r = KaldiRecognizer(M, 16000, json.dumps([say('beau'), say('bough')])); r.AcceptWaveform(d); o = json.loads(r.FinalResult())['text']
        v = 'WRONG, like go' if 'beau' in o else 'right, like cow' if 'bough' in o else 'not heard, listen'; wrong += v != 'right, like cow'
        print(f'chapter {int(sec):2} at {S[k]:6.1f} s  {v:18} {say("BOW")}')
print('to fix:', wrong)
