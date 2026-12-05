// "La regata" (invented crews, real match-race rules): timeline, race time, the continuous camera. Blender: Z up, metres.
// bahia.blend: a bay; wind from +Y; start line y = 0 (committee boat (32, 0), pin (-32, 0)); boats rigged (see render.py).
import { BOFF } from "./boff";
import { TOTAL as T_ } from "./timing";
import { Y, B, boatAt, BState } from "./race";
export const FPS = 30;
export const TOTAL = T_;
export type V3 = [number, number, number];
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const u = clamp01(x); return u * u * u * (u * (u * 6 - 15) + 10); };
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const lerp3 = (a: V3, b: V3, t: number): V3 => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
export const ramp = (f: number, a: number, b: number) => clamp01((f - a) / (b - a));
const DG = Math.PI / 180;

// ---------------- beats (frames, from voice/words_B.txt) ----------------
export const W = {
  izquierda: 37, perder: 61, regata0: 75, ganando: 95,
  regata: 109, dos: 125, bruno: 136, amarillo: 160, lola: 177, azul: 203,
  salir: 227, persiguen: 245, circulos: 264, bocina: 297, salen: 311,
  bruno2: 328, delante: 342, tapa: 361, viento: 371, lola2: 382, tapan: 398, vira: 432,
  ella: 445, vira2: 453, el: 464, vira3: 469, vuelve: 490, el2: 505, vuelve2: 509,
  cruce: 533, casi: 546, chocan: 554, bandera: 568, amarilla: 580, bruno3: 597, vuelta: 618, entera: 627,
  espera: 640, porque: 665, el3: 670, ganando2: 691,
  veras: 706, derecha: 756, preferencia: 779, lola3: 802, tenia: 813, derecha2: 831,
  bruno4: 844, vuelta2: 861, lola4: 877, gana: 884, lado: 904, viento2: 915,
};
export const SECT: [number, string][] = [[0, "hook"], [109, "names"], [214, "circles"], [279, "horn"], [324, "cover"], [390, "tack1"],
  [441, "tack2"], [478, "tack3"], [521, "cross"], [568, "flag"], [640, "espera"], [706, "veras"], [844, "end"]];
export type SetId = "bahia";
export type ShotDef = { id: number; a: number; b: number; set: SetId };
export const SHOTS: ShotDef[] = SECT.map(([a], i) => ({ id: i + 1, a, b: i + 1 < SECT.length ? SECT[i + 1][0] : TOTAL, set: "bahia" as SetId }));
export const shotAt = (f: number) => SHOTS.find((s) => f >= s.a && f < s.b) ?? SHOTS[SHOTS.length - 1];

