// "Panenka": timeline of the short, timed to voice_s (timing.ts: [start, end] frame of each narrated clause).
// Same camera grammar as the hair / napkin shorts: cuts on big jumps, ease-out glides, every hold creeps, kicks on impacts.
import { CYX, PX } from "./sets3";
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

export type Place = "court" | "pitch" | "study" | "parlour" | "stadium";
export type ShotDef = { id: number; a: number; b: number; light: Light; place: Place; sun?: [number, number] };
const SUNC: [number, number] = [30, 58];
export const SHOTS: ShotDef[] = [
  { id: 1, a: 0, b: 113, light: "day", place: "court", sun: SUNC },      // hook: Juve wears black and white because the pink shirt faded
  { id: 2, a: 113, b: 276, light: "day", place: "pitch" },              // Turin 1903: a students' team that plays in pink
  { id: 3, a: 276, b: 410, light: "day", place: "court", sun: SUNC },    // every wash takes the colour: and they wash, and wash
  { id: 4, a: 410, b: 471, light: "day", place: "pitch" },              // until the pink is almost gone
  { id: 5, a: 471, b: 559, light: "day", place: "pitch" },              // they ask Savage, the Englishman
  { id: 6, a: 559, b: 661, light: "day", place: "study" },              // he writes to a friend in Nottingham
  { id: 7, a: 661, b: 729, light: "day", place: "pitch" },              // weeks later the crate arrives
  { id: 8, a: 729, b: 805, light: "day", place: "pitch" },              // wait: weren't they pink?
  { id: 9, a: 805, b: 873, light: "day", place: "parlour" },            // the friend was a Notts County fan
  { id: 10, a: 873, b: 969, light: "day", place: "parlour" },           // and sent his own team's stripes
  { id: 11, a: 969, b: 1065, light: "day", place: "pitch" },            // they loved them, never sent them back
  { id: 12, a: 1065, b: 1163, light: "day", place: "stadium" },         // more league titles than anyone in Italy
  { id: 13, a: 1163, b: 1319, light: "flood", place: "stadium" },       // 2011: the new stadium opens against Notts County
  { id: 14, a: 1319, b: 1450, light: "day", place: "stadium" },         // and the pink shirt? it still comes out now and then
  { id: 15, a: 1450, b: TOTAL, light: "day", place: "court", sun: SUNC }, // but now it doesn't fade
];
export const XFADE: Record<number, number> = { 2: 8, 6: 8, 9: 8, 12: 10, 15: 8 };
export const FLASH_AT = 66;
export const FLASH2 = 1232;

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
  pinkW: 68, fade0: 87, students: 213, rosa: 241, wash1: 360, wash2: 383, gone: 428, savage: 505, ingles: 531, notts: 595, mandanos: 612,
  caja: 707, rosas: 776, county: 851, rayas: 919, nunca: 1024, ligas: 1101, estadio: 1185, invito: 1236, partido: 1293, rosa2: 1330, sacando: 1395, destine: 1468,
};
export const CY = CYX, PP = PX;
/** shirts on the clothesline (court): [x offset, kind] */
export const LINE_Y = 2.55, LINE_Z = -1.2;
export const SX = 20000, NX = 22000;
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
export const KICKS: number[] = [W.pinkW, W.fade0, W.wash1, W.wash2, W.caja, W.rosas, W.rayas, W.invito, W.destine];
const kick = (f: number) => { for (const k of KICKS) { const d = f - k; if (d >= 0 && d < 7) return (d % 2 ? -1 : 1) * 0.045 * (1 - d / 7); } return 0; };
const cy = (x: number, y: number, z: number): V3 => [CYX + x, y, z];
const pp = (x: number, y: number, z: number): V3 => [PX + x, y, z];
const sx = (x: number, y: number, z: number): V3 => [SX + x, y, z];
const nx = (x: number, y: number, z: number): V3 => [NX + x, y, z];

