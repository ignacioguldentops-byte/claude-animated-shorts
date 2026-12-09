// "El espagueti": the timeline and the camera of every shot (whip pans where time or place jumps).
import { TOTAL } from "./timing";
export type V3 = [number, number, number];
export type Cam = { pos: V3; look: V3; fov: number; roll: number };
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
export const ramp = (f: number, a: number, b: number) => smooth((f - a) / (b - a));
const L3 = (a: V3, b: V3, t: number): V3 => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
export { TOTAL };
// ---------------------------------------------------------------- places (see spag.py)
export const GXO = 100, LXO = 200;                       // the physicist's kitchen, the lab
export const SL = 0.70, SN = 28;                         // the hero spaghetti: length (m) and links
export const MZ = 1.2, MY = 2.05;                        // the machine's axis in the lab: height and depth
// ---------------------------------------------------------------- the camera
type Seg = { a: number; whip?: number; cut?: boolean; cam: (f: number) => Cam };
const at = (px: number, py: number, pz: number, lx: number, ly: number, lz: number, fov: number): Cam => ({ pos: [px, py, pz], look: [lx, ly, lz], fov, roll: 0 });
const shake = (c: Cam, f: number, a: number, n = 8, k = 0.03): Cam => { const t = f - a; if (t < 0 || t >= n) return c; const s = k * (1 - t / n);
  return { ...c, look: [c.look[0] + s * Math.sin(t * 2.9), c.look[1], c.look[2] + s * Math.cos(t * 3.7)] }; };
