// "Panenka": timeline of the short, timed to voice_s (timing.ts: [start, end] frame of each narrated clause).
// Same camera grammar as the hair / napkin shorts: cuts on big jumps, ease-out glides, every hold creeps, kicks on impacts.
import { TX, RX, DX } from "./sets2";
import type { LightK } from "./lights";
import { TOTAL as T_ } from "./timing";
export const FPS = 30;
export const TOTAL = T_;
export type V3 = [number, number, number];
export type Light = LightK;
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const u = clamp01(x); return u * u * u * (u * (u * 6 - 15) + 10); };
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const lerp3 = (a: V3, b: V3, t: number): V3 => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
export const ramp = (f: number, a: number, b: number) => clamp01((f - a) / (b - a));

export type Place = "stadium" | "train" | "room" | "den";
export type ShotDef = { id: number; a: number; b: number; light: Light; place: Place; sun?: [number, number] };
export const SHOTS: ShotDef[] = [
  { id: 1, a: 0, b: 64, light: "flood", place: "stadium" },       // hook: the most famous penalty in history (the chip, slow-mo)
  { id: 2, a: 64, b: 114, light: "golden", place: "train", sun: [40, 30] },      // ...born because of a chocolate bar
  { id: 3, a: 114, b: 176, light: "golden", place: "train", sun: [40, 30] },     // Antonín, a modest Prague club
  { id: 4, a: 176, b: 287, light: "golden", place: "train", sun: [40, 30] },     // after training: penalties against his keeper
  { id: 5, a: 287, b: 373, light: "golden", place: "train", sun: [40, 30] },     // a beer or a chocolate bar on each one
  { id: 6, a: 373, b: 431, light: "golden", place: "train", sun: [40, 30] },     // the keeper saves almost all of them
  { id: 7, a: 431, b: 501, light: "golden", place: "train", sun: [40, 30] },     // and Antonín pays. and pays. and pays.
  { id: 8, a: 501, b: 563, light: "night", place: "room" },       // at night he only thinks how to beat him
  { id: 9, a: 563, b: 666, light: "night", place: "room" },       // the keeper always dives too early
  { id: 10, a: 666, b: 781, light: "golden", place: "train", sun: [40, 30] },    // so one day he chips it, soft, down the middle
  { id: 11, a: 781, b: 843, light: "golden", place: "train", sun: [40, 30] },    // the chocolate changes sides
  { id: 12, a: 843, b: 972, light: "flood", place: "stadium" },   // 1976: the Euro final against Germany
  { id: 13, a: 972, b: 1052, light: "flood", place: "stadium" },  // penalties; he takes the last one
  { id: 14, a: 1052, b: 1154, light: "flood", place: "stadium" }, // miss it and they could send him down a mine
  { id: 15, a: 1154, b: 1247, light: "flood", place: "stadium" }, // wait: the chocolate penalty?
  { id: 16, a: 1247, b: 1316, light: "flood", place: "stadium" }, // you see: the German keeper dives to one side
  { id: 17, a: 1316, b: 1380, light: "flood", place: "stadium" }, // and the ball floats in down the middle
  { id: 18, a: 1380, b: 1422, light: "flood", place: "stadium" }, // champions of Europe
  { id: 19, a: 1422, b: 1499, light: "day", place: "train" },     // today the penalty bears his name
  { id: 20, a: 1499, b: TOTAL, light: "night", place: "den" },    // the German keeper: his photo on a dartboard
];
export const XFADE: Record<number, number> = { 8: 8, 10: 8, 12: 10, 19: 8, 20: 10 };
export const FLASH_AT = 62;
export const FLASH2 = 1378;

export const shotAt = (f: number) => SHOTS.find((s) => f >= s.a && f < s.b) ?? SHOTS[SHOTS.length - 1];
export const layersAt = (f: number): { id: number; alpha: number }[] => {
  for (const s of SHOTS) {
    const x = XFADE[s.id];
    if (x && f >= s.a - x / 2 && f < s.a + x / 2) return [{ id: s.id - 1, alpha: 1 }, { id: s.id, alpha: (f - (s.a - x / 2) + 1) / (x + 1) }];
  }
  return [{ id: shotAt(f).id, alpha: 1 }];
};

