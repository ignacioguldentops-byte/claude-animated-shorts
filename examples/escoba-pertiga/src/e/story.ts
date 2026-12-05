// "La escoba" (an invented story): timeline, sets and cameras. Blender coordinates: Z up, metres.
// noche.blend: the night stadium, zone V (pole vault, y = 100: box at (0, 99.2), bar at y 100, z 4.90, mat y 100..105.5 top 0.85,
//   officials' table at (4.3, 97.6), the judge at (4.3, 96.7)) and zone P (podium, y = 200: top step x +-1.5, top 0.6).
// pueblo.blend: the village, zone A (street, y ~ 0), zone B (the orchard wall along x at y = 100), zone C (the patio, facade at y = 203).
import { TOTAL as T_ } from "./timing";
import { figPts, P2, Expr } from "./toon";
import { PACO, PACOK } from "./cast";
import { polePt, sagFor } from "./fx8";
export const FPS = 30;
export const TOTAL = T_;
export type V3 = [number, number, number];
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const u = clamp01(x); return u * u * u * (u * (u * 6 - 15) + 10); };
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const lerp3 = (a: V3, b: V3, t: number): V3 => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
export const ramp = (f: number, a: number, b: number) => clamp01((f - a) / (b - a));

export type SetId = "noche" | "pueblo";
export type ShotDef = { id: number; a: number; b: number; set: SetId };
const SH: [number, number, SetId][] = [[0, 34, "noche"], [34, 64, "noche"], [64, 92, "noche"], [92, 121, "noche"],
  [121, 156, "pueblo"], [156, 190, "pueblo"], [190, 245, "pueblo"], [245, 280, "pueblo"],
  [280, 318, "noche"], [318, 342, "noche"], [342, 368, "noche"], [368, 395, "noche"], [395, 410, "noche"], [410, 423, "noche"], [423, 446, "noche"],
  [446, 460, "noche"], [460, 474, "noche"], [474, 490, "noche"], [490, 535, "noche"], [535, 577, "noche"], [577, 612, "noche"], [612, 655, "noche"],
  [655, 698, "noche"], [698, 730, "noche"], [730, 770, "noche"], [770, 803, "noche"], [803, 834, "noche"], [834, 855, "noche"],
  [855, 898, "pueblo"], [898, 945, "pueblo"], [945, -1, "pueblo"]];
export const SHOTS: ShotDef[] = SH.map(([a, b, set], i) => ({ id: i + 1, a, b: b < 0 ? TOTAL : b, set }));
//  1 night, the podium: Paco alone, arms up        2 the gold medal; "?"                3 "Si:" Toni leaps onto the top step
//  4 two golds, two friends                         5 two boys run down the village street  6 a village of three streets
//  7 the boy vaults the orchard wall with the broom 8 the grandmother finds the broom gone
//  9 twenty years later: the Olympic final         10 Paco chalks his hands             11 Toni     12 the bar: 6,00
// 13 Paco clears it   14 Toni clears it           15 6,10: both look up, nervous       16 Paco knocks it off    17 Toni too
// 18 both on the mat: a tie                        19 the judge: a jump-off              20 jump after jump after jump...
// 21 Toni raises a finger                          22 "...and if we both keep it?"      23 Wait... is that allowed?
// 24 "Verás:" the rulebook slams open              25 the jump-off crossed out = two golds   26 their faces light up
// 27 the handshake    28 two golds on the podium, fireworks    29 the village watches on TV
// 30 the grandmother: "who gives me back my broom?"            31 the champions hand back the broom, bent like a pole
export const shotAt = (f: number) => SHOTS.find((s) => f >= s.a && f < s.b) ?? SHOTS[SHOTS.length - 1];

