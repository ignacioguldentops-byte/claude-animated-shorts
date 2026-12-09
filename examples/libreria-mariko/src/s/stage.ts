// Staging of "El fenómeno Mariko Aoki": at frame f, the doodle cards (Mariko, the bookseller, the editor, the TV scientist, the
// queue, the gags) and the per-frame set controls (the WC door, the neon sign). Pure function of f.
import { Pen, figure, Char, Pose, Expr } from "./toon";
import { fxQ, fxFlash, fxConfetti } from "./props";
import { fxBang, fxDust } from "./fx2";
import { fxImpact } from "./fx3";
import { fxStars } from "./toon";
import { SU } from "./fxs";
import { fxRumble, fxBookC, fxMag, fxPlaque, fxInk, fxWaft, fxTV, fxMeToo, fxTally, fxHeap, fxEnv, fxKnock, fxWhy, fxDown, fxBadge, fxHa, fxCal } from "./fxk";
import { MARIKO, LIBRERO, EDITOR, CIENT, Q1, Q2, Q3, Q4 } from "./cast";
import { V3, lerp, ramp, smooth, clamp01, camAt, Cam, OX, QUEUE } from "./story";

export type Card = {
  key: string; draw: (p: Pen) => void; cw: number; ch: number; // canvas design size (units), drawn at k px per unit
  kind: "fig" | "fx"; x: number; y: number; z: number; w: number; h: number; // fig: (x,y,z) = sole; fx: centre
  mode: "bill" | "flat" | "wall"; yaw?: number; roll?: number; mirror?: boolean; emit?: number; lit?: number; shadow?: boolean;
};
export type Light = { p: V3; c: string; e: number };
export type Frame = { cam: Cam; cards: Card[]; crowd: number; props: Record<string, number>; lights: Light[]; hide?: [number, number, number] };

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
  cards: Card[] = []; f = 0; lights: Light[] = []; props: Record<string, number> = {}; crowd = 0; cam!: Cam;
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
const SKIP = /^(G\||dust|conf|flash|impact|stars|env|heap|bookfly|rumble|waft|knock)/;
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
const SHRUG_L: [number, number] = [-58, 6], SHRUG_R: [number, number] = [58, 6];

