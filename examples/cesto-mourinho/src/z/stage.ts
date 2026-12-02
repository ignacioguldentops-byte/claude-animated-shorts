// Staging of the laundry-basket reel: for shot id at frame f, the doodle cards (figures + gags) and the per-frame set
// controls that Blender applies (the basket's place, yaw and lid). Pure function of (id, f).
import { Pen, figure, Char, Pose, fxPuff, fxStars, fxNote } from "./toon";
import { fxQ, fxFlash, fxClock, fxConfetti, fxBubbles } from "./props";
import { fxDust, fxBang, fxZzz } from "./fx2";
import { fxImpact, fxPeep } from "./fx3";
import { fxSkull, fxBigCup, fxShirtIcon, fxBoltVs, fxBan, fxCalendar, fxStink, fxSock, fxScore, fxEyes, fxCrown, fxMic, fxMagnifier, fxBreath, fxKnock } from "./fx4";
import { MOU, STU, INSP1, INSP2, PLAYER, BLUE } from "./cast";
import { V3, W, ramp, lerp, lerp3, smooth, clamp01, camAt, Cam, STU_LAV, B_HOOK, B_PARK, B_VEST, B_OPEN, M_PAS, bx13, bx20 } from "./story";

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
/** basket geometry (kit.py): floor of the inside, rim, hinge */
const B_FLOOR = 0.2, B_RIM = 0.9, B_CUT = 0.8;
/** basket-local point -> world, for a basket at B = [x, y, yaw] */
const bw = (B: V3, l: V3): V3 => { const c = Math.cos(B[2]), s = Math.sin(B[2]); return [B[0] + l[0] * c - l[1] * s, B[1] + l[0] * s + l[1] * c, l[2]]; };

