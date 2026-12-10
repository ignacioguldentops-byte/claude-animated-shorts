// Gag drawings of "La tostada": the cat, a doodle slice of toast, the butter splat, the CULPABLE stamp, Paco's name tag,
// the week of breakfasts, the scared butter, a storm cloud, the turn arrow, the height arrow, the counter, "2 of 3".
import { Pen, INK, rrect, P2 } from "./toon";
const txt = (p: Pen, s: string, x: number, y: number, px: number, col = INK, stroke = 0, rot = 0) => {
  const g = p.g; g.save(); g.translate(x, y); g.rotate(rot); g.font = `900 ${px}px Arial, sans-serif`; g.textAlign = "center"; g.textBaseline = "middle";
  if (stroke) { g.lineJoin = "round"; g.lineWidth = stroke; g.strokeStyle = INK; g.strokeText(s, 0, 0); } g.fillStyle = col; g.fillText(s, 0, 0); g.restore();
};
const hs = (k: number) => { const v = Math.sin(k * 77.3 + 5.1) * 43758.5453; return v - Math.floor(v); };
/** the orange cat sitting, 420x460 (paws at y 440). pose: 0 calm, 1 shocked, 2 innocent (eyes closed), 3 licking, 4 looking up;
 *  t swings the tail, lx/ly move the pupils (-1..1) */
