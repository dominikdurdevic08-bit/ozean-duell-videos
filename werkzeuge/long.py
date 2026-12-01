import math, random, subprocess, wave, sys, os, json, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0,os.path.dirname(__file__)); from animals import animal
S=os.path.dirname(os.path.abspath(__file__)); VO=S+"/../voice/de_DE-thorsten-high.onnx"
OUTDIR="/home/user/shorts/top5_ozean_duelle"; os.makedirs(OUTDIR,exist_ok=True)
W,H,FPS,SR=1920,1080,24,22050
D=[
 dict(n=5,a=("Fangschreckenkrebs","mantis"),b=("Krake","octo"),win="b",story="chase",
  place="Platz fünf: Fangschreckenkrebs gegen Krake. Klein, aber gefährlich!",
  at="Der Fangschreckenkrebs ist meist nur so lang wie eine Hand. Aber er hat einen der schnellsten Schläge im ganzen Tierreich. Seine Keulen schnellen mit über achtzig Kilometern pro Stunde nach vorne. Der Schlag ist so schnell, dass sich im Wasser kleine Blasen bilden, die mit einem Knall zerplatzen. Damit knackt er Schneckenhäuser und Muschelschalen. Und seine Augen sehen Farben, die wir Menschen gar nicht wahrnehmen können.",
  af=["ca. 10 cm lang","Schlag: 80+ km/h","Knackt Muschelschalen","Super-Augen"],
  bt="Der Krake dagegen hat acht Arme mit Hunderten Saugnäpfen, drei Herzen und blaues Blut. Er kann in Sekunden seine Farbe ändern und sich so fast unsichtbar machen. Und er ist extrem schlau: Kraken öffnen Gläser, lösen kleine Rätsel und entkommen sogar aus Aquarien.",
  bf=["8 Arme","3 Herzen","Blaues Blut","Tarn-Meister"],
  st="Im direkten Vergleich: Der Krake ist deutlich größer und schwerer. Der Krebs hat dafür die stärkste Waffe im Verhältnis zu seiner Größe. Und beim Köpfchen liegt klar der Krake vorne.",
  rows=[("GRÖSSE","10 cm","1 m",10,100),("SCHLAGKRAFT","★★★★★","★★",5,2),("KÖPFCHEN","★★","★★★★★",2,5)],
  so="Und in der Natur? Ein gut gezielter Treffer kann einem Kraken richtig wehtun. Aber der Krake greift meist aus dem Hinterhalt an, umschlingt den Krebs und hält die gefährlichen Keulen fest.",
  ve="Unser Urteil: knapper Sieg für den Kraken! Doch wenn der Krebs zuerst trifft, kann alles ganz anders ausgehen."),
 dict(n=4,a=("Salzwasserkrokodil","croc"),b=("Bullenhai","bull"),win="a",story="chase",
  place="Platz vier: Salzwasserkrokodil gegen Bullenhai. Zwei Jäger, die im Meer und in Flüssen zuhause sind.",
  at="Das Salzwasserkrokodil ist das größte Reptil der Welt. Große Männchen werden über sechs Meter lang und wiegen mehr als eine Tonne. Sein Biss ist der stärkste, der jemals bei einem lebenden Tier gemessen wurde. Und es kann lange regungslos im Wasser lauern, bis die Beute nah genug ist.",
  af=["6+ m lang","Über 1 Tonne","Stärkster Biss gemessen","Lauer-Jäger"],
  bt="Der Bullenhai ist kleiner, meist zwei bis drei Meter lang. Aber er ist kräftig, angriffslustig und hat für seine Größe einen enorm starken Biss. Das Besondere: Er kann vom Meer aus weit in Flüsse hinein schwimmen. Bullenhaie wurden schon Tausende Kilometer flussaufwärts entdeckt.",
  bf=["2 bis 3 m lang","Salz- & Süßwasser","Starker Biss","Weit flussaufwärts"],
  st="Beim Gewicht ist das Krokodil klar vorne, beim Biss ebenfalls. Der Hai ist dafür im Wasser schneller und wendiger.",
  rows=[("LÄNGE","6 m","3 m",6,3),("GEWICHT","1000 kg","230 kg",1000,230),("TEMPO IM WASSER","★★","★★★★",2,4)],
  so="Und tatsächlich: In Australien wurde schon beobachtet, wie Salzwasserkrokodile Bullenhaie in Flussmündungen packen und fressen.",
  ve="Sieger: das Salzwasserkrokodil! Im flachen Wasser ist dieser Panzer-Riese kaum zu schlagen."),
 dict(n=3,a=("Pottwal","sperm"),b=("Riesenkalmar","squid"),win="a",story="scars",
  place="Platz drei: Pottwal gegen Riesenkalmar. Ein Kampf in der ewigen Dunkelheit der Tiefsee.",
  at="Der Pottwal ist das größte Raubtier mit Zähnen auf unserem Planeten. Männchen werden bis zu sechzehn Meter lang und über vierzig Tonnen schwer. Er taucht über zweitausend Meter tief und kann mehr als eine Stunde die Luft anhalten. Mit lauten Klicklauten findet er seine Beute in völliger Dunkelheit.",
  af=["Bis 16 m lang","40+ Tonnen","Taucht 2000+ m","Echo-Ortung"],
  bt="Der Riesenkalmar lebt dort unten in der Finsternis. Mit seinen langen Fangarmen wird er bis zu zwölf Meter lang. Er hat die größten Augen im ganzen Tierreich, so groß wie ein Teller. Und seine Saugnäpfe haben scharfe, gezackte Ringe.",
  bf=["Bis 12 m lang","Augen wie Teller","Gezackte Saugnäpfe","Tiefsee-Bewohner"],
  st="Der Kalmar ist lang, aber leicht. Der Pottwal wiegt ein Vielfaches und hat einen gewaltigen Kopf.",
  rows=[("LÄNGE","16 m","12 m",16,12),("GEWICHT","40 t","0,3 t",40,0.3),("WAFFEN","★★★★","★★★",4,3)],
  so="Und hier gibt es echte Beweise: Pottwale tragen oft runde Narben von Saugnäpfen auf der Haut. Und in ihren Mägen hat man Schnäbel von Riesenkalmaren gefunden.",
  ve="Sieger: der Pottwal! Der Riesenkalmar ist für ihn vor allem eins: Abendessen."),
 dict(n=2,a=("Megalodon","mega"),b=("Blauwal","blue"),win="b",story="never",
  place="Platz zwei: Megalodon gegen Blauwal. Der größte Hai aller Zeiten gegen das größte Tier aller Zeiten.",
  at="Der Megalodon ist vor etwa dreieinhalb Millionen Jahren ausgestorben. Forscher schätzen, dass er bis zu achtzehn Meter lang wurde, also etwa dreimal so lang wie ein Weißer Hai. Seine Zähne waren so groß wie eine Hand, und sein Biss war vermutlich einer der stärksten, die es je gab. Er jagte sogar Wale. Das zeigen Bissspuren auf alten Walknochen.",
  af=["Bis ca. 18 m","Zähne handgroß","Mega-Biss","Ausgestorben"],
  bt="Der Blauwal ist noch größer. Er wird bis zu dreißig Meter lang und kann weit über hundert Tonnen wiegen. Er ist das schwerste Tier, das je gelebt hat, schwerer als jeder Dinosaurier. Allein seine Zunge wiegt so viel wie ein Elefant.",
  bf=["Bis 30 m lang","100+ Tonnen","Schwerstes Tier ever","Zunge = Elefant"],
  st="Der Blauwal ist fast doppelt so lang und viel schwerer. Der Megalodon hat dafür die mit Abstand gefährlichere Waffe.",
  rows=[("LÄNGE","18 m","30 m",18,30),("GEWICHT","50 t","150 t",50,150),("BISS","★★★★★","★",5,1)],
  so="Aber: Die beiden haben sich so wohl nie getroffen. Blauwale in ihrer heutigen Riesengröße gab es zur Zeit des Megalodon vermutlich noch nicht. Er jagte kleinere Wale.",
  ve="Unser Urteil: Einen ausgewachsenen Blauwal hätte selbst der Megalodon kaum besiegen können. Sieger durch reine Größe: der Blauwal!"),
 dict(n=1,a=("Orca","orca"),b=("Weißer Hai","shark"),win="a",story="pod",
  place="Und jetzt Platz eins. Das Duell, über das am meisten gestritten wird: Orca gegen Weißer Hai!",
  at="Der Orca, auch Schwertwal genannt, ist eigentlich ein großer Delfin. Er wird bis zu neun Meter lang und bis zu sechs Tonnen schwer. Orcas leben in Familiengruppen, jagen im Team und geben ihr Jagdwissen an ihre Jungen weiter.",
  af=["Bis 9 m lang","Bis 6 Tonnen","Jagt im Team","Eigentlich ein Delfin"],
  bt="Der Weiße Hai ist der berühmteste Hai der Welt. Er wird etwa sechs Meter lang und bis zu zwei Tonnen schwer. Er hat rund dreihundert messerscharfe Zähne in mehreren Reihen. Und er kann Blut im Wasser schon aus großer Entfernung riechen.",
  bf=["Ca. 6 m lang","Bis 2 Tonnen","~300 Zähne","Super-Nase"],
  st="Größe, Gewicht und Teamwork gehen an den Orca. Bei den Zähnen liegt der Hai vorne.",
  rows=[("LÄNGE","9 m","6 m",9,6),("GEWICHT","6 t","2 t",6,2),("TEAMWORK","★★★★★","★",5,1)],
  so="Und die Natur hat die Frage längst beantwortet. In Südafrika wurde gefilmt, wie Orcas Weiße Haie jagen. Sie haben es dabei vor allem auf die nährstoffreiche Leber abgesehen. Und sobald Orcas in einer Bucht auftauchen, verschwinden die Weißen Haie dort oft für Wochen.",
  ve="Der Sieger auf Platz eins, und König des Ozeans: der Orca!"),
 dict(n="B1",a=("Orca","orca"),b=("Pottwal","sperm"),win="b",story="circle",
  place="Und weil du bis zum Ende dabei bist: zwei Bonus-Duelle! Bonus-Duell Nummer eins: Orca gegen Pottwal. Der Rudeljäger gegen den Tiefsee-Riesen.",
  at="Den Orca kennst du schon: schnell, schlau und ein echter Teamplayer. Wenn Orcas gemeinsam angreifen, jagen sie sogar große Wale.",
  af=["Bis 9 m lang","Schnell & wendig","Jagt im Team","Jagt sogar Wale"],
  bt="Der Pottwal ist fast doppelt so lang und wiegt ein Vielfaches. Sein riesiger Kopf ist wie ein Rammbock, und sein Unterkiefer ist mit großen Zähnen besetzt. Pottwale leben in engen Familiengruppen und beschützen sich gegenseitig.",
  bf=["Bis 16 m lang","40+ Tonnen","Kopf wie ein Rammbock","Starke Familie"],
  st="Der Pottwal ist größer und viel schwerer. Der Orca ist dafür schneller, wendiger und kämpft fast nie allein.",
  rows=[("LÄNGE","9 m","16 m",9,16),("GEWICHT","6 t","40 t",6,40),("TEMPO","★★★★★","★★",5,2)],
  so="In der Natur greifen Orcas tatsächlich Pottwale an, und zwar immer in der Gruppe. Die Pottwale bilden dann einen engen Kreis und schützen die Jungtiere in der Mitte. Manchmal gelingt den Orcas trotzdem ein Angriff. Aber eins gegen eins hätte ein Orca kaum eine Chance.",
  ve="Unser Urteil: Eins gegen eins gewinnt der Pottwal! Nur als Team können Orcas ihm gefährlich werden."),
 dict(n="B2",a=("Megalodon","mega"),b=("Weißer Hai","shark"),win="a",story="extinct",
  place="Bonus-Duell Nummer zwei: Megalodon gegen Weißer Hai. Der Urzeit-Riese gegen seinen kleinen Verwandten.",
  at="Der Megalodon war ungefähr dreimal so lang wie ein Weißer Hai und um ein Vielfaches schwerer. Mit seinem gewaltigen Biss konnte er sogar Wale erbeuten.",
  af=["Bis ca. 18 m","Ca. 50 Tonnen","Riesen-Biss","Jagte Wale"],
  bt="Der Weiße Hai ist viel kleiner. Aber er ist ein perfekter Jäger: schnell, ausdauernd und sehr anpassungsfähig. Und das Wichtigste: Es gibt ihn bis heute.",
  bf=["Ca. 6 m lang","Bis 2 Tonnen","Anpassungsfähig","Lebt bis heute"],
  st="Im Kampf wäre der Megalodon klar überlegen. Aber jetzt kommt die Überraschung.",
  rows=[("LÄNGE","18 m","6 m",18,6),("GEWICHT","50 t","2 t",50,2),("ÜBERLEBT BIS HEUTE","NEIN","JA",0.3,5)],
  so="Eine Studie aus dem Jahr zweitausendzweiundzwanzig deutet darauf hin, dass Weiße Haie und Megalodons um dieselbe Beute konkurriert haben. Vielleicht hat genau das dem Megalodon das Leben schwer gemacht. Er ist ausgestorben, der Weiße Hai lebt bis heute.",
  ve="Im direkten Duell gewinnt der Megalodon! Doch im Rennen der Evolution hat der Weiße Hai die Nase vorn."),
]
INTRO="Willkommen in der Tiefe! Heute zeigen wir dir die fünf spannendsten Duelle des Ozeans, und am Ende gibt es noch zwei Bonus-Duelle. Riesen gegen Riesen, Panzer gegen Tentakel, und am Ende das Duell, über das sich das Internet seit Jahren streitet. Wir vergleichen Größe, Gewicht und Waffen, und schauen, was in der echten Natur passiert. Schreib unten in die Kommentare, wer dein Favorit ist. Los geht's!"
OUTRO="Das waren die spannendsten Duelle des Ozeans. Welches Duell sollen wir als Nächstes machen? Schreib es in die Kommentare, und abonniere den Kanal, damit du kein Duell verpasst. Bis zum nächsten Mal, in der Tiefe!"
for dd in D: dd["lab"]=f"PLATZ {dd['n']}" if isinstance(dd["n"],int) else f"BONUS {dd['n'][1]}"
SEG=[dict(type="intro",text=INTRO)]
for dd in D:
    for ty,key in (("place","place"),("fa","at"),("fb","bt"),("stats","st"),("story","so"),("verdict","ve")):
        SEG.append(dict(type=ty,text=dd[key],d=dd))