export class Stager {
  cards: Card[] = []; f = 0; lights: Light[] = []; props: Record<string, number> = {}; crowd = 0; hide?: [number, number, number];
  fig(ch: Char, seed: number, pos: V3, pose: Pose = {}, o: { scale?: number; roll?: number; mirror?: boolean } = {}) {
    let ck = CKEY.get(ch); if (!ck) { ck = JSON.stringify(ch); CKEY.set(ch, ck); }
    const full: Pose = { blink: lidAt(this.f, seed), ...pose, seed };
    const s = o.scale ?? 1;
    this.cards.push({ key: `G|${ck}|${fkey(full)}`, draw: (p) => figure(p, ch, full), cw: 600, ch: 1000, kind: "fig", x: pos[0], y: pos[1], z: pos[2],
      w: 600 * SU * s, h: 1000 * SU * s, mode: "bill", roll: o.roll, mirror: o.mirror, shadow: true });
  }
  /** the top of a figure down to design row `cut` (what shows above a rim); pos = where the sole would be */
  bust(ch: Char, seed: number, pos: V3, cut: number, pose: Pose = {}) {
    let ck = CKEY.get(ch); if (!ck) { ck = JSON.stringify(ch); CKEY.set(ch, ck); }
    const full: Pose = { blink: lidAt(this.f, seed), ...pose, seed }; const c = Math.round(cut / 4) * 4;
    if (c < 150) return;
    this.cards.push({ key: `B|${c}|${ck}|${fkey(full)}`, draw: (p) => { p.g.save(); p.g.beginPath(); p.g.rect(0, 0, 600, c); p.g.clip(); figure(p, ch, full); p.g.restore(); }, cw: 600, ch: c, kind: "fx",
      x: pos[0], y: pos[1], z: pos[2] + (975 - c / 2) * SU, w: 600 * SU, h: c * SU, mode: "bill", emit: 0.3, lit: 0.8, shadow: true });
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
  stink(c: V3, size = 0.4, k = 0) { const t = ((this.f + k * 7) % 24) / 24; this.fx(`stink|${Math.round(t * 12)}`, 300, 300, (p) => fxStink(p, Math.round(t * 12) / 12), c, size, size, { emit: 1 }); }
  /** place the 3D basket: B = [x, y, yaw], lid angle in radians */
  basket(B: V3, lid = 0, o: { roll?: number; z?: number } = {}) { Object.assign(this.props, { bshow: 1, bx: B[0], by: B[1], byaw: B[2], blid: lid, broll: o.roll ?? 0, bz: o.z ?? 0 }); }
  /** the eyes of whoever is inside, seen through the gap under the lid */
  eyes(B: V3, lid: number, look = 0, wide = 0, blink = 0) {
    const gap = 0.6 * Math.sin(lid); if (gap < 0.05) return;
    const h = Math.min(0.12, gap * 0.72), k = `eyes|${q(look, 4)}|${q(wide, 4)}|${q(blink, 4)}`;
    this.fx(k, 360, 150, (p) => fxEyes(p, q(look, 4), q(wide, 4), q(blink, 4)), bw(B, [0, -0.25, B_RIM + 0.01 + gap * 0.5]), h * 2.4, h, { emit: 1.2 });
  }
  /** a figure standing inside the basket, sunk by `sink` metres (0 = standing on its floor) */
  inside(ch: Char, seed: number, B: V3, sink: number, pose: Pose = {}): number {
    const sole = B_FLOOR - sink, cut = 975 - (B_CUT - sole) / SU, p = bw(B, [0, 0.02, 0]);
    this.bust(ch, seed, [p[0], p[1], sole], cut, pose); return sole + (975 - 150) * SU; // returns the height of the top of the head
  }
}

const SIT = 0.46 - 0.29;
// players in the dressing room: [x, y, seated?, seed]
const SQUAD: [number, number, boolean, number][] = [[-0.77, 2.12, true, 1], [0.01, 2.12, true, 2], [0.79, 2.12, true, 3], [2.35, 2.12, true, 4], [-1.15, 0.45, false, 5], [-3.1, 0.6, true, 6], [2.6, 0.0, false, 7], [-2.45, -0.2, false, 8]];
const CONF = ["#e23a3a", "#2f8fe2", "#e9c21c", "#fbfaf4", "#1f47a8"];
const MOU_G: Char = { ...MOU, skin: "#c9dba6" }, MOU_B: Char = { ...MOU, skin: "#b4b4e2" }, MOU_OLD: Char = { ...MOU, hair: { k: "side", c: "#b9b6bd" } };

export const stage = (id: number, f: number): Frame => {
  const S = new Stager(); S.f = f; const cam = camAt(id, f);
  const G = (ch: Char, seed: number, pos: V3, pose: Pose = {}, o: Parameters<Stager["fig"]>[4] = {}) => S.fig(ch, seed, pos, pose, o);
  const bob = (k: number, a = 0.02, sp = 5) => a * Math.abs(Math.sin(f / sp + k));
  const squad = (pose: (i: number, seated: boolean) => Pose, jump = 0) => SQUAD.forEach(([x, y, st, seed], i) => {
    const po = pose(i, st); if (st && !po.legs) po.legs = "sit";
    G(PLAYER(seed), 40 + i, [x, y, (po.legs === "sit" ? SIT : 0) + (jump ? bob(i * 1.7, jump, 3.2) : 0)], po); });
  switch (id) {
    // ------------------------------------------------ laundry
    case 1: {
      const quiet = f >= W.cesto0 + 2, B = B_HOOK;
      const lid = quiet ? 0.26 : 0.14 + 0.14 * Math.abs(Math.sin(f / 2.3));
      S.basket(B, lid, { roll: quiet ? 0 : 0.035 * Math.sin(f * 1.4), z: quiet ? 0 : 0.025 * Math.abs(Math.sin(f / 2.1)) });
      S.eyes(B, lid, quiet ? 0.6 * Math.sin(f / 6) : Math.sin(f / 2), quiet ? 0.3 : 1, quiet && f % 40 < 3 ? 1 : 0);
      G(STU, 3, STU_LAV, { expr: "whistle", armL: "front", armR: "front", holdR: "rag", look: -1, facing: 0 });
      if (!quiet) { for (const [t0, dx] of [[6, -0.5], [20, 0.5], [34, -0.4]] as [number, number][]) S.puffs([B[0] + dx, B[1] - 0.4, 0.25], t0, 0.5); }
      const s = pop(f, W.mata, 7);
      if (s > 0) S.fx("skull", 300, 320, fxSkull, [B[0] + 0.02, B[1], 1.62 + 0.03 * Math.sin(f / 4)], 0.5 * s, 0.53 * s, { roll: 0.08 * Math.sin(f / 5), emit: 1 });
      if (quiet) { S.stink([B[0] - 0.42, B[1] - 0.2, 1.25], 0.34, 0); S.stink([B[0] + 0.45, B[1] - 0.2, 1.22], 0.3, 1); S.q([B[0] + 0.5, B[1] - 0.3, 1.5], W.ropa0 + 4, 0.26); }
      break;
    }
    case 2: case 3: {
      S.basket(B_PARK, 0);
      const fold = Math.floor(f / 9) % 2 === 0;
      if (id === 2) G(STU, 3, [STU_LAV[0], STU_LAV[1], bob(0, 0.008, 9)], { expr: f > W.utillero ? "grin" : "smile", armL: f > W.utillero && f < W.utillero + 22 ? "wave" : "front", armR: "front", holdR: "rag", look: 0 });
      else {
        const calm = f >= W.nunca;
        G(STU, 3, [STU_LAV[0], STU_LAV[1], bob(0, 0.008, 9)], { expr: calm ? "smile_closed" : "smile", armL: calm ? "hip" : fold ? "front" : "low", armR: calm ? "hip" : fold ? "low" : "front", look: calm ? 0 : -0.4, tilt: calm ? 0.04 * Math.sin(f / 12) : 0 });
        // washes shirts
        const s1 = pop(f, W.lava, 7) * (1 - ramp(f, W.dobla - 6, W.dobla));
        if (s1 > 0.02) { const c: V3 = [0.95, 1.4, 2.0];
          S.fx("shirtB", 300, 300, (p) => fxShirtIcon(p, BLUE, "#f4f1ea"), c, 0.5 * s1, 0.5 * s1, { roll: 0.1 * Math.sin(f / 5), emit: 1 });
          const t = (f % 20) / 20; S.fx(`bub|${Math.round(t * 10)}`, 300, 300, (p) => fxBubbles(p, Math.round(t * 10) / 10), [c[0] + 0.02, c[1] - 0.02, c[2] + 0.1], 0.62 * s1, 0.62 * s1, { emit: 1 }); }
        // folds socks: they hop onto the heap
        for (let k = 0; k < 4; k++) { const t0 = W.dobla + k * 6, u = ramp(f, t0, t0 + 10); if (f < t0 || f >= W.nunca + 6) continue;
          const p0: V3 = [0.1 + 0.1 * k, 1.38, 1.3], p1: V3 = [0.5 + 0.09 * k, 0.9, 1.28 + 0.05 * k], p = lerp3(p0, p1, u); p[2] += 0.45 * 4 * u * (1 - u);
          S.fx(`sock|${k % 2}`, 240, 300, (pp) => fxSock(pp, k % 2 ? "#f4f1ea" : "#dfe6f4", BLUE), p, 0.2, 0.25, { roll: 0.6 + 5 * (1 - u), emit: 0.8, lit: 0.3, shadow: true }); }
        if (calm) { const s = pop(f, W.nunca + 2, 7); S.fx("zzz", 260, 200, fxZzz, [STU_LAV[0] + 0.5, STU_LAV[1], 2.05 + 0.003 * (f - W.nunca)], 0.5 * s, 0.38 * s); }
      }
      if (id === 2 && f > W.utillero) S.sparkle([STU_LAV[0], STU_LAV[1] - 0.02, 1.25], 0.5, 4, 0.1);
      break;
    }
    // ------------------------------------------------ dressing room
    case 4: case 5: {
      const bay = id === 5 && f >= W.bayern;
      squad((i, st) => ({ expr: bay ? "stern" : i % 3 === 0 ? "smile" : i % 3 === 1 ? "neutral" : "grin", armL: bay ? "up" : st ? "front" : "hip", armR: bay && i % 2 ? "up" : "hang", look: st ? 0 : (i % 2 ? -0.6 : 0.6) }), bay ? 0.05 : 0);
      if (id === 4) { const s = pop(f, W.abril, 8); if (s > 0) S.fx("cal|2005", 300, 340, (p) => fxCalendar(p, "2005"), hud(cam, 0, 0.62, 3.2), 0.7 * s, 0.79 * s, { roll: 0.06 * Math.sin(f / 5), emit: 1 }); }
      else {
        const s = pop(f, W.cuartos, 8), away = ramp(f, W.bayern - 6, W.bayern);
        if (s > 0 && away < 1) { const c = hud(cam, 0, 0.6 + 0.5 * away, 3.2); S.fx("bigcup", 300, 360, fxBigCup, c, 0.62 * s, 0.74 * s, { roll: 0.05 * Math.sin(f / 5), emit: 1 }); if (f > W.champions) S.sparkle([c[0], c[1] - 0.02, c[2]], 0.45, 5, 0.12); }
        if (f >= W.bayern - 6) { const u = clamp01((f - (W.bayern - 6)) / 6), d = lerp(1.3, 0.34, u * u), sh = bay ? 0.02 * Math.sin(f * 1.7) : 0;
          S.fx("shirtB", 300, 300, (p) => fxShirtIcon(p, BLUE, "#f4f1ea"), hud(cam, -d + sh, 0.62, 3.2), 0.56, 0.56, { roll: -0.12, emit: 1 });
          S.fx("shirtR", 300, 300, (p) => fxShirtIcon(p, "#c8281e", "#f4f1ea"), hud(cam, d - sh, 0.62, 3.2), 0.56, 0.56, { roll: 0.12, emit: 1 });
          if (bay) { S.fx("boltvs", 200, 300, fxBoltVs, hud(cam, 0, 0.62, 3.15), 0.26, 0.39, { roll: 0.1 * Math.sin(f / 2), emit: 1.5 }); S.impact(hud(cam, 0, 0.62, 3.18), W.bayern, 0.9, "#ffffff"); } }
      }
      break;
    }
    case 9: {
      const u = smooth(ramp(f, W.llegan + 2, W.llegan + 22)), out = f >= W.llegan + 2;
      const mp = lerp3([-1.3, 1.75, 0], [-0.55, 0.6, 0], u);
      G(MOU, 1, mp, out ? { legs: u < 1 ? "walk" : "stand", phase: f / 8, expr: "grin", armL: "up", armR: "up", look: 0.8, facing: 0 } : { expr: "nervous", armL: "hang", armR: "mouth", look: f % 36 < 18 ? 1 : -1 });
      if (!out && f > W.escondido) S.q([-0.8, 1.7, 2.0], W.escondido + 2, 0.24);
      // the players walk in from the door
      ([[1.9, -1.1], [1.2, -0.2], [2.7, -1.6], [1.15, -1.35]] as [number, number][]).forEach(([x, y], i) => {
        const t0 = W.llegan - 14 + i * 5, w = smooth(ramp(f, t0, t0 + 22)); if (f < t0) return;
        const p = lerp3([3.15, -2.15, 0], [x, y, 0], w), seen = f >= W.llegan + 6;
        G(PLAYER(SQUAD[i + 4][3]), 44 + i, p, w < 1 ? { legs: "walk", phase: f / 8 + i, expr: seen ? "shock" : "neutral", armL: "hang", armR: "hang", facing: -1, look: -1 } : { expr: f > W.llegan + 20 ? "laugh" : "shock", armL: f > W.llegan + 20 ? "up" : "hang", armR: "point", facing: -1, look: -1 });
        if (seen && i < 2) S.bang([p[0] - 0.1, p[1], 2.05], W.llegan + 6 + i * 3, 0.3);
      });
      break;
    }
    case 10: {
      const asked = f >= W.como, kn = f >= W.espera - 2;
      G(MOU, 1, [1.3, -0.62, 0], { expr: asked ? "shock" : kn ? "nervous" : "grin", sweat: asked ? 2 : kn ? 1 : 0, armL: asked ? "up" : "hip", armR: asked ? "up" : "hang", facing: 1, look: 1 });
      G(PLAYER(5), 44, [2.6, -0.2, 0], { expr: kn ? "shock" : "smile", armL: "mouth", armR: "hang", facing: 1, look: 1 });
      G(PLAYER(7), 46, [2.2, 0.75, 0], { expr: kn ? "nervous" : "smile", armL: "hang", armR: "hang", facing: 1, look: 1 });
      // somebody at the porthole
      const e = pop(f, W.espera - 4, 6);
      if (e > 0) S.fx(`eyes|p|${f % 30 < 15 ? 1 : 0}`, 360, 150, (p) => fxEyes(p, f % 30 < 15 ? -0.8 : 0.6, 0.2, 0), [3.41, -2.15, 1.56], 0.26 * e, 0.108 * e, { mode: "wall", yaw: -Math.PI / 2, emit: 1.2 });
      for (const t0 of [W.espera - 2, W.espera + 5, W.como - 6]) if (f >= t0 && f < t0 + 5) S.fx("knock", 200, 200, fxKnock, [3.25, -1.75, 1.75], 0.4, 0.4, { mirror: true, emit: 1.5 });
      S.q([1.25, -0.66, 2.02], W.como + 1, 0.3);
      break;
    }
    case 11: case 12: {
      const roll = smooth(ramp(f, 764, 790)), B: V3 = [lerp(2.75, B_VEST[0], roll), lerp(-1.5, B_VEST[1], roll), 0];
      let lid = id === 11 ? 1.25 * smooth(ramp(f, 786, 798)) : lerp(1.25, 0.3, smooth(ramp(f, W.tapa - 2, W.tapa + 14)));
      S.basket(B, lid);
      const sx = B[0] + 1.12;
      if (id === 11) {
        const j0 = W.mete + 8, j1 = j0 + 14, ju = ramp(f, j0, j1), push = ramp(f, 826, 844);
        G(STU, 3, [sx, B[1] + 0.05, 0], roll < 1 ? { legs: "walk", phase: f / 8, expr: "smile", armL: "front", armR: "front", facing: -1, look: -1 } : { expr: f < j1 ? "grin" : "nervous", armL: f < j0 ? "point" : push > 0 ? "reach" : "hip", armR: "hang", facing: -1, look: -1, sweat: push > 0 ? 1 : 0 });
        if (f < j0) G(MOU, 1, [0.1, -1.3, 0], { expr: f < W.mete ? "nervous" : "shock", sweat: 1, armL: "hang", armR: f < W.mete ? "chin" : "hang", facing: 1, look: 1 });
        else if (f < j1) { const p = lerp3([0.1, -1.3, 0], [B_VEST[0], B_VEST[1] + 0.02, B_FLOOR], ju); p[2] += 1.0 * 4 * ju * (1 - ju); G(MOU, 1, p, { expr: "shock", armL: "up", armR: "up", legs: "run", phase: 1.2 }, { roll: -0.5 * Math.sin(ju * Math.PI) }); }
        else { S.inside(MOU, 1, B, 0.86 * smooth(push), { expr: push > 0 ? "pained" : "nervous", sweat: 1, armL: push > 0.5 ? "hang" : "hip", armR: "hang", look: 1 }); }
        S.impact([B_VEST[0], B_VEST[1] - 0.36, 0.95], j1, 0.6); S.dust([B_VEST[0], B_VEST[1] - 0.4, 0.05], j1, 1.4);
        if (f < j0 && f >= W.mete) S.bang([0.15, -1.32, 2.05], W.mete, 0.3);
      } else {
        const down = ramp(f, 846, 856);
        if (down < 1) S.inside(MOU, 1, B, lerp(0.86, 1.25, down), { expr: "pained", armL: "hang", armR: "hang", look: 1 });
        if (f >= W.tapa + 12) S.eyes(B, lid, 0.7 * Math.sin(f / 7), f < W.respire ? 0.6 : 0.1, f % 34 < 3 ? 1 : 0);
        G(STU, 3, [sx, B[1] + 0.05, 0], { expr: f > W.respire ? "smile" : "nervous", armL: f < W.tapa + 14 ? "reach" : "hip", armR: "hang", facing: -1, look: -1 });
        if (f >= W.respire - 4) { const t = ((f - W.respire) % 22 + 22) % 22 / 22; S.fx(`breath|${Math.round(t * 11)}`, 260, 160, (p) => fxBreath(p, Math.round(t * 11) / 11), bw(B, [-0.28, -0.52, B_RIM + 0.1]), 0.42, 0.26, { mirror: true, emit: 1 }); }
      }
      break;
    }
    case 17: {
      squad((i) => ({ legs: "stand", expr: i % 2 ? "laugh" : "grin", armL: "up", armR: (i + Math.floor(f / 5)) % 2 ? "up" : "wave", look: 0 }), 0.14);
      const s = pop(f, W.gano + 4, 8); if (s > 0) S.fx("score", 520, 260, (p) => fxScore(p, "4", "2"), hud(cam, 0, 0.55, 3.2), 1.0 * s, 0.5 * s, { roll: 0.04 * Math.sin(f / 4), emit: 1.2 });
      for (let k = 0; k < 46; k++) { const t = ((f - 1226) / 46 + hs(k, 1)) % 1, x = -2.6 + 5.2 * hs(k, 2), y = -1.6 + 3.0 * hs(k, 3);
        S.fx(`conf|${k % 5}`, 64, 64, (p) => fxConfetti(p, CONF[k % 5]), [x + 0.15 * Math.sin(t * 9 + k), y, 2.7 - 2.7 * t], 0.09, 0.09, { roll: t * 12 + k, emit: 1 }); }
      break;
    }
    // ------------------------------------------------ corridor
    case 6: {
      G(MOU, 1, M_PAS, { expr: f > W.mourinho ? "stern" : "neutral", armL: "hip", armR: f > W.mourinho ? "chin" : "hip", look: -0.6, facing: 0 });
      if (f > W.mourinho) S.sparkle([M_PAS[0] - 0.05, M_PAS[1], 1.6], 0.6, 4, 0.1);
      break;
    }
    case 7: {
      const ban = f >= W.sancionado, w = smooth(ramp(f, 414, 440));
      G(MOU, 1, M_PAS, { expr: !ban ? "stern" : f < W.nopuede ? "shock" : f > W.vestuario ? "pained" : "stern", sweat: f > W.vestuario ? 1 : 0, armL: ban && f < W.nopuede ? "up" : "hip", armR: ban && f < W.nopuede ? "up" : "hip", look: -0.6 });
      G(INSP1, 11, [lerp(5.4, 3.0, w), 0.92, 0], w < 1 ? { legs: "walk", phase: f / 8, expr: "stern", armL: "hang", armR: "front", holdR: "pad", facing: -1, look: -1 } : { expr: "stern", armL: ban ? "point" : "hang", armR: "front", holdR: "pad", facing: -1, look: -1 });
      G(INSP2, 12, [lerp(5.8, 3.4, w), -0.5, 0], w < 1 ? { legs: "walk", phase: f / 8 + 1, expr: "stern", armL: "hang", armR: "hang", facing: -1, look: -1 } : { expr: "stern", armL: "hip", armR: "hip", facing: -1, look: -1 });
      if (ban && f < W.sancionado + 16) S.fx("peep", 200, 200, fxPeep, [2.6, 0.9, 1.62], 0.4, 0.4, { mirror: true, emit: 1.5 });
      S.impact([M_PAS[0], M_PAS[1] - 0.05, 2.0], W.sancionado, 0.7, "#e23a3a");
      const s0 = pop(f, W.banquillo, 7), s1 = pop(f, W.vestuario, 7);
      if (s0 > 0) S.fx("ban|0", 360, 360, (p) => fxBan(p, 0), hud(cam, -0.42, 0.72, 3.0), 0.6 * s0, 0.6 * s0, { roll: -0.06, emit: 1 });
      if (s1 > 0) S.fx("ban|1", 360, 360, (p) => fxBan(p, 1), hud(cam, 0.42, 0.72, 3.0), 0.6 * s1, 0.6 * s1, { roll: 0.06, emit: 1 });
      break;
    }
    case 8: {
      const u = ramp(f, 518, 602), x = lerp(-4.6, 0.25, u), gone = f >= 606;
      if (!gone) G(MOU, 1, [x, 0.6, 0.03 * Math.abs(Math.sin(f / 3.5))], u < 1 ? { legs: "walk", phase: f / 7, expr: "nervous", armL: "mouth", armR: "hang", facing: 1, look: f % 30 < 15 ? 1 : -1, sweat: 1 } : { expr: "nervous", armL: "reach", armR: "hang", facing: 1, look: 1 });
      S.puffs([0.2, 0.95, 1.1], 604, 1.1);
      const s = pop(f, W.mediodia - 2, 7);
      if (s > 0) { const a = -Math.PI / 2 + (f < W.siete ? 0 : 2 * Math.PI * 3.0 * smooth(ramp(f, W.siete, 626)));
        const c: V3 = gone ? hud(cam, 0, 0.5, 3.0) : [Math.min(x, 0.25) + 0.1, 0.6, 2.38];
        S.fx(`clock|${q(a % (2 * Math.PI), 16)}`, 240, 240, (p) => fxClock(p, q(a % (2 * Math.PI), 16)), c, 0.6 * s, 0.6 * s, { emit: 1 }); }
      break;
    }
    case 13: case 14: {
      const x = id === 13 ? bx13(f) : 0.9, B: V3 = [x, 0.0, 0];
      const shut = id === 14 && f >= W.cierra, lid = id === 13 ? 0.3 : shut ? 0 : lerp(0.3, 0.42, ramp(f, 990, 998));
      S.basket(B, lid, { z: shut && f < W.cierra + 4 ? 0.02 : 0 });
      if (!shut) S.eyes(B, lid, id === 13 ? 0.9 : -0.9, id === 14 ? 1 : 0.4, 0);
      const walk = id === 13;
      G(STU, 3, [x + 1.12, 0.05, 0], walk ? { legs: "walk", phase: f / 8, expr: f > W.siguen ? "nervous" : "whistle", sweat: f > W.siguen ? 1 : 0, armL: "front", armR: "front", facing: -1, look: f > W.siguen && f % 24 < 12 ? 1 : -1 }
        : { expr: shut ? "whistle" : "shock", sweat: 1, armL: shut ? "hip" : "reach", armR: "hang", facing: shut ? 0 : -1, look: shut ? -1 : 1, tilt: shut ? 0 : -0.06 });
      if (walk && f <= W.siguen) S.notes([x + 1.4, 0.03, 1.72]);
      if (shut) S.notes([x + 1.4, 0.03, 1.72], 2);
      const lag = id === 13 ? lerp(4.6, 2.5, smooth(ramp(f, 925, 975))) : 2.35;
      G(INSP1, 11, [x + lag, 0.5, 0], walk ? { legs: "walk", phase: f / 7, expr: "stern", armL: "hang", armR: "front", facing: -1, look: -1, tilt: -0.08 } : { expr: "stern", armL: "chin", armR: "front", holdR: "pad", facing: -1, look: -1, tilt: -0.08 });
      G(INSP2, 12, [x + lag + 0.75, -0.45, 0], walk ? { legs: "walk", phase: f / 7 + 1.5, expr: "stern", armL: "hang", armR: "hang", facing: -1, look: -1, tilt: -0.08 } : { expr: "stern", armL: "hip", armR: "point", facing: -1, look: -1 });
      if (f >= W.siguen || id === 14) S.fx("magn", 260, 300, fxMagnifier, [x + lag - 0.42, 0.48, 1.32], 0.3, 0.35, { mirror: true, roll: 0.1 * Math.sin(f / 5), emit: 0.9, lit: 0.2, shadow: true });
      if (id === 13) { S.bang([x + lag, 0.5, 2.05], W.uefa, 0.3); }
      else { S.impact(bw(B, [-0.2, -0.36, B_RIM + 0.05]), W.cierra, 0.5, "#ffffff"); S.dust(bw(B, [0, -0.4, B_RIM - 0.2]), W.cierra, 0.9); if (f > W.tapa2) S.q([x + 2.3, 0.5, 2.05], W.tapa2 + 2, 0.26); }
      break;
    }
    case 19: {
      const sp = f >= W.soy;
      G(MOU, 1, M_PAS, { expr: sp ? "grin" : "smile", armL: "hip", armR: sp ? "point" : "hip", look: -0.5, tilt: sp ? -0.03 : 0 });
      if (f > W.presento) for (let i = 0; i < 6; i++) { const ph = Math.floor((f + i * 7) / 5); if (hs(ph * 13 + i, 4) > 0.3) continue; S.fx("flash", 128, 128, fxFlash, [M_PAS[0] + 0.6 + 2.5 * hs(i, ph), -1.1 + 2.2 * hs(i, ph + 3), 0.9 + 1.2 * hs(i, ph + 5)], 0.4, 0.4, { roll: i, emit: 5 }); }
      if (f >= W.soy - 8) { const u = clamp01((f - (W.soy - 8)) / 8), z = lerp(3.0, 1.93, u * u) + (u >= 1 ? 0.03 * Math.abs(Math.sin((f - W.soy) / 2.5)) * Math.max(0, 1 - (f - W.soy) / 14) : 0);
        S.fx("crown", 300, 220, fxCrown, [M_PAS[0] - 0.02, M_PAS[1] - 0.02, z], 0.42, 0.31, { roll: 0.05, emit: 1.1 }); }
      if (sp) { S.sparkle([M_PAS[0], M_PAS[1] - 0.03, 1.95], 0.42, 6, 0.12); S.lights.push({ p: [M_PAS[0] - 0.8, M_PAS[1] - 0.5, 2.0], c: "#ffe2a0", e: 40 }); }
      break;
    }
    case 20: {
      const x = bx20(f), B: V3 = [x, 0.05, Math.PI], z = f >= W.colada;
      S.basket(B, 0.3);
      S.eyes(B, 0.3, z ? 0 : 0.8 * Math.sin(f / 7), z ? 0.0 : 0.3, z && (f - W.colada) % 26 > 20 ? 1 : 0);
      G(STU, 3, [x - 1.12, 0.0, 0], { legs: "walk", phase: f / 8, expr: "whistle", armL: "front", armR: "front", facing: 1, look: 1 });
      S.notes([x - 1.35, -0.02, 1.75]);
      S.stink(bw(B, [-0.38, -0.3, 1.2]), 0.26, 0);
      if (z) S.sparkle(bw(B, [0, -0.36, 1.0]), 0.26, 4, 0.07);
      break;
    }
    // ------------------------------------------------ inside the basket
    case 15: {
      const st = f < W.calcetines ? 0 : f < W.sinaire ? 1 : 2, ch = [MOU, MOU_G, MOU_B][st];
      const P: V3 = [0, 0.25, 0.1];
      G(ch, 1, [P[0], P[1], P[2] + (st === 2 ? 0.01 * Math.sin(f * 1.3) : 0)], { legs: "kneel", expr: st === 0 ? "nervous" : st === 1 ? "pained" : f > W.sinaire + 16 ? "dazed" : "shock", sweat: st === 0 ? 1 : 2, armL: st === 2 ? "mouth" : "hip", armR: st === 2 ? "mouth" : st === 1 ? "mouth" : "hang", look: st === 0 ? (f % 30 < 15 ? 1 : -1) : 0 });
      if (st >= 1) { S.stink([-0.62, 0.3, 1.25], 0.42, 0); S.stink([0.66, 0.35, 1.1], 0.38, 1); S.stink([0.15, 0.5, 1.75], 0.34, 2); }
      // socks rain on him at "calcetines"
      for (let k = 0; k < 5; k++) { const t0 = W.calcetines - 4 + k * 5, u = ramp(f, t0, t0 + 9); if (f < t0) continue;
        const T: V3 = k === 0 ? [P[0] + 0.02, P[1] - 0.02, 1.55] : [-0.75 + 0.38 * k, 0.1 - 0.05 * k, 0.5 + 0.1 * (k % 2)], p = lerp3([T[0], T[1], 2.4], T, u * u);
        S.fx(`sock|${k % 2}`, 240, 300, (pp) => fxSock(pp, k % 2 ? "#f4f1ea" : "#dfe6f4", BLUE), p, 0.26, 0.32, { roll: k === 0 ? 1.9 : 0.5 + k, emit: 0.35, lit: 0.8, shadow: true }); }
      if (st === 2 && f > W.sinaire + 16) S.stars([P[0], P[1] - 0.03, 1.72], W.sinaire + 16, 0.7, true);
      break;
    }
    case 16: {
      const B = B_OPEN, lid = 1.3 * smooth(ramp(f, W.abren - 2, W.abren + 8)), up = smooth(ramp(f, W.abren + 6, W.abren + 18)), half = f >= W.medio;
      S.basket(B, lid, { roll: f < W.abren ? 0.02 * Math.sin(f * 1.5) : 0 });
      G(STU, 3, [B[0] + 1.14, B[1] + 0.05, 0], { expr: f < W.abren ? "nervous" : half ? "shock" : "nervous", sweat: 1, armL: f < W.abren + 8 ? "reach" : half ? "mouth" : "hip", armR: "hang", facing: -1, look: -1 });
      if (f >= W.abren + 6) {
        const top = S.inside(MOU_B, 1, B, lerp(1.25, 0, up), { expr: half ? "dazed" : "shock", sweat: 2, armL: half ? "hang" : "up", armR: half ? "hang" : "up", tilt: half ? 0.1 * Math.sin(f / 6) : 0 });
        const hp = bw(B, [0.02, 0.0, top]);
        if (up > 0.4) S.fx("sock|0", 240, 300, (pp) => fxSock(pp, "#dfe6f4", BLUE), [hp[0] + 0.02, hp[1] - 0.03, hp[2] + 0.02], 0.26, 0.32, { roll: 1.9, emit: 0.5, lit: 0.6, shadow: true });
        if (half) S.stars([hp[0], hp[1] - 0.04, hp[2] + 0.22], W.medio, 0.7, true);
        S.stink([hp[0] - 0.5, hp[1], hp[2] - 0.1], 0.36, 0); S.stink([hp[0] + 0.52, hp[1], hp[2] - 0.2], 0.3, 1);
      }
      S.puffs(bw(B, [0, -0.3, 1.2]), W.abren + 6, 1.2);
      break;
    }
    case 18: {
      const B: V3 = [-0.6, -0.8, 0.1], conf = f >= W.confesar, MP: V3 = [0.9, -0.45, 0];
      S.basket(B, 0);
      G(STU, 3, STU_LAV, { expr: conf ? "shock" : "smile", sweat: conf ? 1 : 0, armL: "front", armR: conf ? "mouth" : "low", look: conf ? 0.8 : -0.3 });
      G(MOU_OLD, 1, MP, { expr: conf ? "grin" : "whistle", armL: conf ? [66, 14, 16] : "hip", armR: conf ? [66, 14, 16] : "mouth", look: conf ? 0 : 0.8, facing: 0 });
      if (!conf) S.notes([MP[0] + 0.3, MP[1] - 0.02, 1.72], 2);
      const yr = 2005 + Math.round(14 * smooth(ramp(f, W.catorce - 14, W.catorce + 16))), s = pop(f, 1284, 7);
      S.fx(`cal|${yr}`, 300, 340, (p) => fxCalendar(p, String(yr), yr === 2019 ? "#1f47a8" : "#e23a3a"), hud(cam, -0.4, 0.78, 3.0), 0.56 * s, 0.63 * s, { roll: 0.05 * Math.sin(f / 5) + (yr > 2005 && yr < 2019 ? 0.1 * Math.sin(f * 2) : 0), emit: 1 });
      const m = pop(f, W.confesar, 7); if (m > 0) S.fx("mic", 200, 340, fxMic, [MP[0] - 0.4, MP[1] - 0.2, 1.22 + 0.02 * Math.sin(f / 4)], 0.24 * m, 0.41 * m, { roll: 0.35, emit: 0.9, lit: 0.2, shadow: true });
      break;
    }
  }
  return { cam, cards: S.cards, crowd: S.crowd, props: S.props, lights: S.lights, hide: S.hide };
};
