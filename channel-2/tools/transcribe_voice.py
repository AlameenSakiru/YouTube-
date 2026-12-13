"""Transcribe a voiceover with timestamps (speech segments), for timing graphics and captions.

usage: python3 -I transcribe_voice.py MODEL_DIR AUDIO OUT_JSON
MODEL_DIR holds sherpa-onnx-whisper-base.en/ and silero_vad.onnx, from the
k2-fsa/sherpa-onnx GitHub releases (asr-models). Needs: pip install sherpa-onnx soundfile
"""
import json
import subprocess
import sys
import tempfile

import numpy as np
import sherpa_onnx as so
import soundfile as sf


def main(d, audio, out):
    with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", audio, "-ac", "1", "-ar", "16000", tmp.name],
                       check=True)
        a, sr = sf.read(tmp.name, dtype="float32")
    m = d + "/sherpa-onnx-whisper-base.en/"
    rec = so.OfflineRecognizer.from_whisper(encoder=m + "base.en-encoder.int8.onnx",
                                            decoder=m + "base.en-decoder.int8.onnx",
                                            tokens=m + "base.en-tokens.txt", num_threads=4, language="en",
                                            task="transcribe")
    cfg = so.VadModelConfig()
    cfg.silero_vad.model = d + "/silero_vad.onnx"
    cfg.silero_vad.min_silence_duration = 0.35
    cfg.silero_vad.max_speech_duration = 25
    cfg.sample_rate = 16000
    vad = so.VoiceActivityDetector(cfg, buffer_size_in_seconds=60)
    ws = cfg.silero_vad.window_size
    segs = []

    def drain():
        while not vad.empty():
            s = vad.front
            x = np.array(s.samples, dtype=np.float32)
            st = rec.create_stream()
            st.accept_waveform(sr, x)
            rec.decode_stream(st)
            segs.append({"start": round(s.start / sr, 2), "end": round(s.start / sr + len(x) / sr, 2),
                         "text": st.result.text.strip()})
            vad.pop()

    for i in range(0, len(a), ws):
        vad.accept_waveform(a[i:i + ws])
        drain()
    vad.flush()
    drain()
    json.dump(segs, open(out, "w"), indent=1)
    print("segments", len(segs))


if __name__ == "__main__":
    main(*sys.argv[1:4])
