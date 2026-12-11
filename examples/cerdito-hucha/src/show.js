// "El cerdito": staging of every shot. One room, one man, one voice; frames at 30 fps, line and word times from timeline.json.
// Everything is animated on ones with eased tracks, so poses and expressions change continuously (user's note of 2026-12-11).
import TL from "./timeline.json";
import ENV from "./env.json";
import * as E from "./eng.js";
import { ctx, W, H, S, P, ell, rr, fill, stroke, line, quad, withT, clipTo, lerp, clamp, ramp, ease, easeOut, easeIn, outBack, alpha, TAU, hash, rng, vgrad, rgrad } from "./eng.js";
import { figure, hands, PACO, K, LW, visemes, mouthAt } from "./man.js";
import * as B from "./set.js";

export const TOTAL = TL.total;
const LN = TL.lines;
const MX = 0, MY = -40, SC = 1.85;          // the man: head centre and scale
const PX = 0, PY = 625, PK = 1.0;           // the pig: base centre on the table
const AW = LW * SC;                         // arm line width in world units

// ---------- tracks: [[frame, value, ease]], the ease belongs to the segment that arrives at the key ----------
const EZ = { s: ease, l: (t) => t, o: easeOut, i: easeIn, b: (t) => outBack(t, 1.5), B: (t) => outBack(t, 2.6), h: () => 0 };
const bl = (a, b, u) => (typeof a === "number" && typeof b === "number" ? a + (b - a) * u : Array.isArray(a) && Array.isArray(b) ? a.map((v, j) => bl(v, b[j], u))
  : a && b && typeof a === "object" && typeof b === "object" ? Object.fromEntries(Object.keys({ ...a, ...b }).map((k) => [k, k in a && k in b ? bl(a[k], b[k], u) : k in b ? b[k] : a[k]])) : u < 0.5 ? a : b);
const tr = (f, keys) => { if (f <= keys[0][0]) return keys[0][1]; for (let i = 1; i < keys.length; i++) if (f < keys[i][0]) { const [f0, v0] = keys[i - 1], [f1, v1, e] = keys[i]; return bl(v0, v1, EZ[e ?? "s"]((f - f0) / (f1 - f0))); } return keys[keys.length - 1][1]; };

// ---------- speech: mouth shapes from the word marks, opened by the loudness of the real voice track ----------
const envAt = (t) => { const i = t * 60, a = Math.floor(i); return lerp(ENV[a] ?? 0, ENV[a + 1] ?? 0, i - a); };
// a mark that falls in silence (the marks after a pause start about 0.15 s early) moves forward to the sound
const fixWords = (ws) => ws.map((w) => { let t = w.t, n = 0; while (envAt(t) < 0.07 && n < 16) { t += 1 / 60; n++; } const end = w.t + w.d; return { ...w, t, d: Math.max(0.07, end - t) }; });
const VIS = Object.fromEntries(Object.entries(LN).map(([k, v]) => [k, visemes(fixWords(v.words))]));
const lineAt = (f) => { for (const k in LN) if (f >= LN[k].f0 - 6 && f <= LN[k].f1 + 6) return k; return null; };
const speak = (id, f, rest) => { const t = f / 30, m = mouthAt(VIS[id], t, rest), e = clamp((envAt(t - 1 / 60) + envAt(t) + envAt(t + 1 / 60)) / 3), g = clamp(e * 3.2);
  const so = (m.talk ? Math.max(0.16, m.open) : 0.32) * (0.4 + 0.45 * e) * (rest.amp ?? 1);
  if (rest.keep) return { w: Math.max(rest.w - 4 * g * m.round, lerp(rest.w, m.w, g * 0.5)), open: Math.max(rest.open * (1 - 0.35 * g * (m.talk && m.open < 0.15 ? 1 : 0)), lerp(rest.open, so * 1.15, g)), round: m.round * g * 0.4, smile: rest.smile, e };
  return { w: lerp(rest.w, m.talk ? m.w : 26, g), open: lerp(rest.open, so, g), round: lerp(rest.round, m.round, g), smile: rest.smile * (1 - 0.35 * g), e }; };
const BLINKS = [22, 96, 150, 228, 300, 352, 444, 520, 600, 672, 712];
const blinkAuto = (f) => { for (const b of BLINKS) { const d = f - b; if (d >= 0 && d < 7) return [0.5, 1, 1, 0.8, 0.5, 0.25, 0.1][d]; } return 0; };

// o: pose in world terms. L / R: {to: [wx, wy], bend, hand}; rest: mouth at rest
const pose = (f, o = {}) => {
  const x = MX + (o.dx ?? 0), y = MY + (o.lean ?? 0) + (o.hop ?? 0);
  const loc = (a) => a && { ...a, to: [(a.to[0] - x) / SC, (a.to[1] - y) / SC] };
  const rest = { w: 24, open: 0, smile: 0, round: 0, ...(o.rest ?? {}) }, id = o.mute ? null : lineAt(f), m = id ? speak(id, f, rest) : { ...rest, e: 0 };
  const b = Math.max(o.noBlink ? 0 : blinkAuto(f), o.blink ?? 0), bw = o.browL ?? [0, 0, 0.5];
  return { x, y, s: SC, face: o.face ?? 0, faceY: o.faceY ?? 0, tilt: (o.tilt ?? 0) + m.e * 0.014 * Math.sin(f * 0.9), hx: o.hx ?? 0, hy: (o.hy ?? 0) - m.e * 4.5 + Math.sin(f / 21) * 0.8, hs: o.hs,
    eyes: { r: o.eyeR ?? 1, look: o.look ?? [0, 0], blink: b, blinkL: o.blinkL === undefined ? undefined : Math.max(b, o.blinkL), blinkR: o.blinkR === undefined ? undefined : Math.max(b, o.blinkR) },
    brow: { l: bw, r: o.browR ?? bw, a: 1 }, mouth: { w: m.w, open: m.open, smile: m.smile, round: m.round }, mouthDx: o.mouthDx ?? 0,
    tears: o.tears ?? 0, tt: f / 30, sweat: o.sweat, breathe: Math.sin(f / 13), armL: loc(o.L), armR: loc(o.R) };
};

