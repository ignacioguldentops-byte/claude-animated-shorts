// Staging of "La guerra de los emús": at frame f, the doodle cards (Bill, the major, the two gunners, the emus, the gags) and the per-frame
// set controls (the truck, the eaten wheat). Pure function of f.
import { Pen, figure, Char, Pose, Expr } from "./toon";
import { fxQ, fxFlash, fxConfetti } from "./props";
import { fxBang } from "./fx2";
import { fxImpact } from "./fx3";
import { fxStars } from "./toon";
import { SU } from "./fxs";
import { fxStreak } from "./fxl";
import { emu, EmuPose, EW, EH, ESU } from "./fxe";
import { fxGun, fxPhone, fxFlag, fxBig, fxCal, fxDream, fxShield, fxDust, fxTracer, fxFeather } from "./fxm";
import { BILL, MAYOR, SARG, ARTI } from "./cast";
import { V3, lerp, ramp, smooth, clamp01, camAt, Cam, ground, trkY, shotAt, truckAt, onTruck, HOOK, BILLF, VERANDA, TRUCK_STOP, DAMH, MAJ_Q, VIG, END } from "./story";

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
  puffs(c: V3, a: number, size = 0.7) { const t = (this.f - a) / 18; if (t >= 0 && t < 1) this.fx(`dust|${Math.round(t * 18)}`, 300, 260, (p) => fxDust(p, t), c, size, size * 0.87, { emit: 0.8, lit: 0.3 }); }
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
const SKIP = /^(G\||E\||dust|conf|flash|impact|stars|streak|tracer|gun|feather|phone|flag)/;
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


const TAU = Math.PI * 2;
const qph = (ph: number) => { const s = Math.round((ph / TAU) * 8) / 8; return (((s % 1) + 1) % 1) * TAU; };
const qt = (t: number, n = 8) => Math.round((((t % 1) + 1) % 1) * n) / n;
/** an emu of the herd: seed, start offset, lane */
type Herd = { x: number; y: number; ph: number; s: number };
const herd = (n: number, seed: number, cx: number, cy: number, rx: number, ry: number): Herd[] =>
  Array.from({ length: n }, (_, k) => ({ x: cx + rx * (2 * hs(k, seed) - 1), y: cy + ry * (2 * hs(k, seed + 1) - 1), ph: TAU * hs(k, seed + 2), s: 0.92 + 0.16 * hs(k, seed + 3) }));

