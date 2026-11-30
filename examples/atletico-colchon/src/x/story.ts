// "Panenka": timeline of the short, timed to voice_s (timing.ts: [start, end] frame of each narrated clause).
// Same camera grammar as the hair / napkin shorts: cuts on big jumps, ease-out glides, every hold creeps, kicks on impacts.
import { MX, BX, QX, HX } from "./sets4";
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

export type Place = "madrid" | "bilbao" | "port" | "shop" | "stadium";
export type ShotDef = { id: number; a: number; b: number; light: Light; place: Place; sun?: [number, number] };
export const SHOTS: ShotDef[] = [
  { id: 1, a: 0, b: 84, light: "day", place: "madrid" },      // hook: why does Atlético dress like a mattress?
  { id: 2, a: 84, b: 198, light: "day", place: "madrid" },    // at first Atlético wore blue and white
  { id: 3, a: 198, b: 247, light: "day", place: "bilbao" },   // like its big brother, Athletic
  { id: 4, a: 247, b: 330, light: "day", place: "bilbao" },   // 1909: Athletic sends Juan Elorduy to England
  { id: 5, a: 330, b: 407, light: "day", place: "port" },     // to buy new shirts
  { id: 6, a: 407, b: 489, light: "day", place: "port" },     // Blackburn's: blue and white
  { id: 7, a: 489, b: 565, light: "day", place: "shop" },     // one shop: none
  { id: 8, a: 565, b: 632, light: "day", place: "shop" },     // another: none either
  { id: 9, a: 632, b: 715, light: "day", place: "port" },     // wait: back without shirts?
  { id: 10, a: 715, b: 858, light: "day", place: "shop" },    // in Southampton: only Southampton's, red and white
  { id: 11, a: 858, b: 901, light: "day", place: "port" },    // and he buys fifty
  { id: 12, a: 901, b: 960, light: "day", place: "bilbao" },  // Athletic turns red and white
  { id: 13, a: 960, b: 1029, light: "day", place: "madrid" }, // and sends some to Madrid
  { id: 14, a: 1029, b: 1131, light: "day", place: "madrid" },// in Madrid those stripes were mattress ticking
  { id: 15, a: 1131, b: 1202, light: "day", place: "madrid" },// people called them colchoneros
  { id: 16, a: 1202, b: 1294, light: "day", place: "bilbao" },// and Athletic? exactly the same
  { id: 17, a: 1294, b: TOTAL, light: "day", place: "bilbao" },// but nobody calls them colchoneros
];
export const XFADE: Record<number, number> = { 3: 8, 5: 8, 12: 8, 13: 8, 16: 8 };
export const FLASH_AT = 82;
export const FLASH2 = 899;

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
  colchon: 59, azul: 138, hermano: 180, athletic: 207, inglaterra: 324, elorduy: 349, blackburn: 439, noHay: 541, tampoco: 593, vuelve: 651, q: 679,
  rojas: 822, compra: 861, cincuenta: 872, rojiblanco: 942, madrid: 1007, colchones: 1109, colchoneros: 1171, igual: 1273, nadie: 1311, final: 1332,
};
export const MAT: V3 = [MX + 14, 0.2, 1.6];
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
export const KICKS: number[] = [W.colchon, W.noHay, W.tampoco, W.q, W.rojas, W.cincuenta, W.colchones, W.colchoneros, W.final];
const kick = (f: number) => { for (const k of KICKS) { const d = f - k; if (d >= 0 && d < 7) return (d % 2 ? -1 : 1) * 0.045 * (1 - d / 7); } return 0; };
const mm = (x: number, y: number, z: number): V3 => [MX + x, y, z];
const bb = (x: number, y: number, z: number): V3 => [BX + x, y, z];
const qq = (x: number, y: number, z: number): V3 => [QX + x, y, z];
const hh = (x: number, y: number, z: number): V3 => [HX + x, y, z];

