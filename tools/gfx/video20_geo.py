"""Green Bay without its water, from NOAA's depth grid of Lake Michigan (3 arc-seconds).
The grid: https://www.ngdc.noaa.gov/mgg/greatlakes/michigan/data/netcdf/michigan_lld.grd.gz (unpack it, then: python3 video20_geo.py /path/to/mich.grd)."""
import os,sys,numpy as np,cv2; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import video19_geo as G
f=os.environ.get('MICH_GRD') or (sys.argv[1] if len(sys.argv)>1 else 'mich.grd'); V,_=G.netcdf(f); rd=lambda k: np.fromfile(f,V[k][1],int(np.prod(V[k][0])),offset=V[k][2]).reshape(V[k][0]).astype(np.float64)
X,Y,Z=rd('x'),rd('y'),rd('z').astype(np.float32); M=1200
if Y[0]>Y[-1]: Y=Y[::-1]; Z=Z[::-1]
# the bay with its islands
W,E_,S,N=-88.0,-86.2,44.48,46.05; c0,c1=np.searchsorted(X,[W,E_]); r0,r1=np.searchsorted(Y,[S,N]); z=Z[r0:r1,c0:c1][::-1]; x=X[c0:c1]; y=Y[r0:r1][::-1]          # north up
def px(lat,lon): return (lon-x[0])/(x[1]-x[0]),(y[0]-lat)/(y[0]-y[1])
BORDER=[(45.290,-86.975),(45.305,-86.955),(45.335,-86.93),(45.41,-86.86),(45.425,-86.82),(45.50,-86.765),(45.515,-86.70),(45.525,-86.665),(45.565,-86.64),(45.605,-86.62)]
def baymask():
    P=[px(*p) for p in BORDER]+[px(45.70,-86.55),px(46.05,-86.60),px(46.05,-88.0),px(44.48,-88.0),px(44.48,-87.80),px(44.80,-87.38),px(45.1,-87.12),px(45.25,-87.0)]; m=np.zeros(z.shape,np.uint8); cv2.fillPoly(m,[np.int32(np.round(P))],1); return m.astype(bool)
if __name__=='__main__':
    B=baymask(); wet=B&(z<-.05); kmx=111.32*np.cos(np.radians(y))[:,None]*(x[1]-x[0]); kmy=110.95*(y[0]-y[1]); A=(kmx*kmy)*np.ones_like(z)
    a=A[wet].sum(); d=-z[wet]; mean=(d*A[wet]).sum()/a; i=np.argmin(np.where(wet,z,0)); r,c=np.unravel_index(i,z.shape); print('area km2 %.0f = %.0f sq mi | mean depth %.1f m = %.0f ft | deepest %.1f m = %.0f ft at %.3f, %.3f'%(a,a*.3861,mean,mean*3.2808,-z[r,c],-z[r,c]*3.2808,y[r],x[c]))
    for lim in (3.05,6.1,9.14,18.3,30.5,45.7): print('shallower than %3.0f ft: %4.1f%% of the bay'%(lim*3.2808,100*A[wet][d<lim].sum()/a))
    for n,la,lo in (('Fox River mouth',44.545,-87.99),('Long Tail Point',44.60,-87.97),('Green Island',45.055,-87.49),('Hackley area, 2 mi NE of Green I.',45.08,-87.46),('Chambers Island SE',45.16,-87.33),('Sturgeon Bay mouth',44.90,-87.43),('Deaths Door',45.29,-86.95),('Rock Island passage',45.44,-86.79),('Washington I. delta',45.38,-86.70)):
        cc,rr=px(la,lo); w=z[max(0,int(rr)-3):int(rr)+4,max(0,int(cc)-3):int(cc)+4]; print('%-34s about %.0f ft (cells %.0f to %.0f)'%(n,-np.median(w)*3.2808,-w.max()*3.2808,-w.min()*3.2808))
    zz=cv2.GaussianBlur(z,(0,0),.8); gy,gx=np.gradient(zz*14,90.0,62.0); n=np.dstack([-gx,gy,np.ones_like(gx)]); n/=np.linalg.norm(n,axis=2,keepdims=True); L=np.array([-.55,.55,.63]); sh=np.clip((n*L).sum(2),0,1)
    dd=np.clip(-z,0,60)/60; col=np.dstack([np.interp(dd,[0,.15,.4,.7,1],v) for v in ([150,120,96,70,44],[190,170,140,110,78],[214,196,160,120,84])]); im=col*(.35+.95*sh[...,None]); land=z>=-.05; im[land]=np.array([70,92,74])*(.5+.7*sh[land])[:,None]; im=np.clip(im,0,255).astype(np.uint8)
    asp=np.cos(np.radians(45.25)); out=cv2.resize(im,(int(z.shape[1]*asp*1.0),z.shape[0]),interpolation=cv2.INTER_AREA); cv2.imwrite('bay.jpg',out,[1,90]); print(out.shape)
