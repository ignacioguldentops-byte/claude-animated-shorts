// The match race: both boats' tracks are integrated from heading and speed programmes; sails and heel follow the wind.
// World: Z up, metres, wind FROM +Y. Boat yaw psi (deg): heading = (-sin psi, cos psi); psi -45 = NE (port tack), +45 = NW (starboard).
// Race time tau (frames): live = f; the hook is a flash-forward, "Verás:" a slow replay of the crossing (see tauAt).
export type BState = { x: number; y: number; psi: number; v: number; th: number; heel: number; boom: number; jib: number; side: number; luff: number };
type Turn = [number, number, number];          // [tau a, tau b, target psi]: a smooth turn
type Spd = [number, number][];                 // [tau, speed m/s] keys, linear
const sm = (u: number) => { const t = Math.max(0, Math.min(1, u)); return t * t * (3 - 2 * t); };
const T0 = 60, T1 = 1100, DT = 1 / 30;
const wrap = (a: number) => ((((a + 180) % 360) + 360) % 360) - 180;
const spdAt = (k: Spd, t: number) => { if (t <= k[0][0]) return k[0][1]; for (let i = 1; i < k.length; i++) if (t <= k[i][0]) { const [a, va] = k[i - 1], [b, vb] = k[i]; return va + (vb - va) * (t - a) / (b - a); } return k[k.length - 1][1]; };
const headAt = (psi0: number, turns: Turn[], t: number) => { let p = psi0; for (const [a, b, to] of turns) { if (t >= b) p = to; else if (t > a) return p + (to - p) * sm((t - a) / (b - a)); else break; } return p; };
/** point of sail -> boom / jib / heel (deg, + = to starboard) */
const sailFor = (psi: number, v: number) => {
  const th = wrap(-psi), s = th >= 0 ? 1 : -1, a = Math.abs(th);
  const luff = 1 - sm((a - 22) / 16);                                   // 1 = head to wind, sails flapping
  const boom = s * (a <= 45 ? 7 : 7 + (80 - 7) * (a - 45) / 135) * (1 - 0.85 * luff);
  const jib = s * (a <= 45 ? 9 : 9 + (55 - 9) * (a - 45) / 135) * (1 - 0.85 * luff);
  const heel = s * (a <= 45 ? 17 : 17 - 13 * (a - 45) / 135) * (1 - 0.8 * luff) * Math.min(1, v / 4.5);
  return { th, boom, jib, heel, side: s, luff };
};
const build = (x0: number, y0: number, psi0: number, turns: Turn[], spd: Spd, ta = T0) => {
  const n = T1 - T0 + 1, out: BState[] = new Array(n);
  // integrate forward from ta and backward to T0
  const st = (t: number, x: number, y: number): BState => { const psi = headAt(psi0, turns, t), v = spdAt(spd, t), s = sailFor(psi, v); return { x, y, psi, v, ...s }; };
  let x = x0, y = y0;
  for (let t = ta; t <= T1; t++) { const s = st(t, x, y); out[t - T0] = s; const r = (s.psi * Math.PI) / 180; x += -Math.sin(r) * s.v * DT; y += Math.cos(r) * s.v * DT; }
  x = x0; y = y0;
  for (let t = ta - 1; t >= T0; t--) { const s0 = st(t, 0, 0), r = (s0.psi * Math.PI) / 180; x -= -Math.sin(r) * s0.v * DT; y -= Math.cos(r) * s0.v * DT; out[t - T0] = { ...s0, x, y }; }
  // the rig lags a little (the boom swings over in a tack)
  const lag = (k: "boom" | "jib" | "heel" | "side", w: number) => { const src = out.map((o) => o[k]); for (let i = 0; i < n; i++) { let s = 0, c = 0; for (let j = Math.max(0, i - w); j <= i; j++) { s += src[j]; c++; } out[i][k] = s / c; } };
  lag("boom", 5); lag("jib", 4); lag("heel", 6); lag("side", 8);
  return out;
};
// ---------------------------------------------------------------- the programmes (anchor: the near-collision, tau 554)
export const START = 311, CROSS = 554;
// Lola's state at tau 425 and her speeds (solved by tools/solve.py: in his shadow at 425, nearly hit at 554)
const LX = 5.34, LY = 2.41, LS: Spd = [[0, 4.6], [214, 5.6], [300, 5.2], [360, 4.4], [425, 4.4], [432, 3.8], [445, 6.4], [478, 6.4], [486, 4.4], [496, 6.8], [536, 6.8], [542, 4.8], [548, 3.4], [585, 5.6]];
// Bruno (yellow): runs down from the line, circles (dial-up), starts first on starboard, covers Lola's tacks, tacks onto
// port to cross her ("casi chocan"), tacks back onto starboard ahead of her, then his penalty turn (tau 712-762).
export const Y = build(0, 25, 200, [
  [214, 290, 405],                       // the circle (counter-clockwise) up to starboard close-hauled
  [455, 468, 315], [498, 511, 405],      // covers her tacks: "él vira", "él vuelve"
  [527, 539, 315],                       // onto port: the crossing
  [592, 607, 405],                       // back onto starboard, ahead of her
  [712, 762, 765],                       // the penalty turn: a full circle
], [[0, 4.6], [214, 5.6], [300, 5.4], [420, 5.2], [455, 4.6], [462, 3.6], [474, 5.0], [498, 4.6], [505, 3.6], [517, 5.0], [527, 4.6], [533, 3.8], [545, 5.0], [598, 4.2], [610, 5.0], [705, 5.0], [716, 3.4], [760, 3.4], [775, 5.0]], CROSS);
// Lola (blue): circles opposite him, starts behind in his wind shadow, tacks away and back, holds starboard: right of way.
export const B = build(LX, LY, 140, [
  [214, 300, 405],
  [425, 438, 315], [480, 493, 405],      // "ella vira", "ella vuelve"
  [544, 553, 380], [566, 584, 405],      // she has to luff to miss him
], LS, 425);
export const boatAt = (k: BState[], tau: number): BState => {
  const t = Math.max(T0, Math.min(T1, tau)), i = Math.floor(t), u = t - i, a = k[i - T0], b = k[Math.min(T1, i + 1) - T0];
  const L = (p: number, q: number) => p + (q - p) * u;
  return { x: L(a.x, b.x), y: L(a.y, b.y), psi: L(a.psi, b.psi), v: L(a.v, b.v), th: L(a.th, b.th), heel: L(a.heel, b.heel), boom: L(a.boom, b.boom), jib: L(a.jib, b.jib), side: L(a.side, b.side), luff: L(a.luff, b.luff) };
};
