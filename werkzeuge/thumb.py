import math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
import long as Lm
W,H=1920,1080
arr=np.clip((Lm.BG+Lm.rays(2.0))*Lm.VIG,0,255).astype(np.uint8); img=Image.fromarray(arr).convert("RGBA")
ov=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
d.polygon([(0,H),(0,0),(860,0),(1060,H)],fill=(200,30,50,90)); d.polygon([(W,0),(W,H),(1060,H),(860,0)],fill=(30,110,230,90))
img=Image.alpha_composite(img,ov)
Lm.place(img,"orca",0.4,520,600,900,flip=True,glow=(255,60,80,220))
Lm.place(img,"shark",0.9,1420,640,900,glow=(60,150,255,220))
ov=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
Lm.text_c(d,"VS",470,230,Lm.YEL,16)
Lm.text_c(d,"TOP 5 OZEAN-DUELLE",40,150,Lm.WHITE,14)
Lm.text_c(d,"WER GEWINNT?",870,130,Lm.YEL,14)
img=Image.alpha_composite(img,ov).convert("RGB")
img.resize((1280,720),Image.LANCZOS).save("/home/user/shorts/top5_ozean_duelle/thumbnail.jpg",quality=92)
