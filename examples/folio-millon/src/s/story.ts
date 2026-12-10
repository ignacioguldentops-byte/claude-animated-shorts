// "El folio": the timeline and the camera of every shot (cuts; crash zooms where a beat lands).
import { TOTAL } from "./timing";
export type V3 = [number, number, number];
export type Cam = { pos: V3; look: V3; fov: number; roll: number };
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
export const ramp = (f: number, a: number, b: number) => smooth((f - a) / (b - a));
export { TOTAL };
// ---------------------------------------------------------------- places
/** the bar (bar.py of the cochinillo reel): the counter runs along x at y 0.9..1.5, its top at z 1.17 */
export const CT = 1.17;
export const TONI_P: V3 = [0.05, 1.95, 0.3];             // Toni behind the counter (on the duckboard)
export const RICO_P: V3 = [0.1, 0.1, 0];                 // the millionaire in front of it, between two stools
export const PAPER: V3 = [0.05, 1.6, 1.34];              // the sheet in Toni's hands
export const STK: V3 = [0.05, 1.25, CT];                 // the sheet folded on the counter (the diagram)
export const TWN: V3 = [0, 4, 4.4];                      // the town: the tower's foot on the bar's roof
export const SPX: V3 = [0, 14, -1.5];                    // space: the tower's foot inside the small Earth
export const MXO = 300;                                  // the Moon
export const LAND: V3 = [MXO - 0.55, 3.4, 0];            // where the tower touches the Moon
export const EARTH: V3 = [MXO - 3, 90, 30];
export const EVA_P: V3 = [0, 3, 0];
// ---------------------------------------------------------------- the camera
type Seg = { a: number; set: string; cam: (f: number) => Cam };
const at = (px: number, py: number, pz: number, lx: number, ly: number, lz: number, fov: number): Cam => ({ pos: [px, py, pz], look: [lx, ly, lz], fov, roll: 0 });
const shake = (c: Cam, f: number, a: number, n = 8, k = 0.03): Cam => { const t = f - a; if (t < 0 || t >= n) return c; const s = k * (1 - t / n);
  return { ...c, look: [c.look[0] + s * Math.sin(t * 2.9), c.look[1], c.look[2] + s * Math.cos(t * 3.7)] }; };
