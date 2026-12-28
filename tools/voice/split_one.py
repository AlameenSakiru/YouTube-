"""Cut one long recording into chapter files at the pauses, and write the time of every word (Vosk, more exact than tools/align-voice.py).

Used for video 20 (the paths below are that film's). First transcribe the whole recording with word times and list its pauses
(silencedetect, -38 dB, 0.35 s); both as JSON in O. Between chapters 13 and 14 the voice made no real pause: that cut was found by level.
The recording was also 10% faster than usual (188 words a minute), so each chapter was slowed to 95% AFTER cutting:
  -af atrim=start=A:end=B,asetpts=PTS-STARTPTS,rubberband=tempo=0.95:pitchq=quality:formant=preserved   (and all word times / 0.95).
With -ss/-to behind -i the end of every slowed chapter was lost: compare the lengths afterwards."""
import json,re,difflib,subprocess,os
from concurrent.futures import ThreadPoolExecutor
O='/tmp/claude-0/s/729602691736/scratchpad/v20/asr/'; V='/home/user/YouTube-/video-20/voice/'; F=V+'original/video-20-28-dec.mp3'
d=json.load(open('/home/user/YouTube-/video-20/voiceover-sections.json',encoding='utf8')); W=json.load(open(O+'words.json')); SIL=json.load(open(O+'silences.json'))
tok=lambda t: re.sub(r"[^a-z' ]",' ',t.replace('’',"'").replace('Ste.','saint').lower().replace('-',' ')).split()
a=[]; first=[]
for s in d['sections']:
    first.append(len(a)); a+=[w for p in s['paras'] for w in tok(p)]
b=[w[0] for w in W]; m=difflib.SequenceMatcher(None,a,b,autojunk=False); M={}
for x in m.get_matching_blocks():
    for k in range(x.size): M[x.a+k]=x.b+k
cuts=[0.0]
for f in first[1:]:
    i=f
    while i not in M: i+=1
    t=W[M[i]][1]-(i-f)*.28; j=f-1
    while j not in M: j-=1
    e=W[M[j]][2]; c=[(y-x,x,y) for x,y in SIL if e-.6<=x and y<=t+.9]
    if not c: assert abs(e-1085.23)<.3; cuts.append(1085.375); continue      # chapter 13 to 14: only a quarter of a second, measured by level
    L,x,y=max(c); cuts.append(round(x+(y-x)*.55,3))
D=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',F],capture_output=True,text=True).stdout); cuts.append(D)
def cut(i):
    subprocess.run(['ffmpeg','-y','-v','error','-i',F,'-ss','%.3f'%cuts[i],'-to','%.3f'%cuts[i+1],'-c:a','libmp3lame','-q:a','1',V+'%02d.mp3'%(i+1)],check=True)
with ThreadPoolExecutor(4) as ex: list(ex.map(cut,range(len(first))))
json.dump(cuts,open(V+'original/cuts.json','w'))
for i,s in enumerate(d['sections']): print('%02d  %6.1f s  %s'%(i+1,cuts[i+1]-cuts[i],s['title']))

# word times for the edit, from this recognition (more exact than pocketsphinx): same format as tools/align-voice.py
T=lambda t: re.sub(r"[^a-z' ]"," ",t.lower().replace("-"," ")).split()
out={}
for n,s in enumerate(d['sections'],1):
    exp=T(' '.join(s['paras'])); lo,hi=cuts[n-1],cuts[n]; S=[w for w in W if lo-.05<=w[1]<hi]; got=[w[0] for w in S]
    sm=difflib.SequenceMatcher(None,exp,got,autojunk=False); st=[None]*len(exp); en=[None]*len(exp); hit=0
    for t,i1,i2,j1,j2 in sm.get_opcodes():
        if t=='equal':
            for k in range(i2-i1): st[i1+k]=S[j1+k][1]-lo; en[i1+k]=S[j1+k][2]-lo; hit+=1
        elif t=='replace':                      # heard differently: share the time between the words
            a0,b0=S[j1][1]-lo,S[j2-1][2]-lo; tot=sum(len(w) for w in exp[i1:i2]); c=a0
            for k in range(i1,i2): L=(b0-a0)*len(exp[k])/tot; st[k]=c; en[k]=c+L; c+=L
    for k in range(len(exp)):                   # not heard at all: between its neighbours
        if st[k] is None:
            l=next((en[q] for q in range(k-1,-1,-1) if en[q] is not None),0.0); r=next((st[q] for q in range(k+1,len(exp)) if st[q] is not None),hi-lo); st[k]=min(l+.02,r); en[k]=max(st[k]+.02,min(r,l+.25))
    out[str(n)]=dict(words=exp,start=[round(x,3) for x in st],end=[round(x,3) for x in en],heard=round(hit/len(exp),3)); 
json.dump(out,open('/tmp/claude-0/s/729602691736/scratchpad/v20/asr/timings.json','w')); print('heard word for word:',' '.join('%d:%.0f%%'%(int(k),100*v['heard']) for k,v in out.items()))