// ---------------- race time ----------------
/** the hook is a flash-forward (tau 425-533); "Verás:" rewinds and replays the crossing in slow motion, then jumps back */
export const tauAt = (f: number) => {
  if (f < W.regata) return 425 + f;
  if (f < 706) return f;
  if (f < 716) return lerp(705, 528, smooth((f - 706) / 10));
  if (f < 836) return 528 + (30 * (f - 716)) / 120;
  if (f < 846) return lerp(558, 712, smooth((f - 836) / 10));
  return f - 134;
};
export const REPLAY = (f: number) => f >= 706 && f < 846;
const boff = (tau: number): [number, number] => {
  const u = (tau - BOFF.t0) / BOFF.step, i = Math.max(0, Math.min(BOFF.dx.length - 2, Math.floor(u))), t = Math.max(0, Math.min(1, u - i));
  return [lerp(BOFF.dx[i], BOFF.dx[i + 1], t), lerp(BOFF.dy[i], BOFF.dy[i + 1], t)];
};
/** the boats' state; Lola's track carries the separation offset of tools/sep.py so the hulls never touch */
export const boat = (k: "Y" | "B", tau: number): BState => { if (k === "Y") return boatAt(Y, tau); const s = boatAt(B, tau), o = boff(tau); return { ...s, x: s.x + o[0], y: s.y + o[1] }; };
/** a smoothed point of a boat (for the camera): averaged over +-n frames of race time */
const sboat = (k: "Y" | "B", tau: number, n = 8): V3 => { let x = 0, y = 0, c = 0; for (let j = -n; j <= n; j += 2) { const s = boat(k, tau + j); x += s.x; y += s.y; c++; } return [x / c, y / c, 0]; };
/** boat local (x starboard, y bow, z up) -> world, with yaw, heel and a small bob */
export const bobZ = (k: "Y" | "B" | "R", tau: number) => 0.05 * Math.sin(tau / 9 + (k === "Y" ? 0 : k === "B" ? 2 : 4));
export const toWorld = (s: { x: number; y: number; psi: number; heel: number }, l: V3, bz = 0): V3 => {
  const h = s.heel * DG, p = s.psi * DG;
  const x1 = l[0] * Math.cos(h) + l[2] * Math.sin(h), z1 = -l[0] * Math.sin(h) + l[2] * Math.cos(h), y1 = l[1];
  return [s.x + x1 * Math.cos(p) - y1 * Math.sin(p), s.y + x1 * Math.sin(p) + y1 * Math.cos(p), z1 + bz];
};
// ---------------- the umpires' RIB: follows the pair from downwind, closes in for the incident ----------------
const ribRaw = (tau: number): V3 => {
  const a = sboat("Y", tau, 10), b = sboat("B", tau, 10), m: V3 = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0];
  const close = smooth(ramp(tau, 548, 566)) * (1 - smooth(ramp(tau, 640, 690)));
  const off: V3 = [lerp(-3, 4, close), lerp(-15, -8, close), 0];
  return [m[0] + off[0], m[1] + off[1], 0];
};
export const rib = (tau: number) => {
  let x = 0, y = 0, c = 0; for (let j = -24; j <= 0; j += 3) { const p = ribRaw(tau + j); x += p[0]; y += p[1]; c++; }
  const p0: V3 = [x / c, y / c, 0]; let x2 = 0, y2 = 0; c = 0; for (let j = -27; j <= -3; j += 3) { const p = ribRaw(tau + j); x2 += p[0]; y2 += p[1]; c++; }
  const vx = p0[0] - x2 / c, vy = p0[1] - y2 / c, v = Math.hypot(vx, vy) * 10;
  const psi = Math.atan2(-vx, vy) / DG;
  return { x: p0[0], y: p0[1], psi: v > 0.4 ? psi : 0, heel: 0, v };
};

// ---------------- the camera: always moving, keyed on the boats ----------------
export type Cam = { pos: V3; look: V3; fov: number; roll: number };
/** pm/lm: position/look anchor between Bruno (0) and Lola (1); R = the RIB; P = a fixed point.
 *  az: where the camera stands, deg: world (0 = south of the anchor, 90 = east) or relative to a boat's heading
 *  (rel: 0 = astern, 90 = starboard side, 180 = ahead, -90 = port side). */