/** Toni seen from the customers' side */
const toni = (fov: number, dz = 0, dx = 0) => at(0.05 + dx, -0.55, 1.78, 0.05 + dx, 1.95, 1.62 + dz, fov);
/** the millionaire seen from behind the counter (screen right = -x) */
const rico = (fov: number, cx = 0.0) => at(cx, 2.42, 1.62, cx, 0.1, 1.52, fov);
/** the height of the paper tower over the bar's roof in the town shot */
export const towerTop = (f: number) => 16 + 62 * ramp(f, 409, 440) + (f >= 440 ? 1.2 * Math.sin((f - 440) * 0.5) * Math.exp(-(f - 440) / 7) : 0);
const SEGS: Seg[] = [
  // 0 "Si doblas este folio diez veces": the millionaire holds up a sheet of paper
  { a: 0, set: "bar", cam: (f) => { const z = ramp(f, 0, 6), w = ramp(f, 6, 54); return shake(rico(lerp(lerp(54, 47, z), 44, w)), f, 35, 6, 0.02); } },
  // 1 "te doy un millón": the briefcase opens on the counter
  { a: 55, set: "bar", cam: (f) => { const w = ramp(f, 55, 77); return shake(at(-0.05, 2.32, lerp(1.78, 1.74, w), -0.05, 0.9, 1.38, lerp(58, 55, w)), f, 59, 7, 0.03); } },
  // 2 "Toni, el camarero, se ríe"
  { a: 78, set: "bar", cam: (f) => toni(lerp(42, 40, ramp(f, 78, 132))) },
  // 3 "una, dos, tres... y a la séptima": he folds; a little closer at each fold
  { a: 133, set: "bar", cam: (f) => { const k = ramp(f, 133, 136) + ramp(f, 146, 149) + ramp(f, 160, 163) + ramp(f, 173, 183); return toni(40 - 1.0 * k, -0.015 * k); } },
  // 4 "no puede": crash zoom, he strains
  { a: 184, set: "bar", cam: (f) => { const z = ramp(f, 184, 190); return shake(toni(lerp(43, 36, z), -0.05), f, 199, 9, 0.04); } },
  // 5 "Espera...": Toni puzzled
  { a: 215, set: "bar", cam: (f) => { const z = ramp(f, 215, 221); return toni(lerp(46, 39, z), -0.02); } },
  // 6 "¿por qué no puede?": the millionaire smiles
  { a: 235, set: "bar", cam: (f) => { const z = ramp(f, 235, 241), w = ramp(f, 241, 256); return rico(lerp(lerp(50, 40, z), 38, w), 0.1); } },
  // 7 "Verás: cada doblez duplica el grosor": the sheet folded on the counter, seen edge-on
  { a: 257, set: "bar", cam: (f) => { const w = ramp(f, 257, 314); return shake(shake(shake(at(0.05, lerp(-0.5, -0.4, w), 1.62, 0.05, 1.25, 1.3, 36), f, 279, 5, 0.012), f, 291, 5, 0.012), f, 303, 5, 0.012); } },
  // 8 "Siete dobleces: ciento veintiocho capas": it grows
  { a: 315, set: "bar", cam: (f) => { const w = ramp(f, 315, 345), px = ramp(f, 313, 321); return shake(at(lerp(0.05, 0.2, px), lerp(-0.4, -0.8, w), lerp(1.62, 1.6, w), lerp(0.05, 0.2, px), 1.25, lerp(1.3, 1.53, w), lerp(36, 40, w)), f, 343, 8, 0.03); } },
  // 9 "¿Y si pudiera seguir?": through the ceiling
  { a: 379, set: "bar", cam: (f) => { const w = ramp(f, 379, 400); return shake(shake(at(0.0, lerp(-0.9, -1.9, w), lerp(1.5, 1.35, w), 0.25, 1.4, lerp(1.6, 2.25, w), lerp(40, 54, w)), f, 392, 10, 0.06), f, 400, 8, 0.05); } },
  // 10 "Con veintitrés, casi un kilómetro": the town; the camera climbs with the tower
  { a: 409, set: "town", cam: (f) => { const T = TWN[2] + towerTop(f), w = ramp(f, 409, 444), z = lerp(3, T - 7, w); return shake(at(lerp(0, -1.5, w), -16, z, 0, 4, lerp(8, T - 2.5, w), lerp(54, 50, w)), f, 440, 8, 0.25); } },
  // 11 "Con treinta, llega al espacio"
  { a: 463, set: "space", cam: (f) => { const w = ramp(f, 463, 512); return shake(at(lerp(0.15, -0.1, w), lerp(5.6, 6.3, w), 1.0, 0, 14, lerp(0.5, 0.85, w), 44), f, 477, 8, 0.1); } },
  // 12 "Y con cuarenta y dos... a la Luna"
  { a: 513, set: "space", cam: (f) => { const w = ramp(f, 513, 545); return shake(at(MXO + 0.1, lerp(-3.4, -2.6, w), 1.5, MXO + 0.1, 3.4, lerp(2.6, 1.9, w), 50), f, 545, 10, 0.12); } },
  // 13 "¿El récord? Doce.": the school corridor
  { a: 560, set: "hall", cam: (f) => { const z = ramp(f, 560, 566); return at(0, 0.4, 1.55, 0, 3, 1.52, lerp(56, 47, z)); } },
  // 14 "Lo logró una estudiante": crash zoom
  { a: 592, set: "hall", cam: (f) => { const z = ramp(f, 592, 598), w = ramp(f, 598, 628); return at(0, 0.4, 1.55, 0.0, 3, 1.6, lerp(lerp(47, 37, z), 35.5, w)); } },
  // 15 "con un kilómetro de papel higiénico": the roll comes down the corridor
  { a: 629, set: "hall", cam: (f) => { const w = ramp(f, 629, 674); return at(lerp(1.5, 1.3, w), -1.8, lerp(0.8, 1.15, w), lerp(0.2, 0, w), lerp(16, 3, w), lerp(0.9, 1.0, w), lerp(48, 46, w)); } },
  // 16 "Toni volvió con el rollo"
  { a: 675, set: "bar", cam: (f) => { const z = ramp(f, 675, 681); return toni(lerp(50, 44, z), -0.06, 0.03); } },
  // 17 "Pero el trato decía": the millionaire and the contract
  { a: 713, set: "bar", cam: (f) => rico(lerp(49, 47, ramp(f, 713, 743)), -0.04) },
  // 18 "este folio": crash zoom on the contract
  { a: 744, set: "bar", cam: (f) => { const z = ramp(f, 744, 750); return rico(lerp(47, 24, z), lerp(-0.04, -0.3, z)); } },
  // 19 "¿Y tú...": Toni and his roll
  { a: 763, set: "bar", cam: () => toni(43, -0.06, 0.03) },
  // 20 "...a cuántas llegas?": the millionaire offers a new sheet (the first shot again)
  { a: 780, set: "bar", cam: (f) => { const z = ramp(f, 780, 786); return rico(lerp(54, 47, z)); } },
];
/** the camera at frame f */
export const camAt = (f: number): Cam => { let i = 0; for (let k = 0; k < SEGS.length; k++) if (f >= SEGS[k].a) i = k; return SEGS[i].cam(f); };
export const shotAt = (f: number) => { let i = 0; for (let k = 0; k < SEGS.length; k++) if (f >= SEGS[k].a) i = k; return { id: i, set: SEGS[i].set }; };
export const SHOTS = SEGS.map((s, i) => ({ id: i, a: s.a }));