// ---------------- beats (frames, from voice/words_B.txt) ----------------
export const W = {
  si: 4, robas: 13, escoba0: 26, abuela0: 43, puedes: 58, ganar: 67, oro: 80, olimpico: 85, odos: 103, amigo: 107,
  paco: 121, toni: 131, pueblo: 158, tres: 171, calles: 178,
  saltaban: 202, tapia: 217, huerto: 230, escoba: 253, abuela: 267,
  veinte: 280, despues: 297, final: 315, olimpica: 323, pertiga: 354,
  seis: 368, metros: 377, losdos: 395, pasan: 409, seis2: 423, diez: 431, losdos2: 446, fallan: 458, empate: 474,
  juez: 495, propone: 502, desempate: 519, saltar: 538, falle: 566,
  pero: 577, toni2: 584, pregunta: 595, quedamos: 627, dos: 643, espera: 655, puede: 683,
  veras: 698, renuncian: 730, desempate2: 748, oro2: 771, dos2: 793, dan: 807, mano: 817, dos3: 834, oros: 840,
  pueblo2: 865, abuela2: 882, pregunto: 899, cosa: 918, quien: 931, devuelve: 942, escoba2: 955,
};
/** pole plant frames of the vaults (u = 15..30 of each is shown), the boy's plant */
export const JUMP = { paco: 380, toni: 394, pacoF: 428, toniF: 442, kid: 216 };

// ---------------- cameras ----------------
export type Cam = { pos: V3; look: V3; fov: number; roll: number };
type Key = { f: number; pos: V3; look: V3; fov?: number; roll?: number; e?: "s" | "o" | "cut"; d?: number };
const outE = (x: number) => { const u = clamp01(x); return 1 - (1 - u) ** 3.2; };
const path = (keys: Key[], f: number, creep = 0.0016): Cam => {
  let i = 0; while (i + 1 < keys.length && f >= keys[i + 1].f - (keys[i + 1].e === "cut" ? 0 : keys[i + 1].d ?? 14)) i++;
  const k = keys[i];
  let pos = k.pos, look = k.look, fov = k.fov ?? 45, roll = k.roll ?? 0;
  if (i > 0 && k.e !== "cut" && f < k.f) {
    const p = keys[i - 1], d = k.d ?? 14, t = (f - (k.f - d)) / d, e = k.e === "s" ? smooth(t) : outE(t);
    const hold0 = Math.max(0, (k.f - d) - p.f), z0 = 1 - Math.min(0.12, hold0 * creep);
    const pp = lerp3(p.look, p.pos, z0);
    pos = lerp3(pp, k.pos, e); look = lerp3(p.look, k.look, e); fov = lerp(p.fov ?? 45, fov, e); roll = lerp(p.roll ?? 0, roll, e);
    return { pos, look, fov, roll };
  }
  const hold = Math.max(0, f - k.f), z = 1 - Math.min(0.12, hold * creep);
  pos = lerp3(look, pos, z);
  return { pos, look, fov, roll };
};
export const KICKS: number[] = [W.escoba0, W.oro, W.amigo, W.toni, W.tres, W.escoba, W.abuela, W.veinte, W.pertiga, W.seis, W.seis2, W.fallan, W.empate, W.desempate, W.quedamos, W.dos,
  W.veras, W.desempate2, W.oro2, W.dos2, W.mano, W.dos3, W.pueblo2, W.quien, W.escoba2];
const kick = (f: number) => { for (const k of KICKS) { const d = f - k; if (d >= 0 && d < 7) return (d % 2 ? -1 : 1) * 0.035 * (1 - d / 7); } return 0; };

// ---------------- fixed places ----------------
export const PB = 100, PC = 200;                       // y of the pole vault and podium zones
/** the pole vault, as a pure function of the frame: hands H (null after the release), centre C, roll r, pole tip and grip, bend,
 *  arms ("front" while carrying, "up" from the plant), phase. Runway along +y at x = 0; tp = plant frame; k = time scale. */
export type Ph = "wait" | "run" | "swing" | "over" | "fall" | "lie";
export type Vault = { C: V3; ph: Ph; tip: P2; grip: P2; sag: number; hip: P2; th: number; hands: [P2, P2]; facing: 1 | -1;
  legs?: "run"; phase?: number; legA?: [number, number, number, number]; expr: Expr };