export const stage = (_id: number, f: number): Frame => {
  const S = new Stager(); S.f = f; const cam = camAt(f); S.cam = cam;
  const ex = <T,>(pairs: [number, T][], d: T): T => { let e = d; for (const [a, x] of pairs) if (f >= a) e = x; return e; };
  const seg = (a: number, b: number) => f >= a && f < b;
  const G = (x: number, y: number, dz = 0): V3 => [x, y, ground(x, y) + dz];
  const fw = norm([cam.look[0] - cam.pos[0], cam.look[1] - cam.pos[1], 0]), rt = [fw[1], -fw[0]];
  /** an emu card (side view): heading hd in the world, mirrored when it runs to the left of the screen */
  const E = (seed: number, x: number, y: number, hd: number, q: EmuPose, o: { scale?: number; sink?: number; z?: number } = {}) => {
    const s = o.scale ?? 1, z0 = (o.z ?? ground(x, y)) - (o.sink ?? 0);
    const left = Math.cos(hd) * rt[0] + Math.sin(hd) * rt[1] < 0;
    const qq: EmuPose = { blink: lidAt(f, seed + 50), ...q }; if (qq.phase !== undefined) qq.phase = qph(qq.phase);
    S.cards.push({ key: `E|${fkey(qq)}`, draw: (p) => emu(p, qq), cw: EW, ch: EH, kind: "fig", x, y, z: z0, w: EW * ESU * s, h: EH * ESU * s, mode: "bill", mirror: left, shadow: true });
  };
  /** the machine gun on its tripod (feet on the ground at pos) */
  const gun = (pos: V3, state: number, mir = false, size = 1.3) => {
    const t = state === 1 ? (f % 3) / 3 : 0;
    S.cards.push({ key: `gun|${state}|${q(t, 6)}`, draw: (p) => fxGun(p, state, t), cw: 760, ch: 420, kind: "fig", x: pos[0], y: pos[1], z: pos[2], w: size, h: (size * 420) / 760, mode: "bill", mirror: mir, shadow: true });
  };
  /** a thin card laid in screen space from A to B (tracers) */
  const between = (key: string, cw: number, ch: number, draw: (p: Pen) => void, A: V3, B: V3, thick: number, o: Partial<Card> = {}) => {
    const f3 = norm([cam.look[0] - cam.pos[0], cam.look[1] - cam.pos[1], cam.look[2] - cam.pos[2]]), r3 = norm([f3[1], -f3[0], 0]);
    const up: V3 = [r3[1] * f3[2] - r3[2] * f3[1], r3[2] * f3[0] - r3[0] * f3[2], r3[0] * f3[1] - r3[1] * f3[0]];
    const pr = (P: V3) => { const d: V3 = [P[0] - cam.pos[0], P[1] - cam.pos[1], P[2] - cam.pos[2]], z = d[0] * f3[0] + d[1] * f3[1] + d[2] * f3[2];
      return [(d[0] * r3[0] + d[1] * r3[1] + d[2] * r3[2]) / z, (d[0] * up[0] + d[1] * up[1] + d[2] * up[2]) / z, z]; };
    const a = pr(A), b = pr(B); if (a[2] < 0.5 || b[2] < 0.5) return;
    const D = (a[2] + b[2]) / 2, mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2, dx = b[0] - a[0], dy = b[1] - a[1], L = D * Math.hypot(dx, dy);
    const M: V3 = [cam.pos[0] + f3[0] * D + r3[0] * mx * D + up[0] * my * D, cam.pos[1] + f3[1] * D + r3[1] * mx * D + up[1] * my * D, cam.pos[2] + f3[2] * D + r3[2] * mx * D + up[2] * my * D];
    S.fx(key, cw, ch, draw, M, L, thick, { roll: Math.atan2(dy, dx), emit: 1.5, lit: 0, ...o });
  };
  /** machine-gun fire from the muzzle M towards T: tracers, a muzzle flash, dust kicked up round T (never on an emu) */
  const fire = (M: V3, T: V3, a: number) => {
    const t = qt((f - a) / 6, 6);
    between(`tracer|${t}`, 800, 120, (p) => fxTracer(p, t), M, T, 0.16);
    if (f % 2 === 0) S.fx("flash", 128, 128, fxFlash, M, 0.42, 0.42, { roll: f * 0.7, emit: 2.2 });
    for (let k = 0; k < 3; k++) { const a0 = f - (f % 5) - k * 5; if (a0 < a) continue; S.puffs([T[0] + 2.2 * (hs(a0, 3) - 0.5), T[1] + 1.4 * (hs(a0, 4) - 0.5), ground(T[0], T[1]) + 0.2], a0, 0.55); }
  };
  /** dust thrown up behind a runner: the last few puffs where it was */
  const trail = (pos: (g: number) => V3, a0: number, every = 4, size = 0.8, n = 4) => {
    for (let k = 0; k < n; k++) { const a = f - (f % every) - k * every; if (a < a0) continue; const P = pos(a); S.puffs([P[0], P[1] + 0.05, P[2] + 0.25], a, size); }
  };
  const tk = truckAt(f);
  if (tk) Object.assign(S.props, { tk: 1, tkx: tk.x, tky: tk.y, tkz: tk.z, tkh: tk.h, tkp: tk.p, tkr: tk.r });
  S.props.eaten = f < 133 || f >= 240 ? 1 : 0;
  const MAYOR_NH: Char = { ...MAYOR, hat: undefined };

  // ================================================================ 0 hook (0-115): the major, the gun firing into the field; the emus don't care
  if (seg(0, 116)) {
    const H = HOOK, firing = f >= 30 && f < 74;
    S.fig(MAYOR, 3, G(H.mayor[0], H.mayor[1]), { expr: ex([[0, "stern"], [30, "grin"], [80, "nervous"]], "stern" as Expr), facing: 1, armR: f >= 21 ? "point" : "hip", armL: "hip" });
    gun(G(H.gun[0], H.gun[1]), firing ? 1 : 0, false, 1.1);
    S.fig(ARTI, 5, G(H.arti[0], H.arti[1]), { legs: "kneel", expr: firing ? "laugh" : "stern", facing: 1, armL: "front", armR: "front" });
    S.fig(SARG, 4, G(H.sarg[0], H.sarg[1]), { expr: ex([[0, "neutral"], [30, "grin"], [80, "shock"]], "neutral" as Expr), facing: 0, armR: f >= 30 && f < 80 ? "up" : "hang", armL: "hang" });
    if (firing) fire(G(H.gun[0] + 0.52, H.gun[1], 0.36), [50.0 + 2 * Math.sin(f * 0.4), 9.5, 1.0], 30);
    S.icon("cal", 340, 400, (p) => fxCal(p, "NOVIEMBRE", "1932"), 0.0, 0.86, 0.8, 18, 66, 3.2);
    S.icon("big|RATATA", 900, 300, (p) => fxBig(p, "¡RA-TA-TA!", 900, "#ff7a10"), 0.2, -0.2, 0.34, 34, 72, 3.2, { roll: -0.08 });
    for (const [k, h] of herd(7, 11, 50.0, 9.0, 2.4, 1.4).entries()) {
      const look = f >= 92 && k % 2 === 0;
      E(20 + k, h.x, h.y, Math.PI, look ? { mode: "stand", expr: k === 0 ? "smug" : "happy", look: -1, wheat: k === 2 } : { mode: "peck", phase: h.ph + f * 0.35, expr: "chew", wheat: k % 3 === 1 }, { scale: h.s });
    }
    if (f >= 100) S.sparkle([49.0, 8.0, 2.2], 0.7, 4, 0.2);
  }
  // ================================================================ 1 "...y perdió" (116-132): the major in the dust with the white flag, an emu wearing his hat
  if (seg(116, 133)) {
    S.fig(MAYOR_NH, 3, G(36.45, 2.0), { legs: "sit", expr: "dazed", facing: -1, armL: "up", armR: "hang", sweat: 0.8 });
    S.fx(`flag|${qt((f - 116) / 12)}`, 360, 420, (p) => fxFlag(p, qt((f - 116) / 12)), G(36.12, 1.9, 1.42), 0.62, 0.72, { emit: 0.5, lit: 0.6 });
    E(7, 35.75, 3.8, 0, { mode: "stand", expr: "smug", hat: true, look: 1 });
    S.stars([36.45, 1.9, 1.35], 116, 0.6, true);
    S.fx("feather", 120, 200, fxFeather, G(36.9, 1.5, 1.6 - 0.04 * (f - 116)), 0.12, 0.2, { roll: 0.4 * Math.sin(f * 0.3), emit: 0.4, lit: 0.6 });
  }
  // ================================================================ 2 "Bill, granjero, planta su trigo" (133-191)
  if (seg(133, 192)) {
    S.fig(BILL, 1, G(BILLF[0], BILLF[1]), { expr: ex([[133, "grin"], [165, "smile"], [180, "laugh"]], "grin" as Expr), facing: 0, armR: f < 165 ? "wave" : "hip", armL: "hip" });
    if (f >= 176) S.sparkle([BILLF[0] + 0.9, BILLF[1] - 0.3, 1.0], 0.6, 4, 0.18);
  }
  // ================================================================ 3 "Y llegan veinte mil emús..." (192-231): the herd pouring over the wheat
  if (seg(192, 232)) {
    const v = 0.3, hd = Math.atan2(-1, 0.25);
    for (const [k, h] of herd(52, 31, -46.0, 17.5, 8.0, 9.5).entries()) {
      const d = v * (f - 192) * (0.9 + 0.2 * hs(k, 9)), x = h.x + d * Math.cos(hd), y = h.y + d * Math.sin(hd);
      if (y < 5.5) continue;
      E(60 + k, x, y, hd, { mode: "run", phase: h.ph + f * 0.6, expr: k % 4 === 0 ? "happy" : k % 4 === 1 ? "angry" : "norm", open: k % 3 === 0 ? 0.6 : 0 }, { scale: h.s, sink: 0.1 });
      if (k % 3 === 0 && y < 30) trail((g) => { const dd = v * (g - 192); return G(h.x + dd * Math.cos(hd), h.y + dd * Math.sin(hd)); }, 192, 6, 1.1, 2);
    }
    S.icon("big|20000", 900, 300, (p) => fxBig(p, "20.000", 900, "#ffd23a"), 0, 0.62, 0.55, 203, 232, 3.2);
  }
  // ================================================================ 4 "...a comérselo" (232-249): pecking round Bill
  if (seg(232, 250)) {
    S.fig(BILL, 1, G(BILLF[0], BILLF[1]), { expr: "shock", facing: 0, armL: "up", armR: "up", sweat: 1 });
    const P: [number, number, number][] = [[-42.3, 1.1, 0], [-39.7, 1.2, Math.PI], [-41.8, 2.9, 0], [-40.2, 3.3, Math.PI], [-42.9, 4.0, 0]];
    P.forEach(([x, y, hd], k) => E(80 + k, x, y, hd, { mode: "peck", phase: f * 0.5 + k, expr: "chew", wheat: k % 2 === 0, bulge: f >= 240 ? 1 : 0.4 }));
    S.puffs([BILLF[0], BILLF[1] + 1.6, 0.5], 238, 2.6); S.puffs([BILLF[0] - 1.2, BILLF[1] + 2.4, 0.4], 239, 2.2); S.puffs([BILLF[0] + 1.2, BILLF[1] + 2.0, 0.4], 240, 2.2);
    S.bang([BILLF[0] + 0.25, BILLF[1] - 0.3, 2.25], 236, 0.42);
  }
  // ================================================================ 5 "Así que Bill llama al ejército" (250-297): the wall telephone on the veranda
  if (seg(250, 298)) {
    S.lights.push({ p: [-3.4, 24.6, 2.7], c: "#ffe6c0", e: 220 });
    const zf = VERANDA.zf, ring = f < 266 ? (f % 4 < 2 ? 1 : -1) : 0;
    S.fx(`phone|${ring}`, 300, 460, (p) => fxPhone(p, ring), [VERANDA.phone[0], VERANDA.phone[1], zf + 1.45], 0.36, 0.55, { mode: "wall", yaw: 0, emit: 0.4, lit: 0.6 });
    S.fig(BILL, 1, [VERANDA.bill[0], VERANDA.bill[1], zf], { expr: ex([[250, "nervous"], [266, "shock"], [279, "stern"]], "nervous" as Expr), facing: -1, armL: f >= 262 ? "mouth" : "hang", armR: f >= 262 ? "hip" : "hang", sweat: 0.8 });
    S.bang([VERANDA.bill[0] - 0.1, VERANDA.bill[1] - 0.3, zf + 2.25], 268, 0.4);
    if (f >= 278) E(9, -5.4, 27.2, 0, { mode: "stand", expr: "smug", wheat: true, look: 1 }, { z: zf });
  }
  // ================================================================ 6 "Y llega el mayor Meredith... con dos ametralladoras" (298-364)
  if (seg(298, 365) && tk) {
    if (f < 320) trail((g) => { const t = truckAt(g)!; return onTruck(t, -2.0, 0, 0); }, 298, 3, 1.8, 5);
    const SP = G(-12.8, -3.3), AP = G(-11.6, -2.0), on = f >= 318, jw = ramp(f, 318, 328);
    if (on) {
      S.fig(SARG, 4, G(lerp(-13.4, SP[0], jw), lerp(-2.0, SP[1], jw)), { legs: jw < 1 ? "walk" : "stand", phase: (f - 318) / 14, expr: f >= 338 ? "grin" : "stern", facing: 0, armL: f >= 338 ? "up" : "hang", armR: f >= 338 ? "up" : "hang" });
      S.fig(ARTI, 5, G(lerp(-12.4, AP[0], jw), lerp(-1.9, AP[1], jw)), { legs: jw < 1 ? "walk" : "stand", phase: (f - 318) / 14 + 0.3, expr: f >= 344 ? "laugh" : "stern", facing: 0, armL: f >= 344 ? "up" : "hang", armR: f >= 344 ? "up" : "hang" });
    }
    const up = (a: number, P: V3) => { const s = pop(f, a, 6); if (s > 0.02) S.fx(`gun|0|0`, 760, 420, (p) => fxGun(p, 0), [P[0], P[1] - 0.05, P[2] + 2.25], 1.2 * s, 0.66 * s, { emit: 0.3, lit: 0.65, roll: -0.08 }); };
    up(338, SP); up(344, AP);
    if (f >= 318) { const w = ramp(f, 318, 330);
      S.fig(MAYOR, 3, G(lerp(-10.5, -10.9, w), lerp(-1.9, -2.8, w)), { legs: w < 1 ? "walk" : "stand", phase: (f - 318) / 14, expr: f >= 330 ? "grin" : "stern", facing: 0, armR: f >= 324 ? "chin" : "hang", armL: "hip" });
      if (f >= 317 && f < 337) S.sparkle([-10.9, -2.9, 1.5], 0.7, 4, 0.2); }
    if (f >= 338) S.sparkle([tk.x + 0.0, tk.y - 0.2, 3.2], 1.3, 5, 0.2);
  }
  // ================================================================ 7 "Dispara..." (365-400)
  const C7: [number, number] = [31.0, 10.5];
  if (seg(365, 401)) {
    const firing = f >= 368 && f < 396;
    gun(G(24.6, 1.5), firing ? 1 : 0);
    S.fig(ARTI, 5, G(24.15, 1.8), { legs: "kneel", expr: firing ? "laugh" : "stern", facing: 1, armL: "front", armR: "front" });
    S.fig(MAYOR, 3, G(25.9, 2.6), { expr: "stern", facing: 1, armR: "point", armL: "hip" });
    if (firing) fire(G(25.22, 1.5, 0.42), [C7[0] - 3.5 + 2 * Math.sin(f * 0.5), C7[1] - 1.5, 0.8], 368);
    for (const [k, h] of herd(12, 41, C7[0], C7[1], 2.4, 1.8).entries()) {
      const sh = f >= 380;
      E(100 + k, h.x, h.y, Math.PI, sh ? { mode: "stand", expr: "shock", look: -1, flap: 0.6, sweat: k % 2 === 0 } : { mode: "peck", phase: h.ph + f * 0.4, expr: "chew" }, { scale: h.s });
    }
    if (f >= 380) S.bang([C7[0], C7[1] - 1, 3.0], 380, 0.8);
  }
  // ================================================================ 8 "...y los emús se separan en mil grupitos" (401-435)
  if (seg(401, 436)) {
    for (const [k, h] of herd(12, 41, C7[0], C7[1], 2.4, 1.8).entries()) {
      const g = k % 6, a = (g / 6) * TAU + 0.3, d = 0.28 * Math.max(0, f - 403), x = h.x + d * Math.cos(a), y = h.y + d * Math.sin(a);
      E(100 + k, x, y, a, { mode: "run", phase: h.ph + f * 0.7, expr: g % 2 ? "happy" : "shock" }, { scale: h.s });
      if (k < 6) trail((gg) => { const dd = 0.28 * Math.max(0, gg - 403); return G(h.x + dd * Math.cos(a), h.y + dd * Math.sin(a)); }, 404, 5, 0.9, 3);
    }
  }
  // ================================================================ 9 "Pone la ametralladora en un camión... pero los emús corren más" (436-517)
  if (seg(436, 518) && tk) {
    S.fig(MAYOR, 3, onTruck(tk, 0.9, 0.2, 0.92), { expr: ex([[436, "grin"], [484, "shock"], [500, "pained"]], "grin" as Expr), facing: 1, armR: f < 484 ? "point" : "up", armL: "hip", sweat: f >= 490 ? 1 : 0 });
    const gp = onTruck(tk, -0.7, -0.2, 0.92); gun(gp, f >= 448 && f < 470 ? 1 : 0, false, 1.1);
    S.fig(ARTI, 5, onTruck(tk, -1.25, 0.1, 0.92), { legs: "kneel", expr: f >= 484 ? "dazed" : "nervous", facing: 1, armL: "front", armR: "front", sweat: 1 });
    trail((g) => { const t = truckAt(g)!; return onTruck(t, -2.0, 0, 0); }, 436, 3, 1.6, 4);
    const R3: [number, number, number][] = [[-3.5, -3.3, 0], [-1.0, -4.6, 0.25], [1.8, -2.8, 0.5]];
    R3.forEach(([ox, oy, ph], k) => {
      const xe = (g: number) => 58 + 0.5 * (g - 436) + 1.2 + ox + 0.014 * Math.max(0, g - 478) ** 2, ye = (g: number) => trkY(xe(g)) + oy;
      const x = xe(f), y = ye(f);
      E(130 + k, x, y, 0, { mode: "run", phase: ph * TAU + f * 0.75, expr: f >= 486 ? (k === 1 ? "smug" : "happy") : "norm", look: f >= 486 && k === 1 ? -1 : 0 }, { scale: 1.0 });
      trail((g) => G(xe(g), ye(g)), 436, 4, 0.9, 3);
      if (f >= 482) S.fx(`streak|${f % 6}`, 700, 240, (p) => fxStreak(p, (f % 6) / 6), [x - 1.2, y + 0.05, ground(x, y) + 1.1], 1.3, 0.45, { mode: "wall", yaw: 0, emit: 1 });
    });
  }
  // ================================================================ 10 "Les espera en la charca, mil emús a tiro..." (518-583): behind the haystack
  const DAMC: [number, number] = [95, 32];
  const damEmus = (run: number, n = 22) => {
    for (let k = 0; k < n; k++) {
      const a = -2.9 + 2.6 * hs(k, 61), r = 10.6 + 1.6 * hs(k, 62); let x = DAMC[0] + r * Math.cos(a), y = DAMC[1] + r * Math.sin(a);
      if (run > 0) { const d = 0.35 * run * (0.8 + 0.4 * hs(k, 63)); x += d * Math.cos(a + 0.4); y += d * Math.sin(a + 0.4) + d * 0.5; }
      const hd = run > 0 ? a + 0.4 : a + Math.PI;
      E(150 + k, x, y, hd, run > 0 ? { mode: "run", phase: TAU * hs(k, 64) + f * 0.7, expr: "shock" } : k % 3 === 0 ? { mode: "stand", expr: "happy", look: hs(k, 65) > 0.5 ? 1 : -1 } : { mode: "peck", phase: TAU * hs(k, 66) + f * 0.3, expr: "chew" }, { scale: 0.95 + 0.1 * hs(k, 67) });
    }
  };
  if (seg(518, 584)) {
    damEmus(0, 40);
    S.fig(SARG, 4, G(DAMH.sarg[0], DAMH.sarg[1]), { back: true, facing: 0, armL: "hang", armR: "hang" });
    S.fig(MAYOR, 3, G(87.7, 15.6), { expr: ex([[518, "whistle"], [543, "grin"], [573, "laugh"]], "whistle" as Expr), facing: 1, armL: "pray", armR: "pray" });
    gun(G(DAMH.gun[0], DAMH.gun[1]), 0, false, 1.1);
    S.fig(ARTI, 5, G(90.0, 16.95), { legs: "kneel", expr: f >= 573 ? "grin" : "stern", facing: 1, armL: "front", armR: "front" });
    S.icon("big|1000", 900, 300, (p) => fxBig(p, "1.000", 900, "#3fe0ff"), 0.15, 0.6, 0.5, 556, 584, 3.2);
    if (f >= 573) S.sparkle([DAMH.gun[0] + 0.5, DAMH.gun[1], 0.6], 0.5, 3, 0.16);
  }
  // ================================================================ 11 "...y la ametralladora se atasca" (584-624): close on the gun
  if (seg(584, 625)) {
    const st = f < 600 ? 1 : f < 613 ? 0 : 2;
    damEmus(f >= 616 ? f - 616 : 0);
    gun(G(DAMH.gun[0], DAMH.gun[1]), st, false, 1.1);
    S.fig(ARTI, 5, G(90.0, 16.95), { legs: "kneel", expr: ex([[584, "laugh"], [600, "nervous"], [613, "shock"]], "laugh" as Expr), facing: 1, armL: "front", armR: "front", sweat: f >= 606 ? 1 : 0 });
    if (st === 1) fire(G(DAMH.gun[0] + 0.52, DAMH.gun[1], 0.36), [94, 21, 0.6], 584);
    if (f >= 613) { S.bang([DAMH.gun[0] - 0.15, DAMH.gun[1] - 0.2, 1.3], 613, 0.5); S.puffs([DAMH.gun[0] + 0.1, DAMH.gun[1] - 0.1, 0.75], 614, 0.45); S.puffs([DAMH.gun[0] - 0.1, DAMH.gun[1] - 0.1, 0.85], 619, 0.4); S.stars([DAMH.gun[0] - 0.2, DAMH.gun[1] - 0.1, 0.95], 613, 0.5, true); }
  }
  // ================================================================ 12 "Espera... ¿cómo pierde un ejército contra unos pájaros?" (625-706)
  if (seg(625, 707)) {
    const hatOff = f >= 694;
    S.fig(hatOff ? MAYOR_NH : MAYOR, 3, G(MAJ_Q[0], MAJ_Q[1]), { expr: ex([[625, "shock"], [646, "nervous"], [694, "pained"]], "shock" as Expr), facing: 0, armR: "chin", armL: f >= 694 ? "up" : "hip", sweat: 0.6 });
    S.q([MAJ_Q[0] + 0.45, MAJ_Q[1] - 0.2, 2.35], 653, 0.45);
    // emus strolling past behind him, one copying him
    for (let k = 0; k < 4; k++) { const dir = k % 2 ? -1 : 1, x = MAJ_Q[0] - dir * 3.6 + dir * 0.05 * ((f - 625 + 40 * k) % 140), y = MAJ_Q[1] + 1.6 + 1.1 * k;
      E(170 + k, x, y, dir > 0 ? 0 : Math.PI, { mode: "walk", phase: f * 0.32 + k, expr: k === 0 ? "smug" : "happy" }); }
    E(175, MAJ_Q[0] - 0.95, MAJ_Q[1] + 0.5, 0, { mode: "stand", expr: "smug", look: 1, hat: hatOff });
    if (f >= 694) S.puffs([MAJ_Q[0] - 0.2, MAJ_Q[1] - 0.1, 1.9], 694, 0.5);
  }
  // ================================================================ 13 "Verás: cada grupo tenía un emú vigía" (707-767)
  const vigGroup = (run: number) => { for (const [k, h] of herd(6, 71, VIG[0] + 0.4, VIG[1] + 3.2, 2.6, 1.0).entries()) {
    const d = 0.4 * Math.max(0, run), x = h.x + d * 0.3, y = h.y + d;
    E(190 + k, x, y, run > 0 ? Math.PI / 2 + 0.3 : k % 2 ? 0 : Math.PI, run > 0 ? { mode: "run", phase: h.ph + f * 0.7, expr: "shock" } : f >= 812 ? { mode: "stand", expr: "shock", look: -1 } : { mode: "peck", phase: h.ph + f * 0.35, expr: "chew", wheat: k % 2 === 0 }, { scale: h.s }); } };
  if (seg(707, 768)) {
    E(200, VIG[0], VIG[1], 0, { mode: "stand", plume: true, expr: ex([[707, "smug"], [730, "angry"], [751, "smug"]], "smug" as EmuPose["expr"]), look: Math.sin((f - 707) / 9) > 0 ? 1 : -1 }, { scale: 1.2 });
    vigGroup(0);
    if (f >= 751) S.sparkle([VIG[0], VIG[1] - 0.3, 2.0], 0.8, 5, 0.2);
  }
  // ================================================================ 14 "Veía un soldado... y avisaba a todos" (768-829)
  if (seg(768, 830)) {
    const sx = lerp(66.2, 65.4, ramp(f, 768, 800)), sy = lerp(-17.0, -16.2, ramp(f, 768, 800));
    S.fig(SARG, 4, G(sx, sy), { legs: "walk", phase: (f - 768) / 40, expr: f >= 806 ? "shock" : "nervous", facing: -1, armL: "front", armR: "front", sweat: 1 });
    const al = f >= 790 && f < 822;
    E(200, VIG[0], VIG[1], f >= 822 ? Math.PI / 2 : 0, al ? { mode: "alarm", plume: true, phase: f * 0.5, expr: "angry" } : f >= 822 ? { mode: "run", plume: true, phase: f * 0.7, expr: "happy" } : { mode: "stand", plume: true, expr: f >= 783 ? "shock" : "smug", look: 1 },
      { scale: 1.15, ...(f >= 822 ? {} : {}) });
    vigGroup(f >= 815 ? f - 815 : 0);
    if (f >= 790) S.bang([VIG[0] + 0.3, VIG[1] - 0.4, 2.9], 790, 0.7, 822);
  }
  // ================================================================ 15 "Al final, el ejército se retira" (831-893): the truck leaving, the emus waving at the fence
  if (seg(831, 894) && tk) {
    S.fig(MAYOR, 3, onTruck(tk, -1.35, 0, 0.92), { legs: "sit", expr: "pained", facing: 1, armL: "hang", armR: "hang", sweat: 0.6 });
    S.fig(ARTI, 5, onTruck(tk, -0.2, 0.3, 0.92), { legs: "sit", expr: "dazed", facing: 1, armL: "hang", armR: "hang" });
    gun(onTruck(tk, 0.8, 0.2, 0.92), 2, true, 1.0);
    trail((g) => { const t = truckAt(g)!; return onTruck(t, -2.0, 0, 0); }, 831, 4, 1.4, 3);
    for (let k = 0; k < 14; k++) { const x = 8 + 3.0 * k + 0.6 * hs(k, 81), y = trkY(x) + 6.2 + 0.8 * hs(k, 82);
      E(210 + k, x, y, Math.PI * 1.5, { mode: k % 3 === 0 ? "hop" : "stand", expr: "happy", flap: 0.5 + 0.5 * Math.sin(f * 0.4 + k), look: 0 }); }
  }
  // ================================================================ 16 "Y el mayor dice: con un ejército de emús, ganaría cualquier guerra" (894-985)
  if (seg(894, 986) && tk) {
    const sal = f >= 961;
    S.fig(MAYOR, 3, onTruck(tk, -1.35, 0, 0.92), { legs: "sit", expr: ex([[894, "relief"], [914, "smile"], [950, "grin"]], "relief" as Expr), facing: 0, armL: "hang", armR: sal ? [-14, -62, 30] : "chin" });
    S.fig(ARTI, 5, onTruck(tk, -0.6, -0.5, 0.92), { legs: "sit", expr: "relief", facing: 0, blink: 1, armL: "hang", armR: "hang" });
    const s = pop(f, 912, 9); const P = onTruck(tk, -1.6, -0.2, 3.25);
    if (s > 0.02) S.fx(`dream|${qt((f - 912) / 30, 10)}`, 900, 700, (p) => fxDream(p, qt((f - 912) / 30, 10)), P, 2.0 * s, 1.56 * s, { emit: 1, roll: 0.03 * Math.sin(f / 6) });
    if (f >= 950) S.sparkle([P[0], P[1] - 0.3, P[2]], 1.0, 5, 0.22);
  }
  // ================================================================ 17 "Y hoy... el emú sigue en el escudo de Australia" (986-1092)
  if (seg(986, 2000)) {
    E(220, END.vig[0], END.vig[1], 0, { mode: "stand", plume: true, medal: true, expr: "smug", look: Math.sin((f - 986) / 20) > 0.3 ? 1 : 0 }, { scale: 1.15 });
    S.fig(BILL, 1, G(-6.95, 0.1), { expr: "pained", facing: 1, armL: "hang", armR: "hang", sweat: 0.8 });
    E(221, -4.6, 2.6, Math.PI, { mode: "peck", phase: f * 0.4, expr: "chew", wheat: true, bulge: 1 });
    const s = pop(f, 1026, 9);
    if (s > 0.02) S.fx("shield", 600, 760, fxShield, [END.vig[0], END.vig[1] + 4.0, 4.6], 2.3 * s, 2.91 * s, { emit: 1 });
    if (f >= 1026) { S.confetti([END.vig[0], END.vig[1] + 1.0, 1.4], 1026, 22, 3.6, 4.0); S.sparkle([END.vig[0], END.vig[1] + 3.6, 4.6], 1.4, 5, 0.24); }
  }
  return { cam, cards: fitCards(cam, S.cards), crowd: 0, props: S.props, lights: S.lights };
};
void smooth; void clamp01; void figure; void fxImpact; void TRUCK_STOP; void shotAt;
