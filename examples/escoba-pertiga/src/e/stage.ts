// Staging of "la escoba": for shot id at frame f, the doodle cards (figures + gags) and the per-frame set controls.
// Pure function of (id, f).
import { Pen, figure, Char, Pose } from "./toon";
import { fxQ, fxFlash, fxConfetti, fxThink } from "./props";
import { fxDust, fxBang } from "./fx2";
import { fxImpact, fxHeart } from "./fx3";
import { fxCalendar } from "./fx4";
import { fxTear } from "./fx5";
import { fxMedal, fxBar, fxPole, fxBook, fxAskTwo, fxJumpOff, fxEq, fxCross, fxHeight } from "./fx7";
import { fxBroom, fxSign3, thinkEndless, fxTVTwo, fxFirework, fxSteam } from "./fx9";
import { PACO, TONI, PACOK, TONIK, ABU, JUEZ, VEC1, VEC2 } from "./cast";
import { V3, W, JUMP, ramp, lerp, lerp3, smooth, clamp01, camAt, Cam, vault, kidVault, WALL, PB, PC } from "./story";
import { fxPuff, fxStars, fxNote } from "./toon";
import { fxVaultScene, VCV, VCB, VS } from "./fx8";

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

const CONF = ["#e23a3a", "#2f8fe2", "#e9c21c", "#fbfaf4", "#22c05a", "#ff4f9a"];
const POLEC = { paco: "#ffd21a", toni: "#ff4f9a" };

