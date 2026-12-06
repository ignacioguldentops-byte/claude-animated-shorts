// Staging of "la recta": at frame f, the doodle cards (drivers, pit crews, marshal, gags) and the per-frame set controls (the cars).
// Pure function of f (the "shot" id only labels the narration sections).
import { Pen, figure, Char, Pose, Expr, headBlob } from "./toon";
import { fxQ, fxFlash, fxConfetti, fxSpeed } from "./props";
import { fxBang, fxDust } from "./fx2";
import { fxImpact } from "./fx3";
import { fxRosette, fxTear } from "./fx5";
import { fxPuff, fxStars, fxNote } from "./toon";
import { fxStopwatch, fxPause, fxPlay, fxLine, fxLap, fxPass, fxPoint, fxHot, fxCheq, fxButton, fxBolt, fxNum } from "./fxf";
import { CUR, N, oldOf } from "./warp";
import { LEO, DANI, Y1, Y2, Y3, P1, P2, P3, MARSHAL } from "./cast";
import { V3, W, ramp, lerp, smooth, clamp01, camAt, Cam, tauAt, car, toWorld, HEAD, FROZEN } from "./story";
import { CState, Y_DRS, Y_FIN, R as TR } from "./race";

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
  /** a seated driver in the cockpit: a figure cut below the shoulders, scaled by s, with the head centre at `head` */
  driver(ch: Char, seed: number, head: V3, s: number, pose: Pose = {}) {
    let ck = CKEY.get(ch); if (!ck) { ck = JSON.stringify(ch); CKEY.set(ch, ck); }
    const full: Pose = { blink: lidAt(this.f, seed), ...pose, seed };
    const Bd = { a: 118, torso: 1.1, legs: 1.4 }, b = headBlob(seed, Bd.a).b, HH = 2 * b;
    const chin = 975 - Bd.legs * HH - Bd.torso * HH, hc = chin - b, c = Math.round((chin + 0.5 * HH) / 4) * 4;
    this.cards.push({ key: `D|${c}|${ck}|${fkey(full)}`, draw: (p) => { p.g.save(); p.g.beginPath(); p.g.rect(0, 0, 600, c); p.g.clip(); figure(p, ch, full); p.g.restore(); }, cw: 600, ch: c, kind: "fx",
      x: head[0], y: head[1], z: head[2] - (c / 2 - hc) * SU * s, w: 600 * SU * s, h: c * SU * s, mode: "bill", emit: 0.6, lit: 0.6, shadow: true });
  }
}

const CONF = ["#e23a3a", "#2f8fe2", "#e9c21c", "#fbfaf4", "#22c05a", "#ff4f9a", "#8a3cf0"];
const YEL = "#ffd21a", PUR = "#8a3cf0";
/** set positions (from the circuit set): straight B runs south at x = +R; the pit wall is on its inner (west) side */
export const PITW = { x: TR - 9.2, z: 1.15 };                  // where the pit crews stand (behind the pit wall)
export const MARSH: V3 = [TR + 8.6, Y_FIN - 1.2, 1.55];         // the marshal, on the platform at the outer end of the finish gantry
const DS = 1.0;                                              // the drivers' scale


/** keep the gag cards inside the safe zone (8 % sides, 7 % top, 12 % bottom): slide a card across the view (same depth) and shrink
 *  it if it is larger than the zone; a card that would have to move more than ~40 % of the frame is dropped. */
const SKIP = /^(D\||G\||conf|flash|puff|hot|impact|note|tear|speed|line|strip|bolt)/;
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
    if (sx + hw < -1 || sx - hw > 1 || sy + hh < -1 || sy - hh > 1) { out.push(c); continue; }   // fully off screen: leave it
    const nx = Math.max(-X + hw, Math.min(X - hw, sx)), ny = Math.max(YB + hh, Math.min(YT - hh, sy));
    if (Math.abs(nx - sx) > 0.8 || Math.abs(ny - sy) > 0.8) continue;
    const mx = (nx - sx) * zc * th, my = (ny - sy) * zc * tv;
    out.push({ ...c, x: c.x + rt[0] * mx + up[0] * my, y: c.y + rt[1] * mx + up[1] * my, z: c.z + rt[2] * mx + up[2] * my, w: c.w * k, h: c.h * k });
  }
  return out;
};