export const camAt = (id: number, f: number): Cam => {
  let cam: Cam;
  switch (id) {
    case 1: cam = path([ // the clothesline: the striped shirt, then whip to the pink one which drains white
      { f: 0, pos: cy(-0.9, 1.75, 1.3), look: cy(-0.55, 2.3, LINE_Z), fov: 46, roll: 0.03 },
      { f: W.pinkW, d: 8, pos: cy(0.3, 1.85, 0.6), look: cy(0.55, 2.3, LINE_Z), fov: 40, roll: -0.03 },
      { f: 110, d: 26, e: "s", pos: cy(0.4, 1.9, 0.2), look: cy(0.55, 2.28, LINE_Z), fov: 38 },
    ], f); break;
    case 2: cam = path([ // the 1903 pitch below the Alps -> the students in pink line up for the photo
      { f: 113, pos: pp(24, 3.2, 6.5), look: pp(12, 1.6, -1.5), fov: 54 },
      { f: 190, d: 70, e: "s", pos: pp(18.6, 1.4, 4.2), look: pp(13.6, 1.05, 0), fov: 50 },
    ], f); break;
    case 3: cam = path([ // the washerwoman scrubs; and they wash; and they wash
      { f: 276, pos: cy(0.3, 1.45, 1.6), look: cy(0.0, 1.05, -1.9), fov: 46 },
      { f: W.wash1, e: "cut", pos: cy(0.15, 1.4, 0.4), look: cy(0.0, 1.45, -1.9), fov: 44, roll: 0.04 },
      { f: W.wash2, e: "cut", pos: cy(-0.1, 1.4, 0.1), look: cy(0.0, 1.5, -1.9), fov: 44, roll: -0.04 },
      { f: 408, d: 24, e: "s", pos: cy(0.0, 1.42, 0.3), look: cy(0.0, 1.45, -1.9), fov: 44 },
    ], f); break;
    case 4: cam = path([ // the pink is almost gone
      { f: 410, pos: pp(17.6, 1.35, 3.6), look: pp(13.6, 1.1, 0), fov: 50, roll: 0.04 },
      { f: 470, d: 50, e: "s", pos: pp(17.0, 1.3, 3.0), look: pp(13.6, 1.12, 0), fov: 48, roll: -0.03 },
    ], f); break;
    case 5: cam = path([ // they all point at Savage
      { f: 471, pos: pp(17.4, 1.35, 3.4), look: pp(13.6, 1.1, 0), fov: 50 },
      { f: W.savage + 4, d: 10, pos: pp(16.4, 1.5, 0.8), look: pp(13.2, 1.4, 0.0), fov: 40 },
      { f: 556, d: 40, e: "s", pos: pp(16.1, 1.5, 0.7), look: pp(13.2, 1.45, 0.0), fov: 38 },
    ], f); break;
    case 6: cam = path([ // the study: he writes the letter; the envelope flies out of the window
      { f: 559, pos: sx(0.4, 1.55, 0.9), look: sx(0.45, 1.0, -1.2), fov: 50 },
      { f: W.notts, d: 20, pos: sx(0.45, 1.3, -0.35), look: sx(0.45, 0.78, -1.1), fov: 46 },
      { f: 640, d: 20, e: "s", pos: sx(0.45, 1.5, 0.9), look: sx(0.2, 1.3, -1.6), fov: 52 },
    ], f); break;
    case 7: cam = path([ // the crate drops in front of the students
      { f: 661, pos: pp(18.4, 1.2, 3.8), look: pp(13.8, 1.3, 0), fov: 52 },
      { f: W.caja + 2, d: 6, pos: pp(17.8, 1.0, 3.2), look: pp(14.2, 0.9, 0.5), fov: 48, roll: 0.03 },
    ], f); break;
    case 8: cam = path([ // the crate opens: stripes fly out; the question mark
      { f: 729, pos: pp(18.4, 1.25, 3.2), look: pp(14.0, 1.3, 0.2), fov: 50, roll: -0.04 },
      { f: W.rosas, d: 30, e: "s", pos: pp(17.8, 1.35, 2.8), look: pp(13.8, 1.4, 0.1), fov: 48, roll: 0.06 },
    ], f); break;
    case 9: cam = path([ // Nottingham: the friend cheers in his black-and-white scarf
      { f: 805, pos: nx(0.15, 1.45, 1.4), look: nx(0.1, 1.25, -1.6), fov: 50 },
      { f: 870, d: 60, e: "s", pos: nx(0.15, 1.4, 0.7), look: nx(0.1, 1.28, -1.6), fov: 48 },
    ], f); break;
    case 10: cam = path([ // he packs his own team's stripes and winks
      { f: 873, pos: nx(0.4, 1.5, 0.6), look: nx(0.1, 1.0, -1.2), fov: 50 },
      { f: W.rayas, d: 8, pos: nx(0.3, 1.4, 0.2), look: nx(0.1, 1.05, -1.2), fov: 46, roll: 0.03 },
      { f: 966, d: 40, e: "s", pos: nx(0.2, 1.42, 0.35), look: nx(0.1, 1.15, -1.3), fov: 46 },
    ], f); break;
    case 11: cam = path([ // the students in stripes, proud; the empty crate is kicked away
      { f: 969, pos: pp(18.8, 1.4, 4.4), look: pp(13.6, 1.15, 0), fov: 50 },
      { f: 1062, d: 80, e: "s", pos: pp(17.6, 1.3, 3.4), look: pp(13.6, 1.15, 0), fov: 50 },
    ], f); break;
    case 12: cam = path([ // the trophies pile up
      { f: 1065, pos: [0.5, 1.05, 3.4], look: [0.5, 1.15, 0], fov: 52 },
      { f: 1160, d: 90, e: "s", pos: [0.5, 1.2, 3.9], look: [0.5, 1.35, 0], fov: 54 },
    ], f); break;
    case 13: cam = path([ // 2011: fireworks over the new stadium; two striped teams; the handshake
      { f: 1163, pos: [-4, 9, 26], look: [0, 3, 0], fov: 56 },
      { f: 1228, d: 60, e: "s", pos: [0, 1.9, 7.5], look: [0, 1.3, 0], fov: 52 },
      { f: W.invito, e: "cut", pos: [0.0, 1.5, 3.4], look: [0.0, 1.3, 0], fov: 46 },
      { f: 1316, d: 70, e: "s", pos: [0.0, 1.45, 3.0], look: [0.0, 1.32, 0], fov: 46 },
    ], f); break;
    case 14: cam = path([ // the pink kit today
      { f: 1319, pos: [1.6, 1.1, 3.6], look: [0.0, 1.2, 0], fov: 48, roll: 0.03 },
      { f: 1448, d: 120, e: "s", pos: [-0.6, 1.2, 3.0], look: [0.0, 1.3, 0], fov: 46, roll: -0.03 },
    ], f); break;
    default: cam = path([ // the washing machine: still bright pink
      { f: 1450, pos: cy(0.5, 1.45, 1.8), look: cy(0.35, 1.05, -1.4), fov: 50 },
      { f: W.destine + 2, d: 6, pos: cy(0.45, 1.45, 1.3), look: cy(0.45, 1.35, -1.3), fov: 48, roll: 0.03 },
      { f: TOTAL, d: 50, e: "s", pos: cy(0.45, 1.45, 1.15), look: cy(0.45, 1.38, -1.3), fov: 48 },
    ], f, 0.0024); break;
  }
  const k = kick(f);
  return { ...cam, pos: [cam.pos[0], cam.pos[1] + k, cam.pos[2]], look: [cam.look[0], cam.look[1] + k * 0.6, cam.look[2]] };
};