export const camAt = (id: number, f: number): Cam => {
  let cam: Cam;
  switch (id) {
    case 1: cam = path([ // slide along the mattress stripes -> a striped player is lying on it, camouflaged
      { f: 0, pos: mm(12.9, 1.0, 3.2), look: mm(13.3, 0.25, 1.7), fov: 40, roll: 0.04 },
      { f: 50, d: 46, e: "s", pos: mm(14.5, 1.35, 3.9), look: mm(14.0, 0.45, 1.7), fov: 46, roll: -0.02 },
      { f: W.colchon + 2, d: 6, pos: mm(14.4, 1.3, 3.5), look: mm(14.0, 0.5, 1.7), fov: 44, roll: 0.03 },
    ], f); break;
    case 2: cam = path([ // the Madrid team in blue-and-white halves
      { f: 84, pos: mm(19.6, 1.5, 4.4), look: mm(13.6, 1.1, 0), fov: 50 },
      { f: 196, d: 90, e: "s", pos: mm(17.8, 1.4, 3.3), look: mm(13.6, 1.15, 0), fov: 48 },
    ], f); break;
    case 3: cam = path([ // the big brother in Bilbao
      { f: 198, pos: bb(17.4, 1.2, 3.3), look: bb(13.6, 1.35, 0), fov: 50 },
      { f: 247, d: 40, e: "s", pos: bb(17.0, 1.15, 3.0), look: bb(13.6, 1.4, 0), fov: 48 },
    ], f); break;
    case 4: cam = path([ // Elorduy gets the job
      { f: 247, pos: bb(16.6, 1.45, 2.6), look: bb(13.6, 1.25, 0), fov: 48 },
      { f: W.elorduy, d: 12, pos: bb(15.8, 1.45, 1.4), look: bb(13.9, 1.4, 0.3), fov: 42 },
    ], f); break;
    case 5: cam = path([ // England: the port street, the steamship behind
      { f: 330, pos: qq(0.8, 1.6, 4.5), look: qq(0.0, 1.8, -10), fov: 54 },
      { f: 404, d: 70, e: "s", pos: qq(0.4, 1.5, 3.2), look: qq(0.0, 1.5, -6), fov: 50 },
    ], f); break;
    case 6: cam = path([ // the Blackburn shirt in his head
      { f: 407, pos: qq(0.3, 1.5, 2.7), look: qq(0.0, 1.55, -1.0), fov: 50 },
      { f: 486, d: 70, e: "s", pos: qq(0.25, 1.5, 2.3), look: qq(0.0, 1.6, -1.0), fov: 48 },
    ], f); break;
    case 7: cam = path([ // shop one: no
      { f: 489, pos: hh(0.6, 1.5, 2.2), look: hh(0.0, 1.35, -1.2), fov: 52 },
      { f: W.noHay, d: 6, pos: hh(0.25, 1.5, 1.2), look: hh(-0.15, 1.45, -1.4), fov: 46, roll: 0.03 },
    ], f); break;
    case 8: cam = path([ // shop two: no either
      { f: 565, pos: hh(-0.9, 1.4, 1.9), look: hh(0.2, 1.35, -1.3), fov: 50, roll: -0.02 },
      { f: W.tampoco, d: 6, pos: hh(-0.4, 1.45, 1.0), look: hh(0.25, 1.45, -1.4), fov: 46, roll: -0.04 },
    ], f); break;
    case 9: cam = path([ // sitting on his suitcase on the quay
      { f: 632, pos: qq(0.9, 1.1, -5.2), look: qq(0.0, 0.85, -8.6), fov: 50 },
      { f: 712, d: 70, e: "s", pos: qq(0.6, 1.05, -6.2), look: qq(0.0, 0.9, -8.6), fov: 48, roll: 0.05 },
    ], f); break;
    case 10: cam = path([ // the Southampton shop: red and white everywhere
      { f: 715, pos: hh(0.0, 1.55, 2.4), look: hh(0.0, 1.5, -1.6), fov: 56 },
      { f: W.rojas, d: 60, e: "s", pos: hh(0.2, 1.5, 1.4), look: hh(0.05, 1.5, -1.6), fov: 50 },
      { f: 856, d: 30, e: "s", pos: hh(0.2, 1.5, 1.6), look: hh(0.05, 1.5, -1.6), fov: 52 },
    ], f); break;
    case 11: cam = path([ // the tower of fifty shirts
      { f: 858, pos: qq(0.4, 1.5, -1.0), look: qq(0.15, 1.6, -4.5), fov: 54 },
      { f: W.cincuenta + 2, d: 6, pos: qq(0.4, 1.55, -1.6), look: qq(0.15, 1.75, -4.5), fov: 52, roll: 0.03 },
    ], f); break;
    case 12: cam = path([ // Bilbao in red and white
      { f: 901, pos: bb(18.0, 1.4, 3.6), look: bb(13.6, 1.2, 0), fov: 50 },
      { f: 958, d: 50, e: "s", pos: bb(17.3, 1.35, 3.0), look: bb(13.6, 1.25, 0), fov: 48 },
    ], f); break;
    case 13: cam = path([ // the crate lands in Madrid
      { f: 960, pos: mm(18.4, 1.25, 3.8), look: mm(14.0, 1.3, 0.2), fov: 52 },
      { f: 1026, d: 50, e: "s", pos: mm(17.8, 1.3, 3.2), look: mm(14.0, 1.35, 0.2), fov: 50 },
    ], f); break;
    case 14: cam = path([ // the player next to the mattress: identical
      { f: 1029, pos: mm(16.9, 1.3, 2.6), look: mm(14.2, 1.2, 0.0), fov: 48 },
      { f: W.colchones + 2, d: 8, pos: mm(16.2, 1.25, 1.7), look: mm(14.25, 1.15, 0.0), fov: 44, roll: 0.03 },
      { f: 1128, d: 20, e: "s", pos: mm(16.0, 1.25, 1.55), look: mm(14.25, 1.15, 0.0), fov: 44 },
    ], f); break;
    case 15: cam = path([ // the neighbours laugh: colchoneros!
      { f: 1131, pos: mm(15.2, 1.45, 15.5), look: mm(14.6, 1.2, 21.0), fov: 52 },
      { f: W.colchoneros + 2, e: "cut", pos: mm(17.6, 1.3, 3.0), look: mm(13.8, 1.25, 0.2), fov: 48, roll: -0.04 },
    ], f); break;
    case 16: cam = path([ // Athletic: exactly the same
      { f: 1202, pos: bb(16.4, 1.35, 2.2), look: bb(13.8, 1.3, 0.2), fov: 46 },
      { f: 1290, d: 80, e: "s", pos: bb(16.0, 1.32, 1.9), look: bb(13.8, 1.32, 0.2), fov: 44 },
    ], f); break;
    default: cam = path([ // nobody calls them that... except the Madrid one on his mattress, envious
      { f: 1294, pos: bb(17.3, 1.25, 3.4), look: bb(14.0, 1.0, 0.8), fov: 50 },
      { f: W.final + 2, d: 6, pos: bb(16.8, 1.2, 3.0), look: bb(14.0, 1.0, 0.9), fov: 48, roll: 0.03 },
      { f: TOTAL, d: 40, e: "s", pos: bb(16.6, 1.2, 2.9), look: bb(14.0, 1.0, 0.9), fov: 48 },
    ], f, 0.0024); break;
  }
  const k = kick(f);
  return { ...cam, pos: [cam.pos[0], cam.pos[1] + k, cam.pos[2]], look: [cam.look[0], cam.look[1] + k * 0.6, cam.look[2]] };
};

