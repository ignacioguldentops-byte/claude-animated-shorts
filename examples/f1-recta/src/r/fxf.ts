// "La recta": gag cards (doodle style: thick ink outline, flat saturated fills). Only digits and "DRS" as text.
import { Pen, P2, INK, rrect } from "./toon";
const W = "#fbfaf4";
const txt = (p: Pen, s: string, x: number, y: number, px: number, col = INK, stroke = 0) => {
  const g = p.g; g.save(); g.font = `900 ${px}px Arial Black, Arial, sans-serif`; g.textAlign = "center"; g.textBaseline = "middle";
  if (stroke) { g.lineJoin = "round"; g.lineWidth = stroke; g.strokeStyle = INK; g.strokeText(s, x, y); }
  g.fillStyle = col; g.fillText(s, x, y); g.restore();
};
/** a stopwatch showing "1" (one second), 300x340; a = hand angle */
export const fxStopwatch = (p: Pen, a: number, label = "1") => {
  p.poly(rrect(126, 8, 174, 44, 8), "#e2332b", 9); p.poly([[60, 70], [88, 46], [104, 64], [76, 88]], "#e2332b", 8);
  p.ell(150, 196, 128, 128, "#ffd21a", 13); p.ell(150, 196, 104, 104, W, 9);
  for (let i = 0; i < 12; i++) { const t = (i * Math.PI) / 6; p.stroke([[150 + 84 * Math.cos(t), 196 + 84 * Math.sin(t)], [150 + 96 * Math.cos(t), 196 + 96 * Math.sin(t)]], i % 3 ? 5 : 9); }
  p.ell(150, 196, 66, 66, "#ff4f9a", 0, -90, -90 + 30, 0);
  txt(p, label, 150, 206, 120, "#e2332b", 14);
  p.stroke([[150, 196], [150 + 86 * Math.cos(a), 196 + 86 * Math.sin(a)]], 9); p.dot(150, 196, 12);
};
/** the rear wing with the flap open (DRS), 420x300; open 0..1 */
export const fxDRS = (p: Pen, open: number, col = "#22c04a") => {
  p.poly(rrect(10, 10, 410, 290, 40), col, 13);
  p.poly([[70, 230], [110, 70], [130, 70], [94, 230]], INK, 0); p.poly([[290, 230], [326, 70], [346, 70], [314, 230]], INK, 0);
  p.poly(rrect(60, 182, 360, 222, 16), W, 9);   // main plane
  const a = -open * 0.9, cx = 210, cy = 140, hw = 150, hh = 16, c = Math.cos(a), s = Math.sin(a);
  const R = (x: number, y: number): P2 => [cx + x * c - y * s, cy + x * s * 0 + y * c - x * Math.sin(a) * 0.12];
  p.poly([R(-hw, -hh), R(hw, -hh), R(hw, hh), R(-hw, hh)], "#ffd21a", 9);   // the flap, lifting
  if (open > 0.3) for (let k = 0; k < 3; k++) p.stroke([[40 + k * 4, 60 + k * 30], [120 + k * 4, 60 + k * 30]], 8, W);
  txt(p, "DRS", 210, 262, 54, W, 10);
};
/** a cartoon bird wing (feathers), 400x260, flapping with t (0..1); the root is at the left */
export const fxWing = (p: Pen, t: number, col = W) => {
  const up = Math.sin(t * Math.PI * 2) * 0.5, pts: P2[] = [[20, 200]];
  const tip = (k: number): P2 => { const r = 150 + k * 60, a = -0.2 - up - k * 0.12; return [20 + r * Math.cos(a), 200 + r * Math.sin(a)]; };
  for (let k = 0; k < 4; k++) pts.push(tip(k));
  pts.push([330, 210 - up * 120]); pts.push([200, 240]);
  p.poly(pts, col, 12);
  for (let k = 1; k < 4; k++) { const e = tip(k); p.stroke([[60 + k * 30, 210], [e[0] - 30, e[1] + 30]], 6, "#9bd6ff"); }
};
/** pause (two bars) / play (triangle) HUD, 300x300 */
export const fxPause = (p: Pen) => { p.ell(150, 150, 136, 136, "#e2332b", 13); p.poly(rrect(92, 82, 134, 218, 10), W, 0); p.poly(rrect(166, 82, 208, 218, 10), W, 0); };
export const fxPlay = (p: Pen) => { p.ell(150, 150, 136, 136, "#22c04a", 13); p.poly([[112, 80], [222, 150], [112, 220]], W, 0); };
/** a glowing painted line (seen flat on the asphalt), 1000x80, pulsing with t */
export const fxLine = (p: Pen, t: number, col = "#ffe14a") => {
  const g = p.g; g.save(); g.globalAlpha = 0.45 + 0.25 * Math.sin(t * Math.PI * 2);
  p.poly(rrect(0, 0, 1000, 80, 30), col, 0); g.restore(); p.poly(rrect(10, 22, 990, 58, 16), W, 0);
};
/** green chevrons painted down the DRS zone (flat on the asphalt), 300x1200, scrolling with t; they point to -y (up the image) */
export const fxStrip = (p: Pen, t: number) => {
  for (let k = 0; k < 6; k++) { const y = ((k / 6 + t) % 1) * 1200; p.line([[40, y + 150], [150, y + 40], [260, y + 150]], "#22e05a", 46); }
};
/** a lap board: a black board with a big "1" and a chequered strip, 300x340 */
export const fxLap = (p: Pen) => {
  p.stroke([[150, 300], [150, 336]], 22); p.poly(rrect(14, 10, 286, 300, 24), "#1a1a24", 13);
  for (let i = 0; i < 8; i++) for (let j = 0; j < 2; j++) if ((i + j) % 2 === 0) p.poly([[30 + i * 30, 30 + j * 28], [60 + i * 30, 30 + j * 28], [60 + i * 30, 58 + j * 28], [30 + i * 30, 58 + j * 28]], W, 0);
  txt(p, "1", 150, 194, 190, "#ffd21a", 16);
};
/** an overtaking arrow (curving round from behind and ahead), 420x260; col = the overtaker */
export const fxPass = (p: Pen, col: string) => {
  const pts: P2[] = []; for (let i = 0; i <= 24; i++) { const u = i / 24; pts.push([40 + 300 * u, 210 - 150 * Math.sin(u * Math.PI * 0.62)]); }
  p.stroke(pts, 50, INK); p.stroke(pts, 30, col);
  const [ex, ey] = pts[pts.length - 1], [bx, by] = pts[pts.length - 3], dx = ex - bx, dy = ey - by, n = Math.hypot(dx, dy) || 1, ux = dx / n, uy = dy / n;
  p.poly([[ex + ux * 64, ey + uy * 64], [ex - uy * 46, ey + ux * 46], [ex + uy * 46, ey - ux * 46]], col, 11);
};
/** a pointing glove ("you first"), 320x200; points to +x */
export const fxPoint = (p: Pen, col: string) => {
  p.poly(rrect(20, 60, 150, 170, 40), col, 12);
  p.poly(rrect(110, 72, 300, 116, 22), col, 11);
  for (let k = 0; k < 3; k++) p.poly(rrect(118, 112 + k * 18, 176, 140 + k * 18, 12), col, 8);
  p.poly(rrect(20, 150, 70, 196, 10), "#14204a", 9);
};
/** a red brake disc glowing, 260x260 */
export const fxHot = (p: Pen, t: number) => {
  const g = p.g; g.save(); g.globalAlpha = 0.6 + 0.3 * Math.sin(t * 9); p.ell(130, 130, 120, 120, "#ff6a1a", 0); g.restore();
  p.ell(130, 130, 92, 92, "#ff2a1a", 11); p.ell(130, 130, 38, 38, "#ffd21a", 9);
  for (let k = 0; k < 8; k++) { const a = (k * Math.PI) / 4 + t; p.dot(130 + 64 * Math.cos(a), 130 + 64 * Math.sin(a), 8, "#ffd21a"); }
};
/** a chequered flag waving (finish), 320x320 */
export const fxCheq = (p: Pen, t: number) => {
  p.stroke([[30, 16], [30, 312]], 18); p.stroke([[30, 16], [30, 312]], 9, "#c79a52");
  const wv = (i: number, j: number): P2 => [38 + i * 34, 24 + j * 34 + 12 * Math.sin(i * 0.8 + t * 8)];
  p.poly([...Array.from({ length: 9 }, (_, i) => wv(i, 0)), ...Array.from({ length: 9 }, (_, i) => wv(8 - i, 5))], W, 12);
  for (let i = 0; i < 8; i++) for (let j = 0; j < 5; j++) if ((i + j) % 2 === 0) p.poly([wv(i, j), wv(i + 1, j), wv(i + 1, j + 1), wv(i, j + 1)], INK, 0);
};
/** v2: the "speed button": a big red arcade button with a lightning bolt on a yellow/black housing, 360x400.
 *  press 0..1 = a gloved finger comes down and pushes it; glow 0..1 = rays when it fires */
