import math, numpy as np
from PIL import Image, ImageDraw
TOON=False  # cartoon.py setzt True: große Comic-Augen
def _fish(kind,L,t,d,Wd,Hd):
    cy=Hd*0.52; x0=L*0.03
    P=dict(orca=dict(amp=.03,spd=.6),shark=dict(amp=.045,spd=.9),mega=dict(amp=.04,spd=.7),bull=dict(amp=.045,spd=.9),
           blue=dict(amp=.035,spd=.5),sperm=dict(amp=.03,spd=.5),hump=dict(amp=.035,spd=.45))[kind]
    def sp(u): return cy+L*P['amp']*math.sin(2*math.pi*(u*0.9-t*P['spd']))*u**2.2
    def h(u):
        if kind=="orca":
            if u<0.2: return L*0.11*max(0.0,1-(1-u/0.2)**2)**0.5
            return L*0.11*max(0.06,1-((u-0.18)/0.7)**1.4*0.94)
        if kind in("shark","mega","bull"):
            th={"shark":.085,"mega":.095,"bull":.1}[kind]; s0={"shark":.12,"mega":.15,"bull":.35}[kind]
            if u<0.3:
                base=th*(0.45+0.55*(u/0.3)**0.8)
                if u<0.1: base*=math.sqrt(max(0,1-((0.1-u)/0.1)**2))*0.85+0.15*(u/0.1)
                return L*base
            return L*th*max(0.07,1-((u-0.3)/0.58)**1.3*0.93)
        if kind=="blue":
            if u<0.22: return L*0.075*max(0.0,1-(1-u/0.22)**2)**0.5
            return L*0.075*max(0.07,1-((u-0.22)/0.66)**1.5*0.93)
        if kind=="hump":
            if u<0.3: return L*0.1*max(0.0,1-(1-u/0.3)**2)**0.55
            return L*0.1*max(0.07,1-((u-0.3)/0.6)**1.4*0.93)
        if kind=="sperm":
            if u<0.36: return L*0.105*(0.88+0.12*math.sin(u/0.36*math.pi/2))
            return L*0.105*max(0.06,1-((u-0.36)/0.52)**1.2*0.94)
    us=np.concatenate([np.linspace(0,0.06,16),np.linspace(0.065,0.88,62)])
    top=[(x0+u*L,sp(u)-h(u)) for u in us]; bot=[(x0+u*L,sp(u)+h(u)) for u in us]
    if kind in("shark","mega","bull"):
        lift=lambda u: -L*0.03*max(0,1-u/0.25)**2
        top=[(x,y+lift(u)) for (x,y),u in zip(top,us)]; bot=[(x,y+lift(u)*0.4) for (x,y),u in zip(bot,us)]
    if kind=="sperm": top=[(x0+u*L,sp(u)-h(u)) for u in us]; top[0]=(x0+L*0.004,sp(0)-h(0)*0.8)
    ue=0.88; ex,ey=x0+ue*L,sp(ue); ang=math.atan2(sp(ue)-sp(ue-0.02),L*0.02)
    def R(px,py): return (ex+px*math.cos(ang)-py*math.sin(ang), ey+px*math.sin(ang)+py*math.cos(ang))
    C=dict(orca=((22,24,32),(245,248,252)),shark=((105,122,140),(240,244,248)),mega=((62,72,88),(215,222,230)),
           bull=((125,122,108),(235,232,222)),blue=((60,92,130),(150,182,205)),sperm=((78,78,86),(120,120,128)),hump=((48,58,74),(205,212,220)))[kind]
    dark=C[0]+(255,); light=C[1]+(255,)
    def belly(u0,u1,topf,n=50):
        uu=np.linspace(u0,u1,n)
        up=[(x0+u*L,sp(u)+h(u)*topf(u)) for u in uu]; lo=[(x0+u*L,sp(u)+h(u)*0.999) for u in uu]
        return up+lo[::-1]
    if kind in("shark","mega","bull"):
        s=L*0.2; d.polygon([R(-L*.02,-L*.02),R(s*.75,-s*.95),R(s*.85,-s*.85),R(s*.35,0),R(s*.6,s*.55),R(s*.5,s*.6),R(-L*.02,L*.02)],fill=dark)
    else:
        fl,fw=L*0.1,L*0.13; d.polygon([R(0,0),R(fl*.6,-fw*.55),R(fl*1.15,-fw*.62),R(fl*.75,-fw*.25),R(fl*.55,0),R(fl*.75,fw*.25),R(fl*1.15,fw*.62),R(fl*.6,fw*.55)],fill=dark)
    pu=0.28; px,py=x0+pu*L,sp(pu)+h(pu)*0.55; fa=0.6+0.2*math.sin(t*2.4)
    shade=tuple(max(0,c-20) for c in C[0])+(255,)
    if kind in("shark","mega","bull"): d.polygon([(px-L*.03,py),(px+L*.04,py),(px+L*.02+math.cos(fa)*L*.19,py+math.sin(fa)*L*.16)],fill=shade)
    elif kind=="orca":
        pa=0.75+0.12*math.sin(t*2.4); ca,sa=math.cos(pa),math.sin(pa)
        cx_,cy_=px+ca*L*.06,py+sa*L*.06; A,B=L*.075,L*.033
        d.polygon([(cx_+A*math.cos(k)*ca-B*math.sin(k)*sa, cy_+A*math.cos(k)*sa+B*math.sin(k)*ca) for k in np.linspace(0,2*math.pi,30)],fill=shade)
    elif kind=="hump":
        fa2=0.62+0.12*math.sin(t*1.8); ln=L*0.27; ca,sa=math.cos(fa2),math.sin(fa2); nx,ny=-sa,ca
        def fp(k,side): w=L*.032*(1-k**1.6)+L*.004; return (px+L*.01+ca*ln*k+side*nx*w, py+sa*ln*k+side*ny*w)
        pts=[fp(k,-1) for k in np.linspace(0,1,14)]+[fp(k,1) for k in np.linspace(1,0,14)]
        d.polygon(pts,fill=(225,230,236,255))
        for k in np.linspace(.15,.85,5):
            bx,by=fp(k,-1); rr=L*.007; d.ellipse([bx-rr,by-rr,bx+rr,by+rr],fill=(150,158,170,255))
    else: d.polygon([(px-L*.02,py),(px+L*.03,py),(px+L*.03+math.cos(fa)*L*.13,py+math.sin(fa)*L*.13),(px-L*.01+math.cos(fa)*L*.13,py+math.sin(fa)*L*.11)],fill=shade)
    d.polygon(top+bot[::-1],fill=dark)
    if kind=="orca":
        d.polygon(belly(0.0,0.56,lambda u:0.15+0.85*(u/0.56)**1.6),fill=light)
        d.polygon([(x0+u*L,sp(u)+h(u)*(1-0.9*math.sin((u-0.55)/0.2*math.pi))) for u in np.linspace(0.55,0.75,12)],fill=light)
        eu=0.2; d.ellipse([x0+eu*L,sp(eu)-h(eu)*.55,x0+(eu+.09)*L,sp(eu)-h(eu)*.15],fill=light)
        du=0.47; dx,dy=x0+du*L,sp(du)-h(du)*0.9
        d.polygon([(dx-L*.06,dy+L*.01),(dx-L*.01,dy-L*.12),(dx+L*.005,dy-L*.2),(dx+L*.03,dy-L*.12),(dx+L*.04,dy+L*.01)],fill=dark)
        d.ellipse([dx-L*.02,dy+L*.005,dx+L*.12,dy+L*.04],fill=(150,155,165,255))
        d.line([(x0+.012*L,sp(.012)+h(.012)*.1),(x0+.12*L,sp(.12)+h(.12)*.3)],fill=(10,10,12,255),width=int(L*.006))
        e=(x0+.15*L,sp(.15)-h(.15)*.1)
    elif kind in("shark","mega","bull"):
        d.polygon(belly(0.0,0.8,lambda u:(0.05+0.12*math.sin(u*40))*(1-(u/0.8)**3)+(u/0.8)**3),fill=light)
        du=0.4; dx,dy=x0+du*L,sp(du)-h(du)*0.95; dh={"shark":.17,"mega":.16,"bull":.12}[kind]
        d.polygon([(dx-L*.07,dy+L*.01),(dx,dy-L*dh),(dx+L*.04,dy-L*dh*.88),(dx+L*.05,dy+L*.01)],fill=dark)
        for k in range(5):
            gu=0.22+k*0.025; gx=x0+gu*L; d.line([(gx,sp(gu)-h(gu)*.35),(gx-L*.008,sp(gu)+h(gu)*.3)],fill=shade,width=max(1,int(L*.004)))
        mp=[(x0+u*L,sp(u)+h(u)*0.55) for u in np.linspace(0.03,0.17,9)]
        d.line(mp,fill=(60,30,40,255),width=int(L*.007)); tz=L*(.02 if kind=="mega" else .012)
        for i in range(len(mp)-1):
            (a,b),(c,e2)=mp[i],mp[i+1]; d.polygon([(a,b),(c,e2),((a+c)/2,(b+e2)/2-tz)],fill=(255,255,255,255))
        e=(x0+.12*L,sp(.12)-h(.12)*.25)
    elif kind=="blue":
        d.polygon(belly(0.0,0.66,lambda u:0.25+0.75*(u/0.66)**2.5),fill=light)
        for g in range(7):
            k=g/7; ue=0.3+0.14*math.sin(k*math.pi); d.line([(x0+u*L,sp(u)+h(u)*(0.38+k*0.58)) for u in np.linspace(.03,ue,16)],fill=(120,155,185,255),width=max(1,int(L*.003)))
        du=.74; dx,dy=x0+du*L,sp(du)-h(du)*.9; d.polygon([(dx-L*.025,dy+2),(dx+L*.012,dy-L*.025),(dx+L*.02,dy+2)],fill=dark)
        d.line([(x0+.01*L,sp(.01)+h(.01)*.1),(x0+.16*L,sp(.16)+h(.16)*.32)],fill=(25,40,60,255),width=int(L*.006))
        e=(x0+.17*L,sp(.17)+h(.17)*.05)
    elif kind=="hump":
        d.polygon(belly(0.0,0.6,lambda u:0.3+0.7*(u/0.6)**2),fill=light)
        for g in range(6):
            k=g/6; d.line([(x0+u*L,sp(u)+h(u)*(0.42+k*0.52)) for u in np.linspace(.03,.42,14)],fill=(150,160,175,255),width=max(1,int(L*.004)))
        du=.66; dx,dy=x0+du*L,sp(du)-h(du)*.92; d.polygon([(dx-L*.04,dy+3),(dx-L*.005,dy-L*.03),(dx+L*.015,dy+3)],fill=dark)
        for k in range(6):
            u=0.02+k*0.025; kx,ky=x0+u*L,sp(u)-h(u)*0.75; rr=L*.007; d.ellipse([kx-rr,ky-rr,kx+rr,ky+rr],fill=(80,92,110,255))
        d.line([(x0+.01*L,sp(.01)+h(.01)*.1),(x0+.17*L,sp(.17)+h(.17)*.3)],fill=(25,30,40,255),width=int(L*.006))
        e=(x0+.19*L,sp(.19)+h(.19)*.05)
    elif kind=="sperm":
        for k in range(14):
            u=0.4+k*0.032; d.line([(x0+u*L,sp(u)-h(u)*.7),(x0+u*L+L*.01,sp(u)+h(u)*.6)],fill=(95,95,104,255),width=max(1,int(L*.004)))
        jaw=[(x0+u*L,sp(u)+h(u)*(0.75+0.25*u/0.3)) for u in np.linspace(0.06,0.32,10)]
        d.line(jaw,fill=(40,40,46,255),width=int(L*.006))
        for (a,b) in jaw[::2]: d.polygon([(a,b),(a+L*.008,b),(a+L*.004,b-L*.012)],fill=(240,240,235,255))
        for k in range(4): hx=x0+(0.62+k*0.06)*L; hy=sp(0.62+k*.06)-h(0.62+k*.06); d.ellipse([hx-L*.012,hy-L*.012,hx+L*.012,hy+L*.006],fill=dark)
        e=(x0+.31*L,sp(.31)+h(.31)*.2)
    r=L*0.011
    if TOON:
        R2=r*2.3; d.ellipse([e[0]-R2,e[1]-R2,e[0]+R2,e[1]+R2],fill=(255,255,255,255),outline=(15,22,40,255),width=max(2,int(r*0.5)))
        d.ellipse([e[0]-r*1.2+r*0.4,e[1]-r*1.2,e[0]+r*1.2+r*0.4,e[1]+r*1.2],fill=(5,5,8,255)); d.ellipse([e[0]+r*0.1,e[1]-r*0.9,e[0]+r*0.7,e[1]-r*0.3],fill=(255,255,255,255))
    else:
        d.ellipse([e[0]-r,e[1]-r,e[0]+r,e[1]+r],fill=(5,5,8,255)); d.ellipse([e[0]-r*.2,e[1]-r*.7,e[0]+r*.35,e[1]-r*.2],fill=(255,255,255,255))