// ---------- the scene ----------
// o: {back, onTable, pig, mid, hammer: {x, y, rot, k} | {hand: "R", rot, k}, post(hands)}
const scene = (c, f, q, o = {}) => E.camera(c, () => {
  B.room(f / 30); o.back?.();
  figure(PACO, { ...q, pass: "body" });
  B.table(); o.onTable?.();
  if (o.pig) B.pig(PX, PY, PK, o.pig);
  o.mid?.();
  const hp = hands(q);
  if (o.hammer) { const hm = o.hammer, g = hm.hand ? hp[hm.hand] : [hm.x, hm.y]; B.hammer(g[0], g[1], hm.rot, hm.k ?? 0.95); }
  const h = figure(PACO, { ...q, pass: "arms" });
  o.post?.(h);
});
const cam = (f, f0, x, y, z, push = 0.03, len = 60) => { const k = 1 - easeOut(ramp(f, f0, f0 + 6)); return { x, y: y + k * 8, z: z * (1 - k * 0.03) * (1 + push * ramp(f, f0, f0 + len)) }; };
const shake = (c, f, f0, amp = 16, len = 10) => { const k = 1 - ramp(f, f0, f0 + len); return f >= f0 && k > 0 ? { ...c, x: c.x + Math.sin(f * 2.9) * amp * k, y: c.y + Math.cos(f * 3.7) * amp * k } : c; };
const drop = (x, y, k = 1, col = "#8fdcff") => withT(x, y, 0, k, k, () => { S([[0, -15], [9, 2], [0, 11], [-9, 2]], true, 0.7); fill(col); S([[0, -15], [9, 2], [0, 11], [-9, 2]], true, 0.7); stroke("#22405a", 2.5); ell(-3, 2, 2.2, 3.5); fill("#ffffff"); });
const pigSweat = (f, f0) => { if (f < f0) return; [[72, 440, 0], [-118, 470, 9]].forEach(([x, y, d]) => { const u = ((f - f0 + d) % 20) / 20; ctx.globalAlpha = 1 - u * u; drop(x + (x > 0 ? 34 : -30) * u, y - 46 + u * 40 - Math.sin(u * Math.PI) * 26, 1.1); ctx.globalAlpha = 1; }); };
const HREST_R = { to: [262, 448], bend: 1 }, REST_L = { to: [-250, 438], bend: 1 }, REST_R = { to: [255, 440], bend: 1 };
const LYING = { hand: "R", rot: 1.42, k: 0.95 };

// ---------- A [0-54]: "Cerdito... hoy te rompo." ----------
const shotA = (f) => {
  const up = tr(f, [[0, 0], [26, 0], [30, -0.1], [37, 1, "b"], [54, 1.05]]), u = clamp(up);
  const jab = f > 5 && f < 27 ? Math.pow(Math.max(0, Math.sin(((f - 6) / 21) * Math.PI * 3)), 0.7) : 0;
  const L = tr(f, [[0, { to: [-212, 392], bend: 1 }], [27, { to: [-212, 392], bend: 1 }], [36, REST_L]]);
  const q = pose(f, { faceY: lerp(7, 1, u), tilt: lerp(0.035, -0.05, u), hy: -u * 3, look: [0.05, lerp(0.9, 0.62, u)], browL: [lerp(-0.05, -0.32, u), lerp(-0.34, -0.5, u), 0.35], eyeR: 1 + u * 0.06, rest: { w: 25, smile: -0.3 },
    L: { ...L, to: [L.to[0] + jab * 34, L.to[1] + jab * 22], hand: f < 30 ? "point" : undefined, fa: 0.55 }, R: { to: [lerp(285, 280, up), lerp(335, -62, up)], bend: lerp(0.55, -1, u), hand: "fist" } });
  const c = cam(f, 0, 55, 205, 1.13, 0.05, 54); c.z *= 1 + 0.04 * easeOut(ramp(f, 34, 39));
  scene(c, f, q, { pig: { wob: f > 31 ? Math.sin(f * 2.1) * 0.014 : 0 }, hammer: { hand: "R", rot: lerp(0.12, 0.3, up) + (u > 0.9 ? Math.sin(f * 1.9) * 0.018 : 0) }, mid: () => pigSweat(f, 33) });
};

