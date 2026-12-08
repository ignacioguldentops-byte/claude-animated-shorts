// Staging of "Laponia": at frame f, the doodle cards (Fritz, Aki and the guerrillas, the grey soldiers, the gags) and the per-frame
// set controls (the front string of sausages, the searchlight). Pure function of f.
import { Pen, figure, Char, Pose, Expr } from "./toon";
import { fxQ, fxFlash, fxConfetti } from "./props";
import { fxBang } from "./fx2";
import { fxImpact } from "./fx3";
import { fxPuff, fxStars } from "./toon";
import { jumper, JC, SU, fxWind, fxSkisUp, POSE } from "./fxs";
import { fxSign, fxCal, fxSplat, fxStreak, fxBeam, fxSnail, fxSnow, fxFire } from "./fxl";
import { AKI, G1, G2, G3, SOLD, FRITZ, OFICIAL, COCINERO } from "./cast";
import { V3, lerp, ramp, smooth, clamp01, camAt, Cam, Ski, ZV, ground, laneY, fritzHook, FR_HIT, akiRun, akiCamp, akiForest, nightRun, fritz2, FR2_HIT, TRUCK_X,
  SINK, marchX, finnEnd, HIDE, CAMP, GATE, SPOT_TOWER, SAUS, shotAt, TENT, GATE_N } from "./story";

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
  skier(ch: Char, seed: number, s: Ski, hold?: string, yaw = 0) {
    const blink = lidAt(this.f, seed), pose = s.pose, n = this.night;
    this.cards.push({ key: `J|${ckey(ch)}|${fkey(pose)}|${blink}|${hold ?? ""}`, draw: (p) => jumper(p, ch, pose, seed, blink, hold), cw: JC, ch: JC, kind: "fx",
      x: s.p[0], y: s.p[1], z: s.p[2], w: JC * SU, h: JC * SU, mode: "wall", yaw, emit: n ? 0.32 : 0.55, lit: n ? 0.75 : 0.62, shadow: true });
  }
  fx(key: string, cw: number, ch: number, draw: (p: Pen) => void, pos: V3, w: number, h: number, o: Partial<Card> = {}) {
    this.cards.push({ key, draw, cw, ch, kind: "fx", x: pos[0], y: pos[1], z: pos[2], w, h, mode: "bill", emit: 1, shadow: false, ...o });
  }
  q(pos: V3, a: number, size = 0.32, b = 1e9) { const s = pop(this.f, a) * (1 - ramp(this.f, b - 4, b)); if (s > 0.02) this.fx("q", 200, 260, fxQ, pos, size * 0.77 * s, size * s, { roll: -0.12 }); }
  bang(pos: V3, a: number, size = 0.4, b = 1e9) { const s = pop(this.f, a) * (1 - ramp(this.f, b - 4, b)); if (s > 0.02) this.fx("bang", 120, 260, fxBang, pos, size * 0.46 * s, size * s, { roll: 0.1 }); }
  sparkle(c: V3, r: number, n = 4, size = 0.16) { const f = this.f;
    for (let k = 0; k < n; k++) if ((f + k * 3) % 10 < 6) this.fx("flash", 128, 128, fxFlash, [c[0] + r * Math.cos(k * 1.7 + f * 0.1), c[1] - 0.05, c[2] + r * Math.sin(k * 2.3 + f * 0.13)], size, size, { roll: f * 0.1 + k, emit: 2 }); }
  stars(c: V3, a: number, size = 0.8, loop = false) { let t = (this.f - a) / 24; if (loop && t >= 0) t = t % 1; if (t >= 0 && t < 1) this.fx(`stars|${Math.round(t * 24)}`, 420, 220, (p) => fxStars(p, t), c, size, size * 0.52); }
  puffs(c: V3, a: number, size = 0.7) { const t = (this.f - a) / 18; if (t >= 0 && t < 1) this.fx(`snow|${Math.round(t * 18)}`, 300, 260, (p) => fxSnow(p, t), c, size, size * 0.87, { emit: this.night ? 0.45 : 0.9, lit: this.night ? 0.6 : 0.2 }); }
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
const SKIP = /^(G\||J\||snow|fire|conf|flash|puff|impact|stars|wind|streak|beam|splat|snail|saus)/;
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


