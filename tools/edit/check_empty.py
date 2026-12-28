"""Finds shots that show nothing but the background for too long (a quote that waits for its words, a list that starts empty).

    VIDEO=video-18 python3 -I tools/edit/check_empty.py [START STEP]     # after build.py shots; START STEP splits the work

Maps and pale skies can be reported by mistake: look at them, the rest is real."""
import json,subprocess,sys,os,numpy as np
from concurrent.futures import ThreadPoolExecutor
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', os.environ.get('VIDEO', 'video-18'), 'build', ''); T = json.load(open(B + 'timeline.json'))['shots']; R = 5
if len(sys.argv) > 2: T = T[int(sys.argv[1])::int(sys.argv[2])]
def run(s):
    f=B+'clips/S%04d.mp4'%int(s['F0'])
    if not os.path.exists(f): return s,None
    r=subprocess.run(['ffmpeg','-v','error','-threads','1','-i',f,'-vf',f'fps={R},scale=192:108','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout
    x=np.frombuffer(r,np.uint8); x=x[:len(x)//(192*108)*192*108].reshape(-1,108,192).astype(int)
    x=x.copy(); m=np.ones((108,192),bool); m[:26,:36]=False; m[94:,:90]=False
    # nothing lighter and nothing darker than the ground: works on dark and on light pages
    e=[max(np.percentile(f_[m],99.7)-np.median(f_[m]),np.median(f_[m])-np.percentile(f_[m],.3))<34 for f_ in x]; best=cur=0; at=0
    for i,v in enumerate(e):
        cur=cur+1 if v else 0
        if cur>best: best=cur; at=i-cur+1
    return s,(best/R,at/R,len(e)/R)
with ThreadPoolExecutor(3) as ex: Q=list(ex.map(run,T))
n=0
for s,q in Q:
    if q is None: n+=1; continue
    if q[0]>=.8: print(s['gid'],'%d:%04.1f'%divmod(s['F0']/30,60),'empty %.1f s from %.1f of %.1f'%q,s['desc'][:90])
print('not rendered yet',n)
