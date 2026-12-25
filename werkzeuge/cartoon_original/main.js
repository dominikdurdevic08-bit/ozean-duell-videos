// OZEAN-DUELL Cartoon — one engine for every episode (?ep=<folder in ep/>): German narration, word-by-word captions,
// 3 rounds (size / weigh / jaw / race / punch / brain / extinct), a 3-hit fight and the winner. Style = ozean-pottwal.
// Safe zones (CLAUDE.md): scoreboard top at y 150, text between y≈232 and y≈1440, everything centred on x = 540.
import { clamp, seg, ss, eo, ei, eio, back, mulberry } from '/core/lib.js';

const EP = new URLSearchParams(location.search).get('ep') || 'megalodon-blauwal';
const [CFG, CAP] = await Promise.all([`ep/${EP}/ep.json`, `ep/${EP}/captions.json`].map(async u => (await fetch(u)).json()));
const W = innerWidth || 1080, H = innerHeight || 1920, DUR = CAP.dur, TAU = Math.PI * 2;
const cv = document.getElementById('ov'); cv.width = W; cv.height = H; const g = cv.getContext('2d');
const s = W / 1080, CX = 540, SCORE_TOP = 150, LINE = '#0a1424';
const lerp = (a, b, k) => a + (b - a) * k;

// ———————————————— shape helpers (units: ≈2 long, facing +x, y down) ————————————————
const smooth = pts => { const p = new Path2D(), n = pts.length, m = i => [(pts[i % n][0] + pts[(i + 1) % n][0]) / 2, (pts[i % n][1] + pts[(i + 1) % n][1]) / 2];
  const a = m(n - 1); p.moveTo(...a); for (let i = 0; i < n; i++) p.quadraticCurveTo(pts[i][0], pts[i][1], ...m(i)); p.closePath(); return p; };
const ell = (x, y, rx, ry, r = 0) => { const p = new Path2D(); p.ellipse(x, y, rx, ry, r, 0, TAU); return p; };
const bend = (x, ph, amp) => x < -.45 ? Math.sin(ph) * amp * (-.45 - x) / .6 : 0;
const swing = (pts, ph, amp = .1) => pts.map(([x, y]) => [x, y + bend(x, ph, amp)]);
function tube(pts, w0, w1 = w0) {           // a limb: centre line → closed outline
  const L = [], R = [], n = pts.length;
  pts.forEach((p, i) => { const a = pts[Math.max(0, i - 1)], b = pts[Math.min(n - 1, i + 1)], dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy) || 1, w = lerp(w0, w1, i / (n - 1));
    L.push([p[0] - dy / d * w, p[1] + dx / d * w]); R.push([p[0] + dy / d * w, p[1] - dx / d * w]); });
  return smooth([...L, ...R.reverse()]);
}
const stroke = (...pts) => { const p = new Path2D(); p.moveTo(...pts[0]); for (let i = 1; i < pts.length; i += 2) p.quadraticCurveTo(...pts[i], ...(pts[i + 1] || pts[i])); return p; };

// ———————————————— animals ————————————————
function shark(a, P, o = {}) {
  const th = o.thick || 1, Y = ([x, y]) => [x, y * th];
  let pts = [[1, 0], [.95, -.08], [.75, -.18], [.4, -.24], [0, -.22], [-.4, -.14], [-.7, -.05], [-.8, -.04], [-.95, -.3], [-1.08, -.5], [-1, -.2], [-.95, 0], [-1.02, .18], [-.98, .24], [-.85, .06], [-.7, .06], [-.4, .14], [0, .2], [.4, .19], [.7, .13], [.9, .07]];
  if (o.blunt) pts.splice(0, 2, [.96, .03], [.97, -.05], [.9, -.13]);
  const body = smooth(swing(pts.map(Y), a.ph, a.amp ?? .1));
  const L = [{ p: smooth([[-.15, -.2], [0, -.45], [.04, -.64], [.12, -.36], [.27, -.22]].map(Y)), c: P.fin, out: 1 },
    { p: smooth(swing([[-.62, .07], [-.72, .2], [-.66, .2], [-.55, .1]], a.ph, a.amp ?? .1).map(Y)), c: P.fin, out: 1 },
    { p: body, c: P.body, out: 1 },
    { p: smooth(swing([[.96, .04], [.6, .13], [0, .19], [-.5, .1], [-.3, .05], [.2, .06], [.7, 0]], a.ph, a.amp ?? .1).map(Y)), c: P.belly, clip: body },
    { p: smooth([[.36, .16], [.08, .52], [.0, .52], [.18, .18]].map(Y)), c: P.fin, out: 1 }];
  if (o.stripes) for (const sx of [.25, .1, -.05, -.2, -.35, -.5, -.63]) L.splice(4, 0, { p: smooth(swing([[sx, -.3], [sx + .05, -.3], [sx + .02, -.02], [sx - .03, -.02]], a.ph, a.amp ?? .1).map(Y)), c: P.stripe, clip: body });
  const st = []; for (const gx of [.36, .41, .46, .51]) st.push(stroke(Y([gx, -.09]), Y([gx + .03, 0]), Y([gx, .08])));
  if (o.scars) for (const [x, y] of [[.1, -.12], [-.2, -.08], [.25, -.02]]) st.push(stroke(Y([x, y]), Y([x + .05, y + .02]), Y([x + .1, y + .01])));
  const tl = .065 * (o.teeth || 1);
  return { L, st, eyes: [[.72, -.075 * th, .07]], jaw: { h: Y([.52, .13]), up: [[.52, .13], [.75, .1], [.95, .05]].map(Y), lt: [[.52, .14], [.75, .12], [.92, .08]].map(Y), lb: [[.9, .12], [.72, .19], [.53, .19]].map(Y), nu: 7, nl: 6, tl, col: P.belly, max: .6, open: a.open || 0 } };
}
const megalodon = a => shark(a, { body: '#566a82', belly: '#e9eef3', fin: '#4a5c73' }, { thick: 1.2, teeth: 1.5, scars: 1 });
const weisshai = a => shark(a, { body: '#8296ab', belly: '#f4f6f8', fin: '#71859a' }, { thick: .95 });
const tigerhai = a => shark(a, { body: '#7f8a78', belly: '#efece0', fin: '#6d7766', stripe: '#3f4a3c' }, { thick: 1.05, blunt: 1, stripes: 1 });
const bullenhai = a => shark(a, { body: '#8a9296', belly: '#f1efe6', fin: '#788086' }, { thick: 1.12, blunt: 1 });

