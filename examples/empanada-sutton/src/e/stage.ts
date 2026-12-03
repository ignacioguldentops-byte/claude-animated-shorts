// Staging of the pie reel: for shot id at frame f, the doodle cards (figures + gags) and the per-frame set controls
// that Blender applies (the 3D pie). Pure function of (id, f).
import { Pen, figure, Char, Pose, fxPuff, fxStars, fxNote } from "./toon";
import { fxQ, fxFlash, fxConfetti } from "./props";
import { fxDust, fxBang, fxZzz } from "./fx2";
import { fxImpact } from "./fx3";
import { fxBigCup, fxShirtIcon, fxCalendar } from "./fx4";
import { fxCrumbs, fxGlove, fxRosette, fxScale, fxWeight, fxVacuum, fxCobweb, fxGlobe, fxMinute, fxSubs, fxRec, fxCorner, fxTear, fxBox, fxSlip, fxTVIcon, fxPlus, fxCoin, fxTag, fxMonths, fxBallBan, fxChip, fxHalo, fxPie, fxScoreC } from "./fx5";
import { WAYNE, WAYNE_OFF, SUB, VIS, BAR, FAN, BOOKIE, JUDGE1, JUDGE2, JUDGE3, AMB, BRN, RED } from "./cast";
import { V3, W, ramp, lerp, lerp3, smooth, clamp01, camAt, Cam, SEAT, FRONT, PIE, BK, wx4, wx21 } from "./story";

export type Card = {
  key: string; draw: (p: Pen) => void; cw: number; ch: number; // canvas design size (units), drawn at k px per unit
  kind: "fig" | "fx"; x: number; y: number; z: number; w: number; h: number; // fig: (x,y,z) = sole; fx: centre
  mode: "bill" | "flat" | "wall"; yaw?: number; roll?: number; mirror?: boolean; emit?: number; lit?: number; shadow?: boolean;
};
export type Light = { p: V3; c: string; e: number };
export type Frame = { cam: Cam; cards: Card[]; crowd: number; props: Record<string, number>; lights: Light[]; hide?: [number, number, number] };

