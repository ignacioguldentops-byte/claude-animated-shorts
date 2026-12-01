// "La jaula": timeline (voice_u timing), sets and cameras. Blender coordinates: Z up, metres.
// Each set lives in its own .blend at the origin: arena (cage centre, mat top z = MATZ), office, warehouse.
import { TOTAL as T_ } from "./timing";
export const FPS = 30;
/** The story below is written in the frames of the first voice take ("old" frames). The final hook line is D0 frames
 *  longer and line 8 (the Chuck Norris film) D8 frames longer: shot 1 is staged in final frames (0..HOOK_END), shot 12
 *  is stretched, everything else is shifted. toOld() maps a final frame to the story frame. */
export const D0 = 18, D8 = 24, OLD_TOTAL = 1526, HOOK_END = 82 + D0;
export const TOTAL = OLD_TOTAL + D0 + D8;
if (T_ !== TOTAL) throw new Error(`timing.ts TOTAL ${T_} != ${TOTAL}`);
export const toOld = (fn: number) => fn < 976 + D0 ? fn - D0 : fn < 1116 + D0 + D8 ? 976 + (fn - 976 - D0) * 140 / (140 + D8) : fn - D0 - D8;
export type V3 = [number, number, number];
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const u = clamp01(x); return u * u * u * (u * (u * 6 - 15) + 10); };
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const lerp3 = (a: V3, b: V3, t: number): V3 => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
export const ramp = (f: number, a: number, b: number) => clamp01((f - a) / (b - a));
export const MATZ = 1.06;

export type SetId = "arena" | "office" | "warehouse";
export type Variant = "octagon" | "ring" | "moat" | "electric" | "descend" | "none";
export type ShotDef = { id: number; a: number; b: number; set: SetId; v: Variant };
export const SHOTS: ShotDef[] = [
  { id: 1, a: 0, b: 82, set: "arena", v: "octagon" },       // hook: why has the UFC cage no crocodiles?
  { id: 2, a: 82, b: 172, set: "office", v: "none" },       // 1993, Art Davie, an ad man
  { id: 3, a: 172, b: 264, set: "office", v: "none" },      // wants the wildest fighting tournament in the world
  { id: 4, a: 264, b: 396, set: "office", v: "none" },      // with Rorion Gracie, jiu-jitsu master: where will they fight?
  { id: 5, a: 396, b: 478, set: "arena", v: "ring" },       // a boxing ring? no:
  { id: 6, a: 478, b: 582, set: "arena", v: "ring" },       // a fighter could fly out through the ropes onto the crowd
  { id: 7, a: 582, b: 700, set: "arena", v: "moat" },       // first idea: a moat. with crocodiles
  { id: 8, a: 700, b: 756, set: "office", v: "none" },      // too much? fine:
  { id: 9, a: 756, b: 840, set: "arena", v: "electric" },   // an electrified fence with barbed wire
  { id: 10, a: 840, b: 922, set: "arena", v: "descend" },   // or a cage of death coming down from the roof
  { id: 11, a: 922, b: 976, set: "office", v: "none" },     // wait... so what did they do?
  { id: 12, a: 976, b: 1116, set: "warehouse", v: "none" }, // the art director, Jason Cusson, a Chuck Norris film
  { id: 13, a: 1116, b: 1226, set: "warehouse", v: "none" },// builds an eight-sided chain-link cage in a warehouse
  { id: 14, a: 1226, b: 1298, set: "arena", v: "octagon" }, // 12 November, Denver
  { id: 15, a: 1298, b: 1398, set: "arena", v: "octagon" }, // the cage that looks like the wildest thing in sport
  { id: 16, a: 1398, b: OLD_TOTAL, set: "arena", v: "octagon" },// was the calmest idea of the meeting
];
export const shotAt = (f: number) => SHOTS.find((s) => f >= s.a && f < s.b) ?? SHOTS[SHOTS.length - 1];
export const shotById = (id: number) => SHOTS.find((s) => s.id === id)!;

