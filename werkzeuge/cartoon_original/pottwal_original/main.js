// OZEAN-DUELL: POTTWAL vs. RIESENKALMAR — cartoon look, German narration, ~35 s vertical short.
// Safe zones (CLAUDE.md): UI between y≈232 and y≈1440 of 1920, right-hand 150 px kept clear of text.
import { clamp, seg, ss, eo, ei, eio, back, mulberry } from '/core/lib.js';

const CAP = await (await fetch('captions.json')).json();
const W = innerWidth || 1080, H = innerHeight || 1920, DUR = CAP.dur, TAU = Math.PI * 2;
const cv = document.getElementById('ov'); cv.width = W; cv.height = H; const g = cv.getContext('2d');
const s = W / 1080, SAFE_TOP = 232, CX = 540;               // everything centred
const SCORE_TOP = 150;                                     // scoreboard sits higher (Dominik's choice), text stays where it is
const LINE = '#0a1424';
const lerp = (a, b, k) => a + (b - a) * k;

// ———————————————— shapes (units: ≈2 long, facing +x, y down) ————————————————
const smooth = pts => { const p = new Path2D(), n = pts.length, m = i => [(pts[i % n][0] + pts[(i + 1) % n][0]) / 2, (pts[i % n][1] + pts[(i + 1) % n][1]) / 2];
  const a = m(n - 1); p.moveTo(...a); for (let i = 0; i < n; i++) p.quadraticCurveTo(pts[i][0], pts[i][1], ...m(i)); p.closePath(); return p; };
const ell = (x, y, rx, ry, r = 0) => { const p = new Path2D(); p.ellipse(x, y, rx, ry, r, 0, TAU); return p; };
const swing = (pts, ph, amp = .1) => pts.map(([x, y]) => x < -.45 ? [x, y + Math.sin(ph) * amp * (-.45 - x) / .6] : [x, y]);