const SU = 0.00216;
const hs = (i: number, s = 0) => { const v = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - Math.floor(v); };
const q = (v: number, n = 120) => Math.round(v * n) / n;
const fkey = (o: object) => JSON.stringify(o, (_k, v) => (typeof v === "number" ? q(v) : v));
const CKEY = new WeakMap<Char, string>();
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
export class Stager {
  cards: Card[] = []; f = 0; lights: Light[] = []; props: Record<string, number> = {}; crowd = 0; hide?: [number, number, number];
  fig(ch: Char, seed: number, pos: V3, pose: Pose = {}, o: { scale?: number; roll?: number; mirror?: boolean; wide?: number } = {}) {
    let ck = CKEY.get(ch); if (!ck) { ck = JSON.stringify(ch); CKEY.set(ch, ck); }
    const full: Pose = { blink: lidAt(this.f, seed), ...pose, seed };
    const s = o.scale ?? 1;
    this.cards.push({ key: `G|${ck}|${fkey(full)}`, draw: (p) => figure(p, ch, full), cw: 600, ch: 1000, kind: "fig", x: pos[0], y: pos[1], z: pos[2],
      w: 600 * SU * s * (o.wide ?? 1), h: 1000 * SU * s, mode: "bill", roll: o.roll, mirror: o.mirror, shadow: true });
  }
  /** the top of a figure down to design row `cut` (what shows above a rim); pos = where the sole would be */
  bust(ch: Char, seed: number, pos: V3, cut: number, pose: Pose = {}) {
    let ck = CKEY.get(ch); if (!ck) { ck = JSON.stringify(ch); CKEY.set(ch, ck); }
    const full: Pose = { blink: lidAt(this.f, seed), ...pose, seed }; const c = Math.round(cut / 4) * 4;
    if (c < 150) return;
    this.cards.push({ key: `B|${c}|${ck}|${fkey(full)}`, draw: (p) => { p.g.save(); p.g.beginPath(); p.g.rect(0, 0, 600, c); p.g.clip(); figure(p, ch, full); p.g.restore(); }, cw: 600, ch: c, kind: "fx",
      x: pos[0], y: pos[1], z: pos[2] + (975 - c / 2) * SU, w: 600 * SU, h: c * SU, mode: "bill", emit: 0.55, lit: 0.62, shadow: true });
  }
  fx(key: string, cw: number, ch: number, draw: (p: Pen) => void, pos: V3, w: number, h: number, o: Partial<Card> = {}) {
    this.cards.push({ key, draw, cw, ch, kind: "fx", x: pos[0], y: pos[1], z: pos[2], w, h, mode: "bill", emit: 1, shadow: false, ...o });
  }
  q(pos: V3, a: number, size = 0.32) { const s = pop(this.f, a); if (s > 0) this.fx("q", 200, 260, fxQ, pos, size * 0.77 * s, size * s, { roll: -0.12 }); }
  bang(pos: V3, a: number, size = 0.4) { const s = pop(this.f, a); if (s > 0) this.fx("bang", 120, 260, fxBang, pos, size * 0.46 * s, size * s, { roll: 0.1 }); }
  sparkle(c: V3, r: number, n = 4, size = 0.16) { const f = this.f;
    for (let k = 0; k < n; k++) if ((f + k * 3) % 10 < 6) this.fx("flash", 128, 128, fxFlash, [c[0] + r * Math.cos(k * 1.7 + f * 0.1), c[1], c[2] + r * Math.sin(k * 2.3 + f * 0.13)], size, size, { roll: f * 0.1 + k, emit: 2 }); }
  stars(c: V3, a: number, size = 0.8, loop = false) { let t = (this.f - a) / 24; if (loop && t >= 0) t = t % 1; if (t >= 0 && t < 1) this.fx(`stars|${Math.round(t * 24)}`, 420, 220, (p) => fxStars(p, t), c, size, size * 0.52); }
  dust(c: V3, a: number, size = 2.2) { const t = (this.f - a) / 22; if (t >= 0 && t < 1) this.fx(`dust|${Math.round(t * 22)}`, 400, 240, (p) => fxDust(p, t), [c[0], c[1], c[2] + size * 0.2], size, size * 0.6, { emit: 0.9 }); }
  puffs(c: V3, a: number, size = 0.7) { const t = (this.f - a) / 18; if (t >= 0 && t < 1) this.fx(`puff|${Math.round(t * 18)}`, 300, 260, (p) => fxPuff(p, t), c, size, size * 0.87, { emit: 0.9 }); }
  impact(c: V3, a: number, size = 0.5, col = "#ffd75a") { const t = this.f - a; if (t >= 0 && t < 6) { const s = 0.6 + 0.4 * (t / 5); this.fx(`impact|${col}`, 300, 300, (p) => fxImpact(p, col), c, size * s, size * s, { roll: t * 0.3, emit: 1.6 }); } }
  notes(c: V3, n = 3) { const f = this.f; for (let k = 0; k < n; k++) { const t = ((f + k * 13) % 39) / 39; this.fx(`note|${k % 2}`, 220, 240, (p) => fxNote(p, k % 2, "#fff6d8"), [c[0] + 0.25 * t + 0.05 * Math.sin(t * 9 + k), c[1], c[2] + 0.55 * t], 0.16, 0.175, { roll: 0.3 * Math.sin(t * 7 + k), emit: 1 }); } }
  /** place the 3D pie: kind 1 = whole, 2 = bitten */
  pie(kind: number, at: V3, yaw = 0, scale = 1) { Object.assign(this.props, { pshow: kind, px: at[0], py: at[1], pz: at[2], pyaw: yaw, ps: scale }); }
  /** a gag card popping in front of the camera: (dx, dy) metres from the optical axis at distance D */
  icon(key: string, cw: number, ch: number, draw: (p: Pen) => void, cam: Cam, dx: number, dy: number, h: number, a: number, b = 1e9, D = 3.2, o: Partial<Card> = {}) {
    const f = this.f; if (f < a || f >= b) return; const s = pop(f, a, 7) * (1 - ramp(f, b - 4, b));
    if (s > 0.02) this.fx(key, cw, ch, draw, hud(cam, dx, dy, D), (h * cw / ch) * s, h * s, { roll: 0.05 * Math.sin(f / 5), emit: 1, ...o });
  }
  tears(head: V3, a: number) { const f = this.f; if (f < a) return;
    for (const sx of [-1, 1]) for (let k = 0; k < 3; k++) { const t = ((f + k * 6 + (sx > 0 ? 3 : 0)) % 18) / 18;
      this.fx("tear", 120, 180, fxTear, [head[0] + sx * (0.16 + 0.22 * t), head[1] - 0.03, head[2] + 0.06 - 0.5 * t * t + 0.12 * t], 0.07, 0.105, { roll: -sx * 0.5, emit: 1 }); } }
}

