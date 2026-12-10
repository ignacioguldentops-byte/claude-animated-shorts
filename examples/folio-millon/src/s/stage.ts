// Staging of "El folio": at frame f, the doodle cards (the millionaire, Toni the waiter, the student, the astronaut, the gags)
// and the loose 3D things (props.mv: name -> [x, y, z, rx, ry, rz, sx, sy, sz, layers]): the sheet's two halves (pa, pb), the
// paper tower (tower, tw2), the briefcase and its lid, the toilet roll and its strip, the satellite. Pure function of f.
import { Pen, figure, Char, Pose, fxStars } from "./toon";
import { fxQ, fxFlash, fxConfetti } from "./props";
import { fxDust, fxBang } from "./fx2";
import { fxImpact } from "./fx3";
import { SU } from "./fxs";
import { fxHa } from "./fxk";
import { fxName, fxCount } from "./fxo";
import { fxNum, fxLabel, fxYear } from "./fxp";
import { fxBurstT, fxMillion, fxNoN, fxX2, fxContract, fxMedalN, fxRise } from "./fxf";
import { TONI, RICO, EVA, ASTRO } from "./cast";
import { V3, lerp, ramp, smooth, clamp01, camAt, Cam, TOTAL, CT, TONI_P, RICO_P, STK, TWN, SPX, MXO, LAND, EARTH, EVA_P, towerTop } from "./story";

export type Card = {
  key: string; draw: (p: Pen) => void; cw: number; ch: number; // canvas design size (units), drawn at k px per unit
  kind: "fig" | "fx"; x: number; y: number; z: number; w: number; h: number; // fig: (x,y,z) = sole; fx: centre
  mode: "bill" | "flat" | "wall"; yaw?: number; roll?: number; mirror?: boolean; emit?: number; lit?: number; shadow?: boolean;
};
export type Light = { p: V3; c: string; e: number };
export type Frame = { cam: Cam; cards: Card[]; crowd: number; props: Record<string, any>; lights: Light[]; hide?: [number, number, number] };