// ---------------- action beats (frames, from the narration) ----------------
export const W = {
  choc: 83, antonin: 114, praga: 164, kick4: 250, beer: 327, choc5: 346, save1: 386, save2: 410, pay1: 446, pay2: 463, pay3: 480,
  bulb: 640, chip: 733, swap: 789, final: 913, alemania: 951, last: 1014, mina: 1133, wait: 1154, chocQ: 1207, dive: 1288, kickF: 1298,
  centro: 1360, champs: 1380, kidKick: 1440, panenka: 1473, dart1: 1534, dart2: 1562, diana: 1594, dart3: 1606,
};
// stadium goal (faces -x, net behind x = 52.5) and spot; training goal (faces +x) at x = TX, spot at TX + 11
export const SG = 52.5, SSPOT: V3 = [41.5, 0, 0], TSPOT: V3 = [TX + 11, 0, 0];
export const CRATE: V3 = [TX + 1.5, 0, 4.6];
export const BED: V3 = [RX, 0.26, -1.62];
export const DART_BOARD: V3 = [DX + 0.55, 1.55, -1.86];

// ---------------- cameras ----------------
export type Cam = { pos: V3; look: V3; fov: number; roll: number };
type Key = { f: number; pos: V3; look: V3; fov?: number; roll?: number; e?: "s" | "o" | "cut"; d?: number };
const outE = (x: number) => { const u = clamp01(x); return 1 - (1 - u) ** 3.2; };
const path = (keys: Key[], f: number, creep = 0.0018): Cam => {
  let i = 0; while (i + 1 < keys.length && f >= keys[i + 1].f - (keys[i + 1].e === "cut" ? 0 : keys[i + 1].d ?? 14)) i++;
  const k = keys[i];
  let pos = k.pos, look = k.look, fov = k.fov ?? 40, roll = k.roll ?? 0;
  if (i > 0 && k.e !== "cut" && f < k.f) {
    const p = keys[i - 1], d = k.d ?? 14, t = (f - (k.f - d)) / d, e = k.e === "s" ? smooth(t) : outE(t);
    const hold0 = Math.max(0, (k.f - d) - p.f), z0 = 1 - Math.min(0.14, hold0 * creep);
    const pp = lerp3(p.look, p.pos, z0);
    pos = lerp3(pp, k.pos, e); look = lerp3(p.look, k.look, e); fov = lerp(p.fov ?? 40, fov, e); roll = lerp(p.roll ?? 0, roll, e);
    return { pos, look, fov, roll };
  }
  const hold = Math.max(0, f - k.f), z = 1 - Math.min(0.14, hold * creep);
  pos = lerp3(look, pos, z);
  return { pos, look, fov, roll };
};
export const KICKS: number[] = [W.choc, W.kick4 + 7, W.pay1, W.pay2, W.pay3, W.bulb, W.alemania, W.mina, W.centro, W.champs, W.dart3];
const kick = (f: number) => { for (const k of KICKS) { const d = f - k; if (d >= 0 && d < 7) return (d % 2 ? -1 : 1) * 0.045 * (1 - d / 7); } return 0; };
const t3 = (x: number, y: number, z: number): V3 => [TX + x, y, z];
const r3 = (x: number, y: number, z: number): V3 => [RX + x, y, z];
const d3 = (x: number, y: number, z: number): V3 => [DX + x, y, z];

