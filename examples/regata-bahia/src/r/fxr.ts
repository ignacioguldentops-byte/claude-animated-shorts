// "La regata": gag cards (doodle style: thick ink outline, flat saturated fills).
import { Pen, P2, INK } from "./toon";
const W = "#fbfaf4";
/** a gust of wind, blowing to the right (+x), 600x300; t (0..1) scrolls the streaks */
export const fxWind = (p: Pen, t: number, col = "#7fdcff") => {
  for (let k = 0; k < 3; k++) {
    const y0 = 70 + k * 80, ph = t * 2 * Math.PI + k * 1.7, pts: P2[] = [];
    for (let i = 0; i <= 24; i++) { const x = 30 + i * 21; pts.push([x, y0 + 16 * Math.sin(i * 0.45 + ph) * (1 - i / 30)]); }
    p.stroke(pts, 26, INK); p.stroke(pts, 14, col);
    const [ex, ey] = pts[pts.length - 1]; p.poly([[ex + 34, ey], [ex - 6, ey - 30], [ex - 6, ey + 30]], col, 9);
  }
  const g = p.g; g.save(); g.globalAlpha = 0.9; for (let k = 0; k < 3; k++) p.ell(110 + k * 140 + ((t * 300) % 140), 50 + k * 95, 14, 6, W, 0); g.restore();
};
/** dirty air: a grey tangled cloud with scribbles, 420x300 */
export const fxDirty = (p: Pen, t: number) => {
  const bl: [number, number, number][] = [[120, 170, 80], [210, 130, 95], [300, 165, 85], [220, 205, 90]];
  for (const [x, y, r] of bl) p.ell(x + 6 * Math.sin(t * 6 + x), y, r, r * 0.78, "#8d93a3", 11);
  for (const [x, y, r] of bl) p.ell(x + 6 * Math.sin(t * 6 + x), y, r - 9, r * 0.78 - 9, "#8d93a3", 0);
  const sc: P2[] = []; for (let i = 0; i < 40; i++) { const a = i * 0.9 + t * 8, r = 30 + 40 * Math.abs(Math.sin(i * 0.37)); sc.push([210 + r * Math.cos(a) * 1.6, 165 + r * Math.sin(a) * 0.7]); }
  p.stroke(sc, 7, "#3e4352");
};
/** a U-turn arrow (a tack), 360x300; dir 1 = turning to the right */
export const fxTack = (p: Pen, dir = 1) => {
  const pts: P2[] = []; for (let i = 0; i <= 30; i++) { const a = Math.PI - (i / 30) * Math.PI; pts.push([180 + 110 * Math.cos(a) * dir, 190 - 110 * Math.sin(a)]); }
  p.stroke(pts, 46, INK); p.stroke(pts, 28, "#ffd21a");
  const [ex, ey] = pts[pts.length - 1]; p.poly([[ex - 44, ey - 4], [ex + 44, ey - 4], [ex, ey + 56]], "#ffd21a", 11);
};
/** the race committee's air horn with sound waves, 420x300 */
export const fxHorn = (p: Pen, t: number) => {
  p.poly([[60, 130], [210, 90], [210, 210], [60, 170]], "#e2332b", 12); p.poly([[30, 120], [70, 120], [70, 180], [30, 180]], "#f7c81e", 11);
  p.poly([[210, 70], [250, 70], [250, 230], [210, 230]], "#ff8a12", 12);
  for (let k = 0; k < 3; k++) { const r = 40 + k * 38 + 20 * t; p.arc(250, 150, r, r * 1.2, -50, 50, 12, INK); p.arc(250, 150, r, r * 1.2, -50, 50, 6, "#fff3b0"); }
};
/** the umpire's flag on a short stick (yellow or blue), 260x320, waving with t */
export const fxFlag = (p: Pen, col: string, t: number) => {
  p.stroke([[40, 20], [40, 310]], 16, INK); p.stroke([[40, 20], [40, 310]], 8, "#c79a52");
  const pts: P2[] = []; for (let i = 0; i <= 10; i++) pts.push([46 + i * 20, 30 + 10 * Math.sin(i * 0.7 + t * 8)]);
  for (let i = 10; i >= 0; i--) pts.push([46 + i * 20, 170 + 10 * Math.sin(i * 0.7 + t * 8 + 0.4)]);
  p.poly(pts, col, 11);
};
/** "give way": a red-bordered white triangle, point down, 320x290 */
export const fxYield = (p: Pen) => { p.poly([[20, 20], [300, 20], [160, 270]], "#e2332b", 12); p.poly([[64, 46], [256, 46], [160, 218]], W, 0); };
/** "priority": a yellow diamond with a white border, 300x300 */
export const fxPriority = (p: Pen) => { p.poly([[150, 10], [290, 150], [150, 290], [10, 150]], W, 12); p.poly([[150, 52], [248, 150], [150, 248], [52, 150]], "#ffc414", 9); };
/** a full-circle arrow (360 penalty turn), 320x320 */
export const fxSpin = (p: Pen, t: number) => {
  const pts: P2[] = []; for (let i = 0; i <= 40; i++) { const a = t * 2 * Math.PI + (i / 40) * Math.PI * 1.7; pts.push([160 + 110 * Math.cos(a), 160 + 110 * Math.sin(a)]); }
  p.stroke(pts, 44, INK); p.stroke(pts, 26, "#ff8a12");
  const [ex, ey] = pts[pts.length - 1], [bx, by] = pts[pts.length - 3], dx = ex - bx, dy = ey - by, n = Math.hypot(dx, dy) || 1, ux = dx / n, uy = dy / n;
  p.poly([[ex + ux * 50, ey + uy * 50], [ex - uy * 42, ey + ux * 42], [ex + uy * 42, ey - ux * 42]], "#ff8a12", 11);
};
/** rewind (replay) sign, 360x220 */
export const fxRewind = (p: Pen) => {
  p.poly([[14, 14], [346, 14], [346, 206], [14, 206]], "#e2332b", 12);
  p.poly([[170, 50], [170, 170], [80, 110]], W, 9); p.poly([[290, 50], [290, 170], [200, 110]], W, 9);
};
/** a green tick, 300x260 */
export const fxTick = (p: Pen) => { p.line([[40, 140], [120, 220], [270, 40]], "#22c04a", 46); };
/** a finish flag (chequered), 300x320 */
export const fxChequer = (p: Pen, t: number) => {
  p.stroke([[30, 20], [30, 310]], 16, INK); p.stroke([[30, 20], [30, 310]], 8, "#c79a52");
  for (let i = 0; i < 6; i++) for (let j = 0; j < 4; j++) {
    const x0 = 36 + i * 42, y0 = 30 + j * 40, w = (x: number) => 8 * Math.sin(x * 0.03 + t * 8);
    p.poly([[x0, y0 + w(x0)], [x0 + 42, y0 + w(x0 + 42)], [x0 + 42, y0 + 40 + w(x0 + 42)], [x0, y0 + 40 + w(x0)]], (i + j) % 2 ? INK : W, 0);
  }
  p.poly([[36, 30 + 8 * Math.sin(36 * 0.03 + t * 8)], [288, 30 + 8 * Math.sin(288 * 0.03 + t * 8)], [288, 190 + 8 * Math.sin(288 * 0.03 + t * 8)], [36, 190 + 8 * Math.sin(36 * 0.03 + t * 8)]], null, 10);
};