const hs = (i: number, s = 0) => { const v = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - Math.floor(v); };
const q = (v: number, n = 120) => Math.round(v * n) / n;
const fkey = (o: object) => JSON.stringify(o, (_k, v) => (typeof v === "number" ? q(v) : v));
const CKEY = new WeakMap<Char, string>();
const ckey = (ch: Char) => { let k = CKEY.get(ch); if (!k) { k = JSON.stringify(ch); CKEY.set(ch, k); } return k; };
const LID = [0.5, 1, 1, 0.5];
const lidAt = (f0: number, seed: number) => {
  const f = Math.floor(f0);
  let s = Math.round(-60 * hs(seed, 9));
  for (let n = 0; s <= f && n < 400; n++) { const k = f - s; if (k >= 0 && k < 4) return LID[k]; s += Math.round(15 + 54 * hs(seed * 31 + n, 13)); }
  return 0;
};
const outB = (x: number) => { const u = clamp01(x); const c = 1.70158; return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2; };
const pop = (f: number, a: number, d = 7) => (f < a ? 0 : outB((f - a) / d));
const norm = (v: V3): V3 => { const l = Math.hypot(v[0], v[1], v[2]) || 1; return [v[0] / l, v[1] / l, v[2] / l]; };
/** a point in front of the camera: D metres ahead, dx to the right, dy up */
const hud = (cam: Cam, dx: number, dy: number, D: number): V3 => {
  const fw = norm([cam.look[0] - cam.pos[0], cam.look[1] - cam.pos[1], cam.look[2] - cam.pos[2]]);
  const r = norm([fw[1], -fw[0], 0]); const u: V3 = [r[1] * fw[2] - r[2] * fw[1], r[2] * fw[0] - r[0] * fw[2], r[0] * fw[1] - r[1] * fw[0]];
  return [cam.pos[0] + fw[0] * D + r[0] * dx + u[0] * dy, cam.pos[1] + fw[1] * D + r[1] * dx + u[1] * dy, cam.pos[2] + fw[2] * D + r[2] * dx + u[2] * dy];
};
const CONF = ["#ff4f9a", "#ffd21a", "#3fe0ff", "#7ee08a", "#ff7a10", "#8a3cf0"];
export class Stager {
  cards: Card[] = []; f = 0; lights: Light[] = []; props: Record<string, any> = {}; crowd = 0; cam!: Cam;
  /** a front-facing figure (billboard), sole at pos */
  fig(ch: Char, seed: number, pos: V3, pose: Pose = {}, o: { scale?: number; roll?: number; mirror?: boolean } = {}) {
    const full: Pose = { blink: lidAt(this.f, seed), ...pose, seed }, s = o.scale ?? 1;
    this.cards.push({ key: `G|${ckey(ch)}|${fkey(full)}`, draw: (p) => figure(p, ch, full), cw: 600, ch: 1000, kind: "fig", x: pos[0], y: pos[1], z: pos[2],
      w: 600 * SU * s, h: 1000 * SU * s, mode: "bill", roll: o.roll, mirror: o.mirror, shadow: true, ...(this.night ? { emit: 0.3, lit: 0.75 } : {}) });
  }
  night = false;
  /** a skier (side view card in the run's vertical plane, binding at s.p) */
  fx(key: string, cw: number, ch: number, draw: (p: Pen) => void, pos: V3, w: number, h: number, o: Partial<Card> = {}) {
    this.cards.push({ key, draw, cw, ch, kind: "fx", x: pos[0], y: pos[1], z: pos[2], w, h, mode: "bill", emit: 1, shadow: false, ...o });
  }
  q(pos: V3, a: number, size = 0.32, b = 1e9) { const s = pop(this.f, a) * (1 - ramp(this.f, b - 4, b)); if (s > 0.02) this.fx("q", 200, 260, fxQ, pos, size * 0.77 * s, size * s, { roll: -0.12 }); }
  bang(pos: V3, a: number, size = 0.4, b = 1e9) { const s = pop(this.f, a) * (1 - ramp(this.f, b - 4, b)); if (s > 0.02) this.fx("bang", 120, 260, fxBang, pos, size * 0.46 * s, size * s, { roll: 0.1 }); }
  sparkle(c: V3, r: number, n = 4, size = 0.16) { const f = this.f;
    for (let k = 0; k < n; k++) if ((f + k * 3) % 10 < 6) this.fx("flash", 128, 128, fxFlash, [c[0] + r * Math.cos(k * 1.7 + f * 0.1), c[1] - 0.05, c[2] + r * Math.sin(k * 2.3 + f * 0.13)], size, size, { roll: f * 0.1 + k, emit: 2 }); }
  stars(c: V3, a: number, size = 0.8, loop = false) { let t = (this.f - a) / 24; if (loop && t >= 0) t = t % 1; if (t >= 0 && t < 1) this.fx(`stars|${Math.round(t * 24)}`, 420, 220, (p) => fxStars(p, t), c, size, size * 0.52); }
  puffs(c: V3, a: number, size = 0.7) { const t = (this.f - a) / 14; if (t >= 0 && t < 1) this.fx(`dust|${Math.round(t * 14)}`, 400, 240, (p) => fxDust(p, t), c, size, size * 0.6, { emit: 1 }); }
  impact(c: V3, a: number, size = 0.5, col = "#ffd75a") { const t = this.f - a; if (t >= 0 && t < 6) { const s = 0.6 + 0.4 * (t / 5); this.fx(`impact|${col}`, 300, 300, (p) => fxImpact(p, col), c, size * s, size * s, { roll: t * 0.3, emit: 1.6 }); } }
  /** a gag card popping in front of the camera: (dx, dy) metres from the optical axis at distance D */
  icon(key: string, cw: number, ch: number, draw: (p: Pen) => void, dx: number, dy: number, h: number, a: number, b = 1e9, D = 3.2, o: Partial<Card> = {}) {
    const f = this.f; if (f < a || f >= b) return; const s = pop(f, a, 7) * (1 - ramp(f, b - 4, b));
    if (s > 0.02) this.fx(key, cw, ch, draw, hud(this.cam, dx, dy, D), (h * cw / ch) * s, h * s, { roll: 0.05 * Math.sin(f / 5), emit: 1, ...o });
  }
  confetti(c: V3, f0: number, n = 18, top = 3, wd = 3) { const f = this.f; if (f < f0) return;
    for (let k = 0; k < n; k++) { const t = ((f - f0) / 30 + hs(k, 2)) % 1;
      this.fx(`conf|${k % 6}`, 64, 64, (p) => fxConfetti(p, CONF[k % 6]), [c[0] - wd / 2 + wd * hs(k, 5) + 0.15 * Math.sin(t * 9 + k), c[1] - 0.5 * hs(k, 7), c[2] + top - top * t], 0.12, 0.12, { roll: t * 12 + k, emit: 1 }); } }
}

