// "El bocadillo": the timeline, the jumps (from the hill profile) and the continuous camera (whip pans only where time jumps).
import { ZG, S_T, XT, ZT, INRUN, LAND, DIST, GRID, GZ, TREES } from "./hill";
import { JPose, POSE, mixPose } from "./fxs";
import { TOTAL } from "./timing";
export type V3 = [number, number, number];
export type Cam = { pos: V3; look: V3; fov: number; roll: number };
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
export const ramp = (f: number, a: number, b: number) => smooth((f - a) / (b - a));
const L3 = (a: V3, b: V3, t: number): V3 => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
export { TOTAL };
// ---------------------------------------------------------------- the hill
const tab = (T: number[][], x: number, i: number, j: number) => {
  if (x <= T[0][i]) return T[0][j]; const n = T.length; if (x >= T[n - 1][i]) return T[n - 1][j];
  let lo = 0, hi = n - 1; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (T[m][i] <= x) lo = m; else hi = m; }
  const t = (x - T[lo][i]) / (T[hi][i] - T[lo][i]); return lerp(T[lo][j], T[hi][j], t);
};
/** in-run centreline at arclength s: [x, z, slope deg (down)] */
export const inrun = (s: number): [number, number, number] => {
  const x = tab(INRUN, s, 0, 1), z = tab(INRUN, s, 0, 2), x2 = tab(INRUN, s + 0.5, 0, 1), z2 = tab(INRUN, s + 0.5, 0, 2);
  return [x, z, s > 0 ? (Math.atan2(z - z2, x2 - x) * 180) / Math.PI : 0];
};
export const land = (u: number) => tab(LAND, u, 0, 1);
export const landSlope = (u: number) => (Math.atan2(land(u) - land(u + 0.5), 0.5) * 180) / Math.PI;
export const distU = (d: number) => { const ks = Object.keys(DIST).map(Number).sort((a, b) => a - b); return tab(ks.map((k) => [k, DIST[String(k)]]), d, 0, 1); };
/** the terrain height (2 m grid, bilinear) */
export const ground = (x: number, y: number) => {
  const gx = clamp01((x - GRID.x0) / GRID.d / (GRID.nx - 1)) * (GRID.nx - 1), gy = clamp01((y - GRID.y0) / GRID.d / (GRID.ny - 1)) * (GRID.ny - 1);
  const i = Math.min(GRID.nx - 2, Math.floor(gx)), j = Math.min(GRID.ny - 2, Math.floor(gy)), a = gx - i, b = gy - j, Z = (ii: number, jj: number) => GZ[jj * GRID.nx + ii];
  return lerp(lerp(Z(i, j), Z(i + 1, j), a), lerp(Z(i, j + 1), Z(i + 1, j + 1), a), b);
};
export { TREES, XT, ZT, ZG, S_T };
// ---------------------------------------------------------------- the deck (start platform)
export const BAR_S = 0.7;                                   // where the skis sit while the jumper is on the bar
export const SCALE: V3 = [-5.2, -4.42, ZG + 0.19];         // the scale's platform (where the soles go)
export const DIAL: V3 = [-5.2, -4.03, ZG + 2.5];
export const PLATE: V3 = [-8.6, -4.45, ZG + 0.8];          // the middle plate (the sandwich)
// ---------------------------------------------------------------- the jumps
export type Jump = { t0: number; tE: number; tL: number; d: number; len?: number; crash?: boolean; glide?: number; eat?: number };
export const J = {
  hook: { t0: 82, tE: 95, tL: 117, d: 141, glide: 40 } as Jump,       // the hook = Erik's winning jump (seen again at the end)
  t1: { t0: 240, tE: 255, tL: 289, d: 120, glide: 30 } as Jump,        // Timo, normal weight
  t2: { t0: 326, tE: 340, tL: 364, d: 130, glide: 40 } as Jump,        // Timo thin
  e1: { t0: 408, tE: 422, tL: 449, d: 135, glide: 30 } as Jump,        // Erik thin
  t3: { t0: 766, tE: 780, tL: 800, d: 88, len: 0.55, crash: true } as Jump, // Timo bony, short skis: lands at once and falls
  e2: { t0: 884, tE: 898, tL: 922, d: 141, glide: 40, eat: 930 } as Jump, // Erik fed, full skis: wins
};
const hgt = (w: number, d: number) => 3 * (1 - w) * (1 - w * 0.3) + (d > 100 ? 5.2 : 2.6) * 4 * w * (1 - w);
export type JState = { p: V3; pose: JPose; ph: "bar" | "inrun" | "fly" | "land" | "glide" | "crash"; u: number };
/** the jumper at frame f: binding point, pose, phase */
export const jumpAt = (f: number, j: Jump): JState => {
  const len = j.len ?? 1;
  if (f < j.t0) { const [x, z] = inrun(BAR_S); return { p: [x, 0, z], pose: { ...POSE.sitbar, len }, ph: "bar", u: x - XT }; }
  if (f < j.tE) {
    const w = (f - j.t0) / (j.tE - j.t0), s = lerp(BAR_S, S_T, Math.pow(w, 1.7)), [x, z, a] = inrun(s);
    const tuck: JPose = { ...POSE.tuck, R: a - 13, ski: a, len };
    const pose = w < 0.2 ? mixPose({ ...POSE.sitbar, len }, tuck, w / 0.2) : f > j.tE - 3 ? mixPose(tuck, { ...POSE.push, ski: a, len }, (f - (j.tE - 3)) / 3) : tuck;
    return { p: [x, 0, z], pose, ph: "inrun", u: x - XT };
  }
  const uL = distU(j.d);
  if (f < j.tL) {
    const w = (f - j.tE) / (j.tL - j.tE), u = uL * (1 - Math.pow(1 - w, 1.12)), z = land(u) + hgt(u / uL, j.d);
    const fly: JPose = { ...POSE.fly, len, ...(j.crash ? { hands: "flail" as const, expr: "shock" as const, flail: f * 0.9, R: 40 + 8 * Math.sin(f * 0.8), ski: 4 + 10 * Math.sin(f * 0.6) } : {}) };
    const pose = w < 0.25 ? mixPose({ ...POSE.push, len }, fly, w / 0.25) : w > 0.82 && !j.crash ? mixPose(fly, { ...POSE.land, ski: landSlope(u), len }, (w - 0.82) / 0.18) : fly;
    return { p: [XT + u, 0, z], pose, ph: "fly", u };
  }
  if (j.crash) {   // face-plant: slides a few metres, skis everywhere
    const t = f - j.tL, u = uL + 9 * (1 - Math.exp(-t / 6)), z = land(u) + 0.5 * Math.min(1, t / 4);
    return { p: [XT + u, 0, z], pose: { ...POSE.crash, len, ski: landSlope(u) + 30 * Math.exp(-t / 5) * Math.sin(t), flail: t * 0.7, R: 112 - 10 * Math.exp(-t / 4) }, ph: "crash", u };
  }
  const G = j.glide ?? 30, t = f - j.tL, u = uL + 1.1 * G * (1 - Math.exp(-t / G)), z = land(u), sl = landSlope(u);
  const pose: JPose = t < 8 ? { ...POSE.land, ski: sl, len } : mixPose({ ...POSE.land, ski: sl, len }, { ...POSE.glide, ski: sl, len }, (t - 8) / 10);
  if (j.eat && f >= j.eat) { pose.hands = "eat"; pose.expr = "grin"; }
  return { p: [XT + u, 0, z], pose, ph: t < 8 ? "land" : "glide", u };
};
// ---------------------------------------------------------------- thinness (0 normal .. 1 skin and bones)
export const thinT = (f: number) => f < 316 ? 0 : f < 551 ? 0.45 * ramp(f, 318, 336) + 0.45 * ramp(f, 463, 500) : 0.95;
export const thinE = (f: number) => {
  if (f < 124) return lerp(0.9, 0.3, ramp(f, 40, 62));         // the hook: Erik (thin) finishes the sandwich and fills out
  if (f < 400) return 0;
  if (f < 829) return 0.45 * ramp(f, 405, 422) + 0.45 * ramp(f, 463, 500);
  return lerp(0.9, 0.3, ramp(f, 852, 866));
};
// ---------------------------------------------------------------- the camera
const side = (p: V3, dist: number, up: number, lead: number, fov: number, lookUp = 0.7): Cam =>
  ({ pos: [p[0] + lead, p[1] - dist, p[2] + up], look: [p[0] + lead * 0.25, p[1], p[2] + lookUp], fov, roll: 0 });
