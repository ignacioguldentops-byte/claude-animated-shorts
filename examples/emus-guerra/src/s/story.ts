// "La guerra de los emús": the timeline, the truck's drive and the camera of every shot (whip pans where time or place jumps).
import { GRID, GZ } from "./geo";
import { TOTAL } from "./timing";
export type V3 = [number, number, number];
export type Cam = { pos: V3; look: V3; fov: number; roll: number };
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
export const ramp = (f: number, a: number, b: number) => smooth((f - a) / (b - a));
const L3 = (a: V3, b: V3, t: number): V3 => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
export { TOTAL };
// ---------------------------------------------------------------- the ground and the track
export const ground = (x: number, y: number) => {
  const gx = clamp01((x - GRID.x0) / GRID.d / (GRID.nx - 1)) * (GRID.nx - 1), gy = clamp01((y - GRID.y0) / GRID.d / (GRID.ny - 1)) * (GRID.ny - 1);
  const i = Math.min(GRID.nx - 2, Math.floor(gx)), j = Math.min(GRID.ny - 2, Math.floor(gy)), a = gx - i, b = gy - j, Z = (ii: number, jj: number) => GZ[jj * GRID.nx + ii];
  return lerp(lerp(Z(i, j), Z(i + 1, j), a), lerp(Z(i, j + 1), Z(i + 1, j + 1), a), b);
};
export const trkY = (x: number) => 2.5 * Math.sin(x / 47);
export const G = (x: number, y: number): V3 => [x, y, ground(x, y)];
// ---------------------------------------------------------------- places
export type XY = [number, number];
export const HOOK = { gun: [37.3, 1.5] as XY, sarg: [36.25, 4.0] as XY, arti: [36.7, 1.8] as XY, mayor: [37.7, 3.8] as XY };
export const BILLF: XY = [-41.0, 0.7];                 // Bill on the verge in front of his wheat, west of the yard
export const VERANDA = { bill: [-4.2, 26.6] as XY, phone: [-4.9, 27.93] as XY, zf: 0.66 };
export const TRUCK_STOP = -13.0;                       // the truck stops by the gate (rear axle x)
export const DAMH = { hay: [86.0, 18.5] as XY, sarg: [88.9, 16.9] as XY, arti: [89.8, 17.7] as XY, gun: [90.5, 16.6] as XY };
export const MAJ_Q: XY = [10.0, -10.0];               // "Espera...": the major among the emus in the eaten field
export const VIG: XY = [60.0, -14.0];                 // the lookout
export const END = { vig: [-6.0, 1.4] as XY, bill: [-8.7, 2.7] as XY, emu2: [-3.3, 2.9] as XY };
// ---------------------------------------------------------------- the truck
export type Truck = { x: number; y: number; z: number; h: number; p: number; r: number } | null;
const bump = (f: number, k: number) => k * (0.6 * Math.sin(f * 1.7) + 0.4 * Math.sin(f * 2.9 + 1));
const onTrack = (f: number, x: number, dir: number, b: number): Truck => {
  const y = trkY(x), z = ground(x, y), sl = Math.atan2(trkY(x + 1) - trkY(x - 1), 2), h = dir > 0 ? sl : Math.PI + sl;
  return { x, y, z: z + 0.02 + Math.abs(bump(f, b)) * 0.12, h, p: bump(f + 3, b) * 0.035, r: bump(f + 7, b) * 0.05 };
};
export const truckAt = (f: number): Truck => {
  if (f >= 298 && f < 365) { const d = Math.max(0, 316 - f); return onTrack(f, TRUCK_STOP - 0.9 * d - 0.012 * d * d, 1, f < 316 ? 1 : 0); }
  if (f >= 436 && f < 518) return onTrack(f, 58 + 0.5 * (f - 436), 1, 1);
  if (f >= 831 && f < 894) return onTrack(f, 44 - 0.45 * (f - 831), -1, 0.6);
  if (f >= 894 && f < 986) return onTrack(f, 15.6, -1, 0);
  return null;
};
/** a point on the truck (local: x forward from the rear axle, y left, z up) */
export const onTruck = (t: NonNullable<Truck>, lx: number, ly: number, lz: number): V3 => {
  const c = Math.cos(t.h), s = Math.sin(t.h); return [t.x + lx * c - ly * s, t.y + lx * s + ly * c, t.z + lz];
};
// ---------------------------------------------------------------- the camera
type Seg = { a: number; whip?: number; cam: (f: number) => Cam };
const at = (px: number, py: number, pz: number, lx: number, ly: number, lz: number, fov: number): Cam => ({ pos: [px, py, pz], look: [lx, ly, lz], fov, roll: 0 });
const SEGS: Seg[] = [
  // 0 "En 1932, Australia le declaró la guerra a unos pájaros": the major and the gun on the track, panning right with the fire to the emus
  { a: 0, cam: (f) => { const w = ramp(f, 72, 104), z = ramp(f, 0, 30);
    return at(lerp(37.0, 45.0, w), lerp(-1.8 + 0.5 * z, 0.3, w), lerp(1.2, 1.7, w), lerp(37.0, 50.0, w), lerp(3.0, 9.4, w), lerp(0.95, 1.3, w), lerp(lerp(62, 56, z), 50, w)); } },
  // 1 "...y perdió": the major sitting in the dust with a white flag, an emu wearing his hat
  { a: 116, whip: 1, cam: (f) => at(36.2, -1.6 + 0.02 * (f - 116), 1.35, 36.2, 3.0, 1.15, 54) },
  // 2 "Bill, granjero, planta su trigo": a crane down to Bill in his wheat
  { a: 133, whip: -1, cam: (f) => { const w = ramp(f, 133, 170);
    return at(lerp(-37.0, -40.6, w), lerp(-8.0, -3.4, w), lerp(6.0, 1.6, w), -41.0, lerp(2.0, BILLF[1], w), lerp(0.9, 1.45, w), lerp(54, 46, w)); } },
  // 3 "Y llegan veinte mil emús...": turning to the north-west, the herd pouring over the field
  { a: 192, whip: 1, cam: (f) => { const w = ramp(f, 192, 232); return at(-44.0, 0.5, 3.4, -47.0, 30.0, lerp(1.6, 0.9, w), lerp(50, 56, w)); } },
  // 4 "...a comérselo": around Bill, emus pecking at his wheat
  { a: 232, cam: (f) => at(-40.8, -3.9 + 0.01 * (f - 232), 1.6, -41.0, BILLF[1] + 1.0, 1.3, 54) },
  // 5 "Así que Bill llama al ejército": the veranda, Bill at the wall telephone
  { a: 250, whip: -1, cam: (f) => { const z = ramp(f, 250, 296); return at(lerp(-4.0, -4.6, z), lerp(21.2, 22.8, z), 1.85, -4.5, 27.4, 1.75, lerp(52, 44, z)); } },
  // 6 "Y llega el mayor Meredith... con dos ametralladoras": the truck arrives at the gate in a cloud of dust
  { a: 298, whip: 1, cam: (f) => { const w = ramp(f, 316, 362); return at(lerp(-5.6, -6.0, w), -3.6, 1.7, lerp(-15.0, -13.0, w), lerp(-1.0, -2.0, w), 1.6, lerp(50, 54, w)); } },
  // 7 "Dispara...": the gun on the track, the emus in the wheat
  { a: 365, whip: -1, cam: (f) => at(22.6 + 0.02 * (f - 365), -2.2, 1.45, 27.5, 6.0, 1.3, 56) },
  // 8 "...y los emús se separan en mil grupitos": high above, the group bursting apart
  { a: 401, cam: (f) => { const w = ramp(f, 401, 435); return at(29.5, lerp(-6.0, -9.0, w), lerp(6.0, 8.5, w), 31.0, 10.5, 0.0, 52); } },
  // 9 "Pone la ametralladora en un camión... pero los emús corren más": tracking the truck along the track
  { a: 436, whip: 1, cam: (f) => { const x = 58 + 0.5 * (f - 436) + 1.2; return at(x + 0.6, trkY(x) - 10.5, 2.0, x + 1.2, trkY(x) - 1.0, 1.3, 50); } },
  // 10 "Les espera en la charca, mil emús a tiro...": behind the haystack, the dam full of emus
  { a: 518, whip: -1, cam: (f) => { const w = ramp(f, 518, 580); return at(lerp(85.4, 86.2, w), lerp(10.6, 11.6, w), 3.3, lerp(91.5, 92.0, w), 26.0, 0.0, lerp(56, 52, w)); } },
  // 11 "...y la ametralladora se atasca": close on the gun
  { a: 584, cam: (f) => { const z = ramp(f, 606, 614); return at(lerp(90.35, 90.3, z), lerp(14.2, 14.5, z), 1.0, 90.25, 17.4, 0.6, lerp(56, 44, z)); } },
  // 12 "Espera... ¿cómo pierde un ejército contra unos pájaros?": crash zoom on the major among the emus
  { a: 625, whip: 1, cam: (f) => { const z = ramp(f, 625, 632), w = smooth((f - 632) / 70); return at(MAJ_Q[0] + 0.3 * w, MAJ_Q[1] - 5.4 + 0.6 * w, 1.6, MAJ_Q[0], MAJ_Q[1], 1.5, lerp(lerp(64, 40, z), 44, w)); } },
  // 13 "Verás: cada grupo tenía un emú vigía": low, looking up at the lookout
  { a: 707, whip: -1, cam: (f) => { const w = ramp(f, 707, 766); return at(lerp(VIG[0] + 1.5, VIG[0] + 0.9, w), VIG[1] - lerp(5.6, 4.2, w), 1.1, VIG[0] + 0.5, VIG[1], 1.8, lerp(56, 50, w)); } },
  // 14 "Veía un soldado... y avisaba a todos": the soldier sneaking in the wheat, then the lookout shouting, everybody runs
  { a: 768, cam: (f) => { const w = ramp(f, 786, 800); return at(lerp(68.0, VIG[0] + 1.4, w), lerp(-20.4, VIG[1] - 5.8, w), lerp(1.9, 1.6, w), lerp(65.6, VIG[0] + 0.6, w), lerp(-16.0, VIG[1], w), lerp(1.45, 1.6, w), lerp(44, 56, w)); } },
  // 15 "Al final, el ejército se retira": tracking the truck back west, the emus lining the fence
  { a: 831, whip: 1, cam: (f) => { const x = 44 - 0.45 * (f - 831); return at(x + 0.4, trkY(x) - 7.2, 3.0, x, trkY(x) + 2.0, 1.6, 54); } },
  // 16 "Y el mayor dice: con un ejército de emús, ganaría cualquier guerra": the major on the tailgate, his dream
  { a: 894, cam: (f) => { const w = ramp(f, 894, 930); return at(lerp(19.0, 18.4, w), trkY(17.6) - lerp(6.5, 5.0, w), lerp(1.8, 2.0, w), 17.6, trkY(17.6) + 0.2, lerp(1.6, 2.4, w), lerp(54, 56, w)); } },
  // 17 "Y hoy... el emú sigue en el escudo de Australia": the lookout with his medal at the gate, the shield
  { a: 986, whip: -1, cam: (f) => { const w = ramp(f, 986, 1040); return at(lerp(-5.2, -5.8, w), lerp(-5.4, -6.4, w), 1.55, -6.0, 3.0, lerp(1.9, 2.6, w), lerp(48, 56, w)); } },
];
/** the camera at frame f: segments, smooth blends where a segment starts without a whip, whip pans where time jumps */
export const camAt = (f: number): Cam => {
  let i = 0; for (let k = 0; k < SEGS.length; k++) if (f >= SEGS[k].a) i = k;
  const S = SEGS[i]; let c = S.cam(f);
  if (i > 0 && S.whip === undefined && f < S.a + 8) { const p = SEGS[i - 1].cam(f), t = smooth((f - S.a) / 8); c = { pos: L3(p.pos, c.pos, t), look: L3(p.look, c.look, t), fov: lerp(p.fov, c.fov, t), roll: 0 }; }
  const whipTurn = (cam: Cam, a: number): Cam => {
    const dx = cam.look[0] - cam.pos[0], dy = cam.look[1] - cam.pos[1];
    return { ...cam, look: [cam.pos[0] + dx * Math.cos(a) - dy * Math.sin(a), cam.pos[1] + dx * Math.sin(a) + dy * Math.cos(a), cam.look[2] + 0.2 * Math.abs(a) * Math.hypot(dx, dy)], roll: cam.roll + 0.18 * a };
  };
  const nx = SEGS[i + 1];
  if (nx && nx.whip !== undefined && f >= nx.a - 4) { const u = (f - (nx.a - 4)) / 4; c = whipTurn(c, -nx.whip * 1.2 * u * u); }
  if (S.whip !== undefined && f < S.a + 5) { const u = 1 - (f - S.a) / 5; c = whipTurn(c, S.whip * 1.2 * u * u); }
  const gz = ground(c.pos[0], c.pos[1]) + 0.5; if (c.pos[2] < gz) c = { ...c, pos: [c.pos[0], c.pos[1], gz] };
  return c;
};
export const shotAt = (f: number) => { let i = 0; for (let k = 0; k < SEGS.length; k++) if (f >= SEGS[k].a) i = k; return { id: i, set: "emus" }; };
export const SHOTS = SEGS.map((s, i) => ({ id: i, a: s.a }));
