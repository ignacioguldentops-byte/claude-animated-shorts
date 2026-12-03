// "La cabra": timeline (voice_b timing), sets and cameras. Blender coordinates: Z up, metres.
// Sets (one .blend each): estadio (three zones: "puerta" the street and gate around the origin, facade at y = 3;
// "grada" the box seats, front row at y = 61; "campo" the field, home plate at (0, -60)) and taberna (Billy's tavern:
// counter along x at y 0.9..1.5, back wall y 3).
import { TOTAL as T_ } from "./timing";
export const FPS = 30;
export const TOTAL = T_;
export type V3 = [number, number, number];
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const u = clamp01(x); return u * u * u * (u * (u * 6 - 15) + 10); };
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const lerp3 = (a: V3, b: V3, t: number): V3 => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
export const ramp = (f: number, a: number, b: number) => clamp01((f - a) / (b - a));

export type SetId = "estadio" | "taberna";
export type ShotDef = { id: number; a: number; b: number; set: SetId };
export const SHOTS: ShotDef[] = [
  { id: 1, a: 0, b: 58, set: "estadio" },       // hook: throw a goat out of your ballpark...
  { id: 2, a: 58, b: 118, set: "estadio" },     // ...and 71 years of bad luck fall on you
  { id: 3, a: 118, b: 196, set: "taberna" },    // Chicago, 1945
  { id: 4, a: 196, b: 282, set: "taberna" },    // Billy has a tavern and a goat: Murphy
  { id: 5, a: 282, b: 370, set: "estadio" },    // the Cubs play the final, and they are ahead
  { id: 6, a: 370, b: 472, set: "estadio" },    // two tickets: one for him, one for the goat
  { id: 7, a: 472, b: 541, set: "estadio" },    // but they are thrown out
  { id: 8, a: 541, b: 581, set: "estadio" },    // the reason?
  { id: 9, a: 581, b: 617, set: "estadio" },    // the goat stinks
  { id: 10, a: 617, b: 687, set: "estadio" },   // wait... all that bad luck for this?
  { id: 11, a: 687, b: 788, set: "estadio" },   // they say Billy, furious, put a curse on them
  { id: 12, a: 788, b: 836, set: "estadio" },   // the Cubs will not win again
  { id: 13, a: 836, b: 890, set: "estadio" },   // and they lose the final
  { id: 14, a: 890, b: 976, set: "taberna" },   // the telegram: who stinks now?
  { id: 15, a: 976, b: 1086, set: "estadio" },  // the club tries everything: goats on the grass
  { id: 16, a: 1086, b: 1112, set: "estadio" }, // nothing
  { id: 17, a: 1112, b: 1194, set: "estadio" }, // until 2016, 71 years later
  { id: 18, a: 1194, b: 1228, set: "estadio" }, // champions
  { id: 19, a: 1228, b: 1305, set: "taberna" }, // and Billy's tavern? still open
  { id: 20, a: 1305, b: 1350, set: "taberna" }, // with a goat on the sign
  { id: 21, a: 1350, b: 1416, set: "estadio" }, // the goat that did not see the game...
  { id: 22, a: 1416, b: TOTAL, set: "estadio" }, // ...ended up more famous than the players
];
export const shotAt = (f: number) => SHOTS.find((s) => f >= s.a && f < s.b) ?? SHOTS[SHOTS.length - 1];

