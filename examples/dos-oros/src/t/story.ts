// "Dos oros": timeline (voice_t timing), set and cameras. Blender coordinates: Z up, metres.
// One set, pista.blend, in three zones: "altura" (high jump, bar between standards at y 1.3, z 2.37, mat y 1.5..4.6 top 0.75),
// "pertiga" (pole vault, y = 100: box at (0, 99.2), bar at y 100, z 4.90, mat y 100..105.5 top 0.85, wings y 99..100) and
// "podio" (y = 200: top step x +-1.5, y 200..201, top 0.6).
import { TOTAL as T_ } from "./timing";
import { figPts, P2, Expr } from "./toon";
import { KAT } from "./cast";
import { polePt, sagFor } from "./fx8";
export const FPS = 30;
export const TOTAL = T_;
export type V3 = [number, number, number];
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const u = clamp01(x); return u * u * u * (u * (u * 6 - 15) + 10); };
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const lerp3 = (a: V3, b: V3, t: number): V3 => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
export const ramp = (f: number, a: number, b: number) => clamp01((f - a) / (b - a));

export type SetId = "pista";
export type ShotDef = { id: number; a: number; b: number; set: SetId };
const SH: [number, number][] = [[0, 50], [50, 100], [100, 180], [180, 226], [226, 272], [272, 320], [320, 372], [372, 420], [420, 458], [458, 509], [509, 586], [586, 638],
  [638, 769], [769, 855], [855, 885], [885, 962], [962, 1019], [1019, 1074], [1074, 1092], [1092, 1134], [1134, 1164], [1164, 1241], [1241, 1294], [1294, 1365], [1365, -1]];
export const SHOTS: ShotDef[] = SH.map(([a, b], i) => ({ id: i + 1, a, b: b < 0 ? TOTAL : b, set: "pista" }));
//  1 hook: a question to the judge          2 ...an Olympic gold          3 Tokyo, high jump final (a flop)      4 Barshim       5 Tamberi
//  6 rivals... and friends                  7 both clear 2.37             8 both fail the next                   9 tie           10 jump-off?
// 11 "can we have two golds?"              12 Wait... is that allowed?   13 the rulebook                        14 Tamberi's injury, 2016
// 15 the cast he kept                      16 he jumps into his friend's arms                                    17 two years later, Worlds
// 18 Katie's vault                         19 Katie and Nina             20 Nina's vault, almost five metres     21 tie
// 22 they remember Tokyo and ask the same  23 two golds again            24 the shortest question in sport      25 four gold medals
export const shotAt = (f: number) => SHOTS.find((s) => f >= s.a && f < s.b) ?? SHOTS[SHOTS.length - 1];

// ---------------- beats (frames, from voice_t/words.py) ----------------
export const W = {
  si: 4, haces: 12, pregunta: 25, juez: 39, puedes: 54, ganar: 63, oro: 75, olimpico: 80,
  tokio: 105, final: 122, salto: 134, altura: 146, barshim: 184, catari: 207, tamberi: 230, italiano: 254, rivales: 274, amigos: 301,
  losdos: 323, saltan: 334, d237: 343, ylos: 374, fallan: 387, siguiente: 400, empate: 423, eljuez: 461, propone: 473, desempate: 489,
  pero: 512, barshim2: 519, pregunta2: 529, puede: 549, haber: 556, dos: 563, oros: 568, espera: 589, yeso: 607, sepuede: 616,
  veras: 641, norma: 662, dice: 670, si2: 689, renuncian: 705, desempate2: 722, losdos2: 739, ganan: 751,
  ytamberi: 772, perdio: 803, juegos: 816, anteriores: 824, lesion: 846, guardo: 857, escayola: 869, salta: 887, otravez: 896, brazos: 927, amigo: 944,
  dosanos: 965, despues: 978, mundial: 1004, salto2: 1021, pertiga: 1036, keiti: 1076, nina: 1087, vuelan: 1094, casi: 1106, cinco: 1113, metros: 1121, empatan: 1140,
  lasdos: 1166, acuerdan: 1180, tokio2: 1196, piden: 1212, mismo: 1224, otravez2: 1243, dos2: 1264, oros2: 1272,
  asi: 1301, pregunta3: 1321, corta: 1338, deporte: 1351, ya: 1367, vale: 1371, cuatro: 1378, medallas: 1387, oro2: 1403,
};
/** flop take-off frames and pole plant frames (stage.ts animates from them) */
export const JUMP = { otro: 140, bar7: 331, tam7: 357, bar8: 380, katie: 1029, nina: 1096 };
export const VK = { katie: 1, nina: 0.8 };   // time scale of each vault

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
export const KICKS: number[] = [W.juez, W.oro, W.barshim + 1, W.italiano, W.amigos, W.fallan, W.empate, W.oros, W.sepuede, W.ganan, W.lesion, W.escayola, W.brazos, W.amigo, W.mundial, W.cinco, W.empatan, W.mismo, W.oros2, W.corta, W.cuatro, W.oro2];
const kick = (f: number) => { for (const k of KICKS) { const d = f - k; if (d >= 0 && d < 7) return (d % 2 ? -1 : 1) * 0.035 * (1 - d / 7); } return 0; };

