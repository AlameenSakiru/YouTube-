"""Video 13, thumb-5: Flow image 030 (the torn hull on the lake bed, an ROV) with ONE PIECE / OR TWO? (white, then yellow). Made 16 Dec after launch."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import numpy as np
F='/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
src=Image.open('/home/user/YouTube-/video-13/images/030.jpg').convert('RGB')
im=src.resize((1290,720),Image.LANCZOS).crop((5,0,1285,720))
im=ImageEnhance.Contrast(im).enhance(1.12); im=ImageEnhance.Brightness(im).enhance(1.08)
# darken the top-left for the text
g=np.zeros((720,1280),np.float32)
yy,xx=np.mgrid[0:720,0:1280]
g=np.clip(1-((xx/900)**2+(yy/420)**2),0,1)*0.55
a=np.asarray(im).astype(np.float32)*(1-g[...,None]); im=Image.fromarray(a.clip(0,255).astype(np.uint8))
def line(txt,size,fill,x,y,squeeze=0.86):
    f=ImageFont.truetype(F,size)
    bb=f.getbbox(txt); w,h=bb[2]-bb[0]+20,bb[3]+30
    L=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(L); d.text((10-bb[0],5),txt,font=f,fill=fill)
    L=L.resize((int(w*squeeze),h),Image.LANCZOS)
    sh=Image.new('RGBA',L.size,(0,0,0,0)); sh.putalpha(L.split()[3].point(lambda v:int(v*0.85)))
    sh=sh.filter(ImageFilter.GaussianBlur(10))
    im.paste(Image.new('RGB',L.size,(0,0,0)),(x+6,y+8),sh); im.paste(L,(x,y),L)
    return L.size
w1,h1=line('ONE PIECE',134,(246,243,236),40,24,0.84)
line('OR TWO?',134,(234,184,48),40,24+h1-34,0.84)
im.save('/home/user/YouTube-/video-13/thumbnails/thumb-5-one-piece-or-two.jpg',quality=92)
s=Image.new('RGB',(520,160),(20,20,20)); s.paste(im.resize((246,138),Image.LANCZOS),(8,11)); s.paste(im.resize((168,94),Image.LANCZOS),(270,33))
s.save('/tmp/claude-0/s/729602691736/scratchpad/thumb5-small.png')
