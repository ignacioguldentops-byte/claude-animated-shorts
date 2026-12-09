// "El fenómeno Mariko Aoki": the timeline and the camera of every shot (whip pans where time or place jumps).
import { TOTAL } from "./timing";
export type V3 = [number, number, number];
export type Cam = { pos: V3; look: V3; fov: number; roll: number };
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
export const ramp = (f: number, a: number, b: number) => smooth((f - a) / (b - a));
const L3 = (a: V3, b: V3, t: number): V3 => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
export { TOTAL };
// ---------------------------------------------------------------- places (see libro.py)
export const OX = 100;                                   // the office's centre x
export const WC_Y = 11.85;                               // just in front of the WC door
export const QUEUE: [number, number][] = [[0.2, -1.15], [-0.3, -1.45], [-0.8, -1.15], [-1.3, -1.45]];
// ---------------------------------------------------------------- the camera
type Seg = { a: number; whip?: number; cam: (f: number) => Cam };
const at = (px: number, py: number, pz: number, lx: number, ly: number, lz: number, fov: number): Cam => ({ pos: [px, py, pz], look: [lx, ly, lz], fov, roll: 0 });
const shake = (c: Cam, f: number, a: number, n = 8, k = 0.03): Cam => { const t = f - a; if (t < 0 || t >= n) return c; const s = k * (1 - t / n);
  return { ...c, look: [c.look[0] + s * Math.sin(t * 2.9), c.look[1], c.look[2] + s * Math.cos(t * 3.7)] }; };
