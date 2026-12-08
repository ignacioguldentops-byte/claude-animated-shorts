// "El traje de su padre": the timeline, the jumps (from the hill profile) and the continuous camera (whip pans only where time jumps).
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
export const distU = (d: number) => { const ks = Object.keys(DIST).map(Number).sort((a, b) => a - b), top = ks[ks.length - 1];
  return d > top ? DIST[String(top)] + 0.82 * (d - top) : tab(ks.map((k) => [k, DIST[String(k)]]), d, 0, 1); };
/** the terrain height (2 m grid, bilinear) */
export const ground = (x: number, y: number) => {
  const gx = clamp01((x - GRID.x0) / GRID.d / (GRID.nx - 1)) * (GRID.nx - 1), gy = clamp01((y - GRID.y0) / GRID.d / (GRID.ny - 1)) * (GRID.ny - 1);
  const i = Math.min(GRID.nx - 2, Math.floor(gx)), j = Math.min(GRID.ny - 2, Math.floor(gy)), a = gx - i, b = gy - j, Z = (ii: number, jj: number) => GZ[jj * GRID.nx + ii];
  return lerp(lerp(Z(i, j), Z(i + 1, j), a), lerp(Z(i, j + 1), Z(i + 1, j + 1), a), b);
};
export { TREES, XT, ZT, ZG, S_T };
// ---------------------------------------------------------------- the deck (start platform)
export const BAR_S = 0.7;                                   // where the skis sit while the jumper is on the bar
// ---------------------------------------------------------------- the jumps
export type Jump = { t0: number; tE: number; tL: number; d: number; len?: number; crash?: boolean; glide?: number };
export const J = {
  hook: { t0: 18, tE: 30, tL: 100, d: 185, glide: 40 } as Jump,       // the hook: Lars in his father's suit; at the take-off it blows up like a balloon
  b1: { t0: 198, tE: 210, tL: 266, d: 125, glide: 30 } as Jump,        // Bruno, a bit loose: "hace de ala"
  b2: { t0: 316, tE: 328, tL: 343, d: 138, glide: 30 } as Jump,        // Bruno, suit made bigger
  l1: { t0: 410, tE: 422, tL: 448, d: 150, glide: 30 } as Jump,        // Lars in his father's suit
  l2: { t0: 698, tE: 710, tL: 734, d: 185, glide: 40 } as Jump,        // Lars, the biggest suit: flies like never before
};
const hgt = (w: number, d: number) => 3 * (1 - w) * (1 - w * 0.3) + (d > 160 ? 9 : d > 100 ? 5.2 : 2.6) * 4 * w * (1 - w);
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
    const fly: JPose = { ...POSE.fly, len, flap: f * 0.9 };
    const pose = w < 0.25 ? mixPose({ ...POSE.push, len }, fly, w / 0.25) : w > 0.82 ? mixPose(fly, { ...POSE.land, ski: landSlope(u), len }, (w - 0.82) / 0.18) : fly;
    pose.flap = f * 0.9;
    return { p: [XT + u, 0, z], pose, ph: "fly", u };
  }
  const G = j.glide ?? 30, t = f - j.tL, u = uL + 1.1 * G * (1 - Math.exp(-t / G)), z = land(u), sl = landSlope(u);
  const pose: JPose = t < 8 ? { ...POSE.land, ski: sl, len } : mixPose({ ...POSE.land, ski: sl, len }, { ...POSE.glide, ski: sl, len }, (t - 8) / 10);
  pose.flap = f * 0.5;
  return { p: [XT + u, 0, z], pose, ph: t < 8 ? "land" : "glide", u };
};
// ---------------------------------------------------------------- the hook: the father's suit blows up into a balloon and the boy rises
export const B_T0 = 30;
const outBk = (x: number) => { const u = clamp01(x); const c = 1.70158; return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2; };
export const balloonAt = (f: number) => {
  const p0 = jumpAt(B_T0, J.hook).p, t = Math.max(0, f - B_T0) / 30, k = 0.15 + 0.85 * outBk((f - B_T0) / 12);
  const p: V3 = [p0[0] + 7.5 * t + 1.5 * t * t, p0[1], p0[2] + 0.3 * t + 2.2 * t * t];
  const c: V3 = [p[0], p[1], p[2] + (130 + 0.93 * (300 + 520 * k)) * 0.00216];
  return { p, k, c };
};
const balloonCam = (f: number): Cam => {
  const { c } = balloonAt(f), w = smooth((f - B_T0) / 18), D = lerp(8.2, 9.2, w);
  return { pos: [c[0] - lerp(1.0, 2.4, w), c[1] - D, c[2] + lerp(0.9, -1.9, w)], look: [c[0] + 0.3, c[1], c[2] + lerp(0.35, 0.45, w)], fov: 46, roll: 0 };
};
// ---------------------------------------------------------------- how big the suits are (0 fitted .. 1 the father's .. 1.6 a tent)
export const bagL = (f: number) => f < 83 ? 1 : f < 394 ? 0 : f < 461 ? 1 : f < 519 ? 1 + 0.3 * ramp(f, 468, 474) + 0.3 * ramp(f, 496, 502) : 1.6;
export const bagB = (f: number) => f < 191 ? 0 : f < 318 ? 0.35 : f < 461 ? 0.35 + 0.45 * ramp(f, 318, 324) : 0.8 + 0.4 * ramp(f, 482, 488) + 0.4 * ramp(f, 508, 514);
// ---------------------------------------------------------------- the camera
const side = (p: V3, dist: number, up: number, lead: number, fov: number, lookUp = 0.7): Cam =>
  ({ pos: [p[0] + lead, p[1] - dist, p[2] + up], look: [p[0] + lead * 0.25, p[1], p[2] + lookUp], fov, roll: 0 });
