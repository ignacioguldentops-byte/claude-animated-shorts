// "La empanada": timeline (voice_e timing), sets and cameras. Blender coordinates: Z up, metres.
// Sets (one .blend each): campo (the touchline: pitch y < 0, dugout seats at y 2.5..2.9, terrace behind), bar (the clubhouse
// bar: counter along x at y 0.9..1.5, back wall y 3), despacho (the hearing room: table at y 0.9..1.6, back wall y 2.5).
import { TOTAL as T_ } from "./timing";
export const FPS = 30;
export const TOTAL = T_;
export type V3 = [number, number, number];
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const u = clamp01(x); return u * u * u * (u * (u * 6 - 15) + 10); };
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const lerp3 = (a: V3, b: V3, t: number): V3 => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
export const ramp = (f: number, a: number, b: number) => clamp01((f - a) / (b - a));

export type SetId = "campo" | "bar" | "despacho";
export type ShotDef = { id: number; a: number; b: number; set: SetId };
export const SHOTS: ShotDef[] = [
  { id: 1, a: 0, b: 98, set: "campo" },        // hook: eat a pie on the bench and you lose your job
  { id: 2, a: 98, b: 196, set: "campo" },      // Wayne, reserve keeper of a fifth-tier club
  { id: 3, a: 196, b: 228, set: "campo" },     // over a hundred kilos
  { id: 4, a: 228, b: 286, set: "campo" },     // he hoovers the dugouts
  { id: 5, a: 286, b: 322, set: "campo" },     // and never plays
  { id: 6, a: 322, b: 392, set: "bar" },       // until February 2017
  { id: 7, a: 392, b: 454, set: "campo" },     // the Cup brings Arsenal
  { id: 8, a: 454, b: 504, set: "bar" },       // and half the world watches on TV
  { id: 9, a: 504, b: 572, set: "campo" },     // minute 82, no substitutions left
  { id: 10, a: 572, b: 680, set: "campo" },    // he takes out a pie and eats it live
  { id: 11, a: 680, b: 752, set: "bar" },      // next day he leaves the club in tears
  { id: 12, a: 752, b: 806, set: "campo" },    // wait... over a pie?
  { id: 13, a: 806, b: 856, set: "bar" },      // a bookmaker
  { id: 14, a: 856, b: 944, set: "bar" },      // paid 8 to 1 that he would eat a pie on TV
  { id: 15, a: 944, b: 982, set: "bar" },      // and Wayne knew
  { id: 16, a: 982, b: 1050, set: "despacho" }, // the FA: he influenced a bet
  { id: 17, a: 1050, b: 1118, set: "despacho" }, // a fine and two months out
  { id: 18, a: 1118, b: 1166, set: "campo" },  // Arsenal won 2-0
  { id: 19, a: 1166, b: 1228, set: "bar" },    // and the bookmaker?
  { id: 20, a: 1228, b: 1312, set: "campo" },  // it sponsored the home shirt that night
  { id: 21, a: 1312, b: TOTAL, set: "campo" }, // the keeper who never played lost his place for a snack
];
export const shotAt = (f: number) => SHOTS.find((s) => f >= s.a && f < s.b) ?? SHOTS[SHOTS.length - 1];