/** keep the gag cards inside the safe zone (8 % sides, 7 % top, 12 % bottom): slide a card across the view (same depth) and shrink it if needed */
const SKIP = /^(G\||w_|dust|conf|flash|impact|stars|rise|plane|ha)/;
const fitCards = (cam: Cam, cards: Card[]) => {
  const fw = norm([cam.look[0] - cam.pos[0], cam.look[1] - cam.pos[1], cam.look[2] - cam.pos[2]]);
  const rt = norm([fw[1], -fw[0], 0]); const up: V3 = [rt[1] * fw[2] - rt[2] * fw[1], rt[2] * fw[0] - rt[0] * fw[2], rt[0] * fw[1] - rt[1] * fw[0]];
  const tv = Math.tan((cam.fov * Math.PI) / 360), th = (tv * 9) / 16, X = 0.82, YT = 0.84, YB = -0.74;
  const out: Card[] = [];
  for (const c of cards) {
    if (c.kind !== "fx" || c.mode !== "bill" || SKIP.test(c.key)) { out.push(c); continue; }
    const d: V3 = [c.x - cam.pos[0], c.y - cam.pos[1], c.z - cam.pos[2]], zc = d[0] * fw[0] + d[1] * fw[1] + d[2] * fw[2];
    if (zc < 0.5) continue;
    const sx = (d[0] * rt[0] + d[1] * rt[1] + d[2] * rt[2]) / (zc * th), sy = (d[0] * up[0] + d[1] * up[1] + d[2] * up[2]) / (zc * tv);
    let hw = c.w / 2 / (zc * th), hh = c.h / 2 / (zc * tv), k = 1;
    k = Math.min(1, (0.85 * X) / hw, (0.85 * (YT - YB) / 2) / hh); hw *= k; hh *= k;
    if (sx + hw < -1 || sx - hw > 1 || sy + hh < -1 || sy - hh > 1) { out.push(c); continue; }
    const nx = Math.max(-X + hw, Math.min(X - hw, sx)), ny = Math.max(YB + hh, Math.min(YT - hh, sy));
    if (Math.abs(nx - sx) > 0.8 || Math.abs(ny - sy) > 0.8) continue;
    const mx = (nx - sx) * zc * th, my = (ny - sy) * zc * tv;
    out.push({ ...c, x: c.x + rt[0] * mx + up[0] * my, y: c.y + rt[1] * mx + up[1] * my, z: c.z + rt[2] * mx + up[2] * my, w: c.w * k, h: c.h * k });
  }
  return out;
};

const qt = (t: number, n = 8) => Math.round((((t % 1) + 1) % 1) * n) / n % 1;
/** where the sheet is while Toni folds it, the diagram's sizes, the bar's ceiling */
const PP: V3 = [0.05, 1.87, 1.355], W0 = 0.5, H0 = 0.34, T0 = 0.0012, LS = [0.48, 0.24, 0.12], DS = 0.2, TS = 0.005, ZC = 3.1, Z0 = CT + 0.013;
const CASE: V3 = [-0.05, 1.2, CT];

