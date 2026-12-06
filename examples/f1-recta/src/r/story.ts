// "La recta" (invented drivers, the real DRS rule): timeline, race time, the continuous camera. Blender: Z up, metres.
// circuito.blend: straight A (x = -30, northbound), a 180° right-hander round (0, 0), straight B (x = +30, southbound) with
// the DRS detection line (y = -250) and the finish line (y = -331). Cars rigged (see render.py).
import { TOTAL as T_ } from "./timing";
import { carAt, CState, Y_DRS, Y_FIN, R } from "./race";
export const FPS = 30;
export const TOTAL = 944;   // v2: frames of the first cut (the staging); the reel itself runs NEW_TOTAL frames (warp.ts)
void T_;
export type V3 = [number, number, number];
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const u = clamp01(x); return u * u * u * (u * (u * 6 - 15) + 10); };
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const lerp3 = (a: V3, b: V3, t: number): V3 => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
export const ramp = (f: number, a: number, b: number) => clamp01((f - a) / (b - a));
const DG = Math.PI / 180;

// ---------------- beats (frames, from voice/words_B.txt) ----------------
export const W = {
  frenas: 9, recta: 33, puedes: 46, ganar: 55, carrera0: 69, formula: 84, uno: 95,
  ultima: 102, vuelta: 113, leo: 128, amarillo: 149, dani: 166, morado: 189,
  menos: 214, segundo: 229, delante: 248, abres: 262, aleron: 275,
  abres2: 291, aleron2: 304, vuelas: 317, vuelas2: 337, adelantas: 351,
  adelantan: 380, aleron3: 403, abre: 416, otro: 426, abre2: 443, otro2: 454, vuelve: 468, adelantar: 480,
  ultima2: 504, recta2: 513, dos: 532, frenan: 538,
  espera: 552, frenar: 571, carrera: 598,
  veras: 613, pasas: 633, raya: 649, justo: 657, detras: 667, abres3: 682, aleron4: 693, meta: 713, ninguno: 727, delante2: 759,
  leo2: 773, frena: 780, mas: 791, dani2: 802, pasa: 809, raya2: 821, primero: 829,
  leo3: 842, abre3: 847, aleron5: 859, gana: 876, frenando: 888,
};
export const SECT: [number, string][] = [[0, "hook"], [102, "names"], [202, "drs"], [286, "vuelas"], [332, "pass1"], [371, "turn"],
  [435, "pass2"], [493, "brake"], [552, "espera"], [613, "veras"], [773, "line"], [842, "end"]];
export type SetId = "circuito";
export type ShotDef = { id: number; a: number; b: number; set: SetId };
export const SHOTS: ShotDef[] = SECT.map(([a], i) => ({ id: i + 1, a, b: i + 1 < SECT.length ? SECT[i + 1][0] : TOTAL, set: "circuito" as SetId }));
export const shotAt = (f: number) => SHOTS.find((s) => f >= s.a && f < s.b) ?? SHOTS[SHOTS.length - 1];

// ---------------- race time ----------------
/** hook: a flash-forward to the braking (tau 526-577), then to the finish (tau 692-741); "Verás:" freezes the race (tau 612) */
export const FREEZE = 612;
export const tauAt = (f: number) => {
  if (f < 52) return f + 526;
  if (f < W.ultima) return f + 640;
  if (f < W.veras) return Math.min(f, FREEZE);
  if (f < W.leo2) return FREEZE;
  return f - (W.leo2 - FREEZE);
};
export const FROZEN = (f: number) => f >= W.veras && f < W.leo2;
export const car = (k: "L" | "D", f: number): CState => carAt(k, tauAt(f), FROZEN(f));
const carT = (k: "L" | "D", tau: number) => carAt(k, tau);
/** car local (x right, y forward, z up) -> world (yaw only: pitch/roll are tiny) */
export const toWorld = (s: { x: number; y: number; yaw: number }, l: V3): V3 => {
  const c = Math.cos(s.yaw), n = Math.sin(s.yaw);
  return [s.x + l[0] * c - l[1] * n, s.y + l[0] * n + l[1] * c, l[2]];
};
/** the driver's head in the cockpit (car local) */
export const HEAD: V3 = [0, 0.03, 0.8];

