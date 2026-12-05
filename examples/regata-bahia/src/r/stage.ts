// Staging of "la regata": at frame f, the doodle cards (crews, umpires, gags) and the per-frame set controls (boats, RIB).
// Pure function of f (the "shot" id only labels the narration sections).
import { Pen, figure, Char, Pose, Expr } from "./toon";
import { fxQ, fxFlash, fxConfetti } from "./props";
import { fxBang, fxDust } from "./fx2";
import { fxImpact } from "./fx3";
import { fxRosette, fxTear } from "./fx5";
import { fxPuff, fxStars, fxNote, fxSplash } from "./toon";
import { fxWind, fxDirty, fxTack, fxHorn, fxFlag, fxYield, fxPriority, fxSpin, fxRewind, fxTick } from "./fxr";
import { BRUNO, Y2, Y3, LOLA, B2, B3, UMP1, UMP2, COM } from "./cast";
import { V3, W, ramp, lerp, smooth, clamp01, camAt, Cam, tauAt, boat, toWorld, bobZ, rib, REPLAY } from "./story";
import { BState } from "./race";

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
const DG = Math.PI / 180;
const sgn = (x: number) => (x >= 0 ? 1 : -1);
export const FIN = { boat: [5.0, 47.5] as [number, number], mark: [-32, 47.5] as [number, number] };   // the finish line (moved in render)
export const COMP: V3 = [30.6, -4.8, 1.36];   // where the race officer stands on the committee boat

