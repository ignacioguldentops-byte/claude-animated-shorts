// Staging of "el bocadillo": at frame f, the doodle cards (the two jumpers, the cook, the weigh-in judge, the gags)
// and the per-frame set controls (the scale's needle, the crowd). Pure function of f.
import { Pen, figure, Char, Pose, Expr } from "./toon";
import { fxQ, fxFlash, fxConfetti } from "./props";
import { fxBang } from "./fx2";
import { fxImpact } from "./fx3";
import { fxRosette } from "./fx5";
import { fxPuff, fxStars } from "./toon";
import { jumper, JPose, JC, SU, fxBoca, fxDistBoard, fxWind, fxScissors, fxSkisUp, fxNoFly, fxTick, fxAlarm, fxBone } from "./fxs";
import { ERIK, TIMO, JUEZ, COCINERA, flaco } from "./cast";
import { V3, lerp, ramp, smooth, clamp01, camAt, Cam, J, Jump, jumpAt, JState, thinT, thinE, MARK, SCALE, DIAL, PLATE, outP } from "./story";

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
const SKIP = /^(G\||J\||conf|flash|puff|impact|stars|wind|skis|bocaP|cutp|sc\||bone)/;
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

// the needle (radians about the dial's Y): rest -125 deg; red sector -120..-70; green -40..+30
const D2R = Math.PI / 180;
const needleTo = (f: number, a: number, target: number, rest = -125) => {
  if (f < a) return rest * D2R; const t = (f - a) / 14, k = 1 - Math.exp(-3.2 * t) * Math.cos(9 * t);
  return (rest + (target - rest) * Math.min(1.15, k)) * D2R;
};
const chew = (f: number): Expr => (f % 8 < 4 ? "smile_closed" : "relief_open");
const bocaHold = (bites: number) => (bites <= 0 ? "boca" : bites === 1 ? "boca1" : "boca2") as Pose["holdR"];

