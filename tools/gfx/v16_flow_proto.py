import json, numpy as np, cv2, subprocess, sys
B='/tmp/claude-0/s/729602691736/scratchpad/v16pics/glerl3/'
OUT=sys.argv[1]
d=json.load(open(B+'surface-vectors.json')); frames=d['frames']
land=cv2.imread(B+'surface-vectors-land.png',0)>0
# source area: x 14..886, y 55..608 -> output 1920x1080
SX0,SX1,SY0,SY1=14,886,55,608
W,H=1920,1080
sx=W/(SX1-SX0); sy=H/(SY1-SY0)
# grids in source coordinates
gx,gy=np.meshgrid(np.arange(SX0,SX1,4.0),np.arange(SY0,SY1,4.0))
gpts=np.stack([gx.ravel(),gy.ravel()],1)
landg=land[gy.astype(int),gx.astype(int)]
def field(k):
    v=np.array(frames[k],float)
    c=v[:,:2]+v[:,2:]*0.5; uv=v[:,2:]
    d2=((gpts[:,None,:]-c[None,:,:])**2).sum(-1)
    idx=np.argpartition(d2,6,axis=1)[:,:6]
    dist=np.sqrt(np.take_along_axis(d2,idx,1))
    w=1/(dist+3)**2; f=(uv[idx]*w[...,None]).sum(1)/w.sum(1)[:,None]
    f=f.reshape(gx.shape+(2,)); f[landg]=0
    return f
cache={}
def F(k):
    if k not in cache: cache[k]=field(k)
    return cache[k]
def sample(f,x,y):
    i=np.clip(((y-SY0)/4).astype(int),0,f.shape[0]-1); j=np.clip(((x-SX0)/4).astype(int),0,f.shape[1]-1)
    return f[i,j,0],f[i,j,1]
# land mask at output size, background
landO=cv2.resize(land[SY0:SY1,SX0:SX1].astype(np.uint8)*255,(W,H),interpolation=cv2.INTER_LINEAR)
bg=np.zeros((H,W,3),np.float32); bg[:]=(0.20,0.12,0.055)  # BGR deep lake blue water
lf=(landO/255.0)[...,None]
landcol=np.array([0.085,0.075,0.065],np.float32)
edge=cv2.Canny(landO,50,150); edge=cv2.GaussianBlur(edge.astype(np.float32)/255,(0,0),2.0)[...,None]
base=bg*(1-lf)+landcol*lf+edge*np.array([0.62,0.58,0.52],np.float32)*0.55
rng=np.random.default_rng(1)
water=np.argwhere(~land[SY0:SY1,SX0:SX1])
N=2200
def spawn(n):
    p=water[rng.integers(0,len(water),n)]; return p[:,1]+SX0+rng.random(n), p[:,0]+SY0+rng.random(n)
px,py=spawn(N); age=rng.integers(0,60,N).astype(float)
acc=np.zeros((H,W,3),np.float32)
FPS=30; T=10.0; NF=int(FPS*T); K0,K1=140,236
amber=np.array([0.18,0.62,0.95],np.float32); teal=np.array([0.80,0.72,0.15],np.float32)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','18','-pix_fmt','yuv420p',OUT],stdin=subprocess.PIPE)
font=cv2.FONT_HERSHEY_SIMPLEX
for fi in range(NF):
    k=K0+(K1-K0)*fi/(NF-1); k0=int(k); fr=k-k0; k1=min(k0+1,len(frames)-1)
    f=(1-fr)*F(k0)+fr*F(k1)
    u,v=sample(f,px,py)
    sp=0.10
    nx,ny=px+u*sp,py+v*sp
    # draw segments
    acc*=0.84
    X0=((px-SX0)*sx).astype(int); Y0=((py-SY0)*sy).astype(int); X1=((nx-SX0)*sx).astype(int); Y1=((ny-SY0)*sy).astype(int)
    spd=np.hypot(u,v); lum=np.clip(spd/22,0.22,1.0)
    east=np.clip(0.5+u/(spd+1e-6)*0.5,0,1)
    for i in range(N):
        c=(amber*east[i]+teal*(1-east[i]))*lum[i]
        cv2.line(acc,(X0[i],Y0[i]),(X1[i],Y1[i]),c.tolist(),1,cv2.LINE_AA)
    px,py=nx,ny; age+=1
    # respawn: on land, out of bounds, too old
    ix=np.clip(px.astype(int),0,land.shape[1]-1); iy=np.clip(py.astype(int),0,land.shape[0]-1)
    bad=land[iy,ix]|(px<SX0)|(px>=SX1)|(py<SY0)|(py>=SY1)|(age>45)
    nb=int(bad.sum())
    if nb: px[bad],py[bad]=spawn(nb); age[bad]=0
    img=np.clip(base+acc*(1-lf)*1.0,0,1)
    out=(img*255).astype(np.uint8)
    day=1+k/24
    nb=f[int((360-SY0)/4):int((480-SY0)/4), int((370-SX0)/4):int((520-SX0)/4), 0]
    mu=float(nb[nb!=0].mean()) if (nb!=0).any() else 0.0
    mu = mu if abs(mu)>1.5 else 0.0
    col=(60,170,240) if mu>0 else (190,160,30)
    cv2.rectangle(out,(1460,70),(1840,150),(25,20,15),-1)
    cv2.putText(out,'AT THE NARROWS',(1480,100),font,0.6,(200,205,210),1,cv2.LINE_AA)
    cv2.putText(out,('FLOWING EAST  >>' if mu>0 else ('<<  FLOWING WEST' if mu<0 else 'TURNING')),(1480,138),font,0.95,(col if mu!=0 else (200,205,210)),2,cv2.LINE_AA)
    cv2.putText(out,'DAY %d'%int(day),(80,110),font,1.6,(235,240,242),3,cv2.LINE_AA)
    cv2.putText(out,'NOAA GLERL MODEL  |  SURFACE CURRENTS, HOUR BY HOUR  |  REDRAWN',(80,1030),font,0.7,(200,210,215),1,cv2.LINE_AA)
    cv2.putText(out,'LAKE MICHIGAN',(110,420),font,1.2,(220,225,228),2,cv2.LINE_AA)
    cv2.putText(out,'LAKE HURON',(1560,300),font,1.2,(220,225,228),2,cv2.LINE_AA)
    p.stdin.write(out.tobytes())
p.stdin.close(); p.wait(); print('done')