type K = { f: number; pm?: number; lm?: number; pa?: "R" | V3; la?: "R" | V3; az: number; rel?: "Y" | "B"; dist: number; h: number; lz?: number; fov?: number; roll?: number; d?: number };
const anchor = (tau: number, m: number | undefined, fix: "R" | V3 | undefined): V3 => {
  if (fix === "R") { const r = rib(tau); return [r.x, r.y, 0]; }
  if (fix) return fix;
  const a = sboat("Y", tau), b = sboat("B", tau), w = m ?? 0.5; return lerp3(a, b, w);
};
const sPsi = (k: "Y" | "B", tau: number) => { let s = 0, c = 0; for (let j = -10; j <= 10; j += 2) { s += boat(k, tau + j).psi; c++; } return s / c; };
const camK = (k: K, f: number) => {
  const tau = tauAt(f), az = k.az + (k.rel ? sPsi(k.rel, tau) : 0);
  return { a: anchor(tau, k.pm, k.pa), l: anchor(tau, k.lm ?? k.pm, k.la ?? k.pa), az, dist: k.dist, h: k.h, lz: k.lz ?? 1.4, fov: k.fov ?? 50, roll: k.roll ?? 0 };
};
const KEYS: K[] = [
  // hook (flash-forward): Bruno at the helm, the wind swings to his left, then both: he is winning
  { f: 0, pm: 0, az: 150, rel: "Y", dist: 6.0, h: 2.1, lz: 1.5, fov: 52 },
  { f: 34, pm: 0, az: -95, rel: "Y", dist: 7.0, h: 2.4, lz: 1.6, fov: 54, d: 30 },
  { f: 66, pm: 0, lm: 0.35, az: -150, rel: "Y", dist: 16, h: 6.5, lz: 1.0, fov: 52, d: 26 },
  { f: 104, pm: 0.2, lm: 0.3, az: -170, rel: "Y", dist: 19, h: 8, lz: 1.0, fov: 50, d: 30 },
  // names: Bruno, then a fly-over to Lola, then up to the drone
  { f: 112, pm: 0, az: -150, rel: "Y", dist: 6.5, h: 2.0, lz: 1.5, fov: 52, d: 4 },
  { f: 150, pm: 0, az: -115, rel: "Y", dist: 6.5, h: 2.2, lz: 1.5, fov: 52 },
  { f: 182, pm: 1, az: 170, rel: "B", dist: 6.5, h: 2.1, lz: 1.5, fov: 52, d: 26 },
  // the circles: drone above, turning
  { f: 236, pm: 0.5, az: 200, dist: 14, h: 30, lz: 0, fov: 56, d: 30 },
  { f: 276, pm: 0.5, az: 250, dist: 16, h: 28, lz: 0, fov: 56, d: 30 },
  // the horn: low along the line, the committee boat on the right
  { f: 292, pa: [30.6, -4.8, 0], la: [19.0, -7.0, 0], az: 75, dist: 5.6, h: 2.5, lz: 2.3, fov: 44, d: 16 },
  { f: 304, pa: [30.6, -4.8, 0], la: [18.0, -7.6, 0], az: 62, dist: 5.0, h: 2.5, lz: 2.3, fov: 44, d: 12 },
  { f: 314, pa: [24, -13, 0], la: [6, -4, 0], az: 0, dist: 1, h: 3.0, lz: 1.6, fov: 50, d: 10 },
  { f: 326, pm: 0.4, az: 150, dist: 14, h: 2.6, lz: 1.4, fov: 54, d: 12 },
  // Bruno ahead: from Lola's leeward quarter, Bruno ahead; the dirty air drifts onto her
  { f: 346, pm: 1, lm: 0.5, az: 25, rel: "B", dist: 8.0, h: 3.4, lz: 2.2, fov: 56, d: 24 },
  { f: 386, pm: 1, lm: 0.6, az: 50, rel: "B", dist: 7.5, h: 3.0, lz: 2.0, fov: 56, d: 30 },
  // she tacks: wide, both
  { f: 424, pm: 0.55, az: 165, dist: 18, h: 6, lz: 1.2, fov: 54, d: 26 },
  // he tacks (covering): close on Bruno, the boom swings over
  { f: 470, pm: 0.1, lm: 0.15, az: -130, rel: "Y", dist: 9, h: 3.4, lz: 1.6, fov: 54, d: 30 },
  // she comes back, he comes back: high, both
  { f: 500, pm: 0.5, az: 170, dist: 16, h: 9, lz: 1.0, fov: 54, d: 24 },
  // the crossing: down between the two bows, crash in
  { f: 532, pm: 0.5, az: 220, dist: 14, h: 3.2, lz: 1.5, fov: 52, d: 26 },
  { f: 556, pm: 0.45, az: 235, dist: 7.0, h: 2.2, lz: 1.6, fov: 56, d: 14 },
  // the flag: the RIB in front, the umpire's yellow flag, Bruno behind
  { f: 572, pm: 0.5, az: 330, dist: 11, h: 4.0, lz: 1.4, fov: 54, d: 12 },
  { f: 584, pa: "R", la: "R", az: 80, dist: 6.0, h: 2.6, lz: 1.6, fov: 52, d: 12 },
  { f: 610, pa: "R", lm: 0.0, az: 95, dist: 7.0, h: 2.8, lz: 1.6, fov: 54, d: 24 },
  { f: 636, pm: 0, az: 115, rel: "Y", dist: 6.5, h: 2.4, lz: 1.6, fov: 52, d: 24 },
  // "Espera...": slow push on Bruno
  { f: 700, pm: 0, az: 100, rel: "Y", dist: 5.2, h: 2.0, lz: 1.6, fov: 50, d: 60 },
  // "Verás:": the replay, orbiting the crossing from above and around
  { f: 716, pm: 0.5, az: 170, dist: 12, h: 9, lz: 0.8, fov: 54, d: 10 },
  { f: 770, pm: 0.5, az: 110, dist: 11, h: 6, lz: 1.0, fov: 54, d: 54 },
  { f: 810, pm: 0.7, az: 60, dist: 10, h: 4.5, lz: 1.4, fov: 54, d: 40 },
  { f: 836, pm: 0.6, az: 40, dist: 11, h: 5, lz: 1.2, fov: 54, d: 26 },
  // back to live: Bruno spins, Lola crosses the finish line
  { f: 852, pm: 0.4, az: 200, dist: 16, h: 6, lz: 1.2, fov: 54, d: 10 },
  { f: 884, pm: 0.75, az: 215, dist: 13, h: 4, lz: 1.5, fov: 54, d: 30 },
  { f: 930, pm: 0.7, az: 195, dist: 10, h: 3.0, lz: 1.6, fov: 52, d: 40 },
];
const angLerp = (a: number, b: number, t: number) => { const d = ((((b - a) % 360) + 540) % 360) - 180; return a + d * t; };
// ---------------- framing guard: who must be fully in the safe zone, frame by frame ----------------
/** [from, to, subjects, height of the top of the gag card over the first subject (0 = none)] */
const SUBJ: [number, number, ("Y" | "B" | "R" | "C")[], number][] = [
  [0, 105, ["Y"], 0], [112, 168, ["Y"], 0], [176, 212, ["B"], 0], [326, 340, ["B"], 0], [344, 362, ["Y", "B"], 5.3], [368, 388, ["B", "Y"], 0], [480, 518, ["B", "Y"], 0], [716, 766, ["B", "Y"], 0], [392, 430, ["B"], 0], [444, 476, ["Y"], 0], [288, 306, ["C"], 0],
  [530, 566, ["Y", "B"], 0], [578, 606, ["R"], 0], [612, 700, ["Y"], 6.6], [770, 820, ["B", "Y"], 5.9], [829, 838, ["B", "Y"], 7.3],
  [848, 880, ["Y", "B"], 6.4], [886, 966, ["B"], 5.8],
];
const subjPts = (f: number, ks: ("Y" | "B" | "R" | "C")[], top: number): V3[] => {
  const tau = tauAt(f), out: V3[] = [];
  ks.forEach((k, i) => {
    if (k === "C") { for (const l of [[-0.5, -0.5, 0.6], [0.5, 0.5, 3.4], [-0.5, 0.5, 3.4], [0.5, -0.5, 0.6], [-1.3, 0, 3.6]] as V3[]) out.push([30.6 + l[0], -4.8 + l[1], 1.36 + l[2]]); return; }
    if (k === "R") { const r = rib(tau); for (const l of [[-0.6, -1.2, 2.1], [0.6, -1.2, 2.1], [-0.6, 0.0, 2.1], [0.6, 0.0, 2.1], [0, -0.6, 3.4]] as V3[]) out.push(toWorld(r, l)); return; }
    const s = boat(k, tau);
    for (const l of [[-0.85, -3.2, 2.3], [0.85, -3.2, 2.3], [-0.85, -0.9, 2.3], [0.85, -0.9, 2.3], [0, -2.0, 0.9]] as V3[]) out.push(toWorld(s, l, bobZ(k, tau)));
    if (top > 0 && i === 0) { out.push(toWorld(s, [-0.9, -2.0, top], bobZ(k, tau))); out.push(toWorld(s, [0.9, -2.0, top], bobZ(k, tau))); }
  });
  return out;
};
const sub = (a: V3, b: V3): V3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const dot = (a: V3, b: V3) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const nrm = (a: V3): V3 => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
const project = (pos: V3, look: V3, fov: number, pts: V3[]) => {
  const fw = nrm(sub(look, pos)), rt = nrm([fw[1], -fw[0], 0]), up: V3 = [rt[1] * fw[2] - rt[2] * fw[1], rt[2] * fw[0] - rt[0] * fw[2], rt[0] * fw[1] - rt[1] * fw[0]];
  const tv = Math.tan((fov * DG) / 2), th = (tv * 9) / 16;
  let x0 = 9, x1 = -9, y0 = 9, y1 = -9, zmin = 99;
  for (const q of pts) { const d = sub(q, pos), zc = Math.max(0.3, dot(d, fw)); zmin = Math.min(zmin, dot(d, fw)); const sx = dot(d, rt) / (zc * th), sy = dot(d, up) / (zc * tv); x0 = Math.min(x0, sx); x1 = Math.max(x1, sx); y0 = Math.min(y0, sy); y1 = Math.max(y1, sy); }
  return { x0, x1, y0, y1, zmin };
};
const XL = 0.74, YT = 0.8, YB = -0.62;
const frameFix = (f: number, pos0: V3, look0: V3, fov: number): { pos: V3; look: V3 } => {
  let e: (typeof SUBJ)[number] | null = null, w = 0;
  for (const x of SUBJ) { const v = smooth(Math.min((f - (x[0] - 8)) / 8, (x[1] + 8 - f) / 8)); if (v > w) { w = v; e = x; } }
  if (!e || w <= 0) return { pos: pos0, look: look0 };
  const [, , ks, top] = e;
  const pts = subjPts(f, ks, top);
  let pos: V3 = [...pos0], look: V3 = [...look0], grown = 1;
  for (let it = 0; it < 8; it++) {
    const p = project(pos, look, fov, pts), sw = p.x1 - p.x0, sh = p.y1 - p.y0;
    const k = Math.min(1.25, Math.max(sw / (2 * XL), sh / (YT - YB)));
    if (k > 1 && grown < 1.8) { grown *= k; const d = sub(pos, look); pos = [look[0] + d[0] * k * 1.03, look[1] + d[1] * k * 1.03, pos[2] + 0.15 * (k - 1) * Math.abs(d[2])]; continue; }
    const tv = Math.tan((fov * DG) / 2), th = (tv * 9) / 16;
    const dx = p.x1 > XL ? p.x1 - XL : p.x0 < -XL ? p.x0 + XL : 0, dy = p.y1 > YT ? p.y1 - YT : p.y0 < YB ? p.y0 - YB : 0;
    if (Math.abs(dx) < 1e-3 && Math.abs(dy) < 1e-3) break;
    const d = sub(look, pos), L = Math.hypot(d[0], d[1]), ang = -Math.atan(dx * th);
    const nd: V3 = [d[0] * Math.cos(ang) - d[1] * Math.sin(ang), d[0] * Math.sin(ang) + d[1] * Math.cos(ang), d[2] + dy * tv * Math.hypot(L, d[2])];
    look = [pos[0] + nd[0], pos[1] + nd[1], pos[2] + nd[2]];
  }
  return { pos: lerp3(pos0, pos, w), look: lerp3(look0, look, w) };
};
export const camAt = (_id: number, f: number): Cam => {
  let i = 0; while (i + 1 < KEYS.length && f >= KEYS[i + 1].f - (KEYS[i + 1].d ?? 20)) i++;
  const k = KEYS[i]; let c = camK(k, f);
  if (i + 1 < KEYS.length || f < k.f) {
    const n = KEYS[Math.min(i, KEYS.length - 1)], p = KEYS[Math.max(0, i - 1)];
    if (i > 0 && f < n.f) { const d = n.d ?? 20, t = smooth((f - (n.f - d)) / d), A = camK(p, f), Bk = camK(n, f);
      c = { a: lerp3(A.a, Bk.a, t), l: lerp3(A.l, Bk.l, t), az: angLerp(A.az, Bk.az, t), dist: lerp(A.dist, Bk.dist, t), h: lerp(A.h, Bk.h, t), lz: lerp(A.lz, Bk.lz, t), fov: lerp(A.fov, Bk.fov, t), roll: lerp(A.roll, Bk.roll, t) }; }
  }
  // a slow drift so the camera never stops
  const drift = 6 * Math.sin(f / 70), az = (c.az + drift) * DG;
  const pos: V3 = [c.a[0] + c.dist * Math.sin(az), c.a[1] - c.dist * Math.cos(az), c.h + 0.15 * Math.sin(f / 23)];
  let look: V3 = [c.l[0], c.l[1], c.lz];
  // keep the beat's subjects (crews, umpires, the gag card over them) inside the safe zone
  { const r = frameFix(f, pos, look, c.fov); pos[0] = r.pos[0]; pos[1] = r.pos[1]; pos[2] = r.pos[2]; look = r.look; }
  // whip pans at the jumps in race time (hook -> race, replay in and out)
  let roll = c.roll;
  for (const [w0, sgn] of [[W.regata, 1], [706, -1], [841, 1]] as [number, number][]) {
    const u = (f - (w0 - 5)) / 10; if (u > 0 && u < 1) { const s = Math.sin(Math.PI * u), dx = look[0] - pos[0], dy = look[1] - pos[1], a = sgn * 1.1 * s;
      look = [pos[0] + dx * Math.cos(a) - dy * Math.sin(a), pos[1] + dx * Math.sin(a) + dy * Math.cos(a), look[2] + 2 * s]; roll += sgn * 0.25 * s; }
  }
  return { pos, look, fov: c.fov, roll };
};