function pottwal(a, t) {
  const C = { body: '#4f6383', light: '#6f86a8', jaw: '#e9edf3', fin: '#455876' };
  const body = smooth(swing([[1.0, -.06], [.98, -.26], [.86, -.37], [.5, -.39], [.1, -.37], [-.18, -.31], [-.3, -.35], [-.42, -.25], [-.62, -.14], [-.8, -.06], [-.95, -.24], [-1.13, -.33], [-1.05, -.11], [-.98, 0], [-1.05, .11], [-1.13, .3], [-.95, .2], [-.8, .06], [-.55, .13], [-.2, .25], [.2, .31], [.5, .29], [.8, .22], [.98, .13]], a.ph, a.amp ?? .1));
  const L = [{ p: smooth([[.42, .22], [.3, .45], [.18, .47], [.24, .25]]), c: C.fin, out: 1 }, { p: body, c: C.body, out: 1 },
    { p: ell(.55, -.24, .38, .09, -.05), c: C.light, clip: body }];
  const st = [];
  for (let i = 0; i < 6; i++) { const p = new Path2D(), x = -.55 + i * .09; p.moveTo(x, -.2); p.quadraticCurveTo(x + .04, -.05, x, .1); st.push(p); }   // wrinkles
  if (a.scars) for (const [x, y, r] of [[.6, -.05, .06], [.75, -.15, .045], [.5, .08, .05], [.85, .02, .04], [.66, .12, .035], [.4, -.15, .04]]) { const p = new Path2D(); p.arc(x, y, r * a.scars, 0, TAU); st.push(p); }
  return { L, st, eyes: [[.44, .1, .07]], jaw: a.open || 0 };
}
function pottwalJaw(open, lw) {         // narrow lower jaw hinged at the mouth corner; teeth only show when it opens
  const hx = .34, hy = .24, an = open * .55, c = Math.cos(an), sn = Math.sin(an);
  const J = ([x, y]) => [hx + (x - hx) * c - (y - hy) * sn, hy + (x - hx) * sn + (y - hy) * c];
  if (open > .05) {                      // mouth interior + upper gum line
    const tip = J([.93, .17]); g.fillStyle = '#5a1020'; g.beginPath(); g.moveTo(hx, hy); g.lineTo(.97, .14); g.lineTo(tip[0], tip[1]); g.closePath(); g.fill();
    g.fillStyle = '#c95a6a'; g.beginPath(); g.moveTo(hx + .05, hy - .005); g.lineTo(.95, .145); g.lineTo(.95, .16); g.lineTo(hx + .05, hy + .01); g.closePath(); g.fill(); }
  const jaw = smooth([[.33, .2], [.6, .18], [.9, .16], [.95, .19], [.9, .23], [.6, .27], [.33, .29]].map(J));
  if (open > .05) { g.fillStyle = '#fbfbf2'; g.strokeStyle = LINE; g.lineWidth = lw * .45;
    for (let k = 0; k < 8; k++) { const x = .42 + k * .065, b1 = J([x, .185 - (x - .33) * .05]), b2 = J([x + .035, .183 - (x - .33) * .05]), tp = J([x + .017, .11 - (x - .33) * .05]);
      g.beginPath(); g.moveTo(...b1); g.lineTo(...tp); g.lineTo(...b2); g.closePath(); g.fill(); g.stroke(); } }
  g.fillStyle = '#dfe5ee'; g.fill(jaw); g.strokeStyle = LINE; g.lineWidth = lw; g.stroke(jaw);
}
function kalmar(a, t) {
  const C = { body: '#e5564d', dark: '#b8383a', fin: '#d44a44' }, L = [], reach = a.reach || 0;
  L.push({ p: smooth([[-.52, -.14], [-.82, -.44], [-1.04, -.02], [-.82, .44], [-.52, .14]]), c: C.fin, out: 1 });
  // eight arms
  for (let k = 0; k < 8; k++) { const side = (k - 3.5) / 3.5, left = [], right = [];
    for (let i = 0; i <= 12; i++) { const u = i / 12, w = .055 * (1 - u * .8);
      const x = .3 + u * (.55 + reach * .25), y = side * (.12 + u * .22 * (1 - reach * .6)) + Math.sin(t * 6 + k + u * 5) * .06 * u;
      left.push([x, y - w]); right.push([x, y + w]); }
    L.push({ p: smooth([...left, ...right.reverse()]), c: k % 2 ? C.body : C.dark, out: 1 }); }
  // two long hunting tentacles with clubs; reach stretches them
  const tl = .95 + reach * 1.25, tips = [];
  for (const sd of [-1, 1]) { const left = [], right = [];
    for (let i = 0; i <= 16; i++) { const u = i / 16, w = .035;
      const x = .3 + u * tl, y = sd * (.08 + u * .1 * (1 - reach)) + Math.sin(t * 5 + sd + u * 6) * .07 * u * (1 - reach * .8);
      left.push([x, y - w]); right.push([x, y + w]); if (i === 16) tips.push([x, y]); }
    L.push({ p: smooth([...left, ...right.reverse()]), c: C.body, out: 1 });
    const [x, y] = tips[tips.length - 1]; L.push({ p: ell(x + .06, y, .13, .07), c: C.dark, out: 1 }); }
  const mantle = smooth([[.1, -.2], [-.3, -.23], [-.72, -.15], [-1.0, 0], [-.72, .15], [-.3, .23], [.1, .2]]);
  L.push({ p: mantle, c: C.body, out: 1 });
  for (const [x, y, r] of [[-.3, -.1, .045], [-.55, .05, .04], [-.15, .08, .035], [-.75, -.04, .03], [-.42, .12, .03]]) L.push({ p: ell(x, y, r, r * .8), c: C.dark, clip: mantle });
  L.push({ p: ell(.2, 0, .16, .2), c: C.body, out: 1 });
  return { L, st: [], eyes: [[.21, -.03, .13 * (a.eyeSc || 1)]] };
}
const MAKE = { pottwal, kalmar };
function draw(kind, x, y, sc, dir, a, t) {
  const A = MAKE[kind](a, t);
  g.save(); g.translate(x, y); g.rotate(a.rot || 0); g.scale(sc * dir * (a.sx || 1), sc * (a.sy || 1));
  g.lineJoin = g.lineCap = 'round'; const lw = 9 / sc;
  for (const l of A.L) { if (l.clip) { g.save(); g.clip(l.clip); g.fillStyle = l.c; g.fill(l.p); g.restore(); } else { g.fillStyle = l.c; g.fill(l.p); } if (l.out) { g.strokeStyle = LINE; g.lineWidth = lw; g.stroke(l.p); } }
  g.strokeStyle = 'rgba(10,20,36,.55)'; g.lineWidth = lw * .55; for (const p of A.st) g.stroke(p);
  if (kind === 'pottwal') pottwalJaw(A.jaw, lw);
  for (const [ex, ey, r] of A.eyes) {
    g.fillStyle = '#fff'; g.beginPath(); g.arc(ex, ey, r, 0, TAU); g.fill(); g.strokeStyle = LINE; g.lineWidth = lw * .6; g.stroke();
    const bl = a.blink ? .12 : 1; g.fillStyle = '#111'; g.beginPath(); g.ellipse(ex + r * .2 + (a.look || 0) * r * .3, ey + r * .05, r * .55, r * .55 * bl, 0, 0, TAU); g.fill();
    if (!a.blink) { g.fillStyle = '#fff'; g.beginPath(); g.arc(ex + r * .38, ey - r * .2, r * .2, 0, TAU); g.fill(); }
    if (a.dizzy) { g.strokeStyle = '#111'; g.lineWidth = lw * .5; g.beginPath(); for (let i = 0; i < 30; i++) { const an = i * .5 + t * 12, rr = r * .5 * i / 30; g.lineTo(ex + Math.cos(an) * rr, ey + Math.sin(an) * rr); } g.stroke(); }
    if (a.angry) { g.strokeStyle = LINE; g.lineWidth = lw * .9; g.beginPath(); g.moveTo(ex - r * 1.1, ey - r * 1.5); g.lineTo(ex + r * 1.0, ey - r * .85); g.stroke(); }
  }
  g.restore();
}