export const stage = (_id: number, f: number): Frame => {
  const S = new Stager(); S.f = f; const cam = camAt(f); S.cam = cam;
  const seg = (a: number, b: number) => f >= a && f < b;
  const mv: Record<string, number[]> = {}; S.props.mv = mv;
  type P2 = [number, number];
  const r4 = (v: number) => Math.round(v * 1e4) / 1e4, PI = Math.PI;
  /** a loose 3D thing: position, Euler XYZ, scale, number of paper layers */
  const put = (name: string, p: V3, rot: V3 = [0, 0, 0], sc: V3 = [1, 1, 1], layers = 1) => { mv[name] = [...p, ...rot, ...sc, layers].map(r4); };
  /** the canvas point of a figure standing at P for the world point (wx, wz); cpm: for the camera behind the counter (screen right = -x) */
  const cp = (P: V3, wx: number, wz: number): P2 => [300 + (wx - P[0]) / SU, 975 - (wz - P[2]) / SU];
  const cpm = (P: V3, wx: number, wz: number): P2 => [300 - (wx - P[0]) / SU, 975 - (wz - P[2]) / SU];
  /** the sheet after n folds, being folded once more (u 0..1), its centre at c, facing -y (thin along y). It is drawn a little
   *  bigger at every fold so that it still reads. Returns the world (x, z) of the two hands. */
  const sheet = (c: V3, n: number, u: number, wob = 0): { L: P2; R: P2 } => {
    const g = Math.pow(1.1, n + u), W = (W0 / 2 ** Math.ceil(n / 2)) * g, H = (H0 / 2 ** Math.floor(n / 2)) * g, t = T0 * 2 ** n * g, lay = 2 ** n, m = 0.015;
    if (u <= 0) { put("pa", c, [0, wob, 0], [W, t, H], lay); return { L: [c[0] - W / 2 - m, c[2]], R: [c[0] + W / 2 + m, c[2]] }; }
    const e = smooth(u), back = ramp(u, 0.65, 1);
    if (n % 2 === 0) {                                               // a vertical crease: the right half swings over the left one, towards the camera
      const th = PI * e, ox = c[0] + (W / 4) * e, oy = c[1] + (t / 2) * e, hy = oy - t / 2;
      put("pa", [ox - W / 4, oy, c[2]], [0, 0, 0], [W / 2, t, H], lay);
      put("pb", [ox + (W / 4) * Math.cos(th) + (t / 2) * Math.sin(th), hy - (W / 4) * Math.sin(th) + (t / 2) * Math.cos(th), c[2]], [0, 0, -th], [W / 2, t, H], lay);
      return { L: [ox - W / 2 - m, c[2]], R: [lerp(ox + (W / 2) * Math.cos(th), ox + m, back), c[2]] };
    }
    const ph = PI * e, oy = c[1] + (t / 2) * e, oz = c[2] + (H / 4) * e, hy = oy - t / 2;     // a horizontal crease: the top half comes down
    put("pa", [c[0], oy, oz - H / 4], [0, 0, 0], [W, t, H / 2], lay);
    put("pb", [c[0], hy + (t / 2) * Math.cos(ph) - (H / 4) * Math.sin(ph), oz + (t / 2) * Math.sin(ph) + (H / 4) * Math.cos(ph)], [ph, 0, 0], [W, t, H / 2], lay);
    const hz = lerp(oz + (H / 2) * Math.cos(ph), oz - H / 4, back);
    return { L: [c[0] - W / 2 - m, hz], R: [c[0] + W / 2 + m, hz] };
  };
  /** the diagram: the sheet lying on the counter, folded n times (n 0..1: a real flip, u 0..1), then a block of thickness t */
  const flat = (n: number, u: number) => {
    const t = TS * 2 ** n, L = LS[n], lay = 2 ** n, e = smooth(u), th = PI * e, ox = STK[0] + (L / 4) * e, z0 = Z0;
    if (u <= 0) { put("pa", [STK[0], STK[1], z0 + t / 2], [PI / 2, 0, 0], [L, t, DS], lay); return; }
    put("pa", [ox - L / 4, STK[1], z0 + t / 2], [PI / 2, 0, 0], [L / 2, t, DS], lay);
    put("pb", [ox + (L / 4) * Math.cos(th) + (t / 2) * Math.sin(th), STK[1], z0 + t + (L / 4) * Math.sin(th) - (t / 2) * Math.cos(th)], [PI / 2, -th, 0], [L / 2, t, DS], lay);
  };
  const block = (t: number, lay: number) => put("pa", [STK[0], STK[1], Z0 + t / 2], [PI / 2, 0, 0], [LS[2], t, DS], lay);
  /** the briefcase on the counter, seen from behind the bar: its lid opens towards the camera by th */
  const briefcase = (th: number, at: V3 = CASE) => { put("case", at, [0, 0, PI]); put("lid", [at[0], at[1] - 0.16, at[2] + 0.11], [-th, 0, PI]); };
  const tag = (s: string, a: number, b: number, dx: number, dy: number, h = 0.15, D = 1.5, col = "#e3262a") => S.icon(`num|${s}|${col}`, 200, 200, (p) => fxNum(p, s, col), dx, dy, h, a, b, D);
  const burst = (s: string, a: number, b: number, dx: number, dy: number, h: number, D: number, col = "#ffd21a", fg = "#e3262a") =>
    S.icon(`burst|${s}|${col}`, 400, 400, (p) => fxBurstT(p, s, col, fg), dx, dy, h, a, b, D);
  const label = (s: string, a: number, b: number, dx: number, dy: number, h: number, D: number, bg = "#e3262a", fg = "#ffffff") =>
    S.icon(`label|${s}|${bg}`, 700, 200, (p) => fxLabel(p, s, bg, fg), dx, dy, h, a, b, D);
  const ha = (c: V3, a: number, size = 0.3) => { const k = Math.floor((f - a) / 5); if (f >= a) S.fx("ha", 300, 200, fxHa, [c[0] + (k % 2 ? 0.34 : -0.34), c[1], c[2] + 0.05 * (k % 3)], size, size * 0.667, { roll: k % 2 ? -0.2 : 0.2 }); };

  // the millionaire's shots: the sheet he holds up (tt runs through the loop: the last shot continues into the first)
  const tt = f >= 780 ? f - TOTAL : f;
  const ricoSheet = (lift = 1) => {
    const sx = RICO_P[0] - 0.37 + 0.012 * Math.sin(tt * 0.19), sz = lerp(1.2, 1.63, lift) + 0.012 * Math.sin(tt * 0.23);
    put("pa", [sx, RICO_P[1] + 0.08, sz], [0, 0.09 * Math.sin(tt * 0.21), 0], [0.25, 0.0015, 0.34], 1);
    return cpm(RICO_P, sx, sz - 0.15);
  };

  // ================================================================ 0 "Si doblas este folio diez veces" (0-54)
  if (seg(0, 55)) {
    const h = ricoSheet(); briefcase(0);
    S.fig(RICO, 2, RICO_P, { expr: f < 30 ? "smile" : "grin", armL: "hip", handR: h, headTilt: 0.04 * Math.sin(tt * 0.2) });
    if (f >= 24 && f < 34) S.sparkle([RICO_P[0] - 0.37, 0.3, 1.63], 0.2, 4, 0.1);
    burst("×10", 35, 55, 0.3, 0.5, 0.34, 2.1);
  }
  // ================================================================ 1 "te doy un millón" (55-77): the briefcase opens
  if (seg(55, 78)) {
    const th = 2.85 * Math.min(1.03, outB((f - 56) / 7)) * (f < 56 ? 0 : 1);
    briefcase(th);
    S.fig(RICO, 2, RICO_P, { expr: "grin", armL: [-36, 10], armR: [36, 10] });
    S.impact([CASE[0], CASE[1], CASE[2] + 0.22], 58, 0.3);
    if (f >= 60) S.sparkle([CASE[0], CASE[1] + 0.1, CASE[2] + 0.2], 0.2, 5, 0.09);
    S.icon("million", 760, 220, fxMillion, 0, -0.05, 0.15, 64, 78, 1.25);
  }
  // ================================================================ 2 "Toni, el camarero, se ríe" (78-132)
  if (seg(78, 133)) {
    const bob = 0.014 * Math.abs(Math.sin((f - 78) * 0.55)), P: V3 = [TONI_P[0], TONI_P[1], TONI_P[2] + bob];
    const c: V3 = [PP[0] - 0.27, PP[1], PP[2] - 0.02 + bob];
    put("pa", c, [0, 0.35 + 0.05 * Math.sin(f * 0.5), 0], [0.3, 0.0015, 0.21], 1);
    S.fig(TONI, 1, P, { expr: "laugh", armR: "hip", handL: cp(P, c[0] - 0.02, c[2] - 0.02), tilt: 0.03 * Math.sin((f - 78) * 0.55) });
    ha([TONI_P[0], 1.9, 2.02], 98, 0.26);
    S.icon("name", 460, 250, (p) => fxName(p, "TONI"), 0, 0.31, 0.125, 80, 133, 1.1);   // (nearer than the pendant lamp over the counter)
  }
  // ================================================================ 3 "una, dos, tres... y a la séptima" (133-183): he folds
  if (seg(133, 184)) {
    const B = [133, 146, 160, 173, 176.5, 180], D = [9, 9, 9, 3.5, 3.5, 3.5];
    let n = 0, u = 0; for (let k = 0; k < 6; k++) { if (f >= B[k] + D[k]) n = k + 1; else if (f >= B[k]) { n = k; u = (f - B[k]) / D[k]; break; } else break; }
    const h = sheet(PP, n, u);
    S.fig(TONI, 1, TONI_P, { expr: n < 3 ? "grin" : n < 5 ? "smile" : "nervous", sweat: n >= 5 ? 1 : 0, handL: cp(TONI_P, h.L[0], h.L[1]), handR: cp(TONI_P, h.R[0], h.R[1]) });
    const ends = [146, 160, 173, 176, 180, 184];
    for (let k = 0; k < 6; k++) tag(String(k + 1), Math.round(B[k]) + (k < 3 ? 2 : 0), ends[k], 0.16, 0.4, 0.15);
  }
  // ================================================================ 4 "no puede" (184-214): the seventh will not go
  if (seg(184, 215)) {
    const j = 0.006 * Math.sin(f * 2.4), sq = 1 - 0.07 * Math.abs(Math.sin(f * 0.9)), g = 1.1 ** 6, W = (W0 / 8) * g * sq, H = (H0 / 8) * g, t = T0 * 64 * g;
    put("pa", [PP[0] + j, PP[1], PP[2]], [0, 0, 0.1 * Math.sin(f * 1.9)], [W, t, H], 64);
    const P: V3 = [TONI_P[0] + j, TONI_P[1], TONI_P[2]];
    S.fig(TONI, 1, P, { expr: f < 199 ? "pained" : (f < 206 ? "shock" : "pained"), sweat: 1, handL: cp(P, PP[0] - W / 2 - 0.02, PP[2]), handR: cp(P, PP[0] + W / 2 + 0.02, PP[2]), tilt: 0.03 * Math.sin(f * 1.2) });
    for (const sd of [-1, 1]) if ((f + (sd > 0 ? 4 : 0)) % 8 < 5) S.fx("impact|#ff7a10", 300, 300, (p) => fxImpact(p, "#ff7a10"), [PP[0] + sd * 0.2, PP[1] - 0.1, PP[2] + 0.1], 0.11, 0.11, { roll: f * 0.4 * sd, emit: 1.3 });
    S.icon("no7", 300, 300, (p) => fxNoN(p, "7"), 0.1, 0.27, 0.15, 199, 215, 1.5);
  }
  // ================================================================ 5 "Espera..." (215-234)
  if (seg(215, 235)) {
    const g = 1.1 ** 6, c: V3 = [PP[0] + 0.19, PP[1], 1.47 + 0.008 * Math.sin(f * 0.4)];
    put("pa", [c[0], c[1], c[2] + (H0 / 16) * g + 0.02], [0, 0, 0.3], [(W0 / 8) * g, T0 * 64 * g, (H0 / 8) * g], 64);
    S.fig(TONI, 1, TONI_P, { expr: "nervous", armL: "chin", handR: cp(TONI_P, c[0], c[2]), headTilt: 0.12, look: 0.5 });
    S.q([TONI_P[0] - 0.3, 1.9, 2.1], 217, 0.3);
  }
  // ================================================================ 6 "¿por qué no puede?" (235-256): the millionaire is not worried
  if (seg(235, 257)) {
    briefcase(0);
    S.fig(RICO, 2, RICO_P, { expr: f < 246 ? "smile_closed" : "grin", armL: "chin", armR: "hip", headTilt: -0.08 });
    S.q([RICO_P[0] - 0.36, 0.2, 1.95], 237, 0.3);
  }
  // ================================================================ 7 "Verás: cada doblez duplica el grosor" (257-314): the sheet on the counter, edge-on
  // ================================================================ 8 "Siete dobleces: ciento veintiocho capas" (315-378)
  if (seg(257, 379)) {
    const FB = [279, 291], PB = [303, 317, 324, 331, 338];
    let n = 0;
    if (f < FB[0]) flat(0, 0); else if (f < FB[0] + 9) flat(0, (f - FB[0]) / 9); else if (f < FB[1]) { flat(1, 0); n = 1; } else if (f < FB[1] + 9) { flat(1, (f - FB[1]) / 9); n = 1; }
    else { let t = TS * 4; n = 2; for (const b of PB) if (f >= b) { t *= 1 + Math.min(1.12, outB((f - b) / 6)); n++; } block(t, 2 ** n); }
    if (f >= FB[0] + 9 && n < 1) n = 1; if (f >= FB[1] + 9 && n < 2) n = 2;
    put("tray", [STK[0], STK[1], CT]);
    const top = Z0 + TS * 2 ** n, peek = ramp(f, 315, 322), rise = ramp(f, 317, 341);
    // Toni watches from behind the counter, only his eyes over it; he stands up and leans aside as the pile grows
    const P: V3 = [TONI_P[0] + 0.2 * peek, TONI_P[1], TONI_P[2] - 0.5 * (1 - rise)];
    S.fig(TONI, 1, P, { expr: n < 3 ? "nervous" : "shock", armL: "hang", armR: "hang", tilt: 0.08 * peek, headTilt: 0.08 * peek, look: n >= 5 ? -0.4 : 0 });
    for (const b of [...FB.map((x) => x + 5), ...PB]) { const s = pop(f, b, 5) * (1 - ramp(f, b + 7, b + 11));
      if (s > 0.02 && f < b + 11) S.fx("x2", 240, 240, fxX2, [STK[0] - 0.19, STK[1] - 0.05, Math.min(top + 0.07, 1.7)], 0.14 * s, 0.14 * s, { roll: 0.15 }); }
    if (f >= FB[0] + 5) S.icon(`count|${n}`, 660, 300, (p) => fxCount(p, "CAPAS", String(2 ** n)), n >= 6 ? -0.07 : 0, 0.36, f >= 343 ? 0.17 : 0.15, f >= 343 ? 343 : FB[0] + 5, 379, 1.5, { roll: 0 });
    if (f >= 343) S.sparkle([STK[0], STK[1] - 0.1, STK[2] + 0.4], 0.22, 5, 0.07);
  }
  // ================================================================ 9 "¿Y si pudiera seguir?" (379-408): through the ceiling
  if (seg(379, 409)) {
    let h = TS * 128; for (const b of [381, 386]) if (f >= b) h *= 1 + Math.min(1.1, outB((f - b) / 5));
    if (f >= 391) h += 14 * ramp(f, 391, 404);
    put("tower", [STK[0], STK[1], Z0], [0, 0, 0], [LS[2], DS, h], 1); put("tray", [STK[0], STK[1], CT]);
    const P: V3 = [TONI_P[0] + 0.36, TONI_P[1], TONI_P[2]];
    S.fig(TONI, 1, P, { expr: "shock", armL: "hang", armR: "hang", headTilt: -0.16, look: -0.5, tilt: -0.04 });
    const hit = 393; S.impact([STK[0], STK[1] - 0.1, ZC - 0.12], hit, 0.9, "#ffffff"); S.puffs([STK[0], STK[1] - 0.1, ZC - 0.2], hit, 1.3); S.puffs([STK[0] + 0.2, STK[1] - 0.1, ZC - 0.3], hit + 5, 1.0);
    if (f >= 391) S.fx("rise", 300, 500, fxRise, [STK[0] + 0.3, STK[1], 2.1], 0.3, 0.5, { emit: 1 });
    if (f >= hit) for (let k = 0; k < 7; k++) { const t = (f - hit) / 18 + hs(k, 3) * 0.2; if (t < 1) S.fx(`conf|${k % 6}`, 64, 64, (p) => fxConfetti(p, "#d8c9a4"), [STK[0] - 0.5 + hs(k, 1), STK[1] - 0.1 - 0.2 * hs(k, 2), ZC - 0.1 - 2.6 * t * t], 0.09, 0.09, { roll: t * 9 + k, emit: 0.8 }); }
  }
  // ================================================================ 10 "Con veintitrés, casi un kilómetro" (409-462): the town
  if (seg(409, 463)) {
    const T = towerTop(f); put("tower", TWN, [0, 0, 0], [1.2, 1.2, T], 1);
    if (f < 440) for (const s of [-1, 1]) S.fx("rise", 300, 500, fxRise, [TWN[0] + s * 2.2, TWN[1], TWN[2] + T - 4], 2.4, 4, { emit: 1 });
    S.puffs([TWN[0], TWN[1] - 1, TWN[2] + 0.5], 409, 7);
    if (f >= 440) S.sparkle([TWN[0], TWN[1] - 1, TWN[2] + T], 1.6, 5, 0.9);
    burst("23", 415, 463, -0.42, 0.62, 0.58, 3.2);
    label("CASI 1 KM", 433, 463, 0, -0.72, 0.36, 3.2);
  }
  // ================================================================ 11 "Con treinta, llega al espacio" (463-512)
  if (seg(463, 513)) {
    const tip = lerp(-1.0, 2.42, 1 - (1 - clamp01((f - 463) / 14)) ** 2) + (f >= 477 ? 0.12 * Math.sin((f - 477) * 0.7) * Math.exp(-(f - 477) / 6) : 0);
    put("tower", SPX, [0, 0, 0], [0.34, 0.34, tip - SPX[2]], 1);
    const k = Math.max(0, f - 477), d = 1 - Math.exp(-k / 14);
    put("sat", [0.3 + 0.95 * d, 14, 2.72 + 0.75 * d], [0.25 * k * Math.exp(-k / 40), 0.2 + 0.16 * k, 0.3], [0.42, 0.42, 0.42]);
    S.impact([0.1, 13.8, 2.45], 477, 0.9); S.stars([0.3, 13.8, 2.9], 478, 1.4);
    const bob = 0.06 * Math.sin(f * 0.11), A: V3 = [-0.76, 13.6, -0.42 + bob];
    S.fig(ASTRO, 5, A, f < 477 ? { expr: "smile", armL: "wave", armR: "hang" } : { expr: "shock", armL: "up", armR: "up" }, { roll: 0.16 + 0.03 * Math.sin(f * 0.09) });
    burst("30", 468, 513, 0.36, -0.1, 0.5, 3.2);
  }
  // ================================================================ 12 "Y con cuarenta y dos... a la Luna" (513-559)
  if (seg(513, 560)) {
    const d: V3 = [LAND[0] - EARTH[0], LAND[1] - EARTH[1], LAND[2] - EARTH[2]], full = Math.hypot(d[0], d[1], d[2]), n: V3 = [d[0] / full, d[1] / full, d[2] / full];
    const w = clamp01((f - 513) / 32), len = full * (0.35 + 0.65 * w * w) + (f >= 545 ? 0 : 0);
    put("tw2", EARTH, [-Math.asin(n[1]), Math.atan2(n[0], n[2]), 0], [0.3, 0.3, len], 1);
    const hop = f >= 545 ? 0.35 * Math.abs(Math.sin((f - 545) * 0.35)) * Math.exp(-(f - 545) / 8) : 0, A: V3 = [MXO + 0.95, 4.3, 0.02 + hop];
    S.fig(ASTRO, 6, A, f < 545 ? { expr: f < 530 ? "neutral" : "nervous", armL: "hang", armR: "hang", headTilt: -0.14, look: -0.5 } : { expr: "shock", armL: "up", armR: "up" });
    S.impact([LAND[0], LAND[1] - 0.2, 0.25], 545, 1.1, "#ffffff"); S.puffs([LAND[0], LAND[1] - 0.2, 0.35], 545, 2.0); S.puffs([LAND[0] + 0.3, LAND[1] - 0.3, 0.3], 549, 1.5);
    burst("42", 527, 560, 0.42, 0.62, 0.55, 3.2);
  }
  // ================================================================ 13 "¿El récord? Doce." (560-591): the school corridor
  // ================================================================ 14 "Lo logró una estudiante" (592-628)
  if (seg(560, 629)) {
    const hx = EVA_P[0] + 0.36, hz = 1.86 + 0.012 * Math.sin(f * 0.3);
    put("pa", [hx, EVA_P[1] - 0.08, hz + 0.07], [0, 0, 0.25], [0.13, 0.12, 0.1], 4096);
    S.fig(EVA, 4, EVA_P, { expr: f < 592 ? "grin" : (f < 612 ? "laugh" : "smile"), armL: "hip", handR: cp(EVA_P, hx, hz), headTilt: 0.05 * Math.sin(f * 0.2) });
    S.sparkle([hx, EVA_P[1] - 0.2, hz + 0.08], 0.2, 4, 0.1);
    if (f < 592) { label("RÉCORD", 562, 592, 0, 0.42, 0.11, 1.5, "#1f63e6"); S.icon("medal12", 300, 380, (p) => fxMedalN(p, "12"), -0.2, 0.2, 0.27, 578, 592, 1.5); S.confetti([0, 2.6, 0], 578, 16, 2.6, 2.4); }
    else { S.icon("year|2002", 340, 400, (p) => fxYear(p, "2002"), -0.15, 0.31, 0.17, 598, 629, 1.5, { roll: 0 }); S.confetti([0, 2.6, 0], 578, 12, 2.6, 2.0); }
  }
  // ================================================================ 15 "con un kilómetro de papel higiénico" (629-674): the roll comes down the corridor
  if (seg(629, 675)) {
    const u = clamp01((f - 629) / 45), y = lerp(24, 1.7, 1 - (1 - u) ** 1.5), K = 1.8, r = 0.3 * K;
    put("roll", [0, y, r], [(24 - y) / r, 0, 0.42], [K, K, K]); put("strip", [0, y, 0.006], [0, 0, 0], [0.3 * K, 48 - y, 0.012]);
    const E: V3 = [-0.12, y + 0.95, 0.0];
    S.fig(EVA, 4, E, { expr: "grin", legs: "run", phase: (f - 629) / 9, armL: [-40, 20], armR: [40, 20], sweat: 1 });
    if (f % 8 < 6) S.puffs([0.5, y + 1.6, 0.4], f - (f % 8), 1.2);
    label("1,2 KM", 638, 675, 0, 0.82, 0.34, 3.2, "#1f63e6");
  }
  // ================================================================ 16 "Toni volvió con el rollo" (675-712)  /  19 "¿Y tú..." (763-779)
  if (seg(675, 713) || seg(763, 780)) {
    const sad = f >= 763, K = 0.6, rc: V3 = [-0.06, 1.32, CT + 0.3 * K + (sad ? 0 : 0.012 * Math.abs(Math.sin(f * 0.5)))];
    put("roll", rc, [0, 0, 1.0], [K, K, K]);
    const P: V3 = [TONI_P[0] + 0.17, TONI_P[1], TONI_P[2]];
    if (!sad) { S.fig(TONI, 1, P, { expr: f < 700 ? "grin" : "laugh", handL: cp(P, -0.12, 1.52), armR: "up" });
      S.sparkle([rc[0], rc[1] - 0.3, rc[2] + 0.05], 0.22, 5, 0.08);
      S.icon("million", 760, 220, fxMillion, 0, 0.31, 0.08, 688, 713, 1.1); }
    else S.fig(TONI, 1, P, { expr: f < 770 ? "shock" : "pained", armL: "hang", armR: "hang", tilt: 0.05, headTilt: 0.12, sweat: 1 });
  }
  // ================================================================ 17 "Pero el trato decía" (713-743)  /  18 "este folio" (744-762)
  if (seg(713, 763)) {
    briefcase(0);
    const k = f < 746 ? 0 : Math.round(clamp01((f - 746) / 8) * 10) / 10, cx = RICO_P[0] - 0.4, cz = 1.56, hh = 0.4 * pop(f, 713, 6);
    S.fig(RICO, 2, RICO_P, { expr: f < 744 ? "smile_closed" : "grin", armL: "hip", handR: cpm(RICO_P, cx + 0.02, cz - 0.21), headTilt: -0.06 });
    if (hh > 0.02) S.fx(`w_contract|${k}`, 420, 560, (p) => fxContract(p, k), [cx, RICO_P[1] + 0.12, cz], hh * 0.75, hh, { roll: 0.03 * Math.sin(f * 0.15) * (f < 744 ? 1 : 0) });
  }
  // ================================================================ 20 "...a cuántas llegas?" (780-821): a new sheet, the first shot again
  if (seg(780, TOTAL)) {
    const h = ricoSheet(outB((f - 780) / 7)); briefcase(0);
    S.fig(RICO, 2, RICO_P, { expr: "smile", armL: "hip", handR: h, headTilt: 0.04 * Math.sin(tt * 0.2) });
    S.q([RICO_P[0] - 0.4, 0.2, 2.0], 790, 0.28);
  }
  return { cam, cards: fitCards(cam, S.cards), crowd: 0, props: S.props, lights: S.lights };
};