// ---------------- fixed places ----------------
export const PB = 100, PC = 200;                       // y of the pole vault and podium zones
/** the pole vault, as a pure function of the frame: hands H (null after the release), centre C, roll r, pole tip and grip, bend,
 *  arms ("front" while carrying, "up" from the plant), phase. Runway along +y at x = 0; tp = plant frame; k = time scale. */
export type Ph = "wait" | "run" | "swing" | "over" | "fall" | "lie";
export type Vault = { C: V3; ph: Ph; tip: P2; grip: P2; sag: number; hip: P2; th: number; hands: [P2, P2]; facing: 1 | -1;
  legs?: "run"; phase?: number; legA?: [number, number, number, number]; expr: Expr };
export const BOX: V3 = [0, 99.2, 0];
const FP = figPts(KAT, { seed: 3, facing: 1 }), SU_ = 0.00216;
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
export const vault = (f: number, tp: number, k = 1): Vault => {
  const u = (f - tp) / k;
  const mk = (o: Omit<Vault, "C">): Vault => { const d = dirA(o.th); return { ...o, C: [0, o.hip[0] + 0.25 * d[0], o.hip[1] + 0.25 * d[1]] }; };
  const raised = (hip: P2, th: number, fc: number, ang = 35): [P2, P2] => {   // arms up and back, free of the pole
    const d = dirA(th), r: P2 = [Math.sin(th), -Math.cos(th)], bk: P2 = [-fc * r[0], -fc * r[1]], N: P2 = [hip[0] + 0.42 * d[0], hip[1] + 0.42 * d[1]];
    const w = (a: number): P2 => { const c = Math.cos(a * DG), s = Math.sin(a * DG); return [N[0] + 0.5 * (c * d[0] + s * bk[0]), N[1] + 0.5 * (c * d[1] + s * bk[1])]; };
    return [w(ang + 12), w(ang - 6)];
  };
  if (u < 0) {   // the run with the pole, then the plant
    const s = clamp01((u + 14) / 14), phase = f / (5 * k);
    const Fr = figPts(KAT, { seed: 3, facing: 1, legs: "run", phase }), zr = (Fr.sole - Fr.hip[1]) * SU_;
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
    const v = cr(OVER, u), hip: P2 = [v[1], v[2]], th = v[3] * DG, w = smooth(ramp(u, 23, 25.5));
    const S = swingAt(Math.min(u, 26)), rs = raised(hip, th, -1);
    const hands: [P2, P2] = [[lerp(S.G[0], rs[0][0], w), lerp(S.G[1], rs[0][1], w)], [lerp(S.G[0], rs[1][0], w), lerp(S.G[1], rs[1][1], w)]];
    return mk({ ph: "over", tip, grip, sag: 0, hip, th, hands, facing: -1, expr: "grin", legA: [v[4], v[5], v[4] + 6, v[5] + 4] });
  }
  if (u < 42) {  // the fall onto the mat
    const s = (u - 32) / 10, v = cr(OVER, 32), hip: P2 = [lerp(100.6, 101.5, s), v[2] - (v[2] - 1.05) * s * s], th = lerp(188, 150, smooth(s)) * DG;
    return mk({ ph: "fall", tip, grip, sag: 0, hip, th, hands: raised(hip, th, -1, 50), facing: -1, expr: "shock", legA: [lerp(80, 45, s), lerp(20, 30, s), lerp(86, 50, s), lerp(24, 36, s)] });
  }
  const bo = u < 50 ? 0.12 * Math.abs(Math.sin(((u - 42) / 8) * Math.PI)) * (1 - (u - 42) / 8) : 0;
  const hip: P2 = [101.55, 1.03 + bo], th = 172 * DG;
  return mk({ ph: "lie", tip, grip, sag: 0, hip, th, hands: [[hip[0] - 0.35, hip[1] + 0.95], [hip[0] - 0.05, hip[1] + 0.98]], facing: 1, expr: "laugh", legA: [85, 35, 100, 45] });
};