const CONF = ["#e23a3a", "#2f8fe2", "#e9c21c", "#fbfaf4", "#22c05a"];
const NONUM = (c: Char): Char => ({ ...c, num: undefined });

export const stage = (id: number, f: number): Frame => {
  const S = new Stager(); S.f = f; const cam = camAt(id, f);
  const G = (ch: Char, seed: number, pos: V3, pose: Pose = {}, o: Parameters<Stager["fig"]>[4] = {}) => S.fig(ch, seed, pos, pose, o);
  const bob = (k: number, a = 0.02, sp = 5) => a * Math.abs(Math.sin(f / sp + k));
  const chew = Math.floor(f / 4) % 2 === 0;
  const EAT: [number, number, number] = [42, -31, 16], BIG = { wide: 1.22 };
  const FB1: Char = { ...FAN(1) }, FB2: Char = { ...FAN(2), hair: { k: "short", c: "#7a4a2a" }, hat: undefined };
  const sub = (i: number, x: number, look: number, expr: Pose["expr"] = "neutral") => G(SUB(i), 10 + i, [x, SEAT[1], SEAT[2]], { legs: "sit", expr, look, armL: "front", armR: "front" });
  switch (id) {
    // ------------------------------------------------ the bench
    case 1: {
      const bite = f < 30 ? 0 : f < 46 ? 1 : 2, fired = f >= W.quedas;
      sub(1, -2.1, 1); sub(2, 2.1, -1);
      G(WAYNE, 1, SEAT, { legs: "sit", expr: fired ? "shock" : f < 26 ? "lick" : chew ? "grin" : "smile_closed", armR: f < W.comes ? "front" : EAT, armL: "front", holdR: bite === 0 ? "pie" : bite === 1 ? "pie1" : "pie2", look: fired ? 0 : 0.2, sweat: fired ? 1 : 0 }, BIG);
      if (f >= W.empanada0 + 2 && f < W.quedas) S.sparkle([SEAT[0], SEAT[1] - 0.05, 1.3], 0.5, 4, 0.1);
      for (const t0 of [30, 46]) { const t = (f - t0) / 12; if (t >= 0 && t < 1) S.fx(`crumbs|${Math.round(t * 12)}`, 300, 300, (p) => fxCrumbs(p, Math.round(t * 12) / 12), [SEAT[0] + 0.27, SEAT[1] - 0.06, 1.02], 0.4, 0.4, { emit: 1 }); }
      S.icon("box", 360, 340, fxBox, cam, 0, 0.43, 0.28, W.quedas, 1e9, 1.6);   // nearer than the dugout roof, or the roof hides it
      S.impact(hud(cam, 0, 0.43, 1.62), W.quedas, 0.5, "#ffffff");
      break;
    }
    case 2: {
      sub(1, -0.72, 0.6, "smile"); sub(2, 0.72, -0.6, "neutral");
      G(WAYNE, 1, [FRONT[0], FRONT[1], bob(0, 0.01, 9)], { expr: f > W.portero ? "grin" : "smile", armL: f > W.wayne + 4 && f < W.wayne + 26 ? "wave" : "hip", armR: "hip", look: 0 }, BIG);
      S.icon("glove", 260, 300, (p) => fxGlove(p), cam, 0, 0.84, 0.5, W.portero, W.sutton);
      S.icon("shirtA", 300, 300, (p) => fxShirtIcon(p, AMB, BRN), cam, 0, 0.84, 0.52, W.sutton, W.quinta);
      S.icon("ros5", 300, 360, (p) => fxRosette(p, "5ª"), cam, 0, 0.84, 0.58, W.quinta);
      if (f > W.portero && f < W.portero + 20) S.sparkle([FRONT[0], FRONT[1] - 0.02, 1.3], 0.55, 4, 0.1);
      break;
    }
    case 3: {
      const drop = ramp(f, W.cien - 5, W.cien), hit = f >= W.cien;
      G(WAYNE, 1, [FRONT[0], FRONT[1], 0.1 - (hit ? 0.03 * Math.exp(-(f - W.cien) / 4) : 0)], { expr: hit ? "nervous" : "smile", armL: "hip", armR: "hip", look: 0, sweat: hit ? 1 : 0 }, BIG);
      S.fx(`scale|${hit ? f % 6 : 0}`, 420, 150, (p) => fxScale(p, hit ? f : 0), [FRONT[0], FRONT[1] - 0.06, 0.1], 0.78, 0.28, { emit: 0.8, lit: 0.3 });
      if (f >= W.cien - 5) { const c = hud(cam, 0, lerp(1.5, 0.92, drop * drop), 3.2), sq = hit ? 1 + 0.12 * Math.exp(-(f - W.cien) / 3) : 1; S.fx("w100", 320, 300, (p) => fxWeight(p, "+100"), c, 0.56 * sq, 0.52 / sq, { emit: 1 }); }
      S.impact(hud(cam, 0, 0.92, 3.22), W.cien, 1.0);
      break;
    }
    case 4: {
      const x = wx4(f);
      G(WAYNE, 1, [x, 1.78, 0], { legs: "walk", phase: f / 7, expr: "whistle", armL: "hang", armR: "reach", facing: 1, look: 1 }, BIG);
      S.fx(`vac|${f % 4}`, 420, 400, (p) => fxVacuum(p, f % 4), [x + 0.62, 1.74, 0.38], 0.8, 0.76, { mirror: true, emit: 0.75, lit: 0.35, shadow: true });
      for (let k = 0; k < 6; k++) { const t0 = 232 + k * 9; S.puffs([wx4(t0) + 0.95, 1.7, 0.2], t0, 0.42); }
      for (let k = 0; k < 5; k++) { const sx = -1.4 + 0.7 * k; if (x + 0.7 > sx + 0.5 && f % 12 < 8) S.fx("flash", 128, 128, fxFlash, [sx + 0.12, 2.44, 0.62 + 0.1 * Math.sin(k)], 0.13, 0.13, { roll: f * 0.1 + k, emit: 2 }); }
      S.notes([x - 0.1, 1.78, 1.86], 2);
      break;
    }
    case 5: {
      G(WAYNE, 1, SEAT, { legs: "sit", expr: f > W.juega ? "smile_closed" : "neutral", armL: "front", armR: "chin", look: f > W.juega ? 0 : 0.5, tilt: 0.03 * Math.sin(f / 10) }, BIG);
      const s = pop(f, W.nunca + 2, 7);
      S.fx("cobweb", 300, 300, fxCobweb, [SEAT[0] - 0.52, SEAT[1] + 0.02, 1.78], 0.44 * s, 0.44 * s, { emit: 0.9 });
      const z = pop(f, W.juega, 7); if (z > 0) S.fx("zzz", 260, 200, fxZzz, [SEAT[0] + 0.36, SEAT[1], 1.82 + 0.003 * (f - W.juega)], 0.4 * z, 0.31 * z);
      break;
    }
    // ------------------------------------------------ the clubhouse bar
    case 6: {
      G(BAR, 20, [0.05, 1.95, 0], { expr: "smile", armL: "front", armR: "front", holdR: "rag", holdL: "glass", look: 0 });
      G(FAN(1), 21, [-0.64, 0.55, 0], { expr: "laugh", armL: "front", armR: "hang", holdL: "beer", look: 0.8 });
      G(FAN(2), 22, [0.66, 0.5, 0], { expr: "grin", armL: "hang", armR: "front", holdR: "beer", look: -0.8 });
      S.icon("cal|2017", 300, 340, (p) => fxCalendar(p, "2017"), cam, 0, 0.82, 0.62, W.febrero - 4);
      break;
    }
    case 8: {
      const up = f >= W.tele;
      G(FB1, 21, [0.42, 0.5, 0], { back: true, armL: up ? "up" : "hang", armR: up ? "up" : "hang" });
      G(FB2, 23, [1.12, 0.6, bob(1, up ? 0.04 : 0, 3)], { back: true, armL: "hang", armR: up ? "up" : "hang" });
      S.icon("globe", 320, 340, (p) => fxGlobe(p, 0), cam, -0.42, 0.62, 0.46, W.medio, 1e9, 3.4, { roll: 0.1 * Math.sin(f / 6) });
      if (up) S.sparkle(hud(cam, -0.42, 0.62, 3.38), 0.36, 4, 0.09);
      break;
    }
    case 11: {
      const u = smooth(ramp(f, W.dia, 742)), p = lerp3([0.4, 0.55, 0], [0, -0.5, 0], u);
      G(BAR, 20, [0.95, 1.95, 0], { expr: "pained", armL: f > W.deja ? "wave" : "front", armR: "front", holdR: "rag", look: -0.6 });
      G(FAN(2), 22, [-0.68, 0.6, 0], { expr: "shock", armL: "hang", armR: "hang", look: 0.8 });
      G(WAYNE_OFF, 1, p, { legs: u < 1 ? "walk" : "stand", phase: f / 9, expr: "pained", armL: "hang", armR: "hang", holdL: "bag", look: 0, facing: 0 }, BIG);
      S.tears([p[0], p[1], 1.52], W.deja - 6);
      break;
    }
    case 13: {
      const s = pop(f, 806, 8);
      G(BAR, 20, [1.0, 1.95, 0], { expr: "stern", armL: "hang", armR: "hang", look: -0.8 });
      G(BOOKIE, 30, [BK[0], BK[1], bob(0, 0.012, 7)], { expr: "grin", armL: f > W.pagaba ? "up" : "front", armR: "front", holdR: "pad", holdL: f > W.pagaba ? "coin" : "pen", look: 0 }, { scale: 0.6 + 0.4 * s });
      if (f >= W.casa) for (let k = 0; k < 7; k++) { const t = ((f - W.casa) / 26 + k * 0.143) % 1, a = k * 2.4; S.fx("coin", 160, 160, fxCoin, [BK[0] + 0.62 * Math.cos(a) * (0.6 + 0.4 * (k % 2)), BK[1] - 0.05 + 0.1 * Math.sin(a), 2.5 - 2.4 * t], 0.13, 0.13, { roll: t * 9 + k, emit: 1 }); }
      break;
    }
    case 14: {
      const up = smooth(ramp(f, W.wayne2 - 4, W.wayne2 + 6)), s = pop(f, W.ocho, 7), D = 2.2;
      if (s > 0) S.fx("slip", 420, 520, (p) => fxSlip(p, "8-1"), hud(cam, 0, lerp(0.14, 0.42, up), D), lerp(0.6, 0.47, up) * s, lerp(0.74, 0.58, up) * s, { roll: 0.04 * Math.sin(f / 6), emit: 1 });
      S.impact(hud(cam, 0, 0.14, D + 0.02), W.ocho, 0.9, "#ffffff");
      S.icon("pieI", 300, 240, (p) => fxPie(p, 0), cam, -0.24, -0.22, 0.26, W.empanada2, 1e9, D);
      S.icon("plus", 160, 160, fxPlus, cam, 0, -0.22, 0.1, W.empanada2 + 10, 1e9, D);
      S.icon("tvI", 300, 260, fxTVIcon, cam, 0.25, -0.22, 0.27, W.tele2, 1e9, D);
      if (f >= W.tele2) S.sparkle(hud(cam, 0, 0.42, D - 0.02), 0.38, 4, 0.07);
      break;
    }
    case 15: {
      const knew = f >= W.sabia;
      G(WAYNE, 1, [0.1, 0.45, 0], { expr: knew ? "grin" : "smile_closed", armL: "hip", armR: "front", holdR: "phone", look: knew ? 0 : 0.4, blink: knew && f < W.sabia + 9 ? 1 : undefined, tilt: knew ? 0.05 : 0 }, BIG);
      S.icon("slipS", 420, 520, (p) => fxSlip(p, "8-1"), cam, 0.3, 0.52, 0.3, W.wayne3, 1e9, 2.4);
      if (knew) S.sparkle([0.1, 0.43, 1.5], 0.45, 3, 0.08);
      break;
    }
    case 19: {
      G(BAR, 20, [0.8, 1.95, 0], { expr: "stern", armL: "hang", armR: "hang", look: -0.8 });
      G(BOOKIE, 30, BK, { expr: "whistle", armL: "hip", armR: "hip", look: Math.sin(f / 9) > 0 ? 1 : -1, tilt: 0.04 * Math.sin(f / 9) });
      S.fx("halo", 240, 90, fxHalo, [BK[0], BK[1] - 0.02, 1.98 + 0.02 * Math.sin(f / 6)], 0.4, 0.15, { emit: 1.4 });
      S.notes([BK[0] + 0.25, BK[1], 1.5], 3);
      S.q([BK[0] + 0.42, BK[1] - 0.02, 1.95], W.ycasa + 26, 0.3);
      break;
    }
    // ------------------------------------------------ the pitch
    case 7: case 18: {
      const win = id === 18, w = win ? 1 : ramp(f, 392, W.arsenal - 4);
      const at: [number, number][] = [[-0.86, -53.7], [0, -53.0], [0.86, -53.7]]   // by the far touchline: the far stand and its fans fill the background;
      at.forEach(([x, y], i) => { const p: V3 = [x, lerp(y - 4.5, y, w), win ? bob(i * 1.7, 0.12, 3.2) : 0];
        G(VIS(i + 1), 50 + i, p, w < 1 ? { legs: "walk", phase: f / 8 + i, expr: "stern", armL: "hang", armR: "hang", facing: 0 } : { expr: win ? "laugh" : "stern", armL: win ? "up" : "hip", armR: win && i !== 1 ? "up" : "hip" }); });
      if (!win) { S.icon("bigcup", 300, 360, fxBigCup, cam, 0, 0.86, 0.6, 394, W.arsenal - 2, 3.2); if (f >= W.arsenal) { S.impact([0, -53.02, 1.3], W.arsenal, 1.6, "#ffffff"); S.sparkle([0, -53.05, 1.25], 1.0, 5, 0.14); } }
      else {
        S.icon("score02", 520, 260, (p) => fxScoreC(p, "0", "2", AMB, RED), cam, 0, 0.9, 0.42, W.arsenal2 + 4, 1e9, 3.2);
        for (let k = 0; k < 16; k++) { const t = ((f - 1118) / 30 + hs(k, 2)) % 1; S.fx(`conf|${k % 5}`, 64, 64, (p) => fxConfetti(p, CONF[k % 5]), [-1.2 + 2.4 * hs(k, 5) + 0.15 * Math.sin(t * 9 + k), -52.6 - hs(k, 7), 2.8 - 2.8 * t], 0.1, 0.1, { roll: t * 12 + k, emit: 1 }); }
      }
      break;
    }
    case 9: {
      const n = f < W.yano + 3 ? 0 : f < W.yano + 8 ? 1 : f < W.yano + 13 ? 2 : 3, sly = f >= W.cambios + 4;
      G(WAYNE, 1, SEAT, { legs: "sit", expr: sly ? "lick" : "neutral", armL: "front", armR: sly ? "front" : "chin", look: sly ? 0 : f % 40 < 20 ? 0.8 : -0.8 }, BIG);
      S.icon("min82", 420, 240, (p) => fxMinute(p, "82'"), cam, 0, 0.84, 0.4, W.minuto, W.yano);
      S.icon(`subs|${n}`, 420, 200, (p) => fxSubs(p, n), cam, 0, 0.84, 0.36, W.yano);
      break;
    }
    case 10: {
      const out = f >= W.empanada - 6, eat = f >= W.come, live = f >= W.directo, bite = !eat ? 0 : f < W.come + 14 ? 1 : 2;
      G(WAYNE, 1, SEAT, { legs: "sit", expr: !out ? "lick" : !eat ? "grin" : chew ? "grin" : "smile_closed", armL: "front", armR: !out ? "low" : !eat ? "wave" : EAT, holdR: !out ? undefined : bite === 0 ? "pie" : bite === 1 ? "pie1" : "pie2", look: !out ? -0.6 : 0, tilt: !out ? -0.05 : 0 }, BIG);
      if (out && !eat) { S.impact([SEAT[0] - 0.42, SEAT[1] - 0.04, 1.52], W.empanada - 4, 0.8); S.sparkle([SEAT[0] - 0.42, SEAT[1] - 0.05, 1.5], 0.3, 4, 0.09); }
      for (const t0 of [W.come, W.come + 14, W.come + 30]) { const t = (f - t0) / 12; if (t >= 0 && t < 1) S.fx(`crumbs|${Math.round(t * 12)}`, 300, 300, (p) => fxCrumbs(p, Math.round(t * 12) / 12), [SEAT[0] + 0.27, SEAT[1] - 0.06, 1.02], 0.4, 0.4, { emit: 1 }); }
      if (live) { const D = 2.0, sx = 0.38, top = 0.72, bot = -0.58; let r = 0;
        for (const [dx, dy] of [[-sx, top], [sx, top], [sx, bot], [-sx, bot]] as [number, number][]) { S.fx("corner", 200, 200, fxCorner, hud(cam, dx, dy, D), 0.14, 0.14, { roll: r, emit: 1 }); r -= Math.PI / 2; }
        S.fx(`rec|${f % 16 < 10 ? 1 : 0}`, 200, 200, (p) => fxRec(p, f % 16 < 10), hud(cam, -sx + 0.2, top - 0.02, D), 0.1, 0.1, { emit: 1.5 }); }
      break;
    }
    case 12: {
      S.pie(2, PIE, -1.08, 1.5);   // the bite faces the camera
      S.q([PIE[0] + 0.02, PIE[1] - 0.02, 0.83], W.por, 0.2);
      if (f >= W.por) S.sparkle([PIE[0], PIE[1] - 0.12, 0.62], 0.3, 3, 0.06);
      break;
    }
    case 20: {
      const on = f >= W.camiseta, sad = f >= W.noche;
      ([[-0.66, 1.75, 3], [0, 1.4, 4], [0.66, 1.75, 5]] as [number, number, number][]).forEach(([x, y, i], k) => {
        G(NONUM(SUB(i)), 10 + i, [x, y, 0], { expr: sad ? "pained" : on ? "shock" : k === 1 ? "grin" : "smile", armL: sad ? "chin" : "hip", armR: on && !sad ? "up" : "hip", look: 0 });
        const s = pop(f, W.camiseta + k * 3, 6); if (s > 0) S.fx("chip", 200, 200, fxChip, [x, y - 0.03, 1.0], 0.17 * s, 0.17 * s, { emit: 1 });
        if (on && f < W.camiseta + 24) S.sparkle([x, y - 0.04, 1.0], 0.2, 3, 0.06); });
      S.impact([0, 1.36, 1.0], W.camiseta, 0.7, "#ffffff");
      break;
    }
    // ------------------------------------------------ the hearing
    case 16: {
      const pt = f >= W.manipulado;
      G(JUDGE2, 41, [-0.74, 1.95, 0.27], { legs: "sit", expr: "stern", armL: "front", armR: "front", look: 0.3 });
      G(JUDGE3, 42, [0.74, 1.95, 0.27], { legs: "sit", expr: "stern", armL: "front", armR: "front", holdR: "pen", look: -0.3 });
      G(JUDGE1, 40, [0, 1.95, 0.27], { legs: "sit", expr: "stern", armL: "front", armR: pt ? "point" : "front", look: 0 });
      S.icon("slipX", 420, 520, (p) => fxSlip(p, "8-1", true), cam, 0, 0.94, 0.56, W.apuesta - 6, 1e9, 3.4);
      break;
    }
    case 17: {
      const hit = f >= W.multa;
      G(JUDGE1, 40, [0, 1.95, 0.27], { legs: "sit", expr: "stern", armL: "front", armR: hit && f < W.multa + 5 ? "front" : "up", holdR: "gavel", look: 0 });
      S.impact([0.3, 1.15, 0.9], W.multa, 0.45);
      S.icon("tag375", 560, 300, (p) => fxTag(p, "375 £"), cam, 0, 0.66, 0.3, W.multa, W.meses, 2.6);
      const n = f < W.meses + 4 ? 0 : f < W.meses + 8 ? 1 : 2;
      S.icon(`months|${n}`, 520, 320, (p) => fxMonths(p, n), cam, 0, 0.66, 0.36, W.meses, W.futbol, 2.6);
      S.icon("ballban", 360, 360, fxBallBan, cam, 0, 0.66, 0.42, W.futbol, 1e9, 2.6);
      break;
    }
    default: { // 21: away along the touchline, munching
      const x = wx21(f), stop = f >= W.perdio + 6, big = f >= W.merendar, bite = f < W.nunca2 ? 0 : f < W.merendar ? 1 : 2;
      G(WAYNE_OFF, 1, [x, 1.4, 0], stop ? { expr: big ? (chew ? "grin" : "smile_closed") : "smile", armL: "hang", armR: big ? EAT : "front", holdL: "bag", holdR: bite === 0 ? "pie" : bite === 1 ? "pie1" : "pie2", look: 0, facing: 0 }
        : { legs: "walk", phase: f / 8, expr: chew ? "smile_closed" : "smile", armL: "hang", armR: f > W.nunca2 - 6 && f < W.nunca2 + 12 ? EAT : "front", holdL: "bag", holdR: bite === 0 ? "pie" : "pie1", facing: -1, look: -1 }, BIG);
      for (const t0 of [W.nunca2, W.merendar + 2]) { const t = (f - t0) / 12; if (t >= 0 && t < 1) S.fx(`crumbs|${Math.round(t * 12)}`, 300, 300, (p) => fxCrumbs(p, Math.round(t * 12) / 12), [x - 0.1, 1.18, 0.98], 0.36, 0.36, { emit: 1 }); }
      if (big) S.sparkle([x, 1.38, 1.5], 0.45, 4, 0.08);
      break;
    }
  }
  return { cam, cards: S.cards, crowd: S.crowd, props: S.props, lights: S.lights, hide: S.hide };
};
