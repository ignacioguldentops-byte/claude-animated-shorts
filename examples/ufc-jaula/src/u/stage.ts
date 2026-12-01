// Staging of "La jaula": for shot id at frame f, the doodle cards (figures + gags) and the per-frame set controls that
// Blender applies (variant, crowd state, props, flicker lights). Pure function of (id, f).
import { Pen, figure, Char, Pose, fxPuff, fxStars } from "./toon";
import { fxQ, fxFlash, fxThink, fxBulb } from "./props";
import { fxCroc, fxCrocFan, fxBolt, fxSparks, fxSketch, fxKarate, fxDust, fxBang, fxZzz, fxVHS } from "./fx2";
import { DAVIE, GRACIE, CUSSON, FIGHTER, REF, folk } from "./cast";
import { V3, W, MATZ as M, ramp, lerp, smooth, clamp01, camAt, Cam } from "./story";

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

export class Stager {
  cards: Card[] = []; f = 0; lights: Light[] = []; props: Record<string, number> = {}; crowd = 0; hide?: [number, number, number];
  fig(ch: Char, seed: number, pos: V3, pose: Pose = {}, o: { scale?: number; roll?: number; mirror?: boolean } = {}) {
    let ck = CKEY.get(ch); if (!ck) { ck = JSON.stringify(ch); CKEY.set(ch, ck); }
    const full: Pose = { blink: lidAt(this.f, seed), ...pose, seed };
    const s = o.scale ?? 1;
    this.cards.push({ key: `G|${ck}|${fkey(full)}`, draw: (p) => figure(p, ch, full), cw: 600, ch: 1000, kind: "fig", x: pos[0], y: pos[1], z: pos[2],
      w: 600 * SU * s, h: 1000 * SU * s, mode: "bill", roll: o.roll, mirror: o.mirror, shadow: true });
  }
  figDraw(key: string, draw: (p: Pen) => void, pos: V3, scale = 1, o: Partial<Card> = {}) {
    this.cards.push({ key, draw, cw: 600, ch: 1000, kind: "fig", x: pos[0], y: pos[1], z: pos[2], w: 600 * SU * scale, h: 1000 * SU * scale, mode: "bill", shadow: true, ...o });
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
  /** camera flashes popping in the stands */
  flashes(n: number, rate = 0.25) { const f = this.f;
    for (let i = 0; i < n; i++) { const ph = Math.floor((f + i * 7) / 5); if (hs(ph * 13 + i, 4) > rate) continue;
      const a = -Math.PI / 2 + (hs(i, ph) - 0.5) * 2.6, r = 10.6 + hs(i, ph + 3) * 10, z = 0.6 + (r - 10) / 0.85 * 0.42 + 1.0;
      const s = 0.5 + 0.4 * hs(i, 7); this.fx("flash", 128, 128, fxFlash, [r * Math.cos(a), r * Math.sin(a), z], s, s, { roll: i, emit: 6 }); }
  }
}

const SIT = 0.47 - 0.29; // card sole height for a figure sitting on a 0.47 m chair
export const stage = (id: number, f: number): Frame => {
  const S = new Stager(); S.f = f; const cam = camAt(id, f);
  const G = (ch: Char, seed: number, pos: V3, pose: Pose = {}, o: Parameters<Stager["fig"]>[4] = {}) => S.fig(ch, seed, pos, pose, o);
  const bob = (k: number, a = 0.02) => a * Math.abs(Math.sin(f / 5 + k));
  switch (id) {
    // ------------------------------------------------ arena
    case 1: case 14: case 15: {
      S.crowd = (f >> 3) % 2;
      const clash = id === 15 ? Math.sin(f / 4) : 0;
      const hitA = id === 15 && f > W.salvaje - 4 && f < W.salvaje + 14;
      G(FIGHTER(0, true), 21, [-0.9 + 0.15 * clash, 0.3, M + bob(0)], { expr: hitA ? "laugh" : "stern", armL: "up", armR: hitA ? "reach" : "front", legs: "stand", facing: 1, look: 1 });
      G(FIGHTER(1, true), 22, [1.0 - 0.1 * clash, 0.7, M + bob(1)], { expr: hitA ? "dazed" : id === 14 ? "grin" : "stern", armL: "front", armR: "up", legs: "stand", facing: -1, look: -1 }, { roll: hitA ? -0.25 : 0 });
      if (hitA) S.stars([0.85, 0.7, M + 2.1], W.salvaje - 2, 0.9);
      G(REF, 23, [0.2, 2.1, M], { expr: id === 15 && hitA ? "shock" : "neutral", armL: "hip", armR: "hip" });
      if (id === 1) {
        const s1 = pop(f, W.peli, 8);
        if (s1 > 0) { const wob = 0.06 * Math.sin(f / 5);
          S.fx("vhs", 640, 400, fxVHS, [1.0, -5.2, 3.7], 1.0 * s1, 0.625 * s1, { roll: -0.08 + wob, emit: 1 });
          S.sparkle([1.0, -5.25, 3.72], 0.55, 5, 0.13); }
        S.q([1.28, -5.25, 4.12], W.hookQ, 0.32);
      }
      if (id === 14) S.flashes(40, 0.3);
      if (id === 15) S.flashes(24, 0.18);
      break;
    }
    case 16: {
      S.crowd = (f >> 4) % 2; S.hide = [1.0, -10.45, 1.0];
      const yawn = f > W.tranquila - 2;
      const eye = yawn ? 0.6 : lidAt(f, 5) > 0.4 ? 1 : 0;
      S.figDraw(`crocfan2|${Math.round(f / 3) % 4}|${eye}`, (p) => fxCrocFan(p, yawn ? 0 : Math.round(f / 3) * 0.8, eye, true), [1.0, -10.5, 0.6 + 0.4], 0.66);
      if (yawn) { const s = pop(f, W.tranquila + 6); if (s > 0) S.fx("zzz", 260, 200, fxZzz, [1.5, -10.4, 2.45 + 0.004 * (f - W.tranquila)], 0.55 * s, 0.42 * s); }
      // fighters far behind in the cage, blurred
      G(FIGHTER(0, true), 21, [-0.9, 0.3, M], { expr: "stern", armL: "up", armR: "front" });
      G(FIGHTER(1, true), 22, [1.0, 0.7, M], { expr: "stern", armL: "front", armR: "up" });
      break;
    }
    case 5: case 6: {
      S.crowd = (f >> 3) % 2;
      G(FIGHTER(2, true), 24, [-0.9, 0.6, M + bob(0)], { expr: id === 6 && f > 488 ? "laugh" : "stern", armL: "up", armR: id === 6 && f > 484 && f < 500 ? "reach" : "front", facing: 1, look: 1 });
      // the one who flies out
      const fly = id === 6 ? ramp(f, 490, W.publico) : 0;
      if (id === 5 && f > W.no - 2) { const s = pop(f, W.no); S.fx("nocross", 300, 300, (p) => { p.stroke([[40, 40], [260, 260]], 40, "#d9373a"); p.stroke([[260, 40], [40, 260]], 40, "#d9373a"); }, [0.0, -1.0, 2.6], 2.2 * s, 2.2 * s, { emit: 1.2 }); }
      if (fly <= 0) G(FIGHTER(1, true), 25, [0.9, 0.2, M + bob(1)], { expr: "stern", armL: "front", armR: "up", facing: -1, look: -1 });
      else if (fly < 1) {
        const p0: V3 = [0.9, 0.2, M], p1: V3 = [-1.8, -6.75, 0.25];
        const pos: V3 = [lerp(p0[0], p1[0], fly), lerp(p0[1], p1[1], fly), lerp(p0[2], p1[2], fly) + 2.2 * Math.sin(Math.PI * fly)];
        G(FIGHTER(1, true), 25, pos, { expr: "shock", armL: "up", armR: "up", legs: "run", phase: f / 4 }, { roll: fly * 2.4 });
        S.fx("speed", 300, 120, (p) => { for (let i = 0; i < 4; i++) p.stroke([[20, 20 + i * 26], [280 - i * 30, 20 + i * 26]], 7, "#ffffff"); }, [pos[0] + 0.7, pos[1] + 0.8, pos[2] + 1.0], 0.9, 0.36, { emit: 1 });
      } else G(FIGHTER(1, true), 25, [-1.85, -6.95, 0.32], { expr: "dazed", armL: "up", armR: "hang" }, { roll: 1.45 });
      // ringside fans (standing) who catch him
      const hit = id === 6 && f >= W.publico;
      ([[-1.4, -7.0], [-2.3, -7.25], [-3.0, -6.8], [-2.7, -6.2]] as [number, number][]).forEach(([x, y], i) =>
        G(folk(40 + i), 30 + i, [x, y, 0], { expr: hit ? "shock" : i % 2 ? "laugh" : "grin", armL: hit ? "up" : "hip", armR: hit ? "up" : i % 2 ? "wave" : "hang" }, hit && i < 2 ? { roll: (i ? 0.5 : -0.5) * ramp(f, W.publico, W.publico + 6) } : {}));
      if (id === 6) { S.stars([-1.9, -6.9, 1.4], W.publico + 2, 1.0); S.dust([-1.8, -6.8, 0], W.publico, 2.4); }
      break;
    }
    case 7: { // the moat
      G(FIGHTER(2), 26, [0.3, -3.9, M], { expr: f > W.crocs ? "shock" : "nervous", sweat: 2, armL: "up", armR: "up", look: -0.5 });
      const crocs: [number, number, number][] = [[-1.5, -6.2, 610], [0.6, -6.9, W.crocs - 6], [2.2, -5.8, 640], [-2.7, -5.6, 652]];
      crocs.forEach(([x, y, a], i) => { const u = ramp(f, a, a + 14); if (u <= 0) return;
        const open = f > W.crocs ? 0.5 + 0.5 * Math.abs(Math.sin((f - W.crocs) / 3 + i)) : 0.1;
        const wl = 0.12;
        S.fx(`croc|${q(open, 6)}|${lidAt(f, 40 + i) > 0.4 ? 1 : 0}`, 640, 360, (p) => fxCroc(p, open, lidAt(f, 40 + i) > 0.4 ? 1 : 0, -0.5), [x, y, wl + 0.6 * (u - 1) + 0.36], 1.6, 0.9, { mirror: i % 2 === 1, emit: 0.55, lit: 0.6, shadow: true });
      });
      S.props.water = f;
      break;
    }
    case 9: { // electric fence
      S.crowd = 0;
      const zap = f >= W.alambre + 6;
      const z = zap ? ramp(f, W.alambre + 6, W.alambre + 8) : 0;
      G(FIGHTER(3), 27, [0.35, -3.75, M + (zap && f < 828 ? 0.06 * Math.abs(Math.sin(f * 2.1)) : 0)], { expr: zap ? (f < 828 ? "shock" : "dazed") : "grin", armL: "hip", armR: zap ? "up" : "reach", look: -1 }, { roll: zap && f < 828 ? 0.08 * Math.sin(f * 1.7) : 0 });
      if (zap && f < 832) {
        for (let k = 0; k < 4; k++) if ((f + k) % 3 !== 0) S.fx(`bolt|${(f + k) % 5}`, 200, 400, (p) => fxBolt(p, (f + k) % 5), [0.35 + 0.5 * Math.cos(k * 1.6 + f), -3.9, M + 1.0 + 0.6 * Math.sin(k * 2.1 + f)], 0.25, 0.5, { roll: k * 1.2, emit: 3 });
        if (f % 2 === 0) S.lights.push({ p: [0.4, -4.4, M + 1.5], c: "#8fd0ff", e: 900 });
        S.fx(`sparks|${f % 4}`, 256, 256, (p) => fxSparks(p, f % 4, "#bfe8ff"), [0.7, -4.1, M + 1.2], 0.6, 0.6, { emit: 4 });
      }
      if (f >= 828) S.puffs([0.35, -3.85, M + 2.2], 828, 0.9);
      // fence sparks crawling on the wire before the touch
      if (!zap && f % 6 < 3) S.fx(`sparks|${f % 4}`, 256, 256, (p) => fxSparks(p, f % 4, "#bfe8ff"), [-1.4 + 0.02 * (f % 40), -4.2, M + 1.86], 0.3, 0.3, { emit: 4 });
      break;
    }
    case 10: { // the death cage descends
      S.crowd = 0;
      const t = smooth(ramp(f, 846, W.techo + 4));
      S.props.deathcage = lerp(9.5, M, t);
      const landed = f >= W.techo + 4;
      G(FIGHTER(0, true), 21, [-0.9, 0.3, M + (landed ? bob(0, 0.06) * ramp(f, W.techo + 4, W.techo + 8) * (1 - ramp(f, W.techo + 8, W.techo + 14)) : 0)], { expr: landed ? "shock" : "nervous", sweat: 1, armL: "up", armR: "up", look: 0 });
      G(FIGHTER(1, true), 22, [0.9, 0.6, M], { expr: landed ? "shock" : "nervous", sweat: 1, armL: "up", armR: "front" });
      if (landed) { S.dust([0, -2.6, M], W.techo + 4, 3.4); S.dust([2.6, 0, M], W.techo + 5, 3.0); }
      break;
    }
    // ------------------------------------------------ office
    case 2: case 3: case 4: case 8: case 11: {
      const talk = (k: number) => (Math.floor(f / 5 + k) % 3 ? "grin" : "laugh") as Pose["expr"];
      if (id === 8) {
        // Davie at the whiteboard with a marker
        G(DAVIE, 11, [-0.5, 2.0, 0], { expr: f > W.vale ? "grin" : "nervous", armR: f > W.vale ? "reach" : "front", holdR: "pen", facing: -1, look: -1 });
        G(GRACIE, 12, [0.95, -0.15, SIT], { legs: "sit", expr: f < W.vale ? "stern" : "neutral", armL: "hip", armR: f < W.vale ? "point" : "hip", facing: -1, look: -1 });
      } else {
        const sitting = id !== 4 || f > W.sienta;
        G(DAVIE, 11, [0.0, 1.1, SIT], { legs: "sit", expr: id === 11 ? "shock" : id === 3 ? (f > W.bestia ? "laugh" : talk(0)) : talk(0),
          armR: id === 2 ? "mouth" : id === 4 && f > W.pelear ? "point" : id === 3 && f > W.bestia ? "up" : "front", holdR: id === 2 ? "phone" : undefined, armL: id === 3 && f > W.bestia ? "up" : "front", look: id === 11 ? 0 : 0.6 });
        if (id === 4 || id === 11) {
          if (!sitting) { const u = smooth(ramp(f, 270, W.sienta)); G(GRACIE, 12, [lerp(3.3, 0.95, u), lerp(-0.85, -0.15, u), 0], { legs: "walk", phase: f / 14, expr: "neutral", armL: "hip", armR: "hang", facing: -1, look: -1 }); }
          else G(GRACIE, 12, [0.95, -0.15, SIT], { legs: "sit", expr: id === 11 ? "shock" : f > W.pelear ? "stern" : "neutral", armL: "hip", armR: "hip", facing: id === 11 ? 0 : -1, look: id === 11 ? 0 : -1 });
          if (id === 4) { S.q([0.0, 1.1, 2.15], W.pelear + 4, 0.32); S.q([0.95, -0.15, 1.8], W.pelear + 8, 0.28); }
          if (id === 11) { S.q([0.0, 1.1, 2.1], W.hicieron, 0.32); S.q([0.95, -0.15, 1.75], W.hicieron + 3, 0.3); }
        }
        if (id === 3) {
          const s = pop(f, 190, 9);
          if (s > 0) S.fx("think|fight", 600, 460, (p) => fxThink(p, (pp) => { pp.g.save(); pp.g.translate(150, 40); pp.g.scale(0.32, 0.32); figure(pp, FIGHTER(0, true), { expr: "stern", armL: "up", armR: "reach", seed: 2 }); pp.g.restore();
            pp.g.save(); pp.g.translate(310, 40); pp.g.scale(0.32, 0.32); figure(pp, FIGHTER(1, true), { expr: "shock", armL: "up", armR: "up", seed: 4 }); pp.g.restore(); }), [0.2, 1.0, 1.98], 0.8 * s, 0.61 * s);
          if (f > W.bestia) S.sparkle([0.0, 1.0, 1.75], 0.5, 5, 0.14);
        }
      }
      // whiteboard sketches (on the back wall, left of the window)
      const wb: V3 = [-1.3, 2.455, 1.5];
      const crossT = id === 8 ? ramp(f, W.demasiado + 6, W.vale - 2) * 2 : 0;
      if (id === 8 || id === 11) S.fx(`skb|1|${q(crossT, 10)}`, 1000, 600, (p) => fxSketch(p, 1, 1, crossT), [-1.04, wb[1], 1.76], 0.68, 0.408, { mode: "wall", yaw: 0, emit: 0, lit: 1 });
      const t2 = id === 8 ? ramp(f, W.vale + 6, 754) : id === 11 ? 1 : 0;
      if (t2 > 0) S.fx(`skb|2|${q(t2, 30)}`, 1000, 600, (p) => fxSketch(p, 2, t2), [-1.04, wb[1], 1.26], 0.68, 0.408, { mode: "wall", yaw: 0, emit: 0, lit: 1 });
      break;
    }
    // ------------------------------------------------ warehouse
    case 12: {
      const idea = f > W.chuck + 4;
      G(CUSSON, 13, [-7.0, -5.1, 0.6 - 0.29], { legs: "sit", expr: idea ? "laugh" : f > 1040 ? "grin" : "neutral", armL: idea ? "up" : "hip", armR: idea ? "point" : "front", look: idea ? 0 : -1, facing: idea ? 0 : -1 });
      const kk = 0.5 + 0.5 * Math.sin(f / 6);
      S.fx(`tv|${q(kk, 8)}`, 640, 480, (p) => fxKarate(p, kk), [-8.293, -3.2097, 1.3], 0.54, 0.4, { mode: "wall", yaw: 0.625, emit: 2.2 }); S.props.posts = 0; S.props.panels = 0;
      S.lights.push({ p: [-8.05, -3.55, 1.3], c: "#ffb070", e: 30 + 12 * kk });
      if (idea) { const s = pop(f, W.chuck + 4); S.fx("bulb|1", 200, 240, (p) => fxBulb(p, true), [-6.95, -5.15, 2.1], 0.42 * s, 0.5 * s, { emit: 2 }); S.sparkle([-6.95, -5.15, 2.05], 0.35, 4, 0.12); }
      break;
    }
    case 13: {
      const built = ramp(f, 1122, 1210);
      S.props.posts = Math.min(8, Math.floor(built * 10)); S.props.panels = Math.min(8, Math.max(0, Math.floor(built * 10) - 1));
      const ORDER = [6, 7, 5, 0, 4, 1, 3, 2]; // build the posts facing the camera first
      const k = ORDER[Math.min(7, S.props.posts)];
      void k;
      G(CUSSON, 13, [2.1, -5.6, 0], { expr: f > W.ocho ? "laugh" : "grin", armR: f > W.ocho ? "up" : "reach", armL: f > W.ocho ? "up" : "hip", look: -1, facing: -1 });
      if (f % 4 < 3 && f < W.ocho) S.fx(`sparks|${f % 4}`, 256, 256, (p) => fxSparks(p, f % 4), [1.62, -4.45, 1.0 + 0.1 * Math.sin(f)], 0.55, 0.55, { emit: 5 });
      if (f % 4 < 3 && f < W.ocho) S.lights.push({ p: [1.7, -4.7, 1.1], c: "#ffd9a0", e: 160 });
      G(folk(7), 14, [-1.6, -3.2, 0], { expr: "grin", armL: "front", armR: "front", holdR: "pad" });
      if (f > W.ocho) S.sparkle([0, 0, 2.6], 1.6, 6, 0.2);
      break;
    }
  }
  return { cam, cards: S.cards, crowd: S.crowd, props: S.props, lights: S.lights, hide: S.hide };
};
void fxPuff;
