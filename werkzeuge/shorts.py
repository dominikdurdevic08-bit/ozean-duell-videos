import math, random, subprocess, wave, sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,S); from animals import animal
VO=S+"/../voice/de_DE-thorsten-high.onnx"; OUT="/home/user/shorts/woche1"; os.makedirs(OUT,exist_ok=True)
W,H,FPS,SR=1080,1920,30,22050
SH=[
 dict(id="tag1_orca_vs_weisser_hai",A=("ORCA","orca"),B=("HAI","shark"),win="A",story="pod",
  title="Orca vs. Weißer Hai – wer gewinnt? 🦈",
  L=["Orca gegen Weißer Hai! Wer gewinnt?",
     "Runde eins: Länge. Neun Meter gegen sechs Meter. Punkt für den Orca!",
     "Runde zwei: Zähne. Rund dreihundert scharfe Zähne beim Hai. Punkt für den Hai!",
     "Runde drei: Teamwork. Orcas jagen in Gruppen und sind extrem schlau. Orca!",
     "Und in echt? In Südafrika jagen Orcas sogar Weiße Haie. Die Haie flüchten, sobald Orcas auftauchen!",
     "Der Sieger: der Orca! Team Orca oder Team Hai? Schreib es in die Kommentare!"],
  R=[("LÄNGE","9 m","6 m",9,6,"A"),("ZÄHNE","~50","~300",50,300,"B"),("TEAMWORK","★★★★★","★",5,1,"A")]),
 dict(id="tag2_megalodon_vs_blauwal",A=("MEGALODON","mega"),B=("BLAUWAL","blue"),win="B",story="never",
  title="Megalodon vs. Blauwal – wer gewinnt? 🦈🐋",
  L=["Megalodon gegen Blauwal! Der größte Hai aller Zeiten gegen das größte Tier aller Zeiten!",
     "Runde eins: Länge. Achtzehn Meter gegen dreißig Meter. Punkt für den Blauwal!",
     "Runde zwei: Gewicht. Rund fünfzig Tonnen gegen weit über hundert. Wieder Blauwal!",
     "Runde drei: Biss. Die Zähne des Megalodon waren so groß wie eine Hand. Punkt für den Megalodon!",
     "Aber: Die beiden haben sich wohl nie getroffen. Riesige Blauwale gab es zur Zeit des Megalodon vermutlich noch nicht.",
     "Sieger durch reine Größe: der Blauwal! Hättest du anders entschieden? Schreib es in die Kommentare!"],
  R=[("LÄNGE","18 m","30 m",18,30,"B"),("GEWICHT","50 t","150 t",50,150,"B"),("BISS","★★★★★","★",5,1,"A")]),
 dict(id="tag3_pottwal_vs_riesenkalmar",A=("POTTWAL","sperm"),B=("KALMAR","squid"),win="A",story="scars",
  title="Pottwal vs. Riesenkalmar – Kampf in der Tiefsee 🐋🦑",
  L=["Pottwal gegen Riesenkalmar! Ein Kampf in der Tiefsee!",
     "Runde eins: Länge. Sechzehn Meter gegen zwölf Meter. Punkt für den Pottwal!",
     "Runde zwei: Gewicht. Über vierzig Tonnen gegen ein paar hundert Kilo. Pottwal!",
     "Runde drei: Augen. Der Kalmar hat die größten Augen im Tierreich, so groß wie ein Teller. Punkt für den Kalmar!",
     "Und in echt? Pottwale tragen Narben von Saugnäpfen. Und in ihren Mägen fand man Schnäbel von Riesenkalmaren!",
     "Der Sieger: der Pottwal! Für ihn ist der Kalmar vor allem eins: Abendessen. Folge für mehr Duelle!"],
  R=[("LÄNGE","16 m","12 m",16,12,"A"),("GEWICHT","40 t","0,3 t",40,0.3,"A"),("AUGEN","klein","Teller",1,5,"B")]),
 dict(id="tag4_krokodil_vs_bullenhai",A=("KROKODIL","croc"),B=("BULLENHAI","bull"),win="A",story="chase",
  title="Salzwasserkrokodil vs. Bullenhai – wer gewinnt? 🐊🦈",
  L=["Salzwasserkrokodil gegen Bullenhai! Wer gewinnt?",
     "Runde eins: Länge. Über sechs Meter gegen etwa drei Meter. Punkt fürs Krokodil!",
     "Runde zwei: Biss. Das Krokodil hat den stärksten Biss, der je bei einem lebenden Tier gemessen wurde. Wieder Krokodil!",
     "Runde drei: Tempo im Wasser. Der Hai ist schneller und wendiger. Punkt für den Bullenhai!",
     "Und in echt? In Australien wurde beobachtet, wie Krokodile Bullenhaie in Flussmündungen packen und fressen!",
     "Der Sieger: das Salzwasserkrokodil! Team Krokodil oder Team Hai? Ab in die Kommentare!"],
  R=[("LÄNGE","6 m","3 m",6,3,"A"),("BISS","★★★★★","★★★",5,3,"A"),("TEMPO","★★","★★★★",2,4,"B")]),
 dict(id="tag5_fangschreckenkrebs_vs_krake",A=("KREBS","mantis"),B=("KRAKE","octo"),win="B",story="chase",
  title="Fangschreckenkrebs vs. Krake – klein, aber gefährlich! 🦐🐙",
  L=["Fangschreckenkrebs gegen Krake! Klein, aber gefährlich!",
     "Runde eins: Größe. Der Krake ist viel größer. Punkt für den Kraken!",
     "Runde zwei: Schlagkraft. Der Krebs schlägt mit über achtzig Kilometern pro Stunde zu! Punkt für den Krebs!",
     "Runde drei: Köpfchen. Kraken öffnen Gläser und lösen Rätsel. Krake!",
     "Und in echt? Der Krake greift aus dem Hinterhalt an, umschlingt den Krebs und hält seine Keulen fest.",
     "Knapper Sieg für den Kraken! Hättest du auf den Krebs gesetzt? Schreib es in die Kommentare!"],
  R=[("GRÖSSE","10 cm","1 m",10,100,"B"),("SCHLAG","★★★★★","★★",5,2,"A"),("KÖPFCHEN","★★","★★★★★",2,5,"B")]),
 dict(id="tag6_orca_vs_pottwal",A=("ORCA","orca"),B=("POTTWAL","sperm"),win="B",story="circle",
  title="Orca vs. Pottwal – Rudeljäger gegen Tiefsee-Riese 🐋",
  L=["Orca gegen Pottwal! Der Rudeljäger gegen den Tiefsee-Riesen!",
     "Runde eins: Länge. Neun Meter gegen sechzehn Meter. Punkt für den Pottwal!",
     "Runde zwei: Gewicht. Sechs Tonnen gegen über vierzig Tonnen. Wieder Pottwal!",
     "Runde drei: Tempo. Der Orca ist viel schneller und wendiger. Punkt für den Orca!",
     "Und in echt? Orcas greifen Pottwale nur in der Gruppe an. Die Pottwale bilden dann einen Schutzkreis um ihre Jungen.",
     "Eins gegen eins gewinnt der Pottwal! Nur als Team sind Orcas ihm gefährlich. Folge für mehr Duelle!"],
  R=[("LÄNGE","9 m","16 m",9,16,"B"),("GEWICHT","6 t","40 t",6,40,"B"),("TEMPO","★★★★★","★★",5,2,"A")]),
 dict(id="tag7_megalodon_vs_weisser_hai",A=("MEGALODON","mega"),B=("WEISSER HAI","shark"),win="A",story="extinct",
  title="Megalodon vs. Weißer Hai – mit überraschendem Ende! 🦈",
  L=["Megalodon gegen Weißer Hai! Der Urzeit-Riese gegen seinen kleinen Verwandten!",
     "Runde eins: Länge. Etwa achtzehn Meter gegen sechs Meter. Punkt für den Megalodon!",
     "Runde zwei: Gewicht. Rund fünfzig Tonnen gegen zwei Tonnen. Wieder Megalodon!",
     "Runde drei: Überleben. Der Megalodon ist ausgestorben, den Weißen Hai gibt es bis heute. Punkt für den Weißen Hai!",
     "Eine Studie deutet sogar darauf hin, dass beide um dieselbe Beute konkurriert haben. Vielleicht hat das dem Megalodon geschadet.",
     "Im Kampf gewinnt der Megalodon! Doch die Evolution hat der Weiße Hai gewonnen. Folge für mehr Duelle!"],
  R=[("LÄNGE","18 m","6 m",18,6,"A"),("GEWICHT","50 t","2 t",50,2,"A"),("ÜBERLEBT","NEIN","JA",0.3,5,"B")]),
]
BF="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; FC={}
def F(s):
    s=max(8,int(s))
    if s not in FC: FC[s]=ImageFont.truetype(BF,s)
    return FC[s]
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def pop(x):
    x=max(0,min(1,x)); return 1+math.sin(x*math.pi*2.2)*math.exp(-5*x)*0.3