export const BOX: V3 = [0, 99.2, 0];
const FP = figPts(PACO, { seed: 3, facing: 1 }), SU_ = 0.00216;
const LH = (FP.hip[1] - FP.sh[1][1]) * SU_ + FP.arm * SU_ * 0.97;   // hip -> hands, arms straight overhead
const PL = 4.4, BY = 99.2, DG = Math.PI / 180;
/** Catmull-Rom through keys [u, v1, v2, ...] */
const cr = (K: number[][], u: number): number[] => {
  let i = 0; while (i + 2 < K.length && u >= K[i + 1][0]) i++;
  const t = clamp01((u - K[i][0]) / (K[i + 1][0] - K[i][0])), P0 = K[Math.max(0, i - 1)], P1 = K[i], P2_ = K[i + 1], P3 = K[Math.min(K.length - 1, i + 2)];
  return P1.map((_, j) => j === 0 ? u : 0.5 * (2 * P1[j] + (-P0[j] + P2_[j]) * t + (2 * P0[j] - 5 * P1[j] + 4 * P2_[j] - P3[j]) * t * t + (-P0[j] + 3 * P1[j] - 3 * P2_[j] + P3[j]) * t * t * t));
};
const dirA = (a: number): P2 => [Math.cos(a), Math.sin(a)];
// the swing on the pole: [u, chord angle (deg), chord (m), body angle hip->neck (deg), thighL, kneeL, thighR, kneeR]
const SWING = [[0, 22, 4.37, 95, -15, 15, 65, 95], [4, 30, 3.95, 108, 15, 35, 70, 90], [8, 41, 3.45, 140, 70, 80, 95, 95], [11, 50, 3.3, 172, 110, 90, 118, 90],
  [15, 62, 3.55, 218, 75, 40, 82, 45], [19, 76, 4.05, 256, 18, 6, 24, 8], [23, 87, 4.36, 272, 0, 0, 4, 0], [26, 92, 4.4, 280, 0, 0, 0, 0]];
// over the bar after the turn: [u, hip y, hip z, body angle, thigh, knee]
const OVER = [[23, 98.94, 5.2, 272, 0, 0], [25.5, 99.3, 5.45, 252, 15, 0], [28, 99.85, 5.52, 222, 48, 10], [30.5, 100.35, 5.42, 198, 72, 15], [32, 100.6, 5.25, 188, 80, 20], [34, 100.8, 4.9, 182, 82, 24]];
const gripOf = (a: number, c: number): P2 => [BY - c * Math.cos(a * DG), c * Math.sin(a * DG)];
const swingAt = (u: number) => { const v = cr(SWING, u), G = gripOf(v[1], v[2]), d = dirA(v[3] * DG);
  return { v, G, hip: [G[0] - LH * d[0], G[1] - LH * d[1]] as P2, th: v[3] * DG, sag: sagFor(PL, v[2]) }; };