export const camAt = (id: number, f: number): Cam => {
  let cam: Cam;
  switch (id) {
    case 1: cam = path([ // low by the box: the chip floats over the flying keeper into the net
      { f: 0, pos: [45.0, 1.25, 1.0], look: [52.5, 1.75, -0.4], fov: 50, roll: 0.03 },
      { f: 58, d: 56, e: "s", pos: [46.4, 1.2, 0.8], look: [52.5, 1.5, -0.4], fov: 48, roll: -0.01 },
    ], f); break;
    case 2: cam = path([ // the chocolate bar drops onto the penalty spot
      { f: 64, pos: t3(13.6, 0.55, 1.6), look: t3(11, 0.12, 0), fov: 40 },
      { f: W.choc + 2, d: 6, pos: t3(12.4, 0.42, 0.75), look: t3(11, 0.1, 0), fov: 36, roll: 0.04 },
      { f: 112, d: 22, e: "s", pos: t3(12.6, 0.6, 0.85), look: t3(11, 0.12, 0), fov: 38, roll: 0.02 },
    ], f); break;
    case 3: cam = path([ // Antonín with the ball -> crane up: the modest ground, the little stand, Prague behind
      { f: 114, pos: t3(16.6, 1.3, 3.0), look: t3(14.0, 1.05, 0.5), fov: 40 },
      { f: 172, d: 40, e: "s", pos: t3(23.5, 4.6, 9.5), look: t3(12.5, 1.4, -5.0), fov: 56 },
    ], f); break;
    case 4: cam = path([ // behind the taker: the keeper on his line
      { f: 176, pos: t3(20.6, 1.55, 2.6), look: t3(1.0, 1.0, -0.4), fov: 34 },
      { f: 250, d: 70, e: "s", pos: t3(19.8, 1.45, 2.4), look: t3(1.0, 1.0, -0.4), fov: 32 },
      { f: 262, d: 10, pos: t3(18.8, 1.35, 2.1), look: t3(0.8, 0.8, -1.2), fov: 30 },
    ], f); break;
    case 5: cam = path([ // the bet, face to face by the spot
      { f: 287, pos: t3(9.3, 1.35, 5.0), look: t3(9.25, 1.2, 0), fov: 44 },
      { f: 370, d: 80, e: "s", pos: t3(9.25, 1.32, 4.4), look: t3(9.25, 1.25, 0), fov: 44 },
    ], f); break;
    case 6: cam = path([ // save, save
      { f: 373, pos: t3(15.4, 2.0, -2.4), look: t3(0.6, 0.9, 0.6), fov: 30 },
      { f: 402, e: "cut", pos: t3(6.2, 1.15, 5.2), look: t3(0.6, 1.0, 1.0), fov: 50 },
    ], f); break;
    case 7: cam = path([ // the keeper on a crate eats; Antonín pays, pays, pays (a push-in on each)
      { f: 431, pos: t3(2.35, 1.35, 10.8), look: t3(2.3, 0.85, 4.3), fov: 54 },
      { f: W.pay1 + 2, d: 5, pos: t3(2.35, 1.3, 10.3), look: t3(2.3, 0.85, 4.3), fov: 52 },
      { f: W.pay2 + 2, d: 5, pos: t3(2.33, 1.28, 9.8), look: t3(2.3, 0.85, 4.3), fov: 50 },
      { f: W.pay3 + 2, d: 5, pos: t3(2.3, 1.25, 9.3), look: t3(2.28, 0.85, 4.3), fov: 48, roll: 0.04 },
    ], f); break;
    case 8: cam = path([ // the bedroom at night: wide awake in bed
      { f: 501, pos: r3(0.35, 1.35, 1.7), look: r3(0.15, 1.05, -1.6), fov: 50 },
      { f: 563, d: 60, e: "s", pos: r3(0.3, 1.32, 1.05), look: r3(0.15, 1.12, -1.6), fov: 48 },
    ], f); break;
    case 9: cam = path([ // the idea
      { f: 563, pos: r3(0.25, 1.35, 0.95), look: r3(0.18, 1.3, -1.6), fov: 48 },
      { f: W.bulb, d: 70, e: "s", pos: r3(0.18, 1.4, 0.3), look: r3(0.12, 1.45, -1.6), fov: 48 },
      { f: W.bulb + 4, d: 4, pos: r3(0.15, 1.42, 0.1), look: r3(0.1, 1.5, -1.6), fov: 46, roll: -0.03 },
    ], f); break;
    case 10: cam = path([ // the chip: low behind the taker, follow the ball to the net
      { f: 666, pos: t3(20.4, 1.0, 2.6), look: t3(2.0, 1.1, -0.5), fov: 34 },
      { f: 733, d: 60, e: "s", pos: t3(19.6, 0.95, 2.4), look: t3(2.0, 1.15, -0.4), fov: 32 },
      { f: 772, d: 36, e: "s", pos: t3(11.5, 1.0, 2.1), look: t3(0.4, 1.0, -0.2), fov: 30 },
    ], f); break;
    case 11: cam = path([ // the chocolate flies over to Antonín
      { f: 781, pos: t3(2.75, 1.4, 11.0), look: t3(2.7, 0.88, 4.2), fov: 54 },
      { f: 840, d: 50, e: "s", pos: t3(2.8, 1.35, 10.4), look: t3(2.75, 0.9, 4.2), fov: 52 },
    ], f); break;
    case 12: cam = path([ // 1976: the floodlit final, a crane down to the two line-ups; Germany
      { f: 843, pos: [-6, 30, 78], look: [0, 2, 0], fov: 52 },
      { f: 936, d: 90, e: "s", pos: [-1.2, 2.0, 10.5], look: [-0.6, 1.3, 0], fov: 50 },
      { f: 941, e: "cut", pos: [3.9, 1.45, 3.8], look: [4.3, 1.28, 0], fov: 42, roll: 0.02 },
      { f: 970, d: 28, e: "s", pos: [4.1, 1.42, 3.35], look: [4.4, 1.3, 0], fov: 40, roll: 0.0 },
    ], f); break;
    case 13: cam = path([ // behind the team, arm in arm; he walks to the far box
      { f: 972, pos: [22.2, 2.2, 1.2], look: [42, 1.0, 0], fov: 44 },
      { f: 1050, d: 70, e: "s", pos: [23.2, 2.0, 1.0], look: [42, 1.0, 0], fov: 42 },
    ], f); break;
    case 14: cam = path([ // in front of him as he walks up with the ball: the mine
      { f: 1052, pos: [39.3, 1.4, 1.2], look: [36.8, 1.35, 0.15], fov: 44 },
      { f: 1150, d: 96, e: "s", pos: [42.7, 1.45, 1.05], look: [39.9, 1.45, 0.1], fov: 44 },
    ], f); break;
    case 15: cam = path([ // the ball on the spot, the cheeky look
      { f: 1154, pos: [43.3, 0.7, 1.2], look: [41.0, 1.15, -0.1], fov: 46, roll: -0.05 },
      { f: 1240, d: 80, e: "s", pos: [43.0, 0.78, 1.0], look: [41.0, 1.3, -0.1], fov: 46, roll: 0.06 },
    ], f); break;
    case 16: cam = path([ // behind him: the German keeper bounces, dives
      { f: 1247, pos: [32.2, 1.55, 2.6], look: [52.2, 1.15, -0.3], fov: 36 },
      { f: 1312, d: 60, e: "s", pos: [33.2, 1.45, 2.4], look: [52.2, 1.1, -0.3], fov: 34 },
    ], f); break;
    case 17: cam = path([ // side-on at the goal: the ball floats in down the middle
      { f: 1316, pos: [43.2, 1.1, 0.7], look: [52.5, 1.6, -0.3], fov: 54 },
      { f: W.centro, d: 44, e: "s", pos: [45.6, 1.2, 0.5], look: [52.5, 1.3, -0.3], fov: 52 },
      { f: 1378, d: 16, pos: [46.2, 1.1, 0.45], look: [52.5, 1.2, -0.3], fov: 50, roll: 0.03 },
    ], f); break;
    case 18: cam = path([ // champions
      { f: 1380, pos: [45.6, 1.15, 6.2], look: [46.2, 1.35, 0], fov: 50, roll: 0.04 },
      { f: 1420, d: 40, e: "s", pos: [45.7, 1.05, 5.6], look: [46.2, 1.4, 0], fov: 52, roll: -0.03 },
    ], f, 0.003); break;
    case 19: cam = path([ // today: a kid chips it and shows the name on his back
      { f: 1422, pos: t3(18.6, 1.25, 2.2), look: t3(2.0, 0.85, -0.3), fov: 34 },
      { f: 1462, d: 30, e: "s", pos: t3(17.8, 1.15, 2.0), look: t3(2.0, 0.9, -0.3), fov: 32 },
      { f: 1466, e: "cut", pos: t3(15.0, 1.0, 0.3), look: t3(11.6, 0.95, 0.2), fov: 40 },
      { f: 1497, d: 30, e: "s", pos: t3(14.5, 1.0, 0.3), look: t3(11.6, 1.0, 0.2), fov: 40 },
    ], f); break;
    default: cam = path([ // the German keeper at home throws darts at a photo; the board
      { f: 1499, pos: d3(-0.2, 1.5, 2.3), look: d3(0.0, 1.3, -1.0), fov: 54 },
      { f: W.diana - 2, d: 80, e: "s", pos: d3(-0.05, 1.48, 1.85), look: d3(0.1, 1.33, -1.0), fov: 52 },
      { f: W.diana, e: "cut", pos: d3(0.4, 1.58, -0.75), look: d3(0.55, 1.55, -1.975), fov: 50 },
      { f: TOTAL, d: 50, e: "s", pos: d3(0.45, 1.57, -1.0), look: d3(0.55, 1.55, -1.975), fov: 50 },
    ], f, 0.0024); break;
  }
  const k = kick(f);
  return { ...cam, pos: [cam.pos[0], cam.pos[1] + k, cam.pos[2]], look: [cam.look[0], cam.look[1] + k * 0.6, cam.look[2]] };
};