// ---------- B [54-126]: "Veinte años metiéndote una moneda cada día." ----------
const DROPS = [69, 87, 103], UP = [-168, 262], SLOT = [-64, 356];
const shotB = (f) => {
  const keys = [[54, UP]]; DROPS.forEach((t) => keys.push([t - 11, UP], [t - 3, SLOT, "s"], [t, [SLOT[0], SLOT[1] + 6], "l"], [t + 9, UP, "o"]));
  keys.push([109, [-118, 392]], [112, [-108, 428], "i"], [115, [-114, 396], "o"], [118, [-108, 428], "i"], [122, [-116, 400], "o"]);
  const to = tr(f, keys), proud = ease(ramp(f, 104, 110));
  let held = f < DROPS[0], fall = -1; DROPS.forEach((t, i) => { if (f >= t && f < t + 6) fall = f - t; if (i < 2 && f >= t + 9 && f < DROPS[i + 1]) held = true; });
  let sq = 1, pat = 0; DROPS.forEach((t) => { const d = f - t - 3; if (d >= 0) sq -= Math.sin(d * 1.2) * Math.exp(-d / 4) * 0.05; }); [112, 118].forEach((t) => { const d = f - t; if (d >= 0) pat += Math.sin(d * 1.3) * Math.exp(-d / 3) * 0.05; });
  const q = pose(f, { face: lerp(-0.14, 0, proud), faceY: lerp(6, 1, proud), tilt: lerp(0.03, -0.02, proud), look: [lerp(-0.5, 0, proud), lerp(0.78, 0.15, proud)], browL: [0.3, 0.2, 0.6], rest: { w: 25, smile: lerp(0.3, 0.6, proud) },
    L: { to, bend: 1 }, R: HREST_R });
  scene(cam(f, 54, -5, 250, 1.46, 0.045, 72), f, q, { pig: { sq: sq - pat },
    onTable: () => { if (fall >= 0) B.coin(-62, lerp(SLOT[1] + 32, SLOT[1] + 110, fall / 5), 24); }, hammer: LYING,
    post: (h) => { if (held) B.coin(h.L[0] + 3, h.L[1] + 24, 24); DROPS.forEach((t) => { const d = f - t - 3; if (d >= 0 && d < 9) B.sparkle(-62, 392 - d * 5, 20 * (1 - d / 9) + 6, d / 9); }); } });
};

// ---------- C [126-242]: "Sin vacaciones. Sin caprichos. Sin pizza los viernes." ----------
const SIN = [131, 165, 200];
const shotC = (f) => {
  const n = f < SIN[1] ? 1 : f < SIN[2] ? 2 : 3, f0 = [126, SIN[1], SIN[2]][n - 1];
  const c = cam(f, f0, [-12, -8, 0][n - 1], [92, 58, 28][n - 1], [1.5, 1.72, 1.93][n - 1], 0.035, 40);
  let beat = 0; SIN.forEach((t) => { const d = f - t; if (d >= -2 && d < 8) beat = Math.sin(clamp((d + 2) / 10) * Math.PI); });
  const cnt = tr(f, [[126, [-236, 330]], [132, [-214, 182], "b"], [237, [-214, 182]], [242, [-222, 215]]]);
  const sad = tr(f, [[126, 0.3], [160, 0.36], [SIN[1], 0.5, "h"], [196, 0.56], [SIN[2], 0.72, "h"], [236, 0.85]]);
  const look = tr(f, [[126, [0, 0]], [136, [0, 0]], [142, [0.5, -0.55]], [155, [0.45, -0.5]], [161, [0, 0]], [170, [0, 0]], [176, [-0.45, -0.4]], [189, [-0.4, -0.35]], [195, [0, 0.05]], [205, [0, 0.1]], [214, [0.1, 0.5]], [228, [0, 0.45]], [236, [0, 0.1]]]);
  const shk = f > 203 && f < 238 ? Math.sin((f - 204) / 4.6) * 0.13 * Math.sin(ramp(f, 203, 238) * Math.PI) : 0;
  const q = pose(f, { face: shk, tilt: lerp(0, 0.06, ramp(f, 196, 215)), faceY: lerp(0, 3, ramp(f, 196, 215)), look, eyeR: 1 + ramp(f, 198, 212) * 0.1, browL: [sad * 0.9, sad * 0.85, 0.5 + sad * 0.3],
    rest: { w: lerp(24, 20, sad), smile: -sad * 0.75 }, mouthDx: f > 205 ? Math.sin(f * 1.1) * 1.2 : 0, tears: ease(ramp(f, 208, 236)) * 0.4,
    L: { to: [cnt[0], cnt[1] + beat * 14], bend: -1, hand: n }, R: HREST_R });
  scene(c, f, q, { pig: {}, hammer: LYING });
};

