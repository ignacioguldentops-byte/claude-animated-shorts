// Staging of the goat reel: for shot id at frame f, the doodle cards (figures + gags) and the per-frame set controls.
// Pure function of (id, f).
import { Pen, figure, Char, Pose, fxPuff, fxStars, fxNote } from "./toon";
import { fxQ, fxFlash, fxConfetti } from "./props";
import { fxDust, fxBang, fxZzz } from "./fx2";
import { fxImpact } from "./fx3";
import { fxBigCup, fxCalendar, fxStink, fxSkull } from "./fx4";
import { fxBolt } from "./fx2";
import { fxGrawlix } from "./fx3";
import { fxFly, fxTumble } from "./props";
import { fxCobweb, fxTear, fxScoreC, fxHalo } from "./fx5";
import { fxGoat, Goat, fxTicket, fxStorm, fxYears, fxTelegram, fxBaseball, fxBanCup, fxGoatSign, fxPhew, fxPodium } from "./fx6";
import { BILLY, BILLY_OUT, BILLY2, USHER, CUB, FAN45, FAN16, EXEC, OLD, ROYAL, RED } from "./cast";
import { V3, W, ramp, lerp, lerp3, smooth, clamp01, camAt, Cam, GATE, ROW, HOME, BK, BAR, SIGN, px15 } from "./story";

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