// ---------------- beats (frames, estimated from the narration) ----------------
export const W = {
  comes: 11, empanada0: 22, banquillo: 39, quedas: 57, trabajo: 68, wayne: 106, portero: 121, sutton: 148, quinta: 172, pesa: 196, cien: 210, pasa: 231, aspiradora: 241, nunca: 286, juega: 296,
  hasta: 324, febrero: 333, copa: 392, arsenal: 433, medio: 456, tele: 482, minuto: 507, ochenta: 515, yano: 543, cambios: 557, saca: 572, empanada: 590, come: 634, directo: 653,
  dia: 684, deja: 708, llorando: 723, espera: 757, por: 781, veras: 810, casa: 828, pagaba: 849, ocho: 858, wayne2: 878, empanada2: 901, tele2: 921, wayne3: 949, sabia: 958,
  fede: 990, manipulado: 1022, apuesta: 1040, multa: 1056, meses: 1072, futbol: 1084, arsenal2: 1124, dos: 1138, ycasa: 1170, era: 1215, patrocinaba: 1230, camiseta: 1250, noche: 1277,
  asi: 1315, portero2: 1328, nunca2: 1340, perdio: 1380, merendar: 1400,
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
export const KICKS: number[] = [W.empanada0 + 2, W.quedas, W.cien, W.arsenal, W.cambios + 2, W.empanada, W.come, W.directo, W.por, W.ocho, W.sabia, W.multa, W.dos, W.camiseta, W.merendar + 2];
const kick = (f: number) => { for (const k of KICKS) { const d = f - k; if (d >= 0 && d < 7) return (d % 2 ? -1 : 1) * 0.035 * (1 - d / 7); } return 0; };

// ---------------- fixed places ----------------
export const SEAT: V3 = [0, 2.44, 0.17];               // Wayne's seat in the dugout (sole of a seated figure)
export const FRONT: V3 = [0, 1.5, 0];                  // standing in front of the dugout
export const PIE: V3 = [0.7, 2.7, 0.47];               // the pie left on the next seat
export const BK: V3 = [0, 0.45, 0];                    // in front of the bar counter
/** x of Wayne hoovering along the dugout (shot 4) and walking away along the touchline (shot 21) */
export const wx4 = (f: number) => lerp(-1.25, 1.25, ramp(f, 228, 286));
export const wx21 = (f: number) => lerp(0.6, -5.4, smooth(ramp(f, 1312, W.perdio + 6)));

export const SAFE = 1.12;
export const camAt = (id: number, f: number): Cam => {
  let cam: Cam;
  switch (id) {
    case 1: cam = path([ // the bench from the pitch; crash in at "empanada"
      { f: 0, pos: [0.4, -1.0, 1.3], look: [0.05, 2.44, 0.97], fov: 50, roll: 0.02 },   // Wayne and his pie already big in the very first frame
      { f: W.empanada0 + 2, d: 7, pos: [0.3, -0.5, 1.22], look: [0.1, 2.44, 1.08], fov: 46, roll: -0.01 },
    ], f); break;
    case 2: cam = path([ // Wayne in front of his dugout
      { f: 98, pos: [0.6, -3.6, 1.5], look: [0, 1.5, 1.2], fov: 52 },
      { f: 184, d: 80, e: "s", pos: [0.3, -3.0, 1.45], look: [0, 1.5, 1.25], fov: 50 },
    ], f); break;
    case 3: cam = path([ // on the scale, from low
      { f: 196, pos: [-0.5, -2.4, 1.0], look: [0, 1.5, 1.15], fov: 54 },
      { f: W.cien + 1, d: 5, pos: [-0.4, -2.2, 1.05], look: [0, 1.5, 1.2], fov: 52 },
    ], f); break;
    case 4: { const x = wx4(f); cam = { pos: [x * 0.6, -2.8, 1.3], look: [x + 0.15, 1.9, 1.0], fov: 52, roll: 0 }; break; }
    case 5: cam = path([{ f: 286, pos: [0.4, -1.6, 1.25], look: [0.05, 2.44, 1.2], fov: 48 }], f, 0.003); break;
    case 6: cam = path([ // the clubhouse bar
      { f: 322, pos: [0.3, -3.85, 1.55], look: [0, 1.2, 1.4], fov: 58 },
      { f: W.febrero + 3, d: 8, pos: [0.2, -3.85, 1.55], look: [0, 1.2, 1.45], fov: 56 },
    ], f); break;
    case 7: cam = path([ // the visitors walk out; seen from the touchline
      { f: 392, pos: [0.3, -47.3, 1.3], look: [0, -53.2, 1.4], fov: 52 },
      { f: W.arsenal + 1, d: 7, pos: [0.2, -47.8, 1.25], look: [0, -53.2, 1.35], fov: 48 },
    ], f); break;
    case 8: cam = path([{ f: 454, pos: [0.6, -3.85, 1.5], look: [0.8, 2.9, 1.7], fov: 52 }, { f: W.tele, d: 20, e: "s", pos: [0.65, -3.6, 1.5], look: [0.8, 2.9, 1.75], fov: 50 }], f); break;
    case 9: cam = path([ // minute 82
      { f: 504, pos: [0.5, -2.8, 1.3], look: [0, 2.44, 1.25], fov: 50 },
      { f: W.cambios + 2, d: 8, pos: [0.4, -2.4, 1.28], look: [0, 2.44, 1.25], fov: 48 },
    ], f); break;
    case 10: cam = path([ // the pie comes out; live on air
      { f: 572, pos: [0.35, -1.9, 1.25], look: [0, 2.44, 1.2], fov: 48 },
      { f: W.empanada, d: 6, pos: [0.3, -1.3, 1.22], look: [0.05, 2.44, 1.22], fov: 46 },
      { f: W.directo, d: 5, pos: [0.3, -1.8, 1.24], look: [0, 2.44, 1.2], fov: 48 },
    ], f); break;
    case 11: cam = path([{ f: 680, pos: [0.3, -3.85, 1.45], look: [0.2, 0.5, 1.2], fov: 54 }, { f: 746, d: 60, e: "s", pos: [0.2, -3.85, 1.45], look: [0, -0.5, 1.2], fov: 54 }], f); break;
    case 12: cam = path([ // the pie on the seat
      { f: 752, pos: [0.2, 1.45, 0.9], look: [PIE[0], PIE[1], 0.62], fov: 40 },
      { f: W.por + 1, d: 6, pos: [0.38, 1.8, 0.84], look: [PIE[0], PIE[1], 0.62], fov: 38 },
    ], f); break;
    case 13: cam = path([
      { f: 806, pos: [0.25, -3.85, 1.45], look: [0.1, 0.45, 1.25], fov: 54 },
      { f: W.casa + 1, d: 7, pos: [0.2, -3.6, 1.42], look: [0.1, 0.45, 1.3], fov: 52 },
    ], f); break;
    case 14: cam = path([{ f: 856, pos: [0.4, -1.9, 1.45], look: [-0.9, 1.2, 1.3], fov: 44 }], f, 0.001); break;
    case 15: cam = path([
      { f: 944, pos: [0.3, -2.7, 1.45], look: [0.1, 0.45, 1.4], fov: 44 },
      { f: W.sabia + 1, d: 5, pos: [0.25, -2.2, 1.45], look: [0.1, 0.45, 1.42], fov: 42 },
    ], f); break;
    case 16: cam = path([{ f: 982, pos: [0.3, -2.6, 1.3], look: [0, 1.5, 1.02], fov: 52 }, { f: 1046, d: 60, e: "s", pos: [0.25, -2.3, 1.28], look: [0, 1.5, 1.02], fov: 50 }], f); break;
    case 17: cam = path([{ f: 1050, pos: [0.5, -1.7, 1.4], look: [0, 1.95, 1.3], fov: 46 }, { f: W.multa + 1, d: 4, pos: [0.4, -1.5, 1.4], look: [0, 1.95, 1.32], fov: 45 }], f); break;
    case 18: cam = path([{ f: 1118, pos: [-0.4, -47.3, 1.3], look: [0, -53.2, 1.5], fov: 52 }, { f: W.dos + 1, d: 5, pos: [-0.3, -47.7, 1.28], look: [0, -53.2, 1.5], fov: 50 }], f); break;
    case 19: cam = path([{ f: 1166, pos: [0.4, -3.85, 1.45], look: [0, 0.45, 1.3], fov: 52 }], f, 0.002); break;
    case 20: cam = path([ // the sponsor on the home shirts
      { f: 1228, pos: [0.3, -3.6, 1.35], look: [0, 1.45, 1.15], fov: 52 },
      { f: W.camiseta + 1, d: 7, pos: [0.2, -2.9, 1.3], look: [0, 1.45, 1.15], fov: 50 },
    ], f); break;
    default: { // away along the touchline, munching: the camera backs away in front of him
      const x = wx21(f), z = smooth(ramp(f, W.merendar, W.merendar + 8));
      cam = { pos: [x - 3.5, 0.55, 1.3], look: lerp3([x + 0.2, 1.4, 1.1], [x, 1.26, 1.4], z), fov: lerp(50, 40, z), roll: 0 }; break;
    }
  }
  // every framing is opened by SAFE so that faces and gag cards stay inside the phone-safe zone (platforms crop the edges)
  return { ...cam, fov: (360 / Math.PI) * Math.atan(Math.tan((cam.fov * Math.PI) / 360) * SAFE), roll: cam.roll + kick(f) };
};
