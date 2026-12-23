"""Assemble the finished film chapter by chapter from build/clips (after build.py shots, sound).
VIDEO=video-17 python3 finish.py seg [N ...]     encode chapters (all, or the ones named) in parallel, with the watermark
VIDEO=video-17 python3 finish.py join OUT.mp4    join the chapters, add the sound mix, check length and size
CRF=21 PRESET=medium JOBS=4 by default. A fix in one chapter only needs that chapter again."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import build as B
OUT = os.path.join(B.BUILD, 'final'); os.makedirs(OUT, exist_ok=True)
CRF, PRESET, JOBS = os.environ.get('CRF', '21'), os.environ.get('PRESET', 'medium'), int(os.environ.get('JOBS', '4'))
clip = lambda g: os.path.join(B.BUILD, 'clips', 'S%04d.mp4' % g['F0'])


def probe(f, what='stream=nb_frames'):
    return subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', what, '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip().strip(',')


def seg(sec, tl, wm):
    L = [g for g in tl['shots'] if g['sec'] == sec]; bad = [g['gid'] for g in L if not os.path.exists(clip(g)) or probe(clip(g)) != str(g['n'])]
    if bad: return 'chapter %d: not ready, clips missing or short: %s' % (sec, ' '.join(bad))
    lst = os.path.join(OUT, 'c%02d.txt' % sec); open(lst, 'w').write(''.join("file '%s'\n" % clip(g) for g in L)); o = os.path.join(OUT, 'c%02d.mp4' % sec)
    end = tl['shots'][-1]['T'] - L[0]['T']; n = sum(g['n'] for g in L)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-i', wm, '-filter_complex', "[0:v][1:v]overlay=0:0:enable='lt(t,%.3f)',setpts=N/30/TB[v]" % end,
                    '-map', '[v]', '-an', '-r', '30', '-c:v', 'libx264', '-preset', PRESET, '-crf', CRF, '-threads', '3', '-pix_fmt', 'yuv420p', o], check=True)
    k = probe(o); return 'chapter %d: %s frames%s, %.1f MB, %.0f kbit/s' % (sec, k, '' if k == str(n) else ' WRONG, expected %d' % n, os.path.getsize(o) / 1e6, os.path.getsize(o) * 8 / (n / 30) / 1000)


tl = B.timeline(); secs = sorted({g['sec'] for g in tl['shots']})
if sys.argv[1] == 'seg':
    wm = os.path.join(B.BUILD, 'watermark.png'); (B.watermark_ballot if B.FORMAT == 'ballot' else B.watermark_png)(wm)
    todo = [int(x) for x in sys.argv[2:]] or secs
    with ThreadPoolExecutor(JOBS) as ex:
        for r in ex.map(lambda s: seg(s, tl, wm), todo): print(r, flush=True)
elif sys.argv[1] == 'join':
    out = sys.argv[2]; lst = os.path.join(OUT, 'all.txt'); open(lst, 'w').write(''.join("file 'c%02d.mp4'\n" % s for s in secs))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-i', os.path.join(B.BUILD, 'mix.wav'), '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', out], check=True)
    n = sum(g['n'] for g in tl['shots']); print('joined', out, probe(out), 'frames, expected', n, '| %.1f MiB' % (os.path.getsize(out) / 2 ** 20), '| sound and picture length', probe(out, 'format=duration'))