SEG.append(dict(type="outro",text=OUTRO))
# ---------- voice + timeline
t=0.8
for i,s in enumerate(SEG):
    p=f"{S}/v{i:02d}.wav"
    if not os.path.exists(p):
        subprocess.run(["python3","-m","piper","-m",VO,"--length-scale","1.04","--sentence-silence","0.25","-f",p],input=s["text"].encode(),check=True,capture_output=True)
    with wave.open(p) as w: a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    pre=1.3 if s["type"]=="place" else 0.0
    s["a"]=a; s["vs"]=t+pre; s["st"]=t; s["en"]=t+pre+len(a)/SR+(1.4 if s["type"] in("verdict","intro") else 0.7); t=s["en"]
DUR=t+1.5; N=int(DUR*FPS)
WORDS=[]
for s in SEG:
    ws=s["text"].split(); tot=sum(len(w)+2 for w in ws); c=s["vs"]; L=len(s["a"])/SR
    for w in ws: dd=L*(len(w)+2)/tot; WORDS.append((c,c+dd,w)); c+=dd
CHUNKS=[];cur=[]
for wd in WORDS:
    cur.append(wd)
    if len(cur)==6 or wd[2][-1] in ".!?:" or (wd[2][-1]=="," and len(cur)>=3): CHUNKS.append(cur);cur=[]