// ---------------- the camera: always moving, keyed on the cars ----------------
export type Cam = { pos: V3; look: V3; fov: number; roll: number };
/** pm/lm: position/look anchor between Leo (0) and Dani (1), or a fixed point (pa/la).
 *  az (deg): world (0 = south of the anchor, 90 = east) or, with rel, relative to that car's heading
 *  (0 = behind, 90 = its right side, 180 = ahead, -90 = its left side). */
type K = { f: number; pm?: number; lm?: number; pa?: V3; la?: V3; az: number; rel?: "L" | "D"; dist: number; h: number; lz?: number; fov?: number; roll?: number; d?: number };
const anchor = (tau: number, m: number | undefined, fix: V3 | undefined): V3 => {
  if (fix) return fix;
  const a = carT("L", tau), b = carT("D", tau), w = m ?? 0.5; return [lerp(a.x, b.x, w), lerp(a.y, b.y, w), 0];
};
const sYaw = (k: "L" | "D", tau: number) => { let s = 0, c = 0; for (let j = -8; j <= 8; j += 2) { s += carT(k, tau + j).yaw; c++; } return s / c; };
const camK = (k: K, f: number) => {
  const tau = tauAt(f), az = k.az + (k.rel ? sYaw(k.rel, tau) / DG : 0);
  return { a: anchor(tau, k.pm, k.pa), l: anchor(tau, k.lm ?? k.pm, k.la ?? (k.lm !== undefined ? undefined : k.pa)), az, dist: k.dist, h: k.h, lz: k.lz ?? 0.9, fov: k.fov ?? 50, roll: k.roll ?? 0 };
};
const XD: V3 = [R, Y_DRS, 0], XF: V3 = [R, Y_FIN, 0];
const KEYS: K[] = [
  // hook 1: both brake hard in mid-straight, seen from ahead, low
  { f: 0, pm: 0, az: 160, rel: "L", dist: 7.5, h: 1.0, lz: 0.75, fov: 44 },
  { f: 44, pm: 0.2, az: 140, rel: "L", dist: 7.5, h: 1.5, lz: 0.9, fov: 46, d: 40 },
  // hook 2: the finish, from the grandstand side, Leo snatches it
  { f: 56, pm: 0.3, az: -145, rel: "D", dist: 10, h: 1.8, lz: 1.0, fov: 46, d: 4 },
  { f: 98, pm: 0.2, az: -160, rel: "D", dist: 9, h: 2.2, lz: 1.1, fov: 48, d: 36 },
  // names: behind both on straight A, then Leo's cockpit, then up the line to Dani's
  { f: 104, pm: 0.5, az: 15, rel: "L", dist: 16, h: 3.2, lz: 0.8, fov: 46, d: 4 },
  { f: 130, pm: 0, az: 110, rel: "L", dist: 4.6, h: 1.5, lz: 0.85, fov: 46, d: 22 },
  { f: 168, pm: 1, az: 110, rel: "D", dist: 4.6, h: 1.5, lz: 0.85, fov: 46, d: 30 },
  // "a menos de un segundo": behind Leo, both in line; "abres el alerón": close on his rear wing
  { f: 214, pm: 0, lm: 0.5, az: 4, rel: "L", dist: 7.5, h: 2.0, lz: 0.8, fov: 44, d: 30 },
  { f: 262, pm: 0, lm: 0, az: 18, rel: "L", dist: 6.5, h: 1.9, lz: 0.9, fov: 46, d: 26 },
  // "vuelas": side tracking as he surges
  { f: 312, pm: 0.2, az: -135, rel: "L", dist: 9, h: 2.0, lz: 0.8, fov: 46, d: 30 },
  // "adelantas": ahead of them, low, he comes past on the inside
  { f: 350, pm: 0.4, az: 155, rel: "D", dist: 11, h: 1.3, lz: 0.8, fov: 46, d: 26 },
  // the turn from above, then behind Dani as his flap opens at the exit
  { f: 396, pm: 0.5, az: 200, dist: 13, h: 11, lz: 0.3, fov: 50, d: 28 },
  { f: 440, pm: 1, lm: 0.6, az: 8, rel: "D", dist: 7, h: 1.9, lz: 0.8, fov: 46, d: 28 },
  // "te vuelve a adelantar": from the grandstand side as Dani comes past
  { f: 476, pm: 0.6, az: -130, rel: "D", dist: 10, h: 2.0, lz: 0.85, fov: 46, d: 26 },
  // "¡los dos frenan!": from ahead, low, noses dive
  { f: 528, pm: 1, lm: 0.6, az: -128, rel: "D", dist: 7.5, h: 3.4, lz: 0.8, fov: 46, d: 30 },
  // "Espera... ¿frenar?": slow push between the two noses
  { f: 600, pm: 1, lm: 0.6, az: -140, rel: "D", dist: 5.8, h: 3.0, lz: 0.8, fov: 46, d: 44 },
  // "Verás:" (frozen): fly to the line, low over it; "hasta la meta": along the straight to the finish; back to the cars
  { f: 646, pa: [R + 2, Y_DRS - 3, 0], az: 175, dist: 14, h: 3.0, lz: 1.6, fov: 54, d: 30 },
  { f: 680, pm: 0, lm: 0.4, az: 20, rel: "L", dist: 6.8, h: 2.7, lz: 0.9, fov: 48, d: 24 },
  { f: 716, pa: [R, Y_FIN - 10, 0], az: 180, dist: 26, h: 3.4, lz: 1.6, fov: 54, d: 22 },
  { f: 750, pm: 1, lm: 0.6, az: -125, rel: "D", dist: 6.5, h: 3.2, lz: 0.8, fov: 48, d: 26 },
  // live again: "Leo frena más", the line from the grandstand side as Dani crosses it first
  { f: 784, pm: 0.4, az: -130, rel: "D", dist: 10, h: 1.8, lz: 0.85, fov: 46, d: 14 },
  // v2: "Leo pasa segundo, aprieta el botón": ahead of both, looking back up the straight (the line behind them, the 1 and the 2)
  { f: 818, pm: 0.85, az: 162, rel: "D", dist: 8.5, h: 2.5, lz: 1.0, fov: 44, d: 22 },
  { f: 850, pm: 0.6, az: 158, rel: "D", dist: 8, h: 2.3, lz: 1.0, fov: 44, d: 24 },
  // "y gana": beside them at the line; "Frenando": wide, the grandstand
  { f: 874, pm: 0.3, az: -95, rel: "L", dist: 9, h: 1.5, lz: 0.9, fov: 46, d: 24 },
  { f: 930, pm: 0.3, az: 165, rel: "L", dist: 10, h: 2.6, lz: 1.1, fov: 48, d: 40 },
];
const angLerp = (a: number, b: number, t: number) => { const d = ((((b - a) % 360) + 540) % 360) - 180; return a + d * t; };

