// Gag drawings of "El fenómeno Mariko Aoki": the belly rumble, the toilet, the magazine, the plaque, the retro TV with the
// scientist, the ink bottle, smell wafts, speech bubbles, tally marks, the heap of letters, a flying book, knock lines.
import { Pen, INK, rrect, P2, ellPts, figure, Char } from "./toon";
const txt = (p: Pen, s: string, x: number, y: number, px: number, col = INK, stroke = 0, rot = 0) => {
  const g = p.g; g.save(); g.translate(x, y); g.rotate(rot); g.font = `900 ${px}px Arial, sans-serif`; g.textAlign = "center"; g.textBaseline = "middle";
  if (stroke) { g.lineJoin = "round"; g.lineWidth = stroke; g.strokeStyle = INK; g.strokeText(s, 0, 0); } g.fillStyle = col; g.fillText(s, 0, 0); g.restore();
};
const hs = (k: number) => { const v = Math.sin(k * 77.3 + 5.1) * 43758.5453; return v - Math.floor(v); };
/** the belly rumble: a jagged burst with shaking squiggles, 400x400; t 0..1 shakes it */
export const fxRumble = (p: Pen, t: number) => {
  const pts: P2[] = [], N = 18, w = Math.sin(t * 6.283);
  for (let i = 0; i < N; i++) { const a = (i / N) * 6.283 + 0.1 * w, r = i % 2 ? 100 + 14 * w : 178 - 10 * w; pts.push([200 + r * Math.cos(a), 200 + r * Math.sin(a)]); }
  p.poly(pts, "#ffd21a", 12);
  const in2: P2[] = []; for (let i = 0; i < N; i++) { const a = (i / N) * 6.283 - 0.1 * w, r = i % 2 ? 60 : 112; in2.push([200 + r * Math.cos(a), 200 + r * Math.sin(a)]); }
  p.poly(in2, "#ff7a10", 8);
  for (let k = 0; k < 3; k++) { const sq: P2[] = []; for (let i = 0; i <= 10; i++) sq.push([130 + i * 14, 168 + k * 32 + 9 * Math.sin(i * 1.9 + k + t * 12.6)]); p.stroke(sq, 9, INK); }
};
/** a toilet, side view, 300x340; lid up; gold = the trophy version */
export const fxToilet = (p: Pen, gold = false) => {
  const c = gold ? "#ffd21a" : "#ffffff", sh = gold ? "#e8a81a" : "#d8e4f2";
  p.poly(rrect(196, 30, 270, 190, 14), c, 11); p.poly(rrect(206, 12, 260, 34, 8), sh, 8);
  p.poly([[40, 170], [230, 170], [222, 236], [178, 262], [178, 316], [84, 316], [92, 262], [56, 236]], c, 11);
  p.poly(rrect(26, 150, 240, 180, 14), sh, 10); p.poly(rrect(180, 34, 200, 156, 8), c, 9);
  p.stroke([[100, 290], [164, 290]], 7, sh);
  if (gold) for (const [x, y] of [[60, 80], [130, 40], [110, 120]] as P2[]) { p.stroke([[x - 16, y], [x + 16, y]], 7, "#ffffff"); p.stroke([[x, y - 16], [x, y + 16]], 7, "#ffffff"); }
};
/** a closed book, 220x280 */
export const fxBookC = (p: Pen, col = "#e3262a") => {
  p.poly(rrect(34, 26, 204, 262, 8), "#fffaf0", 10); p.poly(rrect(16, 14, 186, 250, 8), col, 11);
  p.stroke([[42, 14], [42, 250]], 7); p.poly(rrect(70, 60, 160, 120, 8), "#ffd21a", 7);
  p.stroke([[78, 160], [152, 160]], 8, "#ffffff"); p.stroke([[78, 186], [132, 186]], 8, "#ffffff");
};
/** the magazine: k 0 cover (a book and a toilet in a red circle), k 1 open with flipping pages and the page count n; 520x400; t flips */
export const fxMag = (p: Pen, k: number, n = 0, t = 0) => {
  if (k === 0) {
    p.poly(rrect(110, 16, 410, 390, 10), "#fffaf0", 9); p.poly(rrect(96, 8, 396, 382, 10), "#ffd21a", 11);
    p.poly(rrect(96, 8, 396, 90, 10), "#e3262a", 9); for (let i = 0; i < 3; i++) p.stroke([[130 + i * 84, 50], [186 + i * 84, 50]], 16, "#ffffff");
    p.poly(rrect(124, 116, 368, 352, 18), "#ff8fb0", 9); p.g.save(); p.g.translate(232, 150); p.g.scale(0.5, 0.5); fxToilet(p); p.g.restore();
    p.g.save(); p.g.translate(136, 196); p.g.scale(0.44, 0.44); fxBookC(p, "#1f63e6"); p.g.restore(); return;
  }
  p.poly([[14, 70], [260, 40], [260, 380], [14, 362]], "#e3262a", 11); p.poly([[506, 70], [260, 40], [260, 380], [506, 362]], "#e3262a", 11);
  p.poly([[30, 74], [258, 52], [258, 364], [30, 348]], "#fffaf0", 7); p.poly([[490, 74], [262, 52], [262, 364], [490, 348]], "#fffaf0", 7);
  for (let i = 0; i < 6; i++) { p.stroke([[54, 110 + i * 38], [234 - (i % 3) * 26, 108 + i * 38]], 8, "#9aa0b8"); p.stroke([[286, 108 + i * 38], [466 - ((i + 1) % 3) * 26, 110 + i * 38]], 8, "#9aa0b8"); }
  // the page in the air
  const a = t * Math.PI, c = Math.cos(a), x1 = 260 + 228 * c, y1 = 52 - 60 * Math.sin(a);
  p.poly([[260, 52], [x1, y1 + 22 * (1 - Math.abs(c))], [x1, y1 + 300], [260, 364]], "#fff3c8", 7);
  if (n > 0) { p.ell(400, 40, 92, 92, "#1f63e6", 11); txt(p, String(n), 400, 46, 110, "#ffffff", 0); }
};
/** the plaque: a gold frame, a toilet between two books and the name; 900x520 */
export const fxPlaque = (p: Pen) => {
  p.poly(rrect(14, 14, 886, 506, 34), "#ffb81a", 14); p.poly(rrect(48, 48, 852, 472, 20), "#fffaf0", 9);
  p.poly(rrect(48, 48, 852, 150, 20), "#e3262a", 9); txt(p, "FENÓMENO", 450, 102, 76, "#ffffff", 0);
  txt(p, "MARIKO AOKI", 450, 392, 92, "#1f3ac0", 0);
  p.g.save(); p.g.translate(380, 168); p.g.scale(0.5, 0.5); fxToilet(p); p.g.restore();
  p.g.save(); p.g.translate(210, 180); p.g.scale(0.52, 0.52); fxBookC(p, "#17a84b"); p.g.restore();
  p.g.save(); p.g.translate(580, 180); p.g.scale(0.52, 0.52); fxBookC(p, "#7a2fd0"); p.g.restore();
  for (const x of [80, 820]) for (const y of [80, 440]) p.dot(x, y, 9, "#c88a10");
};
/** an ink bottle, 240x280 */
export const fxInk = (p: Pen) => {
  p.poly(rrect(70, 20, 170, 70, 10), "#3a3550", 10); p.poly(rrect(84, 62, 156, 100, 6), "#c9d6e8", 8);
  p.poly([[40, 130], [84, 96], [156, 96], [200, 130], [200, 256], [40, 256]], "#bfeaff", 11);
  p.poly([[50, 170], [190, 170], [190, 248], [50, 248]], "#24208a", 0); p.poly(rrect(72, 180, 168, 232, 8), "#fffaf0", 6);
  p.ell(120, 206, 16, 20, "#24208a", 0); p.poly([[120, 178], [134, 206], [106, 206]], "#24208a", 0);
};
/** smell wafts rising, 300x300; t 0..1 moves them */
export const fxWaft = (p: Pen, t: number, col = "#b06aff") => {
  for (let k = 0; k < 3; k++) { const pts: P2[] = []; const x0 = 70 + k * 80;
    for (let i = 0; i <= 12; i++) { const u = i / 12; pts.push([x0 + 24 * Math.sin(u * 7 + t * 6.283 + k * 2), 286 - u * 250]); }
    p.stroke(pts, 22, INK); p.stroke(pts, 11, col); }
};
/** the retro TV, 800x720: a wooden box, antennas, knobs; inside, the scientist smells an ink bottle (state 0) or shrugs under a red cross (state 1) */
export const fxTV = (p: Pen, ch: Char, state: number, t: number) => {
  const g = p.g;
  p.stroke([[330, 96], [230, 10]], 11); p.stroke([[470, 96], [570, 10]], 11); p.dot(230, 10, 14, "#e3262a"); p.dot(570, 10, 14, "#e3262a");
  p.poly(rrect(20, 90, 780, 660, 46), "#c0442a", 14); p.poly(rrect(60, 660, 150, 708, 10), "#4a2614", 9); p.poly(rrect(650, 660, 740, 708, 10), "#4a2614", 9);
  const scr = rrect(60, 130, 610, 620, 60); p.poly(scr, "#8fe6ff", 12);
  p.clip(scr, () => {
    g.fillStyle = "#ffe98a"; g.fillRect(60, 470, 550, 150); g.fillStyle = "#3fc8f0"; for (let i = 0; i < 5; i++) g.fillRect(60 + i * 124, 130, 62, 340);
    g.save(); g.translate(-10, 40); g.scale(0.86, 0.86);
    figure(p, ch, state ? { expr: "neutral", facing: 0, armL: [-58, 10], armR: [58, 10], seed: 9, blink: 0 } : { expr: "whistle", facing: 1, armL: "hang", armR: [40, -6], seed: 9, blink: t > 0.8 ? 1 : 0 });
    g.restore();
    if (!state) { g.save(); g.translate(440, 330); g.scale(0.56, 0.56); fxInk(p); g.restore(); g.save(); g.translate(424, 196); g.scale(0.46, 0.46); fxWaft(p, t); g.restore(); }
    else { g.save(); g.lineCap = "round"; g.lineWidth = 46; g.strokeStyle = INK; g.beginPath(); g.moveTo(400, 170); g.lineTo(560, 330); g.moveTo(560, 170); g.lineTo(400, 330); g.stroke();
      g.lineWidth = 28; g.strokeStyle = "#e3262a"; g.beginPath(); g.moveTo(400, 170); g.lineTo(560, 330); g.moveTo(560, 170); g.lineTo(400, 330); g.stroke(); g.restore(); }
    g.fillStyle = "#ffffff55"; g.beginPath(); g.moveTo(80, 130); g.lineTo(230, 130); g.lineTo(110, 340); g.lineTo(60, 340); g.closePath(); g.fill();
  });
  p.poly(scr, null, 12);
  p.ell(696, 220, 44, 44, "#ffd21a", 10); p.stroke([[696, 220], [716, 196]], 9); p.ell(696, 350, 44, 44, "#ffd21a", 10); p.stroke([[696, 350], [676, 326]], 9);
  for (let i = 0; i < 5; i++) p.stroke([[652, 450 + i * 34], [740, 450 + i * 34]], 9, "#4a2614");
};
/** a speech bubble with a raised hand and a toilet ("me too"), 420x360; tail to the bottom left or right */
export const fxMeToo = (p: Pen, right = false, col = "#ffffff") => {
  const b = ellPts(210, 160, 190, 140); p.poly(b, col, 12);
  const tx = right ? 300 : 120; p.poly([[tx - 34, 276], [tx + 34, 276], [tx + (right ? 50 : -50), 348]], col, 12); p.poly([[tx - 26, 262], [tx + 26, 262], [tx + (right ? 28 : -28), 300]], col, 0);
  // the hand
  p.poly(rrect(84, 150, 176, 250, 26), "#f8d2b0", 9); for (let i = 0; i < 4; i++) p.poly(rrect(84 + i * 24, 66 + (i % 3 === 0 ? 16 : 0), 104 + i * 24, 170, 10), "#f8d2b0", 8);
  p.poly(rrect(84, 160, 176, 240, 20), "#f8d2b0", 0);
  p.g.save(); p.g.translate(214, 86); p.g.scale(0.5, 0.5); fxToilet(p); p.g.restore();
};
/** tally marks, n = 1..5, 380x220 */
export const fxTally = (p: Pen, n: number) => {
  p.poly(rrect(10, 10, 370, 210, 26), "#fffaf0", 12);
  for (let i = 0; i < Math.min(n, 4); i++) p.stroke([[70 + i * 66, 46 + (i % 2) * 6], [64 + i * 66, 174]], 20, "#e3262a");
  if (n >= 5) p.stroke([[34, 150], [330, 66]], 20, "#e3262a");
};
/** a heap of letters, 900x700 (base at the bottom): envelopes piled in a mound; n 0..1 = how full */
export const fxHeap = (p: Pen) => {
  const g = p.g;
  for (let k = 0; k < 64; k++) {
    const row = Math.floor(k / 8), u = hs(k), v = hs(k + 40), half = 420 - row * 44;
    const x = 450 + (2 * u - 1) * half, y = 660 - row * 78 - 30 * v, a = (hs(k + 80) - 0.5) * 1.2;
    g.save(); g.translate(x, y); g.rotate(a); g.translate(-75, -50);
    const c = ["#fffaf0", "#ffe6a8", "#d8f0ff", "#ffd8e4"][k % 4];
    p.poly(rrect(0, 0, 150, 100, 6), c, 8); p.stroke([[0, 0], [75, 56], [150, 0]], 6); p.poly(rrect(112, 10, 138, 40, 3), ["#e3262a", "#1f63e6", "#17a84b"][k % 3], 4);
    g.restore();
  }
};
/** one envelope, 160x110 */
export const fxEnv = (p: Pen, k = 0) => {
  const c = ["#fffaf0", "#ffe6a8", "#d8f0ff", "#ffd8e4"][k % 4];
  p.poly(rrect(6, 6, 154, 104, 6), c, 8); p.stroke([[6, 6], [80, 62], [154, 6]], 6); p.poly(rrect(116, 16, 142, 46, 3), ["#e3262a", "#1f63e6", "#17a84b"][k % 3], 4);
};
/** knock lines, 200x200 */
export const fxKnock = (p: Pen) => { for (const a of [-0.8, 0, 0.8]) p.stroke([[60 + 30 * Math.cos(a), 100 + 30 * Math.sin(a)], [60 + 110 * Math.cos(a), 100 + 110 * Math.sin(a)]], 16, "#ffd21a"); };
/** a thought bubble: a book, an arrow, a toilet, 620x460 */
export const fxWhy = (p: Pen) => {
  const pts: P2[] = [], N = 11;
  for (let i = 0; i <= 96; i++) { const a = (i / 96) * Math.PI * 2, k = 1 + 0.07 * Math.abs(Math.sin((a * N) / 2)); pts.push([310 + 270 * k * Math.cos(a), 200 + 175 * k * Math.sin(a)]); }
  p.poly(pts, "#fffaf0", 12); p.ell(80, 400, 26, 20, "#fffaf0", 8); p.ell(40, 444, 14, 11, "#fffaf0", 6);
  p.g.save(); p.g.translate(96, 110); p.g.scale(0.6, 0.6); fxBookC(p, "#1f63e6"); p.g.restore();
  p.poly([[250, 180], [330, 180], [330, 150], [390, 200], [330, 250], [330, 220], [250, 220]], "#ffd21a", 9);
  p.g.save(); p.g.translate(400, 110); p.g.scale(0.56, 0.56); fxToilet(p); p.g.restore();
};
/** an arrow pointing down, 200x300 */
export const fxDown = (p: Pen, col = "#ffd21a") => { p.poly([[65, 10], [135, 10], [135, 180], [190, 180], [100, 290], [10, 180], [65, 180]], col, 12); };
/** a round badge with a number, 300x300 */
export const fxBadge = (p: Pen, s: string, col = "#ee4c96") => {
  const pts: P2[] = []; for (let i = 0; i < 28; i++) { const a = (i / 28) * 6.283, r = i % 2 ? 122 : 142; pts.push([150 + r * Math.cos(a), 150 + r * Math.sin(a)]); }
  p.poly(pts, col, 12); txt(p, s, 150, 158, 150, "#ffffff", 0);
};
/** laughing tears and "ha" strokes, 300x200 */
export const fxHa = (p: Pen) => { for (const [x, y, r] of [[50, 120, 0.5], [150, 60, -0.2], [250, 120, -0.6]] as [number, number, number][]) { p.g.save(); p.g.translate(x, y); p.g.rotate(r); p.poly([[0, -46], [18, 4], [0, 26], [-18, 4]], "#3fd0ff", 8); p.g.restore(); } };
/** a big bold number with a coloured fill and ink outline, w x 300 */
export const fxBig = (p: Pen, s: string, w: number, col = "#ffd23a") => {
  txt(p, s, w / 2, 160, 210, "#00000044", 0); txt(p, s, w / 2 - 6, 150, 210, col, 26); txt(p, s, w / 2 - 6, 150, 210, col, 0);
};
/** a calendar page, 340x400 */
export const fxCal = (p: Pen, month: string, year: string) => {
  p.poly(rrect(20, 40, 320, 380, 24), "#fffdf6", 10); p.poly(rrect(20, 40, 320, 140, 24), "#e3262a", 10); p.poly([[20, 110], [320, 110], [320, 140], [20, 140]], "#e3262a", 0);
  for (const x of [90, 250]) p.ell(x, 40, 16, 16, "#c9c6cc", 7);
  txt(p, month, 170, 92, 48, "#ffffff", 0); txt(p, year, 170, 262, 120, "#1f63e6", 12);
};
