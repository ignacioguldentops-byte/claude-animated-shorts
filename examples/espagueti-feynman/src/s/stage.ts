// Staging of "El espagueti": at frame f, the doodle cards (Nico, his grandmother, the physicist, the students, the gags) and
// the loose 3D things (props.mv: name -> [x, y, z, rx, ry, rz]): the 28 links of the hero spaghetti, broken pieces, heaps,
// the machine's chuck and sliding clamp. Pure function of f.
import { Pen, figure, Char, Pose } from "./toon";
import { fxQ, fxFlash, fxConfetti } from "./props";
import { fxBang, fxDust } from "./fx2";
import { fxImpact } from "./fx3";
import { fxStars } from "./toon";
import { SU } from "./fxs";
import { fxTally } from "./fxk";
import { fxThink } from "./props";
import { fxName, fxArc } from "./fxo";
import { fxArm, fxNum, fxNo2, fxYes2, fxMedal, thinkMedal, fxClock, fxFlag, fxWave, fxLabel, fxItaly, fxSteam, fxBulb, fxYear, fxAnger, fxSpoon, fxBoing, fxZzz, fxBack } from "./fxp";
import { NICO, NONNA, GENIO, ANA, RAJ } from "./cast";
import { V3, lerp, ramp, smooth, clamp01, camAt, Cam, GXO, LXO, SL, SN, MZ, MY, TOTAL } from "./story";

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
const SKIP = /^(G\||dust|conf|flash|impact|stars|arm|steam|spoon|boing|wavem|anger|back)/;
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
  type P2 = [number, number];
  const r4 = (v: number) => Math.round(v * 1e4) / 1e4, DL = SL / SN, PI = Math.PI;
  /** link i of the hero spaghetti: its centre and its angle in the vertical plane (from +x towards +z) */
  const link = (i: number, x: number, y: number, z: number, a: number) => { mv[`s${String(i).padStart(2, "0")}`] = [x, y, z, 0, -a, 0].map(r4); };
  /** a loose straight piece: centre, angle in the vertical plane, yaw */
  const bit = (k: number, x: number, y: number, z: number, a = 0, yaw = 0) => { mv[`bit${k}`] = [x, y, z, 0, -a, yaw].map(r4); };
  /** the points of a rod of n links from (x0, z0) with heading a0; k(j) = curvature of link j (rad per metre) */
  const curve = (x0: number, z0: number, a0: number, n: number, k: (j: number) => number): P2[] => {
    const pts: P2[] = [[x0, z0]]; let a = a0, x = x0, z = z0;
    for (let j = 0; j < n; j++) { const da = k(j) * DL; a += da / 2; x += DL * Math.cos(a); z += DL * Math.sin(a); a += da / 2; pts.push([x, z]); }
    return pts;
  };
  /** lay the links ids[j] on the segments of pts, at depth y */
  const lay = (ids: number[], pts: P2[], y: number) => { for (let j = 0; j + 1 < pts.length && j < ids.length; j++) { const [ax, az] = pts[j], [bx, bz] = pts[j + 1]; link(ids[j], (ax + bx) / 2, y, (az + bz) / 2, Math.atan2(bz - az, bx - ax)); } };
  const ids = (a: number, b: number) => { const o: number[] = []; if (a <= b) for (let i = a; i <= b; i++) o.push(i); else for (let i = a; i >= b; i--) o.push(i); return o; };
  /** the canvas point of a figure standing at P for the world point (wx, wz) */
  const cp = (P: V3, wx: number, wz: number, s = 1): P2 => [300 + (wx - P[0]) / (SU * s), 975 - (wz - P[2]) / (SU * s)];
  const heaps = (n: number) => { for (let k = 0; k < n; k++) mv[`heap${k}`] = [0, 0, 0, 0, 0, 0]; };
  /** somebody at P bends a spaghetti (a..b) in a U until it snaps in three at b: two stubs stay in the fists, the middle piece
   *  (bit 2) flies to `land` in T frames. Returns the fists as canvas points. */
  const bendSnap = (P: V3, a: number, b: number, o: { cz?: number; th1?: number; wide?: number; land?: V3; T?: number; th0?: number } = {}): { handL: P2; handR: P2 } => {
    const cz = o.cz ?? 1.0, th1 = o.th1 ?? 2.4, wide = o.wide ?? 0.27, y = P[1] - 0.06, cx = P[0], T = o.T ?? 12;
    if (f < b) {
      const w = clamp01((f - a) / (b - a)), th = lerp(o.th0 ?? 0.3, th1, Math.pow(w, 1.4)) + 0.04 * w * Math.sin(f * 2.3);
      const chord = 2 * (SL / th) * Math.sin(th / 2), z = cz + 0.03 * w, a0 = -th / 2;
      lay(ids(0, SN - 1), curve(cx - chord / 2, z, a0, SN, () => th / SL), y);
      return { handL: cp(P, cx - chord / 2 + 0.045 * Math.cos(a0), z + 0.045 * Math.sin(a0)), handR: cp(P, cx + chord / 2 - 0.045 * Math.cos(a0), z + 0.045 * Math.sin(a0)) };
    }
    const t = f - b, e = smooth(t / 5), chord1 = 2 * (SL / th1) * Math.sin(th1 / 2);
    const hx = lerp(chord1 / 2, wide, e), z = cz + 0.03 - 0.02 * e;
    const ang = lerp(-th1 / 2, 1.9, e) + 0.3 * Math.sin(1.9 * t) * Math.exp(-t / 5), kap = (th1 / SL) * Math.exp(-t / 1.2);
    lay(ids(0, 11), curve(cx - hx, z, ang, 12, () => kap), y);
    lay(ids(27, 20), curve(cx + hx, z, PI - ang, 8, () => -kap), y);
    const L = o.land ?? [cx + 0.06, P[1] - 0.9, 0.811], z0 = cz + 0.03 - (SL / th1) * (1 - Math.cos(th1 / 2));
    if (t < T) { const u = t / T; bit(2, lerp(cx, L[0], u), lerp(y, L[1], u), lerp(z0, L[2], u) + 0.8 * u * (1 - u), 3 * PI * u, 0.35 * u); }
    else { const k = t - T; bit(2, L[0], L[1], L[2] + (k < 6 ? 0.04 * Math.sin((PI * k) / 6) : 0), 0, 0.35); }
    return { handL: cp(P, cx - hx + 0.045 * Math.cos(ang), z + 0.045 * Math.sin(ang)), handR: cp(P, cx + hx - 0.045 * Math.cos(ang), z + 0.045 * Math.sin(ang)) };
  };
  /** Nico's table covered in pieces */
  const tableBits = (n = 12) => { for (let k = 0; k < n; k++) { const i = k < 2 ? k : k + 1; if (i === 8 || i === 9) continue;
    bit(i, -0.36 + 0.6 * hs(k, 1), 1.58 + 0.44 * hs(k, 2), 0.811 + 0.022 * (k % 2), 0, PI * hs(k, 3)); } };
  /** the machine: the rod between the twisting chuck (turn) and the sliding clamp, bowed down by A; brk >= 0: frames since it broke in two */
  const machine = (A: number, turn: number, brk = -1) => {
    const x0 = LXO - 0.33; mv.knob = [LXO - 0.35, MY, MZ, turn, 0, 0].map(r4);
    const kq = (j: number) => -A * ((2 * PI) / SL) * Math.cos((2 * PI * (j + 0.5)) / SN), full = curve(x0, MZ, 0, SN, kq), xe = full[SN][0];
    if (brk < 0) { lay(ids(0, SN - 1), full, MY); mv.clr = [xe - 0.02, MY, MZ, 0, 0, 0].map(r4); return xe; }
    const xr = lerp(xe, LXO + 0.44, smooth(brk / 5)), wob = 0.22 * Math.sin(1.9 * brk) * Math.exp(-brk / 5), d = Math.exp(-brk / 1.2);
    lay(ids(0, 13), curve(x0, MZ, wob, 14, (j) => kq(j) * d), MY); lay(ids(27, 14), curve(xr, MZ, PI + wob, 14, (j) => -kq(27 - j) * d), MY);
    mv.clr = [xr - 0.02, MY, MZ, 0, 0, 0].map(r4); return xr;
  };
  const NI: V3 = [0, 2.85, 0], G: V3 = [GXO + 0.1, 2.95, 0];
  const SKIN = NICO.skin ?? "#eab48c", SLEEVE = "#ff8a1a";

  // ================================================================ 0 "Si doblas un espagueti, casi nunca se parte en dos" (0-79)
  if (seg(0, 80)) {
    const h = bendSnap(NI, -8, 40);
    S.fig(NICO, 1, NI, f < 40 ? { expr: f < 27 ? "lick" : "nervous", sweat: f >= 27 ? 1 : 0, ...h } : { expr: f < 62 ? "shock" : "pained", ...h });
    S.impact([0, 2.7, 0.86], 40, 0.26, "#ffffff"); S.impact([-0.17, 2.7, 0.92], 41, 0.14); S.impact([0.17, 2.7, 0.92], 41, 0.14);
    S.icon("no2", 300, 300, fxNo2, 0, -0.165, 0.17, 59, 80, 1.5);
  }
  // ================================================================ 1 "Y eso desesperó a un premio Nobel" (80-130)
  if (seg(80, 131)) {
    heaps(3); const j = 0.012 * Math.sin(f * 2.2);
    S.fig(GENIO, 3, [G[0] + j, G[1], 0], { expr: "pained", handL: [196 + 6 * Math.sin(f * 1.3), 262], handR: [404 - 6 * Math.sin(f * 1.3), 262], sweat: 1 });
    S.icon("medal", 300, 420, fxMedal, 0.2, 0.4, 0.25, 108, 131, 1.5);
    if (f >= 108) S.sparkle(hud(cam, 0.2, 0.36, 1.45), 0.16, 4, 0.08);
  }
  // ================================================================ 2 "Nico solo quiere que quepan en la olla" (131-185)
  if (seg(131, 186)) {
    const NP: V3 = [0.6, 3.3, 0], push = Math.max(0, Math.sin((f - 131) * 0.55)), hz = 1.56 - 0.07 * push;
    S.fig(NICO, 1, NP, { expr: f < 160 ? "stern" : "nervous", sweat: f >= 160 ? 1 : 0, armL: "hip", handR: cp(NP, 0.9, hz) });
    const t = qt(f / 16, 8); S.fx(`steam|${t}`, 240, 300, (p) => fxSteam(p, t), [1.24, 3.95, 1.75], 0.3, 0.375, { emit: 0.9 });
    if (push > 0.6) S.fx("boing", 300, 200, fxBoing, [1.12, 3.5, 1.93], 0.34, 0.227);
    S.icon("name", 460, 250, (p) => fxName(p, "NICO"), -0.13, 0.43, 0.2, 134, 186, 1.5);
  }
  // ================================================================ 3 "los dobla... ¡y tres trozos!" (186-231)
  if (seg(186, 232)) {
    const h = bendSnap(NI, 184, 204);
    S.fig(NICO, 1, NI, f < 204 ? { expr: "lick", ...h } : { expr: f < 222 ? "shock" : "pained", ...h });
    S.impact([0, 2.7, 0.86], 204, 0.26, "#ffffff");
    const tag = (s: string, a: number, x: number, y: number, z: number) => { const k = pop(f, a, 5); if (k > 0.02) S.fx(`num|${s}`, 200, 200, (p) => fxNum(p, s, "#e3262a"), [x, y, z], 0.15 * k, 0.15 * k); };
    tag("1", 207, -0.42, 2.7, 1.4); tag("2", 215, 0.06, 1.9, 1.0); tag("3", 222, 0.4, 2.7, 1.38);
  }
  // ================================================================ 4 "Siempre" (232-244)
  if (seg(232, 245)) {
    tableBits(); const n = Math.min(5, 1 + Math.floor((f - 232) / 2));
    S.icon(`tally|${n}`, 380, 220, (p) => fxTally(p, n), 0, 0.3, 0.2, 232, 245, 1.5);
  }
  // ================================================================ 5 "Espera... ¿y el Nobel?" (245-281)
  if (seg(245, 282)) {
    tableBits();
    S.fig(NICO, 1, NI, f < 264 ? { expr: "neutral", armL: "hang", armR: "chin" } : { expr: "nervous", armL: "hang", armR: "chin" });
    S.q([0.4, 2.8, 1.82], 247, 0.32, 264);
    S.icon("think", 620, 460, (p) => fxThink(p, thinkMedal), 0.16, 0.36, 0.24, 264, 282, 1.5);
  }
  // ================================================================ 6 "Verás: Feynman pasó horas" (282-322) + 7 "rompiendo espaguetis en una cocina" (323-374)
  if (seg(282, 323)) {
    const h = bendSnap(G, 284, 300, { land: [GXO + 0.02, 2.02, 0.815] });
    S.fig(GENIO, 3, G, f < 300 ? { expr: "grin", ...h } : { expr: f < 312 ? "shock" : "smile", ...h });
    S.impact([G[0], 2.8, 0.86], 300, 0.26, "#ffffff");
    const t = Math.round((1 + (f - 308) * 0.04) * 20) / 20;
    S.icon(`clock|${t}`, 300, 300, (p) => fxClock(p, t), 0.17, 0.38, 0.2, 308, 323, 1.5);
  }
  if (seg(323, 375)) {
    const n = Math.floor((f - 323) / 9), a = 323 + 9 * n;
    const h = bendSnap(G, a - 1, a + 6, { T: 4, land: [GXO + lerp(-0.5, 0.6, hs(n, 1)), 1.7, 0.4], th0: 0.6 });
    S.fig(GENIO, 3, G, { expr: n < 2 ? "grin" : n < 4 ? "stern" : "pained", sweat: n >= 2 ? 1 : 0, ...h });
    S.impact([G[0], 2.8, 0.86], a + 6, 0.26, "#ffffff");
    heaps(f < 330 ? 0 : f < 345 ? 1 : f < 358 ? 2 : 3);
    const t = Math.round((1.6 + (f - 323) * 0.22) * 10) / 10;
    S.icon(`clock|${t}`, 300, 300, (p) => fxClock(p, t), 0.17, 0.38, 0.2, 308, 375, 1.5);
  }
  // ================================================================ 8 "y se rindió" (375-394)
  if (seg(375, 395)) {
    const G3: V3 = [GXO + 0.2, 2.95, 0], hx = G3[0] + 0.3, hz = 1.55 + 0.02 * Math.sin(f * 0.9), s = 0.36 / 340, t = qt(f / 12, 6);
    heaps(3);
    S.fig(GENIO, 3, G3, { expr: "dazed", armL: "hang", handR: cp(G3, hx, hz), tilt: -0.06 });
    S.fx(`flag|${t}`, 300, 340, (p) => fxFlag(p, t), [hx + 90 * s, 2.93, hz + 160 * s], 300 * s, 0.36);
    S.stars([G3[0], 2.9, 1.96], 375, 0.5, true);
  }
  // ================================================================ 9 "La respuesta tardó años" (395-433)
  if (seg(395, 434)) {
    heaps(3); const t = qt(f / 20, 8);
    S.fig(GENIO, 3, G, { expr: "relief", armL: "low", armR: "low", tilt: 0.16, headTilt: 0.3, blink: 1 });
    S.fx(`zzz|${t}`, 260, 260, (p) => fxZzz(p, t), [G[0] + 0.48, 2.9, 1.95], 0.34, 0.34);
    if (f < 422) { const k = Math.round((((f - 397) % 5) / 5) * 4) / 4; S.icon(`year||${k}`, 340, 400, (p) => fxYear(p, "", k), -0.19, -0.02, 0.26, 397, 422, 1.5, { roll: 0 }); }
    else { S.icon("year|2005", 340, 400, (p) => fxYear(p, "2005"), -0.19, -0.02, 0.28, 422, 434, 1.5, { roll: 0 }); S.sparkle(hud(cam, -0.19, -0.02, 1.45), 0.17, 5, 0.08); }
  }
  // ================================================================ 10 the slow replay: "al partirse, el espagueti da un latigazo... y se vuelve a romper" (434-527)
  if (seg(434, 528)) {
    const Y = 1.0, th = 2.0 + (f < 441 ? 0.03 * Math.sin(f * 2.3) : 0), k0 = th / SL, chord = 2 * (SL / th) * Math.sin(th / 2), HZ = 1.33, W = 0.075, W2 = 0.04;
    const HL: P2 = [-chord / 2, HZ], HR: P2 = [chord / 2, HZ];
    /** the curvature left at distance d from a free end once the release front has run F along the piece (amp: the bump that rides the front) */
    const Gk = (d: number, F: number, amp: number) => d < F - W2 ? 0 : d < F ? (d - F + W2) / W2 : d < F + W ? 1 + amp * Math.sin((PI * (d - F)) / W) : 1;
    const arm = (g: P2, side: number) => { const phi = 0.5 * side, s = 0.62 / 700, c: P2 = [g[0] + 240 * s * Math.sin(phi), g[1] - 240 * s * Math.cos(phi)];
      S.fx(`arm|${side}`, 300, 700, (p) => fxArm(p, SKIN, SLEEVE), [c[0], Y - 0.03, c[1]], 300 * s, 0.62, { roll: phi, mirror: side < 0, emit: 0.9 }); };
    const a0 = -th / 2, gl: P2 = [HL[0] + 0.04 * Math.cos(a0), HL[1] + 0.04 * Math.sin(a0)], gr: P2 = [HR[0] - 0.04 * Math.cos(a0), HR[1] + 0.04 * Math.sin(a0)];
    arm(gl, -1); arm(gr, 1);
    S.fx("back", 360, 640, fxBack, [0.05, Y + 0.3, 1.25], 1.9, 3.38, { emit: 1 });
    const tag = (s: string, a: number, x: number, z: number) => { const k = pop(f, a, 5); if (k > 0.02) S.fx(`num|${s}`, 200, 200, (p) => fxNum(p, s, "#e3262a"), [x, Y - 0.05, z], 0.1 * k, 0.1 * k); };
    if (f < 441) lay(ids(0, SN - 1), curve(HL[0], HZ, a0, SN, () => k0), Y);
    else {
      const t1 = f - 441, v = 0.175 / 59;
      // the left piece (links 0..11): its release front runs from the break towards the left fist
      const FL = v * t1 * 4, lp = curve(HL[0], HZ, a0, 12, (j) => k0 * Gk((11.5 - j) * DL, FL, 0.5)); lay(ids(0, 11), lp, Y);
      // the right piece (links 27..12 from the right fist): the front and its bump reach link 20 at frame 500
      const tt = Math.min(t1, 59), FR = v * tt, amp = lerp(0.4, 1.1, tt / 59);
      const rp = curve(HR[0], HZ, PI - a0, 16, (m) => -k0 * Gk((15.5 - m) * DL, FR, amp));
      if (f < 500) {
        lay(ids(27, 12), rp, Y);
        const mb = Math.max(0, Math.min(15, Math.round(15.5 - (FR + W / 2) / DL))), B = rp[mb], pulse = 0.09 + 0.03 * Math.sin(f * 1.1);
        if (t1 > 3) { S.fx("impact|#ff3b3b", 300, 300, (p) => fxImpact(p, "#ff3b3b"), [B[0], Y - 0.04, B[1]], pulse * (0.6 + amp), pulse * (0.6 + amp), { roll: f * 0.2, emit: 1.6 });
          const dir = Math.atan2(rp[Math.max(0, mb - 2)][1] - B[1], rp[Math.max(0, mb - 2)][0] - B[0]);
          S.fx("wavem", 360, 200, fxWave, [B[0] + 0.07 * Math.sin(dir), Y - 0.05, B[1] - 0.07 * Math.cos(dir)], 0.15, 0.083, { roll: dir, emit: 1 }); }
      } else {
        const t2 = f - 500, st = curve(HR[0], HZ, PI - a0, 8, (m) => -k0 * Gk((7.5 - m) * DL, 0.03 * t2, 0.4)); lay(ids(27, 20), st, Y);
        const pa = rp[8], pb = rp[16], cx = (pa[0] + pb[0]) / 2 - 0.0022 * t2, cz = (pa[1] + pb[1]) / 2 - 0.0035 * t2, an = Math.atan2(pa[1] - pb[1], pa[0] - pb[0]) + 0.03 * t2;
        bit(2, cx, Y, cz, an, 0);
        tag("1", 508, lp[6][0] - 0.09, lp[6][1] + 0.02); tag("2", 513, cx, cz + 0.1); tag("3", 518, st[4][0] + 0.09, st[4][1] - 0.03);
      }
      S.impact([lp[12][0], Y - 0.05, lp[12][1]], 441, 0.3, "#ffffff"); S.impact([rp[8][0], Y - 0.05, rp[8][1]], 500, 0.3, "#ffffff");
    }
    S.icon("lab|latigazo", 700, 200, (p) => fxLabel(p, "¡LATIGAZO!"), 0, 0.2, 0.085, 480, 500, 1.5);
    S.icon("lab|lenta", 700, 200, (p) => fxLabel(p, "CÁMARA LENTA", "#ffd21a", "#18225e"), 0, 0.22, 0.075, 436, 476, 1.5);
  }
  // ================================================================ 11 "¿El truco?" (528-545) + 12 "Retuércelo casi una vuelta y dóblalo despacio: se parte en dos" (546-638)
  if (seg(528, 639)) {
    const A1 = 0.8, turn = 0.9 * 2 * PI * smooth((f - 548) / 32), A = A1 * smooth((f - 587) / 24) + (f >= 600 && f < 614 ? 0.012 * Math.sin(f * 2.1) : 0);
    machine(f < 614 ? A : A1, turn, f < 614 ? -1 : f - 614);
    const AN: V3 = [LXO - 0.25, 3.0, 0], RA: V3 = [LXO + 0.27, 3.0, 0], up = f % 8 < 4, o = { scale: 0.8 };
    if (f < 546) { S.fig(ANA, 4, AN, { expr: "grin", armL: "hang", armR: "up" }, o); S.fig(RAJ, 5, RA, { expr: "smile", armL: "chin", armR: "hang" }, o); }
    else if (f < 614) { S.fig(ANA, 4, AN, { expr: f < 587 ? "smile" : "nervous", armL: "hang", armR: "chin", sweat: f >= 598 ? 1 : 0 }, o); S.fig(RAJ, 5, RA, { expr: f < 587 ? "grin" : "nervous", armL: "chin", armR: "hang", sweat: f >= 598 ? 1 : 0 }, o); }
    else { S.fig(ANA, 4, [AN[0], 3.0, up ? 0.05 : 0], { expr: "laugh", armL: "hang", armR: "up" }, o); S.fig(RAJ, 5, [RA[0], 3.0, up ? 0 : 0.05], { expr: "laugh", armL: "up", armR: "hang" }, o); }
    if (seg(530, 546)) { const k = pop(f, 530); S.fx("bulb", 240, 320, fxBulb, [LXO + 0.05, 2.95, 1.9], 0.24 * k, 0.32 * k); S.sparkle([LXO + 0.05, 2.9, 1.9], 0.3, 4, 0.1); }
    const fr = Math.round((turn / (2 * PI)) * 24) / 24;
    S.icon(`arc|${fr}|`, 420, 420, (p) => fxArc(p, fr, ""), 0, 0.4, 0.24, 548, 587, 1.5);
    S.impact([LXO + 0.03, MY - 0.06, MZ - 0.15], 614, 0.26, "#ffffff");
    S.icon("yes2", 300, 300, fxYes2, 0, 0.38, 0.22, 618, 639, 1.5);
    if (f >= 616) S.confetti([LXO, 2.5, 1.3], 616, 16, 1.2, 1.5);
  }
  // ================================================================ 13 "Aunque la abuela de Nico, italiana" (639-694)
  const spoon = (hx: number, y: number, hz: number, h = 0.5, roll = 0) => { const s = h / 460; S.fx("spoon", 140, 460, fxSpoon, [hx - 210 * s * Math.sin(roll), y, hz + 210 * s * Math.cos(roll)], 140 * s, h, { roll, emit: 0.9 }); };
  if (seg(639, 695)) {
    const NK: V3 = [-0.12, 2.85, 0], z = 1.0, nx = lerp(1.5, 0.38, smooth((f - 651) / 9)), NO: V3 = [nx, 3.3, 0];
    bit(8, NK[0] - 0.2, 2.79, z + 0.13, PI / 2, 0); bit(9, NK[0] + 0.2, 2.79, z + 0.13, PI / 2, 0);
    S.fig(NICO, 1, NK, { expr: f < 668 ? "grin" : f < 680 ? "neutral" : "nervous", sweat: f >= 680 ? 1 : 0, handL: cp(NK, NK[0] - 0.2, z), handR: cp(NK, NK[0] + 0.2, z) });
    if (f < 660) S.sparkle([NK[0], 2.7, 1.2], 0.36, 4, 0.1);
    if (f >= 651) S.fig(NONNA, 2, NO, { expr: "stern", armL: "hang", armR: "hang" });
    if (f >= 674) { const t = qt(f / 14, 7), k = pop(f, 674); S.fx(`italy|${t}`, 320, 220, (p) => fxItaly(p, t), [0.4, 3.28, 2.17], 0.36 * k, 0.25 * k); }
  }
  // ================================================================ 14 "opina otra cosa" (695-724)
  if (seg(695, 725)) {
    const NO: V3 = [0.5, 3.3, 0], hx = NO[0] + 0.34, hz = 1.56 + 0.03 * Math.sin(f * 1.3), k = 1 + 0.12 * Math.sin(f * 0.9);
    S.fig(NONNA, 2, NO, { expr: "stern", armL: "hip", handR: cp(NO, hx, hz) });
    spoon(hx, 3.27, hz, 0.5, 0.1 * Math.sin(f * 1.3));
    S.fx("anger", 200, 200, fxAnger, [NO[0] - 0.27, 3.25, 1.84], 0.16 * k, 0.16 * k);
  }
  // ================================================================ 15 "¿Y tú... los partes?" (725-780)
  if (f >= 725) {
    const NF: V3 = [-0.08, 1.0, 0], NB: V3 = [0.46, 2.85, 0], hx = NB[0] + 0.27, hz = 1.56 + 0.03 * Math.sin(f * 1.3) + 0.08 * ramp(f, 762, 768);
    S.fig(NONNA, 2, NB, { expr: "stern", armL: "hang", handR: cp(NB, hx, hz) }); spoon(hx, 2.82, hz, 0.5, 0.1 * Math.sin(f * 1.3));
    if (f >= 764) { const k = pop(f, 764) * (1 + 0.1 * Math.sin(f * 0.9)); S.fx("anger", 200, 200, fxAnger, [NB[0] - 0.27, 2.8, 1.84], 0.16 * k, 0.16 * k); }
    if (f < 759) { S.fig(NICO, 1, NF, { expr: "smile", armL: "hip", armR: "chin" }); S.q([NF[0] + 0.42, 0.95, 1.8], 727, 0.34, 759); }
    else { const h = bendSnap(NF, 764, 800, { th0: 0.04, th1: 1.0 }); S.fig(NICO, 1, NF, { expr: "lick", ...h }); }
  }
  void SHRUG_L; void SHRUG_R; void TOTAL; void fxDust; void fxBang; void fxMedal; void lerp; void fxItaly;
  return { cam, cards: fitCards(cam, S.cards), crowd: 0, props: S.props, lights: S.lights };
};