// ---------------- framing guard: who must be fully in the safe zone, frame by frame ----------------
/** [from, to, subjects, height of the top of the gag card over the first subject (0 = none)] */
const SUBJ: [number, number, ("L" | "D")[], number][] = [
  [0, 50, ["L"], 0], [58, 100, ["L", "D"], 2.6], [124, 150, ["L"], 0], [160, 200, ["D"], 0], [262, 330, ["L"], 0],
  [340, 368, ["L", "D"], 0], [382, 425, ["L", "D"], 0], [440, 470, ["D"], 0], [476, 520, ["D", "L"], 0], [528, 600, ["L", "D"], 2.2],
  [672, 700, ["L", "D"], 0], [736, 770, ["L", "D"], 2.6], [784, 812, ["L", "D"], 0], [818, 868, ["L", "D"], 3.2], [874, 944, ["L"], 2.8],
];
const subjPts = (f: number, ks: ("L" | "D")[], top: number): V3[] => {
  const out: V3[] = [];
  ks.forEach((k, i) => {
    const s = car(k, f);
    for (const l of [[-0.4, 0.15, 0.6], [0.4, 0.15, 0.6], [-0.4, 0.15, 1.42], [0.4, 0.15, 1.42]] as V3[]) out.push(toWorld(s, l));
    if (top > 0 && i === 0) { out.push(toWorld(s, [-0.6, 0.15, top])); out.push(toWorld(s, [0.6, 0.15, top])); }
  });
  return out;
};
const sub = (a: V3, b: V3): V3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const dot = (a: V3, b: V3) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const nrm = (a: V3): V3 => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
const project = (pos: V3, look: V3, fov: number, pts: V3[]) => {
  const fw = nrm(sub(look, pos)), rt = nrm([fw[1], -fw[0], 0]), up: V3 = [rt[1] * fw[2] - rt[2] * fw[1], rt[2] * fw[0] - rt[0] * fw[2], rt[0] * fw[1] - rt[1] * fw[0]];
  const tv = Math.tan((fov * DG) / 2), th = (tv * 9) / 16;
  let x0 = 9, x1 = -9, y0 = 9, y1 = -9;
  for (const q of pts) { const d = sub(q, pos), zc = Math.max(0.3, dot(d, fw)); const sx = dot(d, rt) / (zc * th), sy = dot(d, up) / (zc * tv); x0 = Math.min(x0, sx); x1 = Math.max(x1, sx); y0 = Math.min(y0, sy); y1 = Math.max(y1, sy); }
  return { x0, x1, y0, y1 };
};
const XL = 0.74, YT = 0.8, YB = -0.62;
const frameFix = (f: number, pos0: V3, look0: V3, fov: number): { pos: V3; look: V3 } => {
  let e: (typeof SUBJ)[number] | null = null, w = 0;
  for (const x of SUBJ) { const v = smooth(Math.min((f - (x[0] - 8)) / 8, (x[1] + 8 - f) / 8)); if (v > w) { w = v; e = x; } }
  if (!e || w <= 0) return { pos: pos0, look: look0 };
  const [, , ks, top] = e;
  const pts = subjPts(f, ks, top);
  { const fw0 = nrm(sub(look0, pos0)); if (pts.some((q) => dot(sub(q, pos0), fw0) < 1.0)) return { pos: pos0, look: look0 }; }   // subjects behind the camera: no guard
  let pos: V3 = [...pos0], look: V3 = [...look0], grown = 1;
  for (let it = 0; it < 8; it++) {
    const p = project(pos, look, fov, pts), sw = p.x1 - p.x0, sh = p.y1 - p.y0;
    const k = Math.min(1.25, Math.max(sw / (2 * XL), sh / (YT - YB)));
    if (k > 1 && grown < 1.8) { grown *= k; const d = sub(pos, look); pos = [look[0] + d[0] * k * 1.03, look[1] + d[1] * k * 1.03, pos[2]]; continue; }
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
  // a slow drift so the camera never stops, and a little high-speed shake when the cars are flat out
  const drift = 5 * Math.sin(f / 70), az = (c.az + drift) * DG, v = FROZEN(f) ? 0 : Math.max(car("L", f).v, car("D", f).v);
  const shake = 0.025 * clamp01((v - 1.2) / 0.8);
  const pos: V3 = [c.a[0] + c.dist * Math.sin(az), c.a[1] - c.dist * Math.cos(az), c.h + 0.1 * Math.sin(f / 23) + shake * Math.sin(f * 2.3)];
  let look: V3 = [c.l[0], c.l[1], c.lz + shake * Math.sin(f * 3.1 + 1)];
  { const r = frameFix(f, pos, look, c.fov); pos[0] = r.pos[0]; pos[1] = r.pos[1]; pos[2] = r.pos[2]; look = r.look; }
  // stay inside the barriers (debris fences at lat -10.8 / +11.3, up to ~4 m): clamp the lateral offset of a low camera
  if (pos[2] < 4.6) {
    const LO = -9.2, HI = 9.6;
    if (pos[1] < 0 && pos[0] < 0) { const l = -(pos[0] + R); if (l > HI || l < LO) pos[0] = -R - Math.max(LO, Math.min(HI, l)); }
    else if (pos[1] < 0) { const l = pos[0] - R; if (l > HI || l < LO) pos[0] = R + Math.max(LO, Math.min(HI, l)); }
    else { const rr = Math.hypot(pos[0], pos[1]), l = rr - R, lc = Math.max(LO, Math.min(HI, l)); if (lc !== l) { pos[0] *= (R + lc) / rr; pos[1] *= (R + lc) / rr; } }
  }
  // whip pans at the jumps in race time (hook 1 -> hook 2 -> live)
  let roll = c.roll;
  for (const [w0, sgn] of [[52, -1], [W.ultima, 1]] as [number, number][]) {
    const u = (f - (w0 - 5)) / 10; if (u > 0 && u < 1) { const s = Math.sin(Math.PI * u), dx = look[0] - pos[0], dy = look[1] - pos[1], a = sgn * 1.1 * s;
      look = [pos[0] + dx * Math.cos(a) - dy * Math.sin(a), pos[1] + dx * Math.sin(a) + dy * Math.cos(a), look[2] + 1.5 * s]; roll += sgn * 0.25 * s; }
  }
  return { pos, look, fov: c.fov, roll };
};
export { XD, XF };
