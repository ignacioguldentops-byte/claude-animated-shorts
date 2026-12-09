// "La tostada": the timeline and the camera of every shot (whip pans where time or place jumps).
import { TOTAL } from "./timing";
export type V3 = [number, number, number];
export type Cam = { pos: V3; look: V3; fov: number; roll: number };
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
export const ramp = (f: number, a: number, b: number) => smooth((f - a) / (b - a));
const L3 = (a: V3, b: V3, t: number): V3 => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
export { TOTAL };
// ---------------------------------------------------------------- places (see tosta.py)
export const SXO = 100, CXO = 200, GXO = 300;            // the study, the classroom, the garden
export const KIDS = [-0.62, 0, 0.62];                    // the children's x (from CXO), behind the bench
// ---------------------------------------------------------------- the camera
type Seg = { a: number; whip?: number; cut?: boolean; cam: (f: number) => Cam };
const at = (px: number, py: number, pz: number, lx: number, ly: number, lz: number, fov: number): Cam => ({ pos: [px, py, pz], look: [lx, ly, lz], fov, roll: 0 });
const shake = (c: Cam, f: number, a: number, n = 8, k = 0.03): Cam => { const t = f - a; if (t < 0 || t >= n) return c; const s = k * (1 - t / n);
  return { ...c, look: [c.look[0] + s * Math.sin(t * 2.9), c.look[1], c.look[2] + s * Math.cos(t * 3.7)] }; };
