#!/usr/bin/env python3
"""Make a video's voiceover (01.mp3, 02.mp3, ...) through the ai33 API (ElevenLabs voices).

The key is never typed into this script or printed by it:
  - in a cloud session, it is a network secret for api.ai33.pro and the proxy adds it;
  - on your own computer, set it first:  export AI33_API_KEY=...   (Windows: set AI33_API_KEY=...)

Commands:
  python3 tools/voice/ai33_tts.py voices --search sawyer
  python3 tools/voice/ai33_tts.py make 8 --voice-id ID --dry-run
  python3 tools/voice/ai33_tts.py make 8 --voice-id ID --only 1
  python3 tools/voice/ai33_tts.py make 8 --voice-id ID                  # every section not made yet
  python3 tools/voice/ai33_tts.py make 8 --voice-id ID --only 4 --force --respell Goderich

Confirmed in the ai33 docs the user pasted: base https://api.ai33.pro, header xi-api-key,
GET /v3/voices, jobs that return a task_id and finish with output_uri or metadata.audio_url,
and voice_settings {stability, similarity_boost, style, use_speaker_boost}.
NOT confirmed (the text-to-speech page was not in the paste): the text-to-speech path and the
task-polling path. They are options (--tts-path, --task-path) with ElevenLabs-style guesses as
defaults. Check them against ai33's text-to-speech docs before the first real run.
"""
import argparse, json, os, sys, time, pathlib, datetime

ROOT = pathlib.Path(__file__).resolve().parents[2]
BASE = 'https://api.ai33.pro'
TTS_PATH = '/v1/text-to-speech/{voice_id}'      # unconfirmed guess
TASK_PATH = '/v1/task/{task_id}'                # unconfirmed guess
MAX_CHARS = 4500                                # stay under ElevenLabs' per-request limit


def session():
    import requests
    s = requests.Session()
    key = os.environ.get('AI33_API_KEY')
    # Without a local key, send a placeholder: the cloud proxy replaces it with the saved secret.
    s.headers['xi-api-key'] = key or 'proxy'
    ca = os.environ.get('REQUESTS_CA_BUNDLE') or os.environ.get('SSL_CERT_FILE')
    if not ca and os.path.exists('/root/.ccr/ca-bundle.crt'):
        ca = '/root/.ccr/ca-bundle.crt'
    if ca:
        s.verify = ca
    return s


def check(r):
    if r.status_code >= 400:
        body = r.text[:500].replace(os.environ.get('AI33_API_KEY') or '\0', '***')
        sys.exit(f'ai33 said HTTP {r.status_code} for {r.request.method} {r.url}\n{body}')
    return r


def load_sections(video):
    path = ROOT / f'video-{int(video):02d}' / 'voiceover-sections.json'
    d = json.load(open(path))
    return d, ROOT / d.get('folder', f'video-{int(video):02d}/voice')


def section_text(sec, respell, pron):
    text = '\n\n'.join(p.strip() for p in sec['paras'])
    for name in respell:
        hit = [p for p in pron if p[0].lower() == name.lower()]
        if not hit:
            sys.exit(f'--respell {name}: not in the pronunciation table ({", ".join(p[0] for p in pron)})')
        text = text.replace(hit[0][0], hit[0][2])
    return text


def cmd_voices(a):
    s = session()
    data = check(s.get(a.base + '/v3/voices', timeout=60)).json()
    items = data
    if isinstance(data, dict):
        items = next((v for v in data.values() if isinstance(v, list)), [])
    want = (a.search or '').lower()
    shown = 0
    for v in items:
        line = json.dumps(v, ensure_ascii=False)
        if want and want not in line.lower():
            continue
        vid = v.get('voice_id') or v.get('id')
        name = v.get('name') or v.get('display_name')
        extra = {k: v[k] for k in ('labels', 'description', 'category') if k in v}
        print(f'{vid}\t{name}\t{json.dumps(extra, ensure_ascii=False)[:200]}')
        shown += 1
    print(f'({shown} voices shown)', file=sys.stderr)


def audio_url(task):
    m = task.get('metadata') or {}
    return task.get('output_uri') or m.get('audio_url') or m.get('output_uri')


def wait_for(s, a, task_id):
    start = time.time()
    while True:
        t = check(s.get(a.base + a.task_path.format(task_id=task_id), timeout=60)).json()
        status = (t.get('status') or '').lower()
        if status in ('done', 'success', 'completed'):
            return t
        if status in ('error', 'failed', 'failure', 'cancelled'):
            sys.exit(f'task {task_id} failed: {t.get("error_message") or t}')
        if time.time() - start > a.timeout:
            sys.exit(f'task {task_id} still "{status}" after {a.timeout}s; run again later with --only')
        time.sleep(a.poll)