const SEGS: Seg[] = [
  // 0 "Si entras en una librería...": Mariko walks in from the street; "...te entran ganas": crash zoom on her face
  { a: 0, cam: (f) => { const w = ramp(f, 0, 40), z = ramp(f, 43, 49);
    return shake(at(0.25, lerp(4.7, 4.4, w), 1.3, lerp(0, -0.1, z), lerp(0.5, 2.2, z), lerp(1.1, 1.3, z), lerp(56, 40, z)), f, 45, 10, 0.04); } },
  // 1 "...de ir al baño": she dashes down the aisle to the WC, the door slams, zoom on the sign
  { a: 56, whip: 1, cam: (f) => { const z = ramp(f, 74, 81); return shake(at(0.3, 6.3, 1.4, 0, 12, lerp(1.25, 2.1, z), lerp(54, 34, z)), f, 74, 6, 0.05); } },
  // 2 "Japón, 1985": the street, pushing in on the bookshop's front while Mariko walks to the door
  { a: 83, whip: -1, cam: (f) => { const w = ramp(f, 83, 142); return at(lerp(3.2, 1.7, w), lerp(-7.6, -5.8, w), lerp(2.5, 1.6, w), 0.4, 0, lerp(2.9, 1.7, w), 58); } },
  // 3 "Mariko, veintinueve años": close on her at the door
  { a: 144, cam: (f) => { const w = ramp(f, 144, 190); return at(lerp(1.0, 0.9, w), lerp(-4.2, -3.9, w), 1.35, 0.3, -1.45, 1.2, 48); } },
  // 4 "entra a mirar libros... y tiene que salir corriendo": at the left shelves, then panning with her run to the WC
  { a: 192, whip: 1, cam: (f) => { const w = ramp(f, 238, 250), z = ramp(f, 192, 226);
    return shake(at(lerp(lerp(-0.7, -0.75, z), -0.5, w), lerp(lerp(3.7, 3.95, z), 4.8, w), 1.3, lerp(-1.75, -0.1, w), lerp(7.6, 12, w), lerp(1.15, 1.2, w), lerp(54, 52, w)), f, 229, 9, 0.04); } },
  // 5 "Le pasa siempre": three dashes to the WC in a row
  { a: 262, whip: -1, cam: (f) => shake(at(0, 7.0, 1.4, 0, 12, 1.3, 50), f, 262 + 9 * Math.floor((f - 262) / 9) + 7, 3, 0.04) },
  // 6 "Así que escribe una carta a una revista": Mariko by the red postbox
  { a: 290, whip: 1, cam: (f) => { const w = ramp(f, 290, 345); return at(lerp(0.85, 0.95, w), lerp(-4.4, -4.1, w), 1.35, 1.42, -1.1, 1.1, 54); } },
  // 7 "La revista la publica de broma...": the office, the editor laughing behind his desk
  { a: 347, whip: -1, cam: (f) => { const w = ramp(f, 347, 398); return at(OX + 0.3, lerp(1.4, 1.75, w), 1.35, OX - 0.12, 4.2, 1.42, 46); } },
  // 8 "...y le llueven cartas: ¡a mí también!": the letters bury him
  { a: 399, cam: (f) => { const w = ramp(f, 399, 440); return at(OX + 0.2, lerp(1.3, 1.5, w), 1.45, OX - 0.1, 4.2, 1.3, 50); } },
  // 9 "Le dedican catorce páginas": he comes out of the heap with the magazine
  { a: 443, cam: (f) => { const w = ramp(f, 443, 497); return at(OX + 0.15, lerp(1.6, 1.85, w), 1.4, OX - 0.1, 4.2, 1.55, 46); } },
  // 10 "Y al misterio le ponen su nombre: el fenómeno Mariko Aoki": the plaque over Mariko in the aisle
  { a: 498, whip: 1, cam: (f) => { const w = ramp(f, 498, 572); return at(0.2, lerp(1.6, 1.95, w), 1.35, 0, 5.0, lerp(1.4, 1.55, w), 58); } },
  // 11 "Espera... ¿por qué en una librería?": crash zoom on Mariko
  { a: 575, whip: -1, cam: (f) => { const z = ramp(f, 575, 582), w = smooth((f - 582) / 42); return at(-0.25 + 0.2 * w, 2.3 + 0.2 * w, 1.4, 0, 4.8, 1.48, lerp(lerp(66, 48, z), 51, w)); } },
  // 12 "Verás: unos dicen que es el olor de la tinta": she smells an open book at the right shelves
  { a: 624, whip: 1, cam: (f) => { const w = ramp(f, 624, 694); return at(lerp(0.55, 0.65, w), lerp(2.7, 3.0, w), 1.35, 1.55, 5.6, 1.3, 50); } },
  // 13 "Lo probaron en la tele... y nada": the TV, the bookseller watching by the counter
  { a: 696, whip: -1, cam: (f) => at(-0.9, 3.5 - 0.004 * (f - 696), 1.4, 1.35, 2.85, 1.8, 52) },
  // 14 "Otros, que es agacharse a mirar los libros de abajo": low at the bottom shelf
  { a: 737, whip: 1, cam: (f) => { const w = ramp(f, 737, 800); const u = 0.5 * ramp(f, 787, 792); return shake(at(lerp(-0.4, -0.5, w), lerp(7.5, 7.7, w) - 0.5 * u, lerp(1.05, 0.9, w) + 0.6 * u, lerp(-1.55, -1.4, 2 * u), 9.9, lerp(0.95, 0.7, w) + u, 52), f, 790, 9, 0.04); } },
  // 15 "Cuarenta años después, nadie sabe por qué": the scientist studies her in the aisle
  { a: 809, whip: -1, cam: (f) => { const w = ramp(f, 809, 868); return shake(at(0.1, lerp(3.2, 3.5, w), 1.35, 0, 6.4, 1.32, 54), f, 859, 8, 0.04); } },
  // 16 "Así que, por si acaso... elige una librería con baño": the queue at the door, then up to the neon sign
  { a: 872, whip: 1, cam: (f) => { const p = ramp(f, 872, 912), w = ramp(f, 912, 934);
    return at(lerp(lerp(-1.9, -0.3, p), 0.3, w), lerp(-4.5, -7.4, w), lerp(1.35, 1.9, w), lerp(lerp(-1.5, -0.2, p), -0.3, w), lerp(-1.2, 0, w), lerp(1.15, 2.9, w), 54); } },
  // 17 "¿Y a ti... te pasa?": the closed WC door, Mariko turns to the camera
  { a: 958, whip: -1, cam: (f) => { const w = ramp(f, 958, 1020); return at(0.28, lerp(8.1, 8.5, w), 1.4, 0.36, 11.2, 1.36, lerp(50, 45, w)); } },
];
/** the camera at frame f: segments, smooth blends where a segment starts without a whip, whip pans where time jumps */
export const camAt = (f: number): Cam => {
  let i = 0; for (let k = 0; k < SEGS.length; k++) if (f >= SEGS[k].a) i = k;
  const S = SEGS[i]; let c = S.cam(f);
  if (i > 0 && S.whip === undefined && f < S.a + 8) { const p = SEGS[i - 1].cam(f), t = smooth((f - S.a) / 8); c = { pos: L3(p.pos, c.pos, t), look: L3(p.look, c.look, t), fov: lerp(p.fov, c.fov, t), roll: 0 }; }
  const whipTurn = (cam: Cam, a: number): Cam => {
    const dx = cam.look[0] - cam.pos[0], dy = cam.look[1] - cam.pos[1];
    return { ...cam, look: [cam.pos[0] + dx * Math.cos(a) - dy * Math.sin(a), cam.pos[1] + dx * Math.sin(a) + dy * Math.cos(a), cam.look[2]], roll: cam.roll + 0.18 * a };
  };
  const nx = SEGS[i + 1];
  if (nx && nx.whip !== undefined && f >= nx.a - 4) { const u = (f - (nx.a - 4)) / 4; c = whipTurn(c, -nx.whip * 1.2 * u * u); }
  if (S.whip !== undefined && f < S.a + 5) { const u = 1 - (f - S.a) / 5; c = whipTurn(c, S.whip * 1.2 * u * u); }
  return c;
};
export const shotAt = (f: number) => { let i = 0; for (let k = 0; k < SEGS.length; k++) if (f >= SEGS[k].a) i = k; return { id: i, set: "libro" }; };
export const SHOTS = SEGS.map((s, i) => ({ id: i, a: s.a }));