export const stage = (_id: number, f: number): Frame => {
  const S = new Stager(); S.f = f; const cam = camAt(f); S.cam = cam;
  const seg = (a: number, b: number) => f >= a && f < b;
  const MK = (pos: V3, pose: Pose, o: { scale?: number; roll?: number; mirror?: boolean } = {}) => S.fig(MARIKO, 1, pos, pose, o);
  /** a point d metres from P towards the camera (so that a gag card sits just in front of a figure), at height z */
  const front = (P: V3, d: number, z: number, side = 0): V3 => { const dx = cam.pos[0] - P[0], dy = cam.pos[1] - P[1], l = Math.hypot(dx, dy) || 1; return [P[0] + (dx / l) * d + (dy / l) * side, P[1] + (dy / l) * d - (dx / l) * side, z]; };
  const rumble = (P: V3, a: number, b: number, size = 0.5, z = 0.95) => { if (f < a || f >= b) return; const s = pop(f, a, 5), t = qt((f - a) / 6, 6);
    S.fx(`rumble|${t}`, 400, 400, (p) => fxRumble(p, t), front(P, 0.12, z), size * s, size * s, { emit: 1.2, roll: 0.12 * Math.sin(f * 1.3) }); };
  const run = (x: number, y: number, o: Pose = {}) => MK([x, y, 0], { legs: "run", phase: qt(f / 8), back: true, armL: "up", armR: "up", ...o });
  const slam = (a: number) => { if (f >= a) S.props.wcd = 1; S.impact([0, 11.8, 1.25], a, 1.0); S.impact([0.25, 11.8, 1.7], a + 2, 0.6, "#ffffff"); };
  const bookfly = (A: V3, a: number, n: number, dx: number, dy: number, top: number, col = "#1f63e6") => { const t = (f - a) / n; if (t < 0 || t >= 1) return;
    S.fx(`bookfly|${col}`, 220, 280, (p) => fxBookC(p, col), [A[0] + dx * t, A[1] + dy * t, A[2] + top * 4 * t * (1 - t) - 0.6 * t * t], 0.24, 0.3, { roll: t * 9, emit: 1 }); };
  const hop = (k: number, h = 0.07) => h * Math.abs(Math.sin(f * 0.55 + k * 1.3));

  // ================================================================ 0 "Si entras en una librería... te entran ganas" (0-55)
  if (seg(0, 56)) {
    const y = lerp(0.5, 2.2, clamp01(f / 28)), P: V3 = [-0.1, y, 0];
    if (f < 28) MK(P, { legs: "walk", phase: qt(f / 12), expr: "smile", facing: 0, armL: "hang", armR: "hang" });
    else if (f < 43) { MK(P, { expr: "grin", facing: 0, armL: "hang", armR: "front", holdR: "obook" }); S.sparkle(front(P, 0.15, 1.15), 0.3, 3, 0.12); }
    else { MK(P, { expr: "shock", facing: 0, armL: "low", armR: "low", sweat: 1 }); rumble(P, 45, 56, 0.5); bookfly([0.2, y - 0.1, 1.0], 43, 13, 0.7, -0.3, 0.5); }
  }
  // ================================================================ 1 "...de ir al baño" (56-82)
  if (seg(56, 83)) {
    const t = clamp01((f - 56) / 18), y = lerp(7.0, 11.95, t);
    if (f < 74) { run(-0.1 + 0.1 * t, y); for (let k = 0; k < 4; k++) { const a = f - (f % 4) - k * 4; if (a >= 56) S.puffs([0, lerp(7.0, 11.95, (a - 56) / 18), 0.25], a, 0.9); } }
    slam(74);
    if (f >= 76) S.sparkle([0, 11.8, 2.5], 0.5, 5, 0.22);
  }
  // ================================================================ 2 "Japón, 1985" (83-143)
  if (seg(83, 144)) {
    const x = lerp(2.5, 0.3, clamp01((f - 83) / 60));
    MK([x, -1.45, 0], { legs: "walk", phase: qt(f / 12), expr: "smile", facing: -1, armL: "hang", armR: "hang", holdL: "bag" });
    S.icon("cal|JAPÓN|1985", 340, 400, (p) => fxCal(p, "JAPÓN", "1985"), -0.42, 0.62, 0.8, 99, 141, 3.2);
  }
  // ================================================================ 3 "Mariko, veintinueve años" (144-191)
  if (seg(144, 192)) {
    const P: V3 = [0.3, -1.45, 0];
    MK(P, { expr: f < 161 ? "smile" : "grin", facing: 0, armL: "hang", armR: Math.floor(f / 5) % 2 ? "wave" : "up", holdL: "bag" });
    S.icon("badge|29", 300, 300, (p) => fxBadge(p, "29"), 0.27, 0.66, 0.4, 161, 191, 2.4);
    if (f >= 161) S.sparkle(front(P, 0.1, 1.5), 0.55, 4, 0.14);
  }
  // ================================================================ 4 "entra a mirar libros... y tiene que salir corriendo" (192-261)
  if (seg(192, 262)) {
    const P: V3 = [-1.3, 6.3, 0];
    if (f < 227) { MK(P, { expr: f < 210 ? "smile" : "grin", facing: -1, armL: "front", armR: "front", holdR: "obook" }); if (f >= 203) S.sparkle(front(P, 0.15, 1.2, 0.2), 0.3, 3, 0.12); }
    else if (f < 240) { MK(P, { expr: "shock", facing: 0, armL: "low", armR: "low", sweat: 1 }); rumble(P, 229, 240, 0.5); bookfly([-1.45, 6.2, 1.1], 228, 14, 0.5, -0.5, 0.6); }
    else if (f < 256) { const t = (f - 240) / 16; run(lerp(-1.3, 0, t), lerp(6.3, 11.95, t)); S.puffs([-1.2, 6.5, 0.25], 240, 0.9); S.puffs([-0.8, 8.2, 0.25], 245, 0.9); S.puffs([-0.3, 10.2, 0.25], 250, 0.9); }
    slam(256);
  }
  // ================================================================ 5 "Le pasa siempre" (262-289)
  if (seg(262, 290)) {
    const n = Math.floor((f - 262) / 9), k = (f - 262) % 9, a = 262 + 9 * n;
    if (k < 7) { run(0, lerp(8.5, 11.95, k / 6), { armL: n % 2 ? "up" : "front", armR: "up" }); S.puffs([0, 9.0, 0.25], a + 1, 0.9); S.puffs([0, 10.6, 0.25], a + 3, 0.9); }
    else { S.props.wcd = 1; S.impact([0, 11.8, 1.25], a + 7, 1.0); }
    S.icon(`tally|${n + 1}`, 380, 220, (p) => fxTally(p, n + 1), -0.2, 0.66, 0.32, a, 290, 2.4);
  }
  // ================================================================ 6 "Así que escribe una carta a una revista" (290-346)
  if (seg(290, 347)) {
    const P: V3 = [1.08, -1.3, 0], slot: V3 = [1.75, -1.25, 1.0];
    if (f < 318) MK(P, { expr: "stern", facing: 1, armL: "front", armR: [-14 + 5 * Math.sin(f * 1.4), 34 + 3 * Math.cos(f * 2.1)], holdL: "pad", holdR: "pen" });
    else if (f < 326) MK(P, { expr: "grin", facing: 1, armL: "hip", armR: "up", holdR: "letter" });
    else MK(P, { expr: f < 334 ? "smile" : "relief", facing: 1, armL: "hip", armR: f < 334 ? "reach" : "hang" });
    if (seg(326, 334)) { const t = (f - 326) / 8, A: V3 = [1.42, -1.34, 1.72];
      S.fx("env|0", 160, 110, (p) => fxEnv(p, 0), [lerp(A[0], slot[0], t), lerp(A[1], slot[1], t), lerp(A[2], slot[2], t) + 0.25 * Math.sin(Math.PI * t)], 0.3 * (1 - 0.6 * t), 0.21 * (1 - 0.6 * t), { roll: -1.2 * t }); }
    S.impact(slot, 334, 0.5, "#ffffff"); if (f >= 334) S.sparkle([1.75, -1.3, 1.25], 0.4, 4, 0.16);
  }
  // ================================================================ 7-9 the office: the editor laughs, the letters rain, the fourteen pages (347-497)
  if (seg(347, 498)) {
    const E: V3 = [OX - 0.15, 4.25, 0];
    const g = f < 443 ? ramp(f, 404, 440) : 1 - 0.5 * ramp(f, 443, 452);
    if (f < 399) {
      S.fig(EDITOR, 3, [E[0], E[1], 0.02 * Math.abs(Math.sin(f * 0.9))], { expr: "laugh", facing: 0, armL: "hang", armR: [24, -6], holdR: "letter" });
      S.icon("mag|0", 520, 400, (p) => fxMag(p, 0), -0.17, 0.66, 0.42, 366, 398, 2.4);
      if (f >= 380 && f % 6 < 4) S.fx("ha", 300, 200, fxHa, [E[0] + 0.02, E[1] - 0.1, 1.95], 0.36, 0.24, { emit: 1 });
    } else if (f < 443) {
      S.fig(EDITOR, 3, E, { expr: f < 408 ? "nervous" : "shock", facing: 0, armL: f < 420 ? "up" : "hang", armR: f < 420 ? "up" : "hang", sweat: f >= 408 ? 1 : 0 });
      S.icon("metoo|0", 420, 360, (p) => fxMeToo(p, false), -0.3, 0.46, 0.36, 424, 443, 2.6);
      S.icon("metoo|1", 420, 360, (p) => fxMeToo(p, true, "#ffe6a8"), 0.3, 0.56, 0.36, 428, 443, 2.6);
      S.icon("metoo|2", 420, 360, (p) => fxMeToo(p, false, "#d8f0ff"), 0.02, 0.8, 0.36, 432, 443, 2.6);
    } else {
      const j = 0.12 * Math.sin(Math.PI * clamp01((f - 445) / 8));
      S.fig(EDITOR, 3, [E[0], E[1], j], { expr: "grin", facing: 0, armL: "hip", armR: "up", holdR: "mag" });
      const n = Math.min(14, 1 + Math.floor((f - 448) / 2.6)), t = qt((f - 448) / 5, 5);
      S.icon(`mag|1|${n}|${t}`, 520, 400, (p) => fxMag(p, 1, n, t), -0.14, 0.64, 0.5, 448, 497, 2.4);
      if (f >= 487) S.sparkle([E[0] - 0.3, E[1] - 1.2, 2.2], 0.4, 4, 0.14);
    }
    // the letters
    if (f >= 399) {
      const N = f < 443 ? 24 : f < 452 ? 10 : 0;
      for (let k = 0; k < N; k++) { const u = (f - 399) / 20 + hs(k, 3); if (u < 1) continue; const t = u % 1;
        S.fx(`env|${k % 4}`, 160, 110, (p) => fxEnv(p, k), [OX - 0.1 + 1.15 * (2 * hs(k, 5) - 1), 3.45 + 0.9 * hs(k, 7), lerp(2.95, 0.85, t)], 0.22, 0.15, { roll: t * 7 + k, emit: 1 }); }
      if (g > 0.03) { const h = 1.2 * (0.25 + 0.75 * g), w = (h * 900) / 700;
        S.cards.push({ key: "heap", draw: fxHeap, cw: 900, ch: 700, kind: "fig", x: E[0], y: 4.12, z: 0.35, w, h, mode: "bill", shadow: false }); }
    }
  }
  // ================================================================ 10 "Y al misterio le ponen su nombre: el fenómeno Mariko Aoki" (498-574)
  if (seg(498, 575)) {
    const P: V3 = [0, 4.6, 0], on = f >= 540;
    MK(P, !on ? { expr: "nervous", facing: 0, armL: "hang", armR: "chin" } : f < 556 ? { expr: "shock", facing: 0, armL: "low", armR: "low" } : { expr: "nervous", facing: 0, armL: "mouth", armR: "mouth", sweat: 0.7 });
    S.fig(LIBRERO, 2, [-0.58, 5.35, on ? hop(1, 0.05) : 0], { expr: on ? "laugh" : "smile", facing: 1, armL: on && Math.floor(f / 4) % 2 ? "up" : "hang", armR: on ? "up" : "hang" });
    S.fig(Q2, 6, [0.58, 5.4, on ? hop(2, 0.05) : 0], { expr: on ? "laugh" : "smile", facing: -1, armL: on ? "up" : "hang", armR: on && Math.floor(f / 4) % 2 ? "up" : "hang" });
    S.q([0, 4.75, 2.3], 502, 0.5, 540);
    const s = pop(f, 540, 8);
    if (s > 0.02) S.fx("plaque", 900, 520, fxPlaque, [0, 5.25, 2.45], 1.5 * s, 0.867 * s, { mode: "wall", yaw: 0, emit: 1, roll: 0.03 * Math.sin(f / 6) });
    if (on) { S.confetti([0, 4.5, 0.9], 543, 22, 2.3, 2.2); S.sparkle([0, 5.2, 2.45], 0.9, 5, 0.18); }
  }
  // ================================================================ 11 "Espera... ¿por qué en una librería?" (575-623)
  if (seg(575, 624)) {
    const P: V3 = [0, 4.8, 0];
    MK(P, { expr: "nervous", facing: f < 606 ? 0 : (Math.floor((f - 606) / 6) % 2 ? 1 : -1), armL: "hang", armR: "chin" });
    S.q([0.42, 4.75, 2.02], 594, 0.34);
    S.icon("why", 620, 460, fxWhy, -0.1, 0.5, 0.33, 599, 624, 2.2);
  }
  // ================================================================ 12 "Verás: unos dicen que es el olor de la tinta" (624-695)
  if (seg(624, 696)) {
    const P: V3 = [1.25, 5.0, 0];
    if (f < 646) MK(P, { expr: "grin", facing: 1, armL: "up", armR: "front", holdL: "finger", holdR: "obook" });
    else { MK(P, { expr: "relief", facing: 1, armL: "hang", armR: "mouth", holdR: "obook" });
      const t = qt((f - 646) / 10, 10); S.fx(`waft|${t}`, 300, 300, (p) => fxWaft(p, t), [1.6, 4.95, 1.62], 0.34, 0.34, { emit: 1 }); }
    S.icon("ink", 240, 280, fxInk, -0.25, 0.52, 0.34, 681, 696, 2.2);
    if (f >= 681) S.sparkle([cam.pos[0] + 0.1, cam.pos[1] + 2.0, 2.0], 0.25, 3, 0.1);
  }
  // ================================================================ 13 "Lo probaron en la tele... y nada" (696-736)
  if (seg(696, 737)) {
    const no = f >= 724, t = qt((f - 696) / 8, 4);
    S.fig(LIBRERO, 2, [1.35, 3.0, 0], no ? { expr: "neutral", facing: 0, armL: SHRUG_L, armR: SHRUG_R } : { expr: "smile", facing: 0, armL: "hang", armR: "chin" });
    S.icon(`tv|${no ? 1 : 0}|${no ? 0 : t}`, 800, 720, (p) => fxTV(p, CIENT, no ? 1 : 0, t), -0.02, 0.3, 0.6, 696, 737, 1.5);
  }
  // ================================================================ 14 "Otros, que es agacharse a mirar los libros de abajo" (737-808)
  if (seg(737, 809)) {
    const P: V3 = [-1.25, 9.6, 0];
    if (f < 761) MK(P, { expr: "smile", facing: -1, armL: "hang", armR: "chin" });
    else if (f < 790) MK(P, { legs: "kneel", expr: f < 776 ? "smile" : "grin", facing: -1, armL: "reach", armR: "hang", ...(f >= 776 ? { holdL: "bookG" as const } : {}) });
    else if (f < 800) { MK(P, { expr: "shock", facing: 0, armL: "low", armR: "low", sweat: 1 }); rumble(P, 790, 800, 0.48); bookfly([-1.5, 9.5, 0.8], 790, 12, 0.5, -0.4, 0.5, "#17a84b"); }
    else { const t = (f - 800) / 9; run(lerp(-1.25, -0.95, t), lerp(9.6, 12.0, t)); S.puffs([-1.2, 9.8, 0.25], 800, 0.9); S.puffs([-1.1, 10.8, 0.25], 804, 0.9); }
    if (seg(741, 776)) S.fx("down", 200, 300, fxDown, [-1.72, 9.2, 1.05 + 0.07 * Math.sin(f * 0.7)], 0.24, 0.36, { emit: 1 });
  }
  // ================================================================ 15 "Cuarenta años después, nadie sabe por qué" (809-871)
  if (seg(809, 872)) {
    const P: V3 = [-0.4, 6.3, 0], C: V3 = [0.42, 6.5, 0], q2 = f >= 843, hit = f >= 859;
    MK(P, f >= 864 ? { expr: "laugh", facing: 0, armL: "hip", armR: "chin" } : q2 ? { expr: "neutral", facing: 0, armL: SHRUG_L, armR: SHRUG_R } : { expr: "smile", facing: 1, armL: "hang", armR: "hang" });
    if (f < 864) S.fig(CIENT, 4, C, hit ? { expr: "shock", facing: 0, armL: "low", armR: "low", sweat: 1 } : { expr: q2 ? "nervous" : "stern", facing: -1, armL: "front", armR: "front", holdL: "pad", holdR: "lens" });
    else { const t = (f - 864) / 8; S.fig(CIENT, 4, [lerp(0.42, 0, t), lerp(6.5, 11.9, t), 0], { legs: "run", phase: qt(f / 8), back: true, armL: "up", armR: "up" }); S.puffs([0.4, 6.8, 0.25], 864, 0.9); S.puffs([0.2, 8.8, 0.25], 867, 0.9); }
    if (hit && f < 864) rumble(C, 859, 864, 0.48);
    const yr = 1985 + Math.round(40 * clamp01((f - 812) / 24));
    S.icon(`cal|AÑO|${yr}`, 340, 400, (p) => fxCal(p, "AÑO", String(yr)), 0, 0.66, 0.5, 809, 843, 2.4);
    S.q([0.42, 6.45, 2.08], 843, 0.34, 859); S.q([-0.4, 6.25, 2.08], 849, 0.34, 864);
  }
  // ================================================================ 16 "Así que, por si acaso... elige una librería con baño" (872-957)
  if (seg(872, 958)) {
    const QC: Char[] = [Q1, Q2, Q3, Q4], QE: Expr[] = ["pained", "nervous", "shock", "pained"], neon = f >= 928 && f !== 930 && f !== 932 && f !== 933, glad = f >= 940;
    QUEUE.forEach(([x, y], k) => S.fig(QC[k], 5 + k, [x, y, hop(k, glad ? 0.12 : 0.07)], glad ? { expr: "relief_open", facing: 0, armL: "up", armR: "up" } : { expr: QE[k], facing: 1, armL: "low", armR: "low", sweat: k % 2 ? 0.6 : 1 }));
    if (neon) { S.props.neon = 1; S.lights.push({ p: [0, -1.4, 4.5], c: "#ff6ae0", e: 260 }); }
    if (f >= 936) S.sparkle([0, -0.5, 4.5], 1.5, 6, 0.3);
  }
  // ================================================================ 17 "¿Y a ti... te pasa?" (958-end)
  if (f >= 958) {
    const P: V3 = [0.46, 10.8, 0]; S.props.wcd = 1;
    if (f < 974) { MK([P[0], P[1], hop(0, 0.06)], { back: true, armL: "low", armR: "up" }); if (f % 4 < 2) S.fx("knock", 200, 200, fxKnock, [0.12, 11.7, 1.75], 0.3, 0.3, { emit: 1, roll: Math.PI }); }
    else { MK(P, { expr: f < 979 ? "nervous" : "smile", facing: 0, armR: "hip", armL: f < 979 ? "hang" : (Math.floor(f / 6) % 2 ? "wave" : "up"), sweat: f < 979 ? 0.6 : 0 });
      S.q([0.46, 10.75, 2.03], 979, 0.3); if (f >= 979) S.sparkle([0, 11.8, 2.5], 0.5, 4, 0.2); }
  }
  return { cam, cards: fitCards(cam, S.cards), crowd: 0, props: S.props, lights: S.lights };
};
void smooth; void figure; void fxImpact; void fxBang; void fxInk;