// ---------- D [242-341]: "¡Y hoy, por fin, me voy a dar la vuelta al mundo!" and the whip pan to the map ----------
const ROUTE = [[-10, -215], [-120, -90], [-160, 40], [10, -40], [200, -190], [275, 50]].map(([x, y]) => [1080 + x, -150 + y]);
const mapExtras = (f) => {
  const u = ramp(f, 316, 341) * (ROUTE.length - 1), i = Math.min(ROUTE.length - 2, Math.floor(u)), k = ease(u - i), p = [lerp(ROUTE[i][0], ROUTE[i + 1][0], k), lerp(ROUTE[i][1], ROUTE[i + 1][1], k)], a = Math.atan2(ROUTE[i + 1][1] - ROUTE[i][1], ROUTE[i + 1][0] - ROUTE[i][0]);
  withT(p[0], p[1] - 14, a, 1.25, 1.25, () => { P([[-26, -7], [20, -7], [30, 0], [20, 7], [-26, 7]]); fill("#ffffff"); P([[-4, -7], [8, -7], [-8, -30], [-16, -30]]); fill("#ff5a4f"); P([[-4, 7], [8, 7], [-8, 30], [-16, 30]]); fill("#ff5a4f"); P([[-26, -7], [-18, -7], [-28, -20], [-32, -20]]); fill("#ff5a4f"); P([[-26, -7], [20, -7], [30, 0], [20, 7], [-26, 7]]); stroke("#22405a", 2.5); });
  [[760, -430, 0], [1400, -400, 0.3], [1420, 60, 0.6], [760, 30, 0.8], [1300, 330, 0.15], [860, 380, 0.5]].forEach(([x, y, d]) => { const t = (f / 16 + d) % 1; B.sparkle(x, y, 52, t, "#fff6a8"); });
};
const shotD = (f) => {
  const R = tr(f, [[242, { to: [262, 448], bend: 1, rot: 1.42 }], [249, { to: [272, -95], bend: -1, rot: 0.15 }, "b"], [262, { to: [270, -92], bend: -1, rot: 0.12 }], [265, { to: [286, -2], bend: -1, rot: 0.3 }], [270, { to: [272, -108], bend: -1, rot: 0.1 }, "b"],
    [286, { to: [270, -100], bend: -1, rot: 0.14 }], [297, { to: [300, 96], bend: -1, rot: 1.3 }], [307, { to: [294, 100], bend: -1, rot: 1.26 }], [311, { to: [322, 92], bend: -1, rot: 1.36 }, "b"], [341, { to: [322, 92], bend: -1, rot: 1.36 }]]);
  const L = tr(f, [[242, REST_L], [249, { to: [-284, -105], bend: -1 }, "b"], [262, { to: [-282, -100], bend: -1 }], [265, { to: [-292, -8], bend: -1 }], [270, { to: [-284, -116], bend: -1 }, "b"], [286, { to: [-282, -108], bend: -1 }], [299, REST_L], [341, REST_L]]);
  const hop = f >= 246 && f < 296 ? -Math.abs(Math.sin((f - 246) / 3.9)) * 16 * (1 - ramp(f, 284, 296)) : tr(f, [[242, 0], [245, 14], [246, 0]]);
  const turn = ease(ramp(f, 290, 300));
  const q = pose(f, { hop, face: turn * 0.36, tilt: Math.sin(f / 3.9) * 0.03 * (1 - turn), look: [turn * 0.75, -0.15], eyeR: 1.08, browL: [0.95, 0.08, 0.8], rest: { w: 33, open: 0.4, smile: 1, keep: true }, hs: [1 - hop * 0.0012, 1 + hop * 0.0012],
    L: { ...L, to: [L.to[0] + Math.sin(f * 0.8) * 6 * (1 - ramp(f, 286, 299)), L.to[1]], hand: f < 294 ? "open" : undefined }, R: { ...R, hand: "fist" } });
  const pan = ease(ramp(f, 309, 318)), c0 = cam(f, 242, 45, 185, 1.1, 0.04, 60), c = { x: lerp(c0.x, 1085, pan), y: lerp(c0.y, 185, pan), z: lerp(c0.z, 1.12, pan) * (1 + 0.03 * ramp(f, 318, 341)) };
  const draw = (cc) => scene(cc, f, q, { pig: {}, hammer: { hand: "R", rot: R.rot }, post: () => mapExtras(f) });
  const v = (ease(ramp(f + 0.5, 309, 318)) - ease(ramp(f - 0.5, 309, 318))) * 1040;
  if (v > 30) { const n = 6; for (let i = 0; i < n; i++) { ctx.globalAlpha = 1 / (i + 1); draw({ ...c, x: c.x + (i / (n - 1) - 0.5) * v * 0.9 }); } ctx.globalAlpha = 1; } else draw(c);
};

// ---------- E + F [341-434]: "Perdóname, amigo.", the wind-up and the smash ----------
const HIT = 405, NSH = 18;
const SHD = (() => { const r = rng(41), out = []; for (let i = 0; i < NSH; i++) { const a = -Math.PI * (0.12 + 0.76 * ((i + r()) / NSH)), v = 9 + r() * 10; out.push({ x0: PX + Math.cos(a) * 90 + (r() - 0.5) * 60, y0: PY - 110 + Math.sin(a) * 70, vx: Math.cos(a) * v * 0.85, vy: Math.sin(a) * v * 1.25 - 4, yr: 566 + r() * 136, w: (r() - 0.5) * 0.9, r0: r() * TAU, k: 0.72 + r() * 0.5 }); } return out; })();
const shardAt = (i, n) => { const d = SHD[i]; let x = d.x0, y = d.y0, vx = d.vx, vy = d.vy, rot = d.r0, w = d.w, air = true; for (let s = 0; s < n && air; s++) { x += vx; y += vy; vy += 1.45; rot += w; if (vy > 0 && y >= d.yr) { y = d.yr; if (vy > 8) { vy = -vy * 0.26; vx *= 0.45; w *= 0.4; } else air = false; } } return { x, y, rot, air }; };
const NOTE0 = { x: -8, y: 612, rot: -0.08, k: 0.62 }, MAG0 = { x: 196, y: 664, rot: 0.22, k: 0.6 }, HAM0 = { x: 215, y: 700, rot: 1.3 };
const debris = (n, o = {}) => { const un = easeOut(clamp(n / 7)), um = clamp(n / 11), mb = n > 11 ? Math.abs(Math.sin((n - 11) * 0.9)) * Math.exp(-(n - 11) / 3) * 16 : 0; const order = [...Array(NSH).keys()].map((i) => [i, shardAt(i, n)]).sort((a, b) => a[1].y - b[1].y);
  order.filter(([, s]) => !s.air).forEach(([i, s]) => B.shard(i, s.x, s.y, s.rot, SHD[i].k, true));
  if (o.note !== false) B.note(NOTE0.x, lerp(520, NOTE0.y, un), NOTE0.rot * un, NOTE0.k, 0, false);
  if (o.magnet !== false) B.magnet(lerp(40, MAG0.x, um), lerp(500, MAG0.y, um) - Math.sin(um * Math.PI) * 120 - mb, MAG0.rot + (1 - um) * 2.4, MAG0.k);
  order.filter(([, s]) => s.air).forEach(([i, s]) => B.shard(i, s.x, s.y, s.rot, SHD[i].k, false)); };