function blauwal(a) {
  const Yb = p => p.map(([x, y]) => [x, y * 1.35]);
  const C = { body: '#4d7fb8', light: '#86aad6', belly: '#b9d1ea', fin: '#41709f' };
  const body = smooth(swing(Yb([[1.04, .02], [1, -.06], [.86, -.12], [.5, -.16], [0, -.17], [-.4, -.13], [-.7, -.06], [-.85, -.04], [-.98, -.2], [-1.13, -.28], [-1.05, -.08], [-1.0, 0], [-1.05, .08], [-1.13, .27], [-.98, .18], [-.85, .05], [-.6, .09], [-.2, .15], [.2, .17], [.6, .15], [.88, .1], [1.0, .07]]), a.ph, a.amp ?? .1));
  const L = [{ p: smooth(swing([[-.62, -.1], [-.56, -.22], [-.47, -.12]], a.ph, a.amp ?? .1)), c: C.fin, out: 1 }, { p: body, c: C.body, out: 1 },
    { p: smooth(Yb([[1.02, .05], [.6, .13], [.05, .16], [.1, .09], [.6, .07]])), c: C.belly, clip: body }];
  for (const [x, y, r] of [[.3, -.08, .04], [0, -.1, .035], [-.25, -.05, .03], [.55, -.07, .03], [-.5, -.04, .025], [.15, .0, .03]]) L.push({ p: ell(x, y, r * 1.4, r), c: C.light, clip: body });
  L.push({ p: smooth([[.5, .11], [.3, .34], [.23, .33], [.38, .13]]), c: C.fin, out: 1 });
  const st = []; for (let k = 0; k < 5; k++) st.push(stroke([.95 - k * .02, .07 + k * .017], [.6, .1 + k * .016], [.12, .135 + k * .005]));
  st.push(stroke([1.0, .045], [.86, .055], [.72, .04]));
  return { L, st, eyes: [[.72, .0, .045]] };
}
function buckelwal(a) {                      // humpback: stocky, dark, very long white flippers, knobs on the head
  const Yb = p => p.map(([x, y]) => [x, y * 1.6]);
  const C = { body: '#3f4c62', belly: '#e4e9ef', fin: '#eef2f6', knob: '#5d6b82' };
  const body = smooth(swing(Yb([[1.03, .03], [1, -.06], [.86, -.13], [.5, -.17], [0, -.17], [-.35, -.13], [-.68, -.06], [-.84, -.04], [-.98, -.2], [-1.13, -.28], [-1.05, -.08], [-1.0, 0], [-1.05, .08], [-1.13, .27], [-.98, .18], [-.84, .05], [-.6, .09], [-.2, .15], [.2, .17], [.6, .15], [.88, .1], [1.0, .07]]), a.ph, a.amp ?? .1));
  const fl = a.ph ? Math.sin(a.ph * .7) * .04 : 0;
  const L = [{ p: smooth(swing([[-.5, -.2], [-.44, -.29], [-.36, -.21]], a.ph, a.amp ?? .1)), c: C.body, out: 1 }, { p: body, c: C.body, out: 1 },
    { p: smooth(Yb([[1.02, .05], [.6, .13], [.0, .16], [.1, .09], [.6, .07]])), c: C.belly, clip: body }];
  for (const [x, y] of [[.95, -.05], [.88, -.11], [.8, -.15], [.72, -.18], [.9, .0], [.83, -.06]]) L.push({ p: ell(x, y, .022, .022), c: C.knob, clip: body });
  L.push({ p: tube([[.45, .16], [.32, .38 + fl], [.15, .58 + fl], [-.02, .72 + fl]], .07, .025), c: C.fin, out: 1 });
  const st = []; for (let k = 0; k < 5; k++) st.push(stroke([.95 - k * .02, .1 + k * .02], [.6, .14 + k * .02], [.1, .19 + k * .008]));
  for (const k of [.25, .5, .75]) { const x = lerp(.4, 0, k), y = lerp(.2, .66, k); st.push(stroke([x - .03, y - .02], [x, y], [x + .03, y + .02])); }
  st.push(stroke([1.0, .05], [.86, .065], [.7, .05]));
  return { L, st, eyes: [[.66, .02, .05]] };
}
function orca(a) {
  const C = { body: '#1d2330', white: '#f4f6f8', grey: '#8590a0' };
  const body = smooth(swing([[1.0, .04], [.96, -.04], [.85, -.12], [.6, -.24], [.2, -.28], [-.3, -.2], [-.7, -.07], [-.82, -.05], [-.95, -.2], [-1.1, -.27], [-1.03, -.09], [-.98, 0], [-1.03, .09], [-1.1, .25], [-.95, .17], [-.82, .05], [-.55, .12], [-.1, .22], [.35, .22], [.7, .15], [.9, .1]], a.ph, a.amp ?? .1));
  const L = [{ p: smooth([[-.12, -.24], [-.06, -.6], [-.02, -.8], [.07, -.5], [.2, -.26]]), c: C.body, out: 1 }, { p: body, c: C.body, out: 1 },
    { p: smooth(swing([[.98, .07], [.6, .18], [.1, .23], [-.35, .15], [-.55, .07], [-.2, .09], [.3, .11], [.7, .07]], a.ph, a.amp ?? .1)), c: C.white, clip: body },
    { p: ell(.5, -.1, .14, .055, -.12), c: C.white, clip: body }, { p: ell(-.22, -.21, .2, .06, .05), c: C.grey, clip: body },
    { p: smooth([[.4, .16], [.22, .46], [.12, .45], [.22, .18]]), c: C.body, out: 1 }];
  return { L, st: [], eyes: [[.68, -.035, .055]], jaw: { h: [.64, .09], up: [[.64, .09], [.85, .08], [.99, .055]], lt: [[.64, .095], [.85, .095], [.96, .08]], lb: [[.93, .11], [.8, .14], [.64, .13]], nu: 6, nl: 5, tl: .05, col: C.white, max: .55, open: a.open || 0 } };
}
function krokodil(a) {
  const C = { body: '#5e8a3a', dark: '#3f6324', belly: '#cfcb8e', jaw: '#b7bb7a' }, amp = a.amp ?? .1;
  const top = [[1.2, .02], [1.17, -.03], [1.0, -.05], [.75, -.06], [.55, -.08], [.47, -.16], [.36, -.17], [.25, -.13], [.0, -.17], [-.3, -.18], [-.6, -.13], [-.9, -.08], [-1.2, -.03], [-1.35, 0]];
  const bot = [[-1.2, .03], [-.9, .06], [-.6, .1], [-.3, .15], [0, .15], [.25, .12], [.4, .06], [.7, .035], [1.0, .035], [1.17, .03]];
  const body = smooth(swing([...top, ...bot], a.ph, amp)), L = [];
  const topY = x => { for (let i = 0; i < top.length - 1; i++) { const [x0, y0] = top[i], [x1, y1] = top[i + 1]; if (x <= x0 && x >= x1) return lerp(y0, y1, (x0 - x) / (x0 - x1)); } return 0; };
  const leg = (x, far) => { const k = Math.sin((a.ph || 0) * .8 + x * 3 + (far ? 1.5 : 0)) * .06; return { p: tube([[x, .08], [x + .06 + k, .22], [x + .14 + k * 1.5, .27]], .045, .035), c: far ? C.dark : C.body, out: 1 }; };
  L.push(leg(-.42, 1), leg(.18, 1));
  for (let x = -1.15; x < .3; x += .1) { const y = topY(x) + bend(x, a.ph, amp); L.push({ p: smooth([[x - .035, y + .02], [x, y - .055], [x + .035, y + .02]]), c: C.dark, out: 1 }); }
  L.push({ p: body, c: C.body, out: 1 }, { p: smooth(swing([[.4, .06], [0, .15], [-.6, .1], [-1.2, .03], [-.6, .06], [0, .08], [.3, .035]], a.ph, amp)), c: C.belly, clip: body },
    { p: ell(1.13, -.035, .04, .025), c: C.body, out: 1 }, leg(-.32, 0), leg(.28, 0));
  const st = []; for (let x = -.9; x < .2; x += .16) st.push(stroke([x, -.12], [x + .02, -.03], [x, .06]));
  return { L, st, eyes: [[.41, -.15, .06]], jaw: { h: [.4, .035], up: [[.4, .035], [.8, .035], [1.18, .03]], lt: [[.4, .04], [.8, .04], [1.16, .04]], lb: [[1.14, .075], [.8, .085], [.45, .095]], nu: 10, nl: 9, tl: .045, col: C.jaw, max: .5, closed: 1, open: a.open || 0 } };
}
function krebs(a, t) {
  const C = { body: '#2fae7a', head: '#46c79a', belly: '#a7ecc0', leg: '#f2643a', tail: '#2fb7d6', spot: '#f6d04d' }, L = [], amp = a.amp ?? .06;
  for (let k = 0; k < 4; k++) { const x = -.75 + k * .17, w = Math.sin(t * 14 + k) * .04; L.push({ p: tube([[x, .1], [x + w, .2]], .025, .018), c: C.leg, out: 1 }); }
  for (let k = 0; k < 3; k++) { const x = .12 + k * .11; L.push({ p: tube([[x, .1], [x + .04, .22], [x + .02, .3]], .018), c: C.leg, out: 1 }); }
  L.push({ p: smooth(swing([[-.95, -.03], [-1.25, -.22], [-1.36, 0], [-1.25, .22], [-.95, .03]], a.ph, amp)), c: C.tail, out: 1 });
  const body = smooth(swing([[.85, -.02], [.78, -.14], [.55, -.19], [.3, -.2], [0, -.19], [-.35, -.17], [-.7, -.13], [-.95, -.07], [-1.02, 0], [-.95, .07], [-.7, .11], [-.35, .13], [0, .14], [.3, .13], [.55, .11], [.78, .07]], a.ph, amp));
  L.push({ p: body, c: C.body, out: 1 }, { p: smooth([[.85, -.02], [.78, -.14], [.55, -.19], [.42, -.19], [.42, .12], [.55, .11], [.78, .07]]), c: C.head, clip: body },
    { p: smooth(swing([[.8, .05], [.3, .12], [-.4, .12], [-.95, .06], [-.4, .07], [.3, .07]], a.ph, amp)), c: C.belly, clip: body });
  for (const [x, y] of [[-.6, -.1], [-.3, -.12], [0, -.13], [.25, -.13]]) L.push({ p: ell(x, y + bend(x, a.ph, amp), .035, .025), c: C.spot, clip: body });
  // stalked eyes + antennae
  L.push({ p: tube([[.7, -.14], [.75, -.26], [.8, -.36]], .025), c: C.head, out: 1 }, { p: tube([[.6, -.15], [.63, -.27], [.66, -.38]], .022), c: C.head, out: 1 });
  L.push({ p: ell(.95, -.1, .09, .035, -.3), c: C.leg, out: 1 });
  // raptorial club: p 0 folded, 1 fully out (negative = wind-up)
  const p = a.punch || 0, E = [.74 + .33 * p, .28 - .16 * p], Cl = [.6 + .98 * p, .3 - .2 * p];
  L.push({ p: tube([[.6, .1], [(.6 + E[0]) / 2, (.1 + E[1]) / 2 + .02], E], .04, .045), c: C.leg, out: 1 }, { p: tube([E, [(E[0] + Cl[0]) / 2, (E[1] + Cl[1]) / 2 + .02], Cl], .045, .03), c: C.leg, out: 1 },
    { p: ell(E[0], E[1], .085, .07), c: '#ff4f2e', out: 1 });
  const st = [stroke([.86, -.06], [1.1, -.3], [1.35, -.36]), stroke([.86, -.04], [1.15, -.12], [1.32, -.1])];
  for (let k = 0; k < 6; k++) { const x = -.85 + k * .17; st.push(stroke([x, -.17 + bend(x, a.ph, amp)], [x - .03, -.02 + bend(x, a.ph, amp)], [x, .12 + bend(x, a.ph, amp)])); }
  return { L, st, eyes: [[.81, -.4, .085], [.67, -.42, .075]] };
}
function krake(a, t) {
  const P = { body: '#ef6a4f', dark: '#c9452f' }, L = [], curl = a.curl || 0, reach = a.reach || 0, lift = a.lift || 0;
  for (let k = 0; k < 8; k++) {
    const bx = -.32 + k * .09, side = (k - 3.5) / 3.5, left = [], right = [];
    for (let i = 0; i <= 14; i++) {
      const u = i / 14, w = .085 * (1 - u * .85);
      const x = bx + side * .55 * u + reach * u * u * (1.1 + k * .06) + Math.sin(t * 5 + k * 1.3 + u * 4) * .08 * u;
      const y = .18 + u * (.85 - reach * .45) - curl * Math.sin(u * Math.PI) * .25 * (k % 2 ? 1 : -1) - u * u * .2 * Math.abs(side) - lift * u * u * 1.1;
      left.push([x - w, y]); right.push([x + w, y]);
    }
    L.push({ p: smooth([...left, ...right.reverse()]), c: k % 2 ? P.body : P.dark, out: 1 });
  }
  const head = ell(0, -.25, .5 * (1 + (a.squash || 0) * .1), .58 * (1 - (a.squash || 0) * .1), -.15);
  L.push({ p: head, c: P.body, out: 1 });
  for (const [x, y, r] of [[-.2, -.55, .06], [.05, -.65, .045], [-.3, -.3, .05], [.15, -.45, .035]]) L.push({ p: ell(x, y, r, r * .8), c: P.dark, clip: head });
  return { L, st: [stroke([.18, .14], [.26, .2], [.34, .14])], eyes: [[.12, -.12, .1], [.36, -.1, .1]], off: -.1 };
}
function pottwal(a) {
  const C = { body: '#4f6383', light: '#6f86a8', fin: '#455876' };
  const body = smooth(swing([[1.0, -.06], [.98, -.26], [.86, -.37], [.5, -.39], [.1, -.37], [-.18, -.31], [-.3, -.35], [-.42, -.25], [-.62, -.14], [-.8, -.06], [-.95, -.24], [-1.13, -.33], [-1.05, -.11], [-.98, 0], [-1.05, .11], [-1.13, .3], [-.95, .2], [-.8, .06], [-.55, .13], [-.2, .25], [.2, .31], [.5, .29], [.8, .22], [.98, .13]], a.ph, a.amp ?? .1));
  const L = [{ p: smooth([[.42, .22], [.3, .45], [.18, .47], [.24, .25]]), c: C.fin, out: 1 }, { p: body, c: C.body, out: 1 }, { p: ell(.55, -.24, .38, .09, -.05), c: C.light, clip: body }];
  const st = []; for (let i = 0; i < 6; i++) { const x = -.55 + i * .09; st.push(stroke([x, -.2], [x + .04, -.05], [x, .1])); }
  return { L, st, eyes: [[.44, .1, .07]], pjaw: a.open || 0 };
}
const hammerhai = (a, t) => {               // great hammerhead: brownish grey, tall sickle dorsal, the "hammer" head shown 3/4 with an eye on each tip
  const S = shark(a, { body: '#8c8a7e', belly: '#f1efe6', fin: '#77756a' }, { thick: .9 });
  S.L[0] = { p: smooth([[-.17, -.18], [-.06, -.5], [.0, -.8], [.1, -.45], [.25, -.19]]), c: '#77756a', out: 1 };
  S.L.push({ p: smooth([[.84, -.38], [.93, -.42], [1.0, -.33], [.99, .05], [.94, .11], [.87, .07], [.86, -.12]]), c: '#8c8a7e', out: 1 });
  S.eyes = [[.93, -.32, .055], [.95, .02, .042]];
  return S;
};
function anglerfisch(a, t = 0) {            // deep-sea anglerfish: round dark body, underbite full of needle teeth, glowing lure on a rod
  const C = { body: '#4a3a52', dark: '#2f2536', fin: '#62506e', lure: '#fff27a' }, amp = a.amp ?? .06, gl = .75 + .25 * Math.sin(t * 6) + (a.glow || 0);
  const tip = [1.22 + Math.sin(t * 2) * .03, -.58 + Math.cos(t * 2) * .02];
  const body = smooth(swing([[.98, .06], [.92, -.24], [.66, -.48], [.25, -.56], [-.15, -.46], [-.5, -.22], [-.64, -.04], [-.5, .2], [-.1, .42], [.35, .46], [.78, .32]], a.ph, amp));
  const L = [{ p: ell(...tip, .3 * gl, .3 * gl), c: 'rgba(255,240,120,.25)' }, { p: ell(...tip, .17 * gl, .17 * gl), c: 'rgba(255,245,160,.35)' },
    { p: smooth(swing([[-.58, -.06], [-.95, -.34], [-1.03, 0], [-.95, .34], [-.58, .08]], a.ph, amp)), c: C.fin, out: 1 },
    { p: smooth([[.0, -.5], [-.22, -.66], [-.38, -.36]]), c: C.fin, out: 1 },
    { p: tube([[.55, -.5], [.68, -.92], [1.0, -.92], tip], .022, .016), c: C.dark, out: 1 },
    { p: body, c: C.body, out: 1 }];
  for (const [x, y, r] of [[.1, -.3, .05], [-.2, -.2, .04], [.35, -.38, .035], [-.05, .1, .045], [.25, .25, .03]]) L.push({ p: ell(x, y, r, r * .8), c: C.dark, clip: body });
  L.push({ p: smooth([[.05, .12], [-.2, .28], [-.12, .05]]), c: C.fin, out: 1 }, { p: ell(...tip, .075, .075), c: C.lure, out: 1 });
  return { L, st: [], eyes: [[.6, -.22, .06]], jaw: { h: [.33, .14], up: [[.33, .12], [.68, .08], [.97, .03]], lt: [[.33, .14], [.7, .12], [1.04, .05]], lb: [[1.02, .2], [.72, .38], [.33, .33]], nu: 7, nl: 7, tl: .1, col: C.dark, max: .7, open: a.open || 0, closed: 1 } };
}
function fangzahnfisch(a) {                 // fangtooth: small, dark, big bony head, enormous fangs that never fit in the mouth
  const C = { body: '#3d4257', head: '#565c78', fin: '#2c3042' }, amp = a.amp ?? .08;
  const body = smooth(swing([[.96, .02], [.88, -.3], [.6, -.46], [.2, -.42], [-.3, -.25], [-.68, -.1], [-.74, 0], [-.68, .1], [-.3, .22], [.2, .36], [.6, .36], [.9, .2]], a.ph, amp));
  const L = [{ p: smooth(swing([[-.66, -.06], [-1.0, -.36], [-.92, 0], [-1.0, .36], [-.66, .06]], a.ph, amp)), c: C.fin, out: 1 },
    { p: smooth([[-.08, -.38], [-.3, -.56], [-.46, -.26]]), c: C.fin, out: 1 }, { p: body, c: C.body, out: 1 },
    { p: ell(.58, -.04, .42, .44), c: C.head, clip: body }, { p: smooth([[.2, .3], [.0, .5], [-.05, .3]]), c: C.fin, out: 1 }];
  const st = [stroke([.2, -.4], [.12, -.05], [.2, .34])]; for (let k = 0; k < 4; k++) { const x = -.05 - k * .14; st.push(stroke([x, -.3 + k * .05], [x - .06, 0], [x, .25 - k * .03])); }
  return { L, st, eyes: [[.7, -.2, .07]], jaw: { h: [.45, .12], up: [[.45, .1], [.75, .06], [.97, .0]], lt: [[.45, .12], [.75, .1], [.95, .06]], lb: [[.93, .2], [.7, .32], [.45, .28]], nu: 4, nl: 3, tl: .2, col: C.head, max: .6, open: a.open || 0, closed: 1 } };
}
function riesenkalmar(a, t) {                // giant squid, taken over from pottwal_original (reach stretches the tentacles)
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
const MAKE = { riesenkalmar, tigerhai, hammerhai, anglerfisch, fangzahnfisch, megalodon, weisshai, bullenhai, blauwal, buckelwal, orca, krokodil, krebs, krake, pottwal };
const BS = { riesenkalmar: 200, tigerhai: 210, hammerhai: 210, anglerfisch: 190, fangzahnfisch: 180, megalodon: 230, weisshai: 205, bullenhai: 205, blauwal: 255, buckelwal: 245, orca: 215, krokodil: 215, krebs: 200, krake: 175, pottwal: 225 };   // default size per kind
const TOP = { riesenkalmar: -.5, hammerhai: -.85, anglerfisch: -1.05, fangzahnfisch: -.62, krokodil: -.35, krake: -1.0, krebs: -.6, orca: -.85, megalodon: -.75, weisshai: -.65, bullenhai: -.7 };                                       // crown height
const HEAD = { riesenkalmar: [.21, -.03], hammerhai: [.88, -.12], anglerfisch: [.7, .1], fangzahnfisch: [.72, .1], krake: [.25, -.25], krebs: [.8, .1], krokodil: [.85, .02], pottwal: [.75, .05], orca: [.8, .05], blauwal: [.85, .05], buckelwal: [.85, .05] };   // where the face is (for close-ups)

function pottwalJaw(open, lw) {
  const hx = .34, hy = .24, an = open * .55, c = Math.cos(an), sn = Math.sin(an);
  const J = ([x, y]) => [hx + (x - hx) * c - (y - hy) * sn, hy + (x - hx) * sn + (y - hy) * c];
  if (open > .05) { const tip = J([.93, .17]); g.fillStyle = '#5a1020'; g.beginPath(); g.moveTo(hx, hy); g.lineTo(.97, .14); g.lineTo(tip[0], tip[1]); g.closePath(); g.fill(); }
  const jaw = smooth([[.33, .2], [.6, .18], [.9, .16], [.95, .19], [.9, .23], [.6, .27], [.33, .29]].map(J));
  if (open > .05) { g.fillStyle = '#fbfbf2'; g.strokeStyle = LINE; g.lineWidth = lw * .45;
    for (let k = 0; k < 8; k++) { const x = .42 + k * .065, b1 = J([x, .185 - (x - .33) * .05]), b2 = J([x + .035, .183 - (x - .33) * .05]), tp = J([x + .017, .11 - (x - .33) * .05]);
      g.beginPath(); g.moveTo(...b1); g.lineTo(...tp); g.lineTo(...b2); g.closePath(); g.fill(); g.stroke(); } }
  g.fillStyle = '#dfe5ee'; g.fill(jaw); g.strokeStyle = LINE; g.lineWidth = lw; g.stroke(jaw);
}
function along(pts, u) {
  const d = [0]; for (let i = 1; i < pts.length; i++) d.push(d[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  const L = d[d.length - 1] * u; let i = 1; while (i < pts.length - 1 && d[i] < L) i++;
  const k = (L - d[i - 1]) / (d[i] - d[i - 1] || 1); return [lerp(pts[i - 1][0], pts[i][0], k), lerp(pts[i - 1][1], pts[i][1], k)];
}
function drawJaw(J, lw) {                 // hinged lower jaw; teeth on both jaws when it opens (crocodiles always show some)
  const [hx, hy] = J.h, an = J.open * J.max, c = Math.cos(an), sn = Math.sin(an);
  const R = ([x, y]) => [hx + (x - hx) * c - (y - hy) * sn, hy + (x - hx) * sn + (y - hy) * c];
  const lt = J.lt.map(R), lb = J.lb.map(R), tooth = (b, dir, len, w) => { g.beginPath(); g.moveTo(b[0] - w, b[1]); g.lineTo(b[0] + dir[0] * len, b[1] + dir[1] * len); g.lineTo(b[0] + w, b[1]); g.closePath(); g.fill(); g.stroke(); };
  g.strokeStyle = LINE; g.lineWidth = lw * .4; g.fillStyle = '#fbfbf2';
  if (J.open > .04) {
    g.fillStyle = '#5a1020'; g.beginPath(); g.moveTo(...J.up[0]); for (const p of J.up) g.lineTo(...p); for (const p of [...lt].reverse()) g.lineTo(...p); g.closePath(); g.fill();
    g.fillStyle = '#c95a6a'; g.beginPath(); for (const p of lt) g.lineTo(p[0], p[1] - .012); g.lineTo(...lt[lt.length - 1]); g.lineTo(...lt[0]); g.fill();
    g.fillStyle = '#fbfbf2'; for (let k = 0; k < J.nu; k++) tooth(along(J.up, .12 + .84 * (k + .5) / J.nu), [0, 1], J.tl * Math.min(1, J.open * 3), J.tl * .38);
  } else if (J.closed) for (let k = 0; k < J.nu; k += 2) tooth(along(J.up, .25 + .7 * (k + .5) / J.nu), [0, 1], J.tl * .8, J.tl * .3);
  const jaw = smooth([...lt, ...lb]); g.fillStyle = J.col; g.fill(jaw); g.strokeStyle = LINE; g.lineWidth = lw; g.stroke(jaw);
  if (J.open > .04) { g.fillStyle = '#fbfbf2'; g.lineWidth = lw * .4; for (let k = 0; k < J.nl; k++) tooth(along(lt, .14 + .8 * (k + .5) / J.nl), [sn, -c], J.tl * .9 * Math.min(1, J.open * 3), J.tl * .35); }
  else if (J.closed) { g.fillStyle = '#fbfbf2'; g.lineWidth = lw * .4; for (let k = 1; k < J.nl; k += 2) tooth(along(lt, .2 + .75 * (k + .5) / J.nl), [0, -1], J.tl * .8, J.tl * .3); }
}
function draw(kind, x, y, sc, dir, a, t) {
  const A = MAKE[kind](a, t);
  g.save(); g.translate(x, y); g.rotate(a.rot || 0); g.scale(sc * dir * (a.sx || 1), sc * (a.sy || 1)); if (A.off) g.translate(0, A.off);
  if (a.grey) { g.filter = 'grayscale(1) brightness(1.7) contrast(.55)'; g.globalAlpha = .6; }
  g.lineJoin = g.lineCap = 'round'; const lw = Math.min(9 / sc, .06);
  for (const l of A.L) { if (l.clip) { g.save(); g.clip(l.clip); g.fillStyle = l.c; g.fill(l.p); g.restore(); } else { g.fillStyle = l.c; g.fill(l.p); } if (l.out) { g.strokeStyle = LINE; g.lineWidth = lw; g.stroke(l.p); } }
  g.strokeStyle = 'rgba(10,20,36,.55)'; g.lineWidth = lw * .55; for (const p of A.st) g.stroke(p);
  if (A.pjaw !== undefined) pottwalJaw(A.pjaw, lw); else if (A.jaw) drawJaw(A.jaw, lw);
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
  g.save(); g.translate(x * s, y * s); if (o.rot) g.rotate(o.rot);
  g.font = `${o.w || '400'} ${size * s}px ${o.fam || '"Lilita One"'}`; let sc = o.sc ?? 1;
  if (o.maxw) { const w = g.measureText(t).width; if (w > o.maxw * s) sc *= o.maxw * s / w; }
  g.scale(Math.max(.001, sc), Math.max(.001, sc));
  g.textAlign = o.align || 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round'; g.globalAlpha *= o.alpha ?? 1;
  if (o.stroke !== null) { g.lineWidth = size * s * (o.lw ?? .2); g.strokeStyle = o.stroke || LINE; g.strokeText(t, 0, 0); }
  g.fillStyle = fill; g.fillText(t, 0, 0); g.restore();
}
function burst(x, y, r, n, col, k = .55, rot = 0) { g.save(); g.translate(x * s, y * s); g.rotate(rot); g.beginPath();
  for (let i = 0; i < n * 2; i++) { const a = i / (n * 2) * TAU, rr = (i % 2 ? r * k : r) * s; g.lineTo(Math.cos(a) * rr, Math.sin(a) * rr); } g.closePath(); g.fillStyle = col; g.fill(); g.lineWidth = 8 * s; g.strokeStyle = LINE; g.lineJoin = 'round'; g.stroke(); g.restore(); }
function word(t, a, text, x, y, size = 130, col = '#e8463f') { if (t < a || t > a + .85) return; const k = back(clamp((t - a) / .22), 2.6), al = 1 - seg(t, a + .65, a + .85);
  g.save(); g.globalAlpha = al; burst(x, y, 240 * k, 12, '#ffd23f', .56, (t - a) * .6); txt(text, x, y + 4, size, col, { sc: k, rot: -.08, maxw: 400 }); g.restore(); }
function title(t, text, a, b, y, size, col, o = {}) { if (t < a || t > b) return; txt(text, CX, y, size, col, { sc: back(clamp((t - a) / .3), 2), alpha: 1 - seg(t, b - .2, b), maxw: 940, ...o }); }
function pop(t, a, text, x, y, size, col, o = {}) { if (t < a) return; txt(text, x, y, size, col, { sc: back(clamp((t - a) / .3), 2.2), maxw: 900, ...o }); }
function crown(x, y, sc, t) { g.save(); g.translate(x * s, y * s); g.rotate(Math.sin(t * 5) * .08); g.scale(sc * s, sc * s);
  const p = new Path2D(); p.moveTo(-80, 40); p.lineTo(-90, -40); p.lineTo(-40, 0); p.lineTo(0, -60); p.lineTo(40, 0); p.lineTo(90, -40); p.lineTo(80, 40); p.closePath();
  g.fillStyle = '#ffd23f'; g.fill(p); g.strokeStyle = LINE; g.lineWidth = 9; g.lineJoin = 'round'; g.stroke(p);
  for (const [cx, cy] of [[-90, -40], [0, -60], [90, -40]]) { g.fillStyle = '#ff5a7a'; g.beginPath(); g.arc(cx, cy, 13, 0, TAU); g.fill(); g.stroke(); } g.restore(); }
function confetti(t, a) { if (t < a) return; const R = mulberry(11);
  for (let i = 0; i < 80; i++) { const x = R() * 1000, vy = 300 + R() * 400, y = -60 + (t - a) * vy + R() * -500, c = ['#ffd23f', '#ff5a7a', '#5ad1ff', '#7be495', '#c49bff'][i % 5];
    g.save(); g.translate((x + Math.sin(t * 3 + i) * 30) * s, y * s); g.rotate(t * 4 + i); g.fillStyle = c; g.fillRect(-10 * s, -6 * s, 20 * s, 12 * s); g.restore(); } }
function sparkle(x, y, r, t, k = 1) { g.save(); g.translate(x * s, y * s); g.rotate(t * 2); g.scale(r * s * k, r * s * k); g.beginPath();
  for (let i = 0; i < 8; i++) { const a = i / 8 * TAU, rr = i % 2 ? .35 : 1; g.lineTo(Math.cos(a) * rr, Math.sin(a) * rr); } g.closePath(); g.fillStyle = '#fff6b0'; g.fill(); g.lineWidth = .12; g.strokeStyle = LINE; g.stroke(); g.restore(); }

// ———————————————— ocean background; depth 0 (bright) … 1 (dark) ————————————————
const R0 = mulberry(7), DOTS = Array.from({ length: 46 }, () => [R0(), R0(), R0(), R0()]);
const mixc = (c1, c2, k) => { const a = c1.match(/\w\w/g).map(h => parseInt(h, 16)), b = c2.match(/\w\w/g).map(h => parseInt(h, 16)); return `rgb(${a.map((v, i) => Math.round(v + (b[i] - v) * k)).join(',')})`; };
const RIVER = EP.includes('krokodil');
const DEEP = EP.includes('anglerfisch') || EP.includes('fangzahnfisch');   // deep-sea episodes stay dark      // the crocodile episode plays in a murky river mouth
function background(t, depth, flowX = 0, speed = 0) {
  if (DEEP) depth = .88 + depth * .12;
  const gr = g.createLinearGradient(0, 0, 0, H);
  if (RIVER) { gr.addColorStop(0, mixc('7fd3c0', '1f5a50', depth)); gr.addColorStop(.6, mixc('3a9a7c', '143c36', depth)); gr.addColorStop(1, mixc('2a6a4a', '0b2420', depth)); }
  else { gr.addColorStop(0, mixc('3fcff5', '123a78', depth)); gr.addColorStop(.6, mixc('1a7fd1', '0a1f4a', depth)); gr.addColorStop(1, mixc('0c3f86', '050d24', depth)); }
  g.fillStyle = gr; g.fillRect(0, 0, W, H);
  g.save(); g.globalCompositeOperation = 'lighter'; g.globalAlpha = 1 - depth * .8; for (let i = 0; i < 6; i++) { const x = 60 + i * 190 + Math.sin(t * .5 + i) * 30; const rg = g.createLinearGradient(0, 0, 0, H * .85); rg.addColorStop(0, 'rgba(255,255,255,.13)'); rg.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = rg;
    g.beginPath(); g.moveTo(x * s, 0); g.lineTo((x + 70) * s, 0); g.lineTo((x - 120) * s, H * .85); g.lineTo((x - 250) * s, H * .85); g.fill(); } g.restore();
  // sandy floor with plants, for a sense of place
  g.save(); g.fillStyle = RIVER ? '#6b5a3a' : '#d9c48c'; g.strokeStyle = LINE; g.lineWidth = 7 * s; g.beginPath(); g.moveTo(0, H);
  for (let x = 0; x <= 1080; x += 40) g.lineTo(x * s, (1790 + Math.sin((x + flowX * .5) * .012) * 25) * s); g.lineTo(W, H); g.closePath(); g.globalAlpha = .9 - depth * .5; g.fill(); g.stroke();
  for (let i = 0; i < 7; i++) { const x = ((i * 173 - flowX * .5) % 1260 + 1260) % 1260 - 90, h = 140 + (i * 37) % 90; g.fillStyle = RIVER ? '#3f6a2a' : (i % 2 ? '#3fae6a' : '#2e9a8a');
    g.beginPath(); g.moveTo((x - 14) * s, 1800 * s); g.quadraticCurveTo((x + Math.sin(t * 1.5 + i) * 30) * s, (1800 - h) * s, (x + 14 + Math.sin(t * 1.5 + i) * 20) * s, (1800 - h * 1.1) * s); g.quadraticCurveTo((x + 10) * s, (1800 - h * .5) * s, (x + 16) * s, 1800 * s); g.closePath(); g.fill(); g.stroke(); }
  g.restore();
  g.strokeStyle = 'rgba(255,255,255,.7)'; g.lineWidth = 4 * s;
  for (const [a, b, c] of DOTS) { const y = ((b * 2100 - t * (80 + c * 120)) % 2100 + 2100) % 2100 - 90, x = ((a * 1200 - flowX * (.6 + c * .6)) % 1200 + 1200) % 1200 - 60;
    g.beginPath(); g.arc(x * s, y * s, (7 + c * 14) * s, 0, TAU); g.stroke();
    if (speed) { g.beginPath(); g.moveTo((x + 30) * s, y * s); g.lineTo((x + 30 + speed * 200) * s, y * s); g.stroke(); } }
}

// ———————————————— timeline ————————————————
const T = CAP.T, C = CAP.cue, A = CFG.A, B = CFG.B, WIN = CFG.winner, LOS = WIN === 'A' ? 'B' : 'A';
const KIND = { A: A.kind, B: B.kind }, SIDE_DIR = { A: 1, B: -1 };
const RT = [[T.r1, T.r2], [T.r2, T.r3], [T.r3, T.fight]];
const HIT = CFG.fight.map((h, i) => ({ ...h, t: C['h' + i] }));
const FL = HIT[2].t + (HIT[2].type === 'roll' ? .9 : 0);                     // the loser is flung away here
const SCORE = [...CFG.rounds.map((r, i) => [RT[i][1] - .7, r.point]), [FL + 1.25, WIN]];
const FLASH = [T.r1, T.r2, T.r3, T.fight, T.win];
const CLASH = .62;
const hasJaw = k => !['blauwal', 'buckelwal', 'krebs', 'krake', 'riesenkalmar'].includes(k);
const scr = (cam, x, y) => [(x - cam.x) * cam.z + 540, (y - cam.y) * cam.z + 960];   // world → design screen

function scene(t) {
  const P = { A: { ph: t * 7 }, B: { ph: t * 7 + 1 } };
  let cam = { x: 540, y: 960, z: 1 }, depth = .35, flowX = 0, speed = 0, items = [], pre = [], post = [], ui = [];
  if (t < T.r1) {                                   // intro: they rush in, clash, bounce apart into a face-off
    const k = eo(seg(t, 0, CLASH)), bk = eo(seg(t, CLASH, CLASH + .8));
    P.A.angry = P.B.angry = t > CLASH; P.A.open = t > CLASH - .25 && t < CLASH + .2 && hasJaw(A.kind) ? .8 : 0; P.B.open = P.A.open && hasJaw(B.kind) ? .8 : 0;
    const sa = BS[A.kind], sb = BS[B.kind];
    items = [[A.kind, lerp(-500, 470 - sa * .5, k) - 200 * bk, 980 + Math.sin(t * 2) * 12, sa, 1, P.A], [B.kind, lerp(1580, 610 + sb * .5, k) + 200 * bk, 1150 + Math.cos(t * 2) * 12, sb, -1, P.B]];
    cam = { x: 540, y: 1020, z: lerp(.9, 1.0, eio(seg(t, 0, 3))) + (t > CLASH ? .12 * Math.exp(-(t - CLASH) * 6) : 0) }; depth = .35;
  } else if (t < T.fight) {
    const i = t < T.r2 ? 0 : t < T.r3 ? 1 : 2, r = CFG.rounds[i], [t0, t1] = RT[i], l = t - t0, D = t1 - t0, ct = r.cue.map((_, j) => C[`r${i}_${j}`]);
    const o = ROUND[r.type](t, l, D, r, ct, P);
    ({ cam, depth } = o); items = o.items; pre = o.pre || []; post = o.post || []; ui = o.ui || []; flowX = o.flowX || 0; speed = o.speed || 0;
    ui.unshift(() => title(t, r.title, t0 + .05, t1, 430, 96, '#ffd23f'));
  } else if (t < T.win) ({ cam, depth, items, pre, post, ui } = fight(t, P));
  else ({ cam, depth, items, ui, post } = winner(t, P));
  return { cam, depth, flowX, speed, items, pre: pre || [], post: post || [], ui: ui || [] };
}

const ROUND = {
  size(t, l, D, r, ct, P) {                         // stacked, true to scale, measuring tape + numbers; optional zoom onto the small one
    const mx = Math.max(...r.len), sa = Math.min(260, BS[A.kind] * 1.12) * r.len[0] / mx, sb = Math.min(260, BS[B.kind] * 1.12) * r.len[1] / mx;
    P.A.ph = t * 4; P.B.ph = t * 4 + 1; P.A.amp = P.B.amp = .05;
    const ya = 740, yb = 1150, xa = 540 + Math.sin(t) * 8, xb = 540 + Math.cos(t) * 8;
    const items = [[A.kind, xa, ya, sa, 1, P.A], [B.kind, xb, yb, sb, 1, P.B]];
    const tape = (x, y, sc, a) => { const k = eo(seg(t, a - .1, a + .5)); if (k <= 0) return; g.save(); g.fillStyle = '#ffd23f'; g.strokeStyle = LINE; g.lineWidth = 5;
      const x0 = x - 1.05 * sc, w = 2.15 * sc * k; g.beginPath(); g.roundRect(x0, y, Math.max(1, w), 18, 6); g.fill(); g.stroke();
      g.lineWidth = 3; for (let q = 1; q < 10; q++) { const xx = x0 + 2.15 * sc * q / 10; if (xx > x0 + w) break; g.beginPath(); g.moveTo(xx, y); g.lineTo(xx, y + 9); g.stroke(); } g.restore(); };
    const post = [() => tape(xa, ya + Math.max(.36, A.kind === 'krake' ? .95 : .36) * sa, sa, ct[0]), () => tape(xb, yb + (B.kind === 'krake' ? .95 : .36) * sb, sb, ct[1])];
    let cam = { x: 540, y: 960, z: 1 }; const ui = [];
    if (r.zoom) { const zk = ss(seg(l, D - 1.7, D - 1.0)), who = r.zoom === 'A' ? [xa, ya, sa] : [xb, yb, sb], z = Math.min(4, 240 / who[2]);
      const zc = Math.min(1, zk * 3); cam = { x: lerp(540, who[0], zc), y: lerp(960, who[1] - 60 / z, zc), z: lerp(1, z, zk) };
      ui.push(() => { title(t, r.zoomText, t - l + D - 1.5, t - l + D, 1240, 100, '#ffd23f'); title(t, r.label[r.zoom === 'A' ? 0 : 1], t - l + D - 1.4, t - l + D, 560, 96, CFG[r.zoom].col); }); }
    ui.push(c => { if (l < D - 1.75 || !r.zoom) { const k1 = 1 - (r.zoom ? seg(l, D - 1.9, D - 1.75) : 0); g.save(); g.globalAlpha = k1;
      pop(t, ct[0], r.label[0], 540, ya - .62 * sa - 40 - (A.kind === 'krake' ? .5 * sa : 0), 76, A.col); pop(t, ct[1], r.label[1], 540, yb - .62 * sb - 40 - (B.kind === 'krake' ? .55 * sb : 0), 76, B.col); g.restore(); } });
    return { cam, depth: .45, items, post, ui };
  },
  weigh(t, l, D, r, ct, P) {                        // seesaw: both drop onto a plank; the heavy side goes down
    const mx = Math.max(...r.len), sa = 175 * Math.sqrt(r.len[0] / mx) * (BS[A.kind] / 215), sb = 175 * Math.sqrt(r.len[1] / mx) * (BS[B.kind] / 215);
    const piv = [540, 1250], half = 400, heavy = r.point === 'B' ? 1 : -1, da = Math.min(ct[0], t - l + .9);
    const th = -heavy * .14 * back(seg(t, da, da + .45), 2) + heavy * .36 * back(seg(t, ct[1], ct[1] + .6), 1.6);
    const at = (u, sc, a) => { const c = Math.cos(th), sn = Math.sin(th), bx = u * 255, by = -20 - .3 * sc; const k = ei(seg(t, a - .45, a)); return [piv[0] + bx * c - by * sn, piv[1] + bx * sn + by * c - 900 * (1 - k), k]; };
    const [ax, ay, ka] = at(-1, sa, da), [bx, by, kb] = at(1, sb, ct[1]);
    P.A.rot = th; P.B.rot = th; P.A.ph = t * 3; P.B.ph = t * 3 + 1; P.A.amp = P.B.amp = .04; P.A.angry = P.B.angry = false;
    const items = []; if (t > da - .45) items.push([A.kind, ax, ay, sa, 1, P.A]); if (t > ct[1] - .45) items.push([B.kind, bx, by, sb, -1, P.B]);
    const pre = [() => { g.save(); g.fillStyle = '#9a6a3a'; g.strokeStyle = LINE; g.lineWidth = 8; g.beginPath(); g.moveTo(piv[0], piv[1]); g.lineTo(piv[0] - 90, piv[1] + 170); g.lineTo(piv[0] + 90, piv[1] + 170); g.closePath(); g.fill(); g.stroke();
      g.translate(...piv); g.rotate(th); g.fillStyle = '#c98f4f'; g.beginPath(); g.roundRect(-half, -26, half * 2, 30, 12); g.fill(); g.stroke(); g.restore(); }];
    const ui = [() => { pop(t, ct[0], r.label[0], 300, 610, 82, A.col); pop(t, ct[1], r.label[1], 780, 610, 82, B.col); if (t > ct[1] + .5) pop(t, ct[1] + .5, 'SCHWERER!', 540, 760, 92, '#ffd23f'); }];
    return { cam: { x: 540, y: 1060, z: .95 }, depth: .45, items, pre, ui };
  },
  jaw(t, l, D, r, ct, P) {                          // close-up on the jaw: chomp, chomp, then wide open — props explain the record
    const who = r.who, kind = KIND[who], p = P[who], sc = 250, x = 400, y = 1030;
    const chomps = [.8, 1.35, 1.9].map(c => t - l + c).filter(c => c < ct[0] - .4), big = ct[0] + .55;
    p.open = Math.max(...chomps.map(c => ss(seg(t, c - .32, c - .12)) * (t < c ? 1 : 0)), ss(seg(t, ct[0] - .15, ct[0] + .25)) * (t < big ? 1 : 0), 0);
    p.angry = true; p.ph = t * 3; p.amp = .04;
    const hd = [x + (HEAD[kind] || [.75, .05])[0] * sc, y + (HEAD[kind] || [.75, .05])[1] * sc];
    const zk = eio(seg(l, 0, 1.2)), cam = { x: lerp(540, hd[0] - 40, zk), y: lerp(1000, hd[1] + 20, zk), z: lerp(1, 1.75, zk) + (t > big ? .12 * Math.exp(-(t - big) * 6) : 0) };
    const ui = [() => {
      pop(t, ct[0], r.label, 540, 545, 84, '#ffffff');
      if (r.prop === 'tooth' && t > ct[0]) { const k = back(clamp((t - ct[0]) / .35), 2);
        g.save(); g.translate(380 * s, 1190 * s); g.scale(k * s, k * s); g.lineJoin = 'round'; g.strokeStyle = LINE; g.lineWidth = 9; g.fillStyle = '#ffd7b0';      // hand
        g.beginPath(); g.roundRect(-70, -40, 140, 130, 40); g.fill(); g.stroke();
        for (let f = 0; f < 4; f++) { g.beginPath(); g.roundRect(-66 + f * 35, -130, 30, 100, 15); g.fill(); g.stroke(); } g.beginPath(); g.roundRect(55, -10, 80, 32, 16); g.fill(); g.stroke(); g.restore();
        txt('=', 540, 1180, 120, '#ffd23f', { sc: k });
        g.save(); g.translate(700 * s, 1190 * s); g.scale(k * s, k * s); g.fillStyle = '#fbfbf2'; g.strokeStyle = LINE; g.lineWidth = 9; g.beginPath();      // serrated tooth
        g.moveTo(-85, -110); g.quadraticCurveTo(0, -140, 85, -110); for (let q = 0; q <= 10; q++) { const u = q / 10; g.lineTo(lerp(85, 0, u) + (q % 2 ? 6 : 0), lerp(-110, 130, u)); }
        for (let q = 1; q <= 10; q++) { const u = q / 10; g.lineTo(lerp(0, -85, u) - (q % 2 ? 6 : 0), lerp(130, -110, u)); } g.closePath(); g.fill(); g.stroke(); g.restore(); }
      if (r.prop === 'gauge') { const k = eo(seg(t, t - l + .3, t - l + .7)); if (k <= 0) return; const n = eo(seg(t, t - l + .6, ct[0])) + (t > ct[0] ? Math.sin(t * 40) * .02 : 0);
        g.save(); g.translate(540 * s, 1260 * s); g.scale(k * s, k * s); g.lineCap = 'butt';
        for (let q = 0; q < 5; q++) { g.strokeStyle = ['#7be495', '#c8e86a', '#ffd23f', '#ff9a3f', '#ff4f3f'][q]; g.lineWidth = 46; g.beginPath(); g.arc(0, 0, 150, Math.PI + q / 5 * Math.PI, Math.PI + (q + 1) / 5 * Math.PI); g.stroke(); }
        g.strokeStyle = LINE; g.lineWidth = 8; g.beginPath(); g.arc(0, 0, 175, Math.PI, 0); g.stroke(); g.beginPath(); g.arc(0, 0, 125, Math.PI, 0); g.stroke();
        const an = Math.PI + Math.PI * Math.min(1, n); g.lineCap = 'round'; g.lineWidth = 14; g.beginPath(); g.moveTo(0, 0); g.lineTo(Math.cos(an) * 160, Math.sin(an) * 160); g.stroke();
        g.fillStyle = '#ffd23f'; g.beginPath(); g.arc(0, 0, 22, 0, TAU); g.fill(); g.lineWidth = 7; g.stroke(); g.restore(); if (t > ct[0]) pop(t, ct[0], 'MAX!', 540, 1100, 90, '#ff4f3f'); }
    }];
    return { cam, depth: .55, items: [[kind, x, y, sc, 1, p]], ui };
  },
  light(t, l, D, r, ct, P) {                        // deep sea: the lure lights up and little fish swim straight to it
    const p = P[r.who], kind = KIND[r.who], on = ss(seg(t, ct[0] - .2, ct[0] + .3)), x = 360, y = 1080, sc = 230;
    p.glow = on * (1.1 + .3 * Math.sin(t * 9)); p.ph = t * 3; p.amp = .04; p.look = 1; p.open = .55 * ss(seg(t, ct[0] + 1.2, ct[0] + 1.6));
    const tip = [x + 1.22 * sc, y - .58 * sc];
    const post = [() => { for (let q = 0; q < 3; q++) { const f = seg(t, ct[0] + .1 + q * .45, ct[0] + 1.6 + q * .45); if (f <= 0 || f >= 1) continue;
      const fx = lerp(1180, tip[0] + 40, eio(f)), fy = lerp(640 + q * 140, tip[1] + 30, eio(f)) + Math.sin(t * 8 + q) * 10;
      g.save(); g.translate(fx, fy); g.globalAlpha = 1 - seg(f, .85, 1); g.fillStyle = ['#ffb347', '#7be495', '#5ad1ff'][q]; g.strokeStyle = LINE; g.lineWidth = 5;
      g.beginPath(); g.ellipse(0, 0, 34, 20, 0, 0, TAU); g.fill(); g.stroke(); g.beginPath(); g.moveTo(30, 0); g.lineTo(58, -18); g.lineTo(58, 18); g.closePath(); g.fill(); g.stroke();
      g.fillStyle = '#111'; g.beginPath(); g.arc(-16, -4, 5, 0, TAU); g.fill(); g.restore(); } }];
    const ui = [() => { pop(t, ct[0], r.label, 540, 545, 84, '#fff27a');
      if (t > ct[0]) for (let q = 0; q < 5; q++) { const an = q / 5 * TAU + t * 1.5; sparkle(tip[0] + Math.cos(an) * 120, tip[1] + Math.sin(an) * 110, 24, t + q, .7 + .3 * Math.sin(t * 6 + q)); } }];
    return { cam: { x: 540, y: 960, z: 1 }, depth: .9, items: [[kind, x, y, sc, 1, p]], post, ui };
  },
  race(t, l, D, r, ct, P) {                         // side-scrolling race; the faster one overtakes on the cue word
    const fast = r.point, slow = fast === 'A' ? 'B' : 'A', t0 = t - l;
    const k = eio(seg(t, t0 + .3, ct[0] + (ct[0] - t0 - .3)));
    const xs = 600 + Math.sin(t * 2) * 15, xf = lerp(170, 900, k), yf = fast === 'A' ? 850 : 1160, ys = fast === 'A' ? 1160 : 850;
    P[fast].ph = t * 13; P[slow].ph = t * 7; P[fast].amp = .13; P[fast].angry = true;
    const items = [[KIND[slow], xs, ys + Math.sin(t * 3) * 8, BS[KIND[slow]] * .78, 1, P[slow]], [KIND[fast], xf, yf + Math.sin(t * 4) * 8, BS[KIND[fast]] * .78, 1, P[fast]]];
    const ui = [() => pop(t, ct[0], r.label, 540, 560, 104, CFG[fast].col), () => { if (t > ct[0] - .2) for (let q = 0; q < 4; q++) { g.save(); g.globalAlpha = .8; g.strokeStyle = '#fff'; g.lineWidth = 10 * s; g.lineCap = 'round';
      const yy = (yf - 50 + q * 35) * s, xx = (xf - 260 - q * 30) * s; g.beginPath(); g.moveTo(xx, yy); g.lineTo(xx - 160 * s, yy); g.stroke(); g.restore(); } }];
    return { cam: { x: 540, y: 1000, z: 1 }, depth: .4, items, flowX: l * 700, speed: 1, ui };
  },
  punch(t, l, D, r, ct, P) {                        // the club smashes a glass pane
    const p = P[r.who], kind = KIND[r.who], hit = ct[0];
    p.punch = t < hit ? -.25 * ss(seg(t, hit - .6, hit - .1)) + .3 * Math.max(0, Math.sin((t - (t - l)) * 5)) * (t < hit - .8 ? 1 : 0) : Math.max(0, 1 - seg(t, hit + .25, hit + .7));
    if (t > hit - .08 && t < hit) p.punch = lerp(-.25, 1, (t - hit + .08) / .08);
    p.angry = true; p.ph = t * 5;
    const gx = 800, crack = t > hit, R = mulberry(4);
    const pre = [() => { g.save(); g.globalAlpha = crack ? 1 - seg(t, hit + .9, hit + 1.4) : 1; g.fillStyle = 'rgba(190,240,255,.45)'; g.strokeStyle = LINE; g.lineWidth = 8;
      g.beginPath(); g.roundRect(gx - 22, 800, 44, 480, 10); g.fill(); g.stroke(); g.strokeStyle = 'rgba(255,255,255,.8)'; g.lineWidth = 6; g.beginPath(); g.moveTo(gx - 8, 840); g.lineTo(gx - 8, 960); g.stroke();
      if (crack) { const k = eo(seg(t, hit, hit + .15)); g.strokeStyle = LINE; g.lineWidth = 5; for (let q = 0; q < 9; q++) { const an = q / 9 * TAU + R(); g.beginPath(); g.moveTo(gx, 1010); g.lineTo(gx + Math.cos(an) * 40 * k, 1010 + Math.sin(an) * 230 * k); g.stroke(); } }
      g.restore();
      if (crack) for (let q = 0; q < 14; q++) { const f = t - hit, vx = 300 + R() * 700, vy = (R() - .5) * 900; const x = gx + vx * f, y = 1010 + vy * f + 900 * f * f;
        g.save(); g.translate(x, y); g.rotate(f * 8 + q); g.fillStyle = 'rgba(200,245,255,.85)'; g.strokeStyle = LINE; g.lineWidth = 4; g.beginPath(); g.moveTo(-14, -10); g.lineTo(16, -4); g.lineTo(-4, 14); g.closePath(); g.fill(); g.stroke(); g.restore(); } }];
    const ui = [() => { word(t, hit, 'KNACK!', 540, 700, 130); pop(t, hit + .3, r.label, 540, 545, 84, '#ffffff'); }];
    const lunge = 60 * Math.max(0, p.punch);
    return { cam: { x: 560, y: 1030, z: 1.15 + (t > hit ? .15 * Math.exp(-(t - hit) * 5) : 0) }, depth: .4, items: [[kind, 380 + lunge, 1030, 230, 1, p]], pre, ui };
  },
  eye(t, l, D, r, ct, P) {                          // slow push-in on the huge eye, a football pops up next to it for scale
    const p = P[r.who], kind = KIND[r.who], sc = 215, x = 520, y = 1020; p.ph = t * 3; p.look = Math.sin(t * 2); p.blink = l > 1.6 && l < 1.75;
    p.eyeSc = 1 + .2 * ss(seg(t, ct[0], ct[0] + .5));
    const hd = [x + HEAD[kind][0] * sc, y + HEAD[kind][1] * sc], zk = eio(seg(l, 0, 1.6));
    const cam = { x: lerp(540, hd[0], zk), y: lerp(1000, hd[1] + 40, zk), z: lerp(1, 2.1, zk) };
    const ui = [() => { pop(t, ct[0], r.label, 540, 545, 84, '#ffffff');
      if (t > ct[1]) { const k = back(clamp((t - ct[1]) / .35), 2); g.save(); g.translate(790 * s, 1270 * s); g.scale(k * s, k * s); g.rotate(Math.sin(t * 3) * .15);
        g.lineJoin = 'round'; g.strokeStyle = LINE; g.lineWidth = 9; g.fillStyle = '#ffffff'; g.beginPath(); g.arc(0, 0, 105, 0, TAU); g.fill(); g.save(); g.clip(); g.fillStyle = '#23262e';
        const pent = (cx, cy, rr, ro) => { g.beginPath(); for (let q = 0; q < 5; q++) { const an = ro + q / 5 * TAU; g.lineTo(cx + Math.cos(an) * rr, cy + Math.sin(an) * rr); } g.closePath(); g.fill(); };
        pent(0, 0, 40, -Math.PI / 2); for (let q = 0; q < 5; q++) { const an = -Math.PI / 2 + q / 5 * TAU; pent(Math.cos(an) * 100, Math.sin(an) * 100, 34, an + Math.PI); g.lineWidth = 6; g.beginPath(); g.moveTo(Math.cos(an) * 40, Math.sin(an) * 40); g.lineTo(Math.cos(an) * 70, Math.sin(an) * 70); g.stroke(); }
        g.restore(); g.lineWidth = 9; g.beginPath(); g.arc(0, 0, 105, 0, TAU); g.stroke(); g.restore(); } }];
    return { cam, depth: .8, items: [[kind, x, y, sc, 1, p]], ui };
  },
  brain(t, l, D, r, ct, P) {                        // the octopus unscrews a jar, then the light bulb goes on
    const p = P[r.who], kind = KIND[r.who], t0 = t - l;
    p.reach = .55 * ss(seg(t, t0 + .4, ct[0] - .3)) * (1 - .6 * ss(seg(t, ct[0] + .3, ct[0] + .9))); p.curl = .3 * Math.sin(t * 3); p.look = 1;
    const jx = 780, jy = 1150, lid = t > ct[0] ? ct[0] : null;
    const post = [() => { g.save(); g.lineJoin = 'round'; g.strokeStyle = LINE; g.lineWidth = 8;
      g.fillStyle = 'rgba(200,245,255,.5)'; g.beginPath(); g.roundRect(jx - 90, jy - 100, 180, 220, 40); g.fill(); g.stroke();
      g.fillStyle = '#ffb347'; g.beginPath(); g.ellipse(jx, jy + 40, 40, 22, 0, 0, TAU); g.fill(); g.stroke();                 // a snack inside
      let lx = jx, ly = jy - 112, lr = Math.sin(t * 9) * .15 * ss(seg(t, ct[0] - 1, ct[0] - .4));
      if (lid !== null) { const f = t - lid; lx += 220 * f; ly += -900 * f + 1100 * f * f; lr = f * 9; }
      g.translate(lx, ly); g.rotate(lr); g.fillStyle = '#e8463f'; g.beginPath(); g.roundRect(-100, -24, 200, 40, 12); g.fill(); g.stroke(); g.restore(); }];
    const ui = [() => { pop(t, ct[0], r.label, 540, 545, 84, '#ffffff');
      if (t > ct[1]) { const k = back(clamp((t - ct[1]) / .35), 2.2), bx = 250, by = 720; g.save(); g.translate(bx * s, by * s); g.scale(k * s, k * s);
        g.fillStyle = 'rgba(255,240,120,.35)'; g.beginPath(); g.arc(0, 0, 130 + Math.sin(t * 8) * 8, 0, TAU); g.fill();
        g.fillStyle = '#fff27a'; g.strokeStyle = LINE; g.lineWidth = 9; g.beginPath(); g.arc(0, -20, 70, 0, TAU); g.fill(); g.stroke();
        g.fillStyle = '#9aa4b0'; g.beginPath(); g.roundRect(-35, 45, 70, 50, 10); g.fill(); g.stroke(); g.restore(); } }];
    return { cam: { x: 560, y: 1010, z: 1.05 }, depth: .45, items: [[kind, 420, 1010, 205, 1, p]], post, ui };
  },
  extinct(t, l, D, r, ct, P) {                      // one fades to a grey fossil with a stamp, the other one sparkles
    const ya = 760, yb = 1170; P.A.grey = t > ct[0] ? 1 : 0; P.A.blink = t > ct[0]; P.A.ph = t > ct[0] ? 0 : t * 4; P.B.ph = t * 5; P.A.amp = P.B.amp = .05;
    const items = [[A.kind, 540, ya, 185, 1, P.A], [B.kind, 540 + Math.sin(t * 2) * 10, yb, 175, 1, P.B]];
    const ui = [() => {
      if (t > ct[0]) { const k = clamp((t - ct[0]) / .18), sc = lerp(2.2, 1, ei(k)); g.save(); g.globalAlpha = k; txt(r.label[0], 540, ya, 96, '#ff4f3f', { sc, rot: -.15, stroke: '#ffffff', lw: .16 }); g.restore(); }
      pop(t, ct[1], r.label[1], 540, yb - 190, 88, '#7be495');
      if (t > ct[1]) for (let q = 0; q < 6; q++) { const an = q / 6 * TAU + t; sparkle(540 + Math.cos(an) * 330, yb + Math.sin(an) * 140, 30, t + q, .7 + .3 * Math.sin(t * 6 + q)); } }];
    return { cam: { x: 540, y: 960, z: 1 }, depth: .45, items, ui };
  },
};

function fight(t, P) {
  P.A.angry = P.B.angry = true; P.A.ph = t * 9; P.B.ph = t * 9 + 1;
  const charge = ss(seg(t, T.fight + .6, HIT[0].t - .25));
  const pos = { A: [lerp(170, 320, charge), 1020], B: [lerp(910, 780, charge), 1060] };
  const ext = { A: [], B: [] };                     // extra rotation / scale handled by P
  const other = w => w === 'A' ? 'B' : 'A';
  let roll = null;
  HIT.forEach((h, i) => {
    const X = h.who, Y = other(X), dx = SIDE_DIR[X], tc = h.t, nx = i < 2 ? HIT[i + 1].t : FL;
    const hold = (h.type === 'bite' || h.type === 'grab') && t > tc && t < nx;
    if (h.type === 'bite' || h.type === 'grab' || h.type === 'snap') {
      const lunge = (h.type === 'grab' ? 70 : 115) * ss(seg(t, tc - .25, tc)) * (1 - ss(seg(t, nx - .05, nx + .25)));
      pos[X][0] += dx * lunge;
      if (hasJaw(KIND[X])) { if (t > tc - .38 && t < tc - .02) P[X].open = .95; else if (hold) P[X].open = .12; }
      if (KIND[X] === 'krake' || KIND[X] === 'riesenkalmar') P[X].reach = ss(seg(t, tc - .35, tc)) * (1 - ss(seg(t, nx, nx + .3))) * .8;
      if (hold) { const w = ss(seg(t, tc, tc + .2)); pos[Y][1] += Math.sin(t * 13) * 10 * w; P[Y].rot = Math.sin(t * 9) * .09 * w; pos[X][1] += Math.sin(t * 11 + 1) * 6 * w;
        if (h.type === 'grab') pos[Y][0] -= dx * 70 * w; }
    }
    if (h.type === 'punch') { const pk = t < tc ? -.25 * ss(seg(t, tc - .4, tc - .08)) + 1.25 * ss(seg(t, tc - .08, tc)) : Math.max(0, 1 - seg(t, tc + .2, tc + .6)); P[X].punch = pk;
      pos[X][0] += dx * 50 * ss(seg(t, tc - .2, tc)); if (t > tc) pos[Y][0] += dx * 40 * Math.exp(-(t - tc) * 4); }
    if (h.type === 'ram') { const r = seg(t, tc - .2, tc), b1 = eo(seg(t, tc, tc + .5));
      pos[X][0] += dx * (170 * ss(r) - 90 * b1); pos[Y][0] += dx * 240 * b1; if (hasJaw(KIND[X]) && t > tc - .2 && t < tc + .3) P[X].open = .9;
      if (t > tc && t < FL) { P[Y].dizzy = true; P[Y].rot = b1 * .45 * -dx * -1; } }
    if (h.type === 'slap') {                        // quick cartoon U-turn, the flukes whip into the loser, turn back
      const turn = eio(seg(t, tc - .75, tc - .4)) - eio(seg(t, tc + .45, tc + .8));
      P[X].sx = Math.cos(Math.PI * turn) || .001; if (turn > 0) { pos[X][0] += dx * 140 * turn; P[X].open = 0; }
      const whip = seg(t, tc - .35, tc + .15); if (whip > 0 && whip < 1) { P[X].amp = .28; P[X].ph = -Math.PI / 2 + Math.PI * eio(whip); } }
    if (h.type === 'roll' && t > tc && t < FL) roll = { X, Y, k: eio(seg(t, tc, FL)) };
    if (h.type === 'throw') { const k = ss(seg(t, tc - .4, tc)); P[X].lift = k * (1 - seg(t, tc + .2, tc + .6)); P[X].reach = Math.max(P[X].reach || 0, .6 * k * (1 - seg(t, tc + .2, tc + .6))); }
  });
  if (roll) {                                       // death roll along the body axis: both flip belly-up / back-down again and again
    const { X, Y, k } = roll, an = TAU * 2.5 * k;
    P[X].sy = Math.cos(an) || .001; P[Y].sy = Math.cos(an + .6) || .001; P[X].open = .15; P[Y].dizzy = true;
    pos[Y][0] = pos[X][0] + SIDE_DIR[X] * BS[KIND[X]] * 1.55; pos[Y][1] = pos[X][1] + Math.sin(an) * 12; P[Y].rot = 0;
  }
  if (t > FL) {                                     // the loser flies off-screen, spinning
    const f = seg(t, FL, FL + 1.4), away = SIDE_DIR[WIN];
    pos[LOS] = [lerp(pos[LOS][0], away > 0 ? 1560 : -480, ei(f)), lerp(pos[LOS][1], 240, eo(f))];
    P[LOS].rot = f * 14 * away; P[LOS].blink = true; P[LOS].reach = 0; P[LOS].sx = P[LOS].sy = lerp(1, .35, f); P[LOS].dizzy = false;
  }
  const items = [[KIND[LOS], ...pos[LOS], BS[KIND[LOS]] * .85, SIDE_DIR[LOS], P[LOS]], [KIND[WIN], ...pos[WIN], BS[KIND[WIN]] * .9, SIDE_DIR[WIN], P[WIN]]];
  const punch = Math.max(0, ...HIT.map(h => t > h.t && t < h.t + .6 ? .28 * Math.exp(-(t - h.t) * 5) : 0), t > FL && t < FL + .6 ? .3 * Math.exp(-(t - FL) * 5) : 0);
  const fz = lerp(1.0, 1.22, ss(seg(t, T.fight + .8, T.fight + 1.6))) - .3 * ss(seg(t, FL + .2, FL + 1.3)) - (roll ? .12 * Math.sin(Math.PI * roll.k) : 0);
  const cam = { x: 540 + 40 * ss(seg(t, T.fight + .8, T.fight + 1.6)) * SIDE_DIR[LOS] * -1 * 0, y: lerp(1040, 920, ss(seg(t, FL, FL + 1.3))), z: fz + punch };
  const pre = [() => {                              // bubble trail behind the flying loser
    if (t > FL) { const R = mulberry(5); for (let i = 0; i < 14; i++) { const f = seg(t - i * .05, FL, FL + 1.4); if (f <= 0) continue; const away = SIDE_DIR[WIN], x = lerp(away > 0 ? 820 : 260, away > 0 ? 1560 : -480, ei(f)), y = lerp(1050, 240, eo(f));
      g.fillStyle = KIND[LOS] === 'krake' || KIND[LOS] === 'riesenkalmar' ? 'rgba(20,16,40,.8)' : 'rgba(255,255,255,.55)'; g.beginPath(); g.arc(x + (R() - .5) * 60, y + (R() - .5) * 60, 22 + i * 3, 0, TAU); g.fill(); g.strokeStyle = LINE; g.lineWidth = 5; g.stroke(); } } }];
  if (roll) pre.push(() => { g.save(); g.strokeStyle = 'rgba(255,255,255,.85)'; g.lineWidth = 9; g.lineCap = 'round'; const cx = pos[roll.X][0] + SIDE_DIR[roll.X] * 160, cy = pos[roll.X][1];
    for (let q = 0; q < 3; q++) { const a0 = t * 14 + q * 2.1; g.beginPath(); g.ellipse(cx, cy, 320, 120, 0, a0, a0 + 1.3); g.stroke(); } g.restore(); });
  const ui = [() => { title(t, 'KAMPF!', T.fight + .05, T.fight + .9, 640, 170, '#ffd23f'); HIT.forEach((h, i) => word(t, h.t + (i === 2 && h.type === 'roll' ? 0 : 0), h.word, 540, 640, h.word.length > 8 ? 96 : 130)); }];
  return { cam, depth: .55, items, pre, ui };
}

function winner(t, P) {
  const l = t - T.win, k = KIND[WIN], p = P[WIN], sc = BS[k] * 1.05; p.ph = t * 5; if (hasJaw(k)) p.open = .5 + .5 * Math.sin(l * 4); else p.reach = .3 + .3 * Math.sin(l * 4);
  const y = 1030 - Math.abs(Math.sin(l * 4)) * 40, items = [[k, 540, y, sc, 1, p]], f = CFG.fact;
  if (f.show) { const a = C.fact, b = C.cta - .2; if (t > a && t < b + 1.5) for (let q = 0; q < f.show; q++) {
    const u = seg(t, a + q * .15, b + q * .15 + 1.2), G = { ph: t * 10 + q, punch: KIND[LOS] === 'krebs' ? Math.max(0, Math.sin(t * 9)) : 0, look: 1 };
    items.push([KIND[LOS], lerp(-150, 1230, u), 1235 + Math.sin(t * 4 + q) * 10, BS[KIND[LOS]] * .32, 1, G]); } }
  const ui = [() => {
    confetti(t, T.win); crown(540, y + (TOP[k] ?? -.55) * sc - 40, 1.1, t);
    title(t, 'SIEGER', T.win + .1, DUR + 1, 430, 96, '#ffffff'); title(t, CFG[WIN].name + '!', T.win + .3, DUR + 1, 545, 140, CFG[WIN].col);
    title(t, f.text, C.fact, C.cta - .25, 700, 60, '#ffd23f');
    title(t, 'Wer soll als Nächstes kämpfen?', C.cta, DUR + 1, 1240, 54, '#ffffff'); }];
  return { cam: { x: 540, y: 980, z: 1 }, depth: .3, items, ui };
}

window.DUR = DUR;
const COVER = new URLSearchParams(location.search).has('cover');
function cover(t) {                       // title card for the channel grid: "WER GEWINNT?" + both fighters face to face
  g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, W, H); g.globalAlpha = 1;
  background(1.3, .3, 0, 0);
  const P = { A: { ph: 1.2, angry: 1, open: hasJaw(A.kind) ? .75 : 0 }, B: { ph: 2.4, angry: 1, open: hasJaw(B.kind) ? .75 : 0 } };
  const sa = Math.min(BS[A.kind] * 1.3, 290), sb = Math.min(BS[B.kind] * 1.3, 290);
  g.save(); g.scale(s, s);
  draw(A.kind, 540 - sa * .3, 830, sa, 1, P.A, 1.2); draw(B.kind, 540 + sb * .3, 1290, sb, -1, P.B, 2.4);
  g.restore();
  txt('WER GEWINNT?', CX, 300, 150, '#ffd23f', { maxw: 980, rot: -.03, lw: .22 });
  txt(A.name, CX, 560, 150, A.col, { maxw: 960 });
  burst(540, 1060, 150, 12, '#ffd23f', .6, .15); txt('VS', 540, 1066, 140, '#e8463f', { rot: -.08 });
  txt(B.name, CX, 1560, 150, B.col, { maxw: 960 });
}
window.render = t => {
  if (COVER) return cover(t);
  g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, W, H); g.globalAlpha = 1;
  const S = scene(t);
  const hits = [CLASH, ...HIT.map(h => h.t), FL];
  const shake = hits.reduce((m, h) => Math.max(m, t > h && t < h + .4 ? Math.exp(-(t - h) * 10) : 0), 0);
  g.save(); if (shake) g.translate(Math.sin(t * 60) * 11 * shake * s, Math.cos(t * 47) * 8 * shake * s);
  g.save(); const bz = 1 + (S.cam.z - 1) * .25; g.translate(W / 2, H / 2); g.scale(bz, bz); g.translate(-W / 2, -H / 2); background(t, S.depth, S.flowX, S.speed); g.restore();
  g.save(); g.translate(W / 2, H / 2); g.scale(S.cam.z * s, S.cam.z * s); g.translate(-S.cam.x, -S.cam.y);
  for (const f of S.pre) f();
  for (const [kind, x, y, sc, dir, a] of S.items) draw(kind, x, y, sc, dir, a, t);
  for (const f of S.post) f();
  g.restore();
  if (t > CLASH && t < CLASH + .7) word(t, CLASH, 'BÄM!', 540, 1060, 140);
  g.restore();
  scoreboard(t);
  title(t, A.name, .35, T.r1, 470, 132, A.col); title(t, 'vs.', .6, T.r1, 585, 80, '#fff'); title(t, B.name, .85, T.r1, 700, 120, B.col);
  for (const f of S.ui) f(S.cam);
  captions(t);
  for (const c of FLASH) if (t >= c && t < c + .1) { g.fillStyle = `rgba(255,255,255,${.75 * (1 - (t - c) / .1)})`; g.fillRect(0, 0, W, H); }
  if (t < .12) { g.fillStyle = `rgba(0,0,0,${1 - t / .12})`; g.fillRect(0, 0, W, H); }
};
function scoreboard(t) {
  const a = eo(seg(t, T.r1 - .3, T.r1 + .2)); if (a <= 0) return;
  let sa = 0, sb = 0, la = -9, lb = -9; for (const [ts, w] of SCORE) if (t >= ts) { if (w === 'A') { sa++; la = ts; } else { sb++; lb = ts; } }
  const y = SCORE_TOP + (1 - a) * -220, h = 104, x0 = 60, x1 = 1020, mid = (x0 + x1) / 2;
  g.save(); g.globalAlpha = a;
  const pill = (x, w, col) => { g.beginPath(); g.roundRect(x * s, y * s, w * s, h * s, 30 * s); g.fillStyle = col; g.fill(); g.lineWidth = 7 * s; g.strokeStyle = LINE; g.stroke(); };
  pill(x0, mid - x0 - 14, '#2e7cf6'); pill(mid + 14, x1 - mid - 14, '#e8463f');
  txt(A.short, x0 + 26, y + h / 2, 52, '#fff', { align: 'left', maxw: 300 }); txt(B.short, x1 - 26, y + h / 2, 52, '#fff', { align: 'right', maxw: 300 });
  const pp = ts => 1 + .7 * Math.exp(-(t - ts) * 6) * (t >= ts ? 1 : 0);
  txt(String(sa), mid - 66, y + h / 2, 84, '#ffd23f', { sc: pp(la) }); txt(String(sb), mid + 66, y + h / 2, 84, '#ffd23f', { sc: pp(lb) });
  g.beginPath(); g.arc(mid * s, (y + h / 2) * s, 40 * s, 0, TAU); g.fillStyle = '#f2f4f7'; g.fill(); g.lineWidth = 6 * s; g.strokeStyle = LINE; g.stroke(); txt('VS', mid, y + h / 2 + 2, 40, '#3a4250', { lw: .08 });
  for (const [ts, w] of SCORE) if (t >= ts && t < ts + 1.3) { const k = t - ts; g.globalAlpha = a * (1 - seg(k, .9, 1.3)); txt('+1', w === 'A' ? 300 : 780, 320 - k * 30, 92, '#ffd23f', { sc: back(clamp(k / .3), 2.2) }); }
  g.restore();
}
function captions(t) {
  const c = CAP.caps.find(c => t >= c.t0 - .05 && t <= c.t1 + .15); if (!c) return;
  const k = back(clamp((t - c.t0 + .05) / .15), 1.8); g.save(); g.font = `400 ${68 * s}px "Lilita One"`;
  const ws = c.w.map(([w]) => w.toUpperCase()), sp = 22 * s, widths = ws.map(w => g.measureText(w).width), tot = widths.reduce((a, b) => a + b, 0) + sp * (ws.length - 1);
  const sc = Math.min(1, 940 * s / tot); let x = CX * s - tot * sc / 2; g.restore();
  ws.forEach((w, i) => { const on = t >= c.w[i][1] - .02; txt(w, x / s + widths[i] * sc / 2 / s, 1360, 68 * sc, on ? '#ffd23f' : '#ffffff', { sc: k, lw: .24 }); x += (widths[i] + sp) * sc; });
}
// sound events for the mix
const EVR = []; CFG.rounds.forEach((r, i) => { const ct = r.cue.map((_, j) => C[`r${i}_${j}`]), t0 = RT[i][0];
  if (r.type === 'size') ct.forEach(c => EVR.push({ t: c, type: 'pop' }));
  if (r.type === 'weigh') { EVR.push({ t: Math.min(ct[0], t0 + .9), type: 'drop' }, { t: ct[1], type: 'drop' }, { t: ct[0], type: 'pop' }); }
  if (r.type === 'jaw') { [.8, 1.35, 1.9].map(c => t0 + c).filter(c => c < ct[0] - .4).forEach(c => EVR.push({ t: c, type: 'chomp' })); EVR.push({ t: ct[0] + .55, type: 'snap' }); EVR.push({ t: ct[0], type: 'pop' }); }
  if (r.type === 'race') { EVR.push({ t: t0 + .3, type: 'race', d: RT[i][1] - t0 }); EVR.push({ t: ct[0], type: 'zoom' }); }
  if (r.type === 'light') EVR.push({ t: ct[0], type: 'bulb' });
  if (r.type === 'eye') { EVR.push({ t: ct[0], type: 'pop' }); EVR.push({ t: ct[1], type: 'pop' }); }
  if (r.type === 'punch') EVR.push({ t: ct[0], type: 'crack' });
  if (r.type === 'brain') { EVR.push({ t: ct[0], type: 'lid' }); EVR.push({ t: ct[1], type: 'bulb' }); }
  if (r.type === 'extinct') { EVR.push({ t: ct[0], type: 'stamp' }); EVR.push({ t: ct[1], type: 'twinkle' }); }
  if (r.zoom) EVR.push({ t: RT[i][1] - 1.7, type: 'zoom' }); });
window.EV = [...FLASH.map(t => ({ t, type: 'cut' })), ...SCORE.map(([t, w]) => ({ t, type: 'score', w })), { t: CLASH, type: 'clash' },
  ...HIT.map(h => ({ t: h.t, type: h.type })), { t: FL + .05, type: 'fly' }, { t: FL + 1.35, type: 'twinkle' }, ...EVR,
  { t: C.fact, type: 'zoom' }, ...Object.entries(CAP.start).map(([id, t]) => ({ t, type: 'voice', id }))];
window.READY = true;
