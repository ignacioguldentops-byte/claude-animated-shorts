// Gag cards of the "dos oros" reel: medals, crossbar, pole, the rulebook, bubbles, the cast, signs. No logos, no real text.
import { Pen, ellPts, rrect } from "./toon";
type P2 = [number, number];
const INK = "#241726";
const txt = (p: Pen, s: string, x: number, y: number, px: number, col = INK, stroke = 0) => {
  const g = p.g; g.save(); g.font = `900 ${px}px Arial Black, Arial, sans-serif`; g.textAlign = "center"; g.textBaseline = "middle";
  if (stroke) { g.lineJoin = "round"; g.lineWidth = stroke; g.strokeStyle = INK; g.strokeText(s, x, y); }
  g.fillStyle = col; g.fillText(s, x, y); g.restore();
};
const star = (cx: number, cy: number, r: number, k = 0.45): P2[] => { const pts: P2[] = []; for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + (i * Math.PI) / 5, rr = i % 2 ? r * k : r; pts.push([cx + rr * Math.cos(a), cy + rr * Math.sin(a)]); } return pts; };
const goldDisc = (p: Pen, cx: number, cy: number, r: number, shine = 0) => {
  const g = p.g; const gr = g.createRadialGradient(cx - r * 0.35, cy - r * 0.4, r * 0.1, cx, cy, r);
  gr.addColorStop(0, "#fff3a8"); gr.addColorStop(0.45, "#ffd21a"); gr.addColorStop(1, "#d99a10");
  p.poly(ellPts(cx, cy, r, r), null, 0); g.fillStyle = gr; g.fill(); p.ell(cx, cy, r, r, null, r * 0.1);
  p.ell(cx, cy, r * 0.72, r * 0.72, null, r * 0.045); p.poly(star(cx, cy, r * 0.48), "#fff0a0", r * 0.05);
  p.arc(cx, cy, r * 0.84, r * 0.84, 200, 250, r * 0.08, "#fffbe0");
  if (shine) { g.save(); g.globalAlpha = shine; p.poly(star(cx + r * 0.55, cy - r * 0.6, r * 0.32, 0.25), "#ffffff", 0); g.restore(); }
};
/** gold medal on a ribbon, 300 x 420 */
export const fxMedal = (p: Pen, shine = 0, rib = "#e2332b") => {
  p.poly([[70, 10], [130, 10], [168, 250], [118, 260]], rib, 9); p.poly([[230, 10], [170, 10], [132, 250], [182, 260]], "#1f6fe8", 9);
  p.poly([[95, 10], [110, 10], [150, 250], [138, 252]], "#ffffff", 0); p.poly([[205, 10], [190, 10], [150, 250], [162, 252]], "#ffffff", 0);
  goldDisc(p, 150, 310, 100, shine);
};
/** the crossbar: a long fibreglass bar in white and red segments, cw 1400 x ch 40 */
export const fxBar = (p: Pen) => {
  p.poly(rrect(6, 8, 1394, 32, 10), "#fbfaf4", 6);
  for (let i = 0; i < 7; i++) if (i % 2 === 0) p.poly([[60 + i * 183, 10], [150 + i * 183, 10], [150 + i * 183, 30], [60 + i * 183, 30]], "#e2332b", 0);
  p.stroke([[20, 15], [1380, 15]], 3, "#ffffff"); p.poly(rrect(6, 8, 1394, 32, 10), null, 6);
};
/** the pole: from the tip (left) to the grip (right), bent by `bend` (0..1, sagitta up to 18 % of the length); cw 1200 x ch 240 */
export const fxPole = (p: Pen, bend: number, col: string) => {
  const pts: P2[] = []; for (let i = 0; i <= 40; i++) { const t = i / 40; pts.push([20 + 1160 * t, 120 - bend * 210 * 4 * t * (1 - t) * 0.5]); }
  p.stroke(pts, 26, INK); p.stroke(pts, 16, col); p.stroke(pts.slice(0, 40).map(([x, y]) => [x, y - 3] as P2), 4, "#ffffff");
  p.stroke(pts.slice(33), 18, "#2a2d36"); p.dot(20, 120, 12, "#2a2d36");
};
/** the big rulebook: k 0 closed, 1 open (scribbles), 2 open: the jump-off crossed out, 3 open: crossed jump-off = two golds; 560 x 400 */
export const fxBook = (p: Pen, k: number) => {
  if (k === 0) {
    p.poly([[60, 40], [500, 30], [510, 360], [70, 372]], "#fbf5e6", 9); p.poly([[40, 26], [486, 16], [496, 350], [50, 362]], "#d7263d", 11);
    p.poly([[40, 26], [86, 25], [96, 360], [50, 362]], "#9a1428", 8);
    p.poly(rrect(170, 110, 420, 260, 18), "#ffd21a", 7); p.poly(star(295, 185, 58), "#fff6c0", 6); return;
  }
  p.poly([[20, 60], [280, 30], [280, 380], [20, 360]], "#d7263d", 10); p.poly([[540, 60], [280, 30], [280, 380], [540, 360]], "#d7263d", 10);
  p.poly([[36, 66], [278, 44], [278, 364], [36, 346]], "#fffaf0", 7); p.poly([[524, 66], [282, 44], [282, 364], [524, 346]], "#fffaf0", 7);
  p.stroke([[280, 44], [280, 364]], 6, "#c9b89a");
  const lines = (x0: number, x1: number, n: number, y0 = 100) => { for (let i = 0; i < n; i++) p.stroke([[x0, y0 + i * 34], [x1 - (i % 3) * 30, y0 + i * 34 + 2]], 7, "#9aa0b8"); };
  if (k === 1) { lines(60, 255, 7); lines(305, 500, 7); return; }
  // left page: a tiny flop over a bar, crossed out
  p.stroke([[70, 230], [250, 230]], 9, "#e2332b"); p.stroke([[70, 230], [70, 300]], 7); p.stroke([[250, 230], [250, 300]], 7);
  p.arc(160, 230, 70, 110, 200, 340, 6, "#6a7090"); p.ell(110, 180, 20, 20, "#ffffff", 6); p.stroke([[125, 172], [205, 160]], 14); p.stroke([[205, 160], [235, 190]], 10);
  const g = p.g; g.save(); g.lineCap = "round"; g.lineWidth = 22; g.strokeStyle = "#e2332b"; g.beginPath(); g.moveTo(66, 110); g.lineTo(256, 320); g.moveTo(256, 110); g.lineTo(66, 320); g.stroke(); g.restore();
  if (k === 2) { lines(305, 500, 7); return; }
  // right page: two gold medals
  goldDisc(p, 350, 210, 58, 1); goldDisc(p, 462, 210, 58, 1);
  p.poly([[330, 100], [350, 152], [372, 100]], "#e2332b", 5); p.poly([[442, 100], [462, 152], [484, 100]], "#1f6fe8", 5);
  p.stroke([[350, 300], [462, 300]], 8, "#9aa0b8");
};
/** speech bubble: two gold medals and a question mark, 460 x 360 */
export const fxAskTwo = (p: Pen) => {
  const pts: P2[] = ellPts(230, 160, 210, 140); p.poly([[120, 260], [80, 350], [190, 285]], "#fffdf6", 9); p.poly(pts, "#fffdf6", 10);
  p.poly([[124, 262], [98, 330], [180, 282]], "#fffdf6", 0);
  goldDisc(p, 140, 160, 62, 0.8); goldDisc(p, 270, 160, 62, 0.8); txt(p, "?", 380, 160, 150, "#ff4f9a", 14);
};
/** speech bubble of the official: a tiny high jump with a dashed arc and "1" vs "1" (a jump-off), 460 x 360 */
export const fxJumpOff = (p: Pen) => {
  const pts: P2[] = ellPts(230, 160, 210, 140); p.poly([[300, 270], [360, 350], [250, 285]], "#fffdf6", 9); p.poly(pts, "#fffdf6", 10); p.poly([[296, 268], [340, 328], [262, 282]], "#fffdf6", 0);
  p.stroke([[90, 190], [370, 190]], 12, "#e2332b"); p.stroke([[90, 190], [90, 260]], 9); p.stroke([[370, 190], [370, 260]], 9);
  const a: P2[] = []; for (let i = 0; i <= 16; i++) { const t = i / 16; a.push([120 + 220 * t, 220 - 170 * 4 * t * (1 - t)]); }
  for (let i = 0; i < 16; i += 2) p.stroke([a[i], a[i + 1]], 9, "#6a7090");
  p.ell(230, 70, 22, 22, "#ffffff", 6); txt(p, "?", 230, 128, 70, "#ff7a10", 8);
};
/** the plaster cast of a foot, decorated with doodles (hearts, stars, a rocket), 220 x 320 */
export const fxCast = (p: Pen) => {
  p.poly([[60, 10], [160, 10], [166, 210], [208, 250], [206, 306], [30, 306], [26, 250], [56, 214]], "#fbfaf4", 9);
  for (let i = 0; i < 6; i++) p.stroke([[60, 40 + i * 30], [164, 34 + i * 30]], 3, "#d8d4c8");
  p.poly(star(100, 90, 22), "#ffd21a", 4); p.ell(130, 150, 14, 12, "#ff4f9a", 4); p.ell(110, 150, 14, 12, "#ff4f9a", 4);
  p.poly([[70, 230], [120, 205], [150, 230], [120, 255]], "#1f8ef0", 4); p.stroke([[60, 268], [180, 268]], 6, "#16b050");
};
/** big "=" sign, 300 x 220 */
export const fxEq = (p: Pen) => { p.poly(rrect(20, 30, 280, 90, 18), "#ffd21a", 12); p.poly(rrect(20, 130, 280, 190, 18), "#ffd21a", 12); };
/** red cross, 200 x 200 */
export const fxCross = (p: Pen) => { p.line([[30, 30], [170, 170]], "#e2332b", 34); p.line([[170, 30], [30, 170]], "#e2332b", 34); };
/** a height sign: yellow board with a number, 380 x 200 */
export const fxHeight = (p: Pen, s: string) => {
  p.poly(rrect(14, 20, 366, 180, 24), "#ffd21a", 11); p.stroke([[40, 162], [340, 162]], 8, "#e2332b");
  for (let i = 0; i < 9; i++) p.stroke([[52 + i * 37, 162], [52 + i * 37, i % 2 ? 148 : 138]], 5);
  txt(p, s, 190, 92, 104, INK);
};
/** a golden question mark, 200 x 260 */
export const fxGoldQ = (p: Pen) => {
  const g = p.g; g.save(); g.font = "900 240px Arial Black, Arial, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle";
  const gr = g.createLinearGradient(40, 20, 160, 240); gr.addColorStop(0, "#fff3a8"); gr.addColorStop(0.4, "#ffd21a"); gr.addColorStop(1, "#d48a0a");
  g.lineJoin = "round"; g.lineWidth = 16; g.strokeStyle = INK; g.strokeText("?", 100, 140); g.fillStyle = gr; g.fillText("?", 100, 140); g.restore();
  p.arc(84, 70, 34, 34, 200, 260, 10, "#ffffff");
};
/** "x4" in gold, 320 x 220 */
export const fxX4 = (p: Pen) => { txt(p, "x4", 160, 115, 170, "#ffd21a", 18); };
/** thumbs up, 220 x 240 */
export const fxThumb = (p: Pen) => {
  p.poly(rrect(30, 110, 80, 220, 10), "#1f8ef0", 8);
  p.poly([[80, 110], [110, 100], [120, 30], [140, 20], [156, 34], [150, 96], [196, 100], [204, 120], [196, 214], [80, 220]], "#f2d2b0", 8);
  for (const y of [140, 168, 196]) p.stroke([[150, y], [198, y]], 5);
};
/** thought-bubble doodle: two little jumpers hugging, two medals above them */
export const thinkHug = (p: Pen) => {
  p.g.fillStyle = "#bfe6ff"; p.g.fillRect(0, 0, 620, 420);
  for (const [x, c] of [[250, "#8e1538"], [370, "#1f8ef0"]] as [number, string][]) {
    p.poly(rrect(x - 40, 190, x + 40, 300, 30), c, 7); p.stroke([[x - 18, 300], [x - 18, 360]], 9); p.stroke([[x + 18, 300], [x + 18, 360]], 9);
    p.ell(x, 150, 44, 44, "#ffffff", 7); p.arc(x, 156, 16, 12, 20, 160, 5);
  }
  p.line([[214, 220], [310, 180], [400, 214]], "#f2d2b0", 14); p.line([[406, 220], [310, 190], [220, 214]], "#f2d2b0", 14);
  goldDisc(p, 250, 60, 34, 1); goldDisc(p, 370, 60, 34, 1);
};