export const stage = (id: number, f: number): Frame => {
  const S = new Stager(); S.f = f; const cam = camAt(id, f);
  const G = (ch: Char, seed: number, pos: V3, pose: Pose = {}, o: Parameters<Stager["fig"]>[4] = {}) => S.fig(ch, seed, pos, pose, o);
  const bob = (k: number, a = 0.02, sp = 5) => a * Math.abs(Math.sin(f / sp + k));
  const chew = Math.floor(f / 5) % 2, wk = (k = 0) => ((Math.floor(f / 2) + k) % 12) * (Math.PI / 6);
  /** Murphy: (x, y) = centre of the card on the ground; she faces +x unless mirrored (her head is 0.25 * size ahead) */
  const goat = (at: [number, number], o: Goat, size = 1.05, mirror = false, z = 0) => { const h = (size * 540) / 560;
    S.fx(`goat|${JSON.stringify(o)}`, 560, 540, (p) => fxGoat(p, o), [at[0], at[1], z + h * (0.5 - 20 / 540)], size, h, { mirror, emit: 0.75, lit: 0.35, shadow: true }); };
  const stink = (c: V3, size = 0.5) => S.fx(`stink|${f % 12}`, 300, 300, (p) => fxStink(p, (f % 12) / 12), c, size, size, { emit: 1 });
  const flies = (c: V3, n = 2, r = 0.42) => { for (let k = 0; k < n; k++) { const a = f * 0.21 + k * 2.6; S.fx(`fly|${f % 2}`, 120, 100, (p) => fxFly(p, f % 2), [c[0] + r * Math.cos(a), c[1], c[2] + 0.5 * r * Math.sin(a * 1.3)], 0.11, 0.09, { emit: 1, mirror: Math.sin(a) > 0 }); } };
  const bolts = (a: number, dxs: number[], dy: number, D: number, h = 0.62) => { if (f < a) return; dxs.forEach((dx, k) => { if ((f + k * 3) % 7 < 4) S.fx(`bolt|${(Math.floor(f / 3) + k) % 4}`, 200, 400, (p) => fxBolt(p, (Math.floor(f / 3) + k) % 4), hud(cam, dx, dy, D), h / 2, h, { emit: 2.2 }); }); };
  const confetti = (y: number, f0: number, n = 16, top = 2.8) => { for (let k = 0; k < n; k++) { const t = ((f - f0) / 30 + hs(k, 2)) % 1; S.fx(`conf|${k % 5}`, 64, 64, (p) => fxConfetti(p, CONF[k % 5]), [-1.3 + 2.6 * hs(k, 5) + 0.15 * Math.sin(t * 9 + k), y - hs(k, 7), top - top * t], 0.1, 0.1, { roll: t * 12 + k, emit: 1 }); } };
  const PL: [number, number][] = [[-0.72, HOME[1] - 0.35], [0, HOME[1] + 0.2], [0.72, HOME[1] - 0.35]];
  const SHRUG: [number, number, number] = [54, 6, 8];
  switch (id) {
    // ------------------------------------------------ the gate
    case 1: {
      const out = f >= W.echas;
      G(USHER, 2, [0.62, 2.3, 0], { expr: "stern", armL: out ? "point" : "hip", armR: "hip", look: -0.6 });
      G(BILLY_OUT, 1, [-0.45, 2.0, 0], { expr: out ? "shock" : "smile", armL: "hang", armR: "hang", look: 0.6, sweat: out ? 1 : 0 });
      goat([0.1, 0.95], { chew, eyes: !out ? "open" : f < W.cabra0 ? "shock" : "sad", mouth: out ? "sad" : "chew", blanket: true, ticket: true }, 1.15);
      S.bang([0.62, 2.28, 2.12], W.echas, 0.34);
      S.impact([0.38, 0.93, 0.95], W.cabra0, 1.0, "#ffffff");
      if (f >= W.cabra0 + 2 && f < W.estadio0 + 8) S.sparkle([0.38, 0.9, 0.85], 0.5, 4, 0.1);
      break;
    }
    case 8: {
      G(USHER, 2, [0.12, 2.7, 0], { expr: "stern", armL: "hip", armR: "hip", look: 0 });
      G(BILLY_OUT, 1, [-0.55, 1.0, 0], { expr: "nervous", armL: SHRUG, armR: SHRUG, look: 0.3 });
      goat([0.52, 0.8], { chew, blanket: true, ticket: true }, 1.05, true);
      S.q([-0.55, 0.98, 2.25], W.motivo, 0.36);
      break;
    }
    case 9: {
      const hit = f >= W.apesta;
      G(USHER, 2, [1.15, 1.9, 0], { expr: "pained", armL: "hip", armR: "mouth", look: -0.8 });
      goat([0.65, 0.8], { chew, eyes: hit ? "smug" : "open", blanket: true }, 1.05, true);
      stink([0.42, 0.78, 1.3], 0.6); flies([0.5, 0.76, 1.0], 3, 0.5);
      for (let k = 0; k < 3; k++) { const t = ((f - 581) / 20 + k / 3) % 1; S.fx("phew", 240, 200, fxPhew, [0.3 + 0.42 * k - 0.1 * t, 0.74, 0.5 + 0.9 * t], 0.24 * (0.6 + t), 0.2 * (0.6 + t), { emit: 1 }); }
      S.impact([0.4, 0.76, 0.8], W.apesta, 1.1, "#b7e36a");
      break;
    }
    case 10: {
      const bl = f % 34 < 3;
      goat([0.1, 0.8], { chew: Math.floor(f / 9) % 2, eyes: bl ? "closed" : "open", look: f > W.poreso ? 0 : Math.sin(f / 14) > 0 ? 1 : -1, blanket: true }, 1.1);
      flies([0.4, 0.78, 1.15], 1, 0.3);
      S.q([0.42, 0.78, 1.5], W.poreso, 0.36);
      break;
    }
    case 11: {
      const mad = f >= W.furioso, curse = f >= W.maldicion;
      G(BILLY_OUT, 1, [-0.4, 1.0, mad && !curse ? bob(0, 0.03, 2.5) : 0], { expr: mad ? "stern" : "pained", armL: curse ? "up" : mad ? "hip" : "hang", armR: mad ? "up" : "hang", look: 0, sweat: mad ? 1 : 0 });
      goat([0.6, 0.8], { chew, eyes: curse ? "smug" : "sad", mouth: curse ? "bleat" : "chew", blanket: true }, 0.9, true);
      S.icon(`grawlix|${Math.floor(f / 4) % 3}`, 520, 350, (p) => fxGrawlix(p, Math.floor(f / 4) % 3), cam, 0.34, 0.86, 0.42, W.furioso, W.maldicion, 3.0);
      if (curse) { const s = pop(f, W.maldicion, 6); S.fx(`storm|${f % 5}`, 620, 420, (p) => fxStorm(p, f % 5), hud(cam, 0, 0.95, 3.2), 1.05 * s, 0.71 * s, { emit: 1 }); }
      bolts(W.maldicion + 3, [-0.55, 0.5], 0.35, 3.1);
      S.impact(hud(cam, 0, 0.95, 3.22), W.maldicion, 1.3, "#ffffff");
      break;
    }
    case 21: {
      goat([0.1, 0.9], { chew: 0, eyes: "sad", mouth: "sad", blanket: true, ticket: true }, 1.1);
      S.tears([0.38, 0.9, 0.86], W.novio);
      G(USHER, 2, [-0.75, 2.7, 0], { expr: "stern", armL: "hip", armR: "hip", look: 0.4 });
      break;
    }
    case 6: {
      const buy = f >= W.dos, his = f >= W.unael, hers = f >= W.cabra2, fly = smooth(ramp(f, W.otra, W.cabra2));
      G(BILLY_OUT, 1, [-0.62, 1.0, 0], { expr: buy ? "grin" : "smile", armL: buy && !his ? "up" : "hip", armR: his ? "hang" : "hip", look: his ? 0.5 : 0 });
      goat([0.45, 0.8], { chew, eyes: hers ? "happy" : "open", mouth: hers ? "smile" : "chew", blanket: true, ticket: hers }, 1.05, true);
      const tk = (key: string, at: V3, roll: number, s = 1) => S.fx(key, 300, 180, (p) => fxTicket(p), at, 0.36 * s, 0.216 * s, { roll, emit: 1 });
      if (buy) { const s = pop(f, W.dos, 6);
        tk("ticket", [-0.72, 0.96, 2.38], 0.22, s);
        if (!hers) tk("ticket", lerp3([-0.42, 0.95, 2.36], [0.18, 0.74, 1.35 + 0.5 * Math.sin(fly * Math.PI)], fly), -0.2 + fly * 6.28, s); }
      if (his && f < W.unael + 16) S.sparkle([-0.72, 0.94, 2.38], 0.3, 3, 0.08);
      S.impact([0.19, 0.76, 0.82], W.cabra2, 0.8, "#ffffff");
      if (hers) S.sparkle([0.19, 0.76, 0.85], 0.45, 4, 0.09);
      break;
    }
    // ------------------------------------------------ the box seats
    case 7: {
      const out = f >= W.echan, ux = lerp(2.4, 0.65, smooth(ramp(f, W.echan - 8, W.echan + 2)));
      S.hide = [0, 61.6, 1.4];
      G(BILLY_OUT, 1, [-0.7, ROW[1], ROW[2]], { legs: "sit", expr: out ? "shock" : "grin", armL: "front", armR: "front", look: out ? 0.8 : 0, sweat: out ? 1 : 0 });
      goat([0.0, 60.42], { chew, eyes: out ? "shock" : "happy", blanket: true }, 1.0, true);
      stink([-0.05, 60.4, 1.25], 0.5); flies([-0.08, 60.38, 1.0], 2, 0.45);
      if (f >= W.echan - 8) G(USHER, 2, [ux, 60.75, 0], f < W.echan + 2 ? { legs: "walk", phase: f / 5, expr: "stern", facing: -1, armL: "hang", armR: "hang" } : { expr: "stern", armL: "point", armR: "hip", look: -0.8 });
      S.bang([0.65, 60.73, 2.12], W.echan + 2, 0.34);
      S.impact([0.35, 60.7, 1.5], W.echan + 2, 0.8, "#ffffff");
      break;
    }
    case 17: {
      const old = f >= W.setenta2, glad = f >= W.despues;
      S.hide = [0, 61.6, 1.4];
      ([[-1.1, 2], [1.1, 3]] as [number, number][]).forEach(([x, i]) => G(FAN16(i), 30 + i, [x, ROW[1], ROW[2]], { legs: "sit", expr: glad ? "grin" : "neutral", armL: "front", armR: "front", look: x < 0 ? 0.4 : -0.4 }));
      G(OLD, 40, [0, ROW[1], ROW[2]], { legs: "sit", expr: glad ? "relief_open" : "neutral", armL: "front", armR: "front", holdR: "cane", look: 0, tilt: glad ? 0 : 0.03 * Math.sin(f / 9) });
      S.icon("cal|2016", 300, 340, (p) => fxCalendar(p, "2016"), cam, 0, 0.8, 0.6, W.dosmil - 4, W.setenta2, 3.2);
      if (old) { const s = pop(f, W.setenta2 + 2, 6);
        S.fx("cobweb", 300, 300, fxCobweb, [-0.36, ROW[1] - 0.04, 1.6], 0.36 * s, 0.36 * s, { emit: 0.9 });
        S.icon("y71", 340, 380, (p) => fxYears(p, "71", "AÑOS"), cam, 0.2, 0.52, 0.28, W.setenta2 + 2, 1e9, 1.9); }
      if (glad) S.sparkle([0, ROW[1] - 0.06, 1.45], 0.4, 3, 0.07);
      break;
    }
    // ------------------------------------------------ the field
    case 2: {
      const hit = f >= W.caen + 4, bad = f >= W.mala, drop = ramp(f, W.caen, W.caen + 5);
      PL.forEach(([x, y], i) => G(CUB(i + 1), 50 + i, [x, y, 0], { expr: !hit ? "smile" : bad ? "pained" : "shock", armL: bad ? "chin" : "hip", armR: "hip", look: 0, sweat: hit ? 1 : 0 }));
      if (f >= W.caen) S.fx(`storm|${f % 5}`, 620, 420, (p) => fxStorm(p, f % 5), hud(cam, 0, lerp(1.9, 0.94, drop * drop), 3.5), 1.5, 1.02, { emit: 1 });
      S.icon("y71", 340, 380, (p) => fxYears(p, "71", "AÑOS"), cam, 0, 0.98, 0.56, W.setenta, 1e9, 3.1);
      S.impact(hud(cam, 0, 0.98, 3.12), W.setenta, 1.2, "#ffffff");
      bolts(W.mala, [-0.62, 0.62], 0.42, 3.3);
      break;
    }
    case 5: {
      const win = f >= W.ganando;
      S.crowd = f >= W.van ? 1 : 0;
      PL.forEach(([x, y], i) => G(CUB(i + 1), 50 + i, [x, y, win ? bob(i * 1.7, 0.1, 3.2) : 0], { expr: win ? "laugh" : i === 1 ? "grin" : "smile", armL: win ? "up" : "hip", armR: win && i !== 1 ? "up" : "hip", look: 0 }));
      S.icon("ball", 200, 200, fxBaseball, cam, 0, 0.9, 0.42, W.cabs, W.final, 3.2, { roll: f * 0.12 });
      S.icon("bigcup", 300, 360, fxBigCup, cam, 0, 0.9, 0.6, W.final, W.van - 2, 3.2);
      S.icon("score21", 520, 260, (p) => fxScoreC(p, "2", "1", ROYAL, RED), cam, 0, 0.92, 0.42, W.van, 1e9, 3.2);
      S.impact(hud(cam, 0, 0.92, 3.22), W.ganando, 1.1, "#ffffff");
      if (win) S.sparkle([0, HOME[1] + 0.15, 1.3], 1.0, 5, 0.13);
      break;
    }
    case 12: {
      const no = f >= W.no;
      PL.forEach(([x, y], i) => G(CUB(i + 1), 50 + i, [x, y, 0], { expr: "shock", armL: no ? "chin" : "hang", armR: "hang", look: 0, sweat: 1 }));
      S.fx(`storm|${f % 5}`, 620, 420, (p) => fxStorm(p, f % 5), hud(cam, 0, 1.0, 3.5), 1.5, 1.02, { emit: 1 });
      S.icon("bancup", 360, 360, fxBanCup, cam, 0, 0.98, 0.6, W.no, 1e9, 3.1);
      S.impact(hud(cam, 0, 0.98, 3.12), W.ganar, 1.2, "#ffffff");
      bolts(788, [-0.62, 0.62], 0.4, 3.3);
      break;
    }
    case 13: {
      PL.forEach(([x, y], i) => { G(CUB(i + 1), 50 + i, [x, y, 0], { expr: "pained", armL: i === 1 ? "chin" : "hang", armR: "hang", look: 0, tilt: 0.03 * Math.sin(f / 7 + i) }); S.tears([x, y, 1.52], 838 + i * 3); });
      S.icon("score34", 520, 260, (p) => fxScoreC(p, "3", "4", ROYAL, RED), cam, 0, 0.88, 0.42, W.pierden - 2, 1e9, 3.0);
      S.impact(hud(cam, 0, 0.88, 3.02), W.pierden + 2, 1.0, "#ffffff");
      break;
    }
    case 15: {
      const x = px15(f), pray = f >= W.prueba;
      ([[-0.75, 4], [0.6, 5]] as [number, number][]).forEach(([px, i]) => G(CUB(i), 50 + i, [px, HOME[1] + 1.8, 0], { expr: pray ? "nervous" : "neutral", armL: pray ? "pray" : "hang", armR: pray ? "pray" : "hang", look: 0 }));
      G(EXEC, 60, [x + 0.9, HOME[1] - 0.5, 0], { legs: "walk", phase: f / 7, expr: "grin", armL: "hang", armR: "hip", facing: 1, look: 1 });
      for (let k = 0; k < 2; k++) goat([x - 0.9 * k, HOME[1] - 0.6 - 0.1 * k], { walk: wk(k * 5), eyes: "happy", mouth: "smile", garland: true }, 0.9);
      if (f >= W.cabras) S.sparkle([x - 0.3, HOME[1] - 0.7, 1.0], 0.8, 4, 0.09);
      break;
    }
    case 16: {
      const no = f >= W.nada, tx = lerp(-1.9, 1.9, ramp(f, 1086, 1112));
      PL.forEach(([x, y], i) => G(CUB(i + 1), 50 + i, [x, y, 0], { expr: no ? "pained" : "neutral", armL: no ? "chin" : "hang", armR: "hang", look: 0 }));
      S.fx(`tumble|${f % 12}`, 200, 200, (p) => fxTumble(p, f * 0.5), [tx, HOME[1] - 0.9, 0.24 + 0.06 * Math.abs(Math.sin(f / 3))], 0.44, 0.44, { emit: 0.9, shadow: true });
      S.icon("bigcup", 300, 360, fxBigCup, cam, 0, 0.86, 0.56, 1086, 1e9, 3.0);
      S.fx("cobweb", 300, 300, fxCobweb, hud(cam, -0.2, 0.98, 2.98), 0.3, 0.3, { emit: 0.9 });
      S.impact(hud(cam, 0, 0.86, 3.02), W.nada, 1.0, "#ffffff");
      break;
    }
    case 18: {
      S.crowd = 1;
      PL.forEach(([x, y], i) => G(CUB(i + 1), 50 + i, [x, y, bob(i * 1.7, 0.14, 3)], { expr: "laugh", armL: "up", armR: "up", holdR: i === 1 ? "trophy" : undefined, look: 0 }));
      confetti(HOME[1] + 0.5, 1194, 18);
      S.impact([0, HOME[1] + 0.1, 2.2], W.campeones, 1.6, "#ffffff");
      S.sparkle([0, HOME[1] + 0.15, 1.6], 1.0, 5, 0.14);
      break;
    }
    case 22: {
      const star = f >= W.famosa, bow = f >= W.jugadores;
      S.crowd = 1;
      G(CUB(1), 50, [-0.84, HOME[1] + 0.45, bow ? bob(0, 0.08, 3) : 0], { expr: bow ? "laugh" : "grin", armL: "hip", armR: "front", holdR: "camera", look: 0.8 });
      G(CUB(3), 52, [0.82, HOME[1] + 0.45, bow ? bob(1.6, 0.08, 3) : 0], { expr: bow ? "laugh" : "smile", armL: bow ? "up" : "front", armR: "front", holdL: "pad", holdR: "pen", look: -0.8 });
      S.fx("podium", 440, 300, fxPodium, [-0.08, HOME[1], 0.27], 0.82, 0.56, { emit: 0.8, lit: 0.3, shadow: true });
      goat([-0.06, HOME[1] - 0.03], { chew, eyes: "smug", blanket: true, crown: star, shades: bow }, 1.15, false, 0.5);
      S.impact([0.22, HOME[1] - 0.06, 1.7], W.famosa, 1.0, "#ffffff");
      if (star) { S.sparkle([0.12, HOME[1] - 0.08, 1.2], 0.75, 5, 0.11); confetti(HOME[1] + 0.4, W.famosa, 14, 2.6); }
      if (f >= W.acabo) for (let k = 0; k < 2; k++) if ((f + k * 5) % 11 < 3) S.fx("flash", 128, 128, fxFlash, [k ? 0.68 : -0.7, HOME[1] + 0.3, 1.42], 0.3, 0.3, { emit: 2.5, roll: f * 0.2 });
      break;
    }
    // ------------------------------------------------ the tavern
    case 3: {
      G(BILLY, 1, BAR, { expr: "smile", armL: "front", armR: "front", holdR: "rag", holdL: "glass", look: 0 });
      G(FAN45(1), 21, [-0.64, 0.55, 0], { expr: "laugh", armL: "front", armR: "hang", holdL: "beer", look: 0.8 });
      G(FAN45(2), 22, [0.66, 0.5, 0], { expr: "grin", armL: "hang", armR: "front", holdR: "beer", look: -0.8 });
      S.icon("cal|1945", 300, 340, (p) => fxCalendar(p, "1945"), cam, 0, 0.82, 0.62, W.ano45 - 4);
      break;
    }
    case 4: {
      const in_ = smooth(ramp(f, W.taberna + 4, W.cabra1)), gx = lerp(1.8, 0.5, in_), named = f >= W.murphy;
      G(BILLY, 1, [-0.42, 0.45, 0], { expr: named ? "laugh" : "grin", armL: "hip", armR: f >= W.cabra1 ? "point" : f > W.billy && f < W.billy + 20 ? "wave" : "hip", look: f >= W.cabra1 ? 0.6 : 0 });
      if (f >= W.taberna + 4) goat([gx, 0.35], in_ < 1 ? { walk: wk(), blanket: true } : { chew, eyes: named ? "happy" : "open", mouth: named ? "bleat" : "chew", blanket: true }, 0.95, true);
      S.impact([0.26, 0.32, 0.75], W.murphy, 0.9, "#ffffff");
      if (named) S.sparkle([0.26, 0.3, 0.75], 0.5, 4, 0.09);
      break;
    }
    case 14: {
      const n = f < W.telegrama ? 0 : f < W.dueno ? 1 : f < W.quien ? 2 : 3, ha = f >= W.apesta2;
      G(BILLY, 1, [-0.45, 0.45, ha ? bob(0, 0.03, 3) : 0], { expr: ha ? "laugh" : "grin", armL: "front", armR: "front", holdL: "pad", holdR: "pen", look: ha ? 0 : -0.3 });
      goat([0.5, 0.35], { chew, eyes: ha ? "happy" : "smug", mouth: f >= W.ahora ? "bleat" : "chew", blanket: true }, 0.95, true);
      S.icon(`tgram|${n}`, 460, 320, (p) => fxTelegram(p, n / 3), cam, 0.12, 0.66, 0.42, W.manda, 1e9, 2.4);
      if (ha) { stink(hud(cam, 0.12, 0.94, 2.38), 0.26); S.sparkle(hud(cam, 0.12, 0.66, 2.38), 0.4, 3, 0.07); }
      S.impact(hud(cam, 0.28, 0.58, 2.38), W.quien, 0.6, "#ffffff");
      break;
    }
    case 19: {
      const open = f >= W.sigue;
      G(BILLY2, 3, BAR, { expr: open ? "laugh" : "smile", armL: "front", armR: open ? "wave" : "front", holdL: "glass", look: 0 });
      ([[-0.95, 0.7, 1], [-0.6, 0.38, 2], [0.66, 0.38, 3], [0.98, 0.7, 4]] as [number, number, number][]).forEach(([x, y, i], k) =>
        G(FAN16(i), 30 + i, [x, y, open ? bob(k * 1.3, 0.05, 3.5) : 0], x < 0 ? { expr: open ? "laugh" : "smile", armL: "hang", armR: open ? "up" : "front", holdR: "beer", look: 0.5 } : { expr: open ? "laugh" : "smile", armR: "hang", armL: open ? "up" : "front", holdL: "beer", look: -0.5 }));
      if (f < W.sigue) S.q([0.05, 0.4, 2.3], W.ytaberna, 0.36);
      if (open) { S.sparkle([0, 0.4, 1.9], 1.0, 5, 0.1); S.notes([-0.9, 0.5, 2.0], 3); }
      break;
    }
    default: { // 20: the sign
      const s = pop(f, W.cabra3, 6);
      if (s > 0) S.fx("goatsign", 360, 300, fxGoatSign, [SIGN[0], SIGN[1] - 0.03, SIGN[2]], 0.6 * s, 0.5 * s, { mode: "wall", yaw: 0, emit: 0.9 });
      S.impact([SIGN[0], SIGN[1] - 0.06, SIGN[2]], W.cabra3, 1.0, "#ffffff");
      if (f >= W.cabra3) S.sparkle([SIGN[0], SIGN[1] - 0.08, SIGN[2]], 0.55, 5, 0.08);
      break;
    }
  }
  void fxSkull; void fxHalo; void fxTear; void BK; void clamp01; void GATE;
  return { cam, cards: S.cards, crowd: S.crowd, props: S.props, lights: S.lights, hide: S.hide };
};
