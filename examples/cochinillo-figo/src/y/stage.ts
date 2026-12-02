// Staging of the cochinillo reel: for shot id at frame f, the doodle cards (figures + gags) and the per-frame set
// controls that Blender applies (crowd state, props, flicker lights). Pure function of (id, f).
import { Pen, figure, Char, Pose, fxPuff, fxStars, fxNote } from "./toon";
import { fxQ, fxFlash, fxBall, fxClock, fxCoin, fxCoinPile } from "./props";
import { fxDust, fxBang } from "./fx2";
import { fxPigHead, fxPigTray, fxPadlock, fxStadiumLock, fxLighter, fxMobile, fxBilliard, fxWhisky, fxGrawlix, fxMoneyBag, fxPapers, fxFine, fxTVMatch, fxImpact, fxKit, fxHeart, fxPeep } from "./fx3";
import { MANOLO, FIGO, WHITE, HOME, REF, OFFICIAL, LAWYER, cule } from "./cast";
import { V3, W, ramp, lerp, lerp3, smooth, clamp01, camAt, Cam, HEAD, TRAY, MANOLO_P } from "./story";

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
/** pop-in scale 0..1 with overshoot, starting at frame a */
const pop = (f: number, a: number, d = 7) => (f < a ? 0 : outB((f - a) / d));
const norm = (v: V3): V3 => { const l = Math.hypot(v[0], v[1], v[2]) || 1; return [v[0] / l, v[1] / l, v[2] / l]; };
/** a point in front of the camera: D metres ahead, dx to the right, dy up (for gag cards that float over the scene) */
const hud = (cam: Cam, dx: number, dy: number, D: number): V3 => {
  const fw = norm([cam.look[0] - cam.pos[0], cam.look[1] - cam.pos[1], cam.look[2] - cam.pos[2]]);
  const r = norm([fw[1], -fw[0], 0]); const u: V3 = [r[1] * fw[2] - r[2] * fw[1], r[2] * fw[0] - r[0] * fw[2], r[0] * fw[1] - r[1] * fw[0]];
  return [cam.pos[0] + fw[0] * D + r[0] * dx + u[0] * dy, cam.pos[1] + fw[1] * D + r[1] * dx + u[1] * dy, cam.pos[2] + fw[2] * D + r[2] * dx + u[2] * dy];
};
const CCX = 22, CCY = 22; // centre of the stand arc (stadium.py)