const shotE = (f) => {
  const st = 0.5 + 0.5 * Math.sin((f - 341) / 5.2), wind = ease(ramp(f, 381, 391));
  const L = tr(f, [[341, { to: [lerp(-122, -50, st), lerp(438, 402, st) - Math.sin(st * Math.PI) * 8], bend: 1 }], [380, { to: [lerp(-122, -50, st), lerp(438, 402, st)], bend: 1 }], [390, { to: [-262, 28], bend: -1 }, "b"], [434, { to: [-258, 40], bend: -1 }]]);
  const R = tr(f, [[341, { to: [285, 335], bend: 0.55, rot: 0.1 }], [381, { to: [285, 335], bend: 0.55, rot: 0.1 }], [384, { to: [290, 350], bend: 0.4, rot: 0.02 }], [393, { to: [292, -70], bend: -1, rot: 0.42 }, "b"], [398, { to: [296, -78], bend: -1, rot: 0.5 }],
    [403, { to: [228, 300], bend: 0.2, rot: -1.62 }, "i"], [HIT, { to: [226, 310], bend: 0.3, rot: -1.66 }], [409, { to: [252, 236], bend: 0.6, rot: -1.25 }, "o"], [419, REST_R], [434, REST_R]]);
  const ham = f < 409 ? { hand: "R", rot: R.rot } : tr(f, [[409, { x: 252, y: 236, rot: -1.25 }], [418, { ...HAM0 }, "i"], [421, { x: 215, y: 690, rot: 1.22 }, "o"], [424, { ...HAM0 }, "i"]]);
  const q = pose(f, { face: -wind * 0.5, faceY: lerp(8, 0, wind), tilt: lerp(0.05, -0.07, wind), look: [lerp(-0.1, 0, wind), lerp(0.92, 0, wind)], blink: wind > 0.4 ? 1 : 0, noBlink: true, browL: [lerp(0.75, -0.25, wind), lerp(0.65, -0.3, wind), 0.6],
    rest: { w: lerp(21, 30, wind), smile: lerp(-0.7, -0.5, wind), open: wind * 0.28, amp: 0.7 }, mouthDx: Math.sin(f * 1.2) * 1.2, tears: lerp(0.28, 0.55, ramp(f, 341, 381)), hs: f >= HIT && f < HIT + 6 ? [1.03, 0.95 + (f - HIT) * 0.008] : undefined,
    L: { ...L, hand: f > 384 ? "open" : undefined, fa: -1.3 }, R: { ...R, hand: f < 409 ? "fist" : undefined } });
  const tremble = f > 381 && f < HIT ? Math.sin(f * 2.6) * 0.008 * (1 + ramp(f, 381, HIT) * 2.4) : 0;
  let c = cam(f, 341, 10, 232, 1.3, 0.05, 60);
  if (f >= 398 && f < 404) c = { ...c, z: c.z * (1 + 0.02 * (f - 398)) };
  scene(c, f, q, { pig: f < HIT ? { wob: tremble, sq: f === 404 ? 0.94 : 1 } : null, hammer: ham,
    mid: () => { if (f < HIT) pigSweat(f, 383); else debris(f - HIT, {}); },
    post: () => { if (f >= HIT) { const d = f - HIT; [[0, 500, 1], [-150, 560, 0.8], [150, 550, 0.85], [-60, 430, 0.7], [90, 420, 0.7]].forEach(([x, y, k], i) => B.dust(x * (1 + d * 0.03), y - d * 2.6, (64 + d * 4.5) * k, clamp(0.95 - d / (12 + i * 1.5))));
      if (d < 5) { ctx.save(); ctx.translate(-10, 420); for (let i = 0; i < 12; i++) { const a = (i / 12) * TAU + 0.2, r0 = 70 + d * 30, r1 = r0 + 90 - d * 10; line(Math.cos(a) * r0, Math.sin(a) * r0 * 0.8, Math.cos(a) * r1, Math.sin(a) * r1 * 0.8, i % 2 ? "#ffffff" : "#ffe066", 14 - d * 2); } ctx.restore(); } } } });
  if (f >= HIT && f < HIT + 3) { ctx.fillStyle = `rgba(255,255,255,${[0.92, 0.5, 0.2][f - HIT]})`; ctx.fillRect(0, 0, W, H); }
};