// ---------------- beats (frames, from the narration) ----------------
export const W = {
  peli: 55, hookQ: 78, davie: 137, publicista: 158, bestia: 228, gracie: 273, jiujitsu: 313, sienta: 334, pelear: 378,
  ring: 406, no: 432, volando: 483, cuerdas: 514, publico: 541, foso: 624, crocs: 668, demasiado: 704, vale: 728, valla: 748,
  alambre: 797, jaulaM: 851, bajando: 880, techo: 904, espera: 927, hicieron: 952, veras: 980, cusson: 1026, chuck: 1092,
  construye: 1119, ocho: 1174, tela: 1198, doce: 1235, denver: 1278, salvaje: 1364, tranquila: 1447, reunion: 1472,
};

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
export const KICKS: number[] = [W.no, W.publico, W.crocs, W.alambre + 6, W.techo + 4, W.hicieron, W.ocho, W.denver, W.tranquila];
const kick = (f: number, id: number) => { for (const k of id === 1 ? [W.peli] : KICKS) { const d = f - k; if (d >= 0 && d < 7) return (d % 2 ? -1 : 1) * 0.04 * (1 - d / 7); } return 0; };
const M = MATZ;

export const camAt = (id: number, f: number): Cam => {
  let cam: Cam;
  switch (id) {
    case 1: cam = path([ // crane over the fence down into the octagon; crash in on the VHS tape at "peli"
      { f: 0, pos: [3.0, -9.7, 5.9], look: [0.0, 0.5, 1.6], fov: 44, roll: 0.03 },
      { f: 46, d: 44, e: "s", pos: [2.0, -7.7, 4.9], look: [0.0, 0.5, 1.75], fov: 44, roll: -0.01 },
      { f: W.peli + 4, d: 7, pos: [1.45, -7.3, 4.2], look: [1.0, -5.2, 3.92], fov: 52, roll: 0.02 },
    ], f); break;
    case 2: cam = path([ // the office: Davie at his desk on the phone
      { f: 82, pos: [1.9, -3.4, 1.55], look: [0.0, 1.0, 1.15], fov: 52 },
      { f: 168, d: 80, e: "s", pos: [1.0, -2.6, 1.45], look: [0.0, 1.0, 1.2], fov: 48 },
    ], f); break;
    case 3: cam = path([ // close on Davie, the wild idea in a bubble
      { f: 172, pos: [-0.7, -1.2, 1.35], look: [0.0, 1.1, 1.52], fov: 50 },
      { f: W.bestia, d: 8, pos: [-0.55, -0.85, 1.4], look: [0.05, 1.1, 1.58], fov: 48 },
    ], f); break;
    case 4: cam = path([ // Gracie comes in and sits; both at the desk
      { f: 264, pos: [0.3, -3.7, 1.7], look: [1.2, 0.3, 1.1], fov: 52 },
      { f: 392, d: 110, e: "s", pos: [-0.5, -3.3, 1.55], look: [0.55, 0.45, 1.1], fov: 52 },
    ], f); break;
    case 5: cam = path([ // the boxing ring
      { f: 396, pos: [-1.2, -9.3, 2.5], look: [0.0, 0.0, 1.7], fov: 48 },
      { f: W.no, d: 8, pos: [-1.0, -8.2, 2.1], look: [0.0, 0.0, 1.9], fov: 46 },
    ], f); break;
    case 6: cam = path([ // the fighter flies out over the ropes into the front row
      { f: 478, pos: [2.4, -7.8, 1.9], look: [0.0, -1.0, 2.0], fov: 50 },
      { f: W.publico + 4, d: 46, e: "s", pos: [2.2, -7.6, 1.6], look: [-1.9, -6.8, 1.1], fov: 52 },
    ], f); break;
    case 7: cam = path([ // the moat round the platform, crocodiles surface
      { f: 582, pos: [-2.0, -10.0, 3.2], look: [0.0, -4.5, 1.0], fov: 48 },
      { f: W.crocs, d: 8, pos: [-1.0, -8.3, 2.4], look: [0.3, -5.4, 1.1], fov: 56 },
      { f: 698, d: 24, e: "s", pos: [-0.8, -8.1, 2.3], look: [0.3, -5.4, 1.15], fov: 56 },
    ], f); break;
    case 8: cam = path([ // the whiteboard: crocodiles crossed out, a fence drawn
      { f: 700, pos: [-0.75, -0.1, 1.6], look: [-0.75, 2.45, 1.5], fov: 50 },
      { f: 754, d: 50, e: "s", pos: [-0.77, 0.15, 1.58], look: [-0.77, 2.45, 1.5], fov: 50 },
    ], f); break;
    case 9: cam = path([ // electric fence with barbed wire: zap
      { f: 756, pos: [2.5, -9.6, 1.6], look: [0.4, -4.2, 2.3], fov: 46 },
      { f: W.alambre + 6, d: 6, pos: [1.8, -8.0, 1.8], look: [0.3, -4.3, 2.2], fov: 42 },
    ], f); break;
    case 10: cam = path([ // the death cage comes down from the roof
      { f: 840, pos: [2.4, -8.0, 1.5], look: [0.0, 0.0, 6.0], fov: 60 },
      { f: W.techo + 4, d: 40, e: "s", pos: [2.0, -7.6, 1.7], look: [0.0, 0.0, 2.3], fov: 54 },
    ], f); break;
    case 11: cam = path([ // "wait...": both stare at us
      { f: 922, pos: [-0.7, -3.5, 1.5], look: [0.5, 0.45, 1.25], fov: 52 },
      { f: W.hicieron, d: 6, pos: [-0.55, -3.1, 1.45], look: [0.5, 0.45, 1.3], fov: 50 },
    ], f); break;
    case 12: cam = path([ // the warehouse: Cusson and the TV, side by side
      { f: 976, pos: [-3.8, -6.6, 1.5], look: [-7.6, -4.4, 1.3], fov: 48 },
      { f: 1060, d: 70, e: "s", pos: [-4.3, -6.2, 1.45], look: [-7.6, -4.3, 1.3], fov: 48 },
      { f: W.chuck + 6, d: 8, pos: [-4.7, -6.0, 1.5], look: [-7.34, -4.57, 1.55], fov: 50 },
    ], f); break;
    case 13: cam = path([ // building the octagon: posts, chain-link, sparks
      { f: 1116, pos: [4.6, -9.6, 2.1], look: [1.4, -3.6, 1.3], fov: 50 },
      { f: 1222, d: 100, e: "s", pos: [3.6, -9.4, 2.4], look: [0.8, -2.8, 1.3], fov: 52 },
    ], f); break;
    case 14: cam = path([ // Denver: the reveal, flashes everywhere
      { f: 1226, pos: [-6.0, -16.0, 7.5], look: [0.0, 0.0, 1.5], fov: 50 },
      { f: 1296, d: 66, e: "s", pos: [-3.6, -11.5, 4.0], look: [0.0, 0.0, 1.7], fov: 48 },
    ], f); break;
    case 15: cam = path([ // low through the chain-link at the two fighters
      { f: 1298, pos: [1.2, -6.4, 1.35], look: [0.0, 0.4, 2.0], fov: 50, roll: 0.03 },
      { f: W.salvaje + 2, d: 64, e: "s", pos: [0.4, -5.6, 1.3], look: [0.0, 0.4, 2.1], fov: 48, roll: -0.02 },
    ], f); break;
    default: cam = path([ // the crocodile in the crowd with popcorn
      { f: 1398, pos: [-0.4, -6.9, 2.5], look: [1.0, -10.5, 1.75], fov: 50 },
      { f: W.tranquila + 4, d: 50, e: "s", pos: [0.5, -8.0, 2.1], look: [1.0, -10.5, 1.8], fov: 46 },
    ], f); break;
  }
  return { ...cam, roll: cam.roll + kick(f, id) };
};
void M;