/** the pole vault as a pure function of the frame (runway along +y at x = 0, drawn in that plane); tp = take-off frame, k = time scale */
export const vault = (f: number, tp: number, k = 1, fail = false): Vault => {
  const u = (f - tp) / k, low = fail ? 0.62 * smooth(ramp(u, 22, 27)) : 0;   // a failed jump: the hips stay low and hit the bar
  const mk = (o: Omit<Vault, "C">): Vault => { const d = dirA(o.th); return { ...o, C: [0, o.hip[0] + 0.25 * d[0], o.hip[1] + 0.25 * d[1]] }; };
  const raised = (hip: P2, th: number, fc: number, ang = 35): [P2, P2] => {   // arms up and back, free of the pole
    const d = dirA(th), r: P2 = [Math.sin(th), -Math.cos(th)], bk: P2 = [-fc * r[0], -fc * r[1]], N: P2 = [hip[0] + 0.42 * d[0], hip[1] + 0.42 * d[1]];
    const w = (a: number): P2 => { const c = Math.cos(a * DG), s = Math.sin(a * DG); return [N[0] + 0.5 * (c * d[0] + s * bk[0]), N[1] + 0.5 * (c * d[1] + s * bk[1])]; };
    return [w(ang + 12), w(ang - 6)];
  };
  if (u < 0) {   // the run with the pole, then the plant
    const s = clamp01((u + 14) / 14), phase = f / (5 * k);
    const Fr = figPts(PACO, { seed: 3, facing: 1, legs: "run", phase }), zr = (Fr.sole - Fr.hip[1]) * SU_;
    const S0 = swingAt(0), w = smooth(ramp(u, -5, 0));
    const hip: P2 = [lerp(92, S0.hip[0], s), lerp(zr, S0.hip[1], w)];
    const a = lerp(48, 16, smooth(ramp(u, -14, -5))) * DG, cg: P2 = [hip[0] - 0.18, hip[1] + 0.14];
    const ctip: P2 = [cg[0] + PL * Math.cos(a), cg[1] + PL * Math.sin(a)];
    const grip: P2 = [lerp(cg[0], S0.G[0], w), lerp(cg[1], S0.G[1], w)], tip: P2 = [lerp(ctip[0], BY, w), lerp(ctip[1], 0, w)];
    const c = Math.hypot(grip[0] - tip[0], grip[1] - tip[1]), sag = sagFor(PL, Math.min(PL, c)) * smooth(ramp(u, -1.5, 0)), low = polePt(tip, grip, sag, 1 - 0.6 / PL);
    const th = lerp(84, 95, w) * DG, take = u > -2;
    return mk({ ph: u < -14 ? "wait" : "run", tip, grip, sag, hip, th, hands: [grip, low], facing: 1, expr: "stern",
      ...(take ? { legA: [lerp(10, -15, ramp(u, -2, 0)), 15, lerp(40, 65, ramp(u, -2, 0)), 95] as [number, number, number, number] } : { legs: "run" as const, phase }) });
  }
  if (u < 23) {  // the swing: the pole bends, the vaulter rocks back, turns upside down
    const S = swingAt(u), low = polePt([BY, 0], S.G, S.sag, 1 - 0.55 / PL), v = S.v;
    return mk({ ph: "swing", tip: [BY, 0], grip: S.G, sag: S.sag, hip: S.hip, th: S.th, hands: [S.G, low], facing: 1, expr: u < 9 ? "stern" : "nervous",
      legA: [v[4], v[5], v[6], v[7]] });
  }
  // the pole, released at the top, falls back onto the runway
  const b = (93 + 87 * ramp(u, 23, 40) ** 2) * DG, grip: P2 = [BY + PL * Math.cos(b), Math.max(0.04, PL * Math.sin(b))], tip: P2 = [BY, 0];
  if (u < 32) {  // over the bar: hips first, the legs fold down the far side, the arms go up
    const v = cr(OVER, u), hip: P2 = [v[1], v[2] - low], th = v[3] * DG, w = smooth(ramp(u, 23, 25.5));
    const S = swingAt(Math.min(u, 26)), rs = raised(hip, th, -1);
    const hands: [P2, P2] = [[lerp(S.G[0], rs[0][0], w), lerp(S.G[1], rs[0][1], w)], [lerp(S.G[0], rs[1][0], w), lerp(S.G[1], rs[1][1], w)]];
    return mk({ ph: "over", tip, grip, sag: 0, hip, th, hands, facing: -1, expr: fail ? "shock" : "grin", legA: [v[4], v[5], v[4] + 6, v[5] + 4] });
  }
  if (u < 42) {  // the fall onto the mat
    const s = (u - 32) / 10, v = cr(OVER, 32), z0 = v[2] - low, hip: P2 = [lerp(100.6, 101.5, s), z0 - (z0 - 1.05) * s * s], th = lerp(188, 150, smooth(s)) * DG;
    return mk({ ph: "fall", tip, grip, sag: 0, hip, th, hands: raised(hip, th, -1, 50), facing: -1, expr: "shock", legA: [lerp(80, 45, s), lerp(20, 30, s), lerp(86, 50, s), lerp(24, 36, s)] });
  }
  const bo = u < 50 ? 0.12 * Math.abs(Math.sin(((u - 42) / 8) * Math.PI)) * (1 - (u - 42) / 8) : 0;
  const hip: P2 = [101.55, 1.03 + bo], th = 172 * DG;
  return mk({ ph: "lie", tip, grip, sag: 0, hip, th, hands: [[hip[0] - 0.35, hip[1] + 0.95], [hip[0] - 0.05, hip[1] + 0.98]], facing: 1, expr: fail ? "pained" : "laugh", legA: [85, 35, 100, 45] });
};