export const stage = (_id: number, f: number): Frame => {
  const S = new Stager(); S.f = f; const cam = camAt(_id, f), tau = tauAt(f);
  const sY = boat("Y", tau), sB = boat("B", tau), R = rib(tau);
  const G = (ch: Char, seed: number, pos: V3, pose: Pose = {}, o: Parameters<Stager["fig"]>[4] = {}) => S.fig(ch, seed, pos, pose, o);
  const camR = (P: V3): V3 => { const yaw = Math.atan2(cam.pos[0] - P[0], -(cam.pos[1] - P[1])); return [Math.cos(yaw), Math.sin(yaw), 0]; };
  /** screen roll of a card standing on a heeled boat */
  const rollOn = (s: { psi: number; heel: number }, P: V3) => { const h = s.heel * DG, p = s.psi * DG, u: V3 = [Math.sin(h) * Math.cos(p), Math.sin(h) * Math.sin(p), Math.cos(h)], r = camR(P);
    return Math.atan2(-(u[0] * r[0] + u[1] * r[1]), u[2]); };
  const at = (s: BState | { x: number; y: number; psi: number; heel: number }, l: V3, k: "Y" | "B" | "R"): V3 => toWorld(s, l, bobZ(k, tau));

  // ---------------------------------------------------------------- set controls: the two boats, the RIB, the finish line
  const rig = (k: "Y" | "B", s: BState, flat = false) => {
    const P = S.props; P[k + "x"] = s.x; P[k + "y"] = s.y; P[k + "z"] = bobZ(k, tau); P[k + "yaw"] = s.psi * DG; P[k + "heel"] = s.heel * DG;
    P[k + "boom"] = s.boom * DG; P[k + "jib"] = s.jib * DG; P[k + "sail"] = flat || s.luff > 0.45 || Math.abs(s.side) < 0.35 ? 0 : sgn(s.boom);
    P[k + "wake"] = Math.max(0.2, Math.min(1.5, s.v / 4.5));
  };
  const shadowed = tau > W.tapa + 4 && tau < W.vira - 4 && !REPLAY(f);
  rig("Y", sY); rig("B", sB, shadowed);
  S.props.Rx = R.x; S.props.Ry = R.y; S.props.Rz = bobZ("R", tau); S.props.Ryaw = R.psi * DG; S.props.Rwake = Math.max(0.2, Math.min(1.5, R.v / 5));
  S.props.FBx = FIN.boat[0]; S.props.FBy = FIN.boat[1]; S.props.FMx = FIN.mark[0]; S.props.FMy = FIN.mark[1];

  // ---------------------------------------------------------------- the crews
  type Crew = { ch: Char; seed: number; l: [number, number]; pose: Pose };
  const crew = (k: "Y" | "B", s: BState, cs: Crew[]) => {
    const w = -s.side, mid = Math.abs(s.side) < 0.75;
    for (const c of cs) {
      const lx = w * c.l[0], P = at(s, [lx, c.l[1], 0.35], k), r = rollOn(s, P);
      const pose: Pose = mid ? { ...c.pose, legs: "kneel", armL: "up", armR: "front", phase: f / 4 } : c.pose;
      G(c.ch, c.seed, P, pose, { roll: r });
    }
  };
  // expressions by beat
  const ex = (pairs: [number, Expr][], d: Expr): Expr => { let e = d; for (const [a, x] of pairs) if (f >= a) e = x; return e; };
  const live = !REPLAY(f);
  const eBruno = ex([[0, "grin"], [W.perder, "smile"], [W.ganando, "laugh"], [W.regata, "grin"], [W.bruno, "laugh"], [W.amarillo, "grin"], [W.bocina, "shock"], [W.salen, "laugh"],
    [W.delante, "grin"], [W.cruce, "grin"], [W.casi, "shock"], [W.bandera, "shock"], [W.bruno3, "nervous"], [W.vuelta, "pained"], [W.espera, "nervous"],
    [W.veras, "grin"], [W.veras + 70, "shock"], [W.preferencia, "nervous"], [W.bruno4, "dazed"], [W.lado, "pained"]], "grin");
  const eLola = ex([[0, "stern"], [W.regata, "smile"], [W.lola, "laugh"], [W.azul, "grin"], [W.salen, "laugh"], [W.tapa, "stern"], [W.vira, "grin"], [W.vuelve, "stern"],
    [W.casi, "shock"], [W.bandera, "smile"], [W.espera, "smile_closed"], [W.veras, "stern"], [W.veras + 70, "shock"], [W.preferencia, "grin"], [W.gana, "laugh"]], "smile");
  const wave = (a: number, b: number) => f >= a && f < b;
  crew("Y", sY, [
    { ch: BRUNO, seed: 1, l: [0.55, -3.05], pose: { expr: eBruno, armR: wave(W.bruno, W.bruno + 26) ? "wave" : "front", armL: f >= W.ganando - 4 && f < W.regata ? "up" : f >= W.vuelta && f < W.espera ? "chin" : "hang", look: 0, sweat: f >= W.casi && f < W.veras ? 1 : 0 } },
    { ch: Y2, seed: 2, l: [0.62, -2.0], pose: { expr: eBruno === "dazed" ? "dazed" : eBruno === "shock" ? "shock" : "grin", legs: "kneel", armL: "front", armR: "front", look: 0.4 } },
    { ch: Y3, seed: 3, l: [0.64, -1.0], pose: { expr: eBruno === "dazed" ? "dazed" : eBruno === "shock" ? "shock" : "smile", legs: "kneel", armL: "front", armR: wave(W.salen, W.salen + 20) ? "up" : "front", look: -0.3 } },
  ]);
  crew("B", sB, [
    { ch: LOLA, seed: 4, l: [0.55, -3.05], pose: { expr: eLola, armR: wave(W.lola, W.lola + 26) ? "wave" : "front", armL: f >= W.gana && f < W.gana + 60 ? "up" : "hang", look: 0, sweat: f >= W.tapa && f < W.vira ? 1 : 0 } },
    { ch: B2, seed: 5, l: [0.62, -2.0], pose: { expr: eLola === "laugh" ? "laugh" : eLola === "shock" ? "shock" : eLola === "stern" ? "stern" : "grin", legs: "kneel", armL: "front", armR: f >= W.gana ? "up" : "front", look: 0.3 } },
    { ch: B3, seed: 6, l: [0.64, -1.0], pose: { expr: eLola === "shock" ? "shock" : eLola === "stern" ? "nervous" : "smile", legs: "kneel", armL: f >= W.gana ? "up" : "front", armR: "front", look: -0.4 } },
  ]);
  // the umpires in the RIB; the yellow flag from "amarilla" (live only)
  const flagUp = live && tau >= W.amarilla - 2 && tau < 700;
  const u1 = at(R, [0.35, -0.9, 0.45], "R"), u2 = at(R, [-0.35, -0.6, 0.45], "R");
  G(UMP1, 7, u1, { expr: flagUp && f < W.bruno3 ? "whistle" : "stern", armR: flagUp ? "up" : "front", armL: "hang", look: -0.3 });
  G(UMP2, 8, u2, { expr: "stern", armL: "front", armR: "front", look: 0.3 });
  if (flagUp) { const s = pop(f, W.amarilla - 2, 6), r = camR(u1); S.fx(`flagY|${Math.round((f % 12) / 2)}`, 260, 320, (p) => fxFlag(p, "#ffd21a", (f % 12) / 12),
    [u1[0] + r[0] * 0.42, u1[1] + r[1] * 0.42, u1[2] + 2.35], 0.62 * s, 0.76 * s, { emit: 0.9, lit: 0.3, shadow: true }); }
  // the race officer with the horn
  G(COM, 9, COMP, { expr: f >= W.bocina - 4 && f < W.bocina + 20 ? "whistle" : "smile", armR: f >= W.bocina - 6 && f < W.bocina + 20 ? "mouth" : "hang", armL: "hip", look: -0.6 });
  if (f >= W.bocina - 2 && f < W.bocina + 18) S.fx(`horn|${f % 6}`, 420, 300, (p) => fxHorn(p, (f % 6) / 6), [COMP[0] - 0.7, COMP[1], COMP[2] + 1.9], 1.1, 0.79, { emit: 1 });

  // ---------------------------------------------------------------- gags
  const above = (s: BState, k: "Y" | "B", dz = 4.2): V3 => at(s, [0, -2.0, dz], k);
  const windCard = (P: V3, a: number, b: number, size = 2.2) => { if (f < a || f >= b) return; const s = pop(f, a, 6) * (1 - ramp(f, b - 5, b)), r = camR(P), t = ((f - a) % 20) / 20;
    S.fx(`wind|${Math.round(t * 10)}`, 600, 300, (p) => fxWind(p, t), P, size * s, size * 0.5 * s, { emit: 1, mirror: -r[1] < 0 }); };   // the wind blows to -Y
  // hook: the wind comes over Bruno's left side ... and he is winning
  windCard(at(sY, [-3.2, -0.5, 2.4], "Y"), W.izquierda - 6, W.perder + 6, 2.4);
  if (f >= W.ganando - 2 && f < W.regata) { const s = pop(f, W.ganando - 2, 7); S.fx("ros1", 300, 360, (p) => fxRosette(p, "1", "#ffd21a"), above(sY, "Y", 4.6), 1.5 * s, 1.8 * s, { emit: 1 }); S.sparkle(above(sY, "Y", 4.6), 1.0, 4, 0.25); }
  // names
  if (wave(W.bruno, W.bruno + 20)) S.sparkle(at(sY, [0, -3, 2.6], "Y"), 0.7, 3, 0.16);
  if (wave(W.lola, W.lola + 20)) S.sparkle(at(sB, [0, -3, 2.6], "B"), 0.7, 3, 0.16);
  // the circles: an orange circular arrow painted on the sea between them
  if (f >= W.salir && f < W.bocina - 10) { const s = pop(f, W.salir, 8) * (1 - ramp(f, W.bocina - 18, W.bocina - 10)), t = (f - W.salir) / 60;
    S.fx(`spin|${Math.round((t % 1) * 24)}`, 320, 320, (p) => fxSpin(p, -t), [(sY.x + sB.x) / 2, (sY.y + sB.y) / 2, 0.08], 13 * s, 13 * s, { mode: "flat", emit: 0.8 }); }
  // "salen": speed and spray
  if (f >= W.salen && f < W.salen + 16) { S.impact(at(sY, [0, 4.4, 1.0], "Y"), W.salen, 1.6, "#ffffff"); S.impact(at(sB, [0, 4.4, 1.0], "B"), W.salen + 2, 1.6, "#ffffff"); }
  // Bruno ahead: the rosette again; his dirty air drifts onto Lola
  if (f >= W.delante && f < W.tapa) { const s = pop(f, W.delante, 7); S.fx("ros1", 300, 360, (p) => fxRosette(p, "1", "#ffd21a"), above(sY, "Y", 4.4), 1.4 * s, 1.68 * s, { emit: 1 }); }
  if (f >= W.tapa && f < W.vira + 4) { const t = smooth(ramp(f, W.tapa, W.viento + 18)), a = at(sY, [0, -1.5, 5.0], "Y"), b = at(sB, [0, -0.5, 4.4], "B");
    const s = pop(f, W.tapa, 8) * (1 - ramp(f, W.vira - 4, W.vira + 4));
    S.fx(`dirty|${f % 8}`, 420, 300, (p) => fxDirty(p, (f % 8) / 8), [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)], 3.4 * s, 2.4 * s, { emit: 0.95 }); }
  // the tacks: a U-turn arrow over whoever tacks
  const tack = (s: BState, k: "Y" | "B", a: number, dir: number) => { if (f >= a - 6 && f < a + 16) { const q = pop(f, a - 6, 6) * (1 - ramp(f, a + 10, a + 16)); S.fx(`tack|${dir}`, 360, 300, (p) => fxTack(p, dir), above(s, k, 5.0), 2.2 * q, 1.83 * q, { emit: 1 }); } };
  if (live) { tack(sB, "B", W.vira, 1); tack(sY, "Y", W.vira3, 1); tack(sB, "B", W.vuelve, -1); tack(sY, "Y", W.vuelve2, -1); }
  // the crossing: almost a crash
  const hit = at(sB, [0, 4.3, 1.2], "B");
  if (live) { S.impact(hit, W.chocan - 2, 2.6, "#ffffff"); S.impact(hit, W.chocan + 3, 1.8, "#ffe14a"); }
  if (live && f >= W.casi && f < W.casi + 26) { S.bang(at(sY, [0.5, -3, 2.6], "Y"), W.casi, 0.7); S.bang(at(sB, [0.5, -3, 2.6], "B"), W.casi + 3, 0.7); }
  if (live && f >= W.chocan && f < W.chocan + 20) S.puffs(hit, W.chocan, 2.2);
  // "una vuelta entera": the 360 arrow over Bruno
  if (f >= W.vuelta - 4 && f < W.espera) { const s = pop(f, W.vuelta - 4, 7), t = (f - W.vuelta) / 30; S.fx(`spin|${Math.round((t % 1) * 24)}`, 320, 320, (p) => fxSpin(p, t), above(sY, "Y", 5.2), 2.6 * s, 2.6 * s, { emit: 1 }); }
  // "Espera...": a question mark over Bruno
  if (f >= W.porque - 4 && f < W.veras - 2) S.q(at(sY, [0.9, -3, 3.0], "Y"), W.porque - 4, 0.7);
  // "Verás:": rewind, then the slow replay with the wind on each side, the road signs
  if (f >= 706 && f < 716) S.icon("rew", 360, 220, fxRewind, cam, 0, 1.3, 0.8, 706, 716, 4.0);
  if (f >= 836 && f < 846) S.icon("ffw", 360, 220, fxRewind, cam, 0, 1.3, 0.8, 836, 846, 4.0, { mirror: true });
  if (REPLAY(f)) {
    windCard(at(sY, [-3.0, -0.5, 2.6], "Y"), 722, 770, 2.2);
    windCard(at(sB, [3.0, -0.5, 2.6], "B"), W.derecha - 6, W.preferencia + 2, 2.2);
    if (f >= W.preferencia - 2 && f < 840) { const s = pop(f, W.preferencia - 2, 7); S.fx("prio", 300, 300, fxPriority, above(sB, "B", 5.0), 1.7 * s, 1.7 * s, { emit: 1 });
      S.fx("yield", 320, 290, fxYield, above(sY, "Y", 5.0), 1.8 * s, 1.63 * s, { emit: 1 }); }
    windCard(at(sB, [3.0, -0.5, 2.6], "B"), W.derecha2 - 14, 846, 2.2);
    if (f >= W.derecha2 - 2 && f < 840) { const s = pop(f, W.derecha2 - 2, 7); S.fx("tick", 300, 260, fxTick, at(sB, [0, -2.0, 6.6], "B"), 1.4 * s, 1.2 * s, { emit: 1 }); }
  }
  // the end: Bruno spins (dizzy), Lola crosses the finish line
  if (f >= W.vuelta2 - 10 && f < 900) { S.stars(at(sY, [0.5, -3, 2.5], "Y"), W.vuelta2 - 10, 1.0, true); const t = (f - 846) / 40; S.fx(`spin|${Math.round((t % 1) * 24)}`, 320, 320, (p) => fxSpin(p, t), above(sY, "Y", 5.2), 2.4, 2.4, { emit: 1 }); }
  if (f >= W.gana) {
    S.fx(`horn|${f % 6}`, 420, 300, (p) => fxHorn(p, (f % 6) / 6), [FIN.boat[0] - 1, FIN.boat[1], 2.6], 1.2, 0.86, { emit: 1 });
    for (let k = 0; k < 26; k++) { const t = ((f - W.gana) / 34 + hs(k, 2)) % 1, c = at(sB, [0, -2, 0], "B");
      S.fx(`conf|${k % 6}`, 64, 64, (p) => fxConfetti(p, CONF[k % 6]), [c[0] - 2.5 + 5 * hs(k, 5) + 0.2 * Math.sin(t * 9 + k), c[1] - 2.5 + 5 * hs(k, 7), 5.5 - 5 * t], 0.16, 0.16, { roll: t * 12 + k, emit: 1 }); }
    if (f < W.gana + 16) S.sparkle(at(sB, [0, -2, 3.2], "B"), 1.4, 5, 0.3);
  }
  if (f >= W.viento2 - 4) { const s = pop(f, W.viento2 - 4, 6); S.fx("ros1b", 300, 360, (p) => fxRosette(p, "1", "#16c8d8"), above(sB, "B", 4.8), 1.5 * s, 1.8 * s, { emit: 1 }); }
  void fxImpact; void fxTear; void fxNote; void fxSplash; void clamp01; void Pen; void figure;
  return { cam, cards: S.cards, crowd: 0, props: S.props, lights: S.lights };
};