const SEGS: Seg[] = [
  // 0 "Si doblas un espagueti, casi nunca se parte en dos": Nico bends one over the table; it snaps in three
  { a: 0, cam: (f) => { const w = ramp(f, 0, 40), z = ramp(f, 40, 46); return shake(at(0, lerp(0.15, 0.5, w), 1.32, 0, 2.85, 1.26, lerp(lerp(40, 36, w), 39, z)), f, 40, 9, 0.05); } },
  // 1 "Y eso desesperó a un premio Nobel": the physicist's kitchen, broken spaghetti everywhere
  { a: 80, whip: 1, cam: (f) => { const w = ramp(f, 80, 130); return at(GXO + 0.3, lerp(0.0, 0.45, w), 1.45, GXO + 0.08, 2.95, 1.2, 44); } },
  // 2 "Nico solo quiere que quepan en la olla": Nico and the pot
  { a: 131, whip: -1, cam: (f) => { const w = ramp(f, 131, 185); return at(0.75, lerp(0.3, 0.6, w), 1.45, 0.75, 3.5, 1.38, 43); } },
  // 3 "los dobla... ¡y tres trozos!"
  { a: 186, cut: true, cam: (f) => { const w = ramp(f, 186, 204); return shake(at(-0.3, lerp(0.1, 0.35, w), 1.32, 0, 2.85, 1.24, 40), f, 204, 8, 0.05); } },
  // 4 "Siempre": the table full of pieces
  { a: 232, cut: true, cam: (f) => at(0, 0.7, 2.0 - 0.01 * (f - 232), 0, 1.95, 0.8, 42) },
  // 5 "Espera... ¿y el Nobel?": crash zoom on Nico
  { a: 245, cut: true, cam: (f) => { const z = ramp(f, 245, 253), w = ramp(f, 253, 281); return at(0, 0.3, 1.4, 0, 2.85, 1.42, lerp(lerp(52, 30, z), 33, w)); } },
  // 6 "Verás: Feynman pasó horas": the physicist at his table
  { a: 282, whip: 1, cam: (f) => shake(at(GXO - 0.15, 0.25, 1.36, GXO + 0.1, 2.95, 1.22, 36), f, 300, 6, 0.03) },
  // 7 "rompiendo espaguetis en una cocina": hours go by, the camera pulls back over the floor
  { a: 323, cam: (f) => { const w = ramp(f, 326, 372); return at(GXO + 0.1, lerp(0.25, -1.1, w), lerp(1.36, 1.95, w), GXO + 0.05, lerp(2.95, 2.3, w), lerp(1.22, 0.75, w), lerp(36, 50, w)); } },
  // 8 "y se rindió": the white flag
  { a: 375, cut: true, cam: (f) => { const w = ramp(f, 375, 394); return at(GXO + 0.3, lerp(0.5, 0.7, w), 1.4, GXO + 0.3, 2.95, 1.4, 42); } },
  // 9 "La respuesta tardó años": he sleeps, the calendar flies
  { a: 395, cut: true, cam: (f) => { const w = ramp(f, 395, 433); return at(GXO, lerp(-0.4, -0.1, w), 1.5, GXO + 0.05, 2.9, 1.08, 44); } },
  // 10 "al partirse, el espagueti da un latigazo... y se vuelve a romper": the slow replay, close on the right half
  { a: 434, cut: true, cam: (f) => { const w = ramp(f, 444, 458) * (1 - ramp(f, 498, 512)), z = ramp(f, 434, 441); return shake(shake(at(lerp(0, 0.14, w), -1.25, 1.3, lerp(0, 0.14, w), 1.0, 1.22, lerp(lerp(48, 37, z), 27, w)), f, 441, 6, 0.02), f, 500, 6, 0.02); } },
  // 11 "¿El truco?": the lab, two students and their machine
  { a: 528, cut: true, cam: (f) => { const w = ramp(f, 528, 545); return at(LXO, lerp(-0.7, -0.4, w), 1.8, LXO, 2.6, 1.55, 46); } },
  // 12 "Retuércelo casi una vuelta y dóblalo despacio: se parte en dos": close on the machine
  { a: 546, cam: (f) => { const w = ramp(f, 614, 630); return shake(at(LXO + 0.05, -0.1, 1.85, LXO + 0.05, MY, 1.5, lerp(42, 44, w)), f, 614, 8, 0.04); } },
  // 13 "Aunque la abuela de Nico, italiana": Nico with his two halves, the grandmother behind him
  { a: 639, whip: -1, cam: (f) => { const w = ramp(f, 639, 694); return at(0.1, lerp(0.0, 0.25, w), 1.4, 0.1, 2.9, 1.3, 40); } },
  // 14 "opina otra cosa": crash zoom on the grandmother and her wooden spoon
  { a: 695, cut: true, cam: (f) => { const z = ramp(f, 695, 702); return at(0.52, 0.8, 1.45, 0.53, 3.3, 1.45, lerp(50, 40, z)); } },
  // 15 "¿Y tú... los partes?": Nico in front of the table, the grandmother behind it
  { a: 725, cut: true, cam: (f) => { const w = ramp(f, 725, 780); return at(0, lerp(-1.7, -1.5, w), 1.3, 0, 1.1, 1.22, 44); } },
];
/** the camera at frame f: segments, smooth blends where a segment starts without a whip, whip pans where time jumps */
export const camAt = (f: number): Cam => {
  let i = 0; for (let k = 0; k < SEGS.length; k++) if (f >= SEGS[k].a) i = k;
  const S = SEGS[i]; let c = S.cam(f);
  if (i > 0 && S.whip === undefined && !S.cut && f < S.a + 8) { const p = SEGS[i - 1].cam(f), t = smooth((f - S.a) / 8); c = { pos: L3(p.pos, c.pos, t), look: L3(p.look, c.look, t), fov: lerp(p.fov, c.fov, t), roll: 0 }; }
  const whipTurn = (cam: Cam, a: number): Cam => {
    const dx = cam.look[0] - cam.pos[0], dy = cam.look[1] - cam.pos[1];
    return { ...cam, look: [cam.pos[0] + dx * Math.cos(a) - dy * Math.sin(a), cam.pos[1] + dx * Math.sin(a) + dy * Math.cos(a), cam.look[2]], roll: cam.roll + 0.18 * a };
  };
  const nx = SEGS[i + 1];
  if (nx && nx.whip !== undefined && f >= nx.a - 4) { const u = (f - (nx.a - 4)) / 4; c = whipTurn(c, -nx.whip * 1.2 * u * u); }
  if (S.whip !== undefined && f < S.a + 5) { const u = 1 - (f - S.a) / 5; c = whipTurn(c, S.whip * 1.2 * u * u); }
  return c;
};
export const shotAt = (f: number) => { let i = 0; for (let k = 0; k < SEGS.length; k++) if (f >= SEGS[k].a) i = k; return { id: i, set: "spag" }; };
export const SHOTS = SEGS.map((s, i) => ({ id: i, a: s.a }));