/** light lens blur only (user rule: never blurry) */
export const dofAt = (f: number): { cInf: number; focus?: (f: number) => V3 } => {
  const id = shotAt(f).id;
  if (id === 1) return { cInf: 3 };
  if (id === 6 || id === 9 || id === 10) return { cInf: 3 };
  return { cInf: 0 };
};

// ---------------- real scene lights (point lights, max 6) + screen-space finishing ----------------
export type Lamp = { p: V3; c: string; i: number; d: number };
export const lampsAt = (id: number, f: number): Lamp[] => {
  const s = SHOTS[id - 1], L: Lamp[] = [];
  void f;
  if (s.place === "study") { L.push({ p: sx(1.0, 0.95, -1.2), c: "#ffc070", i: 2.2, d: 4 }); L.push({ p: sx(-1.15, 1.6, -1.4), c: "#e6eeff", i: 2.0, d: 5 }); L.push({ p: sx(0.3, 2.3, 0.8), c: "#ffe0b0", i: 1.0, d: 5 }); }
  if (s.place === "parlour") { L.push({ p: nx(-1.6, 0.5, -0.8), c: "#ff9a50", i: 2.0, d: 4 }); L.push({ p: nx(-1.15, 1.6, -1.4), c: "#e6eeff", i: 1.6, d: 5 }); L.push({ p: nx(0.3, 2.3, 0.8), c: "#ffe0b0", i: 1.1, d: 5 }); }
  return L.slice(0, 6);
};
export type Pool = { p: V3; r: number };
export type Glow = { p: V3; r: number; col: string; a: number };
export type Lighting = { wash?: { col: string; a: number }; pools: Pool[]; glows: Glow[]; vig: number; beams?: number; tint?: { col: string; a: number } };
export const lightingAt = (id: number, f: number): Lighting => {
  const s = SHOTS[id - 1], L: Lighting = { pools: [], glows: [], vig: s.light === "flood" ? 0.34 : 0.26 };
  if (s.place === "court") L.beams = 0.35;
  if (s.place === "study") L.glows.push({ p: sx(1.0, 0.92, -1.2), r: 0.4, col: "#ffcf80", a: 0.35 });
  if (s.place === "parlour") L.glows.push({ p: nx(-1.68, 0.4, -0.8), r: 0.5, col: "#ffa860", a: 0.35 });
  if (id === 12) L.beams = 0.4;
  if (id === 14) L.beams = 0.35 * ramp(f, 1330, 1345);
  if (id === 15 && f >= W.destine - 6) L.glows.push({ p: cy(0.75, 1.3, -0.95), r: 0.5, col: "#ffd0e8", a: 0.5 * ramp(f, W.destine - 6, W.destine) });
  return L;
};
