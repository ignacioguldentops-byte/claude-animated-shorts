// The pole vault drawn in the runway plane: the (bent) pole and the articulated vaulter on one card.
import { Pen, P2, figure, figPts, Char, Pose, INK } from "./toon";
import { broomHead } from "./fx9";

export const SU = 0.00216;   // metres per figure design unit
/** the card: canvas X = (y - Y0) * K, Y = (Z1 - z) * K; world (y, z) in the runway plane */
export type VCard = { Y0: number; Z1: number; K: number; W: number; H: number };
export const VC: VCard = { Y0: 90.8, Z1: 6.5, K: 200, W: 13.6, H: 6.8 };
/** the small card of the boy's broom vault over the orchard wall (sharper: 600 px a metre) */
/** the sharper card of the adult vaults as shown here (u <= 34: the pole never falls back past y 96.4); 400 px a metre */
export const VCV: VCard = { Y0: 96.4, Z1: 6.9, K: 400, W: 7.0, H: 6.9 };
export const VCB: VCard = { Y0: 95.4, Z1: 3.0, K: 600, W: 7.2, H: 3.2 };
export type VS = {
  tip: P2; grip: P2; sag: number; col: string;        // pole: tip and grip end (world), bulge (m, + = up/forward)
  hip: P2; th: number; pose: Pose; hands: [P2, P2]; broom?: boolean;  // body: hip (world), direction hip->neck (rad), hands (world: left, right)
};
/** a point of the pole at t (0 tip .. 1 grip end): a quadratic curve with bulge sag at the middle */
export const polePt = (tip: P2, grip: P2, sag: number, t: number): P2 => {
  const dy = grip[0] - tip[0], dz = grip[1] - tip[1], c = Math.hypot(dy, dz) || 1, n: P2 = [dz / c, -dy / c];
  const m: P2 = [(tip[0] + grip[0]) / 2 + 2 * sag * n[0], (tip[1] + grip[1]) / 2 + 2 * sag * n[1]];
  const a = (1 - t) * (1 - t), b = 2 * t * (1 - t), d = t * t;
  return [a * tip[0] + b * m[0] + d * grip[0], a * tip[1] + b * m[1] + d * grip[1]];
};
/** bulge of a pole of length L whose ends are c apart (parabola arc length ~ c + 8 h^2 / 3c) */
export const sagFor = (L: number, c: number) => Math.sqrt(Math.max(0, (3 * c * (L - c)) / 8));

export const fxVaultScene = (p: Pen, c: Char, s: VS, vc: VCard = VC) => {
  const { Y0, Z1, K } = vc, g = p.g;
  const C = ([y, z]: P2): P2 => [(y - Y0) * K, (Z1 - z) * K];
  // pole: ink, colour, a highlight, grip tape at the top end, a plug at the tip
  const pts: P2[] = []; for (let i = 0; i <= 48; i++) pts.push(C(polePt(s.tip, s.grip, s.sag, i / 48)));
  if (s.broom) {   // the grandmother's broom: wooden stick, the straw head at the planted end
    p.stroke(pts, 0.06 * K, INK); p.stroke(pts, 0.036 * K, "#b5713a"); p.stroke(pts.map(([x, y]) => [x - 0.006 * K, y - 0.008 * K] as P2), 0.01 * K, "#e0a56a");
    const a = pts[0], b = pts[3], l = Math.hypot(a[0] - b[0], a[1] - b[1]) || 1; broomHead(p, a, [(a[0] - b[0]) / l, (a[1] - b[1]) / l], 0.26 * K);
  } else {
    p.stroke(pts, 0.085 * K, INK); p.stroke(pts, 0.052 * K, s.col);
    p.stroke(pts.slice(2, 40).map(([x, y]) => [x - 0.008 * K, y - 0.012 * K] as P2), 0.012 * K, "#ffffff");
    p.stroke(pts.slice(41), 0.058 * K, "#2a2d36"); p.dot(pts[0][0], pts[0][1], 0.045 * K, "#2a2d36");
  }
  // the body: figure() mapped so that its hip lands on s.hip and its "up" points along th
  const q0: Pose = { ...s.pose, handL: undefined, handR: undefined };
  const F = figPts(c, q0), hy = F.hip[1];
  const r: P2 = [Math.sin(s.th), -Math.cos(s.th)], d: P2 = [Math.cos(s.th), Math.sin(s.th)], k = K * SU;
  const toLocal = ([y, z]: P2): P2 => { const ry = y - s.hip[0], rz = z - s.hip[1]; return [300 + (ry * r[0] + rz * r[1]) / SU, hy - (ry * d[0] + rz * d[1]) / SU]; };
  const pose: Pose = { ...s.pose, handL: toLocal(s.hands[0]), handR: toLocal(s.hands[1]) };
  const a = k * r[0], b = -k * r[1], cc = -k * d[0], dd = k * d[1];
  const e = (s.hip[0] - Y0) * K - a * 300 - cc * hy, f = (Z1 - s.hip[1]) * K - b * 300 - dd * hy;
  g.save(); g.transform(a, b, cc, dd, e, f); figure(p, c, pose); g.restore();
};
