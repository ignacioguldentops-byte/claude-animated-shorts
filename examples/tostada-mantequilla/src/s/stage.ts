// Staging of "La tostada": at frame f, the doodle cards (Paco, the physicist, the children, the cat, the gags) and the loose
// 3D slices of toast (props.mv: name -> [x, y, z, rx, ry, rz]). Pure function of f.
import { Pen, figure, Char, Pose, Expr } from "./toon";
import { fxQ, fxFlash, fxConfetti } from "./props";
import { fxBang, fxDust } from "./fx2";
import { fxImpact } from "./fx3";
import { fxStars } from "./toon";
import { SU } from "./fxs";
import { fxTally, fxDown, fxCal } from "./fxk";
import { fxTick } from "./fxs";
import { fxHalo, fxThink } from "./props";
import { fxCat, fxSplat, fxStamp, fxName, fxWeek, fxButterFace, fxStorm, fxArc, fxHeight, fxCount, fxRatio, thinkTable } from "./fxo";
import { PACO, FISICO, K1, K2, K3 } from "./cast";
import { V3, lerp, ramp, smooth, clamp01, camAt, Cam, SXO, CXO, GXO, KIDS, TOTAL } from "./story";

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
const SKIP = /^(G\||dust|conf|flash|impact|stars|cat|bface|halo|splat|downw|storm)/;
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
  const mv: Record<string, number[]> = {}; S.props.mv = mv;
  /** a loose 3D slice of toast: centre and XYZ Euler angles (butter on +z when flat) */
  const toast = (k: number, x: number, y: number, z: number, rx = 0, ry = 0, rz = 0) => { mv[`toast${k}`] = [x, y, z, rx, ry, rz].map((v) => Math.round(v * 1e4) / 1e4); };
  const PA = (pos: V3, pose: Pose, o: { scale?: number; roll?: number; mirror?: boolean } = {}) => S.fig(PACO, 1, pos, pose, o);
  /** the cat sitting with its paws at P */
  const cat = (P: V3, pose: number, lx = 0, ly = 0, s = 1) => { const t = qt(f / 24, 8);
    S.fx(`cat|${pose}|${t}|${lx}|${ly}`, 420, 460, (p) => fxCat(p, pose, t, lx, ly), [P[0], P[1], P[2] + 0.3 * s], 0.6 * s, 0.66 * s, { emit: 0.85, lit: 0.35, shadow: true }); };
  /** the butter splat on the floor under a slice */
  const splat = (x: number, y: number, a: number, size = 0.7) => { const s = pop(f, a, 5); if (s > 0.02) S.fx("splat", 400, 300, fxSplat, [x, y, 0.006], size * s, size * 0.75 * s, { mode: "flat", emit: 1 }); };
  /** the state of a slice falling from a table's right edge (+x), u 0..1: it turns `turns` in all */
  const st = (u: number, ox: number, y: number, zt: number, turns: number): [number, number, number, number, number, number] =>
    [lerp(ox + 0.84, ox + (zt > 2 ? 1.3 : 1.0), u), y, lerp(zt + 0.02, turns < 0.75 ? 0.032 : 0.022, Math.pow(u, 1.6)), 0, 0.4 + (turns * 2 * Math.PI - 0.4) * u, 0];
  /** slide a..b from the plate to the edge, tip b..c, fall c..d; ghosts = copies left in the air at those u (strobe) */
  const edge = (k: number, a: number, b: number, c: number, d: number, ox: number, y: number, zt: number, turns: number, ghosts: number[] = []) => {
    if (f < a) toast(k, ox + 0.5, y, zt + 0.039);
    else if (f < b) toast(k, lerp(ox + 0.5, ox + 0.8, smooth((f - a) / (b - a))), y, zt + 0.039);
    else if (f < c) { const t = (f - b) / (c - b); toast(k, lerp(ox + 0.8, ox + 0.84, t), y, zt + 0.039 - 0.015 * t, 0, 0.4 * t * t, 0); }
    else { const u = clamp01((f - c) / (d - c)); toast(k, ...st(u, ox, y, zt, turns)); ghosts.forEach((gu, i) => { if (u > gu) toast(k + 1 + i, ...st(gu, ox, y + 0.012 * (i + 1), zt, turns)); }); }   // the copies sit a little behind: coplanar faces render black
  };
  /** a child's slice pushed off the front edge of the bench (towards the camera): slide sl, tip tp, fall fl frames from a */
  const kpush = (k: number, x: number, a: number, sl: number, tp: number, fl: number) => {
    const y0 = 3.74, ye = 3.48, zt = 0.6;
    if (f < a) toast(k, x, y0, zt + 0.039);
    else if (f < a + sl) toast(k, x, lerp(y0, ye, smooth((f - a) / sl)), zt + 0.039);
    else if (f < a + sl + tp) { const t = (f - a - sl) / tp; toast(k, x, ye - 0.03 * t, zt + 0.03, 0.4 * t, 0, 0); }
    else { const u = clamp01((f - a - sl - tp) / fl); toast(k, x, lerp(ye - 0.03, 3.2, u), lerp(zt + 0.02, 0.032, Math.pow(u, 1.6)), 0.4 + (Math.PI - 0.4) * u, 0, 0); }
  };
  const P: V3 = [0.12, 2.5, 0], CAT: V3 = [0.72, 2.85, 0];
  const SP: [number, number, number][] = [[1.0, 2.03, 0.3], [0.86, 1.55, -0.5], [1.34, 1.72, 1.1]];
  const floor3 = () => { SP.forEach(([x, y, rz], i) => { toast(i, x, y, 0.032, 0, Math.PI, rz); splat(x, y, 0, 0.62); }); };
  const land = (x: number, y: number, a: number) => { if (f >= a) splat(x, y, a); S.impact([x, y - 0.06, 0.15], a, 0.6); S.puffs([x, y - 0.06, 0.2], a, 0.8); };

  // ================================================================ 0 "Si se te cae la tostada... cae por la mantequilla" (0-78)
  if (seg(0, 79)) {
    edge(0, 8, 17, 21, 43, 0, 2.03, 0.76, 0.5);
    S.impact([0.46, 2.2, 1.0], 8, 0.4, "#ffffff");
    if (f < 14) PA(P, { expr: "grin", armL: "up", holdL: "cup", armR: "hip", tilt: f >= 8 ? 0.1 : 0 });
    else PA(P, { expr: "shock", armL: "up", armR: "up" });
    if (f < 7) S.sparkle([0.5, 1.98, 0.92], 0.2, 3, 0.12);
    if (f >= 34) cat(CAT, f < 60 ? 1 : 0, 0.6, 0.8);
    land(1.0, 2.03, 43);
    if (seg(52, 79)) { const s = pop(f, 52); S.fx("downw|r", 200, 300, (p) => fxDown(p, "#e3262a"), [1.0, 1.98, 0.52 + 0.04 * Math.sin(f * 0.6)], 0.2 * s, 0.3 * s); }
  }
  // ================================================================ 1 "Y la culpa es de tu mesa" (79-116)
  if (seg(79, 117)) {
    PA(P, { expr: "stern", armL: "hip", armR: "hip" });
    toast(0, 1.0, 2.03, 0.032, 0, Math.PI, 0.3); splat(1.0, 2.03, 0);
    S.icon("stamp", 760, 300, (p) => fxStamp(p, "CULPABLE"), 0, -0.2, 0.36, 100, 117, 1.6);
    if (seg(100, 117)) S.sparkle(hud(cam, 0, -0.2, 1.55), 0.42, 5, 0.12);
  }
  // ================================================================ 2 "Paco lo sufre cada mañana: codazo... ¡y al suelo!" (117-192)
  if (seg(117, 193)) {
    edge(0, 159, 164, 167, 183, 0, 2.03, 0.76, 0.5);
    if (f < 159) PA(P, { expr: f < 136 ? "smile" : "relief", armL: f > 126 && f % 16 < 8 ? "mouth" : "up", holdL: "cup", armR: "hip" });
    else if (f < 166) PA(P, { expr: "grin", armL: "up", holdL: "cup", armR: "hip", tilt: 0.1 });
    else PA(P, { expr: "shock", armL: "up", armR: "up" });
    S.impact([0.46, 2.2, 1.0], 159, 0.45, "#ffffff");
    S.icon("name", 460, 250, (p) => fxName(p, "PACO"), -0.2, 0.42, 0.24, 120, 159, 1.5);
    const n = Math.max(0, Math.min(7, Math.floor((f - 134) / 3)));
    S.icon(`week|${n}`, 760, 200, (p) => fxWeek(p, n), 0, -0.33, 0.13, 134, 160, 1.5);
    land(1.0, 2.03, 183);
  }
  // ================================================================ 3 "Boca abajo. Siempre." (193-229)
  if (seg(193, 230)) {
    const n = Math.min(2, Math.floor((f - 193) / 12)), a = 193 + 12 * n, k = f - a;
    for (let i = 0; i <= n; i++) { const [x, y, rz] = SP[i];
      if (i < n || k >= 5) { toast(i, x, y, 0.032, 0, Math.PI, rz); splat(x, y, i < n ? 0 : a + 5, 0.62); }
      else { const u = k / 5; toast(i, x - 0.12 * (1 - u), y, lerp(1.0, 0.032, u * u), 0, 0.6 + (Math.PI - 0.6) * u, rz); } }
    S.impact([SP[n][0], SP[n][1] - 0.05, 0.15], a + 5, 0.55);
    S.icon(`tally|${n + 1}`, 380, 220, (p) => fxTally(p, n + 1), -0.2, 0.5, 0.17, a + 5, 230, 1.3);
    cat([1.34, 2.8, 0], k >= 5 && k < 9 ? 1 : 0, -0.4, 0.8);
  }
  // ================================================================ 4 "Él culpa a la mantequilla" (230-265)
  if (seg(230, 266)) {
    const B: V3 = [-0.04, 1.89, 0.83], k = Math.floor(f / 3) % 2, s = pop(f, 236);
    PA(P, { expr: "stern", armL: [-52, 112, -20], armR: "hip" });
    S.fx(`bface|${k}`, 220, 160, (p) => fxButterFace(p, k), [B[0] + 0.003 * (k ? 1 : -1), B[1], B[2]], 0.19, 0.138);
    S.fx("downw|r", 200, 300, (p) => fxDown(p, "#e3262a"), [B[0], B[1], 1.06 + 0.02 * Math.sin(f * 0.7)], 0.12 * s, 0.18 * s);
    floor3();
  }
  // ================================================================ 5 "A la mala suerte" (266-290)
  if (seg(266, 291)) {
    const fl = f % 7 < 2;
    PA(P, { expr: "pained", armL: "hip", armR: Math.floor(f / 3) % 2 ? "up" : "wave" });
    S.fx(`storm|${fl}`, 420, 400, (p) => fxStorm(p, fl), [0.12, 1.72, 1.93], 0.48, 0.457);
    S.icon("cal|MARTES|13", 340, 400, (p) => fxCal(p, "MARTES", "13"), -0.22, -0.3, 0.26, 268, 291, 1.4);
    floor3();
  }
  // ================================================================ 6 "Al gato" (291-306)
  if (seg(291, 307)) {
    cat(CAT, f < 300 ? 2 : 3);
    S.fx("halo", 400, 160, fxHalo, [CAT[0], CAT[1] - 0.02, 0.74 + 0.01 * Math.sin(f * 0.6)], 0.34, 0.136, { roll: 0.05 * Math.sin(f * 0.5) });
    S.sparkle([CAT[0], CAT[1] - 0.1, 0.42], 0.42, 4, 0.12);
    floor3();
  }
  // ================================================================ 7 "Espera... ¿y la mesa qué tiene que ver?" (307-361)
  if (seg(307, 362)) {
    PA(P, f < 327 ? { expr: "neutral", armL: "hang", armR: "chin" } : { expr: "nervous", armL: "hip", armR: "chin" });
    S.q([0.52, 2.44, 1.8], 311, 0.34, 329);
    S.icon("think", 620, 460, (p) => fxThink(p, thinkTable), 0.18, 0.4, 0.26, 329, 362, 1.5);
    floor3();
  }
  // ================================================================ 8 "Verás: un físico inglés lo calculó" (362-417)
  if (seg(362, 418)) {
    const F: V3 = [SXO + 0.3, 4.4, 0];
    S.fig(FISICO, 2, F, f < 401 ? { expr: "smile", facing: -1, armL: "point", armR: "hip" } : { expr: "grin", facing: 0, armL: "point", armR: "up", holdR: "cup" });
    if (f >= 380) S.sparkle([SXO - 0.25, 5.9, 1.9], 0.5, 4, 0.16);
    S.icon("tick", 260, 260, fxTick, 0.27, 0.5, 0.24, 403, 418, 2.4);
  }
  // ================================================================ 9 the slow replay: "...solo le da tiempo a media vuelta" (418-548)
  if (seg(418, 549)) {
    edge(0, 422, 450, 478, 538, 0, 2.03, 0.76, 0.5, [0.427, 0.713]);
    const th = f < 450 ? 0 : f < 478 ? 0.4 * ((f - 450) / 28) ** 2 : 0.4 + (Math.PI - 0.4) * clamp01((f - 478) / 60);
    const fr = Math.round((th / (2 * Math.PI)) * 24) / 24, lab = f >= 528;
    S.icon(`arc|${fr}|${lab}`, 420, 420, (p) => fxArc(p, fr, lab ? "½" : ""), 0.14, 0.32, 0.2, 455, 549, 1.0);
    if (seg(487, 528)) { const s = pop(f, 487) * (1 - ramp(f, 524, 528)); void s; }
    S.icon("h75", 300, 720, (p) => fxHeight(p, "75 cm"), -0.11, -0.03, 0.24, 487, 528, 0.8);
    land(1.0, 2.03, 538);
  }
  // ================================================================ 10 the classroom: "Mil niños la tiraron veintiún mil veces..." (549-661)
  if (seg(549, 662)) {
    const KC = [K1, K2, K3];
    KIDS.forEach((dx, i) => { const x = CXO + dx;
      if (f < 578) { kpush(i, x, 560 + 2 * i, 4, 2, 10); S.impact([x, 3.15, 0.12], 576 + 2 * i, 0.5, "#ffdc00"); }
      else if (f < 608) { const L = Math.floor((f - 578) / 10); kpush(i, x, 578 + 10 * L + (i % 2), 3, 1, 5); }
      else toast(i, x, 3.2, 0.032, Math.PI, 0, 0.3 * (i - 1));
      const push = f < 578 ? seg(560 + 2 * i, 567 + 2 * i) : f < 608 ? (f - 578 - (i % 2) + 10) % 10 < 4 : false, up = (f + i * 3) % 8 < 4;
      S.fig(KC[i], 3 + i, [x, 4.08, 0], f >= 608 ? { expr: "laugh", armL: up ? "up" : "wave", armR: up ? "wave" : "up" } : push ? { expr: "grin", armL: "front", armR: "front" } : { expr: i === 1 ? "smile" : "grin", armL: "hang", armR: "hang" }, { scale: 0.85 });
    });
    S.icon("cnt|N", 660, 300, (p) => fxCount(p, "NIÑOS", "1.000"), 0, 0.6, 0.26, 551, 578, 2.6);
    const v = Math.round((21000 * clamp01((f - 580) / 22)) / 700) * 700, vs = v >= 1000 ? `${Math.floor(v / 1000)}.${String(v % 1000).padStart(3, "0")}` : `${v}`;
    S.icon(`cnt|${vs}`, 660, 300, (p) => fxCount(p, "TOSTADAS", vs), 0, 0.6, 0.26, 578, 611, 2.6);
    const rk = f < 614 ? 0 : f < 640 ? 1 : 2;
    S.icon(`ratio|${rk}`, 800, 340, (p) => fxRatio(p, rk), 0, -0.12, 0.3, 610, 662, 1.5);
  }
  // ================================================================ 11 the garden: "¿La solución? Una mesa de tres metros..." (662-782)
  if (seg(662, 783)) {
    const G: V3 = [GXO + 0.12, 3.75, 2.24], up = f % 8 < 4;
    toast(0, GXO + 0.5, 3.18, 3.035);
    PA(G, f < 756 ? { expr: "grin", armL: "up", holdL: "cup", armR: "hip" } : { expr: "laugh", armL: up ? "up" : "wave", armR: up ? "wave" : "up" });
    cat([GXO + 1.1, 2.3, 0], 4, -0.3, -0.8);
    S.q([GXO + 1.35, 2.28, 1.0], 664, 0.34, 684);
    S.icon("h3", 300, 720, (p) => fxHeight(p, "3 m"), -0.3, -0.05, 0.8, 694, 726, 2.6);
    const fr = Math.round(clamp01((f - 728) / 16) * 24) / 24, lab = f >= 744;
    S.icon(`arc|${fr}|${lab}`, 420, 420, (p) => fxArc(p, fr, lab ? "1" : ""), -0.27, 0.44, 0.3, 727, 757, 2.4);
    if (f >= 756) { S.sparkle([G[0], 3.7, 3.9], 0.6, 5, 0.18); S.confetti([GXO + 0.1, 3.4, 3.2], 756, 16, 1.6, 1.6); }
  }
  // ================================================================ 12 "La tostada cayó perfecta... y Paco, encima" (783-858)
  const T0 = GXO + 1.3, C2: V3 = [GXO + 1.88, 3.0, 0], SIT: V3 = [T0, 3.34, 0];
  if (seg(783, 859)) {
    edge(0, 785, 789, 792, 815, GXO, 3.18, 3.0, 1, f < 828 ? [0.29, 0.645] : []);
    if (f < 830) { const lean = ramp(f, 792, 812), slip = ramp(f, 822, 830);
      PA([GXO + 0.12 + 0.3 * lean + 0.3 * slip, 3.75, 2.24], f < 792 ? { expr: "grin", armL: "up", armR: "hip", tilt: f >= 785 && f < 790 ? 0.1 : 0 }
        : f < 822 ? { expr: f < 815 ? "smile" : "laugh", armL: "low", armR: "low", tilt: 0.15 * lean } : { expr: "shock", armL: "up", armR: "up", tilt: 0.15 + 0.3 * slip }); }
    else if (f < 842) { const t = (f - 830) / 12, a = t * 2 * Math.PI, cx = lerp(GXO + 0.9, SIT[0], t), cz = lerp(3.4, 0.95, t * t);   // tumbling about his middle
      PA([cx + 0.95 * Math.sin(a), lerp(3.6, SIT[1], t), cz - 0.95 * Math.cos(a)], { expr: "shock", legs: "run", phase: qt(f / 6), armL: "up", armR: "up" }, { roll: a }); }
    else PA(SIT, { legs: "sit", expr: "dazed", armL: "low", armR: "low" });
    if (f >= 842) { const t = clamp01((f - 842) / 13); toast(0, lerp(T0, SIT[0], t), lerp(3.18, SIT[1], t), lerp(0.1, 1.46, t) + 1.3 * Math.sin(Math.PI * t), 0, 2 * Math.PI + 3 * Math.PI * t, 0.2 * t); }
    S.impact([GXO + 0.46, 3.4, 3.25], 785, 0.45, "#ffffff"); S.impact([T0, 3.1, 0.12], 815, 0.6, "#ffffff");
    if (seg(815, 842)) { const s = pop(f, 817); S.sparkle([T0, 3.1, 0.25], 0.4, 5, 0.16); void s; }
    S.icon("tick", 260, 260, fxTick, -0.2, 0.42, 0.2, 817, 838, 1.2);
    cat(C2, f < 815 ? 4 : f < 834 ? 0 : f < 852 ? 1 : 0, -0.7, f < 815 ? -0.8 : 0.5);
    if (f >= 842) { S.impact([T0, 3.2, 0.5], 842, 1.5); S.puffs([T0 - 0.3, 3.15, 0.25], 842, 1.0); S.puffs([T0 + 0.3, 3.15, 0.25], 843, 1.0); }
    if (f >= 846) S.stars([SIT[0], 3.28, 1.85], 846, 0.8, true);
    S.impact([SIT[0], 3.2, 1.5], 855, 0.5, "#ffdc00");
  }
  // ================================================================ 13 "¿Y la tuya... cómo cae?" (859-end)
  if (f >= 859) {
    PA(SIT, { legs: "sit", expr: f < 900 ? "dazed" : "pained", armL: "low", armR: "low" });
    toast(0, SIT[0], SIT[1], 1.46, 0, Math.PI, 0.2);
    S.stars([SIT[0], 3.28, 1.85], 846, 0.8, true);
    cat(C2, 3, -0.6, -0.4);
    S.q([T0 + 0.5, 3.2, 1.6], 878, 0.36);
  }
  void SHRUG_L; void SHRUG_R; void TOTAL;
  return { cam, cards: fitCards(cam, S.cards), crowd: 0, props: S.props, lights: S.lights };
};
