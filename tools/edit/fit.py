"""The whole film in one file of a given size (two passes, straight from build/clips, with the watermark and the sound).
    VIDEO=video-22 python3 tools/edit/fit.py OUT.mp4 [MiB]        380 MiB by default: files for the owner must stay under 400 MiB"""
import json, os, subprocess, sys
import build as B
tl = B.timeline(); S = tl['shots']; out = sys.argv[1]; mib = float(sys.argv[2]) if len(sys.argv) > 2 else 380; n = sum(g['n'] for g in S); D = n / 30; W = os.path.join(B.BUILD, 'final'); os.makedirs(W, exist_ok=True)
clip = lambda g: os.path.join(B.BUILD, 'clips', 'S%04d.mp4' % g['F0']); probe = lambda f: subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=nb_frames', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip(' ,\n')
bad = [g['gid'] for g in S if not os.path.exists(clip(g)) or probe(clip(g)) != str(g['n'])]
if bad: sys.exit('not ready, clips missing or short: ' + ' '.join(bad))
wm = os.path.join(B.BUILD, 'watermark.png'); (B.watermark_ballot if B.FORMAT == 'ballot' else B.watermark_png)(wm); lst = os.path.join(W, 'fit.txt'); open(lst, 'w').write(''.join("file '%s'\n" % clip(g) for g in S))
kb = int(mib * 2 ** 20 * 8 / D / 1000 - 192 - 12); end = S[-1]['T'] - S[0]['T']; log = os.path.join(W, 'fit'); print('picture at %d kbit/s' % kb, flush=True)
base = ['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-i', wm]; flt = ['-filter_complex', "[0:v][1:v]overlay=0:0:enable='lt(t,%.3f)',setpts=N/30/TB[v]" % end, '-map', '[v]']; enc = ['-r', '30', '-c:v', 'libx264', '-preset', 'slow', '-b:v', '%dk' % kb, '-maxrate', '9000k', '-bufsize', '18000k', '-pix_fmt', 'yuv420p', '-passlogfile', log]
subprocess.run(base + flt + ['-an'] + enc + ['-pass', '1', '-f', 'null', '-'], check=True); print('first pass done', flush=True)
subprocess.run(base + ['-i', os.path.join(B.BUILD, 'mix.wav')] + flt + ['-map', '2:a'] + enc + ['-pass', '2', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], check=True)
print(out, probe(out), 'frames, expected', n, '| %.1f MiB' % (os.path.getsize(out) / 2 ** 20))