// ---------- G [434-474]: "¿Una nota?" and the unfolding ----------
const thumbs = (h, y) => { line(h.L[0], h.L[1], h.L[0] + 24, y, K, AW * 0.6); line(h.R[0], h.R[1], h.R[0] - 24, y, K, AW * 0.6); };
const shotG = (f) => {
  const lean = tr(f, [[434, 10], [450, 12], [460, 36, "s"], [472, 6, "s"]]);
  const L = tr(f, [[434, REST_L], [452, REST_L], [461, { to: [-44, 606], bend: 1 }, "s"], [472, { to: [-124, 318], bend: 0.6 }, "b"], [480, { to: [-124, 318], bend: 0.6 }]]);
  const R = tr(f, [[434, REST_R], [458, REST_R], [471, { to: [124, 318], bend: 0.6 }, "b"], [480, { to: [124, 318], bend: 0.6 }]]);
  const got = f >= 461, nt = tr(f, [[461, { x: NOTE0.x, y: NOTE0.y, rot: NOTE0.rot, open: 0 }], [466, { x: -30, y: 470, rot: -0.2, open: 0 }], [472, { x: 0, y: 318, rot: 0, open: 1 }, "s"], [480, { x: 0, y: 318, rot: 0, open: 1 }]]);
  const q = pose(f, { lean, hy: 4, tilt: tr(f, [[434, 0.09], [452, 0.07], [462, 0], [474, 0]]), faceY: tr(f, [[434, 6], [474, 8]]), look: tr(f, [[434, [-0.05, 0.95]], [452, [-0.05, 0.95]], [461, [-0.1, 1]], [472, [0, 0.9]]]), eyeR: tr(f, [[434, 1.2], [452, 1.12], [474, 1.05]]),
    browL: tr(f, [[434, [1.05, 0, 0.9]], [452, [1.0, 0, 0.9]], [470, [0.5, 0, 0.6]]]), browR: tr(f, [[434, [0.3, -0.22, 0.4]], [452, [0.25, -0.2, 0.4]], [470, [0.45, 0, 0.6]]]),
    rest: { w: 13, open: 0.2, round: 1, smile: 0 }, tears: lerp(0.3, 0, ramp(f, 434, 452)), L: { ...L }, R: { ...R } });
  scene(cam(f, 434, 15, 262, 1.25, 0.04, 40), f, q, { mid: () => debris(60, { note: !got }), hammer: HAM0,
    post: (h) => { if (got) { B.note(nt.x, nt.y, nt.rot, NOTE0.k, nt.open, false); if (f >= 470) thumbs(h, nt.y); } } });
};

// ---------- inserts on the table top ----------
const tabletop = (f) => { ctx.fillStyle = vgrad(0, H, [[0, "#c98a45"], [1, "#e6ad63"]]); ctx.fillRect(0, 0, W, H);
  for (let i = 0; i < 17; i++) { const y = 40 + i * 118; quad([-20, y], [300 + (i % 3) * 190, y + 34 - (i % 4) * 20], [W + 20, y + 10]); stroke(alpha("#8a531f", 0.26), 5); }
  ctx.fillStyle = rgrad(W / 2, H / 2, 360, 1250, [[0, "rgba(90,50,16,0)"], [1, "rgba(90,50,16,0.42)"]]); ctx.fillRect(0, 0, W, H); };
const armIn = (x0, y0, cx, cy, x1, y1, fa, n = 3) => { quad([x0, y0], [cx, cy], [x1, y1]); stroke(K, 46); for (let i = 0; i < n; i++) { const a = fa + (i - (n - 1) / 2) * 0.5; line(x1, y1, x1 + Math.cos(a) * 62, y1 + Math.sin(a) * 62, K, 27); } };
// the note read in the hands: lines light up as they are read
const shotNote = (f, f0, zoomLast) => {
  tabletop(f);
  [[0, 130, 250, 0.4, 2.3], [3, 960, 330, 1.9, 2.1], [5, 90, 1650, 2.6, 2.4], [7, 990, 1560, 0.9, 2.2], [2, 870, 1790, 4.1, 2.0], [4, 250, 1820, 5.2, 1.7]].forEach(([i, x, y, r, k]) => B.shard(i, x, y, r, k, true));
  const rd = (a, b) => lerp(0.26, 1, ease(ramp(f, a, b)));
  const hi = [rd(473, 478), rd(492, 498), rd(531, 537), rd(553, 559), rd(588, 594), rd(606, 616)];
  const sway = Math.sin(f / 17) * 0.012, dy = Math.sin(f / 11) * 5;
  if (!zoomLast) { const k = 2.12 * (1 + 0.035 * ramp(f, f0, f0 + 60));
    B.note(540, 930 + dy, -0.025 + sway, k, 1, hi);
    armIn(-40, 1990, 60, 1500, 150, 1250 + dy, -0.9); armIn(1120, 1990, 1020, 1500, 930, 1250 + dy, -2.25);
  } else { const k = 2.42 * (1 + 0.035 * ramp(f, f0, f0 + 29));
    B.note(528, 660 + dy, -0.03 + sway, k, 1, hi);
    armIn(-60, 1990, 0, 1500, 96, 1120 + dy, -0.8); armIn(1140, 1990, 1080, 1500, 990, 1120 + dy, -2.3); }
};
// the magnet among the shards; the hand comes for it
const shotMagnet = (f) => {
  tabletop(f);
  [[1, 170, 420, 0.7, 2.5], [4, 930, 520, 2.3, 2.3], [6, 120, 1380, 1.2, 2.6], [8, 960, 1420, 3.3, 2.4], [0, 560, 1640, 5.0, 2.2], [3, 520, 300, 4.2, 2.0], [5, 900, 1010, 0.3, 1.5], [2, 190, 860, 2.2, 1.4]].forEach(([i, x, y, r, k]) => B.shard(i, x, y, r, k, true));
  const z = 1 + 0.06 * ease(ramp(f, 621, 661)), lift = easeIn(ramp(f, 651, 661)), reach = easeOut(ramp(f, 640, 650));
  withT(540, 940, 0, z, z, () => {
    B.magnet(0, -lift * 900, 0.1 - lift * 0.2, 2.65 * (1 + lift * 0.1));
    [[-300, -230, 0], [300, -210, 0.35], [-280, 200, 0.6], [310, 190, 0.8], [0, -300, 0.5]].forEach(([x, y, d]) => { const t = ((f - 621) / 14 + d) % 1; B.sparkle(x, y - lift * 900, 46, t, "#fff6a8"); });
    if (f >= 640) { const hy = lerp(-1200, -150, reach) - lift * 900; armIn(520, -1300 - lift * 600, 420, hy - 300, 250, hy, 2.2); } });
};