export const stage = (_id: number, f: number): Frame => {
  const nrm = (v: V3): V3 => { const l = Math.hypot(v[0], v[1], v[2]) || 1; return [v[0] / l, v[1] / l, v[2] / l]; };
  const S = new Stager(); S.f = f; const cam = camAt(f); S.cam = cam; S.night = shotAt(f).set === "laponia_n";
  const ex = (pairs: [number, Expr][], d: Expr): Expr => { let e = d; for (const [a, x] of pairs) if (f >= a) e = x; return e; };
  const seg = (a: number, b: number) => f >= a && f < b;
  const G = (x: number, y: number): V3 => [x, y, ground(x, y)];
  /** snow sprayed up behind a skier: the last few puffs, each where the skis were when it was thrown */
  const spray = (path: (g: number) => Ski, a0: number, every = 4, size = 1.1, n = 4) => {
    for (let k = 0; k < n; k++) { const a = f - (f % every) - k * every; if (a < a0) continue; const s = path(a);
      S.puffs([s.p[0] - 0.7, s.p[1] - 0.1, s.p[2] + 0.15], a, size); }
  };
  /** someone wading in deep snow: the card's soles sink below the surface (the snow hides the legs) */
  const wade = (ch: Char, seed: number, x: number, y: number, sink: number, pose: Pose, scale = 1) => S.fig(ch, seed, [x, y, ground(x, y) - sink], pose, { scale });
  const breath = (c: V3, a0: number, every = 26) => { const a = f - ((f - a0) % every); if (a >= a0) S.puffs([c[0] + 0.15, c[1] - 0.1, c[2]], a, 0.28); };
  const streak = (s: Ski, len = 1.6) => S.fx(`streak|${f % 6}`, 700, 240, (p) => fxStreak(p, (f % 6) / 6), [s.p[0] - 1.1, s.p[1] + 0.02, s.p[2] + 0.75], len, len * 240 / 700, { mode: "wall", yaw: 0, emit: S.night ? 0.8 : 1 });
  const beam = (T: V3, Gt: V3) => {   // laid out in screen space: from the lamp to the lit spot, at the mean depth
    const fw = nrm([cam.look[0] - cam.pos[0], cam.look[1] - cam.pos[1], cam.look[2] - cam.pos[2]]), rt = nrm([fw[1], -fw[0], 0]);
    const up: V3 = [rt[1] * fw[2] - rt[2] * fw[1], rt[2] * fw[0] - rt[0] * fw[2], rt[0] * fw[1] - rt[1] * fw[0]];
    const pr = (P: V3) => { const d: V3 = [P[0] - cam.pos[0], P[1] - cam.pos[1], P[2] - cam.pos[2]], z = d[0] * fw[0] + d[1] * fw[1] + d[2] * fw[2];
      return [(d[0] * rt[0] + d[1] * rt[1] + d[2] * rt[2]) / z, (d[0] * up[0] + d[1] * up[1] + d[2] * up[2]) / z, z]; };
    const a = pr(T), b = pr(Gt), D = (a[2] + b[2]) / 2, mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2, dx = a[0] - b[0], dy = a[1] - b[1], L = D * Math.hypot(dx, dy);
    const M: V3 = [cam.pos[0] + fw[0] * D + rt[0] * mx * D + up[0] * my * D, cam.pos[1] + fw[1] * D + rt[1] * mx * D + up[1] * my * D, cam.pos[2] + fw[2] * D + rt[2] * mx * D + up[2] * my * D];
    S.fx("beam", 400, 1000, fxBeam, M, 0.42 * L, L, { roll: Math.atan2(-dx, dy), emit: 1.2, lit: 0 });
  };
  let saus = 1, spot = 0, spx = 0, spy = 0;

  // ================================================================ 0 hook (0-56): Fritz on skis for the first time, out of control; plants head first
  if (seg(0, 57)) {
    const s = fritzHook(f); S.skier(FRITZ, 11, s);
    if (f < 40) spray(fritzHook, 0, 4, 1.0);
    if (f >= 30 && f < 48) S.bang([s.p[0] + 0.2, s.p[1] - 0.3, s.p[2] + 2.3], 30, 0.5, 48);
    if (f >= FR_HIT) { S.puffs([s.p[0], s.p[1] - 0.4, ground(s.p[0], s.p[1]) + 0.4], FR_HIT, 2.6); S.puffs([s.p[0] - 0.8, s.p[1] - 0.6, ground(s.p[0], s.p[1]) + 0.2], FR_HIT + 3, 1.8);
      S.impact([s.p[0], s.p[1] - 0.5, ground(s.p[0], s.p[1]) + 0.3], FR_HIT, 1.2, "#ffffff"); }
  }
  // ================================================================ 1 "un ejército entero... en Laponia" (57-118): the camera rises; soldiers stuck to the waist
  if (seg(57, 119)) {
    const s = fritzHook(f); S.skier(FRITZ, 11, s); S.stars([s.p[0] + 0.3, s.p[1] - 0.2, s.p[2] + 0.4], 57, 0.9, true);
    const W: [number, number, number][] = [[209.2, -3.4, 0], [210.9, 0.4, 1], [212.6, 3.0, 2], [214.2, -1.6, 3], [215.8, 1.6, 4]];
    for (const [x, dy, k] of W) { const y = laneY(x) + dy;
      wade(SOLD[k], 20 + k, x + 0.02 * Math.sin(f * 0.9 + k), y, 0.72, { expr: k % 2 ? "nervous" : "shock", armL: k % 2 ? "up" : "wave", armR: k % 3 ? "up" : "wave", sweat: 1, facing: (k % 3) - 1 as -1 | 0 | 1 });
      breath([x, y, ground(x, y) + 0.8], 60 + k * 5); }
    S.icon("sign", 760, 380, fxSign, 0, 0.62, 0.5, 100, 119);
  }
  // ================================================================ 2 "Laponia, 1944" (119-182): over the camp, the mountain behind
  if (seg(119, 183)) {
    S.fig(OFICIAL, 31, CAMP.off, { expr: "stern", armL: "hip", armR: "hip" }); S.fig(SOLD[1], 21, CAMP.s1, { expr: "stern" }); S.fig(SOLD[2], 22, CAMP.s2, { expr: "neutral", armR: "mouth" });
    S.fig(COCINERO, 41, CAMP.cook, { expr: "smile", armR: "front", holdR: "sausage" });
    for (let k = 0; k < 3; k++) { const y = -36 + 0.05 * (f - 119) + 1.5 * k; S.fig(SOLD[3 + k], 23 + k, [268.6, y, ZV], { legs: "walk", phase: (f - 119) / 22 + k * 0.33, facing: 1, expr: "stern" }); }
    S.icon("cal", 340, 400, (p) => fxCal(p, "1944"), 0, 0.55, 0.62, 137, 182);
  }
  // ================================================================ 3 "Abajo, los nazis con sus camiones" (183-241)
  if (seg(183, 242)) {
    const sh = 0.012 * Math.sin(f * 2.1);
    S.fig(OFICIAL, 31, CAMP.off, { expr: ex([[183, "neutral"], [203, "stern"]], "neutral"), armL: "hip", armR: f >= 222 ? "point" : "hip", facing: f >= 222 ? 1 : 0 });
    S.fig(SOLD[1], 21, [CAMP.s1[0] + sh, CAMP.s1[1], CAMP.s1[2]], { expr: "nervous", armL: "front", armR: "front" }); breath([CAMP.s1[0], CAMP.s1[1], ZV + 1.55], 183, 22);
    S.fig(SOLD[2], 22, CAMP.s2, { expr: ex([[183, "neutral"], [205, "stern"]], "neutral"), armR: "mouth", armL: "hang", facing: 1 }); breath([CAMP.s2[0], CAMP.s2[1], ZV + 1.55], 195, 24);
    if (f >= 225) S.sparkle([266.2, -17.5, ZV + 2.2], 1.4, 4, 0.3);
  }
  // ================================================================ 4 "Arriba, Aki y los guerrilleros finlandeses" (242-307): the hideout
  if (seg(242, 308)) {
    S.fig(AKI, 1, HIDE.aki, { expr: ex([[242, "smile"], [259, "grin"]], "smile"), armR: f >= 259 ? "wave" : "hip", armL: "hip" });
    S.fig(G1, 2, HIDE.g1, { expr: ex([[242, "laugh"], [275, "grin"]], "laugh"), legs: "sit", holdR: "cup", armR: "front", facing: -1 });
    S.fig(G2, 3, HIDE.g2, { expr: "grin", armL: f >= 273 ? "up" : "hip", armR: f >= 273 ? "up" : "hang", facing: -1 });
    S.fig(G3, 4, HIDE.g3, { expr: ex([[242, "smile"], [270, "laugh"]], "smile"), armR: "wave", armL: "hang" });
    { const t = (f % 12) / 12; S.fx(`fire|${f % 12}`, 400, 520, (p) => fxFire(p, t), [HIDE.fire[0], HIDE.fire[1] - 0.45, 0.62], 0.95, 1.24, { emit: 1.25 }); }
    if (f >= 259 && f < 290) S.sparkle([HIDE.aki[0], HIDE.aki[1] - 0.3, 1.7], 0.5, 4, 0.18);
    if (f >= 290) S.sparkle([-9.6, 2.4, 1.6], 2.2, 6, 0.26);
  }
  // ================================================================ 5 "si vas a pie por la nieve, te hundes hasta las rodillas" (308-379)
  if (seg(308, 380)) {
    const x = 231 + 0.05 * (f - 308) + 0.25, sink = 0.8 * ramp(f, 316, 366);
    if (sink > 0.04) S.fx("snow|ring", 300, 260, (p) => fxSnow(p, 0.3), [x - 0.02, -22.3, ZV + 0.02], 0.95, 0.95 * 260 / 300, { emit: 0.9, lit: 0.2 });
    wade(SOLD[3], 23, x, -22, sink, { legs: "walk", phase: (f - 308) / 30, facing: 1, expr: ex([[308, "stern"], [334, "nervous"], [366, "shock"]], "stern"), sweat: ramp(f, 340, 366), armL: "front", armR: f >= 366 ? "up" : "front" });
    for (let k = 0; k < 3; k++) { const a = f - ((f - 308) % 15) - 15 * k; if (a >= 308) S.puffs([231.25 + 0.05 * (a - 308) + 0.1, -22.3, ZV + 0.12], a, 0.5); }
    S.bang([x + 0.35, -22.3, ZV + 1.9 - sink], 368, 0.45);
  }
  // ================================================================ 6 "pero si vas en esquís, bajas la montaña volando" (380-450)
  if (seg(380, 451)) {
    const s = akiRun(f); S.skier(AKI, 1, s); spray(akiRun, 380, 3, 1.3, 5); streak(s, 1.9);
    if (f >= 430) S.sparkle([s.p[0], s.p[1] - 0.3, s.p[2] + 1.0], 0.9, 4, 0.22);
  }
  // ================================================================ 7 "Aki baja, les roba las salchichas..." (451-516): the sausage tent
  if (seg(451, 517)) {
    const s = akiCamp(f); if (f >= SAUS.grab) s.pose.chain = f * 0.5; S.skier(AKI, 1, s); spray(akiCamp, 451, 5, 0.8, 3);
    saus = f < SAUS.grab ? 1 : 0;
    if (f >= SAUS.grab) S.puffs([SAUS.x - 0.5, SAUS.y - 1.3, ZV + 2.0], SAUS.grab, 1.0);
    S.fig(COCINERO, 41, CAMP.cook, { expr: ex([[451, "whistle"], [488, "shock"]], "whistle"), armR: f < 488 ? "front" : "up", armL: f < 488 ? "hang" : "up", holdR: f < 488 ? "sausage" : undefined });
    S.fig(SOLD[4], 24, [250.0, -6.3, ZV], { expr: ex([[451, "lick"], [486, "shock"]], "lick"), holdR: f < 486 ? "sausage1" : undefined, armR: f < 486 ? "mouth" : "up", armL: f < 486 ? "hang" : "up" });
    S.bang([CAMP.cook[0] + 0.3, CAMP.cook[1] - 0.3, ZV + 2.35], 490, 0.42); S.q([250.3, -6.6, ZV + 2.2], 494, 0.36);
  }
  // ================================================================ 8 "...y desaparece en el bosque" (517-553)
  if (seg(517, 554)) {
    const s = akiForest(f); s.pose.chain = f * 0.5; S.skier(AKI, 1, s); spray(akiForest, 517, 5, 0.8, 3);
    S.puffs([301.8, -31.0, ZV + 2.8], 543, 1.6); S.puffs([302.6, -31.2, ZV + 1.0], 546, 1.3);
    if (f >= 540) S.sparkle([302.5, -31.6, ZV + 1.4], 1.0, 4, 0.2);
  }
  // ================================================================ 9 "Los nazis ponen guardias..." (554-609)
  if (seg(554, 610)) {
    const gs: [V3, number, number][] = [[GATE.g1, 567, 0], [GATE.g3, 572, 1], [GATE.g2, 577, 2]];
    for (const [P, a, k] of gs) if (f >= a) { const sc = 0.3 + 0.7 * smooth((f - a) / 6); S.fig(SOLD[k], 20 + k, P, { expr: "stern", armL: "hip", armR: k === 1 ? "front" : "hip" }, { scale: sc }); S.puffs([P[0] - 0.2, P[1] - 0.2, ZV + 0.3], a, 0.9); }
    if (f >= 582) S.fig(OFICIAL, 31, GATE.off, { expr: "stern", armR: "point", armL: "hip", facing: -1 });
  }
  // ================================================================ 10 "...y los finlandeses bajan de noche, vestidos de blanco" (610-667)
  if (seg(610, 668)) {
    const cast = [AKI, G1, G2, G3], dys = [0, -1.3, 1.1, -0.4];
    for (let k = 0; k < 4; k++) { const path = (g: number) => nightRun(g, k, 192, 0.78, dys[k]); const s = path(f); S.skier(cast[k], 1 + k, s); spray(path, 610, 4, 1.0, 3); }
  }
  // ================================================================ 11 "Ponen focos... y bajan tan rápido que ni los ven" (668-737)
  if (seg(668, 738)) {
    const t = (f - 678) / 14; spot = f >= 678 ? 1 : 0;
    const tgt: V3 = [239.4 + 3.2 * Math.sin(t * 0.8), -3.2 + 2.6 * Math.cos(t * 0.55), ZV];
    if (spot) { spx = tgt[0]; spy = tgt[1]; beam([SPOT_TOWER[0] - 0.1, SPOT_TOWER[1] - 0.9, SPOT_TOWER[2] + 0.1], tgt); }
    if (f >= 678 && f < 682) S.lights.push({ p: [SPOT_TOWER[0], SPOT_TOWER[1] - 2, SPOT_TOWER[2]], c: "#fff6d0", e: 4000 });
    const lk = (P: V3) => (tgt[0] > P[0] ? 1 : -1) as 1 | -1; void lk;
    S.fig(SOLD[0], 20, GATE_N.g1, { expr: f >= 716 ? "nervous" : "stern", facing: f >= 712 && f < 722 ? 1 : lk(GATE_N.g1), armL: "hip", armR: "front" });
    S.fig(SOLD[2], 22, GATE_N.g2, { expr: f >= 716 ? "nervous" : "stern", facing: f >= 712 && f < 722 ? -1 : lk(GATE_N.g2), armL: "hip", armR: "hip" });
    const cast = [AKI, G1, G2, G3];
    for (let k = 0; k < 4; k++) { const x = 222 + 1.7 * (f - 692) - 5.5 * k; if (x < 224 || x > 262) continue;
      const sk: Ski = { p: [x, -2.1, ground(x, -2.1) + 0.03], pose: { ...POSE.schuss, expr: "grin", R: 14 } }; S.skier(cast[k], 1 + k, sk); streak(sk, 2.4); }
    if (f >= 700 && f < 724) { S.puffs([GATE_N.g1[0] + 0.4, -4.2, ZV + 0.6], 700, 1.6); S.puffs([GATE_N.g2[0] + 0.4, 0.2, ZV + 0.6], 708, 1.6); }
    S.q([GATE_N.g1[0], GATE_N.g1[1] - 0.3, ZV + 2.3], 722, 0.36); S.q([GATE_N.g2[0], GATE_N.g2[1] - 0.3, ZV + 2.3], 726, 0.36);
  }
  // ================================================================ 12 "Espera... ¿y por qué los nazis no se ponen esquís?" (738-807)
  if (seg(738, 808)) {
    S.fig(OFICIAL, 31, TENT.off, { expr: ex([[738, "shock"], [752, "nervous"], [782, "whistle"]], "shock"), armR: "chin", armL: "hip", facing: -1 });
    S.fig(SOLD[1], 21, TENT.s1, { expr: ex([[738, "neutral"], [790, "nervous"]], "neutral"), facing: -1, armR: f >= 790 ? "point" : "hang" });
    S.fx("skis", 260, 1300, (p) => fxSkisUp(p, 1, "#ff7a14", "#ffffff"), [TENT.skis[0], TENT.skis[1], ZV + 0.98], 0.4, 2.0, { emit: 0.55, lit: 0.62, shadow: true });
    S.q([TENT.off[0] + 0.05, TENT.off[1] - 0.3, ZV + 2.5], 764, 0.42);
    if (f >= 797) S.sparkle([TENT.skis[0], TENT.skis[1] - 0.3, ZV + 1.4], 0.6, 4, 0.2);
  }
  // ================================================================ 13 "Verás: bajar es fácil" (808-851)
  if (seg(808, 852)) {
    const s = fritz2(f); S.skier(FRITZ, 11, s); spray((g) => fritz2(g), 808, 3, 1.2, 5); streak(s, 1.8);
    if (f >= 826 && f < 846) S.sparkle([s.p[0], s.p[1] - 0.3, s.p[2] + 1.1], 0.8, 4, 0.2);
  }
  // ================================================================ 14 "Lo difícil es frenar" (852-884): into his own truck
  if (seg(852, 885)) {
    const s = fritz2(f);
    if (!s.hit) { if (f >= 855) { S.skier(FRITZ, 11, s); streak(s, 2.0); spray((g) => fritz2(g), 855, 3, 1.1, 4); } }
    else { const sl = 0.35 * ramp(f, 877, 884);
      S.fx("splat", 760, 980, (p) => fxSplat(p, FRITZ, 11), [TRUCK_X - 0.03, -2.0, ZV + 1.65 - sl], 1.35, 1.74, { mode: "wall", yaw: Math.PI / 2, emit: 0.55, lit: 0.62 });
      S.impact([TRUCK_X - 0.3, -3.4, ZV + 2.3], FR2_HIT, 1.0); S.stars([TRUCK_X - 0.3, -2.1, ZV + 2.75 - sl], FR2_HIT + 2, 1.0, true); S.puffs([TRUCK_X - 0.6, -3.0, ZV + 0.35], FR2_HIT, 1.0); }
    S.fig(SOLD[2], 22, [261.2, 0.6, ZV], { expr: f >= FR2_HIT ? "shock" : "neutral", facing: 1, armL: f >= FR2_HIT ? "up" : "hang", armR: f >= FR2_HIT ? "up" : "mouth" });
    S.bang([261.4, 0.3, ZV + 2.2], FR2_HIT + 2, 0.4);
  }
  // ================================================================ 15 the end (885-): the soldiers walk out sunk to the knees; the Finns ski past downhill
  if (seg(885, 1e9)) {
    const who = [OFICIAL, SOLD[0], FRITZ, SOLD[2], SOLD[3]];
    const finns = [AKI, G1, G2, G3].map((c, k) => finnEnd(f, k));
    for (let k = 0; k < 5; k++) {
      const x = marchX(f, k), y = laneY(x) + 0.3 - 0.25 * (k % 2), hitBy = finns.filter((s) => s.p[0] > x + 0.5).length, dazed = hitBy > 0 && f > 962;
      wade(who[k], 30 + k, x, y, SINK, { legs: "walk", phase: (f - 885) / 44 + k * 0.31, facing: 1, expr: dazed ? (hitBy >= 3 ? "dazed" : "shock") : f >= 946 ? "pained" : "stern", sweat: f >= 930 ? 0.8 : 0.2, armL: "hang", armR: "hang" });
      if (f >= 962) for (let j = 0; j < 4; j++) { let tp = -1; for (let g = 962; g <= f; g++) if (finnEnd(g, j).p[0] >= x) { tp = g; break; } if (tp >= 0 && f < tp + 18) S.puffs([x + 0.2, y - 0.3, ground(x, y) + 0.7], tp, 1.3); }
    }
    if (f >= 930 && f < 1010) { const xs = marchX(f, 4) + 0.06 * (f - 930); S.fx(`snail|${f % 10}`, 320, 220, (p) => fxSnail(p, (f % 10) / 10), [xs, laneY(xs) - 0.5, ground(xs, laneY(xs) - 0.5) + 0.12], 0.34, 0.23, { emit: 0.8 }); }
    if (f >= 962) for (let k = 0; k < 4; k++) { const s = finns[k]; if (s.p[0] < 160) continue; S.skier([AKI, G1, G2, G3][k], 1 + k, s, k === 0 ? (f < 1000 ? "sausage" : "sausage1") : undefined); spray((g) => finnEnd(g, k), 962, 4, 1.1, 3); }
    if (f >= 1012) S.sparkle([finns[0].p[0], finns[0].p[1] - 0.3, finns[0].p[2] + 1.2], 0.8, 4, 0.22);
  }
  if (saus === 0) S.props.saus = 0;
  if (spot) { S.props.spot = 1; S.props.spx = spx; S.props.spy = spy; S.props.spz = ZV; }
  return { cam, cards: fitCards(cam, S.cards), crowd: 0, props: S.props, lights: S.lights };
};
void smooth; void clamp01; void lerp; void G1; void figure; void fxWind; void fxQ; void fxFlash; void fxConfetti; void fxBang; void fxImpact; void fxPuff; void fxStars;