// ———————————————— text + fx ————————————————
await Promise.all(['400 100px "Lilita One"', '600 60px Fredoka', '700 60px Fredoka'].map(f => document.fonts.load(f)));
function txt(t, x, y, size, fill, o = {}) {
  g.save(); g.translate(x * s, y * s); if (o.rot) g.rotate(o.rot); if (o.sc !== undefined) g.scale(Math.max(.001, o.sc), Math.max(.001, o.sc));
  g.textAlign = o.align || 'center'; g.textBaseline = 'middle'; g.font = `${o.w || '400'} ${size * s}px ${o.fam || '"Lilita One"'}`; g.lineJoin = 'round'; g.globalAlpha = o.alpha ?? 1;
  if (o.stroke !== null) { g.lineWidth = size * s * (o.lw ?? .2); g.strokeStyle = o.stroke || LINE; g.strokeText(t, 0, 0); }
  g.fillStyle = fill; g.fillText(t, 0, 0); g.restore();
}
function burst(x, y, r, n, col, k = .55, rot = 0) { g.save(); g.translate(x * s, y * s); g.rotate(rot); g.beginPath();
  for (let i = 0; i < n * 2; i++) { const a = i / (n * 2) * TAU, rr = (i % 2 ? r * k : r) * s; g.lineTo(Math.cos(a) * rr, Math.sin(a) * rr); } g.closePath(); g.fillStyle = col; g.fill(); g.lineWidth = 8 * s; g.strokeStyle = LINE; g.lineJoin = 'round'; g.stroke(); g.restore(); }
function word(t, a, text, x, y, size = 130, col = '#e8463f') { if (t < a || t > a + .85) return; const k = back(clamp((t - a) / .22), 2.6), al = 1 - seg(t, a + .65, a + .85);
  g.save(); g.globalAlpha = al; burst(x, y, 230 * k, 12, '#ffd23f', .56, (t - a) * .6); txt(text, x, y + 4, size, col, { sc: k, rot: -.08 }); g.restore(); }
function title(t, text, a, b, y, size, col, o = {}) { if (t < a || t > b) return; txt(text, CX, y, size, col, { sc: back(clamp((t - a) / .3), 2), alpha: 1 - seg(t, b - .2, b), ...o }); }
function football(x, y, r, rot) { g.save(); g.translate(x * s, y * s); g.rotate(rot); g.scale(r * s, r * s);
  g.fillStyle = '#fff'; g.beginPath(); g.arc(0, 0, 1, 0, TAU); g.fill(); g.save(); g.clip();
  const pent = (cx, cy, rr) => { g.beginPath(); for (let i = 0; i < 5; i++) { const a = -Math.PI / 2 + i / 5 * TAU; g.lineTo(cx + Math.cos(a) * rr, cy + Math.sin(a) * rr); } g.closePath(); g.fillStyle = '#16181d'; g.fill(); };
  pent(0, 0, .36); for (let i = 0; i < 5; i++) { const a = -Math.PI / 2 + i / 5 * TAU; pent(Math.cos(a) * .95, Math.sin(a) * .95, .32); }
  g.restore(); g.strokeStyle = LINE; g.lineWidth = .09; g.beginPath(); g.arc(0, 0, 1, 0, TAU); g.stroke(); g.restore(); }
