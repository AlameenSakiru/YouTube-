"""Three moments (start, middle, end) of every drawn shot, read from the finished clips, on contact sheets.

    VIDEO=video-18 python3 -I tools/edit/check_motion.py /path/prefix [kinds...]     # LO=<frame> starts later in the film"""
import sys, json, glob, os, subprocess, cv2, numpy as np
from concurrent.futures import ThreadPoolExecutor
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..',os.environ.get('VIDEO','video-18'),'build',''); T=json.load(open(B+'timeline.json'))['shots']; out=sys.argv[1]
skip=('pic;','film;','print;','news;','pano;') if len(sys.argv)<3 else (); want=tuple(sys.argv[2:])
LO=int(os.environ.get('LO','0'))
S=[s for s in T if s['F0']>=LO and (not skip or not s['desc'].startswith(skip)) and (not want or s['desc'].split(';')[0] in want)]
def clip(s): return f"{B}clips/S{int(s['F0']):04d}.mp4"
S=[s for s in S if os.path.exists(clip(s)) and os.path.getsize(clip(s))>20000 and s['F0']<=max(int(os.path.basename(c)[1:-4]) for c in glob.glob(B+'clips/S*.mp4') )]
def grab(a):
    s,f=a; r=subprocess.run(['ffmpeg','-v','error','-ss',f'{max(0,f):.2f}','-i',clip(s),'-frames:v','1','-vf','scale=480:270','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    return np.frombuffer(r,np.uint8).reshape(270,480,3).copy() if len(r)==480*270*3 else np.zeros((270,480,3),np.uint8)
J=[(s,s['dur_final']*q) for s in S for q in (.14,.5,.92)]
with ThreadPoolExecutor(4) as ex: F=list(ex.map(grab,J))
n=0; per=16
for k in range(0,len(S),per):
    part=S[k:k+per]; M=np.zeros((len(range(0,len(part),2))*276,2*3*484+12,3),np.uint8)+50
    for i,s in enumerate(part):
        for j in range(3):
            f=F[(k+i)*3+j]
            if j==0: cv2.putText(f,f"{s['gid']} {s['desc'].split(';')[0]}",(6,262),0,.5,(0,230,255),1,cv2.LINE_AA)
            y=(i//2)*276; x=(i%2)*(3*484+12)+j*484; M[y:y+270,x:x+480]=f
    n+=1; cv2.imwrite(f'{out}{n}.jpg',M,[cv2.IMWRITE_JPEG_QUALITY,84])
print(len(S),'shots',n,'pages')