YEL=(255,225,60,255); RED=(235,55,70,255); BLUE=(40,140,255,255); WHITE=(255,255,255,255)
def text_c(d,txt,y,size,fill,stroke=10,x=W/2,maxw=1000):
    while F(size).getlength(txt)>maxw and size>16: size-=2
    f=F(size); w=d.textlength(txt,font=f); d.text((x-w/2,y),txt,font=f,fill=fill,stroke_width=stroke,stroke_fill=(5,15,35,255))
g=np.linspace(0,1,H)[:,None,None]
BG=(np.array([18,95,150])*(1-g)+np.array([2,14,40])*g).repeat(W,axis=1)
yy,xx=np.mgrid[0:H,0:W]; VIG=(1-0.5*np.clip(((xx-W/2)/(W*0.75))**2+((yy-H/2)/(H*0.7))**2,0,1))[...,None]
R0=random.Random(11)
snow=[[R0.uniform(0,W),R0.uniform(0,H),R0.uniform(1.5,4),R0.uniform(0.3,1)] for _ in range(90)]
bubbles=[[R0.uniform(0,W),R0.uniform(0,H),R0.uniform(6,18),R0.uniform(80,200),R0.random()*6] for _ in range(20)]
conf=[[R0.uniform(0,W),R0.uniform(-H,0),R0.choice([(255,60,80),(255,220,60),(80,200,255),(120,255,150),(255,255,255)]),R0.random()*6] for _ in range(140)]
def rays(t):
    L=Image.new("L",(W//4,H//4),0); d=ImageDraw.Draw(L)
    for i in range(7):
        x=i*48+20+18*math.sin(t*0.5+i*1.7); w=12+8*math.sin(t*0.7+i); a=int(38+22*math.sin(t*0.9+i*2.1))
        d.polygon([(x,0),(x+w,0),(x+w*2.5+60,H//4),(x+40,H//4)],fill=a)
    L=L.filter(ImageFilter.GaussianBlur(6)).resize((W,H),Image.BILINEAR)
    return np.asarray(L,np.float32)[...,None]/255*np.array([200,240,255])*np.linspace(1,0,H)[:,None,None]**1.5
def place(img,kind,t,cx,cy,w,flip=False,glow=None,alpha=1.0,scale=1.0):
    lay=animal(kind,w*scale/1.05,t)
    if flip: lay=lay.transpose(Image.FLIP_LEFT_RIGHT)
    if alpha<1: lay.putalpha(lay.split()[3].point(lambda v:int(v*alpha)))
    x,y=int(cx-lay.width/2),int(cy-lay.height/2)
    if glow:
        pad=40; big=Image.new("RGBA",(lay.width+2*pad,lay.height+2*pad),(0,0,0,0)); big.alpha_composite(lay,(pad,pad))
        a=big.split()[3].filter(ImageFilter.GaussianBlur(18)).point(lambda v:min(255,v*2)); gl=Image.new("RGBA",big.size,glow); gl.putalpha(a)
        img.alpha_composite(gl,(x-pad,y-pad))
    img.alpha_composite(lay,(x,y))
class Short:
    def __init__(s,cfg):
        s.c=cfg; s.segs=[]; t=0.5
        for i,l in enumerate(cfg["L"]):
            p=f"{S}/s_{cfg['id']}_{i}.wav"
            if not os.path.exists(p):
                subprocess.run(["python3","-m","piper","-m",VO,"--length-scale","0.88","-f",p],input=l.encode(),check=True,capture_output=True)
            with wave.open(p) as w: a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
            s.segs.append((t,a)); t+=len(a)/SR+0.3
        s.DUR=t+1.3; s.N=int(s.DUR*FPS); s.SC=[(st,st+len(a)/SR) for st,a in s.segs]
        s.POINT={r:s.SC[r][1]-0.35 for r in (1,2,3)}; s.STAT={r:s.SC[r][0]+(s.SC[r][1]-s.SC[r][0])*0.3 for r in (1,2,3)}
        words=[]
        for (st,en),l in zip(s.SC,cfg["L"]):
            ws=l.split(); tot=sum(len(w)+2 for w in ws); c=st
            for w in ws: dd=(en-st)*(len(w)+2)/tot; words.append((c,c+dd,w)); c+=dd
        s.CH=[];cur=[]
        for wd in words:
            if cur and sum(len(w[2]) for w in cur)+len(wd[2])>17: s.CH.append(cur);cur=[]
            cur.append(wd)
            if len(cur)==3 or wd[2][-1] in ".!?,:" or sum(len(w[2]) for w in cur)>=14: s.CH.append(cur);cur=[]
        if cur: s.CH.append(cur)
    def scene(s,t):
        k=0
        for i,(st,_) in enumerate(s.SC):
            if t>=st-0.1: k=i
        return k
    def score(s,t):
        a=sum(1 for r,row in zip((1,2,3),s.c["R"]) if row[5]=="A" and t>=s.POINT[r]); b=sum(1 for r,row in zip((1,2,3),s.c["R"]) if row[5]=="B" and t>=s.POINT[r]); return a,b
    def audio(s,path):
        DUR=s.DUR; tt=np.arange(int(DUR*SR))/SR; voice=np.zeros_like(tt); mus=np.zeros_like(tt); rng=np.random.default_rng(3)
        for st,a in s.segs: i=int(st*SR); voice[i:i+len(a)]+=a
        def add(at,sig):
            i0=int(at*SR); e=min(len(mus),i0+len(sig))
            if 0<=i0<len(mus): mus[i0:e]+=sig[:e-i0]
        bt=60/118
        for k,b in enumerate(np.arange(s.SC[0][1],DUR-1,bt)):
            x=np.arange(int(0.3*SR))/SR
            if k%2==0: add(b,np.sin(2*np.pi*(55+90*np.exp(-x*30))*x)*np.exp(-x*9)*0.45)
            else: add(b,rng.standard_normal(len(x))*np.exp(-x*25)*0.12)
            xh=np.arange(int(0.05*SR))/SR; add(b+bt/2,rng.standard_normal(len(xh))*np.exp(-xh*80)*0.05)
            bass=[55,55,65.4,49][(k//8)%4]; xb=np.arange(int(bt*SR))/SR; add(b,np.tanh(3*np.sin(2*np.pi*bass*xb))*np.exp(-xb*3)*0.12)
        def boom(at):
            x=np.arange(int(1.2*SR))/SR; add(at,(np.sin(2*np.pi*(40+60*np.exp(-x*6))*x)+rng.standard_normal(len(x))*0.3*np.exp(-x*12))*np.exp(-x*3)*0.6)
        def ding(at):
            x=np.arange(int(0.7*SR))/SR
            for f in (1318.5,1975.5): add(at,np.sin(2*np.pi*f*x)*np.exp(-x*6)*0.18)
        def whoosh(at):
            x=np.arange(int(0.5*SR))/SR; nz=np.convolve(rng.standard_normal(len(x)),np.ones(12)/12,'same'); add(at,nz*np.sin(np.pi*x/0.5)**2*0.5)
        boom(s.SC[0][0]+0.9)
        for r in (1,2,3): whoosh(s.SC[r][0]-0.2); ding(s.POINT[r])
        whoosh(s.SC[4][0]-0.2); boom(s.SC[5][0]+0.3); ding(s.SC[5][0]+0.4); ding(s.SC[5][0]+0.6)
        envv=np.convolve(np.abs(voice),np.ones(4000)/4000,'same'); duck=1-0.5*np.clip(envv*12,0,1)
        mix=voice*1.05+mus*duck; mix*=np.minimum(1,(DUR-tt)/0.8); mix=np.tanh(mix*1.1)*0.9
        with wave.open(path,"wb") as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32767).astype(np.int16).tobytes())
    def scoreboard(s,d,t):
        a,b=s.score(t)
        d.rounded_rectangle([40,40,500,150],radius=30,fill=RED); d.rounded_rectangle([580,40,1040,150],radius=30,fill=BLUE)
        text_c(d,s.c["A"][0],66,54,WHITE,6,x=205,maxw=270); text_c(d,s.c["B"][0],66,54,WHITE,6,x=785,maxw=270)
        for val,x,key in ((a,435,"A"),(b,965,"B")):
            last=max([s.POINT[r] for r,row in zip((1,2,3),s.c["R"]) if row[5]==key and t>=s.POINT[r]],default=-9)
            text_c(d,str(val),44,int(80*pop((t-last)/0.6)),YEL,7,x=x)
        d.ellipse([480,35,600,155],fill=WHITE); text_c(d,"VS",65,52,(20,20,30,255),0,x=540)
    def frame(s,n):
        c=s.c; t=n/FPS; sc=s.scene(t); p=t-(s.SC[sc][0]-0.1); ka,kb=c["A"][1],c["B"][1]
        arr=np.clip((BG+rays(t))*VIG,0,255).astype(np.uint8)
        img=Image.fromarray(arr).convert("RGBA"); ov=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
        for sn in snow:
            y=(sn[1]+t*12*sn[3])%H; x=sn[0]+8*math.sin(t*0.5+sn[1]); r=sn[2]; d.ellipse([x-r,y-r,x+r,y+r],fill=(220,240,255,int(70*sn[3])))
        img=Image.alpha_composite(img,ov); ov=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
        bob=lambda k: 18*math.sin(t*1.6+k)
        if sc==0:
            a=ease(p/0.9); shake=(math.sin(n*7.3)*14 if 0.9<p<1.3 else 0)
            place(img,ka,t,-300+a*640+shake,560+bob(0),640,flip=True,glow=(255,60,80,140))
            place(img,kb,t,W+300-a*640+shake,940+bob(1),620,glow=(60,150,255,140))
            if p>0.85:
                fl=max(0,1-(p-0.85)/0.3)
                if fl>0: d.rectangle([0,0,W,H],fill=(255,255,255,int(200*fl)))
                text_c(d,"VS",660,int(230*pop((p-0.85)/0.7)),YEL,16)
            text_c(d,c["A"][0],170,int(110*pop(p/0.6)),(255,100,110,255),12)
            text_c(d,c["B"][0],1170,int(110*pop((p-0.3)/0.6)),(120,185,255,255),12)
        elif sc in (1,2,3):
            lab,va,vb,na,nb,win=c["R"][sc-1]; won=t>=s.POINT[sc]
            sa=1.12 if (won and win=="A") else (0.9 if won else 1); sb=1.12 if (won and win=="B") else (0.9 if won else 1)
            place(img,ka,t,330,580+bob(0),540,flip=True,glow=(255,60,80,150) if won and win=="A" else None,scale=sa)
            place(img,kb,t,750,880+bob(1),520,glow=(60,150,255,150) if won and win=="B" else None,scale=sb)
            s.scoreboard(d,t); text_c(d,f"RUNDE {sc}: {lab}",190,int(76*pop(p/0.6)),YEL,10)
            r=ease((t-s.STAT[sc])/0.9)
            if t>=s.STAT[sc]-0.1:
                mx=max(na,nb)
                for i,(nm,val,num,col) in enumerate(((c["A"][0],va,na,RED),(c["B"][0],vb,nb,BLUE))):
                    y=1150+i*110; d.rounded_rectangle([60,y,1020,y+80],radius=40,fill=(0,0,0,110))
                    bw=int(70+(880-70)*num/mx*r); d.rounded_rectangle([60,y,60+bw,y+80],radius=40,fill=col)
                    fs=46
                    while F(fs).getlength(nm)>420 and fs>20: fs-=2
                    d.text((90,y+40-fs*0.6),nm,font=F(fs),fill=WHITE,stroke_width=5,stroke_fill=(10,10,20))
                    f=F(52); w=d.textlength(val,font=f); d.text((1000-w,y+10),val,font=f,fill=WHITE,stroke_width=6,stroke_fill=(10,10,20))
            if won:
                q=t-s.POINT[sc]; txt="+1 "+(c["A"][0] if win=="A" else c["B"][0]); cx,cy=(330,340) if win=="A" else (750,640)
                if q<1.6: text_c(d,txt,cy-q*60,int(64*pop(q/0.6)),YEL,8,x=cx,maxw=560)
        elif sc==4:
            s.scoreboard(d,t); k=p/(s.SC[4][1]-s.SC[4][0]+0.3); st=c["story"]
            wk,lk=(ka,kb) if c["win"]=="A" else (kb,ka)
            text_c(d,"IN ECHT?",200,int(84*pop(p/0.6)),YEL,10)
            if st in("chase","pod"):
                place(img,lk,t*1.6,W+250-k*1700,820+bob(1),480)
                place(img,wk,t*1.2,W+780-k*1750,700+bob(0),520,glow=(255,215,60,110))
                if st=="pod":
                    for j in range(2): place(img,"orca",t+j,W+1050+j*200-k*1750,500+j*450+bob(j+2),360)
                if k>0.35: text_c(d,"FLUCHT!",1180,int(90*pop((k-0.35)*3)),(120,185,255,255),10)
            elif st=="never":
                place(img,ka,t,540-ease(k*1.5)*300,640+bob(0),560,flip=False,alpha=0.85)
                place(img,kb,t,540+ease(k*1.5)*260,1000+bob(1),720,flip=True)
                text_c(d,"?",320,int(220*pop((p-1)/0.8)),YEL,14)
            elif st=="scars":
                place(img,"sperm",t,540,780+bob(0),900)
                for j in range(8):
                    if p>1.2+j*0.3:
                        x=280+j*70+25*math.sin(j*2.1); y=750+40*math.cos(j*1.7); r=16+7*(j%3)
                        d.ellipse([x-r,y-r,x+r,y+r],outline=(230,230,235,220),width=5)
                if p>2.5: text_c(d,"SAUGNAPF-NARBEN",1120,int(70*pop((p-2.5)/0.6)),YEL,9)
            elif st=="circle":
                place(img,"sperm",t,540,820+bob(0),620)
                for j in range(3):
                    ang=t*0.7+j*2.094; place(img,"orca",t+j,540+math.cos(ang)*390,820+math.sin(ang)*330,260,flip=math.sin(ang)>0)
                if p>2: text_c(d,"SCHUTZKREIS",1240,int(70*pop((p-2)/0.6)),YEL,9)
            elif st=="extinct":
                fade=max(0.08,1-ease(max(0,k-0.2)/0.5))
                place(img,"mega",t,540,620+bob(0),820,flip=True,alpha=fade)
                place(img,"shark",t,540,1000+bob(1),460,glow=(255,215,60,120) if k>0.6 else None)
                if k>0.5: text_c(d,"† AUSGESTORBEN",760,int(64*pop((k-0.5)*4)),(200,210,225,255),8)
                if k>0.65: text_c(d,"LEBT HEUTE NOCH",1180,int(64*pop((k-0.65)*4)),YEL,8)
        else:
            wn,wk=c["A"] if c["win"]=="A" else c["B"]; a=ease(p/0.8)
            for cf in conf:
                y=(cf[1]+p*600)%(H+100); x=cf[0]+40*math.sin(p*3+cf[3]); d.rectangle([x,y,x+14,y+24],fill=cf[2]+(255,))
            img=Image.alpha_composite(img,ov); ov=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
            place(img,wk,t,W/2,800+bob(0),620,flip=True,glow=(255,215,60,200),scale=0.6+0.5*a)
            cx,cy,cw=W/2,560-120*a,110
            d.polygon([(cx-cw,cy+60),(cx-cw,cy-30),(cx-cw/2,cy+15),(cx,cy-60),(cx+cw/2,cy+15),(cx+cw,cy-30),(cx+cw,cy+60)],fill=YEL,outline=(180,120,0,255),width=6)
            s.scoreboard(d,t); text_c(d,"SIEGER:",190,int(70*pop(p/0.5)),WHITE,9); text_c(d,wn+"!",270,int(120*pop((p-0.15)/0.6)),YEL,12,maxw=980)
            if p>1.6:
                q=p-1.6
                for i,(nm,col) in enumerate(((c["A"][0],RED),(c["B"][0],BLUE))):
                    txt="TEAM "+nm; fs=50
                    while F(fs).getlength(txt)>400 and fs>22: fs-=2
                    f=F(fs); w=d.textlength(txt,font=f); x=W/2-255+i*510; y=1190+int(70*(1-ease(q/0.4)))+int(8*math.sin(t*5+i))
                    d.rounded_rectangle([x-w/2-25,y-15,x+w/2+25,y+fs+25],radius=45,fill=col); d.text((x-w/2,y),txt,font=f,fill=WHITE)
        for b in bubbles:
            y=(b[1]-t*b[3])%(H+80)-40; x=b[0]+14*math.sin(t*1.5+b[4]); r=b[2]
            d.ellipse([x-r,y-r,x+r,y+r],outline=(220,245,255,140),width=3); d.ellipse([x-r*0.5,y-r*0.6,x-r*0.1,y-r*0.2],fill=(255,255,255,160))
        for ch in s.CH:
            if ch[0][0]-0.05<=t<ch[-1][1]+0.15 or (ch is s.CH[-1] and t>=ch[0][0]):
                sp=pop((t-ch[0][0])/0.5); base=84
                def wid(sz): return sum(F(sz*1.1).getlength(w.upper()) for _,_,w in ch)+F(sz).getlength(" ")*(len(ch)-1)
                while wid(base)>980: base-=4
                x=(W-wid(base*sp))/2; y=1520
                for (a0,a1,w) in ch:
                    act=a0<=t<a1+0.05
                    d.text((x,y+(0 if act else int(base*0.06))),w.upper(),font=F(base*(1.1 if act else 1)*sp),fill=YEL if act else WHITE,stroke_width=11,stroke_fill=(5,15,35,255))
                    x+=F(base*1.1*sp).getlength(w.upper())+F(base*sp).getlength(" ")
                break
        d.rectangle([0,0,int(W*t/s.DUR),12],fill=YEL)
        return Image.alpha_composite(img,ov).convert("RGB")
def render(i):
    cfg=SH[i]; s=Short(cfg); wav=f"{S}/smix_{cfg['id']}.wav"; s.audio(wav); out=f"{OUT}/{cfg['id']}.mp4"
    ff=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",wav,
      "-c:v","libx264","-preset","medium","-pix_fmt","yuv420p","-crf","19","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",out],stdin=subprocess.PIPE)
    for n in range(s.N): ff.stdin.write(s.frame(n).tobytes())
    ff.stdin.close(); ff.wait(); return cfg["id"],round(s.DUR,1)
if __name__=="__main__":
    if sys.argv[1]=="preview":
        ims=[]
        for i in range(7):
            s=Short(SH[i]); 
            for tt in (s.SC[0][0]+1.5,s.POINT[2]+0.3,s.SC[4][0]+2.5,s.SC[5][0]+2.5): ims.append(s.frame(int(tt*FPS)).resize((270,480)))
        sheet=Image.new("RGB",(270*8,480*4))
        for j,im in enumerate(ims): sheet.paste(im,((j//4)*270,(j%4)*480))
        sheet.save(S+"/sprev.png")
    else:
        import multiprocessing as mp
        with mp.get_context("fork").Pool(int(sys.argv[2]) if len(sys.argv)>2 else 4) as pool:
            for r in pool.imap_unordered(render,range(7)): print(r,flush=True)
