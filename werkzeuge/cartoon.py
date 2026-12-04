# Cartoon-Duell-Shorts (9:16) im aktuellen Ozean-Duelle-Stil.
# Aufruf:  python3 cartoon.py <duell.json> [ausgabe.mp4]      (Vorschau: ... --preview)
# duell.json: siehe duelle/*.json. Stimme: Piper de_DE-thorsten-high (kostenlos, lokal).
import math, random, subprocess, wave, sys, os, json, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, S)
import animals; animals.TOON = True
from animals import animal
VO = S + "/../voice/de_DE-thorsten-high.onnx"
W, H, FPS, SR = 1080, 1920, 30, 22050
FONT = S + "/fonts/LilitaOne-Regular.ttf"; FC = {}
def F(s):
    s = max(8, int(s))
    if s not in FC: FC[s] = ImageFont.truetype(FONT, s)
    return FC[s]
def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
def pop(x): x = max(0, min(1, x)); return 1 + math.sin(x * math.pi * 2.2) * math.exp(-5 * x) * 0.3
YEL = (255, 214, 40, 255); WHITE = (255, 255, 255, 255); NAVY = (14, 26, 52, 255)
BLUE = (40, 120, 235, 255); RED = (225, 55, 60, 255); LBLUE = (120, 205, 255, 255); GREEN = (200, 230, 90, 255)
def text_c(d, txt, y, size, fill, stroke=9, x=W / 2, maxw=1000):
    while F(size).getlength(txt) > maxw and size > 16: size -= 2
    f = F(size); w = d.textlength(txt, font=f)
    d.text((x - w / 2, y), txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=NAVY)

