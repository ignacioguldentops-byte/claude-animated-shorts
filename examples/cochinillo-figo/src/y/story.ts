// "El cochinillo": timeline (voice_y timing), sets and cameras. Blender coordinates: Z up, metres.
// Sets (one .blend each, at the origin): bar (counter along x at y 0.9..1.5), stadium (corner flag at the origin, pitch
// x,y >= 0, stand behind both lines), fede (the federation office: desk at y 0.28..1.02).
import { TOTAL as T_ } from "./timing";
export const FPS = 30;
export const TOTAL = T_;
export type V3 = [number, number, number];
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const u = clamp01(x); return u * u * u * (u * (u * 6 - 15) + 10); };
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const lerp3 = (a: V3, b: V3, t: number): V3 => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
export const ramp = (f: number, a: number, b: number) => clamp01((f - a) / (b - a));

export type SetId = "bar" | "stadium" | "fede";
export type ShotDef = { id: number; a: number; b: number; set: SetId };
export const SHOTS: ShotDef[] = [
  { id: 1, a: 0, b: 100, set: "stadium" },     // hook: the stadium nearly closed because of a piglet's head
  { id: 2, a: 100, b: 180, set: "bar" },       // Manolo has a bar next to the stadium
  { id: 3, a: 180, b: 298, set: "bar" },       // tonight it is packed: Clasico on the TV
  { id: 4, a: 298, b: 424, set: "stadium" },   // Figo is back: the idol who left in the dearest transfer in the world
  { id: 5, a: 424, b: 488, set: "bar" },       // in the bar they call him everything
  { id: 6, a: 488, b: 596, set: "stadium" },   // every time he goes to take a corner it rains everything
  { id: 7, a: 596, b: 712, set: "stadium" },   // lighters, mobiles, billiard balls... and a bottle of whisky
  { id: 8, a: 712, b: 826, set: "stadium" },   // the referee stops the match for a quarter of an hour
  { id: 9, a: 826, b: 924, set: "stadium" },   // and on the grass appears... a piglet's head
  { id: 10, a: 924, b: 978, set: "bar" },      // wait... and the punishment?
  { id: 11, a: 978, b: 1082, set: "fede" },    // the federation orders the stadium shut for two matches
  { id: 12, a: 1082, b: 1170, set: "fede" },   // the club appeals, appeals and appeals again
  { id: 13, a: 1170, b: 1256, set: "fede" },   // and it all ends in a 4,000 euro fine
  { id: 14, a: 1256, b: 1330, set: "stadium" },// the stadium never shut for a single day
  { id: 15, a: 1330, b: 1406, set: "bar" },    // and who took a piglet to a football match?
  { id: 16, a: 1406, b: TOTAL, set: "bar" },   // Manolo says he knows nothing
];
export const shotAt = (f: number) => SHOTS.find((s) => f >= s.a && f < s.b) ?? SHOTS[SHOTS.length - 1];