/** a side camera tracking a jump: tight on the bar, wide in the in-run, ahead of the jumper in flight, close after the landing */
export const jumpCam = (f: number, j: Jump, k = 1): Cam => {
  const r = jumpAt(f, j), p = r.p;
  if (r.ph === "bar") return side(p, 3.4, 1.4, 0.4, 42, 0.55);
  if (r.ph === "inrun") { const w = (f - j.t0) / (j.tE - j.t0); return side(p, lerp(3.4, 9 * k, smooth(w * 1.5)), lerp(1.4, 2.6, w), lerp(0.4, 3, w), lerp(42, 46, w), 0.5); }
  if (r.ph === "fly") { const w = (f - j.tE) / (j.tL - j.tE); return side(p, lerp(9 * k, 7.5 * k, w), lerp(2.6, 1.4, w), lerp(3, 1.8, w), 46, 0.3); }
  const t = f - j.tL, s = smooth(t / 14); return side(p, lerp(7.5 * k, 4.6, s), lerp(1.4, 1.0, s), lerp(1.8, 0.5, s), lerp(46, 40, s), 0.9);
};
type Seg = { a: number; cam: (f: number) => Cam; whip?: number };   // whip: the pan direction (+1/-1) of a whip into this segment; none = a smooth 8-frame blend
// standing marks on the deck (front-facing cards) and at the out-run / the control cabin
export const MARK = {
  larsDeck: [-2.55, -2.3, ZG] as V3, brunoDeck: [-3.75, -2.1, ZG] as V3,
  tableJ: [-7.85, -4.75, ZG] as V3,
  papa: [-5.25, -2.4, ZG] as V3, larsPapa: [-4.15, -2.3, ZG] as V3,
};
export const OUTU = 236;                                      // the out-run spot (the control cabin is just behind it)
export const outP = (dx: number): V3 => [XT + OUTU + dx, 0, land(OUTU + dx)];
export const CX = XT + OUTU + 1.6;                            // the cabin's centre (x); its front wall at y 2.8
const gAt = (x: number, y: number) => ground(x, y);
export const CAB = {
  spot: [CX - 0.25, 1.95, 0] as V3, juez: [CX + 0.85, 1.75, 0] as V3, abuela: [CX - 1.3, 1.8, 0] as V3, lamp: [CX - 1.25, 2.6, 2.55] as V3,
};
for (const k of ["spot", "juez", "abuela"] as const) CAB[k][2] = gAt(CAB[k][0], CAB[k][1]);
CAB.lamp[2] += gAt(CAB.lamp[0], 2.8);
const tableCam = (f: number, a: number): Cam => {
  const t = (f - a) / 40;
  return { pos: [lerp(-7.8, -8.2, t), lerp(-9.0, -8.4, t), ZG + lerp(1.6, 1.5, t)], look: [-8.08, -4.35, ZG + 1.1], fov: 48, roll: 0 };
};
/** a camera on the control cabin: centred on x, d metres in front of the measuring spot */
const cabCam = (x: number, d: number, fov: number, up = 1.45, lookZ = 1.22, side = 0.38): Cam => {
  fov *= 0.9;
  const z = CAB.spot[2]; return { pos: [x + side * d, CAB.spot[1] - d, z + up], look: [x, CAB.spot[1] + 0.3, z + lookZ], fov, roll: 0 };
};
export const SEGS: Seg[] = [
  // 0 hook: Lars on the bar in his father's huge suit, pushes off, the suit fills like a sail
  { a: 0, cam: (f) => {
    const hc = (g: number) => { const c = jumpCam(g, J.hook, 0.7); if (g < 18) { const t = g / 18; c.pos = [c.pos[0] - 0.3 + 0.5 * t, c.pos[1] + 0.6 - 0.4 * t, c.pos[2] + 0.05]; c.fov = 40 + 2 * t; } return c; };
    if (f < B_T0) return hc(f);
    return balloonCam(f); } },
  // 1 names: both on the deck
  { a: 83, whip: 1, cam: (f) => { const t = (f - 83) / 108;
      return { pos: [lerp(-2.7, -3.6, smooth(t)), lerp(-7.4, -6.9, t), ZG + 1.55], look: [-3.15, -2.2, ZG + 1.15], fov: lerp(48, 43, smooth(t)), roll: 0 }; } },
  // 2 Bruno's first jump: a loose suit catches the air
  { a: 191, whip: -1, cam: (f) => jumpCam(f, J.b1) },
  // 3 Bruno sews his suit bigger
  { a: 293, whip: 1, cam: (f) => tableCam(f, 293) },
  // 4 Bruno flies further (from mid-flight)
  { a: 331, whip: -1, cam: (f) => jumpCam(f, J.b2) },
  // 5 Lars and his father on the deck: the suit changes hands
  { a: 352, whip: 1, cam: (f) => { const t = (f - 352) / 76;
      return { pos: [lerp(-4.15, -4.6, smooth(t)), lerp(-7.6, -7.1, smooth(t)), ZG + 1.6], look: [-4.62, -2.35, ZG + 1.2], fov: 47, roll: 0 }; } },
  // 6 Lars flies even further
  { a: 428, whip: -1, cam: (f) => jumpCam(f, J.l1) },
  // 7 the out-run: the suits get bigger and bigger
  { a: 461, whip: 1, cam: (f) => { const t = (f - 461) / 58, c = outP(0);
      return { pos: [c[0] + lerp(1.2, 0.6, t), c[1] - lerp(6.6, 5.0, smooth(t)), c[2] + 1.5], look: [c[0], c[1] + 0.3, c[2] + 1.15], fov: 46, roll: 0 }; } },
  // 8 "Espera...": the controller by the cabin, frozen
  { a: 519, whip: 1, cam: (f) => { const t = smooth((f - 519) / 60); return cabCam(lerp(CX + 0.7, CX + 0.6, t), lerp(6.6, 5.6, t), 44); } },
  // 9 "Verás:": a jumper measured at the cabin
  { a: 581, cam: (f) => cabCam(lerp(CX + 0.6, CX + 0.3, smooth((f - 581) / 30)), lerp(5.6, 5.9, smooth((f - 581) / 120)), 44) },
  // 10 Lars flies like never before
  { a: 710, whip: -1, cam: (f) => jumpCam(f, J.l2) },
  // 11 measured: out!
  { a: 746, whip: 1, cam: (f) => cabCam(CX + 0.15, lerp(6.4, 5.9, smooth((f - 746) / 30)), 44) },
  // 12 Bruno, in a shrunk suit, wins; the camera opens on his grandmother
  { a: 781, whip: 1, cam: (f) => { const w = ramp(f, 810, 830); return cabCam(lerp(CX + 0.3, CX - 0.84, w), lerp(5.4, 5.9, w), 44, 1.45, 1.22, lerp(0.38, 0.2, w)); } },
];
/** the camera at frame f: segments, smooth blends where a segment starts without a whip, whip pans where time jumps */
export const camAt = (f: number): Cam => {
  let i = 0; for (let k = 0; k < SEGS.length; k++) if (f >= SEGS[k].a) i = k;
  const S = SEGS[i]; let c = S.cam(f);
  if (i > 0 && S.whip === undefined && f < S.a + 8) { const p = SEGS[i - 1].cam(f), t = smooth((f - S.a) / 8); c = { pos: L3(p.pos, c.pos, t), look: L3(p.look, c.look, t), fov: lerp(p.fov, c.fov, t), roll: 0 }; }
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