export const stage = (id: number, f: number): Frame => {
  const S = new Stager(); S.f = f; const cam = camAt(id, f);
  const G = (ch: Char, seed: number, pos: V3, pose: Pose = {}, o: Parameters<Stager["fig"]>[4] = {}) => S.fig(ch, seed, pos, pose, o);
  const bob = (k: number, a = 0.02, sp = 5) => a * Math.abs(Math.sin(f / sp + k));
  /** the screen-plane "up" of a billboard at P rolled by r (as render.py builds it) */
  const upv = (P: V3, r: number): V3 => { const yaw = Math.atan2(cam.pos[0] - P[0], -(cam.pos[1] - P[1])); return [-Math.sin(r) * Math.cos(yaw), -Math.sin(r) * Math.sin(yaw), Math.cos(r)]; };
  /** a figure placed by a point on its card (hu metres above the sole along the card) and rolled by r */
  const figAt = (ch: Char, seed: number, P: V3, hu: number, r: number, pose: Pose) => {
    const u = upv(P, r); G(ch, seed, [P[0] - hu * u[0], P[1] - hu * u[1], P[2] - hu * u[2]], pose, { roll: r }); };
  const confetti = (c: V3, f0: number, n = 16, top = 2.8, wd = 2.6) => { for (let k = 0; k < n; k++) { const t = ((f - f0) / 30 + hs(k, 2)) % 1;
    S.fx(`conf|${k % 6}`, 64, 64, (p) => fxConfetti(p, CONF[k % 6]), [c[0] - wd / 2 + wd * hs(k, 5) + 0.15 * Math.sin(t * 9 + k), c[1] - hs(k, 7), c[2] + top - top * t], 0.1, 0.1, { roll: t * 12 + k, emit: 1 }); } };
  /** a gold medal hanging on the chest of a standing figure (sole) */
  const medal = (sole: V3, a: number, sz = 1) => { const s = pop(f, a, 6); if (s <= 0) return;
    S.fx("medal|0", 300, 420, (p) => fxMedal(p, 1), [sole[0], sole[1] - 0.09, sole[2] + 1.0], 0.29 * s * sz, 0.4 * s * sz, { emit: 1 });
    if (f - a < 14) S.sparkle([sole[0], sole[1] - 0.1, sole[2] + 0.95], 0.3, 3, 0.08); };
  // ---------------- a pole vault (kinematics in story.ts), with the pole card in the runway plane
  const vaultFig = (ch: Char, seed: number, tp: number, col: string, fail = false) => {
    const v = vault(f, tp, 1, fail);
    const pose: Pose = { expr: v.expr, facing: v.facing, seed, blink: lidAt(f, seed), ...(v.legA ? { legA: v.legA } : { legs: v.legs, phase: v.phase }) };
    const st: VS = { tip: v.tip, grip: v.grip, sag: v.sag, col, hip: v.hip, th: v.th, pose, hands: v.hands };
    S.fx(`vault|${fkey(st)}`, VCV.W * VCV.K, VCV.H * VCV.K, (p) => fxVaultScene(p, ch, st, VCV), [0.12, VCV.Y0 + VCV.W / 2, VCV.Z1 - VCV.H / 2], VCV.W, VCV.H,
      { mode: "wall", yaw: Math.PI / 2, emit: 0.55, lit: 0.62, shadow: true });
    return v;
  };
  /** a pole held upright beside a standing vaulter (sole), on the side sx */
  const poleUp = (sole: V3, sx: number, col: string) => S.fx(`pole|${col}|0`, 1200, 240, (p) => fxPole(p, 0, col), [sole[0] + sx * 0.36, sole[1] - 0.05, 2.2], 4.55, 0.91, { roll: Math.PI / 2, emit: 0.9, lit: 0.3, shadow: true });

  /** the crossbar at 6 m (drawn at the pegs, z 4.90); knocked off at frame hit: it drops onto the mat and bounces */
  const pbar = (hit = -1) => { let y = PB, z = 4.9, r = 0;
    if (hit >= 0 && f >= hit) { const t = Math.min(1, (f - hit) / 11); z = lerp(4.9, 0.92, t * t); y = PB + 0.7 * t; r = t < 1 ? 0.35 * Math.sin(Math.PI * t) : 0.03;
      if (t >= 1) { const b = (f - hit - 11) / 6; if (b < 1) z += 0.18 * Math.abs(Math.sin(b * Math.PI)) * (1 - b); } }
    S.fx("pbar", 1400, 40, fxBar, [0, y, z], 4.6, 0.13, { mode: "wall", yaw: 0, roll: r, emit: 0.85, lit: 0.3, shadow: true }); };
  /** the boy's broom vault: the figure and the broom on one card in the plane x = 0 */
  const kidFig = (t0: number) => {
    const v = kidVault(f, t0);
    const pose: Pose = { expr: v.expr, facing: v.facing, seed: 11, blink: lidAt(f, 11), ...(v.legA ? { legA: v.legA } : { legs: v.legs, phase: v.phase }) };
    const st: VS = { tip: v.tip, grip: v.grip, sag: 0, col: "#b5713a", hip: v.hip, th: v.th, pose, hands: v.hands, broom: true };
    S.fx(`kv|${fkey(st)}`, VCB.W * VCB.K, VCB.H * VCB.K, (p) => fxVaultScene(p, PACOK, st, VCB), [0.0, VCB.Y0 + VCB.W / 2, VCB.Z1 - VCB.H / 2], VCB.W, VCB.H,
      { mode: "wall", yaw: Math.PI / 2, emit: 0.58, lit: 0.6, shadow: true });
    return v;
  };
  const FWC = ["#ffd21a", "#ff4f9a", "#3fe0ff", "#7ee08a", "#ff7a10"];
  /** fireworks in the night sky over the stands */
  const fireworks = (y: number, z: number, n = 4) => { for (let k = 0; k < n; k++) { const per = 26 + 7 * k, t = ((f + k * 11) % per) / per, c = FWC[k % 5];
    S.fx(`fw|${c}|${Math.round(t * 16)}`, 300, 300, (p) => fxFirework(p, Math.round(t * 16) / 16, c), [-7 + 14 * hs(k, 3) + 1.5 * Math.sin(Math.floor((f + k * 11) / per) * 2.1 + k), y + 4 * hs(k, 8), z + 4 * hs(k, 4)], 4.2, 4.2, { emit: 2.2 }); } };
  const steam = (head: V3, a: number) => { if (f < a) return; const s = pop(f, a, 5), w = 0.04 * Math.sin(f / 2);
    S.fx("steam", 300, 200, fxSteam, [head[0] + w, head[1], head[2] + 0.12 + 0.06 * ((f - a) % 10) / 10], 0.5 * s, 0.33 * s, { emit: 1 }); };
  /** the broom (straight or bent) as a card: centre c, length L, roll r */
  const broom = (c: V3, L: number, r: number, bend = 0, o: Partial<Card> = {}) => S.fx(`broom|${q(bend, 20)}`, 1200, 300, (p) => fxBroom(p, bend), c, L, L / 4, { roll: r, emit: 0.9, lit: 0.4, shadow: true, ...o });

  const PP: V3 = [0, PC + 0.5, 0.6];   // the top step of the podium
  const BR = -1.45;                     // roll of the broom held upright, straw down
  switch (id) {
    // ================================================= the hook: the night podium
    case 1: {   // "Si le robas la escoba...": Paco alone on the top step; the broom pops into his hand
      S.crowd = 1; const e = f >= W.escoba0;
      G(PACO, 1, PP, { expr: e ? "grin" : "smile", armL: "up", armR: e ? "front" : "up", look: 0 });
      if (e) { const s = pop(f, W.escoba0, 6); broom([PP[0] + 0.34, PP[1] - 0.05, PP[2] + 0.8], 1.45 * s, BR, 0, {}); S.impact([PP[0] + 0.45, PP[1] - 0.1, 1.2], W.escoba0, 0.5, "#ffffff"); S.sparkle([PP[0] + 0.34, PP[1] - 0.1, 1.6], 0.5, 4, 0.1); }
      fireworks(214, 16, 4);
      break;
    }
    case 2: {   // "...a tu abuela": close; he looks over his shoulder, sweating
      S.crowd = 1; const a = f >= W.abuela0;
      G(PACO, 1, PP, { expr: a ? "nervous" : "grin", armL: a ? "chin" : "up", armR: "front", look: a ? -0.7 : 0, sweat: a ? 1 : 0 });
      broom([PP[0] + 0.34, PP[1] - 0.05, PP[2] + 0.8], 1.45, BR, 0, {});
      if (a) { S.impact([-0.28, PC + 0.4, 2.35], W.abuela0, 0.4, "#ffffff"); S.q([-0.3, PC + 0.4, 2.45], W.abuela0 + 2, 0.32); }
      fireworks(214, 16, 3);
      break;
    }
    case 3: {   // "...puedes ganar un oro olímpico": the gold pops
      S.crowd = 1; const P: V3 = [0.1, PC + 0.5, 0.6], o = f >= W.oro;
      G(PACO, 1, [P[0], P[1], P[2] + (o ? bob(0, 0.04, 3) : 0)], { expr: o ? "laugh" : "shock", armL: o ? "up" : "hang", armR: o ? "up" : "chin", look: 0 });
      medal(P, W.oro, 1.05);
      if (o) { S.impact([0.45, PC + 0.3, 1.15], W.oro, 0.55, "#ffffff"); S.sparkle([0.1, PC + 0.4, 2.2], 0.8, 5, 0.1); }
      fireworks(214, 16, 4);
      break;
    }
    case 4: {   // "...o dos": Toni leaps in beside him, a second gold
      S.crowd = 1;
      const P: V3 = [-0.36, PC + 0.5, 0.6], T: V3 = [0.36, PC + 0.5, 0.6];
      const t = ramp(f, 92, W.odos + 2), x = lerp(2.4, T[0], smooth(t)), zz = 0.6 + (t < 1 ? Math.sin(Math.PI * t) * 0.9 : bob(1.4, 0.04, 3)), on = f >= W.amigo;
      G(PACO, 1, [P[0], P[1], P[2] + bob(0, 0.04, 3)], { expr: on ? "laugh" : "shock", armL: "up", armR: on ? "reach" : "hang", look: 0.6 });
      G(TONI, 2, [x, T[1], zz], t < 1 ? { legs: "run", phase: f / 5, facing: -1, expr: "laugh", armL: "up", armR: "up" } : { expr: "laugh", armL: "reach", armR: "up", look: -0.6 }, { roll: t < 1 ? 0.3 * Math.sin(Math.PI * t) : 0 });
      medal(P, 0); if (t >= 1) medal(T, W.amigo);
      if (on) { S.impact([0.36, PC + 0.35, 1.65], W.amigo, 0.8, "#ffffff"); S.sparkle([0, PC + 0.4, 2.3], 0.9, 6, 0.12); }
      if (on) confetti([0, PC + 0.2, 0.6], W.amigo, 18, 2.6, 2.6);
      fireworks(214, 16, 4);
      break;
    }
    // ================================================= the village, twenty years earlier
    case 5: {   // the boys run up the street (along +y, the houses on both sides)
      const y = (f0: number) => lerp(-0.5, 4.4, clamp01((f - f0) / 36));
      G(PACOK, 11, [-1.25, y(119), 0], { legs: "run", phase: f / 4.5, facing: 1, expr: "laugh", armL: "up", armR: "front" });
      G(TONIK, 12, [-1.7, y(121) - 0.4, 0], { legs: "run", phase: f / 4.5 + 0.4, facing: 1, expr: "grin", armL: "front", armR: "up" });
      S.impact([-1.25, y(119), 1.45], W.paco, 0.6, "#ffffff"); S.impact([-1.7, y(121) - 0.4, 1.45], W.toni, 0.6, "#ffffff");
      break;
    }
    case 6: {
      S.icon("sign3", 300, 360, fxSign3, cam, 0, 0.35, 1.2, W.tres, 1e9, 4.2);
      S.impact(hud(cam, 0, 0.35, 4.22), W.tres, 1.6, "#ffffff");
      if (f >= W.tres) S.sparkle(hud(cam, 0, 0.4, 4.2), 0.7, 4, 0.14);
      break;
    }
    case 7: {
      const v = kidFig(JUMP.kid), u = f - JUMP.kid;
      G(TONIK, 12, [-1.0, 97.1, 0], { expr: u > 9 ? "laugh" : "grin", armL: u > 9 ? "up" : "front", armR: u > 9 ? "up" : "front", look: 0.6 });
      if (u > 8 && u < 18) S.sparkle([0, v.hip[0], v.hip[1] + 0.2], 0.5, 4, 0.1);
      if (u >= 20) S.puffs([0.2, 101.0, 1.0], JUMP.kid + 20, 0.8);
      break;
    }
    case 8: {
      const mad = f >= W.abuela;
      G(ABU, 21, [0.4, 201.4, 0], { expr: mad ? "stern" : "neutral", armL: "hip", armR: mad ? "hip" : "hang", look: mad ? 0 : -0.7, tilt: mad ? 0.03 * Math.sin(f / 2) : 0 });
      S.q([-0.62, 202.8, 1.5], W.escoba, 0.3);
      if (mad) { S.bang([0.78, 201.35, 1.85], W.abuela, 0.34); steam([0.4, 201.35, 1.95], W.abuela + 3); }
      break;
    }
    // ================================================= the Olympic final, at night
    case 9: {
      S.crowd = 1; pbar();
      S.icon("cal|+20", 300, 340, (p) => fxCalendar(p, "+20", "#ff4f9a"), cam, 0, 0.9, 0.95, W.veinte, W.final - 3, 4.0);
      S.impact(hud(cam, 0, 0.9, 4.02), W.veinte, 1.4, "#ffffff");
      fireworks(116, 14, 5);
      break;
    }
    case 10: case 11: {
      const p = id === 10, P: V3 = p ? [-0.4, 94.0, 0] : [0.4, 94.0, 0], ch = p ? PACO : TONI, seed = p ? 1 : 2;
      pbar();
      const clap = p && f < 336 && Math.floor(f / 3) % 2 === 0;
      G(ch, seed, P, { expr: p ? "stern" : f >= W.pertiga ? "grin" : "stern", armL: p ? (clap ? "front" : "low") : "hip", armR: p ? (clap ? "front" : "low") : f >= W.pertiga ? "up" : "hip", look: p ? 0.4 : -0.4 });
      poleUp(P, p ? -1 : 1, p ? POLEC.paco : POLEC.toni);
      if (p) S.puffs([P[0], P[1] - 0.15, 1.15], 324, 0.55);
      else { S.impact([P[0] + 0.3, P[1] - 0.1, 2.3], W.pertiga, 0.55, "#ffffff"); if (f >= W.pertiga) S.sparkle([P[0], P[1] - 0.1, 1.8], 0.45, 4, 0.08); }
      break;
    }
    case 12: {
      S.crowd = f >= W.metros ? 1 : 0; pbar();
      S.icon("h|6,00", 380, 200, (p) => fxHeight(p, "6,00"), cam, 0, -0.15, 0.5, W.seis, 1e9, 3.6);
      S.impact(hud(cam, 0, -0.15, 3.62), W.seis, 1.1, "#ffffff");
      break;
    }
    case 13: case 14: {
      const p = id === 13; pbar();
      const v = vaultFig(p ? PACO : TONI, p ? 1 : 2, p ? JUMP.paco : JUMP.toni, p ? POLEC.paco : POLEC.toni);
      S.crowd = v.ph === "over" || v.ph === "fall" ? 1 : 0;
      if (v.ph === "over") S.sparkle(v.C, 0.6, 4, 0.12);
      break;
    }
    case 15: {
      pbar();
      G(PACO, 1, [-0.45, 97.2, 0], { expr: "nervous", armL: "hip", armR: "hip", look: 0.3, sweat: f >= W.diez ? 2 : 1 });
      G(TONI, 2, [0.45, 97.2, 0], { expr: "nervous", armL: "hang", armR: "chin", look: -0.3, sweat: f >= W.diez ? 2 : 1 });
      S.icon("h|6,10", 380, 200, (p) => fxHeight(p, "6,10"), cam, 0, 0.95, 0.42, W.seis2, 1e9, 3.4);
      S.impact(hud(cam, 0, 0.95, 3.42), W.diez, 1.0, "#ffffff");
      break;
    }
    case 16: case 17: {
      const p = id === 16, tp = p ? JUMP.pacoF : JUMP.toniF, hit = tp + 26;
      pbar(hit);
      vaultFig(p ? PACO : TONI, p ? 1 : 2, tp, p ? POLEC.paco : POLEC.toni, true);
      S.impact([0, PB, 4.9], hit, 1.2, "#ffffff");
      S.icon("cross", 200, 200, fxCross, cam, p ? -0.35 : 0.35, 0.9, 0.42, p ? W.fallan : 466, 1e9, 3.4);
      if (!p) S.icon("cross", 200, 200, fxCross, cam, -0.35, 0.9, 0.42, 460, 1e9, 3.4);
      break;
    }
    case 18: {
      S.fx("pbar", 1400, 40, fxBar, [0, 100.55, 0.88], 4.6, 0.13, { mode: "flat", yaw: 0.05, emit: 0.85, lit: 0.3 });
      G(PACO, 1, [-0.5, 101.0, 0.85], { legs: "sit", expr: "dazed", armL: "front", armR: "front", look: 0.4 });
      G(TONI, 2, [0.5, 101.0, 0.85], { legs: "sit", expr: "dazed", armL: "front", armR: "front", look: -0.4 });
      S.stars([-0.5, 100.95, 2.05], 474, 0.5, true); S.stars([0.5, 100.95, 2.05], 478, 0.5, true);
      S.icon("eq", 300, 220, fxEq, cam, 0, 0.62, 0.38, W.empate, 1e9, 3.2);
      S.impact(hud(cam, 0, 0.62, 3.22), W.empate, 1.0, "#ffffff");
      break;
    }
    case 19: {
      const up = f >= W.propone;
      G(JUEZ, 5, [4.3, 96.7, 0], { expr: up ? "grin" : "neutral", armL: "front", armR: up ? "up" : "front", holdL: "pad", holdR: up ? "finger" : undefined, look: -0.2 });
      S.icon("jumpoff", 460, 360, fxJumpOff, cam, -0.12, 0.55, 0.5, W.desempate, 1e9, 2.4);
      S.impact(hud(cam, -0.12, 0.55, 2.42), W.desempate, 0.9, "#ffffff");
      break;
    }
    case 20: case 26: {
      const p26 = id === 26, sh = !p26 && f >= W.falle, joy = p26 && f >= W.oro2;
      const P: V3 = [-0.36, 95.3, 0], T: V3 = [0.36, 95.6, 0];
      const ex = p26 ? (joy ? "laugh" : "shock") : sh ? "shock" : "nervous";
      G(PACO, 1, P, { expr: ex, armL: joy ? "up" : "hang", armR: joy ? "up" : "hang", look: 0.4, sweat: p26 ? 0 : 2 });
      G(TONI, 2, T, { expr: ex, armL: joy ? "up" : "hang", armR: joy ? "up" : "hang", look: -0.4, sweat: p26 ? 0 : 2 });
      if (!p26) { const th = pop(f, W.saltar, 8); if (th > 0) S.fx("thinkEndless", 620, 460, (p) => fxThink(p, thinkEndless), hud(cam, 0, 0.5, 2.6), 0.8 * th, 0.6 * th, { emit: 1 }); }
      else { S.icon("medal|0", 300, 420, (p) => fxMedal(p, 1), cam, -0.3, 0.52, 0.42, W.oro2, 1e9, 2.4); S.icon("medal|0", 300, 420, (p) => fxMedal(p, 1), cam, 0.3, 0.52, 0.42, W.dos2, 1e9, 2.4);
        S.impact(hud(cam, -0.3, 0.52, 2.42), W.oro2, 0.8, "#ffffff"); S.impact(hud(cam, 0.3, 0.52, 2.42), W.dos2, 0.8, "#ffffff");
        if (joy) S.sparkle(hud(cam, 0, 0.5, 2.4), 0.5, 5, 0.06); }
      break;
    }
    case 21: {
      const up = f >= W.pregunta;
      G(TONI, 2, [3.45, 96.55, 0], { expr: up ? "grin" : "neutral", armL: "hang", armR: up ? "up" : "hang", holdR: up ? "finger" : undefined, look: 0.7 });
      S.q([3.66, 96.45, 1.98], W.pregunta + 2, 0.26);
      break;
    }
    case 22: {
      const two = f >= W.dos;
      G(TONI, 2, [3.45, 96.55, 0], { expr: two ? "laugh" : "grin", armL: "hang", armR: "up", holdR: "finger", look: 0.7 });
      G(JUEZ, 5, [4.32, 96.7, 0], { expr: two ? "shock" : "neutral", armL: "front", armR: "front", holdR: "pad", look: -0.7, sweat: two ? 1 : 0 });
      S.icon("ask2", 460, 360, fxAskTwo, cam, -0.05, 0.6, 0.55, W.quedamos - 6, 1e9, 2.8);
      S.impact(hud(cam, -0.05, 0.6, 2.82), W.dos, 1.0, "#ffffff");
      break;
    }
    case 23: {
      G(JUEZ, 5, [4.3, 96.7, 0], { expr: "shock", armL: "front", armR: "front", holdR: "pad", look: 0, sweat: 2 });
      S.q([4.55, 96.6, 1.98], W.espera, 0.28);
      S.q([4.05, 96.6, 1.92], W.puede, 0.2);
      break;
    }
    case 24: case 25: {
      const k = f < 704 ? 0 : f < W.desempate2 - 4 ? 1 : f < 760 ? 2 : 3, g = k === 3;
      G(JUEZ, 5, [4.3, 96.95, 0], { expr: g ? "grin" : k ? "neutral" : "shock", armL: "front", armR: "front", look: 0 });
      const s = (id === 25 ? 1 : pop(f, 698, 5)) * 0.92, sw = f >= 704 && f < 707 ? 0.8 : 1;
      S.fx(`book|${k}`, 560, 400, (p) => fxBook(p, k), [4.3, 96.35, 1.3], 0.7 * s * sw, 0.5 * s, { emit: 1, shadow: true });
      S.impact([4.3, 96.3, 1.32], 704, 0.9, "#ffffff");
      S.impact([4.3, 96.3, 1.32], W.desempate2 - 4, 0.9, "#ffffff"); S.impact([4.3, 96.3, 1.32], 760, 1.1, "#ffffff");
      if (g) S.sparkle([4.3, 96.3, 1.35], 0.45, 5, 0.08);
      break;
    }
    case 27: {
      const sh = f >= W.mano, sk = sh ? 0.03 * Math.sin(f * 1.3) : 0;
      G(PACO, 1, [-0.34, 96.0, sh ? Math.abs(sk) : 0], { facing: 1, expr: sh ? "laugh" : "smile", armL: "hang", armR: "reach", look: 1 });
      G(TONI, 2, [0.34, 96.0, sh ? Math.abs(sk) : 0], { facing: -1, expr: sh ? "laugh" : "smile", armL: "reach", armR: "hang", look: -1 });
      S.impact([0, 95.95, 1.05], W.mano, 0.45, "#ffffff");
      if (sh) S.sparkle([0, 95.9, 1.1], 0.3, 4, 0.06);
      break;
    }
    case 28: {
      S.crowd = 1;
      const P: V3 = [-0.45, PC + 0.5, 0.6], T: V3 = [0.45, PC + 0.5, 0.6];
      G(PACO, 1, [P[0], P[1], P[2] + bob(0, 0.06, 3)], { expr: "laugh", armL: "up", armR: "up", look: 0.3 });
      G(TONI, 2, [T[0], T[1], T[2] + bob(1.5, 0.06, 3)], { expr: "laugh", armL: "up", armR: "up", look: -0.3 });
      medal(P, W.dos3); medal(T, W.oros);
      confetti([0, PC + 0.2, 0.6], 834, 18, 2.6, 3.0);
      S.impact([0, PC, 2.4], W.oros, 1.4, "#ffffff");
      fireworks(214, 16, 5);
      break;
    }
    // ================================================= back in the village
    case 29: {
      const cel = f >= W.pueblo2;
      S.fx(`tv|${Math.floor(f / 3) % 8}`, 450, 340, (p) => fxTVTwo(p, (Math.floor(f / 3) % 8) / 8), [1.6, 202.19, 1.1], 0.45, 0.34, { mode: "wall", yaw: 0, emit: 1.3, lit: 0 });
      G(VEC1, 31, [0.15, 201.5, cel ? bob(0, 0.12, 2.5) : 0], { expr: cel ? "laugh" : "smile", armL: cel ? "up" : "hang", armR: cel ? "up" : "hang", look: 0.5 });
      G(VEC2, 32, [-0.45, 201.25, cel ? bob(1, 0.12, 2.5) : 0], { expr: cel ? "laugh" : "smile", armL: cel ? "up" : "hang", armR: cel ? "wave" : "hang", look: 0.5 });
      G(ABU, 21, [0.62, 200.8, 0], { expr: f >= W.abuela2 ? "stern" : "neutral", armL: "hip", armR: "hip", look: -0.4 });
      if (cel) confetti([0.1, 201.0, 0], W.pueblo2, 12, 2.4, 2.0);
      break;
    }
    case 30: {
      const pt = f >= W.devuelve;
      G(ABU, 21, [-0.3, 201.4, 0], { expr: "stern", armL: "hip", armR: pt ? "point" : "hip", look: 0, tilt: 0.02 * Math.sin(f / 3) });
      S.q([-0.02, 201.35, 1.55], W.quien, 0.26);
      steam([-0.3, 201.35, 1.78], W.cosa);
      break;
    }
    default: {
      const give = f >= W.escoba2, take = f >= 978;
      G(ABU, 21, [-0.4, 201.4, 0], { expr: take ? "smile" : give ? "shock" : "stern", armL: "hip", armR: take ? "reach" : "hip", look: 0.6 });
      G(PACO, 1, [0.3, 201.1, 0], { expr: "nervous", armL: "hang", armR: "chin", look: -0.6, sweat: 1 });
      G(TONI, 2, [0.95, 201.2, 0], { expr: take ? "grin" : "nervous", armL: give ? "front" : "hang", armR: "hang", look: -0.8, sweat: take ? 0 : 1 });
      medal([0.3, 201.1, 0], 0); medal([0.95, 201.2, 0], 0);
      if (give) { const s = pop(f, W.escoba2, 6), x = take ? lerp(0.72, -0.08, smooth(ramp(f, 978, 986))) : 0.72;
        broom([x, 200.85, take ? 0.62 : 0.72], 1.25 * s, take ? 1.4 : 1.3, 1, {}); S.impact([0.85, 200.9, 1.65], W.escoba2, 0.45, "#ffffff"); if (f < W.escoba2 + 14) S.sparkle([0.72, 200.9, 1.2], 0.5, 4, 0.08); }
      break;
    }
  }
  void fxQ; void fxFlash; void fxDust; void fxTear; void fxPuff; void fxStars; void fxNote; void lerp3; void figure; void Pen; void fxThink; void WALL;
  return { cam, cards: S.cards, crowd: S.crowd, props: S.props, lights: S.lights, hide: S.hide };
};
