// "Laponia": the timeline, the ski runs down the lane and the camera of every shot (whip pans where time or place jumps).
import { GRID, GZ, LANE } from "./geo";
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
export const ZV = -105;
// ---------------------------------------------------------------- the ground and the lane
export const ground = (x: number, y: number) => {
  const gx = clamp01((x - GRID.x0) / GRID.d / (GRID.nx - 1)) * (GRID.nx - 1), gy = clamp01((y - GRID.y0) / GRID.d / (GRID.ny - 1)) * (GRID.ny - 1);
  const i = Math.min(GRID.nx - 2, Math.floor(gx)), j = Math.min(GRID.ny - 2, Math.floor(gy)), a = gx - i, b = gy - j, Z = (ii: number, jj: number) => GZ[jj * GRID.nx + ii];
  return lerp(lerp(Z(i, j), Z(i + 1, j), a), lerp(Z(i, j + 1), Z(i + 1, j + 1), a), b);
};
export const laneY = (x: number) => {
  if (x <= LANE[0][0]) return LANE[0][1]; const n = LANE.length; if (x >= LANE[n - 1][0]) return LANE[n - 1][1];
  const k = Math.floor((x - LANE[0][0]) / (LANE[1][0] - LANE[0][0])), t = (x - LANE[k][0]) / (LANE[k + 1][0] - LANE[k][0]); return lerp(LANE[k][1], LANE[k + 1][1], t);
};
/** the slope under (x, y) along +X in degrees (+ = going down to the right) */
export const slopeAt = (x: number, y: number) => (Math.atan2(ground(x - 0.6, y) - ground(x + 0.6, y), 1.2) * 180) / Math.PI;
// ---------------------------------------------------------------- skiers
export type Ski = { p: V3; pose: JPose };
/** a skier on the snow at (x, y), pose from a base, leaning into the slope */
export const onSnow = (x: number, y: number, base: JPose, lift = 0): Ski => {
  const a = slopeAt(x, y), z = ground(x, y) + 0.03 + lift;
  return { p: [x, y, z], pose: { ...base, ski: a, R: base.R + 0.55 * a } };
};
/** the hook: Fritz, a soldier on skis for the first time, out of control down the lower lane; flies off a roll and plants head first */
export const FR_HIT = 48;
export const fritzHook = (f: number): Ski & { x: number } => {
  const xa = 150 + 0.9 * Math.min(f, 40) + 0.006 * Math.min(f, 40) ** 2;
  if (f < 40) {
    const s = onSnow(xa, laneY(xa) - 1, { ...POSE.wobble, R: -14 + 12 * Math.sin(f * 0.5), legA: [30 + 14 * Math.sin(f * 0.6), 20, -16 - 14 * Math.sin(f * 0.6), 10], flail: f * 0.7 });
    return { ...s, x: xa };
  }
  const t = Math.min(1, (f - 40) / (FR_HIT - 40)), x = xa + 1.38 * (FR_HIT - 40) * t, y = laneY(x) - 1;
  if (f < FR_HIT) {
    const pose = mixPose({ ...POSE.wobble, flail: f * 0.9 }, { ...POSE.crash, flail: f * 0.9 }, t); pose.R = lerp(-10, 172, t); pose.ski = lerp(-15, 30, t);
    return { p: [x, y, ground(x, y) + 0.3 + 2.0 * Math.sin(Math.PI * t)], pose, x };
  }
  const k = f - FR_HIT, kick = Math.sin(k * 0.55) * (1 - 0.6 * ramp(f, 70, 110));
  return { p: [x, y, ground(x, y) + 0.62 - 0.12 * ramp(f, FR_HIT, FR_HIT + 3)], pose: { ...POSE.buried, legA: [8 + 22 * kick, 30, -10 - 22 * kick, 40], ski: 8 * kick, vee: 30 }, x };
};
/** Aki's run down the middle of the lane (L3) */
export const akiRun = (f: number): Ski => {
  const x = 70 + 0.82 * (f - 380), air = f > 428 && f < 446 ? 1.3 * Math.sin((Math.PI * (f - 428)) / 18) : 0;
  const s = onSnow(x, laneY(x), { ...POSE.schuss, expr: f > 426 ? "laugh" : "grin" }, air);
  if (air > 0) { s.pose.ski = lerp(s.pose.ski, 5, air / 1.3); s.pose.legA = [70, 110, 74, 112]; s.pose.expr = "laugh"; }
  return s;
};
/** Aki through the camp past the sausage tent (L4) */
export const SAUS = { x: 252, y: -8, grab: 482 };
export const akiCamp = (f: number): Ski => {
  const x = 243 + 0.28 * (f - 451), y = SAUS.y - 2.4;
  const reach = ramp(f, 470, 480) * (1 - ramp(f, 484, 490));
  return onSnow(x, y, { ...POSE.cruise, expr: f < SAUS.grab ? "grin" : "laugh", hands: reach > 0.3 ? "up" : "front", poles: f < SAUS.grab ? 30 : undefined });
};
/** Aki gone into the trees east of the camp */
export const akiForest = (f: number): Ski => {
  const x = 290 + 0.34 * (f - 517); return onSnow(x, -30, { ...POSE.cruise, expr: "laugh", hands: "front" });
};
/** the night descent: four white skiers one after another */
export const nightRun = (f: number, k: number, x0: number, v: number, dy: number): Ski => {
  const x = x0 + v * (f - 610) - 2.4 * k; return onSnow(x, laneY(x) + dy, { ...POSE.schuss, expr: "grin" });
};
/** Fritz again: bold down the lower lane, then into the camp at full speed and into his own truck */
export const FR2_HIT = 872;
export const TRUCK_X = 264.75;
export const fritz2 = (f: number): Ski & { hit: boolean } => {
  if (f < 852) { const x = 182 + 0.8 * (f - 808); return { ...onSnow(x, laneY(x) - 1, { ...POSE.schuss, expr: f < 846 ? "grin" : "nervous" }), hit: false }; }
  const x = Math.min(TRUCK_X - 0.35, 238 + 1.62 * (f - 855)), s = onSnow(x, -2.0, { ...POSE.wobble, R: -16 + 6 * Math.sin(f * 0.8), flail: f * 0.9, expr: "shock" });
  return { ...s, hit: f >= FR2_HIT };
};
/** the soldiers trudging down the lane at the end (sunk to the knees) */
export const SINK = 0.48;
export const marchX = (f: number, k: number) => 206 + 0.035 * (f - 885) - 1.45 * k;
/** the Finns overtaking them */
export const finnEnd = (f: number, k: number): Ski => {
  const xs = 210.0 + 0.8 * (3 - k), x0 = 172 - 3.6 * k, tk = 962 + (xs - 4 - x0) / 0.95;   // fly past the soldiers, then glide to a stop just below them
  const x = f < tk ? x0 + 0.95 * (f - 962) : xs - 4 + 4 * (1 - Math.exp(-(f - tk) / 4.2));
  const base: JPose = k === 0 ? { ...POSE.cruise, hands: "eat", poles: undefined, expr: "laugh" } : { ...POSE.cruise, hands: k % 2 ? "up" : "front", poles: k % 2 ? undefined : 30, expr: "laugh" };
  return onSnow(x, laneY(x) + 1.6, base);
};
// ---------------------------------------------------------------- places
export const HIDE = { aki: [-9.1, 0.25, 0] as V3, g1: [-9.25, 4.55, 0] as V3, g2: [-8.05, 1.7, 0] as V3, g3: [-10.55, 1.0, 0] as V3, fire: [-10, 2.5, 0] as V3 };
export const CAMP = { off: [259.7, -23.5, ZV] as V3, s1: [258.4, -21.7, ZV] as V3, s2: [257.4, -19.9, ZV] as V3, cook: [255.6, -6.5, ZV] as V3 };
export const TENT = { off: [260.4, -25.0, ZV] as V3, s1: [260.0, -23.5, ZV] as V3, skis: [261.35, -25.45, ZV] as V3 };
export const GATE = { g1: [241.6, -4.2, ZV] as V3, g3: [241.3, -2.6, ZV] as V3, g2: [241.7, -1.0, ZV] as V3, off: [243.4, -3.5, ZV] as V3 };
export const GATE_N = { g1: [238.6, -6.2, ZV] as V3, g2: [238.9, 2.1, ZV] as V3 };
export const SPOT_TOWER: V3 = [245.8, 15.8, ZV + 8.1];
// ---------------------------------------------------------------- the camera
const side = (p: V3, dist: number, up: number, lead: number, fov: number, lookUp = 0.7, ly?: number): Cam => {
  const y = ly ?? laneY(p[0]), gz = ground(p[0] + lead, y - dist);
  return { pos: [p[0] + lead, y - dist, Math.max(gz + 1.1, p[2] + up)], look: [p[0] + lead * 0.3, y, p[2] + lookUp], fov, roll: 0 };
};
type Seg = { a: number; set: "laponia" | "laponia_n"; cam: (f: number) => Cam; whip?: number };
export const SEGS: Seg[] = [
  // 0 hook: Fritz out of control on the lower lane, flies off a roll and plants head first
  { a: 0, set: "laponia", cam: (f) => {
    const x = fritzHook(Math.min(f, FR_HIT)).x, y = laneY(x) - 1, p: V3 = [x, y, ground(x, y)];
    return side(p, lerp(5.0, 4.0, ramp(f, FR_HIT, FR_HIT + 8)), 1.35, lerp(0.45, 0.2, ramp(f, 38, FR_HIT + 6)), 46, 0.8, y); } },
  // 1 "y le toca pelear en Laponia": crane up and back from the buried Fritz to the camp in the valley
  { a: 57, set: "laponia", cam: (f) => {
    const x = fritzHook(60).x, y = laneY(x) - 1, gz = ground(x, y), w = smooth((f - 57) / 46);
    return { pos: L3([x + 0.2, y - 4.0, gz + 1.35], [x - 5, y - 4.6, ground(x - 5, y - 4.6) + 2.4], w), look: L3([x, y, gz + 0.8], [x + 10, y + 0.5, ground(x + 10, y) + 0.2], w), fov: lerp(46, 50, w), roll: 0 }; } },
  // 2 "Laponia, 1944": over the camp, looking back up at the mountain
  { a: 119, set: "laponia", whip: 1, cam: (f) => { const w = smooth((f - 119) / 64);
    return { pos: L3([301, -47, ZV + 13], [291, -40, ZV + 4], w), look: L3([238, -2, ZV + 34], [258, -8, ZV + 2], w), fov: 54, roll: 0 }; } },
  // 3 "Abajo, los nazis con sus camiones": by the trucks
  { a: 183, set: "laponia", cam: (f) => { const w = smooth((f - 183) / 59);
    return { pos: [lerp(256.9, 257.5, w), lerp(-28.9, -28.2, w), ZV + 1.6], look: [259.5, -22.3, ZV + 1.1], fov: 48, roll: 0 }; } },
  // 4 "Arriba, Aki y los guerrilleros finlandeses": the hideout on the ridge
  { a: 242, set: "laponia", whip: -1, cam: (f) => { const w = ramp(f, 266, 286);
    return { pos: [lerp(-9.0, -9.3, w), lerp(-2.4, -5.6, w), lerp(1.45, 1.25, w)], look: [lerp(-9.1, -9.3, w), lerp(1.2, 2.0, w), lerp(1.15, 1.3, w)], fov: lerp(52, 56, w), roll: 0 }; } },
  // 5 "si vas a pie por la nieve, te hundes": a soldier wading by the camp
  { a: 308, set: "laponia", whip: 1, cam: (f) => { const x = 231 + 0.05 * (f - 308);
    return { pos: [x + 0.5, lerp(-26.6, -26.0, smooth((f - 308) / 70)), ZV + lerp(1.25, 1.0, ramp(f, 330, 372))], look: [x + 0.1, -22, ZV + lerp(0.85, 0.6, ramp(f, 330, 372))], fov: 44, roll: 0 }; } },
  // 6 "pero si vas en esquís...": tracking Aki down the steep lane
  { a: 380, set: "laponia", whip: -1, cam: (f) => { const s = akiRun(f); const p: V3 = [s.p[0], s.p[1], ground(s.p[0], s.p[1])]; return side(p, 5.0, 1.25, 1.3, 48, 0.8); } },
  // 7 "Aki baja, les roba las salchichas": the sausage tent
  { a: 451, set: "laponia", whip: 1, cam: (f) => { const ax = Math.max(247.6, Math.min(255.4, akiCamp(f).p[0] + 0.3));
    return { pos: [ax, -16.4, ZV + 1.6], look: [ax + 0.2, -8.6, ZV + 1.35], fov: 50, roll: 0 }; } },
  // 8 "y desaparece en el bosque": the forest at the camp's east edge
  { a: 517, set: "laponia", whip: 1, cam: (f) => { const ax = Math.min(299.2, akiForest(f).p[0] - 0.4);
    return { pos: [ax, -36.6, ZV + 1.6], look: [ax + 1.0, -30, ZV + 1.3], fov: 50, roll: 0 }; } },
  // 9 "Los nazis ponen guardias": the gate in the log fence, from the bottom of the lane
  { a: 554, set: "laponia", whip: -1, cam: (f) => { const w = smooth((f - 554) / 56);
    return { pos: [lerp(235.6, 236.4, w), -2.8, ground(236, -2.8) + 1.6], look: [242, -2.4, ZV + 1.15], fov: 50, roll: 0 }; } },
  // 10 "y los finlandeses bajan de noche, vestidos de blanco": night, tracking the white skiers under the aurora
  { a: 610, set: "laponia_n", whip: 1, cam: (f) => { const x = 192 + 0.78 * (f - 610) - 3.0 + 0.06 * (f - 610), y = laneY(x), gz = ground(x, y - 6.0);
    return { pos: [x, y - 6.0, gz + 1.35], look: [x + 0.4, y, ground(x, y) + 1.25], fov: 56, roll: 0 }; } },
  // 11 "Ponen focos... y bajan tan rápido que ni los ven": night at the gate, the searchlight sweeping
  { a: 668, set: "laponia_n", whip: -1, cam: (f) => { const w = smooth((f - 668) / 67);
    return { pos: [lerp(233.6, 234.2, w), lerp(-10.4, -9.8, w), ground(234, -10) + 1.7], look: [240.2, -0.8, ZV + 2.5], fov: 54, roll: 0 }; } },
  // 12 "Espera... ¿y por qué los nazis no se ponen esquís?": the officer and a pair of skis (crash zoom)
  { a: 738, set: "laponia", whip: 1, cam: (f) => { const z = ramp(f, 738, 744), w = smooth((f - 744) / 60);
    return { pos: [lerp(258.4, 258.8, w), lerp(-30.6, -30.2, w), ZV + 1.6], look: [260.5, -25.2, ZV + 1.2], fov: lerp(lerp(64, 40, z), 43, w), roll: 0 }; } },
  // 13 "Verás: bajar es fácil": Fritz, bold, down the lower lane
  { a: 808, set: "laponia", whip: -1, cam: (f) => { const s = fritz2(f); const p: V3 = [s.p[0], s.p[1], ground(s.p[0], s.p[1])]; return side(p, 4.8, 1.25, 1.2, 48, 0.8, laneY(s.p[0]) - 1); } },
  // 14 "Lo difícil es frenar": into the camp and into his own truck
  { a: 852, set: "laponia", whip: 1, cam: (f) => { const fx = Math.min(TRUCK_X - 0.6, 238 + 1.62 * Math.max(0, f - 855)), w = ramp(f, FR2_HIT, FR2_HIT + 6);
    return { pos: [lerp(Math.max(236.5, fx - 2.2), 261.2, w), lerp(-12.4, -5.6, w), ZV + 1.55], look: [lerp(Math.max(237.5, fx + 0.4), 264.6, w), -2.1, ZV + 1.25], fov: 50, roll: 0 }; } },
  // 15 "Y al final, los nazis se van de Laponia... andando. Y los finlandeses detrás... cuesta abajo."
  { a: 885, set: "laponia", whip: -1, cam: (f) => {
    const x = marchX(f, 2), y = laneY(x), gz = ground(x, y), w = ramp(f, 960, 1010), e = ramp(f, 1000, 1040);
    const lx = lerp(x + lerp(0.2, 1.8, w), 211.4, e), px = lerp(x + lerp(0.4, 2.6, w), 211.5, e), yy = laneY(lx), d = lerp(lerp(4.4, 5.4, w), 5.1, e);
    return { pos: [px, yy - d, ground(px, yy - d) + 0.95], look: [lx, yy + 0.9, ground(lx, yy) + lerp(1.35, 1.5, e)], fov: lerp(lerp(46, 54, w), 58, e), roll: 0 }; } },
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
  const gz = ground(c.pos[0], c.pos[1]) + 0.9; if (c.pos[2] < gz) c = { ...c, pos: [c.pos[0], c.pos[1], gz] };   // never below the ground
  return c;
};
export const shotAt = (f: number) => { let i = 0; for (let k = 0; k < SEGS.length; k++) if (f >= SEGS[k].a) i = k; return { id: i, set: SEGS[i].set }; };
export const SHOTS = SEGS.map((s, i) => ({ id: i, a: s.a }));
