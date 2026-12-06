// "La recta": the last lap of an invented F1 duel on a paperclip circuit (straight A north, a 180° right-hander, straight
// B south). Each car runs a speed programme (m/frame) and a lateral offset programme along the track centreline; tools/race.py
// is the Python twin used to solve the gaps (tools/solve_race.py). World: Z up, metres; yaw 0 = heading +Y, yaw > 0 turns left.
export const R = 30, LA = 560, SU = LA + Math.PI * R;   // arclength: straight A [0, LA], the turn [LA, SU], straight B [SU, ...]
export const Y_DRS = -250, Y_FIN = -331;                 // straight B (x = +R): the DRS detection line and the finish line
export const S_DRS = SU - Y_DRS, S_FIN = SU - Y_FIN;
export type CState = { x: number; y: number; yaw: number; s: number; d: number; v: number; acc: number; steer: number; pitch: number; roll: number; spin: number; drs: number; brake: number };
const sm = (u: number) => { const t = Math.max(0, Math.min(1, u)); return t * t * (3 - 2 * t); };
const lin = (K: number[][], t: number) => {
  if (t <= K[0][0]) return K[0][1];
  for (let i = 1; i < K.length; i++) if (t <= K[i][0]) { const [a, va] = K[i - 1], [b, vb] = K[i]; return va + (vb - va) * sm((t - a) / (b - a)); }
  return K[K.length - 1][1];
};
/** centreline point, heading yaw and curvature at arclength s */
export const track = (s: number) => {
  if (s < LA) return { x: -R, y: -LA + s, yaw: 0, k: 0 };
  if (s < SU) { const p = (s - LA) / R; return { x: -R * Math.cos(p), y: R * Math.sin(p), yaw: -p, k: -1 / R }; }
  return { x: R, y: -(s - SU), yaw: -Math.PI, k: 0 };
};
const T0 = 0, T1 = 820;
// speeds (m/frame) and lateral offsets (m, + = to the right of the heading); solved in tools/solve_race.py
const VD = [[0, 1.85], [352, 1.85], [376, 1.1], [425, 1.1], [445, 1.72], [470, 1.9], [500, 1.85], [520, 1.85], [532, 1.85], [566, 0.62], [612, 0.62], [622, 0.6], [648, 0.62], [716, 1.75], [760, 0.9]];
const VL = [[0, 1.85], [280, 1.85], [312, 2.35], [345, 2.35], [362, 1.85], [376, 1.1], [425, 1.1], [432, 1.3], [445, 1.45], [470, 1.499], [490, 1.821], [532, 1.85], [560, 0.8], [600, 0.62], [612, 0.66], [622, 0.45], [650, 0.395], [662, 1.0], [716, 2.057], [760, 0.9]];
const DD = [[0, 0], [470, 0], [800, 0]];
const DL = [[0, 0], [290, 0], [330, 3.6], [368, 3.6], [392, 0], [440, 0], [458, 3.0], [800, 3.0]];
/** DRS flap open intervals [open, close] (tau) */
const DRS: Record<"L" | "D", [number, number][]> = { L: [[275, 360], [686, 722]], D: [[446, 534]] };
const build = (k: "L" | "D", s0: number, t0: number) => {
  const V = k === "L" ? VL : VD, Dk = k === "L" ? DL : DD, n = T1 - T0 + 1, S = new Array<number>(n);
  let s = s0; for (let t = t0; t <= T1; t++) { S[t - T0] = s; s += lin(V, t); }
  s = s0; for (let t = t0 - 1; t >= T0; t--) { s -= lin(V, t); S[t - T0] = s; }
  return { S, V, Dk };
};
const CARS = { D: build("D", 70, 102), L: build("L", 48, 102) };
const WR = 0.36, WB = 3.6;   // wheel radius, wheelbase
export const carAt = (k: "L" | "D", tau: number, frozen = false): CState => {
  const C = CARS[k], t = Math.max(T0, Math.min(T1 - 1, tau)), i = Math.floor(t), u = t - i;
  const s = C.S[i - T0] + (C.S[i + 1 - T0] - C.S[i - T0]) * u;
  const v = lin(C.V, t), acc = lin(C.V, t + 1) - lin(C.V, t - 1), d = lin(C.Dk, t);
  const dd = (lin(C.Dk, t + 2) - lin(C.Dk, t - 2)) / 4 / Math.max(0.2, v);     // lateral slope dd/ds
  const T = track(s), lat = -Math.atan(dd), yaw = T.yaw + lat;
  const x = T.x + d * Math.cos(T.yaw), y = T.y + d * Math.sin(T.yaw);
  const steer = Math.atan(WB * T.k) + lat * 2.2;
  const pitch = Math.max(-0.03, Math.min(0.012, acc * 0.12));                  // nose dips under braking
  const roll = -0.015 * (T.k !== 0 ? Math.min(1, v / 1.2) : 0);
  let drs = 0; for (const [a, b] of DRS[k]) drs = Math.max(drs, sm((t - a) / 6) * (1 - sm((t - b) / 5)));
  const brake = Math.max(0, Math.min(1, -acc / 0.06));
  return { x, y, yaw, s, d, v: frozen ? 0 : v, acc, steer, pitch, roll, spin: -s / WR, drs, brake: frozen ? brake * 0.6 : brake };
};
