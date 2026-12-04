"""OZEAN-DUELL Cartoon — German narration (Chatterbox) over a bouncy cartoon score + foley → mix.wav.
LIB=<lemo-opuscar> "$LIB/.venv/bin/python" mix.py <ep> [out.wav]"""
import os, sys, json, zlib
import numpy as np, soundfile as sf, soxr
LIB = os.environ['LIB']; sys.path.insert(0, LIB)
from core.audio import sampler as S
from core.audio.sfx import SR, add, noise, lp, hp, bp, env_exp, t_, norm, whoosh, thump, pop, ding, compress, limit
from scipy.ndimage import uniform_filter1d

EP = sys.argv[1]; HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ep', EP)
TM = json.load(open(os.path.join(HERE, 'captions.json'))); DUR = TM['dur']; N = int(DUR * SR); EV = json.load(open(os.path.join(HERE, 'events.json')))['ev']
seed = zlib.crc32(EP.encode()) % 1000; rng = np.random.default_rng(seed)
def rms(x): return float(np.sqrt(np.mean(x ** 2)) + 1e-9)
def splash(d=.5): return hp(noise(d), 1500) * env_exp(d, .09)
def squelch(d=.45): x = t_(d); return bp(noise(d), 300, 1500) * (1 + np.sin(2 * np.pi * 18 * x)) * env_exp(d, .15)
def slap(d=.5): return norm(bp(noise(d), 800, 6000) * env_exp(d, .025)) + norm(np.sin(2 * np.pi * (90 - 40 * t_(d)) * t_(d)) * env_exp(d, .08))
def chomp(v=1.): d = .3; x = t_(d); return norm(hp(noise(d), 1800) * env_exp(d, .012) + .8 * np.sin(2 * np.pi * (220 - 150 * x) * x) * env_exp(d, .05)) * v
def crack(): d = .8; return norm(hp(noise(d), 2500) * env_exp(d, .05) + .5 * norm(bp(noise(d), 3000, 9000) * env_exp(d, .25)))
def twinkle():
    out = np.zeros(int(.7 * SR))
    for i, f in enumerate([2093, 2637, 3136, 4186]): x = np.sin(2 * np.pi * f * t_(.4)) * env_exp(.4, .1); a = int(i * .06 * SR); out[a:a + len(x)] += x
    return out
def bubbles(n, d):
    out = np.zeros(int((d + .3) * SR)); r = np.random.default_rng(3)
    for _ in range(n):
        dd = r.uniform(.05, .12); x = t_(dd); f = r.uniform(400, 1400); b = np.sin(2 * np.pi * (f + 2.5 * f * x / dd) * x) * np.sin(np.pi * x / dd); i = int(r.uniform(0, d) * SR); out[i:i + len(b)] += b * r.uniform(.3, 1)
    return norm(out)

fx = np.zeros((N, 2), np.float32)
for e in EV:
    t, ty = e['t'], e['type']
    if ty == 'cut': add(fx, norm(whoosh(.35)) * .8, max(0, t - .15), .5)
    elif ty == 'score': add(fx, norm(ding(1.)), t, .6, -.3 if e['w'] == 'A' else .3)
    elif ty == 'clash': add(fx, norm(thump(1, 60)), t, 1.1); add(fx, norm(splash()), t, .5); add(fx, norm(whoosh(.5)), t - .5, .6)
    elif ty in ('bite', 'snap'): add(fx, chomp(), t, 1.0); add(fx, norm(whoosh(.35)), t - .35, .4)
    elif ty == 'grab': add(fx, norm(squelch()), t - .1, .9); add(fx, chomp(.6), t, .6); add(fx, norm(whoosh(.4)), t - .4, .4)
    elif ty == 'ram': add(fx, norm(thump(1, 55)), t, 1.2); add(fx, norm(splash()), t, .5); add(fx, norm(lp(noise(1.), 500) * np.sin(np.pi * t_(1.) / 1.) ** 2), t + .05, .5)
    elif ty == 'slap': add(fx, norm(slap()), t, 1.2); add(fx, norm(whoosh(.5)), t - .5, .6)
    elif ty == 'punch': add(fx, norm(slap()), t, 1.1); add(fx, norm(whoosh(.2)), t - .2, .6)
    elif ty == 'roll': add(fx, bubbles(50, .9), t, .7); [add(fx, norm(whoosh(.3)), t + k * .22, .5, (-1) ** k * .5) for k in range(4)]; add(fx, norm(splash(.8)), t + .5, .6)
    elif ty == 'throw': add(fx, norm(squelch()), t - .2, .7); add(fx, norm(whoosh(.6)), t - .1, .8)
    elif ty == 'fly': add(fx, norm(whoosh(1.2)), t, .7, .6)
    elif ty == 'twinkle': add(fx, norm(twinkle()), t, .4, .6)
    elif ty == 'pop': add(fx, norm(pop()), t, .6)
    elif ty == 'zoom': add(fx, norm(whoosh(.4)), t, .4)
    elif ty == 'chomp': add(fx, chomp(.7), t, .7)
    elif ty == 'drop': add(fx, norm(whoosh(.4)), t - .4, .4); add(fx, norm(thump(1, 70)), t, .9)
    elif ty == 'race': add(fx, bubbles(int(e['d'] * 12), e['d'] - .5), t, .35)
    elif ty == 'crack': add(fx, crack(), t, 1.1); add(fx, norm(slap()), t, .7)
    elif ty == 'lid': add(fx, norm(pop()), t, .8); add(fx, norm(whoosh(.5)), t, .4)
    elif ty == 'bulb': add(fx, norm(ding(1.)), t, .6); add(fx, norm(twinkle()), t + .05, .3)
    elif ty == 'stamp': add(fx, norm(thump(.6, 90)), t, 1.0)
