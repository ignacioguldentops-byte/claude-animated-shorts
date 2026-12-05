// Gag cards of the pie reel ("Si te comes una empanada en el banquillo...").
import { Pen } from "./toon";
type P2 = [number, number];
const INK = "#241726";
const txt = (p: Pen, s: string, x: number, y: number, px: number, col = INK, font = "Arial Black, Arial, sans-serif") => { const g = p.g; g.save(); g.fillStyle = col; g.font = `900 ${px}px ${font}`; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(s, x, y); g.restore(); };

/** a round golden pie, 300x240; bite 0 = whole, 1..3 = bites taken from the right */
export const fxPie = (p: Pen, bite = 0) => {
  const g = p.g; g.save();
  if (bite > 0) { g.beginPath(); g.rect(0, 0, 300, 240); const r = 46 + bite * 22; g.arc(262, 96, r, 0, Math.PI * 2, true); g.clip("evenodd"); }
  p.poly([[40, 150], [260, 150], [236, 212], [64, 212]], "#cfd3da", 11);                       // foil tray
  p.ell(150, 132, 122, 74, "#e8a93c", 12); p.ell(150, 118, 96, 50, "#f2c05a", 0);
  for (let k = 0; k < 9; k++) { const a = Math.PI * (1.08 + (0.84 * k) / 8); p.stroke([[150 + 108 * Math.cos(a), 132 + 64 * Math.sin(a)], [150 + 122 * Math.cos(a), 132 + 74 * Math.sin(a)]], 7, "#a8661c"); }
  for (const [x, y, r] of [[120, 104, -0.5], [156, 96, 0], [190, 108, 0.5]] as [number, number, number][]) p.stroke([[x - 12 * Math.cos(r), y - 12 * Math.sin(r) - 8], [x + 12 * Math.cos(r), y + 12 * Math.sin(r) + 8]], 8, "#7a4a16");
  g.restore();
  if (bite > 0) { const r = 46 + bite * 22; g.save(); g.beginPath(); g.ellipse(150, 132, 122, 74, 0, 0, Math.PI * 2); g.clip();
    g.lineWidth = 22; g.strokeStyle = "#5a2c12"; g.beginPath(); g.arc(262, 96, r, 0, Math.PI * 2); g.stroke(); g.lineWidth = 9; g.strokeStyle = INK; g.beginPath(); g.arc(262, 96, r - 8, 0, Math.PI * 2); g.stroke(); g.restore(); }
};
/** crumbs flying, 300x300; t 0..1 */
export const fxCrumbs = (p: Pen, t: number) => { for (let k = 0; k < 9; k++) { const a = k * 0.7 + 0.3, r = 30 + 110 * t * (0.6 + 0.4 * ((k * 37) % 10) / 10); p.dot(150 + r * Math.cos(a), 150 + r * Math.sin(a) + 60 * t * t, 9 - 5 * t, k % 2 ? "#e8a93c" : "#a8661c"); } };
/** goalkeeper glove, 260x300 */
export const fxGlove = (p: Pen, col = "#f5831f") => {
  for (const [x, h] of [[58, 96], [100, 60], [144, 54], [188, 80]] as P2[]) p.poly([[x - 20, 190], [x - 20, h + 18], [x, h], [x + 20, h + 18], [x + 20, 190]], "#fbfaf4", 11);
  p.poly([[36, 150], [212, 150], [224, 236], [200, 284], [60, 284], [34, 236]], col, 12); p.poly([[20, 172], [52, 150], [70, 214], [44, 238]], "#fbfaf4", 11);
  p.poly([[60, 252], [200, 252], [200, 284], [60, 284]], "#241726", 8);
};
/** rosette with a short label ("5ª"), 300x360 */
export const fxRosette = (p: Pen, label: string, col = "#2f8fe2") => {
  p.poly([[104, 200], [150, 240], [128, 350], [98, 318], [62, 340]], col, 11); p.poly([[196, 200], [150, 240], [172, 350], [202, 318], [238, 340]], col, 11);
  const pts: P2[] = []; for (let k = 0; k < 28; k++) { const a = (k / 28) * Math.PI * 2, r = k % 2 ? 122 : 104; pts.push([150 + r * Math.cos(a), 136 + r * Math.sin(a)]); }
  p.poly(pts, col, 12); p.ell(150, 136, 78, 78, "#fbfaf4", 10); txt(p, label, 150, 142, 92);
};
/** bathroom scale seen from the front, 420x150; the needle shakes with k */
export const fxScale = (p: Pen, k: number) => {
  p.poly([[20, 60], [400, 60], [414, 130], [6, 130]], "#ee5c96", 12); p.poly([[130, 20], [290, 20], [300, 74], [120, 74]], "#fbfaf4", 10);
  const a = -Math.PI / 2 + 1.25 + 0.12 * Math.sin(k * 5); p.stroke([[210, 70], [210 + 46 * Math.cos(a), 70 + 46 * Math.sin(a)]], 8, "#e2332b"); p.dot(210, 70, 8);
};
/** a weight with a label ("+100"), 320x300 */
export const fxWeight = (p: Pen, label: string) => {
  const g = p.g; g.lineWidth = 22; g.strokeStyle = INK; g.beginPath(); g.arc(160, 74, 44, Math.PI, 0); g.stroke(); g.lineWidth = 8; g.strokeStyle = "#8a8f9a"; g.beginPath(); g.arc(160, 74, 44, Math.PI, 0); g.stroke();
  p.poly([[84, 84], [236, 84], [296, 280], [24, 280]], "#4a4f5c", 13); txt(p, label, 160, 196, 84, "#fbfaf4"); txt(p, "kg", 160, 256, 40, "#ffd75a");
};
/** canister vacuum cleaner with hose, 420x400 (floor at y = 390; the nozzle is at the left) */
export const fxVacuum = (p: Pen, k = 0) => {
  const g = p.g; g.lineCap = "round"; g.lineWidth = 34; g.strokeStyle = INK; g.beginPath(); g.moveTo(270, 250); g.bezierCurveTo(250, 60 + 10 * Math.sin(k), 120, 60, 96, 330); g.stroke();
  g.lineWidth = 18; g.strokeStyle = "#8a8f9a"; g.beginPath(); g.moveTo(270, 250); g.bezierCurveTo(250, 60 + 10 * Math.sin(k), 120, 60, 96, 330); g.stroke();
  p.poly([[30, 350], [150, 350], [162, 388], [18, 388]], "#4a4f5c", 11);
  p.ell(300, 300, 96, 80, "#17b8b0", 13); p.ell(300, 250, 70, 30, "#241726", 0); p.poly([[262, 296], [338, 296], [338, 322], [262, 322]], "#f7c81e", 8);
  p.ell(240, 376, 20, 14, "#241726", 0); p.ell(360, 376, 20, 14, "#241726", 0);
};
/** cobweb in a corner, 300x300 */
export const fxCobweb = (p: Pen) => {
  for (let k = 0; k <= 4; k++) { const a = (k / 4) * Math.PI / 2; p.stroke([[10, 10], [10 + 280 * Math.cos(a), 10 + 280 * Math.sin(a)]], 6, "#e9e6f0"); }
  for (const r of [90, 170, 250]) { const pts: P2[] = []; for (let k = 0; k <= 16; k++) { const a = (k / 16) * Math.PI / 2, rr = r * (1 - 0.1 * Math.abs(Math.sin(a * 4))); pts.push([10 + rr * Math.cos(a), 10 + rr * Math.sin(a)]); } p.stroke(pts, 5, "#e9e6f0"); }
  p.stroke([[150, 150], [150, 214]], 4, "#e9e6f0"); p.ell(150, 228, 15, 17, INK, 0); for (const s of [-1, 1]) for (const y of [220, 230, 240]) p.stroke([[150, y], [150 + s * 26, y - 8]], 4);
};
/** a globe with a TV aerial, 320x340 */
export const fxGlobe = (p: Pen, k = 0) => {
  p.stroke([[160, 70], [110, 10]], 8); p.stroke([[160, 70], [214, 14]], 8);
  p.ell(160, 196, 128, 128, "#2f8fe2", 13);
  const g = p.g; g.save(); g.beginPath(); g.arc(160, 196, 122, 0, Math.PI * 2); g.clip(); g.fillStyle = "#2fb455";
  for (const [x, y, rx, ry] of [[100 + 14 * Math.sin(k), 150, 56, 44], [210 + 14 * Math.sin(k), 236, 60, 50], [150, 300, 40, 20], [240, 130, 30, 22]]) { g.beginPath(); g.ellipse(x, y, rx, ry, 0.4, 0, Math.PI * 2); g.fill(); }
  g.restore(); p.arc(160, 196, 128, 128, 0, 360, 13);
};
/** stadium clock ("82'"), 420x240 */
export const fxMinute = (p: Pen, label: string) => {
  p.poly([[14, 14], [406, 14], [406, 226], [14, 226]], "#1a1d26", 12); p.poly([[34, 34], [386, 34], [386, 206], [34, 206]], "#2a2f3e", 0);
  txt(p, label, 210, 126, 150, "#ffd23a");
};
/** substitution arrows: three pairs, all used (crossed), 420x200 */
export const fxSubs = (p: Pen, n: number) => {
  for (let k = 0; k < 3; k++) { const x = 70 + k * 140;
    p.poly([[x - 34, 60], [x - 6, 60], [x - 6, 150], [x + 10, 150], [x - 20, 186], [x - 50, 150], [x - 34, 150]], "#e2332b", 9);
    p.poly([[x + 6, 140], [x + 34, 140], [x + 34, 50], [x + 50, 50], [x + 20, 14], [x - 10, 50], [x + 6, 50]], "#2fb455", 9);
    if (k < n) { p.stroke([[x - 52, 30], [x + 52, 170]], 16, INK); p.stroke([[x - 52, 30], [x + 52, 170]], 8, "#fbfaf4"); } }
};
/** "on air" red dot with a ring, 200x200 */
export const fxRec = (p: Pen, on: boolean) => { p.ell(100, 100, 84, 84, "#fbfaf4", 12); p.ell(100, 100, 52, 52, on ? "#e2332b" : "#8a2020", 0); };
/** viewfinder corner bracket, 200x200 (top-left; rotate for the others) */
export const fxCorner = (p: Pen) => { p.stroke([[24, 176], [24, 24], [176, 24]], 30, INK); p.stroke([[24, 176], [24, 24], [176, 24]], 14, "#fbfaf4"); };
/** a tear drop, 120x180 */
export const fxTear = (p: Pen) => { p.poly([[60, 12], [100, 110], [96, 140], [60, 168], [24, 140], [20, 110]], "#7fd0ff", 10); p.ell(48, 126, 9, 14, "#e8f8ff", 0); };
/** the cardboard box of the dismissed, 360x340 */
export const fxBox = (p: Pen) => {
  p.poly([[112, 150], [96, 60], [124, 34], [150, 60], [146, 150]], "#f5831f", 10); p.poly([[196, 150], [200, 70], [248, 40], [270, 84], [240, 150]], "#2fb455", 10); p.stroke([[232, 60], [226, 150]], 7, "#1f7a3a");
  p.poly([[40, 140], [320, 140], [300, 320], [60, 320]], "#c98a4a", 13); p.poly([[20, 112], [340, 112], [330, 156], [30, 156]], "#dba05a", 12);
  p.poly([[150, 200], [210, 200], [210, 240], [150, 240]], "#fbf6e6", 8);
};
/** betting slip with big odds ("8-1"), 420x520 */
export const fxSlip = (p: Pen, odds: string, crossed = false) => {
  const pts: P2[] = [[30, 20], [390, 20], [390, 480]]; for (let k = 0; k <= 9; k++) pts.push([390 - k * 40, k % 2 ? 480 : 506]); pts.push([30, 20]);
  p.poly(pts, "#fff8d8", 13); p.poly([[30, 20], [390, 20], [390, 96], [30, 96]], "#2fb455", 10);
  for (const x of [80, 130, 180]) p.dot(x, 58, 14, "#fff8d8");
  txt(p, odds, 210, 232, 168, "#e2332b"); for (const y of [360, 404, 448]) p.stroke([[70, y], [y === 448 ? 250 : 350, y]], 12, "#b9b29a");
  if (crossed) { p.stroke([[50, 60], [370, 470]], 34, INK); p.stroke([[50, 60], [370, 470]], 18, "#e2332b"); p.stroke([[370, 60], [50, 470]], 34, INK); p.stroke([[370, 60], [50, 470]], 18, "#e2332b"); }
};
/** a flat TV icon with a red dot, 300x260 */
export const fxTVIcon = (p: Pen) => { p.poly([[20, 20], [280, 20], [280, 196], [20, 196]], "#241726", 12); p.poly([[40, 40], [260, 40], [260, 176], [40, 176]], "#3fb0e8", 0); p.poly([[120, 196], [180, 196], [200, 240], [100, 240]], "#4a4f5c", 10); p.dot(230, 66, 16, "#e2332b"); };
/** plus sign, 160x160 */
export const fxPlus = (p: Pen) => { p.poly([[60, 14], [100, 14], [100, 60], [146, 60], [146, 100], [100, 100], [100, 146], [60, 146], [60, 100], [14, 100], [14, 60], [60, 60]], "#fbfaf4", 11); };
/** gold coin, 160x160 */
export const fxCoin = (p: Pen) => { p.ell(80, 80, 66, 66, "#f7c81e", 11); p.ell(80, 80, 44, 44, "#ffe27a", 0); txt(p, "£", 80, 84, 66, "#a8780a", "Arial, sans-serif"); };
/** the fine: a price tag ("375 £"), 560x300 */
export const fxTag = (p: Pen, label: string) => {
  p.poly([[120, 20], [530, 20], [540, 40], [540, 260], [530, 280], [120, 280], [20, 150]], "#fbf6e6", 13); p.ell(96, 150, 20, 20, "#c9ccd2", 9);
  txt(p, label, 328, 156, 128, "#d9373a", "Arial, sans-serif");
};
/** two calendar months crossed out, 520x320 */
export const fxMonths = (p: Pen, n: number) => {
  for (let k = 0; k < 2; k++) { const x = 20 + k * 250;
    p.poly([[x, 40], [x + 230, 40], [x + 230, 300], [x, 300]], "#fbfaf4", 12); p.poly([[x, 40], [x + 230, 40], [x + 230, 104], [x, 104]], k ? "#2f8fe2" : "#e23a3a", 12);
    for (const xx of [x + 62, x + 168]) p.stroke([[xx, 18], [xx, 62]], 13);
    for (let i = 0; i < 12; i++) p.dot(x + 40 + (i % 4) * 50, 144 + Math.floor(i / 4) * 54, 11, "#b9b6c2");
    if (k < n) { p.stroke([[x + 24, 124], [x + 206, 284]], 30, INK); p.stroke([[x + 24, 124], [x + 206, 284]], 15, "#e2332b"); p.stroke([[x + 206, 124], [x + 24, 284]], 30, INK); p.stroke([[x + 206, 124], [x + 24, 284]], 15, "#e2332b"); } }
};
/** a football inside a prohibition sign, 360x360 */
export const fxBallBan = (p: Pen) => {
  p.ell(180, 180, 164, 164, "#fbfaf4", 14); p.ell(180, 180, 92, 92, "#fbfaf4", 11);
  const pts: P2[] = []; for (let k = 0; k < 5; k++) { const a = -Math.PI / 2 + (k / 5) * Math.PI * 2; pts.push([180 + 36 * Math.cos(a), 180 + 36 * Math.sin(a)]); } p.poly(pts, INK, 0);
  for (let k = 0; k < 5; k++) { const a = -Math.PI / 2 + (k / 5) * Math.PI * 2; p.stroke([[180 + 36 * Math.cos(a), 180 + 36 * Math.sin(a)], [180 + 90 * Math.cos(a), 180 + 90 * Math.sin(a)]], 8); }
  const g = p.g; g.lineWidth = 34; g.strokeStyle = "#e23a3a"; g.beginPath(); g.arc(180, 180, 150, 0, Math.PI * 2); g.stroke(); g.beginPath(); g.moveTo(74, 74); g.lineTo(286, 286); g.stroke();
};
/** the sponsor's badge on a shirt: a betting chip, 200x200 */
export const fxChip = (p: Pen) => {
  p.ell(100, 100, 88, 88, "#e2332b", 11);
  for (let k = 0; k < 8; k++) { const a = (k / 8) * Math.PI * 2; p.stroke([[100 + 62 * Math.cos(a), 100 + 62 * Math.sin(a)], [100 + 86 * Math.cos(a), 100 + 86 * Math.sin(a)]], 16, "#fbfaf4"); }
  p.ell(100, 100, 54, 54, "#fbfaf4", 8); txt(p, "8-1", 100, 104, 46, "#e2332b");
};
/** halo, 240x90 */
export const fxHalo = (p: Pen) => { p.arc(120, 45, 100, 30, 0, 360, 22); p.arc(120, 45, 100, 30, 0, 360, 11, "#ffd75a"); };
/** scoreboard with team colours, 520x260 */
export const fxScoreC = (p: Pen, a: string, b: string, ca: string, cb: string) => {
  p.poly([[14, 14], [506, 14], [506, 246], [14, 246]], "#1a1d26", 12);
  p.poly([[40, 40], [226, 40], [226, 220], [40, 220]], ca, 8); p.poly([[294, 40], [480, 40], [480, 220], [294, 220]], cb, 8);
  txt(p, a, 133, 136, 150, "#fbfaf4"); txt(p, b, 387, 136, 150, "#fbfaf4"); p.dot(260, 104, 10, "#fbfaf4"); p.dot(260, 160, 10, "#fbfaf4");
};
