// Gag drawings of "El espagueti": a forearm with a fist, number tags, the Nobel medal, a clock, the white flag, the whip
// wave, labels, the Italian flag, steam, a light bulb, a year calendar, the crossed "2", an anger mark, the wooden spoon.
import { Pen, INK, rrect, P2 } from "./toon";
const txt = (p: Pen, s: string, x: number, y: number, px: number, col = INK, stroke = 0, rot = 0) => {
  const g = p.g; g.save(); g.translate(x, y); g.rotate(rot); g.font = `900 ${px}px Arial, sans-serif`; g.textAlign = "center"; g.textBaseline = "middle";
  if (stroke) { g.lineJoin = "round"; g.lineWidth = stroke; g.strokeStyle = INK; g.strokeText(s, 0, 0); } g.fillStyle = col; g.fillText(s, 0, 0); g.restore();
};
/** a forearm coming up from below with a fist that grips at (150, 110), 300x700 */
export const fxArm = (p: Pen, skin: string, sleeve: string) => {
  p.poly([[98, 700], [104, 200], [196, 200], [202, 700]], skin, 11); p.poly([[84, 700], [92, 330], [208, 330], [216, 700]], sleeve, 11);
  p.poly(rrect(84, 300, 216, 352, 14), "#ffffff", 9);
  p.poly(rrect(76, 40, 224, 190, 56), skin, 11);
  for (const y of [76, 110, 144]) p.stroke([[110, y], [196, y]], 7);
  p.poly(rrect(60, 88, 128, 160, 30), skin, 10);
};
/** a number tag, 200x200 */
export const fxNum = (p: Pen, s: string, col = "#1f63e6") => { p.ell(100, 100, 86, 86, col, 12); txt(p, s, 100, 108, 130, "#ffffff"); };
/** the big "2" crossed out in red, 300x300 */
export const fxNo2 = (p: Pen) => {
  p.ell(150, 150, 132, 132, "#fffdf6", 13); txt(p, "2", 150, 164, 220, "#1f63e6", 10);
  p.arc(150, 150, 118, 118, 0, 360, 26, "#e3262a"); p.stroke([[68, 232], [232, 68]], 40, INK); p.stroke([[68, 232], [232, 68]], 24, "#e3262a");
};
/** the "2" with a green tick, 300x300 */
export const fxYes2 = (p: Pen) => {
  p.ell(150, 150, 132, 132, "#1fb456", 13); txt(p, "2", 130, 162, 210, "#ffffff");
  p.stroke([[176, 210], [206, 240], [262, 168]], 40, INK); p.stroke([[176, 210], [206, 240], [262, 168]], 22, "#ffd21a");
};
/** a gold medal on a ribbon with "NOBEL", 300x420 */
export const fxMedal = (p: Pen) => {
  p.poly([[70, 0], [136, 0], [176, 190], [120, 200]], "#1f63e6", 9); p.poly([[230, 0], [164, 0], [124, 190], [180, 200]], "#e3262a", 9);
  p.ell(150, 276, 124, 124, "#f0b830", 12); p.ell(150, 276, 96, 96, "#ffd95a", 7); txt(p, "NOBEL", 150, 282, 50, "#8a5a10");
  p.arc(150, 276, 110, 110, 200, 250, 9, "#fff6c0");
};
/** a small medal for the thought bubble (drawn inside fxThink, around (310, 200)) */
export const thinkMedal = (p: Pen) => { p.g.save(); p.g.translate(215, 55); p.g.scale(0.66, 0.66); fxMedal(p); p.g.restore(); txt(p, "?", 470, 180, 190, "#e3262a", 14); };
/** a wall clock whose hands turn with t (hours), 300x300 */
export const fxClock = (p: Pen, t: number) => {
  p.ell(150, 150, 136, 136, "#e3262a", 12); p.ell(150, 150, 108, 108, "#fffdf6", 8);
  for (let k = 0; k < 12; k++) { const a = (k * Math.PI) / 6; p.stroke([[150 + 88 * Math.sin(a), 150 - 88 * Math.cos(a)], [150 + 102 * Math.sin(a), 150 - 102 * Math.cos(a)]], k % 3 ? 5 : 10); }
  const h = (t / 12) * 2 * Math.PI, m = t * 2 * Math.PI;
  p.stroke([[150, 150], [150 + 54 * Math.sin(h), 150 - 54 * Math.cos(h)]], 14); p.stroke([[150, 150], [150 + 86 * Math.sin(m), 150 - 86 * Math.cos(m)]], 9); p.dot(150, 150, 12, "#e3262a");
};
/** a white flag on a stick, 300x340 */
export const fxFlag = (p: Pen, t = 0) => {
  p.stroke([[60, 30], [60, 330]], 22, INK); p.stroke([[60, 34], [60, 326]], 10, "#e0aa62");
  const w: P2[] = []; for (let i = 0; i <= 10; i++) w.push([66 + i * 21, 44 + 12 * Math.sin(i * 0.9 + t * 6.28)]);
  for (let i = 10; i >= 0; i--) w.push([66 + i * 21, 170 + 12 * Math.sin(i * 0.9 + 1 + t * 6.28)]);
  p.poly(w, "#fffdf6", 10);
};
/** the whip wave: a yellow zigzag arrow pointing right, 360x200 */
export const fxWave = (p: Pen) => {
  const pts: P2[] = [[20, 110], [70, 50], [120, 150], [170, 50], [220, 150], [262, 96]];
  p.stroke(pts, 44, INK); p.stroke(pts, 24, "#ffd21a"); p.poly([[246, 46], [346, 96], [250, 152]], "#ffd21a", 10);
};
/** a label on a coloured pill, 700x200 */
export const fxLabel = (p: Pen, s: string, bg = "#e3262a", fg = "#ffffff") => { p.poly(rrect(14, 24, 686, 176, 70), bg, 12); txt(p, s, 350, 106, s.length > 11 ? 68 : s.length > 9 ? 84 : 104, fg); };
/** the Italian flag waving, 320x220 */
export const fxItaly = (p: Pen, t = 0) => {
  const y = (x: number) => 10 * Math.sin(x / 40 + t * 6.28);
  ["#17a84b", "#fffdf6", "#e3262a"].forEach((c, i) => { const a = 20 + i * 94, b = a + 94; p.poly([[a, 30 + y(a)], [b, 30 + y(b)], [b, 190 + y(b)], [a, 190 + y(a)]], c, 0); });
  p.g.lineJoin = "round"; p.poly([[20, 30 + y(20)], [114, 30 + y(114)], [208, 30 + y(208)], [302, 30 + y(302)], [302, 190 + y(302)], [208, 190 + y(208)], [114, 190 + y(114)], [20, 190 + y(20)]], null, 11);
};
/** steam: three wavy lines rising, 240x300 */
export const fxSteam = (p: Pen, t: number) => {
  for (let k = 0; k < 3; k++) { const pts: P2[] = []; for (let i = 0; i <= 12; i++) pts.push([50 + k * 70 + 16 * Math.sin(i * 0.8 + t * 6.28 + k * 2), 280 - i * 21]);
    p.stroke(pts, 20, "#ffffff"); }
};
/** a light bulb, 240x320 */
export const fxBulb = (p: Pen) => {
  for (let k = 0; k < 7; k++) { const a = Math.PI * (0.05 + k * 0.15) + Math.PI; p.stroke([[120 + 110 * Math.cos(a), 130 + 110 * Math.sin(a)], [120 + 138 * Math.cos(a), 130 + 138 * Math.sin(a)]], 10, "#ffd21a"); }
  p.ell(120, 130, 86, 90, "#ffe14a", 11); p.poly(rrect(84, 210, 156, 274, 12), "#c9c6cc", 10); p.stroke([[88, 232], [152, 232]], 6); p.stroke([[88, 252], [152, 252]], 6);
  p.arc(120, 130, 60, 62, 200, 260, 10, "#fffdf0"); p.poly(rrect(102, 274, 138, 296, 8), INK, 0);
};
/** a tear-off calendar that shows a year (s) or a blank flying page (s = ""), 340x400; k tilts the top page */
export const fxYear = (p: Pen, s: string, k = 0) => {
  p.poly(rrect(20, 40, 320, 380, 24), "#fffdf6", 10); p.poly(rrect(20, 40, 320, 140, 24), "#e3262a", 10); p.poly([[20, 110], [320, 110], [320, 140], [20, 140]], "#e3262a", 0);
  for (const x of [90, 250]) p.ell(x, 40, 16, 16, "#c9c6cc", 7);
  if (s) txt(p, s, 170, 266, 112, "#1f63e6", 12);
  else { p.poly([[30, 150], [310, 150], [310 - 60 * k, 372 - 150 * k], [30 + 20 * k, 372 - 40 * k]], "#f2ecdc", 7); for (let i = 0; i < 3; i++) p.stroke([[70, 200 + i * 40], [270 - 40 * k, 200 + i * 40 - 20 * k]], 10, "#c9c6cc"); }
};
/** a red anger mark, 200x200 */
export const fxAnger = (p: Pen) => {
  for (const [a, b] of [[1, 1], [-1, 1], [1, -1], [-1, -1]] as [number, number][]) { const pts: P2[] = [[100 + a * 22, 100 + b * 78], [100 + a * 22, 100 + b * 22], [100 + a * 78, 100 + b * 22]]; p.stroke(pts, 32, INK); p.stroke(pts, 16, "#e3262a"); }
};
/** the wooden spoon, 140x460 (held at the bottom, the bowl on top) */
export const fxSpoon = (p: Pen) => {
  p.poly(rrect(56, 150, 84, 450, 14), "#e0aa62", 10); p.ell(70, 90, 56, 80, "#e0aa62", 11); p.ell(70, 84, 34, 54, "#c88a42", 0); p.arc(70, 90, 44, 66, 200, 250, 8, "#f6d49a");
};
/** short motion lines around a thing that will not go down, 300x200 */
export const fxBoing = (p: Pen) => { for (const [x, a] of [[40, -0.5], [150, 0], [260, 0.5]] as [number, number][]) { p.stroke([[x, 150], [x + 60 * Math.sin(a), 150 - 90 * Math.cos(a)]], 20, INK); p.stroke([[x, 150], [x + 60 * Math.sin(a), 150 - 90 * Math.cos(a)]], 9, "#ffffff"); } };
/** Zzz, 260x260 */
export const fxZzz = (p: Pen, t = 0) => { [[60, 200, 60], [130, 130, 84], [200, 62 - 10 * Math.sin(t * 6.28), 104]].forEach(([x, y, s]) => txt(p, "Z", x, y, s, "#ffffff", 14)); };
/** the backdrop of the slow replay: deep blue with soft rays from the centre, 360x640 */
export const fxBack = (p: Pen) => {
  const g = p.g; g.fillStyle = "#18225e"; g.fillRect(0, 0, 360, 640);
  for (let k = 0; k < 18; k++) { const a = (k * Math.PI) / 9, b = a + Math.PI / 18; g.beginPath(); g.moveTo(180, 320); g.lineTo(180 + 800 * Math.cos(a), 320 + 800 * Math.sin(a)); g.lineTo(180 + 800 * Math.cos(b), 320 + 800 * Math.sin(b)); g.closePath(); g.fillStyle = "#24339a"; g.fill(); }
  const r = g.createRadialGradient(180, 320, 20, 180, 320, 300); r.addColorStop(0, "rgba(70,110,255,0.55)"); r.addColorStop(1, "rgba(70,110,255,0)"); g.fillStyle = r; g.fillRect(0, 0, 360, 640);
};
