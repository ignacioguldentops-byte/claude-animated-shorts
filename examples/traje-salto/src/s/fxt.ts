// Gag drawings of "el traje de su padre": needle and thread, the tape measure, the pinch of spare cloth, the red cross,
// the washing machine (hot wash, the suit shrinks), a hanger with the father's suit.
import { Pen, P2, INK, rrect, mix } from "./toon";
const W = "#ffffff";
const txt = (p: Pen, s: string, x: number, y: number, px: number, col = INK, stroke = 0) => {
  const g = p.g; g.save(); g.font = `900 ${px}px Arial, sans-serif`; g.textAlign = "center"; g.textBaseline = "middle";
  if (stroke) { g.lineJoin = "round"; g.lineWidth = stroke; g.strokeStyle = INK; g.strokeText(s, x, y); } g.fillStyle = col; g.fillText(s, x, y); g.restore();
};
/** a big needle pulling a red thread through a yellow patch, 460x340; t = 0..1 (the needle dips in and out) */
export const fxNeedle = (p: Pen, t: number) => {
  p.poly(rrect(40, 170, 330, 320, 26), "#ffcf1a", 9);                                         // the patch of cloth
  for (let k = 0; k < 5; k++) p.stroke([[70 + k * 52, 300], [96 + k * 52, 300]], 8, "#8a3cf0");   // stitches already done
  const a = Math.sin(t * Math.PI * 2), nx = 250 + 50 * a, ny = 150 - 60 * Math.abs(a);
  const g = p.g; g.save(); g.translate(nx, ny); g.rotate(-0.75);
  p.poly([[-10, -150], [10, -150], [6, 60], [0, 110], [-6, 60]], "#dfe6ee", 7); p.ell(0, -118, 6, 20, "#9aa6b4", 0); p.stroke([[-2, -90], [-2, 40]], 4, W);
  g.restore();
  // the thread: from the eye of the needle down into the cloth, a loose loop
  const ex = nx - 118 * Math.sin(0.75), ey = ny - 118 * Math.cos(0.75);   // the eye of the needle
  const th: P2[] = [[ex, ey], [ex - 60, ey - 40], [ex - 130, ey + 20], [180, 250], [210, 300]];
  p.stroke(th, 12, INK); p.stroke(th, 6, "#e3262a");
};
/** a yellow tape measure: the case at the left, the tape pulled out by len (0..1), 900x220 */
export const fxTape = (p: Pen, len: number) => {
  const x1 = 200 + 660 * len;
  if (len > 0.02) {
    p.poly(rrect(170, 92, x1, 150, 6), "#ffd21a", 7);
    for (let x = 190; x < x1 - 8; x += 22) p.stroke([[x, 94], [x, (Math.round((x - 190) / 22) % 5 === 0) ? 126 : 112]], 4, INK);
    p.poly(rrect(x1 - 6, 80, x1 + 14, 162, 4), "#9aa6b4", 6);                                     // the hook at the end
  }
  p.ell(130, 120, 110, 104, "#e3262a", 10); p.ell(130, 120, 62, 58, "#ffcf1a", 8); p.ell(130, 120, 20, 20, "#9aa6b4", 6);
  p.stroke([[60, 60], [90, 40]], 9, "rgba(255,255,255,0.7)");
};
/** fingers pinching a fold of spare cloth on the suit, with a red double arrow (a finger of cloth too many), 460x420 */
export const fxPinch = (p: Pen, col: string, k: number) => {
  p.poly(rrect(10, 10, 450, 410, 40), "#fff6d8", 10);                                          // a round-cornered panel (a close-up)
  const h = 40 + 110 * k, base = 330, SK = "#f3cfa8";
  p.poly([[30, 400], [30, base], [175, base], [200, base - h], [260, base - h], [285, base], [430, base], [430, 400]], col, 9);
  p.stroke([[214, base - h + 22], [228, base - 4]], 5, mix(col, INK, 0.45)); p.stroke([[246, base - h + 22], [232, base - 4]], 5, mix(col, INK, 0.45));
  // thumb (left) and forefinger (right) gripping the top of the fold, the hand above
  const y = base - h;
  p.poly(rrect(150, y - 150, 300, y - 50, 46), SK, 9);
  p.poly(rrect(166, y - 80, 206, y + 26, 20), SK, 8); p.poly(rrect(254, y - 80, 294, y + 26, 20), SK, 8);
  p.stroke([[180, y + 8], [194, y + 8]], 4, mix(SK, INK, 0.4)); p.stroke([[266, y + 8], [280, y + 8]], 4, mix(SK, INK, 0.4));
  if (k > 0.3) { const y0 = base - h, y1 = base; p.stroke([[365, y0], [365, y1]], 18, INK); p.stroke([[365, y0], [365, y1]], 9, "#e3262a");
    for (const [yy, s] of [[y0, 1], [y1, -1]] as [number, number][]) p.poly([[365, yy - 8 * s], [340, yy + 34 * s], [390, yy + 34 * s]], "#e3262a", 6); }
};
/** a red disc with a white cross (out!), 260x260 */
export const fxOut = (p: Pen) => { p.ell(130, 130, 118, 118, "#e3262a", 12); for (const s of [-1, 1]) { p.stroke([[80, 130 - 50 * s], [180, 130 + 50 * s]], 40, INK); p.stroke([[80, 130 - 50 * s], [180, 130 + 50 * s]], 24, W); } };
/** the washing machine: white front, a drum with the yellow suit spinning in hot soapy water, a red-hot dial, steam; 420x480
 *  t: spin phase; shrink 0..1: the suit in the drum gets tiny */