def make_one(s, a, n, text, out):
    payload = {'text': text, 'model_id': a.model,
               'voice_settings': {'stability': a.stability, 'similarity_boost': a.similarity,
                                  'style': a.style, 'use_speaker_boost': not a.no_speaker_boost}}
    if a.speed is not None:
        payload['voice_settings']['speed'] = a.speed
    url = a.base + a.tts_path.format(voice_id=a.voice_id)
    if a.output_format:
        url += ('&' if '?' in url else '?') + 'output_format=' + a.output_format
    r = check(s.post(url, json=payload, timeout=300))
    if r.headers.get('content-type', '').startswith('audio/'):
        out.write_bytes(r.content)              # some routes answer with the audio itself
        return {'mode': 'direct'}
    j = r.json()
    task_id = j.get('task_id') or j.get('id')
    if not task_id:
        sys.exit(f'section {n}: no task_id in the answer: {str(j)[:300]}')
    t = wait_for(s, a, task_id)
    link = audio_url(t)
    if not link:
        sys.exit(f'section {n}: task finished but has no audio link: {str(t)[:300]}')
    import requests
    audio = requests.get(link, timeout=300, verify=s.verify)   # plain download, no key sent
    check(audio)
    out.write_bytes(audio.content)
    return {'task_id': task_id, 'credit_cost': t.get('credit_cost')}


def cmd_make(a):
    d, folder = load_sections(a.video)
    secs = d['sections']
    nums = [int(x) for x in a.only.split(',')] if a.only else list(range(1, len(secs) + 1))
    respell = [x.strip() for x in a.respell.split(',')] if a.respell else []
    pron = d.get('pron', [])
    folder.mkdir(parents=True, exist_ok=True)
    jobs = []
    for n in nums:
        out = folder / f'{n:02d}.mp3'
        if out.exists() and not a.force:
            print(f'{out.name}: already there, skipped (use --force to remake)')
            continue
        text = section_text(secs[n - 1], respell, pron)
        if len(text) > MAX_CHARS:
            sys.exit(f'section {n} is {len(text)} characters, over {MAX_CHARS}: split it first')
        jobs.append((n, text, out))
    total = sum(len(t) for _, t, _ in jobs)
    print(f'{len(jobs)} section(s), {total:,} characters, voice {a.voice_id}, model {a.model}, '
          f'stability {a.stability}, similarity {a.similarity}, style {a.style}'
          + (f', speed {a.speed}' if a.speed is not None else ''))
    if a.dry_run:
        for n, text, out in jobs:
            print(f'\n--- {out.name} ({len(text)} chars) -> POST {a.base}{a.tts_path.format(voice_id=a.voice_id)}\n{text}')
        return
    if not a.voice_id:
        sys.exit('--voice-id is required (find it with: voices --search sawyer)')
    s = session()
    log_path = folder / 'tts-log.json'
    log = json.load(open(log_path)) if log_path.exists() else []
    for n, text, out in jobs:
        print(f'{out.name}: making ({len(text)} chars)...', flush=True)
        info = make_one(s, a, n, text, out)
        print(f'{out.name}: saved, {out.stat().st_size // 1024} KB', flush=True)
        log.append({'file': out.name, 'when': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
                    'voice_id': a.voice_id, 'model': a.model, 'stability': a.stability,
                    'similarity': a.similarity, 'style': a.style, 'speed': a.speed,
                    'respell': respell, 'chars': len(text), **info})
        json.dump(log, open(log_path, 'w'), indent=1)
    print('Done. Next: listen to each file, then run tools/align-voice.py to check the names.')


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--base', default=BASE)
    sub = p.add_subparsers(dest='cmd', required=True)
    v = sub.add_parser('voices'); v.add_argument('--search')
    m = sub.add_parser('make')
    m.add_argument('video')
    m.add_argument('--voice-id', default='')
    m.add_argument('--model', default='eleven_multilingual_v2')
    m.add_argument('--stability', type=float, default=0.5)
    m.add_argument('--similarity', type=float, default=0.75)
    m.add_argument('--style', type=float, default=0.0)
    m.add_argument('--speed', type=float, default=0.95)        # the user's web setting
    m.add_argument('--no-speaker-boost', action='store_true')
    m.add_argument('--output-format', default='mp3_44100_128')
    m.add_argument('--only', help='section numbers, e.g. 1 or 2,5')
    m.add_argument('--respell', help='names to swap for their respelling, e.g. Goderich,Retsof')
    m.add_argument('--force', action='store_true')
    m.add_argument('--dry-run', action='store_true')
    m.add_argument('--tts-path', default=TTS_PATH)
    m.add_argument('--task-path', default=TASK_PATH)
    m.add_argument('--poll', type=float, default=4)
    m.add_argument('--timeout', type=float, default=600)
    a = p.parse_args()
    if a.cmd == 'make':
        a.base = a.base.rstrip('/')
        cmd_make(a)
    else:
        a.base = a.base.rstrip('/')
        cmd_voices(a)


if __name__ == '__main__':
    main()