if cur: CHUNKS.append(cur)
def seg_at(t):
    k=0
    for i,s in enumerate(SEG):
        if t>=s["st"]: k=i
    return SEG[k]
def chip_times(s,n): L=s["en"]-s["vs"]; return [s["vs"]+L*(0.08+0.2*i) for i in range(n)]
# ---------- audio
def audio():
    tt=np.arange(int(DUR*SR))/SR; voice=np.zeros_like(tt); mus=np.zeros_like(tt)
    for s in SEG: i=int(s["vs"]*SR); voice[i:i+len(s["a"])]+=s["a"]
    def add(at,sig):
        i0=int(at*SR); e=min(len(mus),i0+len(sig))
        if 0<=i0<len(mus): mus[i0:e]+=sig[:e-i0]
    chords=[[110,164.8,220,261.6],[87.3,130.8,174.6,220],[130.8,196,261.6,329.6],[98,146.8,196,246.9]]
    cl=4.0; rng=np.random.default_rng(1)
    for ci,c0 in enumerate(np.arange(0,DUR,cl)):
        x=np.arange(int((cl+1.5)*SR))/SR; env=np.minimum(1,x/0.8)*np.exp(-np.maximum(0,x-cl)*2.5)
        sig=sum(np.sin(2*np.pi*(f+dt)*x) for f in chords[ci%4] for dt in(-0.5,0.5))*env*0.022
        add(c0,sig)
        bx=np.arange(int(cl*SR))/SR; add(c0,np.tanh(2*np.sin(2*np.pi*chords[ci%4][0]/2*bx))*0.05*np.minimum(1,bx/0.05))
    bt=60/100
    for k,b in enumerate(np.arange(0,DUR-1,bt)):
        x=np.arange(int(0.25*SR))/SR
        if k%2==0: add(b,np.sin(2*np.pi*(50+70*np.exp(-x*30))*x)*np.exp(-x*10)*0.22)
        xh=np.arange(int(0.04*SR))/SR; add(b+bt/2,rng.standard_normal(len(xh))*np.exp(-xh*90)*0.03)
    pent=[440,523.25,587.33,659.25,783.99]
    for k,b in enumerate(np.arange(0,DUR-1,bt)):
        if rng.random()<0.45: x=np.arange(int(0.5*SR))/SR; add(b,np.sin(2*np.pi*pent[rng.integers(5)]*x)*np.exp(-x*8)*0.035)
    def whoosh(at):
        x=np.arange(int(0.5*SR))/SR; nz=np.convolve(rng.standard_normal(len(x)),np.ones(12)/12,'same'); add(at,nz*np.sin(np.pi*x/0.5)**2*0.35)
    def boom(at):
        x=np.arange(int(1.4*SR))/SR; add(at,(np.sin(2*np.pi*(38+70*np.exp(-x*5))*x)+rng.standard_normal(len(x))*0.3*np.exp(-x*12))*np.exp(-x*2.5)*0.55)
    def ding(at,f=1318.5,v=0.1):
        x=np.arange(int(0.6*SR))/SR; add(at,(np.sin(2*np.pi*f*x)+0.4*np.sin(2*np.pi*f*1.5*x))*np.exp(-x*7)*v)
    for s in SEG:
        whoosh(s["st"]-0.15)
        if s["type"]=="place": boom(s["st"]+0.9)
        if s["type"] in("fa","fb"):
            for ct in chip_times(s,4): ding(ct,1046.5,0.07)
        if s["type"]=="stats":
            for ct in chip_times(s,3): ding(ct+0.2,880,0.08)
        if s["type"]=="verdict":
            for j,f in enumerate((523.25,659.25,783.99,1046.5)): ding(s["st"]+0.2+j*0.12,f,0.12)
    envv=np.convolve(np.abs(voice),np.ones(4000)/4000,'same'); duck=1-0.55*np.clip(envv*12,0,1)
    mix=voice*1.05+mus*duck; mix*=np.minimum(1,(DUR-tt)/1.2); mix=np.tanh(mix*1.1)*0.9
    with wave.open(S+"/lmix.wav","wb") as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32767).astype(np.int16).tobytes())