export const fxWasher = (p: Pen, t: number, shrink: number) => {
  // steam puffs above
  for (let k = 0; k < 3; k++) { const y = 70 - ((t * 60 + k * 25) % 60), x = 120 + k * 90; p.ell(x, y + 6, 34, 22, "rgba(255,255,255,0.9)", 5); p.ell(x + 20, y - 8, 22, 16, "rgba(255,255,255,0.9)", 4); }
  p.poly(rrect(30, 90, 390, 470, 30), "#f6f4ee", 10);
  p.poly(rrect(30, 90, 390, 170, 30), "#dfe6ee", 8);
  p.ell(110, 130, 26, 26, "#e3262a", 6); p.stroke([[110, 130], [128, 114]], 7, W);                    // the dial on hot
  p.poly(rrect(170, 116, 260, 146, 8), "#3fe0ff", 5); p.dot(300, 131, 9, "#1fb456"); p.dot(335, 131, 9, "#ffcf1a");
  // the door: a steel ring, glass with hot water, the suit going round
  p.ell(210, 315, 135, 135, "#b9c0c8", 10); p.ell(210, 315, 108, 108, "#7ad7ff", 8);
  const g = p.g; g.save(); g.beginPath(); g.ellipse(210, 315, 104, 104, 0, 0, Math.PI * 2); g.clip();
  p.poly([[100, 300], [320, 300], [320, 430], [100, 430]], "#4ab8f0", 0);
  for (let k = 0; k < 7; k++) { const a = t * 6.2832 + k * 0.9; p.ell(210 + 70 * Math.cos(a), 330 + 50 * Math.sin(a), 12, 12, "rgba(255,255,255,0.85)", 3); }
  const s = 1 - 0.62 * shrink; g.save(); g.translate(210, 320); g.rotate(t * 6.2832); g.scale(s, s);
  p.poly(rrect(-34, -50, 34, 30, 22), "#ffcf1a", 6); p.poly([[-34, -10], [-90, 30], [-74, 46], [-30, 14]], "#ffcf1a", 6); p.poly([[34, -10], [90, 30], [74, 46], [30, 14]], "#ffcf1a", 6);
  p.poly([[-30, 20], [-40, 100], [-14, 100], [0, 34]], "#ffcf1a", 6); p.poly([[30, 20], [40, 100], [14, 100], [0, 34]], "#ffcf1a", 6); p.poly([[0, -50], [34, -50], [34, 30], [0, 30]], "#8a3cf0", 0);
  g.restore(); g.restore();
  p.stroke([[130, 250], [170, 222]], 10, "rgba(255,255,255,0.75)");
  // the thermometer at the side, red to the top
  p.poly(rrect(352, 200, 378, 420, 12), W, 6); p.poly(rrect(358, 220 - 0 * shrink, 372, 410, 7), "#e3262a", 0); p.ell(365, 420, 22, 22, "#e3262a", 6);
};
/** the father's suit on a hanger, 360x620 */
export const fxHanger = (p: Pen, top: string, pat: string) => {
  p.stroke([[180, 20], [180, 60], [200, 70]], 8, "#9aa6b4"); p.stroke([[40, 120], [180, 60], [320, 120], [40, 120]], 10, "#9aa6b4");
  p.poly([[60, 120], [300, 120], [330, 330], [250, 330], [240, 600], [190, 600], [180, 360], [170, 600], [120, 600], [110, 330], [30, 330]], top, 9);
  p.poly([[60, 120], [180, 120], [180, 360], [170, 600], [120, 600], [110, 330], [30, 330]], pat, 0);
  p.poly([[60, 120], [300, 120], [330, 330], [250, 330], [240, 600], [190, 600], [180, 360], [170, 600], [120, 600], [110, 330], [30, 330]], null, 9);
  txt(p, "5", 180, 220, 90, W, 8);
};
