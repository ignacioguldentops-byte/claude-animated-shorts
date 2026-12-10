// Gag drawings of "El folio": the "x10" burst, the million banner, a crossed number, the "x2" tag, the contract.
import { Pen, INK, rrect, P2 } from "./toon";
const txt = (p: Pen, s: string, x: number, y: number, px: number, col = INK, stroke = 0, rot = 0) => {
  const g = p.g; g.save(); g.translate(x, y); g.rotate(rot); g.font = `900 ${px}px Arial, sans-serif`; g.textAlign = "center"; g.textBaseline = "middle";
  if (stroke) { g.lineJoin = "round"; g.lineWidth = stroke; g.strokeStyle = INK; g.strokeText(s, 0, 0); } g.fillStyle = col; g.fillText(s, 0, 0); g.restore();
};
/** a starburst with a short text, 400x400 */
export const fxBurstT = (p: Pen, s: string, col = "#ffd21a", fg = "#e3262a") => {
  const pts: P2[] = []; for (let i = 0; i < 28; i++) { const a = (i * Math.PI) / 14, r = i % 2 ? 136 : 186; pts.push([200 + r * Math.cos(a), 200 + r * Math.sin(a)]); }
  p.poly(pts, col, 13); txt(p, s, 200, 208, s.length > 3 ? 104 : 136, fg, 14);
};
/** the million: a gold banner "1.000.000 €", 760x220 */
export const fxMillion = (p: Pen) => {
  p.poly(rrect(14, 24, 746, 196, 40), "#ffc21a", 13); p.poly(rrect(34, 44, 726, 176, 26), "#fff3b0", 7); txt(p, "1.000.000 €", 380, 114, 104, "#17853a", 0);
};
/** a number with a prohibition sign over it, 300x300 */
export const fxNoN = (p: Pen, s: string) => {
  p.ell(150, 150, 132, 132, "#fffdf6", 13); txt(p, s, 150, 164, 210, "#1f63e6", 10);
  p.arc(150, 150, 118, 118, 0, 360, 26, "#e3262a"); p.stroke([[68, 232], [232, 68]], 40, INK); p.stroke([[68, 232], [232, 68]], 24, "#e3262a");
};
/** "x2" in a yellow disc with an arrow up, 240x240 */
export const fxX2 = (p: Pen) => { p.ell(120, 120, 104, 104, "#ffd21a", 12); txt(p, "×2", 120, 128, 124, "#e3262a", 10); };
/** the contract, 420x560: a sheet with a heading, lines, the words "ESTE FOLIO" (k > 0: circled in red), a signature, a seal */
export const fxContract = (p: Pen, k = 0) => {
  p.poly(rrect(20, 20, 400, 540, 14), "#fffdf4", 12); txt(p, "TRATO", 210, 84, 72, "#1f3ac0");
  for (const y of [150, 186, 222]) p.stroke([[60, y], [360, y]], 9, "#c9c6cc");
  txt(p, "ESTE FOLIO", 210, 292, 58, "#e3262a"); p.stroke([[52, 330], [368, 330]], 8, "#e3262a");
  for (const y of [376, 412]) p.stroke([[60, y], [300, y]], 9, "#c9c6cc");
  const sg: P2[] = []; for (let i = 0; i <= 24; i++) sg.push([70 + i * 6.5, 478 + 16 * Math.sin(i * 1.1) * (1 - i / 30)]); p.stroke(sg, 6, "#1f3ac0");
  p.ell(322, 468, 44, 44, "#ffc21a", 9); p.ell(322, 468, 26, 26, null, 5);
  if (k > 0) { const n = Math.round(40 * Math.min(1, k)), c: P2[] = []; for (let i = 0; i <= n; i++) { const a = -2.2 + (i / 40) * 6.6; c.push([210 + 186 * Math.cos(a), 298 + 62 * Math.sin(a)]); } if (c.length > 1) p.stroke(c, 13, "#e3262a"); }
};
/** a round medal with a number, 300x380 */
export const fxMedalN = (p: Pen, s: string) => {
  p.poly([[96, 10], [150, 150], [118, 190], [46, 40]], "#e3262a", 10); p.poly([[204, 10], [150, 150], [182, 190], [254, 40]], "#1f63e6", 10);
  p.ell(150, 244, 118, 118, "#ffc21a", 13); p.ell(150, 244, 88, 88, "#fff3b0", 7); txt(p, s, 150, 252, 120, "#e3262a", 0);
};
/** rising speed lines, 300x500 */
export const fxRise = (p: Pen) => { for (const [x, a, b] of [[40, 60, 380], [110, 10, 300], [190, 90, 470], [260, 30, 340]] as [number, number, number][]) p.stroke([[x, a], [x, b]], 12, "#ffffff"); };