export class Stager {
  cards: Card[] = []; f = 0; lights: Light[] = []; props: Record<string, number> = {}; crowd = 0; hide?: [number, number, number];
  fig(ch: Char, seed: number, pos: V3, pose: Pose = {}, o: { scale?: number; roll?: number; mirror?: boolean } = {}) {
    let ck = CKEY.get(ch); if (!ck) { ck = JSON.stringify(ch); CKEY.set(ch, ck); }
    const full: Pose = { blink: lidAt(this.f, seed), ...pose, seed };
    const s = o.scale ?? 1;
    this.cards.push({ key: `G|${ck}|${fkey(full)}`, draw: (p) => figure(p, ch, full), cw: 600, ch: 1000, kind: "fig", x: pos[0], y: pos[1], z: pos[2],
      w: 600 * SU * s, h: 1000 * SU * s, mode: "bill", roll: o.roll, mirror: o.mirror, shadow: true });
  }
  fx(key: string, cw: number, ch: number, draw: (p: Pen) => void, pos: V3, w: number, h: number, o: Partial<Card> = {}) {
    this.cards.push({ key, draw, cw, ch, kind: "fx", x: pos[0], y: pos[1], z: pos[2], w, h, mode: "bill", emit: 1, shadow: false, ...o });
  }
  q(pos: V3, a: number, size = 0.32) { const s = pop(this.f, a); if (s > 0) this.fx("q", 200, 260, fxQ, pos, size * 0.77 * s, size * s, { roll: -0.12 }); }
  bang(pos: V3, a: number, size = 0.4) { const s = pop(this.f, a); if (s > 0) this.fx("bang", 120, 260, fxBang, pos, size * 0.46 * s, size * s, { roll: 0.1 }); }
  sparkle(c: V3, r: number, n = 4, size = 0.16) { const f = this.f;
    for (let k = 0; k < n; k++) if ((f + k * 3) % 10 < 6) this.fx("flash", 128, 128, fxFlash, [c[0] + r * Math.cos(k * 1.7 + f * 0.1), c[1], c[2] + r * Math.sin(k * 2.3 + f * 0.13)], size, size, { roll: f * 0.1 + k, emit: 2 }); }
  stars(c: V3, a: number, size = 0.8) { const t = (this.f - a) / 24; if (t >= 0 && t < 1) this.fx(`stars|${Math.round(t * 24)}`, 420, 220, (p) => fxStars(p, t), c, size, size * 0.52); }
  dust(c: V3, a: number, size = 2.2) { const t = (this.f - a) / 22; if (t >= 0 && t < 1) this.fx(`dust|${Math.round(t * 22)}`, 400, 240, (p) => fxDust(p, t), [c[0], c[1], c[2] + size * 0.2], size, size * 0.6, { emit: 0.9 }); }
  puffs(c: V3, a: number, size = 0.7) { const t = (this.f - a) / 18; if (t >= 0 && t < 1) this.fx(`puff|${Math.round(t * 18)}`, 300, 260, (p) => fxPuff(p, t), c, size, size * 0.87, { emit: 0.9 }); }
  impact(c: V3, a: number, size = 0.5, col = "#ffd75a") { const t = this.f - a; if (t >= 0 && t < 6) { const s = 0.6 + 0.4 * (t / 5); this.fx(`impact|${col}`, 300, 300, (p) => fxImpact(p, col), c, size * s, size * s, { roll: t * 0.3, emit: 1.6 }); } }
  /** camera flashes popping in the stand behind the corner */
  flashes(n: number, rate = 0.25) { const f = this.f;
    for (let i = 0; i < n; i++) { const ph = Math.floor((f + i * 7) / 5); if (hs(ph * 13 + i, 4) > rate) continue;
      const a = (225 + (hs(i, ph) - 0.5) * 70) * Math.PI / 180, row = Math.floor(hs(i, ph + 3) * 17), r = 34.9 + row * 0.8 + 0.4, z = 1.25 + row * 0.46 + 1.1;
      const s = 0.5 + 0.4 * hs(i, 7); this.fx("flash", 128, 128, fxFlash, [CCX + r * Math.cos(a), CCY + r * Math.sin(a), z], s, s, { roll: i, emit: 6 }); }
  }
  /** a thrown thing: flies from the stand to T between t0 and t1, then lies there */
  fly(key: string, cw: number, ch: number, draw: (p: Pen) => void, t0: number, t1: number, T: V3, size: number, o: { spin?: number; rest?: number; from?: V3; arc?: number; bounce?: number } = {}) {
    const f = this.f; if (f < t0) return false;
    const S0 = o.from ?? [-3.4, -3.6, 5.0], u = ramp(f, t0, t1), w = size * cw / ch;
    if (u < 1) {
      const pos = lerp3(S0 as V3, [T[0], T[1], size * 0.45], u); pos[2] += (o.arc ?? 1.4) * 4 * u * (1 - u);
      this.fx(key, cw, ch, draw, pos, w, size, { roll: (o.rest ?? 0.5) + (o.spin ?? 7) * (1 - u), emit: 0.7, lit: 0.5, shadow: true });
    } else {
      const b = o.bounce ? o.bounce * Math.abs(Math.sin((f - t1) / 3.2)) * Math.max(0, 1 - (f - t1) / 16) : 0;
      this.fx(key, cw, ch, draw, [T[0], T[1], size * 0.45 + b], w, size, { roll: o.rest ?? 0.5, emit: 0.6, lit: 0.6, shadow: true });
    }
    return f >= t1;
  }
}

const STOOL = 0.76 - 0.29, CHAIR = 0.47 - 0.29;
const TVP: V3 = [3.5366, 2.2066, 2.45], TVYAW = -0.5585;
const COLS = ["#e23a3a", "#2f8fe2", "#e9c21c", "#3fb85a", "#f08a2c"];
// bar regulars: [x, y, seed, on a stool?]
const FANS: [number, number, number, boolean][] = [
  [-1.7, -0.5, 3, false], [-0.9, -1.0, 8, false], [0.05, -0.55, 12, false], [0.95, -1.1, 17, false], [1.85, -0.5, 21, false], [2.8, -1.05, 26, false],
  [-0.3, -1.75, 31, false], [1.3, -2.0, 35, false], [-2.7, -0.6, 40, false], [-1.95, 0.42, 44, true], [-1.15, 0.42, 49, true], [1.25, 0.42, 53, true],
];
const SHRUG: [number, number, number] = [66, 14, 16];

