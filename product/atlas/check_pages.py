"""Page check for every PDF of the Atlas: words printed on top of other words, words off the page, fonts not embedded.

    python3 -I check_pages.py        # after build_all.py

Expected leftovers: the pale lake names (LAKE HURON ...) behind wreck numbers, and on the tape-together pages the parts of
the map that are cut off at the page edge.
"""
import subprocess,re,glob,os,html
from concurrent.futures import ThreadPoolExecutor as P
A=os.path.join(os.path.dirname(os.path.abspath(__file__)),'out','Great-Lakes-Shipwreck-Atlas')
F=sorted(glob.glob(A+'/**/*.pdf',recursive=True))
def go(f):
    t=subprocess.run(['pdftotext','-bbox',f,'-'],capture_output=True).stdout.decode('utf8','replace'); out=[]; n=0
    for pg in re.finditer(r'<page width="([\d.]+)" height="([\d.]+)">(.*?)</page>',t,re.S):
        n+=1; W,H=float(pg[1]),float(pg[2]); w=[(float(a),float(b),float(c),float(d),html.unescape(x)) for a,b,c,d,x in re.findall(r'<word xMin="([-\d.]+)" yMin="([-\d.]+)" xMax="([-\d.]+)" yMax="([-\d.]+)">(.*?)</word>',pg[3])]
        for i,a in enumerate(w):
            if a[0]<-1 or a[1]<-1 or a[2]>W+1 or a[3]>H+1: out.append((n,'OUTSIDE THE PAGE',a[4]))
            for b in w[i+1:]:
                ix=min(a[2],b[2])-max(a[0],b[0]); iy=min(a[3],b[3])-max(a[1],b[1])
                if ix>1.2 and iy>0 and ix*iy>.30*min((a[2]-a[0])*(a[3]-a[1]),(b[2]-b[0])*(b[3]-b[1])): out.append((n,'OVERLAP',a[4]+' / '+b[4]))
    e=subprocess.run(['pdffonts',f],capture_output=True).stdout.decode().splitlines()[2:]; notemb=[x[:40] for x in e if ' no ' in x[55:75]]
    return f,n,out,len(e),notemb
with P(6) as ex:
    for f,n,o,fn,ne in ex.map(go,F):
        print('%-52s %3d pages | %d fonts%s | %d text problems'%(f[len(A)+1:],n,fn,'' if not ne else ' NOT EMBEDDED '+str(ne),len(o)))
        for x in o[:14]: print('      page',*x)