def _squid(L,t,d,Wd,Hd):
    cy=Hd*0.5; col=(205,80,62,255); dk=(160,55,45,255)
    hx=L*0.55  # head position; arms go left, mantle right
    for k in range(10):
        long=k>=8; ln=L*(0.5 if long else 0.3); base=cy+(k-4.5)*L*0.012
        pts=[]
        for i in range(20):
            s=i/19; x=hx-s*ln; y=base+(k-4.5)*L*0.012*s*2+math.sin(t*2.2+k+s*5)*L*0.03*s
            pts.append((x,y))
        d.line(pts,fill=col,width=max(2,int(L*(0.014 if not long else 0.008))),joint="curve")
        if long: x,y=pts[-1]; d.ellipse([x-L*.03,y-L*.012,x+L*.01,y+L*.012],fill=col)
    m=[(hx+L*0.42*s, cy-L*0.07*math.sin(math.pi*min(1,0.15+s*0.95))*(1-0.3*s)) for s in np.linspace(0,1,30)]
    m2=[(hx+L*0.42*s, cy+L*0.07*math.sin(math.pi*min(1,0.15+s*0.95))*(1-0.3*s)) for s in np.linspace(0,1,30)]
    d.polygon(m+m2[::-1],fill=col)
    tx=hx+L*0.4; d.polygon([(tx-L*.08,cy),(tx+L*.02,cy-L*.06),(tx+L*.03,cy),(tx+L*.02,cy+L*.06)],fill=dk)
    d.ellipse([hx-L*.06,cy-L*.05,hx+L*.03,cy+L*.05],fill=col)
    d.ellipse([hx-L*.045,cy-L*.035,hx+L*.01,cy+L*.02],fill=(250,240,210,255)); d.ellipse([hx-L*.035,cy-L*.025,hx,cy+L*.01],fill=(10,10,15,255))
    for i in range(12): x=hx+L*(0.05+i*0.03); d.ellipse([x,cy-L*.03+i%3*L*.02,x+L*.008,cy-L*.022+i%3*L*.02],fill=dk)