// the smash itself, on the table top: the hammer lands, the pig bursts, and there is only a note and a magnet
const shotSmash = (f) => {
  const n = f - HIT, k = n >= 0 && n < 12 ? 1 - n / 12 : 0, cx = 540, by = 1380, pk = 1.95;
  ctx.save(); ctx.translate(W / 2 + Math.sin(f * 2.9) * 24 * k, H / 2 + Math.cos(f * 3.7) * 24 * k); ctx.scale(1.07, 1.07); ctx.translate(-W / 2, -H / 2);
  tabletop(f);
  if (n < 0) { B.pig(cx, by, pk, { wob: Math.sin(f * 2.6) * 0.03, sq: f === HIT - 1 ? 0.95 : 1 }); [[720, 1010, 0], [330, 1090, 5]].forEach(([x, y, d]) => { const u = ((f + d) % 8) / 8; drop(x + (x > 540 ? 60 : -60) * u, y - 60 * Math.sin(u * Math.PI) + 30 * u, 2.4); }); }
  else {
    const un = easeOut(clamp(n / 6)), um = easeOut(clamp(n / 13));
    B.note(cx - 14, lerp(1160, 1268, un), -0.08 * un, 1.55, 0, false);
    B.magnet(lerp(cx + 40, 842, um), lerp(1160, 1500, um) - Math.sin(um * Math.PI) * 90, 0.22 + (1 - um) * 2.6, 1.3);
    for (let i = 0; i < NSH; i++) { const a = (i / NSH) * TAU + hash(i * 3.7) * 0.5, R = 300 + hash(i * 9.1) * 520, u = easeOut(clamp(n / (11 + hash(i * 5.3) * 9)));
      B.shard(i, cx + Math.cos(a) * (70 + R * u), by - 210 + Math.sin(a) * (60 + R * u * 0.95) - Math.sin(u * Math.PI) * 60, hash(i) * TAU + (0.5 - hash(i * 2.2)) * 7 * u, 1.5 + hash(i * 6.6) * 0.9, u > 0.97); }
    [[0, 0, 1], [-190, 60, 0.8], [190, 50, 0.85], [-80, -120, 0.7], [110, -130, 0.7]].forEach(([x, y, kk], i) => B.dust(cx + x * (1 + n * 0.05), by - 200 + y - n * 4, (130 + n * 10) * kk, clamp(0.95 - n / (10 + i * 1.5))));
    if (n < 5) { ctx.save(); ctx.translate(cx - 30, by - 380); for (let i = 0; i < 14; i++) { const a = (i / 14) * TAU + 0.2, r0 = 150 + n * 70, r1 = r0 + 190 - n * 22; line(Math.cos(a) * r0, Math.sin(a) * r0, Math.cos(a) * r1, Math.sin(a) * r1, i % 2 ? "#ffffff" : "#ffe066", 26 - n * 4); } ctx.restore(); }
  }
  const hk = [[401, { x: 1230, y: -80, rot: -0.7 }], [HIT, { x: 1004, y: 770, rot: -1.6 }, "l"], [HIT + 2, { x: 1008, y: 792, rot: -1.63 }], [HIT + 8, { x: 1280, y: 180, rot: -0.9 }, "o"], [HIT + 11, { x: 1800, y: -500, rot: -0.8 }, "i"]];
  const ham = (g, a) => { ctx.globalAlpha = a; B.hammer(g.x, g.y, g.rot, 2.0); ctx.globalAlpha = 1; };
  if (n < 0) { ham(tr(f - 0.66, hk), 0.22); ham(tr(f - 0.33, hk), 0.4); }
  const g = tr(f, hk); if (f < HIT + 11) { ham(g, 1); quad([g.x + 520, g.y - 900], [g.x + 330, g.y - 140], [g.x, g.y]); stroke(K, 46); ell(g.x, g.y, 34, 34); fill(K); }
  ctx.restore();
  if (n >= 0 && n < 3) { ctx.fillStyle = `rgba(255,255,255,${[0.92, 0.5, 0.2][n]})`; ctx.fillRect(0, 0, W, H); }
};

