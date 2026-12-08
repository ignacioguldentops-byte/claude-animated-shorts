// Staging of "el traje de su padre": at frame f, the doodle cards (the two jumpers, the father, the controller, the grandmother,
// the gags) and the per-frame set controls (the crowd, the cabin lamp). Pure function of f.
import { Pen, figure, Char, Pose, Expr } from "./toon";
import { fxQ, fxFlash, fxConfetti } from "./props";
import { fxBang } from "./fx2";
import { fxImpact } from "./fx3";
import { fxRosette } from "./fx5";
import { fxPuff, fxStars } from "./toon";
import { jumper, JPose, JC, SU, fxDistBoard, fxWind, fxTick } from "./fxs";
import { balloonJumper, BC, FOOT } from "./fxb";
import { fxNeedle, fxTape, fxPinch, fxOut, fxWasher } from "./fxt";
import { LARS, BRUNO, OTRO, PAPA, PAPA_VEST, ABUELA, JUEZ, traje } from "./cast";
import { V3, lerp, ramp, smooth, clamp01, camAt, Cam, J, Jump, balloonAt, B_T0, jumpAt, JState, bagL, bagB, MARK, outP, CAB, CX } from "./story";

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
      w: 600 * SU * s, h: 1000 * SU * s, mode: "bill", roll: o.roll, mirror: o.mirror, shadow: true });
  }
  /** a jumper on skis, side view, in the jump's vertical plane (binding at st.p) */
  jumper(ch: Char, seed: number, st: { p: V3; pose: JPose }, hold?: string) {
    const blink = lidAt(this.f, seed), pose = st.pose;
    this.cards.push({ key: `J|${ckey(ch)}|${fkey(pose)}|${blink}|${hold ?? ""}`, draw: (p) => jumper(p, ch, pose, seed, blink, hold), cw: JC, ch: JC, kind: "fx",
      x: st.p[0], y: st.p[1], z: st.p[2], w: JC * SU, h: JC * SU, mode: "wall", yaw: 0, emit: 0.55, lit: 0.62, shadow: true });
  }
  balloon(ch: Char, seed: number, p: V3, k: number, expr: Expr) {
    const f = this.f, blink = lidAt(f, seed);
    this.cards.push({ key: `B2|${f}|${q(k, 60)}|${expr}|${blink}`, draw: (pn) => balloonJumper(pn, ch, k, f / 30, expr, seed, blink, 8 - 6 * Math.sin(f / 7)), cw: BC, ch: BC, kind: "fx",
      x: p[0], y: p[1], z: p[2] + (FOOT[1] - BC / 2) * SU, w: BC * SU, h: BC * SU, mode: "wall", yaw: 0, emit: 0.55, lit: 0.62, shadow: true });
  }
  fx(key: string, cw: number, ch: number, draw: (p: Pen) => void, pos: V3, w: number, h: number, o: Partial<Card> = {}) {
    this.cards.push({ key, draw, cw, ch, kind: "fx", x: pos[0], y: pos[1], z: pos[2], w, h, mode: "bill", emit: 1, shadow: false, ...o });
  }
  q(pos: V3, a: number, size = 0.32, b = 1e9) { const s = pop(this.f, a) * (1 - ramp(this.f, b - 4, b)); if (s > 0.02) this.fx("q", 200, 260, fxQ, pos, size * 0.77 * s, size * s, { roll: -0.12 }); }
  bang(pos: V3, a: number, size = 0.4, b = 1e9) { const s = pop(this.f, a) * (1 - ramp(this.f, b - 4, b)); if (s > 0.02) this.fx("bang", 120, 260, fxBang, pos, size * 0.46 * s, size * s, { roll: 0.1 }); }
  sparkle(c: V3, r: number, n = 4, size = 0.16) { const f = this.f;
    for (let k = 0; k < n; k++) if ((f + k * 3) % 10 < 6) this.fx("flash", 128, 128, fxFlash, [c[0] + r * Math.cos(k * 1.7 + f * 0.1), c[1] - 0.05, c[2] + r * Math.sin(k * 2.3 + f * 0.13)], size, size, { roll: f * 0.1 + k, emit: 2 }); }
  stars(c: V3, a: number, size = 0.8, loop = false) { let t = (this.f - a) / 24; if (loop && t >= 0) t = t % 1; if (t >= 0 && t < 1) this.fx(`stars|${Math.round(t * 24)}`, 420, 220, (p) => fxStars(p, t), c, size, size * 0.52); }
  puffs(c: V3, a: number, size = 0.7) { const t = (this.f - a) / 18; if (t >= 0 && t < 1) this.fx(`puff|${Math.round(t * 18)}`, 300, 260, (p) => fxPuff(p, t), c, size, size * 0.87, { emit: 0.9 }); }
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
const SKIP = /^(G\||J\||B\d*\||conf|flash|puff|impact|stars|wind|needle|tape)/;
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
  const S = new Stager(); S.f = f; const cam = camAt(f); S.cam = cam;
  const ex = (pairs: [number, Expr][], d: Expr): Expr => { let e = d; for (const [a, x] of pairs) if (f >= a) e = x; return e; };
  const sL = (k: number) => traje(LARS, k), sB = (k: number) => traje(BRUNO, k);
  const jumpCard = (ch: Char, seed: number, j: Jump, over?: Partial<JPose>) => {
    const st: JState = jumpAt(f, j); const pose = { ...st.pose, ...(over ?? {}) };
    S.jumper(ch, seed, { p: st.p, pose }); return st;
  };
  const distBoard = (n: string, a: number, b: number, col = "#183070") => S.icon(`dist|${n}|${col}`, 520, 260, (p) => fxDistBoard(p, n, col), -0.42, 1.15, 0.5, a, b);
  const wind = (st: JState, a: number, b: number) => { if (f >= a && f < b) { const t = (f - a) / 30; S.fx(`wind|${Math.round(t * 30) % 10}`, 500, 260, (p) => fxWind(p, t * 3), [st.p[0] - 0.4, st.p[1] - 0.3, st.p[2] - 0.6], 1.9, 1.0, { emit: 0.95 }); } };
  const landFx = (st: JState, tL: number) => { if (f >= tL) S.puffs([st.p[0] + 0.6, st.p[1] - 0.4, st.p[2] + 0.2], tL, 1.2); };
  const seg = (a: number, b: number) => f >= a && f < b;
  let crowd = 0;
  /** the tape measure stretched from the controller's hand across the jumper's middle (case at the controller's end) */
  const tape = (a: number, b: number, who: V3, h = 1.05) => {
    if (f < a || f >= b) return; const len = ramp(f, a, a + 10), x0 = who[0] - 0.2, x1 = CAB.juez[0] - 0.12, w = x1 - x0;
    S.fx(`tape|${q(len, 20)}`, 900, 220, (p) => fxTape(p, len), [(x0 + x1) / 2, who[1] - 0.22, who[2] + h], w, (w * 220) / 900, { emit: 0.9, lit: 0.4, mirror: true });
  };
  /** the cabin lamp flashing red (disqualified) */
  const alarm = (a: number, b: number) => { if (f >= a && f < b && (f - a) % 8 < 4) S.lights.push({ p: [CAB.lamp[0], CAB.lamp[1] - 0.5, CAB.lamp[2]], c: "#ff2a2a", e: 80 }); };

  // ================================================================ 0 hook (0-82): Lars on the bar in his father's suit, pushes off, flies like a kite
  if (seg(0, 83)) {
    if (f < B_T0) {
      const ph = jumpAt(f, J.hook).ph;
      jumpCard(sL(1.4), 5, J.hook, ph === "bar" ? { hands: "front", expr: f < 10 ? "nervous" : "grin" } : {});
      S.icon("q", 200, 260, fxQ, 0.35, 0.95, 0.42, 4, B_T0 - 2);
    } else {
      const b = balloonAt(f);
      S.balloon(LARS, 5, b.p, b.k, f < B_T0 + 14 ? "shock" : "laugh");
      S.puffs([b.c[0] - 1.3, b.c[1] - 0.6, b.c[2] - 0.2], B_T0, 1.1); S.puffs([b.c[0] + 1.3, b.c[1] - 0.6, b.c[2] + 0.1], B_T0 + 2, 1.0);
      S.impact([b.c[0] + 0.9, b.c[1] - 0.5, b.c[2] + 0.6], B_T0 + 10, 0.7);
      S.impact([b.c[0] - 1.0, b.c[1] - 0.5, b.c[2] - 0.3], B_T0 + 18, 0.6, "#ffffff");
      if (f >= B_T0 + 14) S.sparkle([b.c[0], b.c[1] - 0.6, b.c[2]], 1.8, 5, 0.35);
      wind({ p: [b.p[0] - 0.4, b.p[1], b.p[2] - 0.2] } as JState, B_T0 + 4, 83);
      distBoard("999", 56, 83);
    }
  }
  // ================================================================ 1 names (83-190): both on the deck, fitted suits
  if (seg(83, 191)) {
    const L = MARK.larsDeck, B = MARK.brunoDeck;
    S.fig(LARS, 5, L, { expr: ex([[83, "stern"], [116, "grin"]], "stern"), armR: f >= 116 && f < 150 ? "wave" : "hang", armL: "hip" });
    S.fig(BRUNO, 9, B, { expr: ex([[83, "stern"], [153, "grin"]], "stern"), armL: f >= 153 ? "wave" : "hang", armR: "hip" });
    if (f >= 116 && f < 150) S.sparkle([L[0], L[1] - 0.3, L[2] + 1.6], 0.55, 4, 0.18);
    if (f >= 153 && f < 191) S.sparkle([B[0], B[1] - 0.3, B[2] + 1.6], 0.55, 4, 0.18);
  }
  // ================================================================ 2 Bruno's first jump (191-292): a loose suit is a wing
  if (seg(191, 293)) {
    const st = jumpCard(sB(bagB(f)), 9, J.b1); wind(st, 222, 262);
    if (st.ph === "fly" && f > 240) S.sparkle([st.p[0], st.p[1] - 0.4, st.p[2] + 0.6], 1.0, 3, 0.22);
    landFx(st, J.b1.tL); distBoard("125", 272, 293, "#8a3cf0");
  }
  // ================================================================ 3 Bruno sews his suit bigger (293-330)
  if (seg(293, 331)) {
    const k = bagB(f), P = MARK.tableJ;
    S.fig(sB(k), 9, P, { expr: f < 318 ? "whistle" : "laugh", facing: -1, armL: "front", armR: f < 318 ? "front" : "up" });
    if (f < 320) S.fx(`needle|${Math.round(((f - 293) % 12) / 12 * 12)}`, 460, 340, (p) => fxNeedle(p, ((f - 293) % 12) / 12), [P[0] - 0.55, P[1] - 0.4, P[2] + 1.3], 0.8, 0.59, { emit: 0.9 });
    S.puffs([P[0], P[1] - 0.3, P[2] + 1.0], 316, 1.0);
    if (f >= 320) S.sparkle([P[0], P[1] - 0.3, P[2] + 1.1], 0.5, 4, 0.16);
  }
  // ================================================================ 4 Bruno flies further (331-351)
  if (seg(331, 352)) { const st = jumpCard(sB(bagB(f)), 9, J.b2); if (f < 343) S.sparkle([st.p[0], st.p[1] - 0.4, st.p[2] + 0.6], 1.0, 3, 0.22);
    landFx(st, J.b2.tL); distBoard("138", 344, 352, "#8a3cf0"); }
  // ================================================================ 5 Lars and his father (352-427): the suit changes hands
  if (seg(352, 428)) {
    const swapped = f >= 394, shiver = swapped ? 0.012 * Math.sin(f * 2.3) : 0, Pp = MARK.papa, Pl = MARK.larsPapa;
    S.fig(swapped ? PAPA_VEST : PAPA, 41, [Pp[0] + shiver, Pp[1], Pp[2]], { expr: ex([[352, "smile"], [383, "grin"], [396, "nervous"]], "smile"), armR: f >= 383 && f < 394 ? "point" : swapped ? "front" : "hip", armL: swapped ? "front" : "hang" });
    S.fig(sL(bagL(f)), 5, Pl, { expr: ex([[352, "stern"], [383, "grin"], [396, "laugh"]], "stern"), armL: swapped ? "up" : "hip", armR: swapped ? "up" : "hang" });
    S.bang([Pl[0] + 0.32, Pl[1] - 0.2, Pl[2] + 2.0], 356, 0.36, 380);
    S.icon("dist|138|#8a3cf0", 520, 260, (p) => fxDistBoard(p, "138", "#8a3cf0"), -0.42, 1.15, 0.42, 352, 381);
    S.puffs([Pl[0] - 0.5, Pl[1] - 0.35, Pl[2] + 1.0], 392, 1.6);
    if (f >= 398) S.sparkle([Pl[0], Pl[1] - 0.3, Pl[2] + 1.2], 0.6, 4, 0.18);
  }
  // ================================================================ 6 Lars flies even further (428-460)
  if (seg(428, 461)) { const st = jumpCard(sL(bagL(f)), 5, J.l1); wind(st, 428, 446); if (f < 448) S.sparkle([st.p[0], st.p[1] - 0.4, st.p[2] + 0.6], 1.0, 4, 0.22);
    landFx(st, J.l1.tL); distBoard("150", 450, 461, "#e3262a"); }
  // ================================================================ 7 the out-run (461-518): bigger and bigger suits
  if (seg(461, 519)) {
    const pL = outP(-0.75), pB = outP(0.75);
    S.fig(sL(bagL(f)), 5, pL, { expr: ex([[461, "grin"], [468, "laugh"], [496, "laugh"]], "grin"), armL: "up", armR: f >= 496 ? "up" : "hip" });
    S.fig(sB(bagB(f)), 9, pB, { expr: ex([[461, "stern"], [482, "grin"], [508, "laugh"]], "stern"), armL: f >= 482 ? "up" : "hip", armR: "up" });
    for (const [t0, p] of [[466, pL], [480, pB], [494, pL], [506, pB]] as [number, V3][]) S.puffs([p[0], p[1] - 0.4, p[2] + 1.0], t0, 1.1);
    S.sparkle([pL[0], pL[1] - 0.4, pL[2] + 1.3], 0.7, 3, 0.18);
  }
  // ================================================================ 8 "Espera..." (519-580): the controller by the cabin, frozen, a "?"
  if (seg(519, 710)) {
    const J0 = CAB.juez, verbal = f >= 581;
    const jex: Expr = !verbal ? ex([[519, "stern"], [540, "nervous"]], "stern") : ex([[581, "stern"], [619, "grin"], [683, "stern"]], "stern");
    S.fig(JUEZ, 31, J0, { expr: jex, armL: verbal && f >= 619 && f < 683 ? "reach" : f >= 690 ? "point" : "front", armR: "hang", facing: verbal && f >= 619 && f < 683 ? -1 : 0 });
    if (!verbal || f < 619) S.fx("tape|0", 900, 220, (p) => fxTape(p, 0), [J0[0] - 0.12, J0[1] - 0.25, J0[2] + 0.98], 0.4, 0.098, { emit: 0.9, lit: 0.4, mirror: true });
    if (!verbal) S.q([J0[0] + 0.3, J0[1] - 0.2, J0[2] + 2.15], 545, 0.32);
    // ============================================================== 9 "Verás:" (581-709): a jumper walks in and is measured, a finger too much: out
    if (verbal) {
      const walkT = ramp(f, 590, 614), O: V3 = [lerp(CX - 2.6, CAB.spot[0], walkT), CAB.spot[1], CAB.spot[2]];
      if (f >= 590) S.fig(traje(OTRO, 0.8), 2, O, { expr: ex([[590, "grin"], [643, "nervous"], [683, "shock"], [696, "dazed"]], "grin"), legs: f < 614 ? "walk" : "stand", phase: (f - 590) / 12, facing: f < 614 ? 1 : 0,
        armL: "hang", armR: "hang", sweat: f >= 643 ? 2 : 0 });
      tape(619, 683, O);
      S.icon(`pinch|${q(ramp(f, 650, 662), 8)}`, 460, 420, (p) => fxPinch(p, "#14b8b0", ramp(f, 650, 662)), -0.38, 0.72, 0.6, 648, 690);
      S.icon("out", 260, 260, fxOut, 0.42, 0.88, 0.48, 683, 710);
      alarm(683, 710);
    }
  }
  // ================================================================ 10 Lars flies like never before (710-745)
  if (seg(710, 746)) { const st = jumpCard(sL(1.6), 5, J.l2, { expr: "laugh" }); wind(st, 712, 732); S.sparkle([st.p[0], st.p[1] - 0.4, st.p[2] + 0.9], 1.1, 5, 0.26);
    landFx(st, J.l2.tL); distBoard("185", 735, 746, "#e3262a"); crowd = f >= 734 ? 1 : 0; }
  // ================================================================ 11 Lars measured: out! (746-780)
  if (seg(746, 781)) {
    const P = CAB.spot;
    S.fig(JUEZ, 31, CAB.juez, { expr: ex([[746, "stern"], [769, "shock"], [774, "stern"]], "stern"), armL: f < 769 ? "reach" : "point", armR: "hang", facing: f < 769 ? -1 : 0 });
    S.fig(sL(1.6), 5, P, { expr: ex([[746, "laugh"], [760, "nervous"], [769, "shock"], [775, "dazed"]], "laugh"), armL: "up", armR: f < 769 ? "up" : "hang", sweat: f >= 760 ? 2 : 0 });
    tape(749, 769, P, 1.1);
    S.icon(`pinch|${q(ramp(f, 757, 763), 8)}`, 460, 420, (p) => fxPinch(p, "#e3262a", ramp(f, 757, 763)), -0.38, 0.72, 0.55, 756, 770);
    S.icon("out", 260, 260, fxOut, 0.42, 0.88, 0.52, 769, 781);
    alarm(769, 781);
  }
  // ================================================================ 12 Bruno wins in his shrunk suit; his grandmother and the hot wash (781-933)
  if (seg(781, 1e9)) {
    const P = CAB.spot, k = ramp(f, 873, 880);
    S.fig(traje(BRUNO, 0, true), 9, P, { expr: ex([[781, "grin"], [792, "laugh"], [840, "smile"], [873, "laugh"]], "grin"), armL: f >= 792 ? "up" : "hang", armR: f >= 792 && f < 840 ? "up" : f >= 873 ? "up" : "hip" });
    const jw = ramp(f, 806, 826), Jp: V3 = [lerp(CAB.juez[0], CAB.juez[0] + 2.4, jw), CAB.juez[1], CAB.juez[2]];   // the controller walks off to the right
    if (f < 826) S.fig(JUEZ, 31, Jp, { expr: f >= 792 ? "grin" : "stern", armL: f < 792 ? "reach" : "hang", armR: f >= 792 && f < 806 ? "up" : "hang", facing: f < 792 ? -1 : f >= 806 ? 1 : 0, legs: f >= 806 ? "walk" : "stand", phase: (f - 806) / 12 });
    const aw = ramp(f, 810, 828), Ap: V3 = [lerp(CX - 3.2, CAB.abuela[0], aw), CAB.abuela[1], CAB.abuela[2]];   // the grandmother walks in from the left
    if (f >= 810) S.fig(ABUELA, 61, Ap, { expr: ex([[810, "smile"], [817, "grin"], [873, "laugh"]], "smile"), armR: f >= 828 && f < 850 ? "wave" : "hip", armL: f >= 873 ? "up" : "hip",
      legs: f < 828 ? "walk" : "stand", phase: (f - 810) / 12, facing: f < 828 ? 1 : 0 });
    tape(783, 792, P, 1.0);
    S.icon("tick", 260, 260, fxTick, 0.42, 0.88, 0.42, 792, 826);
    if (f >= 796) { const s = pop(f, 796); S.fx("ros|1", 300, 360, (p) => fxRosette(p, "1", "#ffcf1a"), [P[0] + 0.12, P[1] - 0.25, P[2] + 1.0], 0.3 * s, 0.36 * s, { emit: 0.9, roll: -0.1 }); }
    if (f >= 830) { const ph = ((f - 830) % 24) / 24; S.icon(`wash|${Math.round(ph * 24)}|${q(k, 6)}`, 420, 480, (p) => fxWasher(p, ph, k), -0.45, 0.8, 0.66, 830, 1e9); }
    if (f >= 873) S.sparkle([P[0], P[1] - 0.3, P[2] + 1.1], 0.55, 5, 0.2);
    S.confetti([P[0] - 0.5, P[1] - 1.2, P[2]], 796, 22, 3.2, 3.8);
    crowd = f >= 794 ? 1 : 0;
  }
  return { cam, cards: fitCards(cam, S.cards), crowd, props: S.props, lights: S.lights };
};
void smooth; void clamp01;