// ---------------- the boy's broom vault over the orchard wall (pueblo zone B: the wall along x at y = 100)
export const WALL = { tipY: 99.45, top: 1.75 };   // the wall: y 99.75..100.25, 1.42 m + a tiled coping to 1.75 m
const FK = figPts(PACOK, { seed: 11, facing: 1 }), LHK = (FK.hip[1] - FK.sh[1][1]) * SU_ + FK.arm * SU_ * 0.97, ZK = (FK.sole - FK.hip[1]) * SU_, LB = 1.75;
const PHI0 = 180 - Math.asin(Math.min(1, (ZK + 0.1 + 0.996 * LHK) / LB)) / DG;
// the swing: [u, grip angle from +y (deg), body angle (deg), thighL, kneeL, thighR, kneeR]
const KSW = [[0, PHI0, 95, -15, 15, 60, 90], [3, PHI0 - 18, 125, 40, 70, 80, 90], [6, 110, 200, 100, 90, 110, 90], [9, 92, 262, 20, 15, 25, 15], [11, 84, 272, 5, 5, 8, 5]];
const kGrip = (phi: number): P2 => [WALL.tipY + LB * Math.cos(phi * DG), LB * Math.sin(phi * DG)];
const kSwing = (u: number) => { const v = cr(KSW, u), G = kGrip(v[1]), d = dirA(v[2] * DG); return { v, G, hip: [G[0] - LHK * d[0], G[1] - LHK * d[1]] as P2 }; };
const K11 = kSwing(11).hip;
// over the wall and down: [u, hip y, hip z, body angle, thigh, knee]
const KOV = [[11, K11[0], K11[1], 272, 5, 5], [13, 100.15, K11[1] + 0.08, 225, 45, 10], [15, 100.6, K11[1] - 0.15, 185, 80, 30], [17, 100.85, 1.35, 140, 60, 40], [19.5, 101.05, ZK + 1.25, 100, 20, 30], [21, 101.1, ZK + 1.1, 92, 0, 0]];   // he lands on a raised bed behind the wall: his head shows over it
export type KidV = { tip: P2; grip: P2; hip: P2; th: number; hands: [P2, P2]; facing: 1 | -1; legs?: "run"; phase?: number; legA?: [number, number, number, number]; expr: Expr };
const raisedK = (hip: P2, th: number, fc: number, L: number, ang = 35): [P2, P2] => {
  const d = dirA(th), r: P2 = [Math.sin(th), -Math.cos(th)], bk: P2 = [-fc * r[0], -fc * r[1]], N: P2 = [hip[0] + L * 0.8 * d[0], hip[1] + L * 0.8 * d[1]];
  const w = (a: number): P2 => { const c = Math.cos(a * DG), s = Math.sin(a * DG); return [N[0] + L * (c * d[0] + s * bk[0]), N[1] + L * (c * d[1] + s * bk[1])]; };
  return [w(ang + 12), w(ang - 6)];
};
export const kidVault = (f: number, t0: number): KidV => {
  const u = f - t0;
  if (u < 0) {
    const s = clamp01((u + 26) / 26), phase = f / 4.5, w = smooth(ramp(u, -4, 0)), S0 = kSwing(0);
    const Fr = figPts(PACOK, { seed: 11, facing: 1, legs: "run", phase }), zr = (Fr.sole - Fr.hip[1]) * SU_;
    const hip: P2 = [lerp(95.95, S0.hip[0], s), lerp(zr, S0.hip[1], w)];
    const cg: P2 = [hip[0] + 0.12, hip[1] + 0.42], a = -12 * DG, ctip: P2 = [cg[0] + LB * Math.cos(a), cg[1] + LB * Math.sin(a)];
    const grip: P2 = [lerp(cg[0], S0.G[0], w), lerp(cg[1], S0.G[1], w)], tip: P2 = [lerp(ctip[0], WALL.tipY, w), lerp(ctip[1], 0, w)];
    const low: P2 = [lerp(grip[0], tip[0], 0.3), lerp(grip[1], tip[1], 0.3)];
    return { tip, grip, hip, th: lerp(86, 95, w) * DG, hands: [grip, low], facing: 1, expr: "grin", ...(u > -2 ? { legA: [-15, 15, 60, 90] as [number, number, number, number] } : { legs: "run" as const, phase }) };
  }
  if (u < 11) { const S = kSwing(u), v = S.v, low: P2 = [lerp(S.G[0], WALL.tipY, 0.22), lerp(S.G[1], 0, 0.22)];
    return { tip: [WALL.tipY, 0], grip: S.G, hip: S.hip, th: v[2] * DG, hands: [S.G, low], facing: 1, expr: "laugh", legA: [v[3], v[4], v[5], v[6]] }; }
  const phi = lerp(84, 80, smooth(ramp(u, 11, 16))), grip = kGrip(phi), tip: P2 = [WALL.tipY, 0];
  const v = cr(KOV, Math.min(u, 21)), hip: P2 = [v[1], v[2] + (u > 21 ? 0.14 * Math.abs(Math.sin((u - 21) / 3)) : 0)], th = v[3] * DG, w = smooth(ramp(u, 11, 13));
  const rs = raisedK(hip, th, -1, LHK * 0.6), G0 = kGrip(84);
  const hands: [P2, P2] = [[lerp(G0[0], rs[0][0], w), lerp(G0[1], rs[0][1], w)], [lerp(G0[0], rs[1][0], w), lerp(G0[1], rs[1][1], w)]];
  return { tip, grip, hip, th, hands, facing: -1, expr: u < 19 ? "laugh" : "grin", legA: [v[4], v[5], v[4] + 6, v[5] + 4] };
};

