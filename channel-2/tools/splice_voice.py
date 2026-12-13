"""Splice re-recorded lines into a voiceover, or cut lines out of it.

usage: python3 -I splice_voice.py BASE_AUDIO EDITS_JSON OUT_WAV [OUT_MP3]

EDITS_JSON is a list of {"id", "start", "end", "clip"} with times in seconds on
BASE_AUDIO. The base audio from start to end (one sentence's speech, pause to
pause) is replaced by the clip, or removed when "clip" is null. Clip paths are
relative to the JSON file. Each clip is trimmed to its speech and levelled to
the base's integrated loudness, so the pauses around it stay the base's own.
Always splice from the same base with the full edit list; never splice a splice.
"""
import json
import os
import re
import subprocess
import sys
import tempfile

import numpy as np
import soundfile as sf

SR = 44100
FADE = int(SR * 0.008)


def decode(path):
    with tempfile.NamedTemporaryFile(suffix=".wav") as t:
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", path, "-ac", "2", "-ar", str(SR),
                        "-c:a", "pcm_f32le", t.name], check=True)
        a, _ = sf.read(t.name, dtype="float32", always_2d=True)
    return a


def loudness(path):
    r = subprocess.run(["ffmpeg", "-nostats", "-i", path, "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True)
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)[-1])


def speech_bounds(a, thresh_db=-50.0, pad=0.03):
    h = int(SR * 0.01)
    m = a.mean(1)
    n = len(m) // h
    e = 20 * np.log10(np.sqrt((m[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-9)
    on = np.nonzero(e > thresh_db)[0]
    s = max(0, on[0] * h - int(pad * SR))
    t = min(len(a), (on[-1] + 1) * h + int(pad * SR))
    return s, t


def main(base_path, edits_path, out_wav, out_mp3=None):
    base = decode(base_path)
    target = loudness(base_path)
    root = os.path.dirname(os.path.abspath(edits_path))
    edits = sorted(json.load(open(edits_path)), key=lambda e: e["start"])
    parts, pos, report = [], 0, []
    for e in edits:
        a, b = int(round(e["start"] * SR)), int(round(e["end"] * SR))
        assert a >= pos, f"{e['id']} overlaps the edit before it"
        parts.append(base[pos:a])
        new_len = 0
        if e.get("clip"):
            p = os.path.join(root, e["clip"])
            c = decode(p)
            s, t = speech_bounds(c)
            c = c[s:t] * (10 ** ((target - loudness(p)) / 20))
            ramp = np.linspace(0, 1, FADE, dtype=np.float32)[:, None]
            c[:FADE] *= ramp
            c[-FADE:] *= ramp[::-1]
            parts.append(c)
            new_len = len(c)
        report.append((e["id"], e["start"], round((new_len - (b - a)) / SR, 2)))
        pos = b
    parts.append(base[pos:])
    out = np.concatenate(parts)
    peak = float(np.abs(out).max())
    if peak > 0.99:
        out *= 0.99 / peak
    sf.write(out_wav, out, SR, subtype="PCM_16")
    if out_mp3:
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", out_wav, "-c:a", "libmp3lame", "-b:a", "160k",
                        out_mp3], check=True)
    for r in report:
        print("%-4s at %8.2fs  length change %+.2fs" % r)
    print("base %.2fs -> new %.2fs" % (len(base) / SR, len(out) / SR))


if __name__ == "__main__":
    main(*sys.argv[1:])