# ---------- Hintergrund (statisch vorberechnet) ----------
g = np.linspace(0, 1, H)[:, None, None]
BG = (np.array([62, 168, 222]) * (1 - g) + np.array([10, 52, 125]) * g).repeat(W, axis=1).astype(np.float32)
R0 = random.Random(7)
bubbles = [[R0.uniform(0, W), R0.uniform(0, H), R0.uniform(6, 16), R0.uniform(60, 160), R0.random() * 6] for _ in range(34)]
weeds = [(x, R0.uniform(110, 230), R0.uniform(16, 28), R0.random() * 6) for x in range(40, W, 95)]
conf = [[R0.uniform(0, W), R0.uniform(-H, 0), R0.choice([(255, 70, 90), (255, 220, 60), (90, 210, 255), (130, 240, 140), (255, 255, 255)]), R0.random() * 6] for _ in range(130)]
def rays(t):
    L = Image.new("L", (W // 4, H // 4), 0); d = ImageDraw.Draw(L)
    for i in range(6):
        x = i * 55 + 10 + 14 * math.sin(t * 0.4 + i * 1.7); w = 14 + 8 * math.sin(t * 0.6 + i); a = int(30 + 18 * math.sin(t * 0.8 + i * 2.1))
        d.polygon([(x, 0), (x + w, 0), (x + w * 2 + 50, H // 4), (x + 30, H // 4)], fill=a)
    L = L.filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR)
    return np.asarray(L, np.float32)[..., None] / 255 * np.array([200, 240, 255]) * np.linspace(1, 0, H)[:, None, None] ** 1.3
SAND_Y = H - 150
def seabed(d, t):
    for (x, hgt, wd, ph) in weeds:
        sw = 18 * math.sin(t * 1.3 + ph)
        d.polygon([(x - wd / 2, SAND_Y + 20), (x + wd / 2, SAND_Y + 20), (x + sw, SAND_Y - hgt)], fill=(40, 140, 110, 255), outline=(20, 70, 60, 255))
    pts = [(x, SAND_Y + 12 * math.sin(x / 90)) for x in range(0, W + 20, 20)] + [(W, H), (0, H)]
    d.polygon(pts, fill=(222, 205, 160, 255)); d.line(pts[:-2], fill=(180, 160, 115, 255), width=5)

# ---------- Comic-Tiere: dicke dunkle Kontur ----------
TC = {}
def toon(kind, w, t, flip=False):
    key = (kind, int(w), round(t * 6) / 6, flip)
    if key in TC: return TC[key]
    a = animal(kind, w, t); pad = 10
    big = Image.new("RGBA", (a.width + 2 * pad, a.height + 2 * pad), (0, 0, 0, 0)); big.alpha_composite(a, (pad, pad))
    al = big.split()[3].point(lambda v: 255 if v > 60 else 0).filter(ImageFilter.MaxFilter(11))
    out = Image.new("RGBA", big.size, NAVY); out.putalpha(al); out.alpha_composite(big)
    if flip: out = out.transpose(Image.FLIP_LEFT_RIGHT)
    if len(TC) > 400: TC.clear()
    TC[key] = out; return out
def place(img, kind, t, cx, cy, w, flip=False, alpha=1.0, glow=None, rot=0):
    lay = toon(kind, max(20, w), t, flip)
    if rot: lay = lay.rotate(rot, expand=True, resample=Image.BICUBIC)
    if alpha < 1: lay = lay.copy(); lay.putalpha(lay.split()[3].point(lambda v: int(v * alpha)))
    x, y = int(cx - lay.width / 2), int(cy - lay.height / 2)
    if glow:
        gl = Image.new("RGBA", lay.size, glow); gl.putalpha(lay.split()[3].filter(ImageFilter.GaussianBlur(16)))
        img.alpha_composite(gl, (x, y))
    img.alpha_composite(lay, (x, y))

def starburst(d, cx, cy, r, fill):
    pts = []
    for k in range(24):
        rr = r if k % 2 == 0 else r * 0.68; a = k * math.pi / 12
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=fill, outline=NAVY, width=7)
def crown(d, cx, cy, cw):
    d.polygon([(cx - cw, cy + 50), (cx - cw, cy - 30), (cx - cw / 2, cy + 10), (cx, cy - 55), (cx + cw / 2, cy + 10), (cx + cw, cy - 30), (cx + cw, cy + 50)], fill=YEL, outline=NAVY, width=7)
    for px, py in ((cx - cw, cy - 30), (cx, cy - 55), (cx + cw, cy - 30)): d.ellipse([px - 13, py - 13, px + 13, py + 13], fill=(235, 60, 80, 255), outline=NAVY, width=4)

class Short:
    def __init__(s, cfg, workdir):
        s.c = cfg; s.segs = []; t = 0.6
        for i, l in enumerate(cfg["L"]):
            p = f"{workdir}/v_{cfg['id']}_{i}.wav"
            if not os.path.exists(p):
                subprocess.run(["python3", "-m", "piper", "-m", VO, "--length-scale", "0.88", "-f", p], input=l.encode(), check=True, capture_output=True)
            with wave.open(p) as w: a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
            s.segs.append((t, a)); t += len(a) / SR + 0.3
        s.DUR = t + 1.6; s.N = int(s.DUR * FPS); s.SC = [(st, st + len(a) / SR) for st, a in s.segs]
        s.POINT = {r: s.SC[r][1] - 0.35 for r in (1, 2, 3)}; s.STAT = {r: s.SC[r][0] + (s.SC[r][1] - s.SC[r][0]) * 0.3 for r in (1, 2, 3)}
        words = []
        for (st, en), l in zip(s.SC, cfg["L"]):
            ws = l.split(); tot = sum(len(w) + 2 for w in ws); c = st
            for w in ws: dd = (en - st) * (len(w) + 2) / tot; words.append((c, c + dd, w)); c += dd
        s.CH = []; cur = []
        for wd in words:
            if cur and sum(len(w[2]) for w in cur) + len(wd[2]) > 16: s.CH.append(cur); cur = []
            cur.append(wd)
            if len(cur) == 3 or wd[2][-1] in ".!?,:" or sum(len(w[2]) for w in cur) >= 13: s.CH.append(cur); cur = []
        if cur: s.CH.append(cur)
    def scene(s, t):
        k = 0
        for i, (st, _) in enumerate(s.SC):
            if t >= st - 0.1: k = i
        return k
    def score(s, t):
        R = s.c["R"]
        return (sum(1 for r in (1, 2, 3) if R[r - 1]["win"] == "A" and t >= s.POINT[r]),
                sum(1 for r in (1, 2, 3) if R[r - 1]["win"] == "B" and t >= s.POINT[r]))
    # ---------- Ton: Stimme + Beat + Effekte ----------
    def audio(s, path):
        DUR = s.DUR; tt = np.arange(int(DUR * SR)) / SR; voice = np.zeros_like(tt); mus = np.zeros_like(tt); rng = np.random.default_rng(5)
        for st, a in s.segs: i = int(st * SR); voice[i:i + len(a)] += a
        def add(at, sig):
            i0 = int(at * SR); e = min(len(mus), i0 + len(sig))
            if 0 <= i0 < len(mus): mus[i0:e] += sig[:e - i0]
        bt = 60 / 120
        for k, b in enumerate(np.arange(0.3, DUR - 1, bt)):
            x = np.arange(int(0.3 * SR)) / SR
            if k % 2 == 0: add(b, np.sin(2 * np.pi * (55 + 90 * np.exp(-x * 30)) * x) * np.exp(-x * 9) * 0.4)
            else: add(b, rng.standard_normal(len(x)) * np.exp(-x * 25) * 0.1)
            xm = np.arange(int(0.22 * SR)) / SR; note = [523.3, 659.3, 784.0, 659.3, 587.3, 698.5, 880.0, 698.5][k % 8]
            add(b + bt / 2, np.sin(2 * np.pi * note * xm) * np.exp(-xm * 14) * 0.06)
            bass = [65.4, 65.4, 73.4, 55][(k // 8) % 4]; xb = np.arange(int(bt * SR)) / SR
            add(b, np.tanh(3 * np.sin(2 * np.pi * bass * xb)) * np.exp(-xb * 3) * 0.1)
        def boom(at):
            x = np.arange(int(1.0 * SR)) / SR; add(at, (np.sin(2 * np.pi * (40 + 60 * np.exp(-x * 6)) * x) + rng.standard_normal(len(x)) * 0.25 * np.exp(-x * 12)) * np.exp(-x * 3.5) * 0.55)
        def ding(at):
            x = np.arange(int(0.6 * SR)) / SR
            for f in (1318.5, 1975.5): add(at, np.sin(2 * np.pi * f * x) * np.exp(-x * 6) * 0.16)
        def whoosh(at):
            x = np.arange(int(0.45 * SR)) / SR; nz = np.convolve(rng.standard_normal(len(x)), np.ones(12) / 12, 'same'); add(at, nz * np.sin(np.pi * x / 0.45) ** 2 * 0.45)
        def splash(at):
            x = np.arange(int(0.4 * SR)) / SR; add(at, rng.standard_normal(len(x)) * np.exp(-x * 10) * 0.35)
        boom(s.SC[0][0] + 0.5)
        for r in (1, 2, 3): whoosh(s.SC[r][0] - 0.2); ding(s.POINT[r])
        whoosh(s.SC[4][0] - 0.2); boom(s.SC[4][0] + 0.6)
        for k in range(4): splash(s.SC[4][0] + 1.5 + k * 1.1)
        boom(s.SC[5][0] + 0.2); ding(s.SC[5][0] + 0.4); ding(s.SC[5][0] + 0.65)
        env = np.convolve(np.abs(voice), np.ones(4000) / 4000, 'same'); duck = 1 - 0.55 * np.clip(env * 12, 0, 1)
        mix = voice * 1.1 + mus * duck; mix *= np.minimum(1, (DUR - tt) / 0.8); mix = np.tanh(mix * 1.1) * 0.9
        with wave.open(path, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
    # ---------- Anzeigetafel ----------
    def scoreboard(s, d, t):
        a, b = s.score(t); c = s.c
        d.rounded_rectangle([40, 70, 540, 160], radius=24, fill=BLUE, outline=NAVY, width=6)
        d.rounded_rectangle([540, 70, 1040, 160], radius=24, fill=RED, outline=NAVY, width=6)
        f = F(44); d.text((72, 92), c["A"]["name"], font=f, fill=WHITE, stroke_width=4, stroke_fill=NAVY)
        w = d.textlength(c["B"]["name"], font=f); d.text((1008 - w, 92), c["B"]["name"], font=f, fill=WHITE, stroke_width=4, stroke_fill=NAVY)
        for val, x, key in ((a, 470, "A"), (b, 612, "B")):
            last = max([s.POINT[r] for r in (1, 2, 3) if c["R"][r - 1]["win"] == key and t >= s.POINT[r]], default=-9)
            text_c(d, str(val), 76, int(76 * pop((t - last) / 0.6)), YEL, 7, x=x)
            if 0 <= t - last < 1.4: text_c(d, "+1", 170 - (t - last) * 20, 52, YEL, 6, x=x - 230 if key == "A" else x + 230)
        d.ellipse([505, 80, 577, 152], fill=WHITE, outline=NAVY, width=6); text_c(d, "VS", 97, 34, NAVY, 0, x=541)
    # ---------- Runden-Grafiken ----------
    def round_visual(s, img, d, t, r, p):
        c = s.c; R = c["R"][r - 1]; ka, kb = c["A"]["kind"], c["B"]["kind"]; typ = R["type"]; won = t >= s.POINT[r]
        bob = lambda k: 14 * math.sin(t * 1.6 + k); st = t >= s.STAT[r] - 0.1; k = ease((t - s.STAT[r]) / 0.9)
        if typ == "size":
            na, nb = R["na"], R["nb"]; m = max(na, nb); wa, wb = 780 * na / m, 780 * nb / m
            place(img, ka, t, 540, 560 + bob(0), wa, flip=True); place(img, kb, t, 540, 900 + bob(1), wb)
            if st:
                text_c(d, R["va"], 400 - 0, int(46 * pop(k)), WHITE, 6, x=540)
                text_c(d, R["vb"], 1080, int(46 * pop(k)), WHITE, 6, x=540)
                for y0, ww in ((470, wa), (1040, wb)):
                    d.line([(540 - ww / 2 * k, y0), (540 + ww / 2 * k, y0)], fill=YEL, width=8)
        elif typ == "speed":
            fast = R["win"]; fk, sk = (ka, kb) if fast == "A" else (kb, ka)
            x1 = -250 + (k * 1300 if st else 0) % 1500; place(img, fk, t * 2, 200 + x1 * 0.6, 600 + bob(0), 420, flip=(fast == "A") or True)
            place(img, sk, t, 700, 960 + bob(1), 520)
            if st:
                for j in range(7): y = 520 + j * 28; xx = 200 + x1 * 0.6 - 260 - j * 20; d.line([(xx - 160, y), (xx, y)], fill=(255, 255, 255, 170), width=6)
                text_c(d, "TURBO!", 330, int(80 * pop(k)), YEL, 9)
                text_c(d, R["va"] if fast == "A" else R["vb"], 760, 52, WHITE, 6, x=230)
        elif typ == "weight":
            na, nb = R["na"], R["nb"]; ang = (-1 if nb > na else 1) * 9 * k if st else 0; cx, cy = 540, 980
            d.polygon([(cx - 60, cy + 120), (cx + 60, cy + 120), (cx, cy + 10)], fill=(170, 100, 50, 255), outline=NAVY, width=6)
            dx, dy = 430 * math.cos(math.radians(ang)), 430 * math.sin(math.radians(ang))
            d.line([(cx - dx, cy - dy), (cx + dx, cy + dy)], fill=(200, 140, 70, 255), width=26)
            place(img, ka, t, cx - dx * 0.75, cy - dy * 0.75 - 90, 300, flip=True); place(img, kb, t, cx + dx * 0.75, cy + dy * 0.75 - 110, 380)
            if st: text_c(d, R["va"], 560, 50, WHITE, 6, x=260); text_c(d, R["vb"], 560, 50, WHITE, 6, x=820)
            if won: text_c(d, "SCHWERER!", 650, int(70 * pop((t - s.POINT[r]) / 0.6)), YEL, 8)
        else:  # "bars": zwei Balken mit Werten + Stichwort
            place(img, ka, t, 330, 560 + bob(0), 460, flip=True); place(img, kb, t, 750, 820 + bob(1), 500)
            if st:
                mx = max(R["na"], R["nb"])
                for i, (nm, val, num, col) in enumerate(((c["A"]["name"], R["va"], R["na"], BLUE), (c["B"]["name"], R["vb"], R["nb"], RED))):
                    y = 1090 + i * 100; d.rounded_rectangle([60, y, 1020, y + 76], radius=38, fill=(0, 0, 0, 110))
                    bw = int(80 + 880 * num / mx * k - 80 * k); d.rounded_rectangle([60, y, 60 + max(76, bw), y + 76], radius=38, fill=col, outline=NAVY, width=5)
                    d.text((90, y + 12), nm, font=F(46), fill=WHITE, stroke_width=4, stroke_fill=NAVY)
                    w = d.textlength(val, font=F(50)); d.text((1000 - w, y + 10), val, font=F(50), fill=WHITE, stroke_width=5, stroke_fill=NAVY)
            if R.get("tag") and won: text_c(d, R["tag"], 400, int(62 * pop((t - s.POINT[r]) / 0.6)), YEL, 8)
    # ---------- Einzelbild ----------
    def frame(s, n):
        c = s.c; t = n / FPS; sc = s.scene(t); p = t - (s.SC[sc][0] - 0.1); ka, kb = c["A"]["kind"], c["B"]["kind"]
        img = Image.fromarray(np.clip(BG + rays(t), 0, 255).astype(np.uint8)).convert("RGBA")
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        for b in bubbles:
            y = (b[1] - t * b[3]) % (H + 80) - 40; x = b[0] + 12 * math.sin(t * 1.5 + b[4]); r = b[2]
            d.ellipse([x - r, y - r, x + r, y + r], outline=(225, 245, 255, 150), width=3)
        seabed(d, t); img = Image.alpha_composite(img, ov); ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        bob = lambda k: 14 * math.sin(t * 1.6 + k)
        if t < 0.6:  # Titelbild (erstes Bild = Vorschaubild)
            place(img, ka, t, 380, 640, 560, flip=True); place(img, kb, t, 620, 1180, 640)
            text_c(d, "WER GEWINNT?", 200, 120, GREEN, 11); text_c(d, c["A"]["name"], 400, 130, LBLUE, 11)
            starburst(d, 540, 930, 150, (240, 70, 90, 255)); text_c(d, "VS", 870, 110, YEL, 9)
            text_c(d, c["B"]["name"], 1420, 130, LBLUE, 11)
        elif sc == 0:
            a = ease((p - 0.5) / 0.9)
            place(img, ka, t, -320 + a * 600, 780 + bob(0), 520, flip=True); place(img, kb, t, W + 320 - a * 560, 1020 + bob(1), 600)
            text_c(d, c["A"]["name"], 300, int(110 * pop((p - 0.5) / 0.6)), WHITE, 10)
            text_c(d, "vs.", 420, int(60 * pop((p - 0.7) / 0.6)), WHITE, 7)
            text_c(d, c["B"]["name"], 490, int(110 * pop((p - 0.9) / 0.6)), LBLUE, 10)
        elif sc in (1, 2, 3):
            s.scoreboard(d, t); text_c(d, f"RUNDE {sc}: {c['R'][sc - 1]['label']}", 225, int(78 * pop(p / 0.6)), YEL, 9)
            s.round_visual(img, d, t, sc, p)
        elif sc == 4:
            s.scoreboard(d, t); q = p
            text_c(d, "KAMPF!", 290, int(130 * pop((q - 0.4) / 0.6)), YEL, 11)
            wk, lk = (ka, kb) if c["win"] == "A" else (kb, ka); wl = c["A"] if c["win"] == "A" else c["B"]
            dur = s.SC[4][1] - s.SC[4][0]; k = min(1, q / dur)
            if k < 0.35:  # aufeinander zu
                a = ease(k / 0.35); place(img, ka, t, -200 + a * 520, 900 + bob(0), 460, flip=True); place(img, kb, t, W + 260 - a * 560, 930 + bob(1), 620)
                if a > 0.95: starburst(d, 540, 900, 120, (255, 255, 255, 220))
            else:  # Sieger jagt Verlierer davon
                a = (k - 0.35) / 0.65
                place(img, lk, t * 2, 360 - a * 900, 860 + 30 * math.sin(t * 9), 380, flip=False)
                place(img, wk, t, 760 - a * 420, 930 + bob(1), 640, flip=False, glow=(255, 215, 60, 120))
                if wl.get("hit") and int(t * 3) % 2 == 0: text_c(d, wl["hit"], 640, 64, WHITE, 7, x=600)
        else:
            wn = (c["A"] if c["win"] == "A" else c["B"]); a = ease(p / 0.8)
            for cf in conf:
                y = (cf[1] + p * 600) % (H + 100); x = cf[0] + 40 * math.sin(p * 3 + cf[3]); d.rectangle([x, y, x + 12, y + 22], fill=cf[2] + (255,))
            img = Image.alpha_composite(img, ov); ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
            place(img, wn["kind"], t, W / 2, 920 + bob(0), int(420 + 220 * a), glow=(255, 215, 60, 170))
            crown(d, W / 2, 700 - 40 * a, 100); s.scoreboard(d, t)
            text_c(d, "SIEGER", 250, int(76 * pop(p / 0.5)), WHITE, 9); text_c(d, wn["name"] + "!", 330, int(124 * pop((p - 0.15) / 0.6)), LBLUE, 11, maxw=1000)
            if p > 1.5: text_c(d, c.get("next", "Wer soll als Nächstes kämpfen?"), 1250, 46, WHITE, 6)
        # Untertitel
        for ch in s.CH:
            if ch[0][0] - 0.05 <= t < ch[-1][1] + 0.15 or (ch is s.CH[-1] and t >= ch[0][0]):
                sp = pop((t - ch[0][0]) / 0.5); base = 78
                def wid(sz): return sum(F(sz * 1.08).getlength(w.upper()) for _, _, w in ch) + F(sz).getlength(" ") * (len(ch) - 1)
                while wid(base) > 960: base -= 4
                x = (W - wid(base * sp)) / 2; y = 1380
                for (a0, a1, w) in ch:
                    act = a0 <= t < a1 + 0.05
                    d.text((x, y), w.upper(), font=F(base * (1.08 if act else 1) * sp), fill=YEL if act else WHITE, stroke_width=10, stroke_fill=NAVY)
                    x += F(base * 1.08 * sp).getlength(w.upper()) + F(base * sp).getlength(" ")
                break
        return Image.alpha_composite(img, ov).convert("RGB")

def render(cfg, out, workdir):
    s = Short(cfg, workdir); wav = f"{workdir}/mix_{cfg['id']}.wav"; s.audio(wav)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
                           "-c:v", "libx264", "-preset", "medium", "-pix_fmt", "yuv420p", "-crf", "20", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for n in range(s.N): ff.stdin.write(s.frame(n).tobytes())
    ff.stdin.close(); ff.wait(); return round(s.DUR, 1)

if __name__ == "__main__":
    cfg = json.load(open(sys.argv[1])); work = os.environ.get("WORK", "/tmp/ozean_work"); os.makedirs(work, exist_ok=True)
    if "--preview" in sys.argv:
        s = Short(cfg, work); ts = [0.1, s.SC[0][0] + 1.8, s.STAT[1] + 1, s.POINT[2] + 0.3, s.POINT[3] + 0.3, s.SC[4][0] + 1.0, s.SC[4][0] + 3.5, s.SC[5][0] + 2.0]
        sheet = Image.new("RGB", (270 * len(ts), 480))
        for j, tt in enumerate(ts): sheet.paste(s.frame(int(tt * FPS)).resize((270, 480)), (j * 270, 0))
        sheet.save(work + "/preview.jpg"); print(work + "/preview.jpg")
    else:
        out = sys.argv[2] if len(sys.argv) > 2 else f"{work}/{cfg['id']}.mp4"; print(out, render(cfg, out, work))
