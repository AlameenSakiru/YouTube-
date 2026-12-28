"""Sound bed for the 'casefile' format (video 3): ambience that follows the pictures, a low drone, and effects
on the graphics, ducked under the voice. Writes BUILD/bed.wav and BUILD/mix.wav (voice + bed at -14 LUFS).

Everything is synthesised here (ffmpeg noise generators and numpy), so there are no outside sound files to license.
"""
import os, json, subprocess, math
import numpy as np

SR = 24000      # the bed has no high detail; the mix is upsampled to 48 kHz
CR = 100        # control rate for envelopes


def noise(kind, dur, filt, seed):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', f'anoisesrc=color={kind}:sample_rate={SR}:seed={seed}:duration={dur}',
                          '-af', filt, '-ac', '1', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.float32).copy()
    return a / (np.sqrt(np.mean(a ** 2)) + 1e-9)


def smooth_steps(times, values, n, tau=1.2):
    """Piecewise-constant targets at `times` (s) -> smoothed control curve of length n (at CR)."""
    tgt = np.zeros(n, np.float32)
    for k, (t0, v) in enumerate(zip(times, values)):
        t1 = times[k + 1] if k + 1 < len(times) else n / CR
        tgt[int(t0 * CR):int(t1 * CR)] = v
    out = np.empty_like(tgt); a = 1 / (tau * CR); y = tgt[0]
    for i in range(n):
        y += (tgt[i] - y) * a; out[i] = y
    return out


def up(ctrl, n):
    return np.interp(np.arange(n) / SR * CR, np.arange(len(ctrl)), ctrl).astype(np.float32)


def env_exp(n, tau):
    return np.exp(-np.arange(n) / (tau * SR)).astype(np.float32)


def ping(f=1150, dur=2.6):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) * env_exp(n, 0.35) + 0.5 * np.sin(2 * np.pi * f * 1.5 * t) * env_exp(n, 0.12)
    d = int(0.42 * SR); s[d:] += 0.35 * s[:-d]                      # one echo off the bottom
    return (s * np.minimum(1, t / 0.004)).astype(np.float32)


def boom(dur=2.2):
    n = int(dur * SR); t = np.arange(n) / SR
    f = 55 * np.exp(-t * 1.4) + 30
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_exp(n, 0.55)
    s += np.random.default_rng(5).normal(0, 1, n) * env_exp(n, 0.05) * 0.25
    return (s * np.minimum(1, t / 0.006)).astype(np.float32)


def bell_tone(f=196, dur=6.0):
    n = int(dur * SR); t = np.arange(n) / SR; s = np.zeros(n, np.float32)
    for ratio, amp, tau in ((0.5, 0.6, 3.5), (1.0, 1.0, 2.6), (1.19, 0.5, 1.8), (1.5, 0.45, 1.6), (2.0, 0.35, 1.2), (2.74, 0.2, 0.7)):
        s += amp * np.sin(2 * np.pi * f * ratio * t) * env_exp(n, tau)
    return (s * np.minimum(1, t / 0.003)).astype(np.float32)


def click(dur=0.06):
    n = int(dur * SR); t = np.arange(n) / SR
    return (np.random.default_rng(9).normal(0, 1, n) * env_exp(n, 0.006) + np.sin(2 * np.pi * 2400 * t) * env_exp(n, 0.01)).astype(np.float32)


def tick(dur=0.05):
    n = int(dur * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 1800 * t) * env_exp(n, 0.008)).astype(np.float32)


def paper(dur=0.42, seed=31):
    """A sheet sliding on a table: soft filtered noise with an uneven swell."""
    n = int(dur * SR); t = np.arange(n) / SR; r = np.random.default_rng(seed); w = r.normal(0, 1, n)
    w = w - np.convolve(w, np.ones(9) / 9, 'same'); w = np.convolve(w, np.ones(3) / 3, 'same')
    e = np.sin(np.pi * np.minimum(1, t / dur)) ** 1.3 * (0.65 + 0.35 * np.sin(2 * np.pi * 9 * t + seed))
    return (w * e).astype(np.float32)