def _octo(L,t,d,Wd,Hd):
    col=(225,110,70,255); dk=(185,80,50,255); cx,cy=Wd*0.5,Hd*0.36
    for k in range(8):
        a0=math.pi*(0.15+0.7*k/7); pts=[]
        for i in range(22):
            s=i/21; r=L*0.08+s*L*0.38; a=a0+math.sin(t*1.8+k*0.9+s*4)*0.35*s
            pts.append((cx+math.cos(a)*r*1.1, cy+L*0.05+math.sin(a)*r*0.9))
        for i in range(len(pts)-1):
            w=int(L*0.05*(1-i/22)+3); d.line([pts[i],pts[i+1]],fill=col,width=w)
        for i in range(3,20,3): x,y=pts[i]; rr=L*0.008*(1-i/22)+2; d.ellipse([x-rr,y-rr,x+rr,y+rr],fill=(255,200,170,255))
    d.ellipse([cx-L*.17,cy-L*.24,cx+L*.17,cy+L*.12],fill=col)
    d.ellipse([cx-L*.12,cy-L*.2,cx-L*.02,cy-L*.12],fill=(245,150,110,255))
    for sx in(-1,1):
        ex=cx+sx*L*.08; ey=cy+L*.02; d.ellipse([ex-L*.045,ey-L*.04,ex+L*.045,ey+L*.04],fill=(255,240,215,255)); d.ellipse([ex-L*.028,ey-L*.016,ex+L*.028,ey+L*.02],fill=(15,15,20,255)); d.ellipse([ex-L*.012,ey-L*.012,ex,ey],fill=(255,255,255,255))