// ---------- H2 [534-592]: the face while the note sinks in ----------
const shotRead = (f) => {
  const hitF = 552, hit = outBack(ramp(f, hitF, hitF + 5), 2.2), sink = ease(ramp(f, 558, 578)), away = Math.sin(ramp(f, 561, 583) * Math.PI);
  const scan = f < hitF ? ((f - 534) % 9) / 9 : 0;
  const look = f < hitF ? [lerp(-0.55, 0.55, scan), 0.85] : [away * 0.8, lerp(0.85, -0.1, away)];
  const twitch = f > 570 && f < 584 ? Math.max(0, Math.sin((f - 570) * 1.9)) * 0.7 : 0;
  const q = pose(f, { lean: 6, face: away * 0.3, faceY: lerp(7, 2, away), tilt: lerp(0, 0.05, sink), hy: -hit * 5 + sink * 3, hs: [1 - hit * 0.02 * (1 - sink), 1 + hit * 0.03 * (1 - sink)], look, eyeR: lerp(1, 1.26, hit) - sink * 0.16,
    browL: bl([lerp(0.3, 0.1, ramp(f, 540, 550)), lerp(0, -0.2, ramp(f, 540, 550)), 0.5], bl([1.25, 0, 0.95], [0.75, 0.6, 0.7], sink), clamp(hit)),
    browR: bl([lerp(0.3, 0.5, ramp(f, 540, 550)), 0, 0.5], bl([1.25, 0, 0.95], [0.5, 0.45, 0.7], sink), clamp(hit)), blinkL: twitch, noBlink: true,
    rest: { w: lerp(22, 15, clamp(hit)) + sink * 6, round: clamp(hit) * (1 - sink), open: clamp(hit) * (1 - sink) * 0.2, smile: -sink * 0.6 }, mouthDx: sink * Math.sin(f * 1.3) * 1.2, tears: sink * 0.12,
    L: { to: [-124, 392], bend: 0.6 }, R: { to: [124, 392], bend: 0.6 } });
  const c = f < hitF ? cam(f, 534, 0, 44, 1.72, 0.03, 18) : cam(f, hitF, 0, 26, 1.9, 0.035, 40);
  scene(c, f, q, { mid: () => debris(60, { note: false }), hammer: HAM0, post: (h) => { B.note(0, 398, 0, NOTE0.k, 1, false); thumbs(h, 398); } });
};

// ---------- J [661-723]: "Es bonito." ----------
const shotJ = (f) => {
  const up = ease(ramp(f, 686, 696)), grin = ease(ramp(f, 698, 712)), sniff = f >= 706 && f < 716 ? Math.sin(((f - 706) / 10) * Math.PI) : 0;
  const mg = tr(f, [[661, [96, 330]], [668, [84, 300], "b"], [723, [80, 296]]]);
  const q = pose(f, { tilt: 0.04 + grin * 0.03, faceY: lerp(6, 0, up), hy: -sniff * 5, hs: [1 - sniff * 0.012, 1 + sniff * 0.016], look: [lerp(0.22, 0, up), lerp(0.9, 0.05, up)], eyeR: 1.08,
    browL: [0.9 + grin * 0.15, 0.7, 0.8], browR: [0.8 + grin * 0.15, 0.62, 0.8], noBlink: f > 690, rest: { w: lerp(20, 27, grin), smile: lerp(-0.75, 0.62, grin) + Math.sin(f * 1.25) * 0.07, open: 0, amp: 0.6 }, mouthDx: Math.sin(f * 1.4) * 1.5,
    tears: lerp(0.35, 1, ease(ramp(f, 661, 690))), L: REST_L, R: { to: [mg[0] + 70, mg[1]], bend: 1 } });
  scene(cam(f, 661, 8, 62, 1.72, 0.09, 62), f, q, { mid: () => debris(60, { note: true, magnet: false }), hammer: HAM0,
    post: (h) => { B.magnet(h.R[0] - 70, h.R[1] - 8, 0.06 + Math.sin(f / 9) * 0.02, 0.85); line(h.R[0], h.R[1], h.R[0] - 26, h.R[1] - 8, K, AW * 0.6); } });
};

export const SHOTS = [["A", 0], ["B", 54], ["C", 126], ["D", 242], ["E", 341], ["G", 434], ["N1", 474], ["R", 534], ["N2", 592], ["M", 621], ["J", 661]];
export const drawFrame = (f) => {
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.fillStyle = "#27ae9f"; ctx.fillRect(0, 0, W, H);
  if (f < 54) shotA(f); else if (f < 126) shotB(f); else if (f < 242) shotC(f); else if (f < 341) shotD(f); else if (f < 401) shotE(f); else if (f < 434) shotSmash(f); else if (f < 474) shotG(f);
  else if (f < 534) shotNote(f, 474, false); else if (f < 592) shotRead(f); else if (f < 621) shotNote(f, 592, true); else if (f < 661) shotMagnet(f); else shotJ(f);
};