function crown(x, y, sc, t) { g.save(); g.translate(x * s, y * s); g.rotate(Math.sin(t * 5) * .08); g.scale(sc * s, sc * s);
  const p = new Path2D(); p.moveTo(-80, 40); p.lineTo(-90, -40); p.lineTo(-40, 0); p.lineTo(0, -60); p.lineTo(40, 0); p.lineTo(90, -40); p.lineTo(80, 40); p.closePath();
  g.fillStyle = '#ffd23f'; g.fill(p); g.strokeStyle = LINE; g.lineWidth = 9; g.lineJoin = 'round'; g.stroke(p);
  for (const [cx, cy] of [[-90, -40], [0, -60], [90, -40]]) { g.fillStyle = '#ff5a7a'; g.beginPath(); g.arc(cx, cy, 13, 0, TAU); g.fill(); g.stroke(); } g.restore(); }
function confetti(t, a) { if (t < a) return; const R = mulberry(11);
  for (let i = 0; i < 80; i++) { const x = R() * 1000, vy = 300 + R() * 400, y = -60 + (t - a) * vy + R() * -500, c = ['#ffd23f', '#ff5a7a', '#5ad1ff', '#7be495', '#c49bff'][i % 5];
    g.save(); g.translate((x + Math.sin(t * 3 + i) * 30) * s, y * s); g.rotate(t * 4 + i); g.fillStyle = c; g.fillRect(-10 * s, -6 * s, 20 * s, 12 * s); g.restore(); } }

// ———————————————— ocean background; depth 0 (bright) … 1 (pitch dark) ————————————————
const R0 = mulberry(7), DOTS = Array.from({ length: 46 }, () => [R0(), R0(), R0(), R0()]);
const mix = (c1, c2, k) => { const a = c1.match(/\w\w/g).map(h => parseInt(h, 16)), b = c2.match(/\w\w/g).map(h => parseInt(h, 16)); return `rgb(${a.map((v, i) => Math.round(v + (b[i] - v) * k)).join(',')})`; };
function background(t, depth, flowY = 0, speed = 0) {
  const gr = g.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, mix('3fcff5', '123a78', depth)); gr.addColorStop(.6, mix('1a7fd1', '0a1f4a', depth)); gr.addColorStop(1, mix('0c3f86', '050d24', depth)); g.fillStyle = gr; g.fillRect(0, 0, W, H);
  if (depth < .75) { g.save(); g.globalCompositeOperation = 'lighter'; g.globalAlpha = 1 - depth / .75; for (let i = 0; i < 6; i++) { const x = 60 + i * 190 + Math.sin(t * .5 + i) * 30; const rg = g.createLinearGradient(0, 0, 0, H * .85); rg.addColorStop(0, 'rgba(255,255,255,.13)'); rg.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = rg;
    g.beginPath(); g.moveTo(x * s, 0); g.lineTo((x + 70) * s, 0); g.lineTo((x - 120) * s, H * .85); g.lineTo((x - 250) * s, H * .85); g.fill(); } g.restore(); }
  if (depth > .55) { g.save(); g.globalAlpha = (depth - .55) * 2; for (const [a, b, c] of DOTS.slice(0, 18)) { g.fillStyle = c > .5 ? '#7ff7ff' : '#c6a3ff'; g.beginPath(); g.arc(a * W, ((b * 2000 + flowY * .3) % 2000) * s, (3 + c * 5) * s, 0, TAU); g.fill(); } g.restore(); }  // deep-sea glow specks
  g.strokeStyle = 'rgba(255,255,255,.7)'; g.lineWidth = 4 * s;
  for (const [a, b, c] of DOTS) { const y = ((b * 2100 - t * (80 + c * 120) - flowY) % 2100 + 2100) % 2100 - 90; g.beginPath(); g.arc(a * 1080 * s, y * s, (7 + c * 14) * s, 0, TAU); g.stroke();
    if (speed) { g.beginPath(); g.moveTo(a * 1080 * s, (y + 30) * s); g.lineTo(a * 1080 * s, (y + 30 + speed * 160) * s); g.stroke(); } }
}

