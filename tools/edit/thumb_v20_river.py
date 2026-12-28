"""Thumbnail from the real floor: the old river bed in the empty bay (NOAA), sharpened and graded; words upper left."""
import sys; sys.path.insert(0,'/home/user/YouTube-/tools/gfx')
import video20_land as L, video20 as V, cv2, numpy as np, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
P=os.path.join(V.V20,'build','thumb-river.npz')
if not os.path.exists(P):
    w={}; im,at=L.view(V.camera({'a':'45.875,-86.985,7600,190,.20,46'},0,1),'morning',-33.5,size=(2560,1440),steps=1500,want=w); np.savez(P,im=im,depth=w['depth'].astype(np.float32),dist=w['dist'].astype(np.float32))
Z=np.load(P); im=Z['im'].astype(np.float32)/255; dep=Z['depth']; far=Z['dist']
y=np.linspace(0,1,im.shape[0])[:,None,None]; lum=im@np.float32([.3,.59,.11]); blue=cv2.GaussianBlur((dep>.05).astype(np.float32),(0,0),1.1)[...,None]; deepk=np.clip(dep/7,0,1)[...,None]; near=np.clip(1-far/90000,0,1)[...,None]
c=np.clip((im-.47)*1.42+.43,0,1); c=c*np.float32((1.02,.97,.88)); riv=(np.float32((.24,.80,.86))*(1-deepk)+np.float32((.02,.40,.62))*deepk)*(.50+.95*lum[...,None]); riv=riv*near+c*(1-near)*.9+np.float32((.06,.16,.22))*(1-near)*.5; c=c*(1-0.90*blue)+riv*0.90*blue; glow=cv2.GaussianBlur(blue[...,0],(0,0),26)[...,None]; c=np.clip(c+glow*np.float32((.0,.10,.16))*(1-blue),0,1)
sky=np.clip(1-(y-.17)/.05,0,1); top=np.float32((.05,.10,.20))*(1-y/.24)+np.float32((.62,.42,.30))*(y/.24); c=c*(1-sky)+ (top*.85+c*.25)*sky; yy,xx=np.mgrid[0:1440,0:2560]; v=1-.55*np.clip(np.hypot((xx-1380)/1650,(yy-820)/980)-.55,0,1); c=np.clip(c*v[...,None],0,1)
b=Image.fromarray((c*255).astype(np.uint8)).resize((1280,720),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6,90,2)); F='/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
def words(img,L_,x,y,size,fill,gap=.94):
    f=ImageFont.truetype(F,size); sh=Image.new('RGBA',img.size,(0,0,0,0)); d=ImageDraw.Draw(sh)
    for i,l in enumerate(L_): d.text((x+5,y+i*size*gap+7),l,font=f,fill=(0,0,0,235),stroke_width=9,stroke_fill=(0,0,0,235))
    img=Image.alpha_composite(img.convert('RGBA'),sh.filter(ImageFilter.GaussianBlur(7))); d=ImageDraw.Draw(img); [d.text((x,y+i*size*gap),l,font=f,fill=fill if isinstance(fill,str) else fill[i],stroke_width=4,stroke_fill='#0B1016') for i,l in enumerate(L_)]; return img
t=words(b,['WHAT CUT','THIS?'],36,14,132,['#FFFFFF','#FFC928']); t.convert('RGB').save('/home/user/YouTube-/video-20/thumbnails/thumb-1-what-cut-this.jpg',quality=93)