const SEGS: Seg[] = [
  // 0 "Si se te cae la tostada... cae por la mantequilla": from the right of the table, following the slice down to the floor
  { a: 0, cam: (f) => { const w = ramp(f, 20, 43), z = ramp(f, 46, 76);
    return shake(at(lerp(lerp(1.95, 1.8, w), 1.6, z), lerp(lerp(0.25, 0.8, w), 1.05, z), lerp(lerp(1.3, 0.85, w), 0.62, z), lerp(lerp(0.5, 1.0, w), 1.02, z), lerp(2.03, 2.2, z), lerp(lerp(0.86, 0.12, w), 0.14, z), lerp(46, 42, z)), f, 43, 9, 0.05); } },
  // 1 "Y la culpa es de tu mesa": low in front of the table, crash zoom, the stamp
  { a: 79, whip: 1, cam: (f) => { const w = ramp(f, 79, 115), z = ramp(f, 96, 102); return shake(at(0.0, lerp(-0.9, -0.6, w), 0.5, 0, 1.85, lerp(0.72, 0.78, w), lerp(58, 44, z)), f, 100, 9, 0.05); } },
  // 2 "Paco lo sufre cada mañana: codazo... ¡y al suelo!": Paco at breakfast, then down with the slice
  { a: 117, whip: -1, cam: (f) => { const p = ramp(f, 117, 159), w = ramp(f, 166, 183);
    return shake(at(lerp(0.2, 0.75, w), lerp(lerp(-0.45, -0.25, p), 0.55, w), lerp(1.32, 0.95, w), lerp(0.12, 1.0, w), lerp(2.45, 2.1, w), lerp(1.2, 0.12, w), lerp(46, 50, w)), f, 183, 8, 0.05); } },
  // 3 "Boca abajo. Siempre.": looking down at the floor, three mornings
  { a: 193, whip: 1, cam: (f) => shake(at(1.0, 0.75, 1.6, 1.0, 2.15, 0.0, 52), f, 193 + 12 * Math.min(2, Math.floor((f - 193) / 12)) + 5, 5, 0.04) },
  // 4 "Él culpa a la mantequilla": Paco points at the butter dish
  { a: 230, whip: -1, cam: (f) => { const w = ramp(f, 230, 265); return at(0.15, lerp(0.1, 0.3, w), 1.25, 0.0, 2.2, 1.1, 50); } },
  // 5 "A la mala suerte": his fist at the storm cloud
  { a: 266, cut: true, cam: (f) => { const w = ramp(f, 266, 290); return at(0.1, lerp(0.25, 0.4, w), 1.5, 0.12, 2.45, 1.6, 50); } },
  // 6 "Al gato": the innocent cat
  { a: 291, cut: true, cam: (f) => { const w = ramp(f, 291, 306); return at(1.15, 1.5, 0.5, 0.72, 2.85, 0.38, lerp(50, 46, w)); } },
  // 7 "Espera... ¿y la mesa qué tiene que ver?": crash zoom on Paco
  { a: 307, cut: true, cam: (f) => { const z = ramp(f, 307, 314), w = ramp(f, 327, 348); return at(0.12, 0.3, 1.4, 0.12, 2.45, lerp(1.38, 1.27, w), lerp(lerp(62, 40, z), 46, w)); } },
  // 8 "Verás: un físico inglés lo calculó": the study, the physicist at his blackboard
  { a: 362, whip: -1, cam: (f) => { const w = ramp(f, 362, 416); return at(SXO + 0.25, lerp(1.7, 2.05, w), 1.48, SXO + 0.13, 4.6, 1.5, 50); } },
  // 9 "Al resbalar del borde, la tostada gira... solo le da tiempo a media vuelta": the slow replay at the table's edge
  { a: 418, whip: 1, cam: (f) => { const w = ramp(f, 418, 540); return shake(at(lerp(1.8, 1.72, w), lerp(0.9, 1.0, w), lerp(0.95, 0.85, w), 0.9, 2.03, lerp(0.5, 0.42, w), 46), f, 538, 8, 0.04); } },
  // 10 "Mil niños la tiraron veintiún mil veces: casi dos de cada tres, boca abajo": the classroom, then down to the floor
  { a: 549, whip: -1, cam: (f) => { const p = ramp(f, 598, 622), w = ramp(f, 549, 660);
    return at(CXO, lerp(lerp(0.6, 0.75, w), -0.4, p), lerp(1.25, 1.9, p), CXO, lerp(3.9, 2.9, p), lerp(0.8, 0.25, p), lerp(59, 50, p)); } },
  // 11 "¿La solución? Una mesa de tres metros: ahí da la vuelta entera. Paco se la hizo.": the garden, craning up the table
  { a: 662, whip: 1, cam: (f) => { const c = ramp(f, 682, 722), w = ramp(f, 730, 782);
    return at(GXO + 0.9, lerp(lerp(-2.6, -0.4, c), 0.2, w), lerp(0.5, 3.3, c), lerp(GXO + 0.2, GXO + 0.15, c), lerp(3.0, 3.6, c), lerp(1.3, 3.45, c), lerp(60, 50, c)); } },
  // 12 "La tostada cayó perfecta... y Paco, encima": down with the slice (close on the landing), then back as Paco lands
  { a: 783, cam: (f) => { const w = ramp(f, 793, 815), q = w * w, b = ramp(f, 826, 840);
    return shake(shake(at(lerp(lerp(GXO + 2.6, GXO + 1.55, w), GXO + 1.78, b), lerp(lerp(0.6, 1.5, w), 0.4, b), lerp(lerp(3.0, 0.55, q), 0.8, b), lerp(lerp(GXO + 0.6, GXO + 1.3, w), GXO + 1.6, b), 3.2, lerp(lerp(3.0, 0.15, q), 0.74, b), lerp(50, lerp(46, 52, b), w)), f, 815, 6, 0.03), f, 842, 10, 0.07); } },
  // 13 "¿Y la tuya... cómo cae?": Paco sitting on the lawn with the slice on his head, the cat
  { a: 859, cam: (f) => { const w = ramp(f, 859, 925); return at(lerp(GXO + 1.78, GXO + 1.7, w), lerp(0.4, 0.65, w), 0.8, GXO + 1.6, 3.2, 0.74, lerp(52, 49, w)); } },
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
export const shotAt = (f: number) => { let i = 0; for (let k = 0; k < SEGS.length; k++) if (f >= SEGS[k].a) i = k; return { id: i, set: "tosta" }; };
export const SHOTS = SEGS.map((s, i) => ({ id: i, a: s.a }));