def _mantis(L,t,d,Wd,Hd):
    cy=Hd*0.55; x0=L*0.15
    cols=[(40,170,120),(50,180,140),(60,170,170),(70,150,200),(90,130,220),(110,120,230),(140,110,220)]
    for i in range(7):
        x=x0+L*0.095*(i+1); y=cy+math.sin(t*2+i*.6)*L*.006; w=L*0.07; hh=L*0.09*(1-i*0.06)
        for lg in range(2):
            lx=x+lg*L*.03; d.line([(lx,y+hh*.6),(lx-L*.01,y+hh*1.1+math.sin(t*6+i+lg)*L*.01)],fill=(255,140,60,255),width=max(2,int(L*.01)))
        d.ellipse([x-w,y-hh,x+w,y+hh*.8],fill=cols[i]+(255,),outline=(20,90,70,255),width=max(1,int(L*.004)))
    tx=x0+L*0.72; d.polygon([(tx,cy-L*.02),(tx+L*.12,cy-L*.1),(tx+L*.14,cy),(tx+L*.12,cy+L*.1),(tx,cy+L*.02)],fill=(230,70,90,255))
    d.polygon([(tx+L*.04,cy-L*.02),(tx+L*.12,cy-L*.06),(tx+L*.12,cy+L*.06),(tx+L*.04,cy+L*.02)],fill=(60,140,255,255))
    d.ellipse([x0-L*.02,cy-L*.08,x0+L*.15,cy+L*.07],fill=(30,160,110,255))
    sw=math.sin(t*3)**8  # occasional strike
    for k,(ex,ey) in enumerate([(x0+L*.02,cy-L*.15),(x0+L*.07,cy-L*.17)]):
        d.line([(ex+L*.02,cy-L*.06),(ex,ey)],fill=(30,140,100,255),width=max(2,int(L*.012)))
        d.ellipse([ex-L*.03,ey-L*.035,ex+L*.03,ey+L*.035],fill=(30,200,150,255)); d.ellipse([ex-L*.015,ey-L*.02,ex+L*.015,ey+L*.02],fill=(10,20,30,255))
    ax=x0+L*.02; ay=cy+L*.02; reach=L*(0.08+0.12*sw)
    d.line([(ax,ay),(ax-reach,ay+L*.05)],fill=(255,110,60,255),width=int(L*.035))
    d.ellipse([ax-reach-L*.045,ay+L*.02,ax-reach+L*.02,ay+L*.085],fill=(255,80,60,255),outline=(160,40,30,255),width=max(1,int(L*.006)))
    for k in range(3): d.line([(x0-L*.01,cy-L*.02+k*L*.01),(x0-L*.12,cy-L*.1+k*L*.03+math.sin(t*5+k)*L*.01)],fill=(255,170,90,255),width=max(1,int(L*.005)))