// ———————————————— timeline ————————————————
const T = CAP.T, { GRAB, RAM, SLAP } = CAP.cue, SCORE = CAP.score;
const FLASH = [T.r1, T.r2, T.r3, T.fight, T.win];

// returns camera (centre + zoom, in design px), depth, and draw list
function shot(t) {
  const P = { ph: t * 7, angry: false }, K = { ph: t * 7 + 1 };
  let cam = { x: 540, y: 960, z: 1 }, depth = .35, flowY = 0, speed = 0, items = [];
  if (t < T.r1) {                                   // intro: they glide in and face off; camera eases in
    const k = eo(seg(t, .1, 1.4)); P.angry = K.angry = t > 1.4;
    items = [['pottwal', -400 + 680 * k, 1000 + Math.sin(t * 2) * 12, 230, 1, P], ['kalmar', 1500 - 640 * k, 1140 + Math.cos(t * 2) * 12, 180, -1, K]];
    cam = { x: 540, y: 1000, z: lerp(.85, 1.0, eio(seg(t, 0, 3.6))) }; depth = .4;
  } else if (t < T.r2) {                            // round 1: dive race straight down; the whale overtakes
    const l = t - T.r1, lead = lerp(-260, 330, eio(seg(l, .6, 4.2)));
    P.rot = K.rot = Math.PI / 2; P.ph = t * 8; K.ph = t * 8; P.amp = .08;
    items = [['kalmar', 760, 1000 + Math.sin(t * 3) * 8, 165, 1, K], ['pottwal', 320, 1000 + lead + Math.sin(t * 2.5) * 8, 200, 1, P]];
    flowY = l * 900; speed = 1; depth = lerp(.3, 1, seg(l, 0, 5)); cam = { x: 540, y: 1000, z: 1 };
  } else if (t < T.r3) {                            // round 2: size — stacked profiles, then zoom onto the arms
    const l = t - T.r2; P.ph = t * 4; K.ph = t * 4; P.amp = .05;
    items = [['pottwal', 540 + Math.sin(t) * 10, 760, 255, 1, P], ['kalmar', 560 + Math.cos(t) * 10, 1150, 150, 1, K]];
    const zk = ss(seg(l, T.r3 - T.r2 - 1.6, T.r3 - T.r2 - .8)); cam = { x: lerp(540, 790, zk), y: lerp(960, 1240, zk), z: lerp(1, 1.75, zk) }; depth = .5;
    K.reach = zk * .35 * (1 + Math.sin(t * 4) * .3);
  } else if (t < T.fight) {                      // round 3: the eye — slow push-in on the squid's huge eye, football pops next to it
    const l = t - T.r3; K.blink = l > 2.2 && l < 2.35; K.eyeSc = 1 + .15 * ss(seg(l, 3.6, 4.2)); K.look = Math.sin(t * 2);
    items = [['kalmar', 540, 1020, 210, -1, K]];
    cam = { x: lerp(540, 540 - 210 * .21, ss(seg(l, 0, 3))), y: 1010, z: lerp(1.1, 2.4, eo(seg(l, 0, 3.2))) }; depth = .75;
  } else if (t < T.win) {                           // the fight
    P.angry = K.angry = true; P.ph = t * 9; K.ph = t * 9;
    const charge = ss(seg(t, T.fight + .6, GRAB - .2));
    let px = lerp(170, 330, charge), py = 1020, kx = lerp(910, 800, charge), ky = 1060;
    K.reach = ss(seg(t, GRAB - .35, GRAB)) * (1 - ss(seg(t, RAM, RAM + .2)));
    if (t > GRAB && t < RAM) { const w = ss(seg(t, GRAB, GRAB + .2)); py += Math.sin(t * 13) * 10 * w; P.rot = Math.sin(t * 9) * .09 * w; P.open = .35 + .15 * Math.sin(t * 7); }   // wrapped, struggling
    const ram = seg(t, RAM - .2, RAM), back1 = eo(seg(t, RAM, RAM + .5));
    px += 170 * ss(ram) - 90 * back1; kx += 240 * back1; K.dizzy = t > RAM && t < SLAP; K.rot = back1 * .5 * (t < SLAP ? 1 : 0);
    if (t > RAM - .2 && t < RAM + .3) P.open = .9;
    // spin-kick: the whale spins once; the flukes swing round and smack the squid
    // tail slap: quick cartoon U-turn (flip), flukes whip up into the squid, turn back
    const turn = eio(seg(t, SLAP - .75, SLAP - .4)) - eio(seg(t, SLAP + .45, SLAP + .8));
    P.sx = Math.cos(Math.PI * turn) || .001; if (turn > 0) { px += 140 * turn; P.open = 0; }
    const whip = seg(t, SLAP - .35, SLAP + .15); if (whip > 0 && whip < 1) { P.amp = .28; P.ph = -Math.PI / 2 + Math.PI * eio(whip); }
    if (t > SLAP) { const f = seg(t, SLAP, SLAP + 1.4); kx = lerp(kx, 1500, ei(f)); ky = lerp(ky, 250, eo(f)); K.rot = f * 14; K.blink = true; K.reach = 0; K.sx = K.sy = lerp(1, .35, f); }
    items = [['kalmar', kx, ky, 175, -1, K], ['pottwal', px, py, 215, 1, P]];
    const punch = Math.max(t > GRAB && t < GRAB + .5 ? .25 * Math.exp(-(t - GRAB) * 5) : 0, t > RAM && t < RAM + .6 ? .3 * Math.exp(-(t - RAM) * 5) : 0, t > SLAP && t < SLAP + .6 ? .35 * Math.exp(-(t - SLAP) * 5) : 0);
    const fz = lerp(1.0, 1.25, ss(seg(t, T.fight + .8, T.fight + 1.6))) - .35 * ss(seg(t, SLAP + .2, SLAP + 1.3));
    cam = { x: lerp(540, 600, ss(seg(t, T.fight + .8, T.fight + 1.6))), y: lerp(1040, 900, ss(seg(t, SLAP, SLAP + 1.3))), z: fz + punch }; depth = .6;
  } else {                                          // winner: hero bounce, push-in on the sucker scars, back out for the call to action
    const l = t - T.win; P.ph = t * 5; P.scars = ss(seg(l, T.scar - T.win, T.scar - T.win + .6)); P.open = .5 + .5 * Math.sin(l * 4);
    items = [['pottwal', 540, 1030 - Math.abs(Math.sin(l * 4)) * 40, 250, 1, P]];
    const zin = ss(seg(l, T.scar - T.win, T.scar - T.win + .7)) * (1 - ss(seg(l, T.cta - T.win - .8, T.cta - T.win)));
    cam = { x: lerp(540, 540 + 250 * .62, zin), y: lerp(980, 1030, zin), z: lerp(1, 2.0, zin) }; depth = .3;
  }
  return { cam, depth, flowY, speed, items, P, K };
}