def pencil(dur=0.55, seed=41):
    """A grease pencil on paper: thin noise that comes and goes with the strokes."""
    n = int(dur * SR); t = np.arange(n) / SR; r = np.random.default_rng(seed); w = r.normal(0, 1, n)
    w = w - np.convolve(w, np.ones(5) / 5, 'same'); e = (0.35 + 0.65 * np.abs(np.sin(2 * np.pi * 5.5 * t))) * np.minimum(1, t / 0.03) * np.minimum(1, (dur - t) / 0.12)
    return (w * e).astype(np.float32)


def knock(dur=0.7):
    """A dull knock on steel, far away."""
    n = int(dur * SR); t = np.arange(n) / SR
    return ((np.sin(2 * np.pi * 82 * t) * env_exp(n, 0.11) + 0.5 * np.sin(2 * np.pi * 131 * t) * env_exp(n, 0.06) + 0.12 * np.random.default_rng(6).normal(0, 1, n) * env_exp(n, 0.012)) * np.minimum(1, t / 0.003)).astype(np.float32)


def projector(dur, seed=51):
    """An old film projector in the next room: a soft clatter of eighteen frames a second and a little motor hum."""
    n = int(dur * SR); t = np.arange(n) / SR; r = np.random.default_rng(seed); s = np.zeros(n + SR // 4, np.float32); k = np.arange(int(.030 * SR)) / SR
    for i in range(int(dur * 18)):
        j = int((i / 18 + r.normal(0, .0012)) * SR); w = r.normal(0, 1, len(k)) * np.exp(-k / .0045); w = np.convolve(w, np.ones(4) / 4, 'same') * r.uniform(.7, 1.0) * (1.25 if i % 2 == 0 else .8)
        if 0 <= j < n: s[j:j + len(k)] += w[:len(s[j:j + len(k)])]
    s = s[:n] + .10 * np.sin(2 * np.pi * 96 * t) + .05 * np.sin(2 * np.pi * 192 * t + .4)
    return (s * np.minimum(1, t / .18) * np.minimum(1, np.maximum(0, dur - t) / .25)).astype(np.float32)


def flap(dur=.42, seed=61):
    """The number plate turning over: a few light card clicks."""
    n = int(dur * SR); r = np.random.default_rng(seed); s = np.zeros(n, np.float32); k = np.arange(int(.02 * SR)) / SR
    for i, u in enumerate((0, .055, .11, .175, .26)): j = int(u * SR); s[j:j + len(k)] += (r.normal(0, 1, len(k)) * np.exp(-k / .003) + .6 * np.sin(2 * np.pi * 900 * k) * np.exp(-k / .005)) * (1 - .13 * i)
    return s.astype(np.float32)


def gun(dur=2.8):
    """A deck gun heard across the water: a low thump and a long soft tail."""
    n = int(dur * SR); t = np.arange(n) / SR; r = np.random.default_rng(71); w = np.cumsum(r.normal(0, 1, n)); w -= np.convolve(w, np.ones(700) / 700, 'same'); w /= np.abs(w).max() + 1e-9
    return ((np.sin(2 * np.pi * np.cumsum(62 * np.exp(-t * 2.2) + 28) / SR) * env_exp(n, .34) + .55 * w * env_exp(n, .75)) * np.minimum(1, t / .004)).astype(np.float32)


def lowpass(w, k):
    """A cheap soft filter: two moving averages."""
    k = np.ones(k) / k; return np.convolve(np.convolve(w, k, 'same'), k, 'same')


def water(dur, seed=81):
    """Much water running away over a floor: a broad soft rush with gurgles under it (video 20)."""
    n = int(dur * SR); t = np.arange(n) / SR; r = np.random.default_rng(seed); w = lowpass(r.normal(0, 1, n), 9); w /= w.std() + 1e-9; lo = lowpass(r.normal(0, 1, n), 160); lo /= lo.std() + 1e-9
    m = np.interp(t, np.arange(0, dur + 1, .22), r.uniform(.55, 1.0, len(np.arange(0, dur + 1, .22)))); e = np.minimum(1, t / 1.1) * np.minimum(1, np.maximum(0, dur - t) / 1.6); return ((.55 * w * m + .75 * lo) * e).astype(np.float32)


def steps(dur, seed=91):
    """Boots on damp silt: one soft dull step after the other, not quite regular."""
    n = int(dur * SR); r = np.random.default_rng(seed); s = np.zeros(n + SR, np.float32); k = np.arange(int(.20 * SR)) / SR; x = .25; i = 0
    while x < dur - .1:
        b = lowpass(r.normal(0, 1, len(k)), 40); b = b / (np.abs(b).max() + 1e-9) * np.exp(-k / .045) + .22 * lowpass(r.normal(0, 1, len(k)), 5) * np.exp(-np.abs(k - .07) / .03); j = int(x * SR); s[j:j + len(k)] += (b * (1.0 if i % 2 else .82) * np.minimum(1, k / .004)).astype(np.float32); x += .62 + r.normal(0, .025); i += 1
    return s[:n]


def fire(dur, seed=101):
    """A big fire far off: a low breath and dry cracks."""
    n = int(dur * SR); t = np.arange(n) / SR; r = np.random.default_rng(seed); lo = lowpass(r.normal(0, 1, n), 110); lo /= lo.std() + 1e-9; s = .5 * lo * (.8 + .2 * np.sin(2 * np.pi * .4 * t)); k = np.arange(int(.03 * SR)) / SR
    for _ in range(int(dur * 9)): j = int(r.uniform(0, max(1, n - len(k)))); s[j:j + len(k)] += r.normal(0, 1, len(k)) * np.exp(-k / r.uniform(.0015, .006)) * r.uniform(.4, 2.6)
    return (s * np.minimum(1, t / .6) * np.minimum(1, np.maximum(0, dur - t) / .8)).astype(np.float32)


def creak(dur=1.5, seed=111):
    """Wood and cable under strain."""
    n = int(dur * SR); t = np.arange(n) / SR; r = np.random.default_rng(seed); f = 105 + 60 * np.sin(np.pi * t / dur) + 9 * np.sin(2 * np.pi * 3.1 * t); ph = np.cumsum(f) / SR; s = (2 * (ph % 1) - 1) * (.5 + .5 * np.sin(2 * np.pi * np.cumsum(17 + 9 * np.sin(2 * np.pi * .9 * t)) / SR)) ** 3
    return (lowpass(s, 7) * np.sin(np.pi * t / dur) ** .8).astype(np.float32)


def place(buf, s, t0, gain):
    i = int(t0 * SR)
    if i >= len(buf): return
    j = min(len(buf), i + len(s)); buf[i:j] += s[:j - i] * gain


def drone(n):
    t = np.arange(n, dtype=np.float64) / SR
    s = np.zeros(n, np.float64)
    for f, amp, lfo in ((73.42, 0.55, 0.031), (110.0, 0.35, 0.023), (146.83, 0.22, 0.017), (174.61, 0.12, 0.041)):
        s += amp * np.sin(2 * np.pi * f * t + 0.3 * np.sin(2 * np.pi * 0.05 * t)) * (0.65 + 0.35 * np.sin(2 * np.pi * lfo * t))
    return (s / 1.2).astype(np.float32)


# ------------------------------------------------------------------ which ambience goes with each shot
STORM = ('night', 'storm', 'waves', 'wave', 'snow', 'sea')
INSIDE = ('pilothouse', 'engine room', 'mess', 'hold', 'desk', 'classroom', 'church', 'museum', 'students')


AMB_RULES = {}      # set by build.py from a video's edit_config: style -> [(keywords or None, (wind, waves, rumble)), ...]


def amb(style, desc):
    d = desc.lower()
    for kws, trip in AMB_RULES.get(style, []):
        if kws is None or any(w in d for w in kws): return trip
    if style == 'U': return (0.0, 0.05, 1.0)
    if style == 'X' and any(w in d for w in ('flooding', 'pouring back', 'rising', 'covering')): return (0.2, 0.95, 0.35)
    if style == 'X': return (0.38, 0.10, 0.30)       # the drained Straits: wind over an empty lake bed
    if style == 'P': return (0.30, 0.40, 0.0)
    if style == 'A' and ('waterfall' in d or 'river' in d): return (0.15, 0.9, 0.1)
    if any(w in d for w in INSIDE): return (0.25, 0.1, 0.12)
    if style in ('S', 'F', 'O', 'R') and any(w in d for w in STORM): return (1.0, 0.9, 0.0)
    if style in ('S', 'F'): return (0.4, 0.5, 0.0)
    if style == 'D': return (0.3, 0.45, 0.0)
    return (0.18, 0.5, 0.0)


def horn(dur, gain=1.0):
    """A ship's horn, synthesised: a low reedy tone with a slow swell and release (not a recording)."""
    n = int((dur + 0.6) * SR); t = np.arange(n) / SR
    f0 = 110.0
    s = sum(a * np.sin(2 * np.pi * f0 * k * t + 0.3 * k) for k, a in ((1, 1.0), (2, 0.55), (3, 0.35), (4, 0.2), (5, 0.12)))
    s += 0.6 * sum(a * np.sin(2 * np.pi * 155.0 * k * t) for k, a in ((1, 1.0), (2, 0.4), (3, 0.2)))
    env = np.minimum(1, t / 0.12) * np.clip((dur + 0.5 - t) / 0.5, 0, 1)
    return (np.tanh(s * 0.6) * env * gain).astype(np.float32)


def events(g, cfg=None):
    """Effects for a graphic: list of (seconds after its start, kind)."""
    if cfg == 'auto':                          # the graphics kit says when paper slides and pencils mark
        import importlib
        return importlib.import_module(os.environ['GFX_SET']).fx(g)
    gid, d, desc = g['gid'], g['dur_final'], g['desc'].lower()
    ev = []
    if 'salute drawn as sound' in desc:        # video 11: the horn plays the bars as they light (see video11.salute)
        k = max(0.6, min(1.0, (d - 0.6) / 7.4)); sp = max(1.0, 3.0 / max(d, 0.5))
        quiet = any(w in desc for w in ('quiet', 'fading', 'last time'))
        for s0, ln in ((0.0, 1.6), (2.0, 1.6), (4.0, 1.6), (6.0, 0.5), (6.8, 0.5)):
            if s0 * k / sp < d - 0.2: ev.append((s0 * k / sp, 'horn:%.2f:%s' % (ln * k / sp, 'q' if quiet else 'n')))
    if cfg:
        if any(w in desc for w in ('map', 'cross-section', 'diagram')): ev.append((0.25, 'ping'))
        for kind, table in cfg.items():
            for x in table.get(gid, []):
                if isinstance(x, str): x = d * 0.5 + (0.5 if x.endswith('+0.5') else 0)
                ev.append((x, kind))
        return ev
    if any(w in desc for w in ('map', 'chart', 'cutaway', 'relief')): ev.append((0.25, 'ping'))
    hits = {'G02': [0.1], 'G20': [0.0, 0.6], 'G26': [0.1, 2.4], 'G46': [0.2], 'G59': [0.8], 'G42': [3.2], 'G55': [3.4],
            'G18': [2.4], 'G19': [3.0], 'G56': [4.0], 'G61': [1.2, 5.4], 'G32': [2.2], 'G50': [5.6], 'G60': [3.6],
            'G44': [2.8], 'G09': [2.2], 'G04': [2.0], 'G22': [2.0], 'G34': [6.0], 'G29': [1.2]}
    for x in hits.get(gid, []):
        ev.append((x, 'ping' if gid in ('G09', 'G04', 'G22', 'G34', 'G29') else 'boom'))
    if gid in ('G08', 'G71'): ev.append((min(2.2, d * 0.45), 'click'))
    if gid == 'G47': ev += [(1.3, 'click'), (3.2, 'click')]
    if gid == 'G63':
        ev.append((0.0, 'bell'))
        for k in range(29): ev.append((0.2 + k * max(0.06, (d - 0.9) / 29), 'tick'))
    return ev


def drain(dur=2.6):
    """A low draining rush: filtered noise with a falling tone under it."""
    n = int(dur * SR); t = np.arange(n) / SR
    env = np.sin(np.pi * np.minimum(1, t / dur)) ** 1.5
    rng = np.random.default_rng(21)
    w = np.cumsum(rng.normal(0, 1, n)); w -= np.convolve(w, np.ones(400) / 400, 'same'); w /= np.abs(w).max() + 1e-9
    f = 90 * np.exp(-t * 0.6) + 40
    s = 0.7 * w * env + 0.5 * np.sin(2 * np.pi * np.cumsum(f) / SR) * env
    return s.astype(np.float32)


def make(tl, V, BUILD, cfg=None, depth_T=()):
    T = tl['end']; n = int(T * SR) + SR; nc = int(T * CR) + CR
    shots = tl['shots']
    styles = {s['img']: s['style'] for s in shots if s['kind'] == 'F'}
    times, wv, wa, ru = [], [], [], []
    last = (0.2, 0.4, 0.0)
    for g in shots:
        if g['kind'] != 'G':
            own = g['kind'] == 'F' or (g['kind'][0] == 'V' and g.get('style', '-') != '-')
            st = g['style'] if own else styles.get(g.get('img'), 'B')
            desc = g['desc'] if own else next((s['desc'] for s in shots if s['kind'] == 'F' and s.get('img') == g.get('img')), '')
            a = amb(st, desc); last = a
        else:
            a = amb('G', g['desc']) if 'G' in AMB_RULES else (last[0] * 0.45, last[1] * 0.45, max(last[2] * 0.6, 0.25))   # 'G' rules: videos made only of graphics
        if g['kind'] == 'R' and 'single light fading' in g['desc'].lower():
            a = (0.0, 0.0, 0.15)          # "Then nothing": the storm drops out
        times.append(g['T']); wv.append(a[0]); wa.append(a[1]); ru.append(a[2])
    c_w = smooth_steps(times, wv, nc, 1.0); c_a = smooth_steps(times, wa, nc, 1.2); c_r = smooth_steps(times, ru, nc, 0.8)

    print('sound: noise beds', flush=True)
    dur = '%.2f' % (n / SR)
    wind = noise('pink', dur, 'highpass=f=250,lowpass=f=1800,bandpass=f=700:width_type=o:w=2', 3)
    gust = up(np.clip(0.55 + 0.45 * np.sin(np.arange(nc) / CR * 2 * np.pi * 0.07) * np.sin(np.arange(nc) / CR * 2 * np.pi * 0.023 + 1), 0.1, 1), n)
    waves = noise('brown', dur, 'lowpass=f=520,highpass=f=40', 4)
    tt = np.arange(nc) / CR
    swell = up((0.5 + 0.5 * np.sin(2 * np.pi * tt / 6.3)) ** 2 * 0.8 + 0.2, n)
    rumble = noise('brown', dur, 'lowpass=f=140,highpass=f=25', 5)

    fit = lambda x: np.pad(x[:n], (0, max(0, n - len(x))))
    wind, waves, rumble = fit(wind), fit(waves), fit(rumble)
    bed = (wind[:n] * up(c_w, n) * gust * 0.05 + waves[:n] * up(c_a, n) * swell * 0.07 + rumble[:n] * up(c_r, n) * 0.08)
    bed += drone(n) * 0.022

    fx = np.zeros(n, np.float32)
    P, B, BL, C, TK = ping(), boom(), bell_tone(), click(), tick(); PA = [paper(0.42, 31), paper(0.5, 32), paper(0.36, 33)]; PE = [pencil(0.55, 41), pencil(0.45, 42), pencil(0.65, 43)]; KN = knock(); kk = 0
    DR = drain()
    for T in depth_T:
        place(fx, DR, T - 0.2, 0.05); place(fx, TK, T, 0.025)
    for g in shots:
        if g['kind'] == 'G':
            for dt, kind in events(g, cfg):
                if kind.startswith('horn:'):
                    _, ln, q = kind.split(':'); place(fx, horn(float(ln)), g['T'] + dt, 0.05 if q == 'q' else 0.09); continue
                long_ = kind.split(':')[0]
                if long_ in ('water', 'steps', 'fire'): place(fx, {'water': water, 'steps': steps, 'fire': fire}[long_](float(kind.split(':')[1]), 80 + kk), g['T'] + dt, {'water': .030, 'steps': .075, 'fire': .022}[long_]); kk += 1; continue
                if kind == 'creak': place(fx, creak(), g['T'] + dt, .060); continue
                if kind.startswith('projector:'): place(fx, projector(float(kind.split(':')[1]), 51 + kk % 7), g['T'] + dt, 0.020); kk += 1; continue
                if kind in ('flap', 'gun'): place(fx, flap() if kind == 'flap' else gun(), g['T'] + dt, 0.050 if kind == 'flap' else 0.24); continue
                kk += 1
                if kind in ('paper', 'pencil', 'knock'): place(fx, PA[kk % 3] if kind == 'paper' else PE[kk % 3] if kind == 'pencil' else KN, g['T'] + dt, {'paper': 0.058, 'pencil': 0.027, 'knock': 0.19}[kind]); continue
                place(fx, {'ping': P, 'boom': B, 'bell': BL, 'click': C, 'tick': TK}[kind], g['T'] + dt,
                      {'ping': 0.05, 'boom': 0.16, 'bell': 0.08, 'click': 0.12, 'tick': 0.03}[kind])
        elif g['kind'] == 'F' and 'church' in g['desc'].lower():
            place(fx, BL, g['T'] + 0.2, 0.07)

    # duck the ambience (not the effects) under the voice
    vraw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(BUILD, 'voice.wav'), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                          capture_output=True, check=True).stdout
    v = np.frombuffer(vraw, np.float32)
    hop = SR // CR; m = min(len(v) // hop, nc)
    rms = np.sqrt(np.mean(v[:m * hop].reshape(m, hop) ** 2, 1))
    on = np.clip((20 * np.log10(rms + 1e-6) + 45) / 15, 0, 1)
    duck = np.ones(nc, np.float32); y = 0.0
    for i in range(m):
        k = 0.25 if on[i] > y else 0.03            # fast attack, slow release
        y += (on[i] - y) * k; duck[i] = 1 - 0.62 * y
    bed = bed * up(duck, n) + fx
    fade = int(2.0 * SR); bed[:fade] *= np.linspace(0, 1, fade); bed[-fade:] *= np.linspace(1, 0, fade)
    bed = bed[:int(T * SR)]
    out = os.path.join(BUILD, 'bed.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-ar', '48000', '-ac', '2', out],
                   input=bed.astype(np.float32).tobytes(), check=True)
    print('sound: mixing', flush=True)
    raw = os.path.join(BUILD, 'mix-raw.wav'); mix = os.path.join(BUILD, 'mix.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(BUILD, 'voice.wav'), '-i', out, '-filter_complex',
                    '[0:a][1:a]amix=inputs=2:normalize=0:duration=first[a]', '-map', '[a]', raw], check=True)
    meas = subprocess.run(['ffmpeg', '-hide_banner', '-i', raw, '-af', 'loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json', '-f', 'null', '-'],
                          capture_output=True, text=True).stderr
    js = json.loads(meas[meas.rindex('{'):meas.rindex('}') + 1])
    af = ('loudnorm=I=-14:TP=-1.0:LRA=11:measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:'
          'measured_thresh={input_thresh}:offset={target_offset}:linear=true').format(**js)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', af + ',aresample=48000', '-ac', '2', mix], check=True)
    print('sound: wrote', mix)