export const fxCat = (p: Pen, pose: number, t = 0, lx = 0, ly = 0) => {
  const O = "#ff9a2e", D = "#d8640c", C = "#fff1d6", PK = "#ff86ae";
  const sw = 30 * Math.sin(t * 6.283), up = pose === 1;
  if (up) p.line([[300, 400], [352, 360], [366, 250], [352, 150]], O, 44); else p.line([[300, 404], [362, 386], [384 + sw * 0.4, 322], [366 + sw, 262]], O, 30);
  p.ell(210, 345, 108, 96, O, 10);
  for (const x of [130, 290]) p.stroke([[x, 300], [x + (x < 210 ? 26 : -26), 318]], 12, D);
  for (const x of [118, 302]) p.stroke([[x, 340], [x + (x < 210 ? 30 : -30), 352]], 12, D);
  p.ell(210, 378, 60, 62, C, 0);
  p.ell(168, 430, 36, 20, C, 8); p.ell(252, 430, 36, 20, C, 8);
  const hy = pose === 4 ? 170 : 190, e = up ? 16 : 0;
  for (const s of [-1, 1]) { p.poly([[210 + s * (104 + e), hy - 36], [210 + s * (118 + e * 2), hy - 132 + e * 2], [210 + s * 36, hy - 84]], O, 10); p.poly([[210 + s * (96 + e), hy - 56], [210 + s * (106 + e * 2), hy - 108 + e * 2], [210 + s * 60, hy - 84]], PK, 0); }
  p.ell(210, hy, 120, 98, O, 10);
  for (const x of [-26, 0, 26]) p.stroke([[210 + x, hy - 94], [210 + x * 0.8, hy - 62]], 12, D);
  for (const s of [-1, 1]) p.stroke([[210 + s * 116, hy + 4], [210 + s * 84, hy + 10]], 12, D);
  p.ell(210, hy + 40, 54, 36, C, 0);
  const ey = hy - 8 + (pose === 4 ? -8 : 0);
  for (const s of [-1, 1]) {
    const x = 210 + s * 50;
    if (pose === 2 || pose === 3) p.arc(x, ey + 6, 24, 20, 200, 340, 9);
    else { const r = pose === 1 ? 34 : 27; p.ell(x, ey, r, r + 2, "#ffffff", 8); p.dot(x + lx * 10, ey + ly * 10 + (pose === 4 ? -10 : 0), pose === 1 ? 9 : 14, INK); if (pose !== 1) p.dot(x + lx * 10 - 5, ey + ly * 10 - 6 + (pose === 4 ? -10 : 0), 4, "#ffffff"); }
  }
  p.poly([[198, hy + 22], [222, hy + 22], [210, hy + 36]], PK, 6);
  if (pose === 1) p.ell(210, hy + 58, 16, 20, "#7a1a2a", 7);
  else if (pose === 3) { p.arc(196, hy + 38, 14, 14, 0, 180, 7); p.arc(224, hy + 38, 14, 14, 0, 180, 7); p.poly(rrect(196, hy + 46, 224, hy + 84 + 8 * Math.sin(t * 12.6), 13), PK, 7); }
  else { p.arc(196, hy + 38, 14, 14, 0, 180, 7); p.arc(224, hy + 38, 14, 14, 0, 180, 7); }
  for (const s of [-1, 1]) for (const k of [-1, 0, 1]) p.stroke([[210 + s * 62, hy + 36 + k * 8], [210 + s * 138, hy + 30 + k * 22]], 5, INK);
  if (pose === 1) for (let k = 0; k < 9; k++) { const a = -2.7 + k * 0.52; p.stroke([[210 + 150 * Math.cos(a), hy + 140 * Math.sin(a)], [210 + 182 * Math.cos(a), hy + 172 * Math.sin(a)]], 9, INK); }
};
/** a doodle slice of toast, 220x240: buttered or plain (the toasted side) */
export const fxToastI = (p: Pen, butter: boolean) => {
  const o: P2[] = [[34, 222], [186, 222], [196, 212], [196, 96]]; for (let k = 1; k < 6; k++) { const a = -Math.PI / 2 + k * Math.PI / 6; o.push([200 + 16 * Math.cos(a), 74 - 22 * Math.sin(a) * -1]); }
  const top: P2[] = []; for (let k = 0; k <= 12; k++) { const a = (k / 12) * Math.PI; top.push([110 + 96 * Math.cos(a), 62 - 44 * Math.sin(a)]); }
  const pts: P2[] = [[30, 222], [190, 222], [198, 210], [198, 100], [212, 86], [212, 64], ...top.slice(1, 12), [8, 64], [8, 86], [22, 100], [22, 210]];
  void o; p.poly(pts, "#b0661e", 11);
  const inner: P2[] = pts.map(([x, y]) => [110 + (x - 110) * 0.8, 126 + (y - 126) * 0.82] as P2);
  p.poly(inner, butter ? "#f2bc5a" : "#e0a040", 0);
  if (butter) { const b: P2[] = []; for (let k = 0; k < 30; k++) { const a = (k / 30) * 6.283, r = 62 + 9 * Math.sin(3 * a + 1) + 6 * Math.sin(7 * a); b.push([110 + r * 1.05 * Math.cos(a), 128 + r * 1.1 * Math.sin(a)]); }
    p.poly(b, "#ffdc00", 7); p.arc(96, 112, 34, 30, 190, 280, 10, "#fff7b0"); p.poly(rrect(118, 126, 152, 152, 6), "#fff06a", 5); }
  else { p.ell(110, 132, 54, 58, "#c47a2a", 0); p.ell(110, 132, 34, 38, "#a85e1c", 0); for (let k = 0; k < 7; k++) p.dot(60 + hs(k) * 100, 80 + hs(k + 9) * 110, 5, "#8a4a16"); }
};
/** the butter splat on the floor, 400x300 */
export const fxSplat = (p: Pen) => {
  const b: P2[] = []; for (let k = 0; k < 44; k++) { const a = (k / 44) * 6.283, r = 96 + 34 * Math.sin(5 * a + 0.6) + 16 * Math.sin(9 * a + 2); b.push([200 + r * 1.35 * Math.cos(a), 150 + r * 0.95 * Math.sin(a)]); }
  p.poly(b, "#ffdc00", 9); for (const [x, y, r] of [[40, 60, 16], [368, 80, 13], [350, 250, 17], [52, 246, 12], [200, 20, 11]] as [number, number, number][]) p.ell(x, y, r, r * 0.8, "#ffdc00", 7);
  p.arc(170, 130, 70, 50, 190, 260, 12, "#fff7b0");
};
/** the red stamp, 760x300 */
export const fxStamp = (p: Pen, s: string) => {
  const g = p.g; g.save(); g.translate(380, 150); g.rotate(-0.1); g.translate(-380, -150);
  p.poly(rrect(34, 44, 726, 256, 30), "#fff6ec", 0); g.lineJoin = "round"; g.strokeStyle = "#e3262a"; g.lineWidth = 22; p.path(rrect(34, 44, 726, 256, 30), true); g.stroke();
  g.lineWidth = 7; p.path(rrect(62, 72, 698, 228, 16), true); g.stroke(); txt(p, s, 380, 156, 118, "#e3262a"); g.restore();
};
/** a name sticker, 460x250 */
export const fxName = (p: Pen, s: string) => {
  p.poly(rrect(14, 14, 446, 236, 30), "#fffdf6", 11); p.poly(rrect(14, 14, 446, 92, 30), "#e3262a", 11); p.poly([[14, 70], [446, 70], [446, 96], [14, 96]], "#e3262a", 0);
  p.stroke([[14, 96], [446, 96]], 9); txt(p, "HOLA, SOY", 230, 56, 46, "#ffffff"); txt(p, s, 230, 168, 112, "#1f3ac0");
};
/** the week: L M X J V S D, 760x200; the first n days are crossed in red */
export const fxWeek = (p: Pen, n: number) => {
  p.poly(rrect(10, 10, 750, 190, 26), "#24346a", 11);
  "LMXJVSD".split("").forEach((c, i) => { const x = 62 + i * 106, on = i < n; p.poly(rrect(x - 44, 36, x + 44, 164, 14), on ? "#e3262a" : "#fffdf6", 7);
    if (on) { p.stroke([[x - 26, 64], [x + 26, 136]], 16, "#ffffff"); p.stroke([[x + 26, 64], [x - 26, 136]], 16, "#ffffff"); } else txt(p, c, x, 104, 76, "#24346a"); });
};
/** the butter's scared face, 220x160 */
export const fxButterFace = (p: Pen, k = 0) => {
  for (const x of [70, 150]) { p.ell(x, 62, 26, 30, "#ffffff", 7); p.dot(x + (k ? 6 : -4), 68, 10, INK); }
  p.ell(110, 122, 20, 22, "#7a1a2a", 7); p.poly([[196, 20], [210, 52], [196, 66], [182, 52]], "#3fd0ff", 6); p.poly([[24, 30], [34, 54], [24, 64], [14, 54]], "#3fd0ff", 6);
};
/** a storm cloud, 420x400; flash draws the bolt */
export const fxStorm = (p: Pen, flash: boolean) => {
  if (flash) p.poly([[214, 190], [150, 300], [204, 300], [170, 392], [290, 262], [232, 262], [272, 190]], "#ffe21a", 10);
  for (const [x, y, r] of [[120, 150, 78], [210, 110, 96], [306, 150, 80], [210, 176, 90]] as [number, number, number][]) p.ell(x, y, r, r * 0.8, "#4a4864", 11);
  for (const [x, y, r] of [[120, 150, 70], [210, 110, 88], [306, 150, 72], [210, 176, 84]] as [number, number, number][]) p.ell(x, y, r, r * 0.8, "#4a4864", 0);
  for (const s of [-1, 1]) p.stroke([[210 + s * 62, 122], [210 + s * 26, 140]], 11, "#ffffff"); p.arc(210, 196, 34, 22, 200, 340, 9, "#ffffff");
};
/** the turn arrow, 420x420: an arc of frac turns (clockwise from the top) with an arrow head and a label in the middle */
export const fxArc = (p: Pen, frac: number, label = "") => {
  const a1 = -90 + 360 * Math.min(frac, 0.94), R = 150;
  if (frac > 0.02) { p.arc(210, 210, R, R, -90, a1, 54, INK); p.arc(210, 210, R, R, -90, a1, 34, "#ffd21a");
    const a = (a1 * Math.PI) / 180, c = Math.cos(a), s = Math.sin(a), x = 210 + R * c, y = 210 + R * s;
    p.poly([[x - 54 * c, y - 54 * s], [x + 54 * c, y + 54 * s], [x - 70 * s, y + 70 * c]], "#ffd21a", 10); }
  if (label) txt(p, label, 210, 222, label.length > 1 ? 120 : 170, "#ffffff", 26);
};
/** the height arrow, 300x720: a vertical double arrow with a label */
export const fxHeight = (p: Pen, s: string) => {
  p.stroke([[150, 60], [150, 660]], 34, INK); p.stroke([[150, 60], [150, 660]], 18, "#ffd21a");
  p.poly([[150, 10], [206, 96], [94, 96]], "#ffd21a", 10); p.poly([[150, 710], [206, 624], [94, 624]], "#ffd21a", 10);
  p.poly(rrect(14, 300, 286, 420, 26), "#fffdf6", 10); txt(p, s, 150, 364, s.length > 4 ? 74 : 92, "#e3262a");
};
/** the counter, 660x300: a small label and a big value */
export const fxCount = (p: Pen, label: string, value: string) => {
  p.poly(rrect(12, 12, 648, 288, 34), "#24346a", 12); p.poly(rrect(36, 104, 624, 262, 20), "#10162e", 7);
  txt(p, label, 330, 62, 58, "#ffd21a"); txt(p, value, 330, 188, value.length > 5 ? 128 : 140, "#ffffff");
};
/** two of three: three slices on a board, 800x340; k 0 = all buttered, 1 = the first two turned over, 2 = + red arrows */
export const fxRatio = (p: Pen, k: number) => {
  p.poly(rrect(12, 12, 788, 328, 34), "#fffdf6", 12);
  for (let i = 0; i < 3; i++) { const x = 40 + i * 255, down = k >= 1 && i < 2; p.g.save(); p.g.translate(x, 34); p.g.scale(0.95, 0.95);
    if (down && k >= 1) p.poly(rrect(-8, -8, 228, 248, 24), "#ffd7d0", 0); fxToastI(p, !down); p.g.restore();
    if (down && k >= 2) p.poly([[x + 78, 232], [x + 130, 232], [x + 130, 276], [x + 164, 276], [x + 104, 326], [x + 44, 276], [x + 78, 276]], "#e3262a", 8);
    if (!down && k >= 2) { p.stroke([[x + 60, 286], [x + 96, 318], [x + 160, 250]], 30, INK); p.stroke([[x + 60, 286], [x + 96, 318], [x + 160, 250]], 16, "#1fb456"); } }
};
/** the thought: a little table with a red cloth and a question mark (inside fxThink, 620x460) */
export const thinkTable = (p: Pen) => {
  p.poly([[150, 190], [400, 190], [400, 230], [150, 230]], "#e3262a", 9); for (let i = 0; i < 5; i++) p.poly([[160 + i * 50, 194], [185 + i * 50, 194], [185 + i * 50, 226], [160 + i * 50, 226]], "#ffffff", 0);
  p.stroke([[176, 230], [176, 330]], 22, INK); p.stroke([[374, 230], [374, 330]], 22, INK); p.stroke([[176, 230], [176, 326]], 10, "#e0aa62"); p.stroke([[374, 230], [374, 326]], 10, "#e0aa62");
  txt(p, "?", 470, 150, 190, "#e3262a", 14); p.g.save(); p.g.translate(232, 128); p.g.scale(0.38, 0.38); fxToastI(p, true); p.g.restore();
};
/** speed lines behind a falling thing, 200x300 */
export const fxFallLines = (p: Pen) => { for (const [x, a, b] of [[50, 20, 200], [100, 60, 280], [150, 10, 180]] as [number, number, number][]) p.stroke([[x, a], [x, b]], 12, "#ffffff"); };