export const stage = (id: number, f: number): Frame => {
  const S = new Stager(); S.f = f; const cam = camAt(id, f);
  const G = (ch: Char, seed: number, pos: V3, pose: Pose = {}, o: Parameters<Stager["fig"]>[4] = {}) => S.fig(ch, seed, pos, pose, o);
  const bob = (k: number, a = 0.02, sp = 5) => a * Math.abs(Math.sin(f / sp + k));
  const tray = (head: boolean) => S.fx(`tray|${head ? 1 : 0}`, 760, 380, (p) => fxPigTray(p, head), [TRAY[0], TRAY[1], TRAY[2] + 0.165 - 0.016], 0.66, 0.33, { emit: 0.62, lit: 0.3, shadow: true });
  const tv = () => { const kk = (f % 60) / 60;
    S.fx(`tv|${Math.round(kk * 12)}`, 640, 480, (p) => fxTVMatch(p, kk), TVP, 0.68, 0.51, { mode: "wall", yaw: TVYAW, emit: 2.0 });
    S.lights.push({ p: [TVP[0] - 0.21, TVP[1] - 0.34, TVP[2]], c: "#a8d8b0", e: 18 + 6 * Math.sin(f / 4) }); };
  switch (id) {
    // ------------------------------------------------ bar
    case 2: {
      tv(); tray(true);
      G(MANOLO, 5, [MANOLO_P[0], MANOLO_P[1], bob(0, 0.008, 9)], { expr: f > 150 ? "grin" : "smile", armR: "front", holdR: "glass", armL: "front", holdL: "rag", look: -0.3 });
      if (f > 160) S.sparkle([TRAY[0] - 0.2, TRAY[1] - 0.02, TRAY[2] + 0.3], 0.16, 3, 0.07);
      break;
    }
    case 3: case 5: case 15: {
      tv(); tray(id !== 15);
      const whoQ = id === 15;
      FANS.forEach(([x, y, seed, st], i) => {
        const up = (Math.floor(f / 6) + i) % 3 !== 0;
        let pose: Pose;
        if (id === 3) pose = { expr: i % 3 ? "grin" : "laugh", armL: up ? "up" : "hip", armR: i % 2 ? "wave" : up ? "up" : "front", facing: 1, look: 1, holdR: i % 4 === 2 && !up ? "beer" : undefined };
        else if (id === 5) pose = { expr: f < W.llaman ? "stern" : (i + Math.floor(f / 4)) % 2 ? "shock" : "stern", armL: "up", armR: "point", facing: 1, look: 1 };
        else pose = { expr: i % 3 === 0 ? "nervous" : "neutral", armL: SHRUG, armR: SHRUG, facing: 0, look: ((i * 7) % 5 - 2) * 0.4 };
        if (st) pose.legs = "sit";
        G(cule(seed), 60 + i, [x, y, (st ? STOOL : 0) + (id === 15 ? 0 : bob(i, id === 5 ? 0.05 : 0.03, 4))], pose);
        if (id === 5 && i < 8 && i % 2 === 1) { const a = W.llaman - 6 + i * 3, s = pop(f, a, 6); if (s > 0) S.fx(`graw|${i}`, 520, 360, (p) => fxGrawlix(p, i), [x + 0.35, y, 2.1 + (i % 3) * 0.12], 0.62 * s, 0.43 * s, { roll: (i % 2 ? 0.08 : -0.08), emit: 1 }); }
        if (whoQ && i % 2 === 0 && i < 9) S.q([x + 0.05, y, 1.98], W.quien + 4 + i * 2, 0.26);
      });
      if (id === 3) G(MANOLO, 5, [MANOLO_P[0], MANOLO_P[1], 0], { expr: "grin", armR: "front", holdR: "glass", armL: "hip", facing: 1, look: 1 });
      if (id === 5) G(MANOLO, 5, [MANOLO_P[0], MANOLO_P[1], 0], { expr: "pained", armR: "front", holdR: "glass", armL: "mouth", look: 0.5, sweat: 1 });
      if (id === 15) G(MANOLO, 5, [MANOLO_P[0], MANOLO_P[1], 0], { expr: "whistle", armR: "front", holdR: "rag", armL: "hip", look: 1 });
      break;
    }
    case 10: {
      tv(); tray(false);
      const asked = f >= W.castigo;
      G(MANOLO, 5, [MANOLO_P[0], MANOLO_P[1], 0], { expr: asked ? "nervous" : "neutral", sweat: asked ? 2 : 0, armR: "front", holdR: "rag", armL: asked ? "chin" : "hip", look: 0 });
      S.q([MANOLO_P[0] + 0.4, MANOLO_P[1] - 0.3, 1.8], W.castigo, 0.26);
      break;
    }
    case 16: {
      tv(); tray(false);
      const z = f >= W.nosabe + 4;
      G(MANOLO, 5, [MANOLO_P[0], MANOLO_P[1], 0], { expr: "whistle", sweat: z ? 2 : 0, armR: "front", holdR: "rag", armL: "hip", look: z ? Math.sign(Math.sin(f / 5)) : 1, facing: 0 });
      for (let k = 0; k < 3; k++) { const t = ((f + k * 13) % 39) / 39; S.fx(`note|${k % 2}`, 220, 240, (p) => fxNote(p, k % 2, "#fff6d8"), [MANOLO_P[0] + 0.32 + 0.25 * t + 0.05 * Math.sin(t * 9 + k), MANOLO_P[1] - 0.02, 1.72 + 0.55 * t], 0.16, 0.175, { roll: 0.3 * Math.sin(t * 7 + k), emit: 1 }); }
      if (z) { S.sparkle([TRAY[0] - 0.2, TRAY[1] - 0.02, TRAY[2] + 0.2], 0.2, 5, 0.08); S.q([TRAY[0] - 0.22, TRAY[1] - 0.01, TRAY[2] + 0.52], W.nosabe + 6, 0.2); }
      break;
    }
    // ------------------------------------------------ stadium
    case 1: {
      S.crowd = (f >> 3) % 2; S.props.litter = 1;
      S.fx("pighead", 420, 360, (p) => fxPigHead(p), [HEAD[0], HEAD[1], 0.235], 0.58, 0.5, { emit: 0.45, lit: 0.65, shadow: true });
      const s = pop(f, W.cierran, 8) * (1 - ramp(f, 54, 60));
      if (s > 0.02) S.fx("padlock|0", 300, 380, (p) => fxPadlock(p), hud(cam, 0, 1.9, 9), 2.0 * s, 2.53 * s, { roll: 0.06 * Math.sin(f / 4), emit: 1 });
      if (f >= 56 && f < 64) S.puffs(hud(cam, 0, 1.9, 9), 56, 2.6);
      if (f > W.cabeza + 4) { S.sparkle([HEAD[0], HEAD[1] + 0.02, 0.3], 0.42, 5, 0.1); S.q([HEAD[0] + 0.3, HEAD[1], 0.72], W.cochinillo0 + 6, 0.24); }
      S.flashes(30, 0.25);
      break;
    }
    case 4: {
      S.crowd = (f >> 2) % 2;
      const u = smooth(ramp(f, 298, 424)), x = lerp(6.0, 2.6, u), y = lerp(1.7, 1.25, u);
      G(FIGO, 7, [x, y, 0], { legs: "walk", phase: f / 9, expr: f > W.sefue ? "nervous" : "stern", sweat: f > W.caro ? 1 : 0, armL: "hang", armR: "hang", facing: 1, look: 1 });
      const hx = x - 0.12, hy = y, hz = 2.42;
      const s1 = pop(f, W.idolo, 7);
      if (s1 > 0 && f < W.fichaje) { const home = f < W.madrid;
        S.fx(`kit|${home ? 1 : 0}`, 300, 300, (p) => fxKit(p, home), [hx, hy, hz], 0.5 * s1 * (home ? 1 : pop(f, W.madrid, 6)), 0.5 * s1 * (home ? 1 : pop(f, W.madrid, 6)), { roll: 0.08 * Math.sin(f / 5), emit: 1 });
        S.fx(`heart|${home ? 0 : 1}`, 200, 200, (p) => fxHeart(p, !home), [hx - 0.36, hy, hz + 0.22], 0.24 * s1, 0.24 * s1, { emit: 1 }); }
      const s2 = pop(f, W.fichaje, 8);
      if (s2 > 0) { S.fx("moneybag", 320, 380, fxMoneyBag, [hx, hy, hz + 0.05], 0.55 * s2, 0.65 * s2, { roll: 0.06 * Math.sin(f / 4), emit: 1 }); if (f > W.caro) S.sparkle([hx, hy + 0.02, hz + 0.05], 0.45, 5, 0.12); }
      S.flashes(16, 0.15);
      break;
    }
    case 6: case 7: {
      S.crowd = (f >> 2) % 2;
      const rain = f >= W.llueve;
      const arrive = smooth(ramp(f, 488, 524));
      let fx_ = lerp(2.6, 1.35, arrive), fy_ = lerp(1.25, 0.95, arrive), pose: Pose, roll = 0, fz = 0;
      if (id === 6) {
        pose = arrive < 1 ? { legs: "walk", phase: f / 9, expr: "stern", armL: "hang", armR: "hang", facing: 1, look: 1 }
          : rain ? { expr: "shock", sweat: 2, armL: "up", armR: "up", look: Math.sin(f / 3) }
          : { expr: f > W.corner ? "nervous" : "stern", armL: "hip", armR: f > W.corner ? "up" : "hang", facing: 1, look: 1 };
      } else {
        const duck = f > W.botella + 4 && f < 700;
        const hop = [610, 613, 633, 656, 662].reduce((m, t) => Math.max(m, f >= t && f < t + 8 ? Math.sin(((f - t) / 8) * Math.PI) : 0), 0);
        fz = 0.12 * hop; roll = 0.1 * hop * (f % 2 ? 1 : -1);
        pose = duck ? { legs: "kneel", expr: "shock", sweat: 2, armL: "up", armR: "up" } : { expr: f >= 698 ? "dazed" : hop > 0 ? "shock" : "nervous", sweat: 2, armL: "up", armR: f > 640 ? "up" : "front", look: Math.sin(f / 4) };
      }
      G(FIGO, 7, [fx_, fy_, fz], pose, { roll });
      S.fx("ball", 256, 256, (p) => fxBall(p, 0), [0.42, 0.36, 0.11], 0.22, 0.22, { emit: 0.5, lit: 0.6, shadow: true });
      // the first shower (small things), then the listed ones
      for (let k = 0; k < 11; k++) {
        const t0 = W.llueve - 2 + k * 2 + Math.round(3 * hs(k, 2)), T: V3 = [0.5 + 2.1 * hs(k, 3), 0.2 + 1.9 * hs(k, 4), 0];
        if (Math.hypot(T[0] - 1.35, T[1] - 0.95) < 0.35) T[0] += 0.6;
        if (k % 3 === 2) S.fly("coin", 120, 120, fxCoin, t0, t0 + 13, T, 0.13, { rest: k, from: [-3.0 - k * 0.2, -3.8 + k * 0.15, 4.6] });
        else S.fly(`lighter|${k % 5}`, 160, 300, (p) => fxLighter(p, COLS[k % 5]), t0, t0 + 13, T, 0.2, { rest: 1.2 + k, from: [-3.6 + k * 0.2, -3.2 - k * 0.1, 4.8] });
      }
      if (id === 7) {
        ([[598, 1.95, 1.35, 0], [601, 0.72, 1.55, 3], [604, 1.7, 0.45, 1]] as [number, number, number, number][]).forEach(([t0, x, y, c], i) => {
          if (S.fly(`lighter|${c}`, 160, 300, (p) => fxLighter(p, COLS[c]), t0, t0 + 12, [x, y, 0], 0.36, { rest: 1.1 + i })) { S.impact([x, y, 0.2], t0 + 12, 0.4); } });
        if (S.fly("mobile", 200, 340, fxMobile, W.moviles, 633, [1.85, 1.8, 0], 0.42, { rest: -1.0, spin: 9 })) { S.impact([1.85, 1.8, 0.2], 633, 0.5); S.dust([1.85, 1.8, 0], 633, 0.9); }
        if (S.fly("billiard|8", 240, 240, (p) => fxBilliard(p, 8), W.billar, 656, [0.75, 1.2, 0], 0.3, { rest: 0.2, spin: 5, bounce: 0.25 })) { S.impact([0.75, 1.2, 0.2], 656, 0.5); S.dust([0.75, 1.2, 0], 656, 0.9); }
        if (S.fly("billiard|3", 240, 240, (p) => fxBilliard(p, 3), W.billar + 6, 662, [2.05, 0.8, 0], 0.3, { rest: -0.3, spin: 5, bounce: 0.25 })) { S.impact([2.05, 0.8, 0.2], 662, 0.5); }
        if (S.fly("whisky", 240, 620, fxWhisky, 671, 698, [2.0, 1.95, 0], 0.74, { rest: 1.35, spin: 9.4, arc: 2.0, from: [-3.2, -3.4, 5.4] })) { S.impact([2.0, 1.95, 0.3], 698, 0.8, "#ffffff"); S.dust([2.0, 1.95, 0], 698, 1.5); S.stars([fx_, fy_, 2.1], 699, 0.8); }
        if (f > W.botella && f < 698) S.bang([fx_ + 0.1, fy_, 2.2], W.botella + 2, 0.36);
      }
      break;
    }
    case 8: {
      S.crowd = (f >> 2) % 2; S.props.litter = 1;
      const go = smooth(ramp(f, W.manda + 4, 826));
      const rin = smooth(ramp(f, 712, 730)), blown = f >= W.para;
      G(REF, 9, go > 0 ? lerp3([3.1, 1.3, 0], [5.6, 1.7, 0], go) : [lerp(4.8, 3.1, rin), lerp(2.0, 1.3, rin), 0], rin < 1 ? { legs: "run", phase: f / 4, expr: "stern", armL: "hang", armR: "front", facing: 1 }
        : go > 0 ? { legs: go < 1 ? "walk" : "stand", phase: f / 9, expr: "stern", armL: "hip", armR: "point", facing: -1, look: -1 } : { expr: blown ? "whistle" : "stern", armL: "up", armR: "up", look: 0 });
      if (blown && f < W.para + 16) S.fx("peep", 200, 200, fxPeep, [2.72, 1.28, 1.62], 0.4, 0.4, { mirror: true, emit: 1.5 });
      const sc = pop(f, W.cuarto, 7) * (1 - ramp(f, W.manda + 10, W.manda + 16));
      if (sc > 0.02) { const a = lerp(-Math.PI / 2, 0, smooth(ramp(f, W.cuarto + 2, W.cuarto + 22)));
        S.fx(`clock|${q(a, 20)}`, 240, 240, (p) => fxClock(p, a), [3.1, 1.32, 2.5], 0.72 * sc, 0.72 * sc, { emit: 1 }); }
      const walk = (ch: Char, seed: number, p0: V3, p1: V3, pose: Pose) => G(ch, seed, lerp3(p0, p1, go), go > 0 && go < 1 ? { legs: "walk", phase: f / 9, expr: "neutral", armL: "hang", armR: "hang", facing: -1 } : pose);
      walk(FIGO, 7, [1.35, 0.95, 0], [3.4, 0.95, 0], { expr: blown ? "relief" : "nervous", sweat: 1, armL: "hip", armR: "hang", look: -0.5 });
      walk(HOME(1), 14, [0.75, 2.1, 0], [3.2, 2.5, 0], { expr: "neutral", armL: "hip", armR: "hip", look: 0.5 });
      walk(WHITE(2), 15, [4.0, 0.5, 0], [6.9, 0.6, 0], { expr: "nervous", armL: "hang", armR: "hang", look: 0.5 });
      S.fx("ball", 256, 256, (p) => fxBall(p, 0), [0.42, 0.36, 0.11], 0.22, 0.22, { emit: 0.5, lit: 0.6, shadow: true });
      break;
    }
    case 9: {
      S.crowd = (f >> 4) % 2; S.props.litter = 1;
      S.fx("pighead", 420, 360, (p) => fxPigHead(p), [HEAD[0], HEAD[1], 0.235], 0.58, 0.5, { emit: 0.45, lit: 0.65, shadow: true });
      if (f > W.cabeza2 + 2) { S.sparkle([HEAD[0], HEAD[1] + 0.02, 0.3], 0.42, 5, 0.09); S.bang([HEAD[0], HEAD[1], 0.67], W.cabeza2 + 4, 0.2); S.flashes(40, 0.35); }
      break;
    }
    case 14: {
      S.crowd = (f >> 2) % 2;
      const open = f >= W.nocerro, gone = ramp(f, W.nocerro + 8, W.nocerro + 16);
      const s = pop(f, 1260, 8) * (1 - gone);
      if (s > 0.02) S.fx(`padlock|${open ? 1 : 0}`, 300, 380, (p) => fxPadlock(p, open), hud(cam, 0, 1.5 + (open ? 0.4 * gone : 0), 10), 2.3 * s, 2.9 * s, { roll: open ? 0.3 : 0.05 * Math.sin(f / 4), emit: 1 });
      if (open) S.puffs(hud(cam, 0, 1.5, 10), W.nocerro + 8, 3.4);
      G(HOME(1), 14, [1.7, 1.5, bob(0, 0.14, 3)], { expr: "laugh", armL: "up", armR: "up" });
      G(HOME(2), 16, [2.9, 0.9, bob(1.5, 0.14, 3)], { expr: "grin", armL: "up", armR: "wave" });
      S.flashes(44, 0.4);
      break;
    }
    // ------------------------------------------------ federation office
    case 11: {
      const hit = f >= W.cerrar;
      G(OFFICIAL, 18, [0.0, 1.1, CHAIR], { legs: "sit", expr: "stern", armR: hit && f > W.cerrar + 2 ? "front" : f > W.ordena ? "up" : "front", holdR: "gavel", armL: "front", look: 0.3 });
      S.impact([0.28, 0.6, 0.95], W.cerrar, 0.6); S.dust([0.28, 0.6, 0.8], W.cerrar, 1.2);
      const s = pop(f, W.cerrar + 2, 8);
      if (s > 0) { S.fx("stadlock", 640, 460, fxStadiumLock, [0.0, 1.02, 2.14], 0.9 * s, 0.647 * s, { roll: 0.04 * Math.sin(f / 5), emit: 1 }); if (f > W.dos) S.sparkle([0.0, 1.0, 2.14], 0.55, 5, 0.12); }
      break;
    }
    case 12: case 13: {
      const n = id === 13 ? 3 : f >= W.recurre3 ? 3 : f >= W.recurre2 ? 2 : f >= W.recurre1 ? 1 : 0;
      const beats = [W.recurre1, W.recurre2, W.recurre3];
      const lift = id === 12 && beats.some((b) => f >= b - 9 && f < b);
      G(OFFICIAL, 18, [0.0, 1.1, CHAIR], { legs: "sit", expr: id === 13 ? (f > W.multa ? "relief" : "dazed") : (["neutral", "shock", "pained", "dazed"] as const)[n], sweat: n >= 2 && id === 12 ? 1 : 0,
        armR: id === 13 && f > W.multa ? "up" : "front", armL: "front", look: id === 13 ? 0.5 : 0.3 });
      const piles: [number, number, number][] = [[-0.3, 0.56, 5], [0.08, 0.5, 10], [-0.1, 0.42, 16]];
      piles.slice(0, n).forEach(([x, y, k], i) => {
        const sq = id === 12 ? 1 - 0.18 * Math.max(0, 1 - (f - beats[i]) / 5) : 1;
        S.fx(`papers|${k}`, 360, 560, (p) => fxPapers(p, k), [x, y, 0.76 + 0.653 * sq / 2 - 0.012], 0.42, 0.653 * sq, { emit: 0.35, lit: 0.75, shadow: true });
        if (id === 12) { S.dust([x, y, 0.78], beats[i], 1.1); S.impact([x + 0.2, y - 0.02, 0.95], beats[i], 0.45, "#ffffff"); }
      });
      const coin = id === 13 && f > W.cuatromil;
      G(LAWYER, 19, [0.3, -0.25, 0], { expr: id === 13 ? (f > W.multa ? "grin" : "smile") : "stern", armR: coin ? "reach" : lift ? "up" : "front", holdR: coin ? "coin" : lift ? "stack" : undefined, armL: "hip", facing: -1, look: -1 });
      if (id === 13) { const s = pop(f, W.multa, 8);
        if (s > 0) { S.fx("fine", 560, 300, fxFine, [-0.42, 0.8, 1.86], 0.74 * s, 0.396 * s, { roll: -0.08 + 0.03 * Math.sin(f / 5), emit: 1 }); if (f > W.cuatromil) S.sparkle([-0.42, 0.78, 1.86], 0.45, 5, 0.1); } }
      break;
    }
  }
  return { cam, cards: S.cards, crowd: S.crowd, props: S.props, lights: S.lights, hide: S.hide };
};
void fxCoinPile; void lerp;