window.DUR = DUR;
window.render = t => {
  g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, W, H);
  const S = shot(t);
  const shake = [GRAB, RAM, SLAP].reduce((m, h) => Math.max(m, t > h && t < h + .4 ? Math.exp(-(t - h) * 10) : 0), 0);
  g.save(); if (shake) g.translate(Math.sin(t * 60) * 11 * shake * s, Math.cos(t * 47) * 8 * shake * s);
  // background zooms a little with the camera (parallax)
  g.save(); const bz = 1 + (S.cam.z - 1) * .25; g.translate(W / 2, H / 2); g.scale(bz, bz); g.translate(-W / 2, -H / 2); background(t, S.depth, S.flowY, S.speed); g.restore();
  // world under the camera
  g.save(); g.translate(W / 2, H / 2); g.scale(S.cam.z * s, S.cam.z * s); g.translate(-S.cam.x, -S.cam.y);
  if (t > SLAP && t < T.win) {           // ink trail behind the flying squid
    const R = mulberry(5); for (let i = 0; i < 14; i++) { const f = seg(t - i * .05, SLAP, SLAP + 1.4); if (f <= 0) continue; const x = lerp(800, 1500, ei(f)), y = lerp(1060, 250, eo(f));
      g.fillStyle = 'rgba(20,16,40,.8)'; g.beginPath(); g.arc(x + (R() - .5) * 60, y + (R() - .5) * 60, 30 + i * 3, 0, TAU); g.fill(); g.strokeStyle = LINE; g.lineWidth = 5; g.stroke(); } }
  if (t > RAM && t < RAM + 1.5) {        // ink cloud the squid squirts when rammed
    const a = t - RAM, R = mulberry(9), al = 1 - seg(a, .8, 1.5); g.globalAlpha = al;
    for (let i = 0; i < 12; i++) { const an = R() * TAU, d = (40 + R() * 160) * eo(clamp(a / .6)), r = (40 + R() * 60) * eo(clamp(a / .4));
      g.fillStyle = i % 3 ? '#1b1530' : '#2c2346'; g.beginPath(); g.arc(960 + Math.cos(an) * d, 1060 + Math.sin(an) * d * .7, r, 0, TAU); g.fill(); g.strokeStyle = LINE; g.lineWidth = 5; g.stroke(); } g.globalAlpha = 1; }
  for (const [kind, x, y, sc, dir, a] of S.items) draw(kind, x, y, sc, dir, a, t);
  if (t > T.ball && t < T.fight) { const k = back(clamp((t - T.ball) / .35), 2.2); g.save(); g.translate(540 - 210 * .21 + 90, 900); g.scale(1 / s, 1 / s); football(0, 0, 44 * k, t * 2); g.restore(); }
  g.restore(); g.restore();

  // —— UI (screen space) ——
  scoreboard(t);
  title(t, 'POTTWAL', .35, T.r1, 470, 132, '#7fd3ff'); title(t, 'vs.', .6, T.r1, 585, 80, '#fff'); title(t, 'RIESENKALMAR', .85, T.r1, 700, 112, '#ff8a6b');
  title(t, 'RUNDE 1: TAUCHEN', T.r1 + .05, T.r2, 430, 96, '#ffd23f');
  if (t > T.r1 + .3 && t < T.r2) { const d = Math.round(lerp(0, 2000, ss(seg(t, T.r1 + .3, T.r2 - .6))) / 10) * 10; txt(`${d} m`, CX, 560, 120, '#ffffff', { sc: 1 }); txt('Tiefe', CX, 650, 52, '#9fe6ff', { stroke: LINE, lw: .18 }); }
  title(t, 'RUNDE 2: GRÖSSE', T.r2 + .05, T.r3, 430, 96, '#ffd23f');
  if (t > T.r2 && t < T.r3 - 1.6) { txt('bis 18 m', 760, 560, 72, '#7fd3ff', { sc: back(clamp((t - T.size18) / .3), 2) }); txt('bis 12 m', 760, 960, 72, '#ff8a6b', { sc: back(clamp((t - T.size12 + 0) / .3), 2) }); }
  title(t, 'Fangarme!', T.r3 - 1.6, T.r3, 545, 100, '#ff8a6b');
  title(t, 'RUNDE 3: AUGEN', T.r3 + .05, T.fight, 430, 96, '#ffd23f');
  title(t, 'Größte Augen der Welt!', T.r3 + 1.2, T.fight, 540, 64, '#ffffff');
  title(t, 'KAMPF!', T.fight + .05, T.fight + .9, 640, 170, '#ffd23f');
  word(t, GRAB, 'PACK!', 540, 640); word(t, RAM, 'RAMM!', 540, 640); word(t, SLAP, 'KLATSCH!', 540, 620, 120);
  if (t >= T.win) { confetti(t, T.win); const S2 = shot(t); if (S2.cam.z < 1.2) crown(540, 1030 - Math.abs(Math.sin((t - T.win) * 4)) * 40 - 125, 1.1, t);
    title(t, 'SIEGER', T.win + .1, DUR + 1, 430, 96, '#ffffff'); title(t, 'POTTWAL!', T.win + .3, DUR + 1, 545, 140, '#7fd3ff');
    title(t, 'Saugnapf-Narben!', T.scar + .2, T.cta - .3, 1240, 72, '#ff8a6b');
    title(t, 'Wer soll als Nächstes kämpfen?', T.cta, DUR + 1, 1240, 54, '#ffffff'); }
  captions(t);
  for (const c of FLASH) if (t >= c && t < c + .1) { g.fillStyle = `rgba(255,255,255,${.75 * (1 - (t - c) / .1)})`; g.fillRect(0, 0, W, H); }
  if (t < .15) { g.fillStyle = `rgba(0,0,0,${1 - t / .15})`; g.fillRect(0, 0, W, H); }
};
function scoreboard(t) {
  const a = eo(seg(t, T.r1 - .3, T.r1 + .2)); if (a <= 0) return;
  let sp = 0, sk = 0, lp = -9, lk = -9; for (const [ts, w] of SCORE) if (t >= ts) { if (w === 'p') { sp++; lp = ts; } else { sk++; lk = ts; } }
  const y = SCORE_TOP + (1 - a) * -220, h = 104, x0 = 60, x1 = 1020, mid = (x0 + x1) / 2;
  g.save(); g.globalAlpha = a;
  const pill = (x, w, col) => { g.beginPath(); g.roundRect(x * s, y * s, w * s, h * s, 30 * s); g.fillStyle = col; g.fill(); g.lineWidth = 7 * s; g.strokeStyle = LINE; g.stroke(); };
  pill(x0, mid - x0 - 14, '#2e7cf6'); pill(mid + 14, x1 - mid - 14, '#e8463f');
  txt('POTTWAL', x0 + 26, y + h / 2, 52, '#fff', { align: 'left' }); txt('KALMAR', x1 - 26, y + h / 2, 52, '#fff', { align: 'right' });
  const pop = ts => 1 + .7 * Math.exp(-(t - ts) * 6) * (t >= ts ? 1 : 0);
  txt(String(sp), mid - 66, y + h / 2, 84, '#ffd23f', { sc: pop(lp) }); txt(String(sk), mid + 66, y + h / 2, 84, '#ffd23f', { sc: pop(lk) });
  g.beginPath(); g.arc(mid * s, (y + h / 2) * s, 40 * s, 0, TAU); g.fillStyle = '#f2f4f7'; g.fill(); g.lineWidth = 6 * s; g.strokeStyle = LINE; g.stroke(); txt('VS', mid, y + h / 2 + 2, 40, '#3a4250', { lw: .08 });
  for (const [ts, w] of SCORE) if (t >= ts && t < ts + 1.3) { const k = t - ts; g.globalAlpha = a * (1 - seg(k, .9, 1.3)); txt(w === 'p' ? '+1 POTTWAL' : '+1 KALMAR', CX, 820 - k * 50, 96, '#ffd23f', { sc: back(clamp(k / .3), 2.2) }); }
  g.restore();
}
function captions(t) {                 // spoken words, 1–3 at a time; the word being said is yellow
  const c = CAP.caps.find(c => t >= c.t0 - .05 && t <= c.t1 + .15); if (!c) return;
  const k = back(clamp((t - c.t0 + .05) / .15), 1.8); g.save(); g.font = `400 ${68 * s}px "Lilita One"`;
  const ws = c.w.map(([w]) => w.toUpperCase()), sp = 22 * s, widths = ws.map(w => g.measureText(w).width), tot = widths.reduce((a, b) => a + b, 0) + sp * (ws.length - 1);
  const sc = Math.min(1, 940 * s / tot); let x = CX * s - tot * sc / 2; g.restore();
  ws.forEach((w, i) => { const on = t >= c.w[i][1] - .02; txt(w, x / s + widths[i] * sc / 2 / s, 1360, 68 * sc, on ? '#ffd23f' : '#ffffff', { sc: k, lw: .24 }); x += (widths[i] + sp) * sc; });
}
window.EV = [...FLASH.map(t => ({ t, type: 'cut' })), ...SCORE.map(([t, w]) => ({ t, type: 'score', w })), { t: GRAB, type: 'grab' }, { t: RAM, type: 'ram' }, { t: SLAP, type: 'slap' }, { t: SLAP + .1, type: 'fly' }, { t: SLAP + 1.35, type: 'twinkle' },
  { t: T.ball, type: 'pop' }, { t: T.scar, type: 'zoom' }, ...Object.entries(CAP.start).map(([id, t]) => ({ t, type: 'voice', id }))];
window.READY = true;