export const fxButton = (p: Pen, press: number, glow: number, col = "#1f6bff") => {
  const g = p.g;
  if (glow > 0) { g.save(); g.globalAlpha = glow; for (let k = 0; k < 10; k++) { const a = (k * Math.PI) / 5 + glow * 0.3; p.stroke([[180 + 120 * Math.cos(a), 290 + 80 * Math.sin(a)], [180 + 172 * Math.cos(a), 290 + 118 * Math.sin(a)]], 14, "#ffd21a"); } g.restore(); }
  p.poly(rrect(40, 290, 320, 384, 26), "#1a1a24", 12);                                    // housing
  for (let k = 0; k < 6; k++) p.poly([[60 + k * 44, 300], [84 + k * 44, 300], [64 + k * 44, 374], [40 + k * 44, 374]].map(([x, y]) => [Math.max(52, Math.min(308, x)), y] as P2), "#ffd21a", 0);
  p.poly(rrect(40, 290, 320, 384, 26), "rgba(0,0,0,0)", 12);
  const dz = 34 * press;
  p.poly(rrect(70, 236 + dz, 290, 300, 20), "#a8141e", 11);                              // dome side
  p.ell(180, 236 + dz, 110, 40, "#ff2a2a", 11);                                           // dome top
  p.poly([[192, 214 + dz], [160, 240 + dz], [182, 240 + dz], [166, 262 + dz], [204, 230 + dz], [182, 230 + dz]], W, 6);   // bolt
  if (press > 0) {                                                                       // a white cartoon glove, index finger down
    const y = -150 + 352 * Math.min(1, press * 1.25);
    p.poly(rrect(166, y - 70, 200, y + 24, 16), W, 10);                                  // index finger
    p.poly(rrect(112, y - 150, 246, y - 50, 40), W, 11);                                 // the fist
    for (let k = 0; k < 3; k++) p.stroke([[136 + k * 30, y - 62], [136 + k * 30, y - 90]], 7);   // knuckle lines
    p.poly(rrect(122, y - 196, 236, y - 146, 14), col, 10);                              // cuff, the driver's colour
  }
};
/** a lightning bolt (speed), 160x260 */
export const fxBolt = (p: Pen) => { p.poly([[110, 6], [24, 146], [80, 146], [44, 254], [140, 104], [84, 104], [124, 6]], "#ffe14a", 11); };
/** a position badge: a coloured disc with a big digit, 260x260 */
export const fxNum = (p: Pen, n: string, col: string) => { p.ell(130, 130, 118, 118, col, 13); p.ell(130, 130, 92, 92, W, 0); txt(p, n, 130, 142, 150, col, 14); };
