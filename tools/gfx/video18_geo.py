"""Public-domain coastlines for video 18: Natural Earth (sea coasts 1:10m, lakes 1:50m) and US Census cartographic boundaries
(lake shores on the US side). -> video-18/geo.npz : list of land rings for the Atlantic view and a land mask turned into rings for the lakes."""
import json,numpy as np,cv2
D='/tmp/claude-0/s/729602691736/scratchpad/u/geo/'
def topo(p,obj):
    d=json.load(open(p)); s,t=d['transform']['scale'],d['transform']['translate']; A=[]
    for a in d['arcs']:
        q=np.cumsum(np.array(a,float),0); A.append(q*s+t)
    def ring(ix): return np.vstack([ (A[i] if i>=0 else A[~i][::-1])[(1 if k else 0):] for k,i in enumerate(ix)])
    out=[]
    for g in d['objects'][obj]['geometries']:
        P=[g['arcs']] if g['type']=='Polygon' else g['arcs'] if g['type']=='MultiPolygon' else []
        out.append((g.get('id'),g.get('properties'),[[ring(r) for r in p] for p in P]))
    return out
land=topo(D+'world-atlas/package/land-10m.json','land'); countries=topo(D+'world-atlas/package/countries-10m.json','countries')
lakes=topo(D+'sane-topojson/package/dist/north-america_50m.json','lakes'); states=topo(D+'us-atlas/package/states-10m.json','states')
ca=[c for c in countries if (c[1] or {}).get('name')=='Canada'][0]
# ---- the lakes: a mask on a fine grid, then rings
X0,X1,Y0,Y1,S=-93.2,-73.0,40.6,49.6,240      # 240 cells to a degree: about 340 m by 460 m
w,h=int((X1-X0)*S),int((Y1-Y0)*S); px=lambda r:np.round(np.c_[(r[:,0]-X0)*S,(Y1-r[:,1])*S]*16).astype(np.int32)
def fill(polys,m,v=1):
    for p in polys:
        q=np.zeros_like(m); cv2.fillPoly(q,[px(p[0])],1,cv2.LINE_8,4)
        for hole in p[1:]: cv2.fillPoly(q,[px(hole)],0,cv2.LINE_8,4)
        m[q>0]=v
near=lambda polys:[p for p in polys if p[0][:,0].max()>X0-2 and p[0][:,0].min()<X1+2 and p[0][:,1].max()>Y0-2 and p[0][:,1].min()<Y1+2]
US=np.zeros((h,w),np.uint8); [fill(near(s[2]),US) for s in states]
CA=np.zeros((h,w),np.uint8); fill(near(ca[2]),CA)
LK=np.zeros((h,w),np.uint8); big=[p for l in lakes for p in near(l[2]) if (np.ptp(p[0][:,0])*np.ptp(p[0][:,1]))>.05]; fill(big,LK)
SEA=np.zeros((h,w),np.uint8); LD=np.zeros((h,w),np.uint8); fill(near(land[0][2]),LD)
water=np.where(CA>0,LK,1-US).astype(np.uint8); water[(CA==0)&(US==0)&(LD==0)]=1
water=cv2.morphologyEx(water,cv2.MORPH_OPEN,np.ones((2,2),np.uint8)); n,lab,st,_=cv2.connectedComponentsWithStats(water,connectivity=8)
keep=np.zeros_like(water); 
for k in range(1,n):
    if st[k,4]>900: keep[lab==k]=1
c,hi=cv2.findContours(keep,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); rings=[]
for k,q in enumerate(c):
    if len(q)<24: continue
    q=q[:,0,:].astype(float); a=np.r_[q[-6:],q,q[:6]]; ker=np.hanning(7)[1:-1]; ker/=ker.sum(); s=np.c_[np.convolve(a[:,0],ker,'same'),np.convolve(a[:,1],ker,'same')][6:-6]
    e=cv2.approxPolyDP(s.astype(np.float32).reshape(-1,1,2),.45,True)[:,0,:]; rings.append((np.c_[X0+e[:,0]/S,Y1-e[:,1]/S].astype(np.float32),hi[0][k][3]>=0))
print(len(rings),'lake rings',sum(len(r) for r,_ in rings),'points; biggest',sorted([len(r) for r,_ in rings])[-6:])
# ---- the Atlantic
B=(-132,12,30,64); atl=[]
for p in land[0][2]:
    r=p[0]
    if r[:,0].max()<B[0] or r[:,0].min()>B[1] or r[:,1].max()<B[2] or r[:,1].min()>B[3] or np.ptp(r[:,0])*np.ptp(r[:,1])<.004: continue
    m=(r[:,0]>B[0]-8)&(r[:,0]<B[1]+8)&(r[:,1]>B[2]-8)&(r[:,1]<B[3]+8); 
    if len(r)>4000: r=np.where(m[:,None],r,np.nan); 
    e=r[~np.isnan(r[:,0])] if not np.isnan(r).any() else np.c_[np.clip(p[0][:,0],B[0]-8,B[1]+8),np.clip(p[0][:,1],B[2]-8,B[3]+8)]
    e=cv2.approxPolyDP(e.astype(np.float32).reshape(-1,1,2),.012,True)[:,0,:]; atl.append(e.astype(np.float32))
print(len(atl),'sea rings',sum(map(len,atl)),'points')
np.savez_compressed('/home/user/YouTube-/video-18/geo.npz',lake_xy=np.vstack([r for r,_ in rings]),lake_n=np.array([len(r) for r,_ in rings]),lake_isle=np.array([i for _,i in rings]),sea_xy=np.vstack(atl),sea_n=np.array([len(a) for a in atl]))
V=np.zeros((int(h/3),int(w/3),3),np.uint8)+40
for r,isle in rings: cv2.polylines(V,[np.round(px(r)/16/3).astype(np.int32)],True,(90,200,255) if isle else (235,235,235),1,cv2.LINE_AA)
cv2.imwrite('/tmp/claude-0/s/729602691736/scratchpad/u/geo_test.png',V); import os; print(V.shape,os.path.getsize('/home/user/YouTube-/video-18/geo.npz'))
