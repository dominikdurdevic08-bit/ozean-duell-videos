import math, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0,"."); from animals import animal
BF="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def F(s): return ImageFont.truetype(BF,int(s))
YEL=(255,225,60,255)
def grad(w,h,top=(18,100,160),bot=(2,16,45)):
    g=np.linspace(0,1,h)[:,None,None]; a=(np.array(top)*(1-g)+np.array(bot)*g).repeat(w,axis=1)
    return Image.fromarray(a.astype(np.uint8)).convert("RGBA")
def rays(img,n=9,alpha=40):
    w,h=img.size; L=Image.new("L",(w,h),0); d=ImageDraw.Draw(L)
    for i in range(n):
        x=i*w/n+w*0.03*math.sin(i*1.7); ww=w*0.025
        d.polygon([(x,0),(x+ww,0),(x+ww*3+w*0.06,h),(x+w*0.03,h)],fill=alpha+int(15*math.sin(i*2.1)))
    L=L.filter(ImageFilter.GaussianBlur(w//80)); ov=Image.new("RGBA",(w,h),(200,240,255,0)); ov.putalpha(L)
    img.alpha_composite(ov)
def bubbles(img,n,seed=1):
    import random; R=random.Random(seed); d=ImageDraw.Draw(img); w,h=img.size
    for _ in range(n):
        x,y,r=R.uniform(0,w),R.uniform(0,h),R.uniform(w*0.004,w*0.012)
        d.ellipse([x-r,y-r,x+r,y+r],outline=(220,245,255,140),width=max(2,int(r*0.18))); d.ellipse([x-r*.5,y-r*.6,x-r*.1,y-r*.2],fill=(255,255,255,150))
def glowpaste(img,lay,x,y,col):
    pad=60; big=Image.new("RGBA",(lay.width+2*pad,lay.height+2*pad),(0,0,0,0)); big.alpha_composite(lay,(pad,pad))
    a=big.split()[3].filter(ImageFilter.GaussianBlur(22)).point(lambda v:min(255,v*2)); gl=Image.new("RGBA",big.size,col); gl.putalpha(a)
    img.alpha_composite(gl,(x-pad,y-pad)); img.alpha_composite(lay,(x,y))
def txt(d,s,cx,y,size,fill,stroke):
    f=F(size); w=d.textlength(s,font=f); d.text((cx-w/2,y),s,font=f,fill=fill,stroke_width=stroke,stroke_fill=(5,15,35,255))
# ---- profile picture 800x800
P=800; img=grad(P,P); rays(img,6,45)
d=ImageDraw.Draw(img); d.polygon([(0,P),(0,0),(P*0.48,0),(P*0.52,P)],fill=(220,40,60,70)); d.polygon([(P,0),(P,P),(P*0.52,P),(P*0.48,0)],fill=(40,120,240,70))
o=animal("orca",470,0.4).transpose(Image.FLIP_LEFT_RIGHT); sh=animal("shark",450,0.9)
glowpaste(img,o,(P-o.width)//2-30,250-o.height//2,(255,60,80,200)); glowpaste(img,sh,(P-sh.width)//2+30,575-sh.height//2,(60,150,255,200))
d=ImageDraw.Draw(img); txt(d,"VS",P/2,322,130,YEL,12)
bubbles(img,14,3)
mask=Image.new("L",(P,P),0); ImageDraw.Draw(mask).ellipse([0,0,P,P],fill=255)
img.convert("RGB").save("/home/user/shorts/kanal/profilbild_800x800.png")
prev=img.copy(); bg=Image.new("RGBA",(P,P),(255,255,255,255)); bg.paste(prev,(0,0),mask); bg.convert("RGB").resize((300,300)).save("pp_prev.png")
# ---- banner 2560x1440, safe area 1546x423 centered
BW,BH=2560,1440; img=grad(BW,BH,(16,95,155),(2,14,40)); rays(img,12,40); bubbles(img,26,5)
cy=BH//2
items=[("mantis",240,180,cy-420,False),("croc",380,BW-560,cy-430,True),("octo",260,240,cy+260,False),("squid",340,BW-560,cy+290,True)]
for k,size,x,y,fl in items:
    a=animal(k,size,0.3); a=a.transpose(Image.FLIP_LEFT_RIGHT) if not fl else a
    a.putalpha(a.split()[3].point(lambda v:int(v*0.55))); img.alpha_composite(a,(x,y))
o=animal("orca",420,0.4).transpose(Image.FLIP_LEFT_RIGHT); sh=animal("shark",420,0.9)
glowpaste(img,o,BW//2-773-o.width+40,cy-o.height//2-10,(255,60,80,180)); glowpaste(img,sh,BW//2+773-40,cy-sh.height//2-10,(60,150,255,180))
d=ImageDraw.Draw(img)
txt(d,"OZEAN DUELL",BW/2,cy-170,175,(255,255,255,255),14)
txt(d,"WER GEWINNT IM MEER?",BW/2,cy+45,62,YEL,8)
s="NEUES DUELL JEDEN TAG"; f=F(40); w=d.textlength(s,font=f)
d.rounded_rectangle([BW/2-w/2-36,cy+135,BW/2+w/2+36,cy+205],radius=35,fill=(230,30,40,255)); d.text((BW/2-w/2,cy+145),s,font=f,fill=(255,255,255,255))
img.convert("RGB").save("/home/user/shorts/kanal/banner_2560x1440.png")
pv=img.copy(); dd=ImageDraw.Draw(pv); dd.rectangle([BW/2-773,cy-211,BW/2+773,cy+211],outline=(0,255,0,255),width=6)
pv.convert("RGB").resize((1280,720)).save("banner_prev.png")