/** light lens blur only (user rule: never blurry) */
export const dofAt = (f: number): { cInf: number; focus?: (f: number) => V3 } => {
  const id = shotAt(f).id;
  if (id === 1) return { cInf: 3, focus: () => MAT };
  if (id === 7 || id === 8 || id === 10) return { cInf: 3 };
  return { cInf: 0 };
};

// ---------------- real scene lights (point lights, max 6) + screen-space finishing ----------------
export type Lamp = { p: V3; c: string; i: number; d: number };
export const lampsAt = (id: number, f: number): Lamp[] => {
  const s = SHOTS[id - 1], L: Lamp[] = [];
  void f;
  if (s.place === "shop") { for (const dx of [-1.2, 1.2]) L.push({ p: hh(dx, 2.1, -0.4), c: "#ffd9a0", i: 2.2, d: 5 }); L.push({ p: hh(0, 1.6, 1.8), c: "#e6eeff", i: 1.6, d: 6 }); }
  return L.slice(0, 6);
};
export type Pool = { p: V3; r: number };
export type Glow = { p: V3; r: number; col: string; a: number };
export type Lighting = { wash?: { col: string; a: number }; pools: Pool[]; glows: Glow[]; vig: number; beams?: number; tint?: { col: string; a: number } };
export const lightingAt = (id: number, f: number): Lighting => {
  const s = SHOTS[id - 1], L: Lighting = { pools: [], glows: [], vig: 0.26 };
  if (s.place === "shop") for (const dx of [-1.2, 1.2]) L.glows.push({ p: hh(dx, 2.2, -0.39), r: 0.5, col: "#ffd9a0", a: 0.3 });
  if (id === 10 && f >= W.rojas) L.beams = 0.45 * ramp(f, W.rojas, W.rojas + 10);
  if (id === 12) L.beams = 0.35;
  return L;
};