export const SAFE = 1.12;
export const camAt = (id: number, f: number): Cam => {
  let cam: Cam;
  switch (id) {
    case 1: cam = path([ // the jumper asks the judge; crash in on the judge at "juez"
      { f: 0, pos: [0.1, -4.6, 1.45], look: [0.05, -0.4, 1.35], fov: 52 },
      { f: W.juez + 1, d: 6, pos: [0.5, -2.9, 1.55], look: [0.62, -0.3, 1.6], fov: 46 },
    ], f); break;
    case 2: cam = path([ // the gold medal
      { f: 50, pos: [0, -4.0, 1.45], look: [-0.1, -0.4, 1.45], fov: 50 },
      { f: W.oro + 1, d: 5, pos: [0, -3.3, 1.5], look: [-0.12, -0.4, 1.6], fov: 48 },
    ], f); break;
    case 3: cam = path([{ f: 100, pos: [0.35, -3.0, 1.55], look: [0, 1.5, 2.15], fov: 62 }], f, 0.001); break;
    case 4: cam = path([
      { f: 180, pos: [0.5, -3.6, 1.4], look: [-0.1, -0.4, 1.45], fov: 50 },
      { f: W.catari + 1, d: 6, pos: [0.4, -3.2, 1.42], look: [-0.1, -0.4, 1.5], fov: 48 },
    ], f); break;
    case 5: cam = path([
      { f: 226, pos: [-0.5, -3.6, 1.4], look: [0.1, -0.4, 1.45], fov: 50 },
      { f: W.italiano + 1, d: 6, pos: [-0.4, -3.2, 1.42], look: [0.1, -0.4, 1.5], fov: 48 },
    ], f); break;
    case 6: case 9: cam = path([{ f: id === 6 ? 272 : 420, pos: [0, -4.8, 1.45], look: [0, -0.5, 1.35], fov: 52 }], f, 0.0016); break;
    case 7: cam = path([{ f: 320, pos: [0.2, -3.4, 1.6], look: [0, 1.7, 2.1], fov: 64 }], f, 0.001); break;
    case 8: cam = path([
      { f: 372, pos: [0.2, -3.4, 1.75], look: [0, 1.4, 2.1], fov: 62 },
      { f: W.fallan + 1, d: 5, pos: [0.15, -3.0, 1.75], look: [0, 1.4, 2.05], fov: 60 },
    ], f); break;
    case 10: cam = path([{ f: 458, pos: [0, -5.0, 1.5], look: [0, -0.4, 1.45], fov: 56 }], f, 0.0012); break;
    case 11: cam = path([ // the question
      { f: 509, pos: [0.3, -4.2, 1.45], look: [0.08, -0.4, 1.55], fov: 54 },
      { f: W.oros + 1, d: 6, pos: [0.2, -3.5, 1.55], look: [-0.05, -0.4, 1.7], fov: 52 },
    ], f); break;
    case 12: cam = path([{ f: 586, pos: [0.3, -3.1, 1.6], look: [0.6, -0.2, 1.62], fov: 46 }, { f: 636, d: 46, e: "s", pos: [0.45, -2.5, 1.62], look: [0.62, -0.2, 1.65], fov: 44 }], f); break;
    case 13: cam = path([ // the rulebook
      { f: 638, pos: [0, -5.0, 1.5], look: [0, -0.4, 1.35], fov: 56 },
      { f: W.renuncian + 1, d: 7, pos: [0, -4.6, 1.42], look: [0, -0.45, 1.3], fov: 56 },
    ], f); break;
    case 14: cam = path([{ f: 769, pos: [0.2, -3.8, 1.35], look: [0.05, -0.5, 1.15], fov: 52 }, { f: W.lesion + 1, d: 5, pos: [0.15, -3.4, 1.25], look: [0.05, -0.5, 1.05], fov: 50 }], f); break;
    case 15: cam = path([{ f: 855, pos: [0.1, -3.6, 1.5], look: [0.15, -0.5, 1.55], fov: 50 }, { f: W.escayola + 1, d: 5, pos: [0.1, -3.35, 1.55], look: [0.2, -0.5, 1.65], fov: 48 }], f); break;
    case 16: cam = path([
      { f: 885, pos: [0.3, -4.9, 1.5], look: [0.1, -0.5, 1.4], fov: 56 },
      { f: W.brazos + 1, d: 6, pos: [0.05, -4.2, 1.5], look: [-0.15, -0.5, 1.45], fov: 54 },
    ], f); break;
    case 17: cam = path([{ f: 962, pos: [1.6, 85.6, 1.6], look: [0, 91.6, 2.1], fov: 54 }], f, 0.0012); break;
    case 18: case 20: { // the vaults, seen from the side and a little ahead; the camera follows the (smoothed) vaulter
      const tp = id === 18 ? JUMP.katie : JUMP.nina, k = id === 18 ? VK.katie : VK.nina;
      let cy0 = 0, cz0 = 0; for (let j = -4; j <= 4; j++) { const c = vault(f + j, tp, k).C; cy0 += c[1] / 9; cz0 += c[2] / 9; }
      const cy = Math.max(93.4, Math.min(101.6, cy0)), cz = Math.min(cz0, 5.0), py = Math.min(cy, 99.2) - 3.8;
      cam = { pos: [5.2, py, 1.3 + 0.45 * cz], look: [0.2, cy + 0.6, 0.5 + 0.78 * cz], fov: lerp(50, 57, smooth((cz - 1) / 2.5)), roll: 0 }; break;
    }
    case 19: cam = path([{ f: 1074, pos: [0.2, 90.4, 1.5], look: [0, 94.6, 1.55], fov: 52 }], f, 0.0016); break;
    case 21: cam = path([{ f: 1134, pos: [0.2, 94.4, 1.6], look: [0, 99.5, 1.5], fov: 54 }, { f: W.empatan + 1, d: 5, pos: [0.2, 94.8, 1.6], look: [0, 99.5, 1.55], fov: 52 }], f); break;
    case 22: cam = path([{ f: 1164, pos: [0.2, 94.2, 1.7], look: [0, 99.5, 1.8], fov: 56 }], f, 0.0012); break;
    case 23: cam = path([{ f: 1241, pos: [0.2, 195.0, 1.7], look: [0, 200.5, 1.75], fov: 52 }, { f: W.oros2 + 1, d: 5, pos: [0.15, 195.5, 1.7], look: [0, 200.5, 1.8], fov: 50 }], f); break;
    case 24: cam = path([
      { f: 1294, pos: [0.2, 195.6, 1.4], look: [0, 200.4, 1.1], fov: 50 },
      { f: W.corta - 2, d: 40, e: "s", pos: [0.15, 196.6, 1.3], look: [0, 200.4, 1.1], fov: 48 },
      { f: W.corta + 1, d: 5, pos: [0.1, 197.6, 1.2], look: [0, 200.4, 1.0], fov: 46 },
    ], f); break;
    default: cam = path([
      { f: 1365, pos: [0.2, 193.4, 1.75], look: [0, 200.4, 1.8], fov: 52 },
      { f: W.oro2 + 1, d: 6, pos: [0.12, 193.6, 1.75], look: [0, 200.4, 1.85], fov: 52 },
    ], f); break;
  }
  return { ...cam, fov: (360 / Math.PI) * Math.atan(Math.tan((cam.fov * Math.PI) / 360) * SAFE), roll: cam.roll + kick(f) };
};
