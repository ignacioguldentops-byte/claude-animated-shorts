// Staging of the "dos oros" reel: for shot id at frame f, the doodle cards (figures + gags) and the per-frame set controls.
// Pure function of (id, f).
import { Pen, figure, Char, Pose } from "./toon";
import { fxQ, fxFlash, fxConfetti, fxThink } from "./props";
import { fxDust, fxBang } from "./fx2";
import { fxImpact, fxHeart } from "./fx3";
import { fxCalendar, fxBoltVs } from "./fx4";
import { fxTear } from "./fx5";
import { fxMedal, fxBar, fxPole, fxBook, fxAskTwo, fxJumpOff, fxCast, fxEq, fxCross, fxHeight, fxGoldQ, fxX4, fxThumb, thinkHug } from "./fx7";
import { BAR, TAM, KAT, NIN, JUEZ, JUEZ2, OTRO } from "./cast";
import { V3, W, JUMP, VK, ramp, lerp, lerp3, smooth, clamp01, camAt, Cam, vault, PB, PC } from "./story";
import { fxPuff, fxStars, fxNote } from "./toon";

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
const POLEC = { kat: "#ff4f9a", nin: "#ffd21a" };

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
  // ---------------- the high jump bar: static, or knocked off at frame `hit`
  const hbar = (z = 2.37, hit = -1) => { let y = 1.3, zz = z, r = 0; if (hit >= 0 && f >= hit) { const t = Math.min(1, (f - hit) / 9); zz = lerp(z, 0.8, t * t); y = 1.3 + 0.4 * t; r = t < 1 ? 0.3 * Math.sin(Math.PI * t) : 0.04; }
    S.fx("hbar", 1400, 40, fxBar, [0, y, zz], 4.2, 0.12, { mode: "wall", yaw: 0, roll: r, emit: 0.85, lit: 0.3, shadow: true }); };
  const pbar = () => S.fx("pbar", 1400, 40, fxBar, [0, PB, 4.9], 4.6, 0.13, { mode: "wall", yaw: 0, emit: 0.85, lit: 0.3, shadow: true });
  // ---------------- a flop: approach on a J curve, take-off at t0, horizontal over the bar, on the back on the mat
  const flop = (ch: Char, seed: number, t0: number, o: { dir: -1 | 1; land: [number, number]; fail?: boolean; k?: number }) => {
    const k = o.k ?? 1, u = (f - t0) / k, d = o.dir, TO: [number, number] = [-d * 0.55, 0.65], ST: [number, number] = [-d * 2.5, -1.7];
    if (u < 0) { const s = clamp01((u + 12) / 12), x = lerp(ST[0], TO[0], s), y = lerp(ST[1], TO[1], s ** 1.8);
      G(ch, seed, [x, y, 0], { legs: u < -12 ? "stand" : "run", phase: f / 6, facing: d, expr: "stern", armL: "hang", armR: "hang" }); return; }
    const apex = o.fail ? 2.6 : 2.92, s = Math.min(1, u / 14), rr = -d * (Math.PI / 2) * smooth(s / 0.4);
    let C: V3;
    if (u <= 14) { const z = s < 0.45 ? 1.0 + (apex - 1.0) * (1 - ((0.45 - s) / 0.45) ** 2) : apex - (apex - 1.08) * ((s - 0.45) / 0.55) ** 2;
      C = [lerp(TO[0], o.land[0], s), 0.65 + (o.land[1] - 0.65) * s ** 1.3, z]; }
    else { const b = u < 22 ? 0.1 * Math.abs(Math.sin(((u - 14) / 8) * Math.PI)) * (1 - (u - 14) / 8) : 0; C = [o.land[0], o.land[1], 1.08 + b]; }
    const done = u > 14, pose: Pose = done ? (o.fail ? { expr: "pained", armL: "hang", armR: "hang" } : { expr: "laugh", armL: "up", armR: "up" })
      : { expr: o.fail && s > 0.45 ? "shock" : "stern", armL: "hang", armR: "hang", legs: s < 0.3 ? "run" : "stand", phase: 0.25 };
    figAt(ch, seed, C, 0.82, rr, pose);
    if (u > 14 && u < 20 && !o.fail) S.puffs([C[0], C[1] - 0.2, 0.95], t0 + 14 * k, 1.0);
  };
  // ---------------- a pole vault (kinematics in story.ts), with the pole card in the runway plane
  const vaultFig = (ch: Char, seed: number, tp: number, k: number, col: string) => {
    const v = vault(f, tp, k), hu = v.arms === "up" ? 1.29 : 0.9;
    const pose: Pose = v.ph === "wait" ? { expr: "stern", armL: "front", armR: "front", facing: 1 } : v.ph === "run" ? { legs: "run", phase: f / (5 * k), facing: 1, expr: "stern", armL: v.arms, armR: v.arms }
      : v.ph === "swing" ? { expr: "stern", armL: "up", armR: "up", legs: "stand" } : v.ph === "over" ? { expr: "grin", armL: "up", armR: "up" } : v.ph === "fall" ? { expr: "shock", armL: "up", armR: "up" } : { expr: "laugh", armL: "up", armR: "up" };
    if (v.H) figAt(ch, seed, v.H, hu, v.r, pose); else figAt(ch, seed, v.C, 0.82, v.r, pose);
    const dy = v.grip[1] - v.tip[1], dz = v.grip[2] - v.tip[2], L = Math.hypot(dy, dz), wd = (L * 1200) / 1160, bq = Math.round(v.bend * 12) / 12;
    S.fx(`pole|${col}|${bq}`, 1200, 240, (p) => fxPole(p, -bq, col), [0.12, (v.tip[1] + v.grip[1]) / 2, (v.tip[2] + v.grip[2]) / 2], wd, wd * 0.2,
      { mode: "wall", yaw: Math.PI / 2, roll: Math.atan2(dz, dy), emit: 0.9, lit: 0.3, shadow: true });
    return v;
  };
  /** a pole held upright beside a standing vaulter (sole), on the side sx */
  const poleUp = (sole: V3, sx: number, col: string) => S.fx(`pole|${col}|0`, 1200, 240, (p) => fxPole(p, 0, col), [sole[0] + sx * 0.36, sole[1] - 0.05, 2.2], 4.55, 0.91, { roll: Math.PI / 2, emit: 0.9, lit: 0.3, shadow: true });

  const B0: V3 = [-0.55, -0.6, 0], T0: V3 = [0.55, -0.6, 0];
  switch (id) {
    // ------------------------------------------------ Tokyo: the high jump
    case 1: {
      const ask = f >= W.pregunta, hit = f >= W.juez;
      hbar();
      G(BAR, 1, [-0.55, -0.6, 0], { expr: ask ? "smile" : "neutral", armL: "hang", armR: ask ? "up" : "hang", holdR: ask ? "finger" : undefined, look: 0.7 });
      G(JUEZ, 5, [0.65, -0.3, 0], { expr: hit ? "shock" : "neutral", armL: "front", armR: "front", holdR: "pad", look: -0.6, sweat: hit ? 1 : 0 });
      S.q([-0.62, -0.62, 2.3], W.pregunta, 0.4);
      S.impact([0.62, -0.35, 1.7], W.juez, 0.9, "#ffffff");
      break;
    }
    case 2: {
      const g = f >= W.ganar, o = f >= W.oro;
      G(BAR, 1, [-0.12, -0.4, 0], { expr: o ? "laugh" : g ? "shock" : "smile", armL: o ? "up" : "hang", armR: o ? "up" : "hang", look: 0 });
      S.icon("medal|0", 300, 420, (p) => fxMedal(p, 1), cam, 0, 0.62, 0.95, W.ganar, 1e9, 3.0);
      S.impact(hud(cam, 0, 0.5, 3.02), W.olimpico, 1.4, "#ffffff");
      if (o) S.sparkle(hud(cam, 0, 0.55, 3.0), 0.5, 5, 0.1);
      break;
    }
    case 3: {
      S.crowd = f >= JUMP.otro + 10 ? 1 : 0;
      hbar();
      flop(OTRO, 7, JUMP.otro, { dir: -1, land: [-0.3, 2.7] });
      S.icon("cal|2021", 300, 340, (p) => fxCalendar(p, "2021"), cam, 0, 1.05, 0.62, W.tokio, JUMP.otro - 6, 3.2);
      if (f >= JUMP.otro + 8) S.sparkle([-0.3, 2.6, 1.6], 0.8, 4, 0.13);
      break;
    }
    case 4: {
      const wave = f >= W.catari;
      hbar();
      G(BAR, 1, [-0.1, -0.4, 0], { expr: wave ? "grin" : "smile", armL: "hip", armR: wave ? "wave" : "hip", look: 0 });
      S.impact([-0.1, -0.45, 1.6], W.barshim, 1.0, "#ffffff");
      if (wave) S.sparkle([-0.1, -0.45, 1.55], 0.6, 4, 0.09);
      break;
    }
    case 5: {
      const up = f >= W.italiano;
      hbar();
      G(TAM, 2, [0.1, -0.4, up ? bob(0, 0.06, 3) : 0], { expr: up ? "laugh" : "grin", armL: up ? "up" : "hip", armR: up ? "up" : "hip", look: 0 });
      S.impact([0.1, -0.45, 1.6], W.tamberi, 1.0, "#ffffff");
      if (up) S.sparkle([0.1, -0.45, 1.55], 0.6, 4, 0.09);
      break;
    }
    case 6: {
      const fr = f >= W.amigos;
      hbar();
      G(BAR, 1, B0, { expr: fr ? "laugh" : "stern", armL: "hip", armR: fr ? "reach" : "hip", look: 0.8 });
      G(TAM, 2, T0, { expr: fr ? "laugh" : "stern", armL: fr ? "reach" : "hip", armR: "hip", look: -0.8 });
      if (!fr && f >= W.rivales) { const s = pop(f, W.rivales, 5); S.fx(`vs|${f % 4 < 2 ? 0 : 1}`, 200, 300, fxBoltVs, [0, -0.62, 1.75], 0.3 * s, 0.45 * s, { roll: f % 4 < 2 ? 0.1 : -0.1, emit: 1.6 }); }
      if (fr) { const s = pop(f, W.amigos, 6); S.fx("heart", 200, 200, (p) => fxHeart(p, false), [0, -0.62, 1.95 + 0.04 * Math.sin(f / 4)], 0.36 * s, 0.36 * s, { emit: 1 }); S.sparkle([0, -0.62, 1.9], 0.35, 3, 0.08); }
      break;
    }
    case 7: {
      S.crowd = (f >= JUMP.bar7 + 9 && f < JUMP.tam7) || f >= JUMP.tam7 + 9 ? 1 : 0;
      hbar();
      flop(BAR, 1, JUMP.bar7, { dir: -1, land: [-0.5, 3.5] });
      flop(TAM, 2, JUMP.tam7, { dir: 1, land: [0.6, 2.4] });
      S.icon("h|2,37", 380, 200, (p) => fxHeight(p, "2,37"), cam, 0, 1.12, 0.34, W.d237, 1e9, 3.2);
      S.impact(hud(cam, 0, 1.12, 3.22), W.d237, 0.9, "#ffffff");
      break;
    }
    case 8: {
      const hitF = JUMP.bar8 + 6;
      hbar(2.39, hitF);
      flop(BAR, 1, JUMP.bar8, { dir: -1, land: [-0.4, 2.7], fail: true });
      S.impact([0.3, 1.25, 2.4], hitF, 1.0, "#ffffff");
      S.icon("cross", 200, 200, fxCross, cam, -0.42, 0.95, 0.42, W.fallan + 2, 1e9, 3.2);
      S.icon("cross", 200, 200, fxCross, cam, 0.42, 0.95, 0.42, W.siguiente, 1e9, 3.2);
      break;
    }
    case 9: {
      hbar();
      G(BAR, 1, B0, { expr: "nervous", armL: "hip", armR: "hip", look: 0.6, sweat: 1 });
      G(TAM, 2, T0, { expr: "nervous", armL: "hip", armR: "hip", look: -0.6, sweat: 1 });
      S.icon("eq", 300, 220, fxEq, cam, 0, 0.55, 0.36, W.empate, 1e9, 3.2);
      S.impact(hud(cam, 0, 0.55, 3.22), W.empate, 1.0, "#ffffff");
      break;
    }
    case 10: {
      const pr = f >= W.propone;
      hbar();
      G(BAR, 1, [-0.75, -0.85, 0], { expr: "nervous", armL: "hang", armR: "hang", look: 0.8 });
      G(TAM, 2, [0.7, -0.85, 0], { expr: "nervous", armL: "hang", armR: "hang", look: -0.8 });
      G(JUEZ, 5, [0.05, -0.2, 0], { expr: pr ? "grin" : "neutral", armL: "hang", armR: pr ? "point" : "front", holdR: pr ? undefined : "pad", look: 0 });
      S.icon("jumpoff", 460, 360, fxJumpOff, cam, 0.18, 0.92, 0.6, W.propone, 1e9, 3.4);
      break;
    }
    case 11: {
      const ask = f >= W.pregunta2, two = f >= W.dos;
      hbar();
      G(BAR, 1, [-0.4, -0.7, 0], { expr: two ? "grin" : ask ? "smile" : "neutral", armL: "hang", armR: ask ? "up" : "hang", holdR: ask ? "finger" : undefined, look: 0.8 });
      G(JUEZ, 5, [0.55, -0.1, 0], { expr: two ? "shock" : "neutral", armL: "front", armR: "front", holdR: "pad", look: -0.8, sweat: two ? 1 : 0 });
      S.icon("ask2", 460, 360, fxAskTwo, cam, -0.12, 0.9, 0.62, W.puede, 1e9, 3.2);
      S.impact(hud(cam, -0.12, 0.9, 3.22), W.oros, 1.1, "#ffffff");
      break;
    }
    case 12: {
      hbar();
      G(JUEZ, 5, [0.62, -0.2, 0], { expr: "shock", armL: "front", armR: "front", holdR: "pad", look: 0, sweat: 1 });
      S.q([0.62, -0.25, 2.22], W.sepuede, 0.46);
      if (f >= W.yeso) S.q([0.25, -0.25, 2.1], W.yeso, 0.26);
      break;
    }
    case 13: {
      const k = f < W.norma ? 0 : f < W.renuncian ? 1 : f < W.ganan ? 2 : 3, g = f >= W.ganan;
      hbar();
      G(BAR, 1, [-0.72, -0.3, 0], { expr: g ? "laugh" : "nervous", armL: g ? "up" : "hang", armR: g ? "up" : "hang", look: 0.8 });
      G(TAM, 2, [0.72, -0.3, 0], { expr: g ? "laugh" : "nervous", armL: g ? "up" : "hang", armR: g ? "up" : "hang", look: -0.8 });
      G(JUEZ, 5, [0, -0.1, 0], { expr: g ? "grin" : "neutral", armL: "front", armR: "front", look: 0 });
      const s = k ? 1 : pop(f, 638, 6), sw = f >= W.norma && f < W.norma + 4 ? 0.7 : 1;
      const big = 1 + 0.45 * smooth(ramp(f, W.renuncian - 3, W.renuncian + 4));
      S.fx(`book|${k}`, 560, 400, (p) => fxBook(p, k), [0, -0.55, 1.08 + 0.2 * (big - 1)], 0.84 * s * sw * big, 0.6 * s * big, { emit: 1, shadow: true });
      S.impact([0, -0.55, 1.1], W.renuncian, 0.9, "#ffffff");
      S.impact([0, -0.55, 1.1], W.ganan, 1.2, "#ffffff");
      if (g) S.sparkle([0, -0.55, 1.15], 0.6, 5, 0.1);
      break;
    }
    case 14: {
      const T: V3 = [0.1, -0.5, 0];
      G(TAM, 2, T, { expr: "pained", armL: "hang", armR: "hang", holdR: "cane", look: 0, sweat: 1, tilt: 0.03 * Math.sin(f / 9) });
      S.fx("cast", 220, 320, fxCast, [T[0] - 0.1, T[1] - 0.06, 0.21], 0.29, 0.42, { emit: 0.9, lit: 0.3, shadow: true });
      S.icon("cal|2016", 300, 340, (p) => fxCalendar(p, "2016", "#16b050"), cam, -0.35, 0.9, 0.52, W.juegos, 1e9, 3.2);
      S.icon("cross", 200, 200, fxCross, cam, -0.35, 0.9, 0.42, W.anteriores, 1e9, 3.15);
      S.impact([T[0] - 0.1, T[1] - 0.1, 0.25], W.lesion, 0.8, "#ffffff");
      if (f >= W.lesion) S.tears([T[0], T[1], 1.5], W.lesion + 2);
      break;
    }
    case 15: {
      const T: V3 = [0.1, -0.5, 0], up = f >= W.escayola - 6;
      G(TAM, 2, T, { expr: up ? "laugh" : "grin", armL: "hip", armR: up ? "up" : "front", look: 0 });
      const z = up ? lerp(1.2, 1.95, smooth(ramp(f, W.escayola - 6, W.escayola))) : 1.1;
      S.fx("cast", 220, 320, fxCast, [T[0] + 0.42, T[1] - 0.08, z], 0.36, 0.52, { roll: -0.25, emit: 0.95, lit: 0.3 });
      if (f >= W.escayola) S.sparkle([T[0] + 0.42, T[1] - 0.1, 1.95], 0.4, 4, 0.1);
      break;
    }
    case 16: {
      const hug = f >= W.brazos, gold = f >= W.amigo;
      S.crowd = hug ? 1 : 0;
      hbar();
      const Bp: V3 = [-0.4, -0.45, 0];
      G(BAR, 1, Bp, { expr: hug ? "laugh" : "grin", armL: hug ? "up" : "reach", armR: hug ? "up" : "reach", look: 0.6 });
      const t = ramp(f, W.otravez, W.brazos), x = lerp(1.25, -0.12, smooth(t)), zz = Math.sin(Math.PI * Math.min(1, t * 1.15)) * 0.9;
      if (!hug) G(TAM, 2, [f < W.otravez ? lerp(1.5, 1.25, ramp(f, 885, W.otravez)) : x, -0.75, f < W.otravez ? 0 : zz], { legs: "run", phase: f / 5, facing: -1, expr: "laugh", armL: "up", armR: "up" }, { roll: f < W.otravez ? 0 : 0.35 * Math.sin(Math.PI * t) });
      else G(TAM, 2, [-0.1, -0.75, 0.42 + bob(0, 0.05, 3)], { legs: "run", phase: 0.25, expr: "laugh", armL: "up", armR: "up", look: -0.6 }, { roll: 0.3 });
      S.fx("cast", 220, 320, fxCast, [1.1, -1.2, 0.012], 0.3, 0.42, { mode: "flat", roll: 0.6, emit: 0.85, lit: 0.4 });
      if (hug) { confetti([-0.4, -0.4, 0], W.brazos, 16, 2.6); S.impact([-0.4, -0.6, 1.9], W.brazos, 1.2, "#ffffff"); }
      if (gold) { medal(Bp, W.amigo); medal([-0.1, -0.78, 0.42], W.amigo + 3); }
      break;
    }
    // ------------------------------------------------ Budapest: the pole vault
    case 17: {
      S.crowd = f >= W.mundial ? 1 : 0;
      pbar();
      const K: V3 = [0.15, 90.6, 0], N: V3 = [-0.5, 90.25, 0];
      G(KAT, 3, K, { expr: "stern", armL: "front", armR: "front", look: 0 }); poleUp(K, 1, POLEC.kat);
      G(NIN, 4, N, { expr: "smile", armL: "up", armR: "up", look: 0.5 }); poleUp(N, -1, POLEC.nin);
      G(JUEZ2, 6, [1.1, 92.6, 0], { expr: "neutral", armL: "front", armR: "front", holdR: "pad", look: -0.5 });
      S.icon("cal|2023", 300, 340, (p) => fxCalendar(p, "2023", "#1f6fe8"), cam, 0, 1.0, 0.6, W.dosanos, W.mundial, 3.2);
      break;
    }
    case 18: case 20: {
      const kat = id === 18, tp = kat ? JUMP.katie : JUMP.nina, k = kat ? VK.katie : VK.nina;
      pbar();
      const v = vaultFig(kat ? KAT : NIN, kat ? 3 : 4, tp, k, kat ? POLEC.kat : POLEC.nin);
      const over = f >= tp + 26 * k;
      S.crowd = over ? 1 : 0;
      if (!kat) { S.icon("h|4,90", 380, 200, (p) => fxHeight(p, "4,90"), cam, -0.55, 1.15, 0.34, W.cinco, 1e9, 3.2); S.impact(hud(cam, -0.55, 1.15, 3.22), W.cinco, 0.9, "#ffffff"); }
      if (v.ph === "over") S.sparkle(v.C, 0.6, 4, 0.12);
      if (v.ph === "lie" && f < tp + 54 * k) S.puffs([0, 102.0, 1.0], tp + 44 * k, 1.2);
      break;
    }
    case 19: {
      pbar();
      const K: V3 = [-0.6, 94.6, 0], N: V3 = [0.6, 94.6, 0];
      G(KAT, 3, K, { expr: f >= W.keiti ? "grin" : "smile", armL: "hang", armR: f >= W.keiti && f < W.nina ? "wave" : "hang", look: 0.3 }); poleUp(K, -1, POLEC.kat);
      G(NIN, 4, N, { expr: f >= W.nina ? "grin" : "smile", armL: f >= W.nina ? "wave" : "hang", armR: "hang", look: -0.3 }); poleUp(N, 1, POLEC.nin);
      S.sparkle([-0.6, 94.5, 1.3], 0.55, 4, 0.08); if (f >= W.nina) S.sparkle([0.6, 94.5, 1.3], 0.55, 4, 0.08);
      break;
    }
    case 21: case 22: {
      const p22 = id === 22, ask = f >= W.piden, yes = f >= W.mismo;
      pbar();
      const K: V3 = [-0.8, 99.45, 0.85], N: V3 = [0.8, 99.45, 0.85];
      G(KAT, 3, K, { legs: "sit", expr: !p22 ? "shock" : yes ? "laugh" : ask ? "grin" : "smile", armL: "front", armR: p22 && ask ? "up" : "front", look: 0.5 });
      G(NIN, 4, N, { legs: "sit", expr: !p22 ? "shock" : yes ? "laugh" : ask ? "grin" : "smile", armL: p22 && ask ? "up" : "front", armR: "front", look: -0.5 });
      if (!p22) { S.icon("eq", 300, 220, fxEq, cam, 0, 0.35, 0.36, W.empatan, 1e9, 3.2); S.impact(hud(cam, 0, 0.35, 3.22), W.empatan, 1.0, "#ffffff"); }
      else {
        const th = pop(f, W.acuerdan, 8);
        if (th > 0) S.fx("thinkhug", 620, 460, (p) => fxThink(p, thinkHug), hud(cam, 0, 0.95, 3.6), 1.15 * th, 0.85 * th, { emit: 1 });
        S.icon("thumb", 220, 240, fxThumb, cam, 0, 0.12, 0.42, W.mismo, 1e9, 3.0);
        if (yes) S.sparkle(hud(cam, 0, 0.12, 3.0), 0.35, 4, 0.08);
      }
      break;
    }
    // ------------------------------------------------ the podium
    case 23: {
      S.crowd = 1;
      const K: V3 = [-0.6, PC + 0.5, 0.6], N: V3 = [0.6, PC + 0.5, 0.6];
      G(KAT, 3, [K[0], K[1], K[2] + bob(0, 0.06, 3)], { expr: "laugh", armL: "up", armR: "hang", look: 0.3 });
      G(NIN, 4, [N[0], N[1], N[2] + bob(1.5, 0.06, 3)], { expr: "laugh", armL: "hang", armR: "up", look: -0.3 });
      medal(K, W.dos2); medal(N, W.oros2);
      confetti([0, PC + 0.2, 0.6], 1241, 18, 2.6, 3.2);
      S.impact([0, PC, 2.2], W.oros2, 1.4, "#ffffff");
      break;
    }
    case 24: {
      const sh = f >= W.corta ? lerp(1, 0.55, smooth(ramp(f, W.corta, W.corta + 5))) : 1, s = pop(f, 1296, 8) * sh, h = 0.95 * s;
      S.fx("goldq", 200, 260, fxGoldQ, [0, PC + 0.45, 0.62 + h / 2 + 0.05 * Math.sin(f / 6)], h * 0.77, h, { roll: 0.08 * Math.sin(f / 9), emit: 1.1, lit: 0.2, shadow: true });
      if (f > 1300) S.sparkle([0, PC + 0.4, 1.1], 0.55, 5, 0.1);
      S.impact([0, PC + 0.4, 1.0], W.corta, 1.0, "#ffffff");
      break;
    }
    default: {
      S.crowd = 1;
      const X = [-1.14, -0.38, 0.38, 1.14], CH = [BAR, TAM, KAT, NIN];
      X.forEach((x, i) => { const sole: V3 = [x, PC + 0.5, 0.6 + (f >= W.oro2 ? bob(i * 1.3, 0.06, 3) : 0)];
        G(CH[i], i + 1, sole, { expr: f >= W.cuatro + i * 4 ? "laugh" : "grin", armL: i % 2 ? "hang" : "up", armR: i % 2 ? "up" : "hang", look: 0 });
        medal([x, PC + 0.5, 0.6], W.cuatro + i * 4, 0.9); });
      S.icon("x4", 320, 220, fxX4, cam, 0, 1.12, 0.42, W.cuatro, 1e9, 3.4);
      S.impact(hud(cam, 0, 1.12, 3.42), W.cuatro, 1.1, "#ffffff");
      if (f >= W.oro2) { confetti([0, PC + 0.2, 0.6], W.oro2, 20, 2.6, 3.4); S.sparkle([0, PC + 0.3, 1.6], 1.2, 6, 0.12); }
      break;
    }
  }
  void fxQ; void fxFlash; void fxDust; void fxTear; void fxPuff; void fxStars; void fxNote; void lerp3; void figure; void Pen;
  return { cam, cards: S.cards, crowd: S.crowd, props: S.props, lights: S.lights, hide: S.hide };
};