export const stage = (_id: number, f: number): Frame => {
  const S = new Stager(); S.f = f; const cam = camAt(f); S.cam = cam;
  const ex = (pairs: [number, Expr][], d: Expr): Expr => { let e = d; for (const [a, x] of pairs) if (f >= a) e = x; return e; };
  const sE = (k: number) => flaco(ERIK, k), sT = (k: number) => flaco(TIMO, k);
  const jumpCard = (ch: Char, seed: number, j: Jump, hold?: string, over?: Partial<JPose>) => {
    const st: JState = jumpAt(f, j); const pose = { ...st.pose, ...(over ?? {}) };
    S.jumper(ch, seed, { p: st.p, pose }, hold); return st;
  };
  const distBoard = (n: string, a: number, b: number, col = "#183070") => S.icon(`dist|${n}|${col}`, 520, 260, (p) => fxDistBoard(p, n, col), -0.42, 1.15, 0.5, a, b);
  const sweat = (k: number) => Math.round(k * 2);
  let needle = -125 * D2R, crowd = 0;
  const seg = (a: number, b: number) => f >= a && f < b;

  // ================================================================ 0 hook (0-123): Erik munching on the bar, pushes off, flies past everyone
  if (seg(0, 124)) {
    const bites = f < 44 ? 0 : f < 54 ? 1 : 2, eating = f < 70;
    const hook = J.hook, ph = jumpAt(f, hook).ph;
    const over: Partial<JPose> = ph === "bar" ? { hands: eating ? "eat" : "back", expr: eating ? chew(f) : "stern" } : ph === "fly" ? { expr: "laugh" } : {};
    const st = jumpCard(sE(thinE(f)), 7, hook, eating && ph === "bar" ? bocaHold(bites) : undefined, over);
    if (f >= 40 && f < 64) S.puffs([st.p[0] - 0.3, st.p[1] - 0.6, st.p[2] + 1.2], 54, 0.8);
    S.icon("q", 200, 260, fxQ, 0.35, 0.95, 0.42, 6, 34);
    if (ph === "fly" || ph === "land" || ph === "glide") S.sparkle([st.p[0], st.p[1] - 0.4, st.p[2] + 0.9], 1.0, 4, 0.25);
    if (f >= 117) distBoard("141", 117, 124);
    if (f >= 100) { const r = J.t1; void r; }
  }
  // ================================================================ 1 names (124-233): both on the deck
  if (seg(124, 234)) {
    const E = MARK.erikDeck, T = MARK.timoDeck;
    S.fig(ERIK, 7, E, { expr: ex([[124, "stern"], [165, "grin"]], "stern"), armR: f >= 165 && f < 200 ? "wave" : "hang", armL: "hip" });
    S.fig(TIMO, 3, T, { expr: ex([[124, "stern"], [203, "grin"]], "stern"), armL: f >= 203 ? "wave" : "hang", armR: "hip" });
    if (f >= 165 && f < 200) S.sparkle([E[0], E[1] - 0.3, E[2] + 1.6], 0.55, 4, 0.18);
    if (f >= 203 && f < 234) S.sparkle([T[0], T[1] - 0.3, T[2] + 1.6], 0.55, 4, 0.18);
  }
  // ================================================================ 2 Timo's first jump (234-305)
  if (seg(234, 306)) {
    const st = jumpCard(sT(0), 3, J.t1);
    if (f >= 262 && f < 292) { const t = (f - 262) / 30; S.fx(`wind|${Math.round(t * 30) % 10}`, 500, 260, (p) => fxWind(p, t * 3), [st.p[0] - 0.4, st.p[1] - 0.3, st.p[2] - 0.6], 1.9, 1.0, { emit: 0.95 }); }
    if (f >= 289) S.puffs([st.p[0] + 0.6, st.p[1] - 0.4, st.p[2] + 0.2], 289, 1.2);
    distBoard("120", 292, 306);
  }
  // ================================================================ 3 / 5 the snack table: Timo (306-344) and Erik (396-426) refuse the food
  const tableScene = (who: "T" | "E", a: number, b: number) => {
    const ch = who === "T" ? sT(thinT(f)) : sE(thinE(f)), seed = who === "T" ? 3 : 7, k = who === "T" ? thinT(f) : thinE(f);
    S.fig(COCINERA, 21, MARK.cook, { expr: f < a + 20 ? "grin" : "nervous", armR: f < a + 24 ? "reach" : "hip", armL: "hip", holdR: f < a + 24 ? "boca" : undefined });
    const no = f >= a + 10;
    S.fig(ch, seed, MARK.tableJ, { expr: no ? "stern" : "neutral", facing: -1, armL: no ? "front" : "hang", armR: no ? "front" : "hang", sweat: sweat(k), headTilt: no ? 6 * Math.sin(f * 0.9) : 0 });
    S.fx("bocaP|0", 520, 220, (p) => fxBoca(p, 0), [PLATE[0], PLATE[1] - 0.05, PLATE[2] + 0.06], 0.34, 0.144, { emit: 0.7, lit: 0.4, shadow: true });
    if (f >= a + 12 && f < a + 30) S.bang([MARK.tableJ[0] + 0.25, MARK.tableJ[1] - 0.2, ZG2(2.05)], a + 12, 0.36);
    if (f >= a + 14) S.puffs([MARK.tableJ[0], MARK.tableJ[1] - 0.3, ZG2(1.1)], a + 16, 0.9);
    void b;
  };
  if (seg(306, 345)) tableScene("T", 310, 345);
  if (seg(396, 427)) tableScene("E", 400, 427);
  // ================================================================ 4 Timo thin flies further (345-395); 6 Erik thin (427-456)
  if (seg(345, 396)) { const st = jumpCard(sT(thinT(f)), 3, J.t2); if (f < 364) S.sparkle([st.p[0], st.p[1] - 0.4, st.p[2] + 0.6], 1.0, 3, 0.22);
    if (f >= 364) S.puffs([st.p[0] + 0.6, st.p[1] - 0.4, st.p[2] + 0.2], 364, 1.2); distBoard("130", 366, 396, "#1fb456"); }
  if (seg(427, 457)) { const st = jumpCard(sE(thinE(f)), 7, J.e1); if (f < 449) S.sparkle([st.p[0], st.p[1] - 0.4, st.p[2] + 0.6], 1.0, 3, 0.22);
    if (f >= 449) S.puffs([st.p[0] + 0.6, st.p[1] - 0.4, st.p[2] + 0.2], 449, 1.2); distBoard("135", 450, 457, "#ff7a14"); }
  // ================================================================ 7 the out-run (457-505): thinner and thinner
  if (seg(457, 506)) {
    const pE = outP(-0.7), pT = outP(0.7), kE = thinE(f), kT = thinT(f);
    S.fig(sE(kE), 7, pE, { expr: ex([[457, "grin"], [470, "nervous"], [490, "dazed"]], "grin"), armL: "hang", armR: "hang", sweat: sweat(kE) });
    S.fig(sT(kT), 3, pT, { expr: ex([[457, "grin"], [475, "nervous"], [494, "dazed"]], "grin"), armL: "hang", armR: "hang", sweat: sweat(kT) });
    for (const [t0, p] of [[465, pE], [480, pT], [496, pE], [499, pT]] as [number, V3][]) S.puffs([p[0], p[1] - 0.3, p[2] + 1.0], t0, 0.8);
    if (f >= 496) { S.fx("bone", 300, 120, fxBone, [pE[0] - 0.2, pE[1] - 0.5, pE[2] + 2.15], 0.42, 0.17, { roll: 0.3 }); S.fx("bone", 300, 120, fxBone, [pT[0] + 0.2, pT[1] - 0.5, pT[2] + 2.2], 0.42, 0.17, { roll: -0.3 }); }
  }
  // ================================================================ 8 the sandwich (506-551)
  if (seg(506, 560)) {
    const s = 1 + 0.08 * ramp(f, 508, 516) - 0.08 * ramp(f, 516, 524);
    S.fx("bocaP|0", 520, 220, (p) => fxBoca(p, 0), [PLATE[0], PLATE[1] - 0.05, PLATE[2] + 0.06], 0.34 * s, 0.144 * s, { emit: 0.7, lit: 0.4, shadow: true });
    if (f >= 512 && f < 552) S.sparkle([PLATE[0], PLATE[1] - 0.12, PLATE[2] + 0.12], 0.22, 3, 0.07);
    S.q([PLATE[0] + 0.12, PLATE[1] - 0.1, PLATE[2] + 0.42], 534, 0.26, 556);
  }
  // ================================================================ 9 the scale (552-783): Timo weighed, the skis cut
  if (seg(552, 783)) {
    const k = thinT(f), shake = f >= 736 ? 0.015 * Math.sin(f * 2.1) : 0;
    const P: V3 = [SCALE[0] + shake, SCALE[1], SCALE[2]];
    S.fig(sT(k), 3, P, { expr: ex([[552, "nervous"], [640, "shock"], [700, "pained"], [736, "dazed"], [772, "shock"]], "nervous"), armL: "hang", armR: [40, 70, 10], sweat: 2 });
    if (f < 740) S.fig(JUEZ, 31, MARK.judge, { expr: ex([[552, "stern"], [640, "shock"], [654, "stern"], [772, "grin"]], "stern"), armL: "front", holdL: "pad", armR: f >= 640 && f < 700 ? "point" : "hang" });
    // the skis upright by Timo's right hand; a dashed cut line at "te cortan"; cut short at "¡tijeretazo!"
    const len = f < 772 ? 1 : lerp(1, 0.55, ramp(f, 772, 776)), cutLine = f >= 654 && f < 772 ? 0.55 : -1;
    S.fx(`skis|${q(len, 40)}|${cutLine}|T`, 260, 1300, (p) => fxSkisUp(p, len, "#1fb456", "#ffcf1a", cutLine), [P[0] + 0.55, P[1] - 0.06, P[2] + 1.404], 0.52, 2.6, { emit: 0.6, lit: 0.5, shadow: true });
    if (f >= 772) { const t = f - 772, cz = P[2] + 0.02 + 2.6 * 0.55 + 0.6 - 0.02 * t * t + 0.15 * t; if (cz > P[2] - 1) S.fx("cutp|T", 260, 1300, (p) => fxSkisUp(p, 0.45, "#1fb456", "#ffcf1a"), [P[0] + 0.55 + 0.09 * t, P[1] - 0.06, cz], 0.52, 2.6, { emit: 0.6, roll: 0.25 * t }); }
    // the needle: Timo weighed at "te pesan" (598): into the red
    needle = needleTo(f, 598, -100);
    if (f >= 640) { S.icon("alarm", 260, 260, fxAlarm, 0.5, 0.9, 0.45, 640, 700); if (f < 700 && f % 8 < 4) S.lights.push({ p: [DIAL[0], DIAL[1] - 0.6, DIAL[2]], c: "#ff2a2a", e: 60 }); }
    // the scissors: hovering over the cut line (654-700), then the snip at 772
    const scX = P[0] + 0.55, scZ = P[2] + 2.6 * 0.55 + 0.02;
    if (f >= 654 && f < 700) { const s = pop(f, 654), o = 0.5 + 0.5 * Math.sin(f * 0.7); S.fx(`sc|${q(o, 6)}`, 520, 360, (p) => fxScissors(p, o), [scX - 0.08, P[1] - 0.3, scZ], 0.8 * s, 0.553 * s, { emit: 0.95, roll: -0.1 }); }
    if (f >= 762 && f < 783) { const o = f < 772 ? 1 : 0; const s = pop(f, 762); S.fx(`sc|${o}`, 520, 360, (p) => fxScissors(p, o), [scX - 0.08, P[1] - 0.3, scZ], 0.86 * s, 0.595 * s, { emit: 0.95, roll: -0.1 });
      S.impact([scX + 0.05, P[1] - 0.35, scZ], 772, 0.4); }
    // "con esquís cortos ... no vuelas": the no-flight pictogram
    if (f >= 700 && f < 734) S.icon(`nofly|${f < 720 ? 0 : q(Math.min(2, (f - 720) / 4), 4)}`, 520, 320, (p) => fxNoFly(p, f < 720 ? 0 : Math.min(2, (f - 720) / 4)), 0.0, 1.0, 0.55, 700, 734);
    if (f >= 736 && f < 772) { S.fx("bone", 300, 120, fxBone, [P[0] - 0.35, P[1] - 0.4, P[2] + 2.05], 0.4, 0.16, { roll: 0.3 }); }
  }
  // ================================================================ 10 Timo's short jump (783-827): lands at once, falls
  if (seg(783, 828)) {
    const st = jumpCard(sT(0.95), 3, J.t3);
    if (f >= 800) { S.impact([st.p[0], st.p[1] - 0.5, st.p[2] + 0.4], 800, 1.4, "#ffffff"); S.puffs([st.p[0] + 0.3, st.p[1] - 0.6, st.p[2] + 0.3], 801, 1.6); S.stars([st.p[0] + 0.4, st.p[1] - 0.6, st.p[2] + 0.75], 806, 1.1, true); }
    distBoard("88", 811, 828, "#e3262a");
  }
  // ================================================================ 11 Erik eats (828-866), onto the scale (858-904)
  if (seg(828, 905)) {
    const bites = f < 840 ? 0 : f < 848 ? 1 : 2, eating = f >= 834 && f < 858, k = thinE(f);
    const wt = ramp(f, 858, 870), P: V3 = [lerp(MARK.tableJ[0], SCALE[0], wt), lerp(MARK.tableJ[1], SCALE[1], wt), lerp(ZG2(0), SCALE[2], ramp(f, 866, 870))];
    S.fig(COCINERA, 21, MARK.cook, { expr: f < 858 ? "laugh" : "smile", armL: "hip", armR: f < 840 ? "reach" : "hip" });
    S.fig(sE(k), 7, P, { expr: eating ? chew(f) : f >= 878 ? "laugh" : "grin", facing: f < 858 ? -1 : 0, armR: eating ? "mouth" : f >= 895 ? [40, 70, 10] : "hang", holdR: eating ? bocaHold(bites) : undefined, armL: f >= 880 && f < 895 ? "up" : "hang",
      legs: f >= 858 && f < 868 ? "walk" : "stand", phase: (f - 858) / 10 });
    if (f >= 852 && f < 870) S.puffs([P[0], P[1] - 0.3, P[2] + 1.0], 856, 1.0);
    S.fig(JUEZ, 31, MARK.judge, { expr: f >= 878 ? "grin" : "stern", armL: "front", holdL: "pad", armR: f >= 878 ? "up" : "hang" });
    needle = needleTo(f, 870, -2);
    if (f >= 878) S.icon("tick", 260, 260, fxTick, 0.5, 0.9, 0.42, 880, 905);
    if (f >= 858) { S.fx("skis|1|-1|E", 260, 1300, (p) => fxSkisUp(p, 1, "#ff7a14", "#183070"), [SCALE[0] + 0.55, SCALE[1] - 0.06, SCALE[2] + 1.404], 0.52, 2.6, { emit: 0.6, lit: 0.5, shadow: true });
      if (f >= 895) S.sparkle([SCALE[0] + 0.55, SCALE[1] - 0.2, SCALE[2] + 1.6], 0.6, 5, 0.2); }
    if (f < 858) S.fx(`bocaP|${f < 834 ? 0 : 9}`, 520, 220, (p) => fxBoca(p, 0), [PLATE[0], PLATE[1] - 0.05, PLATE[2] + 0.06], f < 834 ? 0.34 : 0.0001, 0.144, { emit: 0.7, lit: 0.4, shadow: true });
  }
  // ================================================================ 12 Erik's winning jump (905-989)
  if (seg(905, 1e9)) {
    const bites = f < 940 ? 1 : 2;
    const st = jumpCard(sE(0.3), 7, J.e2, f >= 930 ? bocaHold(bites) : undefined, f >= 930 ? { expr: chew(f) } : undefined);
    if (f < 922) S.sparkle([st.p[0], st.p[1] - 0.4, st.p[2] + 0.8], 1.0, 4, 0.25);
    if (f >= 922) { S.puffs([st.p[0] + 0.6, st.p[1] - 0.4, st.p[2] + 0.2], 922, 1.3); S.confetti([st.p[0] + 0.6, st.p[1] - 0.8, st.p[2]], 924, 22, 3.2, 3.6); }
    distBoard("141", 924, 990, "#ff7a14");
    S.icon("ros|1", 300, 360, (p) => fxRosette(p, "1", "#ffcf1a"), -0.55, 0.3, 0.5, 930, 990);
    crowd = f >= 922 ? 1 : 0;
  }
  S.props.needle = needle;
  return { cam, cards: fitCards(cam, S.cards), crowd, props: S.props, lights: S.lights };
};
const ZG2 = (dz: number) => SCALE[2] - 0.19 + dz;
void smooth;