/** light lens blur only (user rule: never blurry) */
export const dofAt = (f: number): { cInf: number; focus?: (f: number) => V3 } => {
  const id = shotAt(f).id;
  if (id === 2) return { cInf: 4, focus: () => t3(11, 0.1, 0) };
  if (id === 5 || id === 15 || id === 14) return { cInf: 3 };
  if (id === 8 || id === 9) return { cInf: 3 };
  return { cInf: 0 };
};

// ---------------- real scene lights (point lights, max 6) + screen-space finishing ----------------
export type Lamp = { p: V3; c: string; i: number; d: number };
export const lampsAt = (id: number, f: number): Lamp[] => {
  const s = SHOTS[id - 1], L: Lamp[] = [];
  if (s.place === "room") {
    L.push({ p: r3(0.92, 0.95, -1.6), c: "#ffc070", i: 2.4 * (id === 9 && f >= W.bulb ? 1.3 : 1), d: 4.5 });
    L.push({ p: r3(1.25, 1.6, -1.2), c: "#9fb8ff", i: 1.3, d: 4 });
    L.push({ p: r3(0, 2.2, 1.0), c: "#c8d4ff", i: 0.7, d: 5 });
    if (id === 9 && f >= W.bulb) L.push({ p: r3(0.15, 1.95, -1.4), c: "#fff0b0", i: 2.4 * ramp(f, W.bulb, W.bulb + 4), d: 3 });
  } else if (s.place === "den") {
    L.push({ p: d3(-1.45, 1.55, -1.45), c: "#ffc070", i: 2.6, d: 5 });
    L.push({ p: d3(1.55, 0.8, -1.2), c: "#a8c8ff", i: 1.2, d: 3 });
    L.push({ p: d3(0.3, 2.3, 0.8), c: "#ffe0b0", i: 0.9, d: 5 });
    L.push({ p: d3(-1.15, 1.5, -1.7), c: "#9fb8ff", i: 0.6, d: 3 });
  }
  return L.slice(0, 6);
};
export type Pool = { p: V3; r: number };
export type Glow = { p: V3; r: number; col: string; a: number };
export type Lighting = { wash?: { col: string; a: number }; pools: Pool[]; glows: Glow[]; vig: number; beams?: number; tint?: { col: string; a: number } };
export const lightingAt = (id: number, f: number): Lighting => {
  const s = SHOTS[id - 1], L: Lighting = { pools: [], glows: [], vig: s.light === "night" ? 0.42 : s.light === "flood" ? 0.34 : 0.26 };
  if (s.place === "room") L.glows.push({ p: r3(0.92, 0.9, -1.75), r: 0.5, col: "#ffcf80", a: 0.35 });
  if (s.place === "den") L.glows.push({ p: d3(-1.45, 1.55, -1.6), r: 0.6, col: "#ffcf80", a: 0.35 });
  if (id === 9 && f >= W.bulb) L.glows.push({ p: r3(0.15, 1.95, -1.55), r: 0.6, col: "#fff3b0", a: 0.55 * ramp(f, W.bulb, W.bulb + 4) });
  if (id === 2 && f >= W.choc) L.glows.push({ p: t3(11, 0.12, 0), r: 0.35, col: "#fff0c0", a: 0.45 * ramp(f, W.choc, W.choc + 6) });
  if (id === 18 || id === 1) L.beams = 0.3;
  if (id === 17 && f >= W.centro) L.beams = 0.4 * ramp(f, W.centro, W.centro + 10);
  return L;
};