// ---------------- beats (frames, from voice_b/words.py) ----------------
export const W = {
  si: 4, echas: 9, cabra0: 24, estadio0: 40, caen: 62, setenta: 68, anos: 85, mala: 96, suerte: 102,
  chicago: 124, ano45: 146, billy: 205, taberna: 226, cabra1: 251, murphy: 264,
  cabs: 291, final: 317, beisbol: 330, van: 348, ganando: 354,
  billy2: 375, compra: 384, dos: 393, entradas: 399, unael: 417, el: 430, otra: 442, cabra2: 459,
  pero: 477, echan: 488, estadio1: 501, motivo: 546, lacabra: 585, apesta: 599,
  espera: 623, poreso: 644, suerte2: 671,
  veras: 693, dicen: 710, furioso: 738, solto: 758, maldicion: 774, loscabs: 792, no: 804, ganar: 822,
  pierden: 843, final2: 859, billy3: 896, manda: 908, telegrama: 919, dueno: 934, quien: 948, apesta2: 955, ahora: 963,
  club: 986, prueba: 997, todo: 1006, hasta: 1021, pasea: 1029, cabras: 1036, cesped: 1054, nada: 1092,
  hasta2: 1112, dosmil: 1120, dieciseis: 1131, setenta2: 1152, anos2: 1170, despues: 1178, campeones: 1197,
  ytaberna: 1234, billy4: 1246, sigue: 1282, abierta: 1291, con: 1309, cabra3: 1320, cartel: 1336,
  asi: 1359, lacabra2: 1377, novio: 1390, partido: 1403, acabo: 1420, famosa: 1434, jugadores: 1455,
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
export const KICKS: number[] = [W.echas + 1, W.cabra0 + 1, W.setenta, W.mala, W.murphy, W.ganando, W.cabra2 + 2, W.echan, W.apesta, W.maldicion, W.ganar, W.pierden + 2, W.apesta2, W.nada, W.setenta2, W.campeones, W.cabra3 + 2, W.famosa, W.jugadores];
const kick = (f: number) => { for (const k of KICKS) { const d = f - k; if (d >= 0 && d < 7) return (d % 2 ? -1 : 1) * 0.035 * (1 - d / 7); } return 0; };

// ---------------- fixed places ----------------
export const GATE: V3 = [0, 0.9, 0];                   // on the pavement in front of the gate (zone "puerta")
export const ROW: V3 = [0, 61.0, 0.17];                // sole of a figure seated in the front row (zone "grada")
export const HOME: V3 = [0, -57.8, 0];                 // on the grass in front of home plate (zone "campo")
export const BK: V3 = [0, 0.45, 0];                    // in front of the tavern counter
export const BAR: V3 = [0.05, 1.95, 0];                // behind the counter
export const SIGN: V3 = [-1.6, 0.87, 2.15];            // the hanging sign board of the tavern
/** x of the parade of shot 15 */
export const px15 = (f: number) => lerp(-1.2, 0.6, ramp(f, 976, 1086));

export const SAFE = 1.12;
export const camAt = (id: number, f: number): Cam => {
  let cam: Cam;
  switch (id) {
    case 1: cam = path([ // the goat at the gate, big from the first frame; crash in at "cabra"
      { f: 0, pos: [0.25, -2.0, 1.15], look: [0.05, 1.0, 1.0], fov: 50, roll: 0.02 },
      { f: W.cabra0 + 1, d: 7, pos: [0.25, -1.9, 1.05], look: [0.12, 1.0, 0.95], fov: 48, roll: -0.01 },
    ], f); break;
    case 2: cam = path([ // the players under the cloud
      { f: 58, pos: [0.3, -63.8, 1.4], look: [0, -57.8, 1.6], fov: 52 },
      { f: W.setenta, d: 5, pos: [0.25, -63.3, 1.4], look: [0, -57.8, 1.62], fov: 50 },
    ], f); break;
    case 3: cam = path([ // the tavern
      { f: 118, pos: [0.3, -3.85, 1.55], look: [0, 1.2, 1.4], fov: 58 },
      { f: W.ano45 - 2, d: 8, pos: [0.2, -3.85, 1.55], look: [0, 1.2, 1.45], fov: 56 },
    ], f); break;
    case 4: cam = path([ // Billy, then Murphy
      { f: 196, pos: [0.3, -3.3, 1.4], look: [0, 0.45, 1.2], fov: 50 },
      { f: W.cabra1 + 2, d: 7, pos: [0.15, -3.5, 1.15], look: [0.1, 0.4, 1.0], fov: 50 },
      { f: W.murphy + 1, d: 5, pos: [0.15, -3.3, 1.1], look: [0.1, 0.4, 0.98], fov: 50 },
    ], f); break;
    case 5: cam = path([ // the team
      { f: 282, pos: [0.4, -63.9, 1.4], look: [0, -57.8, 1.45], fov: 52 },
      { f: W.ganando + 1, d: 6, pos: [0.3, -63.4, 1.35], look: [0, -57.8, 1.5], fov: 50 },
    ], f); break;
    case 6: cam = path([ // two tickets
      { f: 370, pos: [0.2, -3.4, 1.3], look: [0, 0.9, 1.1], fov: 52 },
      { f: W.cabra2 + 3, d: 7, pos: [0.55, -2.0, 1.0], look: [0.55, 0.8, 0.85], fov: 46 },
    ], f); break;
    case 7: cam = path([ // the box seats
      { f: 472, pos: [0.1, 55.9, 1.3], look: [0.02, 61, 1.0], fov: 50 },
      { f: W.echan + 1, d: 6, pos: [0.1, 56.05, 1.28], look: [0.02, 61, 1.0], fov: 50 },
    ], f); break;
    case 8: cam = path([{ f: 541, pos: [0.1, -3.8, 1.35], look: [0, 1.0, 1.15], fov: 52 }], f, 0.002); break;
    case 9: cam = path([ // the goat stinks
      { f: 581, pos: [0.6, -2.6, 1.0], look: [0.62, 0.8, 0.9], fov: 46 },
      { f: W.apesta + 1, d: 5, pos: [0.6, -2.0, 0.95], look: [0.62, 0.8, 0.9], fov: 46 },
    ], f); break;
    case 10: cam = path([{ f: 617, pos: [0.2, -2.9, 1.0], look: [0.1, 0.8, 0.8], fov: 44 }], f, 0.0012); break;
    case 11: cam = path([ // the curse
      { f: 687, pos: [0.3, -3.4, 1.35], look: [0.2, 1.0, 1.25], fov: 52 },
      { f: W.furioso + 1, d: 7, pos: [0.2, -3.1, 1.35], look: [0.12, 1.0, 1.35], fov: 50 },
      { f: W.maldicion + 1, d: 5, pos: [0.2, -3.1, 1.25], look: [0.12, 1.0, 1.35], fov: 50, roll: 0.03 },
    ], f); break;
    case 12: cam = path([
      { f: 788, pos: [-0.3, -63.6, 1.2], look: [0, -57.8, 1.6], fov: 52 },
      { f: W.ganar + 1, d: 5, pos: [-0.25, -63.2, 1.2], look: [0, -57.8, 1.62], fov: 50 },
    ], f); break;
    case 13: cam = path([
      { f: 836, pos: [0.4, -63.4, 1.35], look: [0, -57.8, 1.45], fov: 50 },
      { f: W.pierden + 3, d: 5, pos: [0.35, -63.1, 1.35], look: [0, -57.8, 1.48], fov: 50 },
    ], f); break;
    case 14: cam = path([ // the telegram
      { f: 890, pos: [0.15, -3.4, 1.4], look: [0.08, 0.45, 1.2], fov: 50 },
      { f: W.quien, d: 6, pos: [0.15, -3.25, 1.38], look: [0.08, 0.45, 1.2], fov: 50 },
    ], f); break;
    case 15: { const x = px15(f); cam = { pos: [x * 0.6 + 0.1, -63.7, 1.2], look: [x - 0.08, -58.4, 0.95], fov: 52, roll: 0 }; break; }
    case 16: cam = path([{ f: 1086, pos: [0.3, -63.5, 1.35], look: [0, -57.8, 1.4], fov: 50 }, { f: W.nada + 1, d: 4, pos: [0.3, -63.3, 1.35], look: [0, -57.8, 1.42], fov: 50 }], f); break;
    case 17: cam = path([ // 2016; then the fan who waited
      { f: 1112, pos: [0.1, 55.0, 1.3], look: [0, 61, 1.1], fov: 52 },
      { f: W.setenta2 + 1, d: 6, pos: [0.2, 58.4, 1.15], look: [0, 61, 1.1], fov: 46 },
    ], f); break;
    case 18: cam = path([{ f: 1194, pos: [0.3, -63.8, 1.3], look: [0, -57.8, 1.6], fov: 52 }, { f: W.campeones + 1, d: 5, pos: [0.25, -63.3, 1.3], look: [0, -57.8, 1.62], fov: 50 }], f); break;
    case 19: cam = path([
      { f: 1228, pos: [0.15, -3.85, 1.5], look: [0.02, 1.0, 1.35], fov: 64 },
      { f: W.sigue + 1, d: 7, pos: [0.1, -3.85, 1.5], look: [0.02, 1.0, 1.38], fov: 62 },
    ], f); break;
    case 20: cam = path([ // the sign
      { f: 1305, pos: [0.3, -3.2, 1.5], look: [SIGN[0], SIGN[1], 2.0], fov: 44 },
      { f: W.cabra3 + 3, d: 6, pos: [0.1, -2.5, 1.55], look: [SIGN[0], SIGN[1], 2.1], fov: 40 },
    ], f); break;
    case 21: cam = path([{ f: 1350, pos: [0.3, -3.6, 1.2], look: [0.1, 0.9, 0.95], fov: 50 }, { f: 1412, d: 56, e: "s", pos: [0.25, -2.6, 1.05], look: [0.1, 0.9, 0.85], fov: 48 }], f); break;
    default: cam = path([ // the star
      { f: 1416, pos: [0.3, -63.4, 1.35], look: [0, -57.8, 1.25], fov: 52 },
      { f: W.famosa + 1, d: 6, pos: [0.25, -63.1, 1.3], look: [0, -57.8, 1.3], fov: 50 },
      { f: W.jugadores + 2, d: 6, pos: [0.2, -62.95, 1.3], look: [0, -57.8, 1.35], fov: 50 },
    ], f); break;
  }
  // every framing is opened by SAFE so that faces and gag cards stay inside the phone-safe zone (platforms crop the edges)
  return { ...cam, fov: (360 / Math.PI) * Math.atan(Math.tan((cam.fov * Math.PI) / 360) * SAFE), roll: cam.roll + kick(f) };
};