export const SAFE = 1.12;
/** the side camera that follows a pole vault */
const vcam = (f: number, tp: number, fail: boolean): Cam => {
  let cy0 = 0, cz0 = 0; for (let j = -4; j <= 4; j++) { const c = vault(f + j, tp, 1, fail).C; cy0 += c[1] / 9; cz0 += c[2] / 9; }
  const cy = Math.max(93.4, Math.min(101.6, cy0)), cz = Math.min(cz0, 5.0), py = Math.min(cy, 99.2) - 3.6;
  return { pos: [5.0, py, 1.3 + 0.45 * cz], look: [0.2, cy + 0.6, 0.5 + 0.78 * cz], fov: lerp(40, 46, smooth((cz - 1) / 2.5)), roll: 0 };
};
export const camAt = (id: number, f: number): Cam => {
  let cam: Cam;
  switch (id) {
    // ---- the hook, the night podium
    case 1: cam = path([{ f: 0, pos: [1.2, 188.5, 6.8], look: [0, 200.5, 1.7], fov: 50 }, { f: 32, d: 30, e: "s", pos: [0.3, 196.6, 1.9], look: [0, 200.5, 1.8], fov: 46 }], f); break;
    case 2: cam = path([{ f: 34, pos: [0.2, 197.95, 2.0], look: [0, 200.5, 1.95], fov: 46 }, { f: W.abuela0 + 1, d: 5, pos: [0.12, 198.25, 2.05], look: [0, 200.5, 2.0], fov: 45 }], f); break;
    case 3: cam = path([{ f: 64, pos: [0.1, 197.0, 1.95], look: [0.1, 200.5, 1.85], fov: 50 }], f, 0.002); break;
    case 4: cam = path([{ f: 92, pos: [0, 197.35, 2.0], look: [0, 200.5, 1.98], fov: 48 }, { f: W.amigo + 1, d: 5, pos: [0, 197.6, 2.02], look: [0, 200.5, 2.0], fov: 47 }], f); break;
    // ---- the village
    case 5: cam = path([{ f: 121, pos: [1.9, -1.2, 1.1], look: [-2.0, 0.8, 1.0], fov: 52 }, { f: 154, d: 33, e: "s", pos: [1.9, 2.0, 1.1], look: [-2.0, 3.8, 1.0], fov: 52 }], f); break;
    case 6: cam = path([{ f: 156, pos: [0, -14, 11], look: [0, 14, 0], fov: 55 }, { f: 188, d: 32, e: "s", pos: [0, -11, 8.6], look: [0, 14, 0.6], fov: 54 }], f); break;
    case 7: cam = path([{ f: 190, pos: [3.6, 96.8, 1.25], look: [0, 97.9, 0.95], fov: 50 }, { f: JUMP.kid + 6, d: 18, e: "s", pos: [3.7, 97.7, 1.6], look: [0, 99.5, 1.65], fov: 56 }, { f: JUMP.kid + 22, d: 12, e: "s", pos: [3.7, 98.6, 1.6], look: [0, 100.6, 1.65], fov: 54 }], f); break;
    case 8: cam = path([{ f: 245, pos: [-0.8, 201.2, 1.05], look: [-0.8, 203, 0.95], fov: 60 }, { f: W.abuela + 1, d: 5, pos: [0.3, 199.2, 1.45], look: [0.4, 201.4, 1.38], fov: 48 }], f); break;
    // ---- twenty years later, the night stadium
    case 9: cam = path([{ f: 280, pos: [-3, 84, 8], look: [0, 100, 3], fov: 60 }, { f: 316, d: 36, e: "s", pos: [-1.2, 88.5, 4.2], look: [0, 100, 2.6], fov: 56 }], f); break;
    case 10: cam = path([{ f: 318, pos: [0.25, 91.7, 1.6], look: [-0.35, 94, 1.52], fov: 44 }], f, 0.002); break;
    case 11: cam = path([{ f: 342, pos: [-0.25, 91.7, 1.6], look: [0.35, 94, 1.52], fov: 44 }, { f: W.pertiga + 1, d: 5, pos: [-0.2, 91.95, 1.62], look: [0.35, 94, 1.55], fov: 44 }], f); break;
    case 12: cam = path([{ f: 368, pos: [0.55, 94.0, 1.7], look: [0, 100, 3.4], fov: 52 }, { f: W.metros + 1, d: 5, pos: [0.5, 94.6, 1.8], look: [0, 100, 3.6], fov: 50 }], f); break;
    case 13: cam = vcam(f, JUMP.paco, false); break;
    case 14: cam = vcam(f, JUMP.toni, false); break;
    case 15: cam = path([{ f: 423, pos: [0.15, 94.1, 1.3], look: [0, 98, 2.35], fov: 56 }, { f: W.diez + 1, d: 5, pos: [0.12, 94.35, 1.32], look: [0, 98, 2.4], fov: 55 }], f); break;
    case 16: cam = vcam(f, JUMP.pacoF, true); break;
    case 17: cam = vcam(f, JUMP.toniF, true); break;
    case 18: cam = path([{ f: 474, pos: [0.1, 97.6, 1.7], look: [-0.1, 101, 1.55], fov: 46 }], f, 0.002); break;
    case 19: cam = path([{ f: 490, pos: [3.95, 94.4, 1.6], look: [4.3, 96.7, 1.6], fov: 44 }, { f: W.desempate + 1, d: 5, pos: [4.0, 94.65, 1.62], look: [4.3, 96.7, 1.62], fov: 44 }], f); break;
    case 20: cam = path([{ f: 535, pos: [0.04, 92.1, 1.62], look: [-0.06, 95.4, 1.6], fov: 46 }, { f: W.falle + 1, d: 5, pos: [0.02, 92.35, 1.62], look: [-0.06, 95.4, 1.6], fov: 46 }], f); break;
    case 21: cam = path([{ f: 577, pos: [3.05, 94.35, 1.6], look: [3.5, 96.55, 1.58], fov: 40 }], f, 0.002); break;
    case 22: cam = path([{ f: 612, pos: [3.86, 93.35, 1.62], look: [3.86, 96.6, 1.62], fov: 46 }, { f: W.dos + 1, d: 5, pos: [3.86, 93.6, 1.64], look: [3.86, 96.6, 1.64], fov: 46 }], f); break;
    case 23: cam = path([{ f: 655, pos: [4.2, 94.6, 1.65], look: [4.3, 96.7, 1.62], fov: 44 }, { f: 697, d: 40, e: "s", pos: [4.26, 95.2, 1.66], look: [4.3, 96.7, 1.64], fov: 42 }], f); break;
    case 24: cam = path([{ f: 698, pos: [4.15, 94.8, 1.5], look: [4.3, 96.3, 1.35], fov: 44 }], f, 0.002); break;
    case 25: cam = path([{ f: 730, pos: [4.2, 94.75, 1.45], look: [4.3, 96.2, 1.3], fov: 44 }, { f: W.oro2 - 2, d: 5, pos: [4.22, 94.9, 1.45], look: [4.3, 96.2, 1.32], fov: 43 }], f); break;
    case 26: cam = path([{ f: 770, pos: [0.06, 92.1, 1.62], look: [-0.04, 95.4, 1.62], fov: 46 }, { f: W.dos2 + 1, d: 5, pos: [0.04, 92.35, 1.64], look: [-0.04, 95.4, 1.64], fov: 46 }], f); break;
    case 27: cam = path([{ f: 803, pos: [-0.1, 92.9, 1.5], look: [-0.1, 96.0, 1.45], fov: 46 }, { f: W.mano + 1, d: 5, pos: [-0.1, 93.15, 1.45], look: [-0.1, 96.0, 1.4], fov: 45 }], f); break;
    case 28: cam = path([{ f: 834, pos: [0, 197.1, 1.98], look: [0, 200.5, 1.98], fov: 50 }, { f: W.oros + 1, d: 5, pos: [0, 197.4, 2.0], look: [0, 200.5, 2.0], fov: 50 }], f); break;
    // ---- back in the village
    case 29: cam = path([{ f: 855, pos: [-0.69, 197.3, 1.5], look: [0.31, 201.8, 1.2], fov: 54 }, { f: W.abuela2 + 1, d: 6, pos: [-0.59, 197.7, 1.5], look: [0.31, 201.8, 1.25], fov: 52 }], f); break;
    case 30: cam = path([{ f: 898, pos: [-0.1, 199.2, 1.45], look: [-0.35, 201.4, 1.38], fov: 46 }, { f: W.quien + 1, d: 5, pos: [-0.15, 199.35, 1.45], look: [-0.3, 201.4, 1.4], fov: 46 }], f); break;
    default: cam = path([{ f: 945, pos: [0.28, 197.2, 1.6], look: [0.28, 201.2, 1.45], fov: 50 }, { f: W.escoba2 + 1, d: 5, pos: [0.25, 197.5, 1.6], look: [0.25, 201.2, 1.45], fov: 50 }], f); break;
  }
  return { ...cam, fov: (360 / Math.PI) * Math.atan(Math.tan((cam.fov * Math.PI) / 360) * SAFE), roll: cam.roll + kick(f) };
};