/** a side camera tracking a jump: tight on the bar, wide in the in-run, ahead of the jumper in flight, close after the landing */
export const jumpCam = (f: number, j: Jump, k = 1): Cam => {
  const r = jumpAt(f, j), p = r.p;
  if (r.ph === "bar") return side(p, 3.4, 1.4, 0.4, 42, 0.55);
  if (r.ph === "inrun") { const w = (f - j.t0) / (j.tE - j.t0); return side(p, lerp(3.4, 9 * k, smooth(w * 1.5)), lerp(1.4, 2.6, w), lerp(0.4, 3, w), lerp(42, 46, w), 0.5); }
  if (r.ph === "fly") { const w = (f - j.tE) / (j.tL - j.tE); return side(p, lerp(9 * k, 7.5 * k, w), lerp(2.6, 1.4, w), lerp(3, 1.8, w), 46, 0.3); }
  if (r.ph === "crash") return side(p, lerp(7.5 * k, 5.6, smooth((f - j.tL) / 10)), 1.5, 1.7, 44, -0.1);
  const t = f - j.tL, s = smooth(t / 14); return side(p, lerp(7.5 * k, 4.6, s), lerp(1.4, 1.0, s), lerp(1.8, 0.5, s), lerp(46, 40, s), 0.9);
};
type Seg = { a: number; cam: (f: number) => Cam; whip?: number };   // whip: the pan direction (+1/-1) of a whip into this segment; none = a smooth 8-frame blend
// standing marks on the deck (front-facing cards) and at the out-run
export const MARK = {
  erikDeck: [-2.55, -2.3, ZG] as V3, timoDeck: [-3.75, -2.1, ZG] as V3,
  tableJ: [-7.85, -4.75, ZG] as V3, cook: [-8.85, -3.85, ZG] as V3, judge: [-5.95, -4.55, ZG] as V3,
};
export const OUTU = 236;                                      // the out-run spot where both stand
export const outP = (dx: number): V3 => [XT + OUTU + dx, 0, land(OUTU + dx)];
const tableCam = (f: number, a: number): Cam => {
  const t = (f - a) / 40;
  return { pos: [lerp(-8.0, -8.45, t), lerp(-9.0, -8.4, t), ZG + lerp(1.6, 1.5, t)], look: [-8.28, -4.35, ZG + 1.1], fov: 46, roll: 0 };
};
const scaleCam = (f: number, a: number, close = 0): Cam => {
  const t = clamp01((f - a) / 60);
  return { pos: [lerp(-5.1, -5.4, t), lerp(-8.6, -8.0, t) + 1.2 * close, ZG + 1.6], look: [-5.3, -4.3, ZG + 1.45 + 0.1 * close], fov: lerp(53, 44, close), roll: 0 };
};
export const SEGS: Seg[] = [
  // 0 hook: Erik on the bar munching, pushes off, the camera rides along to the landing
  { a: 0, cam: (f) => { const c = jumpCam(f, J.hook); if (f < 70) { const t = f / 70; c.pos = [c.pos[0] - 0.3 + 0.5 * t, c.pos[1] + 0.6 - 0.4 * t, c.pos[2] + 0.05]; c.fov = 38 + 4 * t; } return c; } },
  // 1 names: both on the deck
  { a: 124, whip: 1, cam: (f) => { const t = (f - 124) / 110;
      return { pos: [lerp(-2.7, -3.6, smooth(t)), lerp(-7.4, -6.9, t), ZG + 1.55], look: [-3.15, -2.2, ZG + 1.15], fov: lerp(46, 38, smooth(t)), roll: 0 }; } },
  // 2 Timo's first jump
  { a: 234, whip: -1, cam: (f) => jumpCam(f, J.t1) },
  // 3 Timo stops eating (the snack table)
  { a: 306, whip: 1, cam: (f) => tableCam(f, 306) },
  // 4 Timo, thinner, flies further (from mid-flight)
  { a: 345, whip: -1, cam: (f) => jumpCam(f, J.t2) },
  // 5 Erik stops eating too
  { a: 396, whip: 1, cam: (f) => tableCam(f, 396) },
  // 6 Erik, thinner, flies even further
  { a: 427, whip: -1, cam: (f) => jumpCam(f, J.e1) },
  // 7 the out-run: both getting thinner and thinner
  { a: 457, whip: 1, cam: (f) => { const t = (f - 457) / 50, c = outP(0);
      return { pos: [c[0] + lerp(1.5, 0.8, t), c[1] - lerp(6.4, 4.6, smooth(t)), c[2] + 1.45], look: [c[0], c[1] - 0.2, c[2] + 1.1], fov: 46, roll: 0 }; } },
  // 8 "Espera... ¿y el bocadillo?" the sandwich on its plate
  { a: 506, whip: 1, cam: (f) => { const t = (f - 506) / 44;
      return { pos: [lerp(-8.0, -8.35, smooth(t)), lerp(-6.6, -5.9, smooth(t)), ZG + lerp(1.5, 1.25, smooth(t))], look: [PLATE[0], PLATE[1], PLATE[2] + 0.12], fov: 42, roll: 0 }; } },
  // 9 "Verás:" the scale; Timo weighed, the skis cut
  { a: 552, cam: (f) => scaleCam(f, 552, ramp(f, 730, 745) - ramp(f, 755, 763)) },
  // 10 Timo's short jump: lands at once and falls
  { a: 783, whip: -1, cam: (f) => jumpCam(f, J.t3, 0.8) },
  // 11 Erik eats the sandwich at the table, walks onto the scale
  { a: 828, whip: 1, cam: (f) => { const a = tableCam(f, 828), b = scaleCam(f, 862, 0), t = ramp(f, 857, 868); return { pos: L3(a.pos, b.pos, t), look: L3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: 0 }; } },
  // 12 Erik's winning jump (from mid-flight), then munching on the out-run
  { a: 905, whip: -1, cam: (f) => jumpCam(f, J.e2) },
];
/** the camera at frame f: segments, smooth blends where a segment starts without a whip, whip pans where time jumps */
export const camAt = (f: number): Cam => {
  let i = 0; for (let k = 0; k < SEGS.length; k++) if (f >= SEGS[k].a) i = k;
  const S = SEGS[i]; let c = S.cam(f);
  if (i > 0 && S.whip === undefined && f < S.a + 8) { const p = SEGS[i - 1].cam(f), t = smooth((f - S.a) / 8); c = { pos: L3(p.pos, c.pos, t), look: L3(p.look, c.look, t), fov: lerp(p.fov, c.fov, t), roll: 0 }; }
  // whip pans: the last 4 frames before a whip swing out, the first 5 after swing in from the other side
  const whipTurn = (cam: Cam, a: number): Cam => {
    const dx = cam.look[0] - cam.pos[0], dy = cam.look[1] - cam.pos[1];
    return { ...cam, look: [cam.pos[0] + dx * Math.cos(a) - dy * Math.sin(a), cam.pos[1] + dx * Math.sin(a) + dy * Math.cos(a), cam.look[2] + 0.2 * Math.abs(a) * Math.hypot(dx, dy)], roll: cam.roll + 0.18 * a };
  };
  const nx = SEGS[i + 1];
  if (nx && nx.whip !== undefined && f >= nx.a - 4) { const u = (f - (nx.a - 4)) / 4; c = whipTurn(c, -nx.whip * 1.2 * u * u); }
  if (S.whip !== undefined && f < S.a + 5) { const u = 1 - (f - S.a) / 5; c = whipTurn(c, S.whip * 1.2 * u * u); }
  const gz = ground(c.pos[0], c.pos[1]) + 1.2; if (c.pos[2] < gz) c = { ...c, pos: [c.pos[0], c.pos[1], gz] };   // never below the ground
  return c;
};
export const shotAt = (f: number) => { let i = 0; for (let k = 0; k < SEGS.length; k++) if (f >= SEGS[k].a) i = k; return { id: i, set: "salto" }; };
export const SHOTS = SEGS.map((s, i) => ({ id: i, a: s.a }));