// ---------------- beats (frames, from the narration) ----------------
export const W = {
  cierran: 27, campnou: 42, cabeza: 64, cochinillo0: 78, manolo: 108, alfiler: 241, clasico: 273,
  figo: 312, idolo: 337, sefue: 349, madrid: 362, fichaje: 386, caro: 396, mundo: 412,
  llaman: 444, campo: 494, corner: 548, llueve: 569, mecheros: 598, moviles: 622, billar: 642, botella: 676, whisky: 690,
  arbitro: 723, para: 733, cuarto: 752, manda: 781, vestuario: 804, cesped: 845, aparece: 858, cabeza2: 877, cochinillo: 893,
  espera: 932, castigo: 956, veras: 984, ordena: 1021, cerrar: 1031, dos: 1059, recurre1: 1103, recurre2: 1123, recurre3: 1157,
  multa: 1203, cuatromil: 1215, nocerro: 1283, undia: 1300, quien: 1340, cochinillo3: 1357, dice: 1422, nosabe: 1441,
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
export const KICKS: number[] = [W.cabeza + 4, W.clasico, W.caro, W.llaman + 6, 610, 631, 656, 698, W.para, W.cabeza2 + 4, W.castigo, W.cerrar, W.recurre1, W.recurre2, W.recurre3, W.cuatromil, W.nocerro, W.nosabe + 4];
const kick = (f: number) => { for (const k of KICKS) { const d = f - k; if (d >= 0 && d < 7) return (d % 2 ? -1 : 1) * 0.035 * (1 - d / 7); } return 0; };

/** where the piglet's head lies, next to the corner flag */
export const HEAD: V3 = [0.95, 0.7, 0];
/** the tray on the bar counter and Manolo's spot behind it */
export const TRAY: V3 = [-0.08, 1.3, 1.125]; export const MANOLO_P: V3 = [0.55, 1.95, 0];

export const camAt = (id: number, f: number): Cam => {
  let cam: Cam;
  switch (id) {
    case 1: cam = path([ // crane down over the corner; crash in on the head at "cabeza"
      { f: 0, pos: [9.0, 10.5, 6.2], look: [0.0, 0.0, 2.6], fov: 50, roll: 0.03 },
      { f: 52, d: 50, e: "s", pos: [5.2, 5.6, 2.0], look: [0.5, 0.4, 1.1], fov: 48, roll: -0.01 },
      { f: W.cabeza + 4, d: 7, pos: [2.5, 2.3, 0.72], look: [0.95, 0.7, 0.3], fov: 40, roll: 0.02 },
    ], f); break;
    case 2: cam = path([ // Manolo behind his counter
      { f: 100, pos: [-1.1, -3.1, 1.62], look: [0.3, 1.7, 1.38], fov: 50 },
      { f: 178, d: 76, e: "s", pos: [-0.35, -1.7, 1.52], look: [0.3, 1.9, 1.42], fov: 48 },
    ], f); break;
    case 3: cam = path([ // the bar packed; whip to the TV at "Clasico"
      { f: 180, pos: [-3.95, -3.75, 1.95], look: [1.0, 0.8, 1.5], fov: 64 },
      { f: 262, d: 80, e: "s", pos: [-3.6, -3.45, 1.9], look: [1.2, 0.9, 1.55], fov: 62 },
      { f: W.clasico + 2, d: 8, pos: [1.9, -0.3, 2.05], look: [3.54, 2.2, 2.45], fov: 34 },
    ], f); break;
    case 4: { // Figo walks to the corner under the boos: the camera tracks him
      const x = lerp(6.0, 2.6, smooth(ramp(f, 298, 424)));
      cam = { pos: [x + 1.5, 5.1 - 0.4 * ramp(f, 298, 424), 1.6], look: [x - 0.35, 1.3, 1.4], fov: 48, roll: 0 }; break;
    }
    case 5: cam = path([ // the bar shouts at the TV
      { f: 424, pos: [-2.7, -3.6, 1.75], look: [0.5, -0.6, 1.62], fov: 56 },
      { f: W.llaman + 6, d: 8, pos: [-2.3, -3.2, 1.72], look: [0.5, -0.6, 1.68], fov: 52 },
    ], f); break;
    case 6: cam = path([ // the corner: he places the ball, the first things fall
      { f: 488, pos: [4.6, 5.3, 1.55], look: [1.0, 0.7, 1.1], fov: 50 },
      { f: 592, d: 100, e: "s", pos: [3.7, 4.4, 1.45], look: [1.0, 0.8, 1.15], fov: 50 },
    ], f); break;
    case 7: cam = path([ // the list of objects
      { f: 596, pos: [3.1, 3.7, 1.35], look: [1.05, 0.8, 1.1], fov: 52 },
      { f: W.botella - 2, d: 60, e: "s", pos: [3.0, 3.5, 1.3], look: [1.05, 0.8, 1.15], fov: 52 },
      { f: 698, d: 7, pos: [2.7, 3.1, 1.2], look: [1.3, 1.2, 0.9], fov: 46 },
    ], f); break;
    case 8: cam = path([ // the referee stops it; everybody off
      { f: 712, pos: [5.8, 5.0, 1.6], look: [2.4, 1.1, 1.35], fov: 50 },
      { f: W.para, d: 7, pos: [5.5, 4.7, 1.58], look: [2.4, 1.1, 1.45], fov: 48 },
      { f: 822, d: 44, e: "s", pos: [6.2, 5.0, 1.6], look: [3.4, 1.3, 1.35], fov: 50 },
    ], f); break;
    case 9: cam = path([ // low over the littered grass to the head
      { f: 826, pos: [4.6, 3.6, 0.6], look: [2.2, 1.7, 0.2], fov: 48 },
      { f: 870, d: 42, e: "s", pos: [3.0, 2.5, 0.62], look: [1.2, 0.9, 0.25], fov: 48 },
      { f: W.cabeza2 + 4, d: 7, pos: [2.15, 1.75, 0.55], look: [0.95, 0.7, 0.3], fov: 40 },
    ], f); break;
    case 10: cam = path([ // "wait...": Manolo and a customer stare at us
      { f: 924, pos: [0.55, -1.7, 1.58], look: [0.55, 1.9, 1.55], fov: 38 },
      { f: W.castigo, d: 6, pos: [0.55, -1.3, 1.58], look: [0.55, 1.9, 1.57], fov: 36 },
    ], f); break;
    case 11: cam = path([ // the federation: the gavel comes down
      { f: 978, pos: [1.8, -3.0, 1.6], look: [0.0, 0.9, 1.25], fov: 52 },
      { f: W.cerrar, d: 7, pos: [1.3, -2.2, 1.5], look: [0.0, 0.95, 1.4], fov: 48 },
    ], f); break;
    case 12: cam = path([ // the appeals pile up
      { f: 1082, pos: [-1.7, -2.5, 1.5], look: [0.1, 0.7, 1.15], fov: 50 },
      { f: 1166, d: 80, e: "s", pos: [-1.5, -2.2, 1.5], look: [0.1, 0.7, 1.3], fov: 50 },
    ], f); break;
    case 13: cam = path([ // the fine
      { f: 1170, pos: [-1.3, -2.9, 1.5], look: [0.05, 0.8, 1.3], fov: 50 },
      { f: W.cuatromil, d: 7, pos: [-1.05, -2.5, 1.5], look: [0.05, 0.8, 1.4], fov: 50 },
    ], f); break;
    case 14: cam = path([ // the stadium, open and roaring
      { f: 1256, pos: [8.2, 9.6, 4.6], look: [0.0, 0.0, 3.3], fov: 52 },
      { f: W.nocerro, d: 8, pos: [7.0, 8.2, 3.9], look: [0.0, 0.0, 3.6], fov: 50 },
    ], f); break;
    case 15: cam = path([ // the bar shrugs; pan towards Manolo
      { f: 1330, pos: [-3.4, -3.7, 1.72], look: [-0.4, -0.6, 1.5], fov: 54 },
      { f: 1402, d: 70, e: "s", pos: [-2.7, -3.2, 1.66], look: [0.3, 0.5, 1.5], fov: 52 },
    ], f); break;
    default: cam = path([ // Manolo whistles next to a headless roast
      { f: 1406, pos: [0.2, -1.5, 1.5], look: [0.3, 1.8, 1.42], fov: 46 },
      { f: W.nosabe + 4, d: 7, pos: [0.0, -0.9, 1.45], look: [0.08, 1.5, 1.36], fov: 48 },
    ], f); break;
  }
  return { ...cam, roll: cam.roll + kick(f) };
};