def _croc(L,t,d,Wd,Hd):
    cy=Hd*0.5; x0=L*0.02; col=(78,98,52,255); dk=(55,72,36,255); bel=(185,180,120,255)
    def sp(u): return cy+L*0.03*math.sin(2*math.pi*(u*0.8-t*0.5))*max(0,u-0.35)**1.5*3
    def h(u):
        if u<0.2: return L*(0.018+0.03*u/0.2)
        if u<0.45: return L*0.055
        return L*0.055*max(0.08,1-((u-0.45)/0.55)**1.1*0.92)
    for lx,ph in((0.27,0),(0.5,1.5)):
        x=x0+lx*L; y=sp(lx)+h(lx)*0.6; a=math.sin(t*2+ph)*0.4
        for off in(0,L*0.04):
            d.line([(x+off,y),(x+off+math.sin(a)*L*.06,y+L*.07)],fill=dk,width=int(L*.025))
            d.line([(x+off+math.sin(a)*L*.06,y+L*.07),(x+off+math.sin(a)*L*.06-L*.025,y+L*.075)],fill=dk,width=int(L*.015))
    us=np.linspace(0,1,80)
    top=[(x0+u*L,sp(u)-h(u)) for u in us]; bot=[(x0+u*L,sp(u)+h(u)) for u in us]
    d.polygon(top+bot[::-1],fill=col)
    ub=np.linspace(0,0.88,60); d.polygon([(x0+u*L,sp(u)+h(u)*(0.35+0.65*(u/0.88)**3)) for u in ub]+[(x0+u*L,sp(u)+h(u)*0.999) for u in ub][::-1],fill=bel)
    for u in np.linspace(0.25,0.95,26):
        x,y=x0+u*L,sp(u)-h(u); s=L*0.012*(1-u*0.6); d.polygon([(x-s,y+1),(x,y-s*1.4),(x+s,y+1)],fill=dk)
    mp=[(x0+u*L,sp(u)+h(u)*0.25) for u in np.linspace(0.005,0.19,12)]
    d.line(mp,fill=(30,30,20,255),width=max(2,int(L*.004)))
    for i in range(len(mp)-1):
        (a,b),(c,e)=mp[i],mp[i+1]; d.polygon([(a,b),(c,e),((a+c)/2,(b+e)/2+L*0.008*(1 if i%2 else -1))],fill=(250,250,235,255))
    ex,ey=x0+0.19*L,sp(0.19)-h(0.19)
    d.ellipse([ex-L*.022,ey-L*.022,ex+L*.022,ey+L*.012],fill=col); d.ellipse([ex-L*.012,ey-L*.014,ex+L*.012,ey+L*.004],fill=(230,200,60,255)); d.rectangle([ex-L*.002,ey-L*.013,ex+L*.003,ey+L*.003],fill=(0,0,0,255))
    d.ellipse([x0+L*.005,sp(0)-h(0)-L*.006,x0+L*.02,sp(0)-h(0)+L*.004],fill=dk)
from PIL import Image
CACHE={}
def animal(kind,Lp,t,ss=2):
    L=Lp*ss
    if kind=="octo": Wd,Hd=int(L*1.1),int(L*0.95)
    elif kind=="croc": Wd,Hd=int(L*1.08),int(L*0.32)
    elif kind=="mantis": Wd,Hd=int(L*1.12),int(L*0.5)
    elif kind=="squid": Wd,Hd=int(L*1.05),int(L*0.4)
    else: Wd,Hd=int(L*1.25),int(L*0.62)
    img=Image.new("RGBA",(Wd,Hd),(0,0,0,0)); d=ImageDraw.Draw(img)
    if kind=="squid": _squid(L,t,d,Wd,Hd)
    elif kind=="octo": _octo(L,t,d,Wd,Hd)
    elif kind=="mantis": _mantis(L,t,d,Wd,Hd)
    elif kind=="croc": _croc(L,t,d,Wd,Hd)
    else: _fish(kind,L,t,d,Wd,Hd)
    bb=img.getbbox(); img=img.crop(bb) if bb else img
    return img.resize((max(1,img.width//ss),max(1,img.height//ss)),Image.LANCZOS)