add(fx, norm(whoosh(.7)), .02, .6, -.5); add(fx, norm(whoosh(.7)), .05, .6, .5)

# score: bouncy cartoon loop, heavier in the fight, fanfare for the winner (tempo + melody vary by episode)
B = 60 / (120 + seed % 13); ev = []; FIGHT = (TM['T']['fight'], TM['T']['win'])
mels = [['D4', 'F4', 'A4', 'F4', 'G4', 'A4', 'C5', 'A4', 'D4', 'F4', 'A4', 'D5', 'C5', 'A4', 'G4', 'E4'],
        ['A4', 'D5', 'C5', 'A4', 'F4', 'G4', 'A4', 'D4', 'E4', 'F4', 'G4', 'A4', 'C5', 'A4', 'F4', 'E4'],
        ['D4', 'A4', 'F4', 'A4', 'E4', 'A4', 'G4', 'F4', 'D4', 'A4', 'C5', 'A4', 'G4', 'F4', 'E4', 'C4']]
mel = mels[seed % 3]; bas = ['D2', 'D2', 'Bb1', 'Bb1', 'C2', 'C2', 'A1', 'A1']
i = 0; t = .15
while t < FIGHT[1] - .05:
    fight = FIGHT[0] <= t
    if i % 2 == 0: ev.append((t, 'marimba', mel[(i // 2) % 16], .3, .55 if not fight else .7, .2))
    if i % 4 == 0: ev.append((t, 'contrabass_pizz', bas[(i // 4) % 8], .5, .7, -.2))
    if i % 4 == 0: ev.append((t, 'gran_cassa', 'hit', .6, .7 if fight else .45, 0))
    if i % 4 == 2: ev.append((t, 'snare', 'on', .3, .5 if fight else .35, .1))
    if i % 2 == 1: ev.append((t, 'hihat', 'closed', .15, .28, .3))
    if fight and i % 2 == 1: ev.append((t, 'toms', 'low_mallet', .3, .45, -.3))
    t += B / 2; i += 1
for c in [TM['T'][k] for k in ('r1', 'r2', 'r3', 'fight')]: ev += [(c, 'timpani', 'D3', 1.5, .7, 0), (c, 'crash', None, 1.5, .35, 0)]
W0 = TM['T']['win']
for p in ['D4', 'F#4', 'A4', 'D5']: ev.append((W0, 'horn', p, 2.4, .8, 0))
for p in ['D5', 'F#5', 'A5']: ev.append((W0, 'trumpet', p, 2.2, .6, 0))
ev += [(W0, 'crash', None, 3, .5, 0), (W0, 'timpani', 'D3', 2, .8, 0)]
for k, p in enumerate(['D5', 'F#5', 'A5', 'D6']): ev.append((W0 + k * .1, 'glockenspiel', p, 1.5, .55, .2))
for j, t0 in enumerate(np.arange(W0 + 2 * B, DUR - .6, B / 2)):
    ev.append((t0, 'marimba', ['D5', 'A4', 'F#4', 'A4', 'D5', 'F#5', 'A5', 'F#5'][j % 8], .3, .5, .2))
    if j % 2 == 0: ev.append((t0, 'contrabass_pizz', 'D2', .4, .55, -.2))
    if j % 4 == 0: ev.append((t0, 'gran_cassa', 'hit', .5, .45, 0))
music = S.render(ev, DUR + 1); music = music[:N] if len(music) >= N else np.pad(music, ((0, N - len(music)), (0, 0)))

vo = np.zeros((N, 2), np.float32); duck = np.ones(N)
for e in EV:
    if e['type'] != 'voice': continue
    x, sr = sf.read(os.path.join(HERE, 'voice', e['id'] + '_cb.wav'), dtype='float32')
    if x.ndim > 1: x = x.mean(1)
    if sr != SR: x = soxr.resample(x, sr, SR)
    x = compress(norm(x, .9), .3, 3.0); add(vo, x, e['t'], 1.0)
    a, b = int(e['t'] * SR), min(N, int((e['t'] + len(x) / SR) * SR)); duck[a:b] = .4
duck = uniform_filter1d(duck, int(.12 * SR))
tt = np.arange(N) / SR; fade = np.clip((DUR - tt) / .5, 0, 1)
music *= .07 / rms(music); fx *= .1 / rms(fx[np.abs(fx).max(1) > 1e-3]) * .5; vo *= .2 / rms(vo[np.abs(vo).max(1) > 1e-4])
mix = limit((music * duck[:, None] + fx * (.6 + .4 * duck[:, None]) + vo) * fade[:, None], .95)
out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'out', 'mix.wav')
os.makedirs(os.path.dirname(out), exist_ok=True); sf.write(out, mix, SR); print('mix →', out)
