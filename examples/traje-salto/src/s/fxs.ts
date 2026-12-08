// The ski jumper card: a side-view doodle figure on its skis, drawn in the jump's vertical plane (a "wall" card), so the
// skis, the boots and the snow line stay together from any side camera. Plus the reel's gag drawings.
import { Pen, figure, figPts, Char, Pose, Expr, P2, INK, rrect, mix, shade, curve } from "./toon";
export const SU = 0.00216;
/** canvas of a jumper card (units); the ski binding (the boot sole) is at the centre */
export const JC = 1800;
export type JPose = {
  R: number;            // whole figure rotation (deg, + = leaning forward / clockwise), about the boots
  tilt: number;         // extra torso lean over the hips (deg)
  legA: [number, number, number, number];
  ski: number;          // ski angle in the world (deg, + = tips down to the right)
  vee?: number;         // the far ski opened by this much (deg)
  len?: number;         // ski length factor (1 = full; the cut skis are ~0.55)
  hands?: "back" | "out" | "up" | "hang" | "flail" | "eat" | "front";
  expr?: Expr; flail?: number; headTilt?: number; skiOff?: boolean;
  sail?: number;        // how much a too-big suit balloons (0 slack .. 1 full of air); scaled by the suit's bagginess
  flap?: number;        // flutter phase of the sail's edge
};
const rad = (d: number) => (d * Math.PI) / 180;
const SKI_L = 1020; // full ski, units (about 2.5 m)
/** one ski: binding at (0,0), along +x, tip curled up; colours: top, edge */
export const skiShape = (p: Pen, L: number, top: string, stripe: string, k = 1) => {
  const t = -0.42 * L, h = 0.58 * L, th = 26, r = 46;
  const pts: P2[] = [[t, -th * 0.5], [h - r * 1.6, -th * 0.5]];
  for (let i = 0; i <= 8; i++) { const a = Math.PI / 2 - (i / 8) * (Math.PI * 0.62); pts.push([h - r * 1.6 + r * 1.7 * Math.cos(a) * 0.9, -th * 0.5 - r + r * Math.sin(a) + 2]); }
  pts.push([h - r * 1.6 + 10, th * 0.5]); pts.push([t, th * 0.5]);
  p.poly(pts, shade(top, k), 6);
  p.band([[t + 30, -2], [h - r * 2, -2]], shade(stripe, k), 8, 0, "butt");
  p.poly(rrect(-60, -th * 0.5 - 14, 70, -th * 0.5 + 2, 6), shade("#2c2f3a", k), 4); // the binding plate
};
/** where the boots end up for this pose, in the figure's own 600x1000 frame */
const footOf = (ch: Char, q: Pose): P2 => {
  const P = figPts(ch, q), ll = P.legLen / 2, A = q.legA!; let fx = 0, fy = 0;
  for (const i of [0, 1]) { const b = A[2 * i] - A[2 * i + 1], s = i ? 1 : -1;
    fx += 300 + s * 7 * P.u + ll * Math.sin(rad(A[2 * i])) + ll * Math.sin(rad(b)); fy += P.hip[1] + ll * Math.cos(rad(A[2 * i])) + ll * Math.cos(rad(b)); }
  return [fx / 2, fy / 2 - 4 * P.u];
};
const HANDS = (ch: Char, q: Pose, k: JPose["hands"], fl: number): { handL?: P2; handR?: P2; armL?: any; armR?: any } => {
  const P = figPts(ch, q), [hx, hy] = P.hip, u = P.u;
  switch (k) {
    case "back": return { handL: [hx - 22 * u, hy + 62 * u], handR: [hx - 12 * u, hy + 66 * u] };
    case "out": return { handL: [hx - 95 * u, hy - 70 * u], handR: [hx + 90 * u, hy - 80 * u] };
    case "up": return { armL: "up", armR: "up" };
    case "front": return { handL: [hx + 70 * u, hy - 30 * u], handR: [hx + 80 * u, hy - 20 * u] };
    case "eat": return { handR: [P.neck[0] + 38 * u, P.neck[1] - 8 * u] };
    case "flail": return { handL: [hx - 70 * u + 40 * u * Math.sin(fl), hy - 120 * u + 50 * u * Math.cos(fl * 1.3)], handR: [hx + 70 * u + 40 * u * Math.cos(fl), hy - 130 * u + 50 * u * Math.sin(fl * 1.1)] };
    default: return {};
  }
};
/** a suit far too big, full of air: a bag of cloth round the body from the neck to the boots, ballooning on the back */
const sailBag = (p: Pen, ch: Char, q: Pose, ft: P2, sail: number, flap: number) => {
  const P = figPts(ch, q), u = P.u, bg = Math.min(2, ch.baggy ?? 0), A: P2 = [P.neck[0], P.neck[1] + 0.12 * P.HH], B: P2 = [ft[0], ft[1] - 6 * u];
  const L = Math.hypot(B[0] - A[0], B[1] - A[1]) || 1, d: P2 = [(B[0] - A[0]) / L, (B[1] - A[1]) / L], n: P2 = [-d[1], d[0]];   // n: towards the back
  const back: P2[] = [], front: P2[] = [], mid: P2[] = [], N = 24;
  for (let i = 0; i <= N; i++) {
    const t = i / N, env = Math.pow(Math.sin(Math.PI * (0.06 + 0.88 * t)), 0.6), fl = Math.sin(t * 13 + flap) * (3 + 7 * sail) * u * bg;
    const wb = (22 * u + 125 * u * bg * sail) * env + (i > 0 && i < N ? fl : 0), wf = (16 * u + 45 * u * bg * sail) * env - 0.5 * fl * (i > 0 && i < N ? 1 : 0);
    const c: P2 = [A[0] + d[0] * L * t, A[1] + d[1] * L * t];
    back.push([c[0] + n[0] * wb, c[1] + n[1] * wb]); front.push([c[0] - n[0] * wf, c[1] - n[1] * wf]); mid.push([c[0] + n[0] * wb * 0.45, c[1] + n[1] * wb * 0.45]);
  }
  const pts = [...back, ...front.reverse()];
  p.poly(pts, ch.top, 5 * u);
  if (ch.pat) p.stroke(mid.slice(3, N - 2), (8 + 10 * sail) * u, ch.pat.c);
  for (let k = 1; k < 5; k++) { const i = Math.round((k / 5) * N), a = back[i], m: P2 = [(a[0] + front[N - i][0]) / 2, (a[1] + front[N - i][1]) / 2];
    p.stroke(curve(a, [(a[0] + m[0]) / 2 + d[0] * 10 * u, (a[1] + m[1]) / 2 + d[1] * 10 * u], m), 2 * u, mix(ch.top, INK, 0.45)); }
};
/** the jumper card: skis + figure, binding at the canvas centre */
export const jumper = (p: Pen, ch: Char, j: JPose, seed: number, blink: number, hold?: any) => {
  const g = p.g, C = JC / 2, L = SKI_L * (j.len ?? 1);
  const q0: Pose = { facing: 1, legA: j.legA, tilt: j.tilt, expr: j.expr ?? "neutral", seed, blink, headTilt: j.headTilt ?? 0 };
  const q: Pose = { ...q0, ...HANDS(ch, q0, j.hands, j.flail ?? 0), ...(hold ? { holdR: hold } : {}) };
  const ft = footOf(ch, q);
  const sc = ch.shoes ?? "#183070", top = ch.hat?.c ?? "#ff7a14", st = ch.hat?.c2 ?? "#ffffff";
  if (!j.skiOff) {
    g.save(); g.translate(C, C - 6); g.rotate(rad(j.ski - (j.vee ?? 0))); skiShape(p, L, top, st, 0.72); g.restore();   // far ski
  }
  g.save(); g.translate(C, C); g.rotate(rad(j.R)); g.translate(-ft[0], -ft[1]);
  if ((ch.baggy ?? 0) > 0.15) sailBag(p, ch, q, ft, j.sail ?? 0.3, j.flap ?? 0);
  figure(p, ch, q); g.restore();
  if (!j.skiOff) { g.save(); g.translate(C + 6, C + 4); g.rotate(rad(j.ski)); skiShape(p, L, top, st, 1); g.restore(); }   // near ski over the boots
  void sc; void mix; void INK;
};
// ------------------------------------------------------------------ poses
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const mixPose = (a: JPose, b: JPose, t: number): JPose => t <= 0 ? a : t >= 1 ? b : ({
  ...(t < 0.5 ? a : b), R: lerp(a.R, b.R, t), tilt: lerp(a.tilt, b.tilt, t), ski: lerp(a.ski, b.ski, t), vee: lerp(a.vee ?? 0, b.vee ?? 0, t), len: lerp(a.len ?? 1, b.len ?? 1, t), sail: lerp(a.sail ?? 0.3, b.sail ?? 0.3, t),
  legA: a.legA.map((v, i) => lerp(v, b.legA[i], t)) as JPose["legA"], headTilt: lerp(a.headTilt ?? 0, b.headTilt ?? 0, t),
});
export const POSE = {
  stand: { R: 0, tilt: 0, legA: [0, 0, 4, 0], ski: 0, hands: "hang" } as JPose,
  sitbar: { R: 0, tilt: 20, legA: [80, 85, 85, 90], ski: 35, hands: "front", sail: 0.1 } as JPose,
  tuck: { R: 22, tilt: 58, legA: [70, 115, 74, 118], ski: 35, hands: "back", expr: "stern", sail: 0.15 } as JPose,
  push: { R: 14, tilt: 45, legA: [38, 55, 40, 58], ski: 11, hands: "back", expr: "stern", sail: 0.45 } as JPose,
  fly: { R: 52, tilt: 8, legA: [-4, 0, -2, 0], ski: -12, vee: 7, hands: "back", expr: "grin", sail: 1 } as JPose,
  land: { R: 6, tilt: 12, legA: [35, 60, -20, 40], ski: 34, hands: "out", expr: "laugh", sail: 0.5 } as JPose,
  glide: { R: 0, tilt: 8, legA: [12, 20, 8, 16], ski: 4, hands: "out", expr: "laugh" } as JPose,
  crash: { R: 112, tilt: 10, legA: [-30, 10, 20, 40], ski: 10, vee: 40, hands: "flail", expr: "shock" } as JPose,
};
// ------------------------------------------------------------------ gags
const W = "#ffffff";
const txt = (p: Pen, s: string, x: number, y: number, px: number, col = INK, stroke = 0) => {
  const g = p.g; g.save(); g.font = `900 ${px}px Arial, sans-serif`; g.textAlign = "center"; g.textBaseline = "middle";
  if (stroke) { g.lineJoin = "round"; g.lineWidth = stroke; g.strokeStyle = INK; g.strokeText(s, x, y); } g.fillStyle = col; g.fillText(s, x, y); g.restore();
};
/** the sandwich alone (a baguette with ham, cheese and lettuce), 520x220; bites 0..3 from the right end */
export const fxBoca = (p: Pen, bites = 0) => {
  const x0 = 30, x1 = 490 - 90 * bites, g = p.g;
  p.poly(rrect(x0 + 10, 110, x1 - 10, 170, 30), "#ffd75a", 9);                                     // cheese
  p.band([[x0 + 16, 112], [x1 - 16, 112]], "#5fbf3a", 30, 7, "round");                               // lettuce
  for (let k = 0; k < 7; k++) p.ell(x0 + 40 + k * 60, 98, 20, 10, "#5fbf3a", 5);
  p.band([[x0 + 20, 92], [x1 - 20, 92]], "#ef5a78", 22, 6, "round");                                 // ham
  p.poly(rrect(x0, 30, x1, 96, 44), "#e8a93c", 10);                                                  // top crust
  p.poly(rrect(x0, 150, x1, 196, 30), "#e0982c", 10);                                                // bottom crust
  for (let k = 0; k < 5; k++) { const x = x0 + 60 + k * 85; if (x < x1 - 30) p.stroke([[x - 16, 50], [x + 16, 72]], 8, "#a8661a"); }
  p.stroke([[x0 + 40, 44], [x0 + 140, 40]], 9, "rgba(255,255,255,0.6)");
  if (bites) for (const y of [55, 95, 135, 175]) p.ell(x1 + 2, y, 24, 24, "#bfe6ff", 0);               // bite marks (sky-coloured nibble)
  void g;
};
/** a distance board (the hill's own display), 520x260 */
export const fxDistBoard = (p: Pen, n: string, col = "#183070") => {
  p.poly(rrect(14, 14, 506, 246, 34), col, 12); p.poly(rrect(42, 42, 478, 218, 20), "#fff6d8", 8);
  txt(p, n, 236, 136, 150, "#e3262a", 12); txt(p, "m", 410, 160, 80, INK, 0);
};
/** wind swirls (air lifting the jumper), 500x260; t animates the curls */
export const fxWind = (p: Pen, t: number) => {
  for (let k = 0; k < 3; k++) { const y = 60 + k * 70, ph = t * 6.28 + k; const pts: P2[] = [];
    for (let i = 0; i <= 30; i++) { const x = 20 + i * 12; pts.push([x, y + 14 * Math.sin(x / 40 + ph)]); }
    const [ex, ey] = pts[pts.length - 1]; for (let i = 1; i <= 16; i++) { const a = Math.PI / 2 - i * 0.36, r = 30 * (1 - i / 22); pts.push([ex + r * Math.cos(a), ey - 30 + r * Math.sin(a) + 30 * (1 - r / 30) * 0]); }
    p.stroke(pts, 22, INK); p.stroke(pts, 12, "#bfe8ff"); }
};
/** big tailor's scissors, 520x360; open 0 (shut) .. 1 */
export const fxScissors = (p: Pen, open: number) => {
  const a = 0.08 + 0.42 * open, cx = 250, cy = 190, g = p.g;
  for (const s of [-1, 1]) { g.save(); g.translate(cx, cy); g.rotate(s * a);
    p.poly([[0, -14], [250, -6], [262, 4], [0, 16]], "#dfe6ee", 9); p.stroke([[20, -4], [230, 0]], 5, "#ffffff");
    p.ell(-110, 0, 66, 46, "#e3262a", 10); p.ell(-110, 0, 34, 22, "#fff6d8", 7); p.poly([[-50, -16], [0, -14], [0, 16], [-50, 18]], "#e3262a", 8);
    g.restore(); }
  p.ell(cx, cy, 14, 14, "#ffd75a", 7);
};
/** a pair of skis standing upright (tips up), 260x1300 design; len = 0.4..1 of the full height; a dashed cut line at cutY (0..1, from the bottom) */
export const fxSkisUp = (p: Pen, len: number, top: string, stripe: string, cut = -1) => {
  const H = 1260 * len, y0 = 1280, r = 40;
  for (const [x, k] of [[95, 0.78], [165, 1]] as [number, number][]) {
    const c = shade(top, k), pts: P2[] = [[x - 26, y0], [x - 26, y0 - H + r], ...Array.from({ length: 9 }, (_, i) => { const a = Math.PI + (i / 8) * Math.PI; return [x + 26 * Math.cos(a) + 0.0, y0 - H + r + 30 * Math.sin(a)] as P2; }), [x + 26, y0]];
    p.poly(pts, c, 9); p.band([[x, y0 - 20], [x, y0 - H + 60]], shade(stripe, k), 12, 0, "butt");
    p.poly(rrect(x - 30, y0 - 420, x + 30, y0 - 330, 8), shade("#2c2f3a", k), 7);
  }
  if (cut > 0) { const y = y0 - 1260 * cut; for (let x = 40; x < 230; x += 34) p.stroke([[x, y], [x + 18, y]], 10, "#e3262a"); }
};
/** the "no flight" pictogram: a short dotted arc that drops, under a red cross, 520x320 */
export const fxNoFly = (p: Pen, cross: number) => {
  p.poly(rrect(10, 10, 510, 310, 40), "#fff6d8", 10);
  for (let k = 0; k < 7; k++) { const t = k / 6, x = 70 + 220 * t, y = 120 + 150 * t * t - 60 * t; p.ell(x, y, 13, 13, "#1f63e6", 5); }
  p.stroke([[60, 270], [470, 270]], 10, "#bcd4ee");
  p.poly([[300, 252], [372, 236], [376, 250], [304, 266]], "#1fb456", 6);
  if (cross > 0) { const c = Math.min(1, cross); p.stroke([[90, 70], [90 + 340 * c, 70 + 190 * c]], 30, INK); p.stroke([[90, 70], [90 + 340 * c, 70 + 190 * c]], 18, "#e3262a");
    if (cross > 1) { const d = Math.min(1, cross - 1); p.stroke([[430, 70], [430 - 340 * d, 70 + 190 * d]], 30, INK); p.stroke([[430, 70], [430 - 340 * d, 70 + 190 * d]], 18, "#e3262a"); } }
};
/** a green tick in a disc, 260x260 */
export const fxTick = (p: Pen) => { p.ell(130, 130, 118, 118, "#1fb456", 12); p.stroke([[70, 136], [116, 182], [196, 86]], 40, INK); p.stroke([[70, 136], [116, 182], [196, 86]], 24, W); };
/** a red alarm "!" disc, 260x260 */
export const fxAlarm = (p: Pen) => { p.ell(130, 130, 118, 118, "#e3262a", 12); p.poly(rrect(112, 46, 148, 160, 14), W, 8); p.ell(130, 200, 20, 20, W, 8); };
/** a bone (skin-and-bones gag), 300x120 */
export const fxBone = (p: Pen) => { for (const x of [50, 250]) for (const y of [38, 82]) p.ell(x, y, 32, 30, "#fffaf0", 9); p.poly(rrect(50, 40, 250, 80, 10), "#fffaf0", 0); p.stroke([[60, 40], [240, 40]], 9); p.stroke([[60, 80], [240, 80]], 9); p.poly(rrect(52, 44, 248, 76, 8), "#fffaf0", 0); };