export const stage = (_id: number, f: number): Frame => {
  const fn = CUR.fn;
  const S = new Stager(); S.f = f; const cam = camAt(_id, f), tau = tauAt(f), frozen = FROZEN(f);
  const sL = car("L", f), sD = car("D", f);
  const G = (ch: Char, seed: number, pos: V3, pose: Pose = {}, o: Parameters<Stager["fig"]>[4] = {}) => S.fig(ch, seed, pos, pose, o);
  const at = (s: CState, l: V3): V3 => toWorld(s, l);
  const wave = (a: number, b: number) => f >= a && f < b;
  const ex = (pairs: [number, Expr][], d: Expr): Expr => { let e = d; for (const [a, x] of pairs) if (f >= a) e = x; return e; };
  const camDir = (P: V3) => { const v: V3 = [cam.pos[0] - P[0], cam.pos[1] - P[1], cam.pos[2] - P[2]], n = Math.hypot(v[0], v[1]) || 1; return [v[0] / n, v[1] / n] as const; };
  const camR = (P: V3): V3 => { const yaw = Math.atan2(cam.pos[0] - P[0], -(cam.pos[1] - P[1])); return [Math.cos(yaw), Math.sin(yaw), 0]; };

  // ---------------------------------------------------------------- set controls: the two cars
  const rig = (k: "L" | "D", s: CState) => {
    const P = S.props; P[k + "x"] = s.x; P[k + "y"] = s.y; P[k + "yaw"] = s.yaw; P[k + "pitch"] = s.pitch; P[k + "roll"] = s.roll;
    P[k + "spin"] = s.v > 0.3 ? -f * 0.7 : s.spin; P[k + "steer"] = s.steer; P[k + "drs"] = s.drs; P[k + "brake"] = s.brake; P[k + "v"] = s.v;
  };
  rig("L", sL); rig("D", sD);
  S.props.frozen = frozen ? 1 : 0;

  // ---------------------------------------------------------------- the drivers (busts in the cockpits)
  const eLeo = ex([[0, "pained"], [W.puedes, "grin"], [W.ganar, "laugh"], [W.ultima, "stern"], [W.leo, "grin"], [W.amarillo, "laugh"], [W.dani, "stern"],
    [W.menos, "stern"], [W.abres, "grin"], [W.vuelas, "laugh"], [W.adelantan, "shock"], [W.otro, "stern"], [W.vuelve, "nervous"], [W.adelantar, "pained"],
    [W.ultima2, "stern"], [W.dos, "nervous"], [W.frenan, "pained"], [W.espera, "nervous"], [W.veras, "smile"], [W.pasas, "grin"], [W.ninguno, "nervous"],
    [W.leo2, "pained"], [W.dani2, "nervous"], [W.primero, "grin"], [W.abre3, "laugh"], [W.frenando, "smile_closed"]], "stern");
  const eDani = ex([[0, "pained"], [W.puedes, "shock"], [W.ganar, "pained"], [W.ultima, "stern"], [W.dani, "grin"], [W.morado, "laugh"],
    [W.menos, "stern"], [W.abres, "nervous"], [W.adelantas, "shock"], [W.adelantan, "grin"], [W.abre, "laugh"], [W.vuelve, "laugh"],
    [W.ultima2, "stern"], [W.dos, "nervous"], [W.frenan, "pained"], [W.espera, "nervous"], [W.veras, "smile"], [W.ninguno, "nervous"],
    [W.leo2, "nervous"], [W.pasa, "shock"], [W.primero, "pained"], [W.abre3, "shock"], [W.gana, "dazed"]], "stern");
  const drv = (ch: Char, seed: number, s: CState, e: Expr, armR: Pose["armR"]) => {
    const head = at(s, [HEAD[0], HEAD[1], HEAD[2] + 0.14]), [cx, cy] = camDir(head), hx = -Math.sin(s.yaw), hy = Math.cos(s.yaw);
    const fw = cx * hx + cy * hy, r = camR(head), side = hx * r[0] + hy * r[1];
    const back = fw < -0.55, facing: -1 | 0 | 1 = Math.abs(fw) > 0.8 ? 0 : side > 0 ? 1 : -1;
    const shake = s.v > 1.2 && !frozen ? 0.006 * Math.sin(f * 2.7 + seed) : 0;
    S.driver(ch, seed, [head[0], head[1], head[2] + shake], DS, { expr: e, back, facing, look: facing * 0.6, armL: "hang", armR, sweat: e === "nervous" || e === "pained" ? 1 : 0 });
    return head;
  };
  const leoArm = wave(W.leo, W.leo + 22) ? "wave" : wave(W.ninguno, W.leo2) ? "point" : wave(W.gana, 944) ? "up" : "hang";
  const daniArm = wave(W.dani, W.dani + 22) ? "wave" : wave(W.ninguno + 8, W.leo2) ? "point" : "hang";
  const hL = drv(LEO, 1, sL, eLeo, leoArm), hD = drv(DANI, 2, sD, eDani, daniArm);

  // ---------------------------------------------------------------- the pit wall crews and the marshal (seen in the finish shots)
  const atFin = (sL.x > 10 && sL.y < Y_FIN + 120) || (sD.x > 10 && sD.y < Y_FIN + 120);
  if (atFin || f < W.ultima) {
    const won = f >= W.gana || (f >= 75 && f < W.ultima), lost = won;
    const crew: [Char, number, number, boolean][] = [[Y1, 11, Y_FIN - 9.0, true], [Y2, 12, Y_FIN - 10.4, true], [Y3, 13, Y_FIN - 11.8, true],
      [P1, 14, Y_FIN + 6.0, false], [P2, 15, Y_FIN + 7.4, false], [P3, 16, Y_FIN + 8.8, false]];
    for (const [ch, seed, y, yel] of crew) {
      const happy = yel ? won : false, sad = !yel && lost;
      const e: Expr = happy ? (seed % 2 ? "laugh" : "grin") : sad ? (seed % 2 ? "pained" : "shock") : f >= W.frenan && f < W.espera + 60 ? "shock" : "stern";
      const jump = happy ? 0.18 * Math.abs(Math.sin((f + seed * 5) / 4)) : 0;
      G(ch, seed, [PITW.x - (seed % 3) * 0.3, y, PITW.z + jump], { expr: e, facing: 1, look: 0.5, armL: happy ? "up" : sad ? "chin" : "hang", armR: happy ? "up" : "front" });
    }
    const flagT = (f >= 60 && f < W.ultima) || f >= W.gana - 6;
    G(MARSHAL, 17, MARSH, { expr: flagT ? "whistle" : "stern", facing: -1, armR: flagT ? "up" : "hang", armL: "hip", look: -0.4 });
    if (flagT) { const r = camR(MARSH), t = (f % 12) / 12; S.fx(`cheq|${Math.round(t * 6)}`, 320, 320, (p) => fxCheq(p, t), [MARSH[0] + r[0] * 0.5, MARSH[1] + r[1] * 0.5, MARSH[2] + 2.3], 1.0, 1.0, { emit: 0.9, lit: 0.3, shadow: true }); }
  }

  // ---------------------------------------------------------------- gags
  const above = (s: CState, dz = 1.9, fwd = 0): V3 => at(s, [0, fwd, dz]);
  const pc = (a: number, b: number, d = 7) => (f < a || f >= b ? 0 : pop(f, a, d) * (1 - ramp(f, b - 5, b)));
  const brakeFx = (s: CState, a: number, b: number) => {   // smoke from the locking front tyres, glowing discs
    if (f < a || f >= b) return;
    for (const sx of [-1, 1]) { const w = at(s, [sx * 0.8, 1.75, 0.35]); S.puffs(w, a + (sx > 0 ? 2 : 0), 1.3); S.puffs(w, a + 9, 1.1);
      const t = (f - a) / 8, q = pc(a, b, 4); if (q > 0) S.fx(`hot|${Math.round((t % 1) * 8)}`, 260, 260, (p) => fxHot(p, t), at(s, [sx * 0.86, 1.75, 0.36]), 0.42 * q, 0.42 * q, { emit: 1.6 }); }
  };
  const speed = (s: CState, a: number, b: number) => { const P0 = at(s, [0, 0, 0.9]), [cx, cy] = camDir(P0), side = Math.abs(cx * -Math.sin(s.yaw) + cy * Math.cos(s.yaw)) < 0.6; const q = side ? pc(a, b, 5) : 0; if (q > 0) for (const sx of [-1, 1]) S.fx("speed", 400, 200, fxSpeed, at(s, [sx * 1.3, -3.2, 0.9]), 2.0 * q, 1.0 * q, { emit: 1, roll: 0, mirror: sx < 0 }); };

  // hook (flash-forward): both brake ... and Leo wins
  brakeFx(sL, 10, 40); brakeFx(sD, 13, 40);
  if (f >= 3 && f < 52) { S.q(above(sL, 1.6), 3, 0.7); S.q(above(sD, 1.6), 6, 0.7); }
  if (f >= 72 && f < W.ultima) { const q = pop(f, 72, 7); S.fx("ros1", 300, 360, (p) => fxRosette(p, "1", YEL), above(sL, 2.3), 1.3 * q, 1.56 * q, { emit: 1 }); S.sparkle(above(sL, 2.3), 0.9, 4, 0.25); }
  if (f >= 75 && f < W.ultima) for (let k = 0; k < 24; k++) { const t = ((f - 75) / 30 + hs(k, 2)) % 1, c = at(sL, [0, 0, 0]);
    S.fx(`conf|${k % 7}`, 64, 64, (p) => fxConfetti(p, CONF[k % 7]), [c[0] - 2.5 + 5 * hs(k, 5) + 0.2 * Math.sin(t * 9 + k), c[1] - 2.5 + 5 * hs(k, 7), 4.5 - 4.2 * t], 0.15, 0.15, { roll: t * 12 + k, emit: 1 }); }
  // names: the last-lap board, a sparkle on each
  S.icon("lap", 300, 340, fxLap, cam, 0, 0.62, 0.95, W.ultima + 2, W.leo - 2, 3.6);
  if (wave(W.leo, W.leo + 20)) S.sparkle(above(sL, 1.2), 0.6, 3, 0.16);
  if (wave(W.dani, W.dani + 20)) S.sparkle(above(sD, 1.2), 0.6, 3, 0.16);
  // "menos de un segundo": a stopwatch between them
  { const q = pc(W.menos - 2, W.abres + 2); if (q > 0) { const a = at(sL, [0, 0, 0]), b = at(sD, [0, 0, 0]), t = (f - W.menos) / 30;
    S.fx(`sw|${Math.round(t * 12) % 12}`, 300, 340, (p) => fxStopwatch(p, -Math.PI / 2 + t * Math.PI * 2), [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 2.2], 1.3 * q, 1.47 * q, { emit: 1 }); } }
  // Leo opens the wing, flies, overtakes

  speed(sL, W.aleron2, W.adelantas + 14);
  { const q = pc(W.adelantas - 4, W.adelantan - 4); if (q > 0) S.fx("passY", 420, 260, (p) => fxPass(p, YEL), above(sL, 2.1), 1.7 * q, 1.05 * q, { emit: 1 }); }
  if (wave(W.adelantas, W.adelantas + 16)) S.impact(above(sL, 1.0, 2.0), W.adelantas, 1.4, "#ffffff");
  // the turn; then Dani opens the wing, flies, overtakes back

  speed(sD, W.abre2 + 4, W.adelantar + 14);
  { const q = pc(W.adelantar - 4, W.ultima2); if (q > 0) S.fx("passP", 420, 260, (p) => fxPass(p, PUR), above(sD, 2.1), 1.7 * q, 1.05 * q, { emit: 1 }); }
  if (wave(W.adelantar, W.adelantar + 16)) S.impact(above(sD, 1.0, 2.0), W.adelantar, 1.4, "#ffffff");
  // the last straight: both brake
  brakeFx(sL, W.frenan - 2, W.espera + 6); brakeFx(sD, W.frenan, W.espera + 6);
  if (f >= W.frenan && f < W.espera + 10) { S.bang(above(sL, 1.5), W.frenan, 0.7); S.bang(above(sD, 1.5), W.frenan + 3, 0.7); }
  // "Espera...": question marks
  if (f >= W.espera + 4 && f < W.veras - 2) { S.q(above(sL, 1.6), W.espera + 4, 0.65); S.q(above(sD, 1.6), W.frenar, 0.65); }
  // "Verás:" (frozen): pause, the glowing detection line, the DRS zone to the finish, "you first"
  S.icon("pause", 300, 300, fxPause, cam, 0, 0.72, 0.7, W.veras, W.veras + 22, 3.6);
  const lineCard = (a: number, b: number) => { const q = pc(a, b, 8); if (q > 0) { const t = (f % 20) / 20;
    S.fx(`line|${Math.round(t * 10)}`, 1000, 80, (p) => fxLine(p, t), [TR, Y_DRS, 0.04], 15.5 * q, 1.24, { mode: "flat", emit: 2.2 }); } };
  lineCard(W.raya - 4, W.leo2 + 4); lineCard(W.pasa - 8, W.primero + 14);
  if (f >= W.raya && f < W.leo2) S.sparkle([TR, Y_DRS, 0.6], 3.5, 4, 0.3);
  // (v2: no DRS-zone chevrons)

  if (f >= W.meta - 4 && f < W.leo2) S.sparkle([TR, Y_FIN, 3.5], 3, 4, 0.3);
  if (fn >= N.nadie - 2 && f < W.leo2) { const q = pop(fn, N.nadie - 2, 7), bob = 0.05 * Math.sin(f / 3);
    S.fx("ptL", 320, 200, (p) => fxPoint(p, "#1f6bff"), [hL[0], hL[1], hL[2] + 1.0 + bob], 1.15 * q, 0.72 * q, { emit: 1, mirror: camR(hL)[1] > 0 });
    S.fx("ptD", 320, 200, (p) => fxPoint(p, "#b8f02a"), [hD[0], hD[1], hD[2] + 1.0 - bob], 1.15 * q, 0.72 * q, { emit: 1, mirror: camR(hD)[1] < 0 });
    S.q(above(sL, 2.3, 0.6), oldOf(N.primero0), 0.65); S.q(above(sD, 2.3, 0.6), oldOf(N.primero0) + 3, 0.65); }
  S.icon("play", 300, 300, fxPlay, cam, 0, 0.72, 0.7, W.leo2, W.leo2 + 20, 3.6);
  // "Leo frena más. Dani pasa la raya primero": the crossing flash, the stopwatch "1" again
  brakeFx(sL, W.frena, W.mas + 16);
  if (wave(W.pasa, W.pasa + 14)) S.impact([sD.x, Y_DRS, 0.9], W.pasa + 2, 2.6, "#ffe14a");
  // (v2: the second stopwatch gives way to the 1 / 2 badges)
  // the end: Leo's wing opens, he flies past and wins, braking

  speed(sL, W.abre3, W.gana + 6);
  if (wave(W.gana - 2, W.gana + 14)) S.impact(above(sL, 1.0, 2.0), W.gana, 2.0, "#ffffff");
  if (f >= W.gana) { const q = pop(f, W.gana, 7); S.fx("ros1", 300, 360, (p) => fxRosette(p, "1", YEL), above(sL, 2.3), 1.3 * q, 1.56 * q, { emit: 1 }); if (f < W.gana + 20) S.sparkle(above(sL, 2.3), 1.0, 5, 0.28);
    for (let k = 0; k < 26; k++) { const t = ((f - W.gana) / 32 + hs(k, 2)) % 1, c = at(sL, [0, 0, 0]);
      S.fx(`conf|${k % 7}`, 64, 64, (p) => fxConfetti(p, CONF[k % 7]), [c[0] - 2.5 + 5 * hs(k, 5) + 0.2 * Math.sin(t * 9 + k), c[1] - 2.5 + 5 * hs(k, 7), 4.5 - 4.2 * t], 0.15, 0.15, { roll: t * 12 + k, emit: 1 }); }
    S.stars(above(sD, 1.3), W.gana + 4, 0.7, true); }
  if (f >= W.frenando) brakeFx(sL, W.frenando, W.frenando + 30);
  // ---------------------------------------------------------------- v2 gags, timed on the new words (N, new frames)
  const pcN = (a: number, b: number, d = 7) => (fn < a || fn >= b ? 0 : pop(fn, a, d) * (1 - ramp(fn, b - 5, b)));
  /** the speed button over a car: pops at a, pressed at pr, gone at b; bolts trail the car from pr */
  const button = (s: CState, a: number, pr: number, b: number, glove: string, pos?: V3, sz = 1.6) => {
    const q = pcN(a, b); if (q <= 0) return;
    const press = smooth(ramp(fn, pr - 6, pr + 2)), glow = fn >= pr ? clamp01(1 - (fn - pr) / 18) : 0, P = pos ?? above(s, 2.6, -0.3);
    S.fx(`btn2|${glove}|${Math.round(press * 6)}|${Math.round(glow * 4)}`, 360, 400, (pp) => fxButton(pp, press, glow, glove), P, sz * q, sz * 1.11 * q, { emit: 1 });
    if (fn >= pr && fn < pr + 12) S.sparkle(P, 0.9, 4, 0.25);
  };
  const bolts = (s: CState, a: number, b: number) => { const q = pcN(a, b, 5); if (q <= 0) return;
    for (const sx of [-1, 1]) { const fl = 0.85 + 0.15 * Math.sin(fn * 1.7 + sx); S.fx("bolt", 160, 260, fxBolt, at(s, [sx * 1.25, -2.6, 1.0]), 0.62 * q * fl, 1.0 * q * fl, { emit: 1.2, roll: sx * 0.35 }); } };
  const badge = (s: CState, n: string, col: string, a: number, b: number) => { const q = pcN(a, b); if (q > 0) S.fx(`num|${n}|${col}`, 260, 260, (pp) => fxNum(pp, n, col), above(s, 2.45, -0.3), 1.35 * q, 1.35 * q, { emit: 1 }); };
  // the rule: "te dejan usar un botón de velocidad extra" -> over Leo (the one behind); "Leo lo aprieta, acelera... y adelanta"
  button(sL, N.boton - 4, N.aprieta, N.adelanta + 2, "#1f6bff");
  bolts(sL, N.aprieta + 2, N.adelanta + 12);
  // "Ahora es Dani el que va detrás, a menos de un segundo": the stopwatch between them; "aprieta el botón, y adelanta otra vez"
  { const q = pcN(N.menos2 - 2, N.aprieta2 + 2); if (q > 0) { const a = at(sL, [0, 0, 0]), b = at(sD, [0, 0, 0]), t = (fn - N.menos2) / 30;
    S.fx(`sw|${Math.round(t * 12) % 12}`, 300, 340, (p) => fxStopwatch(p, -Math.PI / 2 + t * Math.PI * 2), [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 2.2], 1.3 * q, 1.47 * q, { emit: 1 }); } }
  button(sD, N.aprieta2 - 2, N.aprieta2 + 8, N.adelanta2 + 4, "#b8f02a");
  bolts(sD, N.aprieta2 + 10, N.adelanta2 + 14);
  // "Verás: el botón se reparte en esta raya" -> the button over the line; "si la pasas segundo, es tuyo" -> a 2 and the button over Leo
  button(sL, N.boton3 - 2, 1e9, N.raya + 14, "#1f6bff", [TR, Y_DRS, 3.4], 3.0);
  badge(sL, "2", "#e8a200", N.segundo3 - 4, N.tuyo + 2);
  button(sL, N.tuyo - 2, 1e9, N.meta + 6, "#1f6bff");
  // live: "Dani pasa la raya primero" -> 1 over Dani; "Leo pasa segundo" -> 2 over Leo; "aprieta el botón... y gana"
  badge(sD, "1", "#8a3cf0", N.pasa + 4, N.leo3 + 26);
  badge(sL, "2", "#e8a200", N.pasa3 - 2, N.aprieta3 - 4);
  button(sL, N.aprieta3 - 6, N.aprieta3 + 4, N.gana - 2, "#1f6bff");
  bolts(sL, N.aprieta3 + 6, N.gana + 10);
  void fxImpact; void fxTear; void fxNote; void fxBang; void fxDust; void fxFlash; void fxQ; void fxStars; void fxPuff; void clamp01; void lerp; void Pen; void figure; void tau; void Y_FIN;
  return { cam, cards: fitCards(cam, S.cards), crowd: 0, props: S.props, lights: S.lights };
};