# ---------- visuals
BF="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; FC={}
def F(s):
    s=max(8,int(s))
    if s not in FC: FC[s]=ImageFont.truetype(BF,s)
    return FC[s]
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def pop(x):
    x=max(0,min(1,x)); return 1+math.sin(x*math.pi*2.2)*math.exp(-5*x)*0.3
YEL=(255,225,60,255); RED=(235,55,70,255); BLUE=(40,140,255,255); WHITE=(255,255,255,255)
def text_c(d,txt,y,size,fill,stroke=8,x=W/2,maxw=1800):
    while F(size).getlength(txt)>maxw and size>20: size-=2
    f=F(size); w=d.textlength(txt,font=f); d.text((x-w/2,y),txt,font=f,fill=fill,stroke_width=stroke,stroke_fill=(5,15,35,255))
g=np.linspace(0,1,H)[:,None,None]
BG=(np.array([16,92,150])*(1-g)+np.array([2,14,42])*g).repeat(W,axis=1)
yy,xx=np.mgrid[0:H,0:W]; VIG=(1-0.5*np.clip(((xx-W/2)/(W*0.7))**2+((yy-H/2)/(H*0.75))**2,0,1))[...,None]
R0=random.Random(4)
snow=[[R0.uniform(0,W),R0.uniform(0,H),R0.uniform(1.5,4),R0.uniform(0.3,1)] for _ in range(110)]
bubbles=[[R0.uniform(0,W),R0.uniform(0,H),R0.uniform(5,15),R0.uniform(60,160),R0.random()*6] for _ in range(22)]
conf=[[R0.uniform(0,W),R0.uniform(-H,0),R0.choice([(255,60,80),(255,220,60),(80,200,255),(120,255,150),(255,255,255)]),R0.random()*6] for _ in range(160)]
def rays(t):
    L=Image.new("L",(W//4,H//4),0); d=ImageDraw.Draw(L)
    for i in range(10):
        x=i*52+10+20*math.sin(t*0.5+i*1.7); w=12+8*math.sin(t*0.7+i); a=int(36+22*math.sin(t*0.9+i*2.1))
        d.polygon([(x,0),(x+w,0),(x+w*2+50,H//4),(x+30,H//4)],fill=a)
    L=L.filter(ImageFilter.GaussianBlur(5)).resize((W,H),Image.BILINEAR)
    return np.asarray(L,np.float32)[...,None]/255*np.array([200,240,255])*np.linspace(1,0,H)[:,None,None]**1.5
def place(img,kind,t,cx,cy,w,flip=False,glow=None,alpha=1.0):
    lay=animal(kind,w/1.05,t)
    if flip: lay=lay.transpose(Image.FLIP_LEFT_RIGHT)
    if alpha<1: a=lay.split()[3].point(lambda v:int(v*alpha)); lay.putalpha(a)
    x,y=int(cx-lay.width/2),int(cy-lay.height/2)
    if glow:
        pad=40; big=Image.new("RGBA",(lay.width+2*pad,lay.height+2*pad),(0,0,0,0)); big.alpha_composite(lay,(pad,pad))
        a=big.split()[3].filter(ImageFilter.GaussianBlur(18)).point(lambda v:min(255,v*2)); gl=Image.new("RGBA",big.size,glow); gl.putalpha(a)
        img.alpha_composite(gl,(x-pad,y-pad))
    img.alpha_composite(lay,(x,y))
def header(d,dd):
    s=dd["lab"]; f=F(40); w=d.textlength(s,font=f)
    d.rounded_rectangle([30,24,30+w+40,84],radius=30,fill=YEL); d.text((50,30),s,font=f,fill=(20,20,30,255))
    t2=f"{dd['a'][0]}  vs  {dd['b'][0]}".upper(); d.text((w+95,32),t2,font=F(36),fill=WHITE,stroke_width=5,stroke_fill=(5,15,35,255))
def chip(d,x,y,w,txt,a,col):
    if a<=0: return
    s=pop(a*1.5); hh=96*s; ww=w*min(1,0.6+0.4*a*3)
    d.rounded_rectangle([x,y-hh/2,x+ww,y+hh/2],radius=int(hh/2),fill=(8,30,60,int(220*min(1,a*4))),outline=col,width=5)
    size=46
    while F(size).getlength(txt)>ww-70 and size>20: size-=2
    d.ellipse([x+18,y-14,x+46,y+14],fill=col)
    d.text((x+62,y-size*0.6),txt,font=F(size),fill=WHITE)
def frame(n):
    t=n/FPS; s=seg_at(t); ty=s["type"]; p=t-s["st"]; dur=s["en"]-s["st"]; dd=s.get("d")
    arr=np.clip((BG+rays(t))*VIG,0,255).astype(np.uint8)
    img=Image.fromarray(arr).convert("RGBA"); ov=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
    for sn in snow:
        y=(sn[1]+t*12*sn[3])%H; x=sn[0]+8*math.sin(t*0.5+sn[1]); r=sn[2]; d.ellipse([x-r,y-r,x+r,y+r],fill=(220,240,255,int(70*sn[3])))
    img=Image.alpha_composite(img,ov); ov=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
    bob=lambda k: 14*math.sin(t*1.5+k)
    if ty=="intro":
        kinds=["orca","shark","mantis","octo","croc","bull","sperm","squid","mega","blue"]
        for i,k in enumerate(kinds):
            sp=120+(i%3)*30; x=W+300-((t*sp+i*420)%(W+900)); y=[620,820,470][i%3]+bob(i)
            place(img,k,t+i,x,y,300 if k not in("blue","sperm") else 420)
        text_c(d,"TOP 5",120,int(190*pop(p/0.8)),YEL,12); text_c(d,"OZEAN-DUELLE",330,int(110*pop((p-0.3)/0.8)),WHITE,10)
    elif ty=="place":
        a=ease((p-0.3)/0.9); shake=(math.sin(n*7.3)*12 if 0.9<p<1.3 else 0)
        place(img,dd["a"][1],t,-400+a*900+shake,560+bob(0),620,flip=True,glow=(255,60,80,140))
        place(img,dd["b"][1],t,W+400-a*900+shake,560+bob(1),620,glow=(60,150,255,140))
        text_c(d,dd["lab"],60,int(130*pop(p/0.7)),YEL,10)
        if p>0.9:
            fl=max(0,1-(p-0.9)/0.35)
            if fl>0: d.rectangle([0,0,W,H],fill=(255,255,255,int(180*fl)))
            text_c(d,"VS",470,int(170*pop((p-0.9)/0.7)),YEL,14)
            text_c(d,dd["a"][0].upper(),790,int(64*pop((p-1.1)/0.6)),(255,110,120,255),8,x=500,maxw=820)
            text_c(d,dd["b"][0].upper(),790,int(64*pop((p-1.2)/0.6)),(120,185,255,255),8,x=1420,maxw=820)
    elif ty in("fa","fb"):
        A=ty=="fa"; name,kind=dd["a"] if A else dd["b"]; facts=dd["af"] if A else dd["bf"]; col=RED if A else BLUE
        ax=560 if A else 1360; a=ease(p/0.8)
        place(img,kind,t,ax+(-1 if A else 1)*(1-a)*500,540+bob(0),760,flip=A,glow=((255,60,80,120) if A else (60,150,255,120)))
        header(d,dd); text_c(d,name.upper(),130,int(80*pop(p/0.7)),col,9,x=ax,maxw=860)
        cx=1080 if A else 90
        for i,(ct,ft) in enumerate(zip(chip_times(s,4),facts)):
            chip(d,cx,300+i*150,750,ft,(t-ct)/0.6,col)
    elif ty=="stats":
        header(d,dd); text_c(d,"DER VERGLEICH",110,int(70*pop(p/0.7)),YEL,9)
        place(img,dd["a"][1],t,330,330+bob(0),420,flip=True); place(img,dd["b"][1],t+1,1590,330+bob(1),420)
        text_c(d,"VS",290,80,WHITE,8)
        for i,(ct,(lab,va,vb,na,nb)) in enumerate(zip(chip_times(s,3),dd["rows"])):
            r=ease((t-ct-0.2)/0.9)
            if t<ct: continue
            y=560+i*130; mx=max(na,nb); la=int(40+700*na/mx*r); lb=int(40+700*nb/mx*r)
            d.rounded_rectangle([960-760,y,960-20,y+80],radius=40,fill=(0,0,0,100)); d.rounded_rectangle([960+20,y,960+760,y+80],radius=40,fill=(0,0,0,100))
            d.rounded_rectangle([960-20-la,y,960-20,y+80],radius=40,fill=RED); d.rounded_rectangle([960+20,y,960+20+lb,y+80],radius=40,fill=BLUE)
            d.text((960-740,y+12),va,font=F(48),fill=WHITE,stroke_width=5,stroke_fill=(10,10,20))
            f=F(48); w=d.textlength(vb,font=f); d.text((960+740-w,y+12),vb,font=f,fill=WHITE,stroke_width=5,stroke_fill=(10,10,20))
            f=F(30); w=d.textlength(lab,font=f); d.rounded_rectangle([960-w/2-20,y-22,960+w/2+20,y+22],radius=22,fill=YEL); d.text((960-w/2,y-17),lab,font=f,fill=(20,20,30,255))
    elif ty=="story":
        header(d,dd); text_c(d,"IN DER NATUR",110,int(70*pop(p/0.7)),YEL,9)
        k=p/dur; win=dd["win"]; wk,lk=(dd["a"][1],dd["b"][1]) if win=="a" else (dd["b"][1],dd["a"][1])
        if dd["story"]=="never":
            place(img,dd["a"][1],t,960-ease(k*1.5)*600,450+bob(0),560,flip=False,alpha=0.85)
            place(img,dd["b"][1],t,960+ease(k*1.5)*560,680+bob(1),700,flip=True)
            text_c(d,"?",380,int(200*pop((p-1)/0.8)),YEL,12)
            text_c(d,"† vor ca. 3,6 Mio. Jahren",250,44,(200,220,240,255),6,x=420,maxw=700)
        elif dd["story"]=="circle":
            place(img,"sperm",t,960,600+bob(0),700)
            for j in range(3):
                ang=t*0.6+j*2.094; x=960+math.cos(ang)*700; y=600+math.sin(ang)*300
                place(img,"orca",t+j,x,y,300,flip=math.sin(ang)>0)
            if p>2: chip(d,1240,250,600,"Schutz-Kreis",(p-2)/0.6,YEL)
        elif dd["story"]=="extinct":
            fade=max(0.08,1-ease(max(0,k-0.25)/0.5))
            place(img,"mega",t,620,600+bob(0),760,flip=True,alpha=fade)
            place(img,"shark",t,1450,620+bob(1),440,glow=(255,215,60,120) if k>0.6 else None)
            if k>0.55: text_c(d,"† AUSGESTORBEN",860,int(64*pop((k-0.55)*4)),(200,210,225,255),8,x=620,maxw=800)
            if k>0.7: text_c(d,"LEBT HEUTE NOCH",860,int(60*pop((k-0.7)*4)),YEL,8,x=1450,maxw=800)
        elif dd["story"]=="scars":
            place(img,"sperm",t,960,560+bob(0),1150)
            for j in range(9):
                if p>1.5+j*0.35:
                    x=560+j*85+30*math.sin(j*2.1); y=520+50*math.cos(j*1.7); r=18+8*(j%3)
                    d.ellipse([x-r,y-r,x+r,y+r],outline=(230,230,235,220),width=5)
            if p>3: chip(d,1220,260,600,"Saugnapf-Narben",(p-3)/0.6,YEL)
        else:
            lx=300+k*1500; wx=lx-560
            place(img,lk,t*1.6,lx,600+bob(1),520,flip=True)
            place(img,wk,t*1.2,wx,560+bob(0),600,flip=True,glow=(255,215,60,110))
            if dd["story"]=="pod":
                for j in range(2): place(img,"orca",t+j,wx-260-j*200,330+j*480+bob(j+2),380,flip=True)
            if k>0.3: text_c(d,"FLUCHT!",820,int(80*pop((k-0.3)*4)),(120,185,255,255),9)
    elif ty=="verdict":
        win=dd["win"]; wn,wk=dd["a"] if win=="a" else dd["b"]; ln,lk=dd["b"] if win=="a" else dd["a"]
        for c in conf:
            y=(c[1]+p*500)%(H+100)-50; x=c[0]+40*math.sin(p*3+c[3]); d.rectangle([x,y,x+12,y+22],fill=c[2]+(255,))
        img=Image.alpha_composite(img,ov); ov=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
        a=ease(p/0.8); place(img,lk,t,1650,860,300,alpha=0.45)
        place(img,wk,t,960,600+bob(0),500+300*a,flip=True,glow=(255,215,60,200))
        cx,cy,cw=960,330-60*a,90
        d.polygon([(cx-cw,cy+50),(cx-cw,cy-25),(cx-cw/2,cy+12),(cx,cy-50),(cx+cw/2,cy+12),(cx+cw,cy-25),(cx+cw,cy+50)],fill=YEL,outline=(180,120,0,255),width=6)
        header(d,dd); text_c(d,"SIEGER:",95,int(56*pop(p/0.5)),WHITE,7); text_c(d,wn.upper()+"!",150,int(100*pop((p-0.15)/0.6)),YEL,10)
    else:
        kinds=["orca","shark","mantis","octo","croc","bull","sperm","squid","mega","blue"]
        for i,k in enumerate(kinds):
            x=200+(i%5)*380; y=330+(i//5)*300+bob(i); place(img,k,t+i,x,y,300)
        text_c(d,"WELCHES DUELL ALS NÄCHSTES?",80,int(80*pop(p/0.7)),YEL,9)
        if p>3:
            q=p-3; s2="ABONNIEREN"; f=F(64); w=d.textlength(s2,font=f); y=820+int(60*(1-ease(q/0.4)))
            d.rounded_rectangle([960-w/2-50,y-20,960+w/2+50,y+90],radius=55,fill=(230,30,40,255)); d.text((960-w/2,y),s2,font=f,fill=WHITE)
    for b in bubbles:
        y=(b[1]-t*b[3])%(H+80)-40; x=b[0]+14*math.sin(t*1.5+b[4]); r=b[2]
        d.ellipse([x-r,y-r,x+r,y+r],outline=(220,245,255,130),width=3); d.ellipse([x-r*0.5,y-r*0.6,x-r*0.1,y-r*0.2],fill=(255,255,255,150))
    for ch in CHUNKS:
        if ch[0][0]-0.05<=t<ch[-1][1]+0.2:
            base=50
            def wid(sz): return sum(F(sz).getlength(w) for _,_,w in ch)+F(sz).getlength(" ")*(len(ch)-1)
            while wid(base)>1700: base-=2
            x=(W-wid(base))/2; y=985
            d.rounded_rectangle([x-24,y-12,x+wid(base)+24,y+base+18],radius=20,fill=(0,0,0,120))
            for (a0,a1,w) in ch:
                act=a0<=t<a1+0.05
                d.text((x,y),w,font=F(base),fill=YEL if act else WHITE,stroke_width=4,stroke_fill=(5,15,35,255)); x+=F(base).getlength(w+" ")
            break
    d.rectangle([0,H-8,int(W*t/DUR),H],fill=YEL)
    return Image.alpha_composite(img,ov).convert("RGB")
def render_chunk(args):
    i,a,b=args; out=f"{S}/chunk_{i:03d}.mp4"
    ff=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
        "-c:v","libx264","-preset","medium","-crf","20","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
    for n in range(a,b): ff.stdin.write(frame(n).tobytes())
    ff.stdin.close(); ff.wait(); return out
def fmt(s): s=int(s); return f"{s//60}:{s%60:02d}"
if __name__=="__main__":
    mode=sys.argv[1]
    if mode=="preview":
        pts=[]
        for s in SEG[:2]+[SEG[3],SEG[5],SEG[29],SEG[30],SEG[33],SEG[34],SEG[35],SEG[36],SEG[-1]]: pts.append(s["st"]+min(4.5,(s["en"]-s["st"])*0.7))
        ims=[frame(int(x*FPS)).resize((640,360)) for x in pts]
        sheet=Image.new("RGB",(640*3,360*((len(ims)+2)//3)))
        for i,im in enumerate(ims): sheet.paste(im,((i%3)*640,(i//3)*360))
        sheet.save(S+"/lprev.png"); print("DUR",fmt(DUR))
    else:
        audio()
        import multiprocessing as mp
        nch=32; step=math.ceil(N/nch); jobs=[(i,i*step,min(N,(i+1)*step)) for i in range(nch)]
        with mp.get_context("fork").Pool(4) as pool: outs=pool.map(render_chunk,jobs,chunksize=1)
        with open(S+"/list.txt","w") as f:
            for o in outs: f.write(f"file '{o}'\n")
        out=OUTDIR+"/top5_ozean_duelle.mp4"
        subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i",S+"/list.txt","-i",S+"/lmix.wav","-c:v","copy","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",out],check=True)
        # chapters
        ch=[("0:00","Intro")]+[(fmt(SEG[1+6*i]["st"]),f"{dd['lab'].title()}: {dd['a'][0]} vs. {dd['b'][0]}") for i,dd in enumerate(D)]+[(fmt(SEG[-1]["st"]),"Welches Duell als Nächstes?")]
        json.dump(ch,open(S+"/chapters.json","w"),ensure_ascii=False); print("DONE",fmt(DUR)); print(ch)
