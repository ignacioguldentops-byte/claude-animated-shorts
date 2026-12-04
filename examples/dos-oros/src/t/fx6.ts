// Gag cards of the goat reel ("Si echas a una cabra de tu estadio..."): Murphy the goat and her props.
import { Pen, ellPts } from "./toon";
import { fxBigCup } from "./fx4";
type P2 = [number, number];
const INK = "#241726";
const txt = (p: Pen, s: string, x: number, y: number, px: number, col = INK, font = "Arial Black, Arial, sans-serif") => { const g = p.g; g.save(); g.fillStyle = col; g.font = `900 ${px}px ${font}`; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(s, x, y); g.restore(); };

export type Goat = {
  /** walk cycle phase (radians); undefined = standing */ walk?: number;
  /** 0/1 jaw position while chewing */ chew?: number;
  eyes?: "open" | "happy" | "sad" | "smug" | "shock" | "closed";
  mouth?: "chew" | "smile" | "bleat" | "sad";
  /** pupils -1..1 */ look?: number;
  headOnly?: boolean; ticket?: boolean; crown?: boolean; shades?: boolean; blanket?: boolean; garland?: boolean; tilt?: number;
};
/** Murphy, side view walking right with the head turned to the camera; 560 x 540, hooves on y = 520 */
export const fxGoat = (p: Pen, o: Goat = {}) => {
  const g = p.g, W = "#fbf7ec", SH = "#e6dcc6", HOOF = "#3a2a22", HORN = "#c79a52";
  const ph = o.walk, sw = (k: number) => (ph === undefined ? 0 : 26 * Math.sin(ph + k)), lift = (k: number) => (ph === undefined ? 0 : Math.max(0, 16 * Math.cos(ph + k)));
  const leg = (x: number, k: number, col: string) => { const fx = x + sw(k), fy = 506 - lift(k); p.line([[x, 350], [x + sw(k) * 0.4, 430], [fx, fy]], col, 30); p.poly([[fx - 20, fy - 6], [fx + 20, fy - 6], [fx + 22, fy + 14], [fx - 22, fy + 14]], HOOF, 8); };
  const bobY = ph === undefined ? 0 : 4 * Math.sin(ph * 2);
  const hx = 420, hy = 196 + bobY * 1.5, tl = o.tilt ?? 0;
  if (!o.headOnly) {
  // far legs, tail
  leg(150, Math.PI, SH); leg(322, 0, SH);
  p.poly([[92, 262 + bobY], [52, 214 + bobY], [70, 204 + bobY], [112, 240 + bobY]], W, 10);
  // body
  p.ell(236, 300 + bobY, 156, 92, W, 12);
  if (o.blanket) { g.save(); g.beginPath(); g.ellipse(236, 300 + bobY, 150, 86, 0, 0, Math.PI * 2); g.clip(); p.poly([[130, 190 + bobY], [330, 190 + bobY], [342, 356 + bobY], [118, 356 + bobY]], "#1f5fe0", 10);
    p.stroke([[118, 344 + bobY], [342, 344 + bobY]], 16, "#f7c81e"); for (const x of [178, 236, 294]) p.dot(x, 268 + bobY, 13, "#e2332b"); g.restore(); p.arc(236, 300 + bobY, 156, 92, 0, 360, 12); }
  else { p.ell(190, 286 + bobY, 34, 22, SH, 0); p.ell(268, 322 + bobY, 26, 16, SH, 0); }
  // near legs
  leg(118, 0, W); leg(354, Math.PI, W);
  // neck
  p.line([[352, 268 + bobY], [398, 232 + bobY]], W, 66);
  if (o.garland) for (let k = 0; k < 6; k++) p.ell(350 + k * 14, 300 + bobY - k * 13, 15, 15, ["#e2332b", "#f7c81e", "#ee5c96"][k % 3], 6);
  // collar with a bell
  p.band([[352, 236 + bobY], [414, 286 + bobY]], "#e2332b", 20, 6); p.ell(376, 290 + bobY, 17, 17, "#f7c81e", 7); p.dot(376, 296 + bobY, 5, INK);
  }
  g.save(); g.translate(hx, hy); g.rotate(tl); g.translate(-hx, -hy);
  // ears (floppy), horns
  for (const s of [-1, 1]) p.poly(ellPts(hx + s * 104, hy - 8, 46, 20, 0, 360, s * 0.5), SH, 10);
  for (const s of [-1, 1]) { p.line([[hx + s * 38, hy - 76], [hx + s * 62, hy - 128], [hx + s * 104, hy - 150]], HORN, 22); p.stroke([[hx + s * 50, hy - 100], [hx + s * 60, hy - 92]], 5, "#8a6426"); p.stroke([[hx + s * 64, hy - 124], [hx + s * 76, hy - 114]], 5, "#8a6426"); }
  // beard behind the chin
  p.poly([[hx - 26, hy + 92], [hx + 26, hy + 92], [hx + 6, hy + 156], [hx - 10, hy + 150]], SH, 10);
  // head: a pear, wide at the brow, long muzzle
  const head: P2[] = []; for (let i = 0; i < 48; i++) { const a = (i / 48) * Math.PI * 2, c = Math.cos(a), s = Math.sin(a), r = s > 0 ? 0.74 + 0.26 * (1 - s) : 1; head.push([hx + 92 * r * c, hy + (s > 0 ? 112 : 86) * s]); }
  p.poly(head, W, 12);
  p.ell(hx, hy + 70, 50, 36, "#f6d9cf", 0);                                                   // muzzle
  for (const s of [-1, 1]) p.dot(hx + s * 14, hy + 56, 5, "#8a4a4a");                          // nostrils
  // mouth
  const m = o.mouth ?? "chew", jx = m === "chew" ? (o.chew ? 9 : -9) : 0;
  if (m === "bleat") { p.ell(hx, hy + 88, 26, 20, "#7a2030", 8); p.ell(hx, hy + 96, 14, 9, "#f08aa0", 0); }
  else if (m === "smile") p.arc(hx, hy + 70, 30, 22, 20, 160, 8);
  else if (m === "sad") p.arc(hx, hy + 100, 26, 16, 200, 340, 8);
  else { p.stroke([[hx - 24 + jx, hy + 84], [hx + 24 + jx, hy + 84]], 8); p.arc(hx + jx, hy + 84, 20, 9, 0, 180, 6); }
  if (o.ticket) { g.save(); g.translate(hx + 62, hy + 92); g.rotate(-0.25); g.scale(0.42, 0.42); g.translate(-150, -90); fxTicket(p, "#f7c81e"); g.restore(); }
  // eyes: yellow with the horizontal pupil of a goat
  const e = o.eyes ?? "open", lk = (o.look ?? 0) * 8;
  for (const s of [-1, 1]) { const ex = hx + s * 40, ey = hy - 14;
    if (o.shades) continue;
    if (e === "happy") p.arc(ex, ey + 6, 20, 16, 200, 340, 9);
    else if (e === "closed") p.stroke([[ex - 20, ey], [ex + 20, ey]], 9);
    else { const ry = e === "shock" ? 30 : 23; p.ell(ex, ey, 24, ry, "#ffe27a", 8); p.poly([[ex - 13 + lk, ey - 5], [ex + 13 + lk, ey - 5], [ex + 13 + lk, ey + 5], [ex - 13 + lk, ey + 5]], INK, 0);
      if (e === "smug") { p.poly([[ex - 27, ey - ry - 4], [ex + 27, ey - ry - 4], [ex + 27, ey - 5], [ex - 27, ey - 5]], W, 0); p.stroke([[ex - 24, ey - 5], [ex + 24, ey - 5]], 8); }
      if (e === "sad") { p.poly([[ex - s * 30, ey - ry - 6], [ex + s * 30, ey - ry - 6], [ex + s * 30, ey - 2], [ex - s * 30, ey - 14]], W, 0); p.stroke([[ex - s * 26, ey - 15], [ex + s * 26, ey - 3]], 8); } } }
  if (o.shades) { p.poly([[hx - 76, hy - 36], [hx - 8, hy - 36], [hx - 14, hy + 8], [hx - 68, hy + 8]], "#16161e", 8); p.poly([[hx + 8, hy - 36], [hx + 76, hy - 36], [hx + 68, hy + 8], [hx + 14, hy + 8]], "#16161e", 8); p.stroke([[hx - 10, hy - 28], [hx + 10, hy - 28]], 8);
    for (const s of [-1, 1]) p.stroke([[hx + s * 30, hy - 26], [hx + s * 46, hy - 8]], 6, "#6a6a80"); }
  // forelock
  p.poly([[hx - 26, hy - 84], [hx, hy - 100], [hx + 28, hy - 84], [hx + 12, hy - 58], [hx - 4, hy - 70], [hx - 16, hy - 58]], SH, 9);
  if (o.crown) { const cy = hy - 104; p.poly([[hx - 58, cy], [hx - 66, cy - 66], [hx - 30, cy - 34], [hx, cy - 78], [hx + 30, cy - 34], [hx + 66, cy - 66], [hx + 58, cy]], "#f7c81e", 10); for (const d of [-30, 0, 30]) p.dot(hx + d, cy - 14, 8, d ? "#2f8fe2" : "#e2332b"); }
  g.restore();
};
/** a ticket with notched ends and a baseball, 300 x 180 */
export const fxTicket = (p: Pen, col = "#f7c81e") => {
  const pts: P2[] = [[14, 14], [286, 14], [286, 66], ...ellPts(286, 90, 22, 24, 270, 90).reverse() as P2[], [286, 114], [286, 166], [14, 166], [14, 114], ...ellPts(14, 90, 22, 24, -90, 90).reverse() as P2[], [14, 66]];
  p.poly(pts, col, 11);
  p.stroke([[92, 30], [92, 150]], 5, "#a8780a"); for (let y = 36; y < 150; y += 22) p.dot(92, y, 5, col);
  p.ell(186, 90, 46, 46, "#fbfaf4", 8); p.arc(150, 90, 30, 40, -60, 60, 5, "#e2332b"); p.arc(222, 90, 30, 40, 120, 240, 5, "#e2332b");
  for (const y of [50, 130]) p.stroke([[42, y], [70, y]], 7, "#a8780a");
};
/** a storm cloud with an angry face and rain, 620 x 420; k animates the rain */
export const fxStorm = (p: Pen, k = 0) => {
  for (let i = 0; i < 9; i++) { const x = 110 + i * 50, y = 250 + ((k * 34 + i * 47) % 150); p.stroke([[x, y], [x - 12, y + 34]], 11, "#59c2ff"); }
  const blobs: [number, number, number][] = [[150, 170, 92], [262, 118, 116], [392, 130, 104], [486, 178, 82], [310, 196, 110]];
  for (const [x, y, r] of blobs) p.ell(x, y, r + 8, r * 0.82 + 8, INK, 0);
  for (const [x, y, r] of blobs) p.ell(x, y, r, r * 0.82, "#5b4a9a", 0);
  for (const [x, y, r] of [[262, 96, 80], [392, 110, 70]] as [number, number, number][]) p.ell(x, y, r, r * 0.5, "#7a68c4", 0);
  for (const s of [-1, 1]) { p.ell(310 + s * 62, 176, 20, 24, "#fbfaf4", 7); p.dot(310 + s * 58, 182, 9); p.stroke([[310 + s * 94, 132], [310 + s * 34, 156]], 12); }
  p.arc(310, 250, 44, 22, 200, 340, 10);
};
/** a pile of calendar pages with a big number and a small label, 340 x 380 */
export const fxYears = (p: Pen, n: string, label: string) => {
  for (let i = 3; i > 0; i--) p.poly([[26 + i * 9, 52 - i * 9], [300 + i * 9, 52 - i * 9], [300 + i * 9, 350 - i * 9], [26 + i * 9, 350 - i * 9]], "#f1e9d6", 9);
  p.poly([[20, 52], [296, 52], [296, 356], [20, 356]], "#fbfaf4", 12); p.poly([[20, 52], [296, 52], [296, 124], [20, 124]], "#e2332b", 12);
  for (const x of [92, 224]) p.stroke([[x, 28], [x, 78]], 14, INK);
  txt(p, n, 158, 222, 150, "#241726"); txt(p, label, 158, 318, 44, "#e2332b");
};
/** a telegram: buff form, pasted tape strips, a stink squiggle and a question mark; 460 x 320 */
export const fxTelegram = (p: Pen, w = 1) => {
  p.poly([[14, 22], [446, 12], [450, 300], [10, 308]], "#f7dc6a", 11); p.poly([[14, 22], [446, 12], [447, 76], [13, 84]], "#2f8fe2", 11);
  for (const x of [60, 110, 160]) p.dot(x, 50, 12, "#fbfaf4"); p.poly([[330, 30], [424, 28], [424, 68], [330, 70]], "#fbfaf4", 6);
  const rows = Math.floor(w * 3 + 0.001);
  for (let i = 0; i < 3; i++) { if (i >= rows) break; const y = 122 + i * 58, x1 = i === 2 ? 300 : 420; p.poly([[40, y - 18], [x1, y - 20], [x1, y + 18], [40, y + 20]], "#fbfaf4", 6); for (let x = 58; x < x1 - 30; x += 46) p.stroke([[x, y], [x + 28, y]], 9, "#3a3350"); }
  if (w >= 1) { txt(p, "?", 384, 236, 120, "#e2332b"); }
};
/** a baseball, 200 x 200 */
export const fxBaseball = (p: Pen) => { p.ell(100, 100, 84, 84, "#fbfaf4", 12); p.arc(34, 100, 56, 74, -62, 62, 8, "#e2332b"); p.arc(166, 100, 56, 74, 118, 242, 8, "#e2332b");
  for (let i = -2; i <= 2; i++) { p.stroke([[72 - Math.abs(i) * 5, 100 + i * 24], [88 - Math.abs(i) * 5, 96 + i * 24]], 5, "#e2332b"); p.stroke([[128 + Math.abs(i) * 5, 100 + i * 24], [112 + Math.abs(i) * 5, 96 + i * 24]], 5, "#e2332b"); } };
/** a cup inside a prohibition sign, 360 x 360 */
export const fxBanCup = (p: Pen) => {
  p.ell(180, 180, 164, 164, "#fbfaf4", 14);
  const g = p.g; g.save(); g.translate(180, 186); g.scale(0.62, 0.62); g.translate(-150, -183); fxBigCup(p); g.restore();
  g.lineWidth = 34; g.strokeStyle = "#e23a3a"; g.beginPath(); g.arc(180, 180, 150, 0, Math.PI * 2); g.stroke(); g.beginPath(); g.moveTo(74, 74); g.lineTo(286, 286); g.stroke();
};
/** the goat's head for the tavern sign, 360 x 300 (drawn on the blank board of the set) */
export const fxGoatSign = (p: Pen) => {
  const g = p.g; g.save(); g.translate(180, 168); g.scale(0.92, 0.92); g.translate(-420, -196);
  fxGoat(p, { eyes: "happy", mouth: "smile", headOnly: true }); g.restore();
  for (const [x, y] of [[40, 44], [320, 44], [40, 262], [320, 262]] as P2[]) { p.dot(x, y, 13, "#f7c81e"); p.dot(x, y, 6, "#e2332b"); }
};
/** a golden pennant flag on a stick with a star, 300 x 240 */
export const fxPennant = (p: Pen, col = "#1f5fe0") => { p.stroke([[30, 16], [30, 228]], 14, INK); p.stroke([[30, 16], [30, 228]], 7, "#c79a52"); p.poly([[36, 30], [282, 92], [36, 154]], col, 11);
  const s: P2[] = []; for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + (i * Math.PI) / 5, r = i % 2 ? 13 : 30; s.push([104 + r * Math.cos(a), 92 + r * Math.sin(a)]); } p.poly(s, "#f7c81e", 6); };
/** a clothes peg / pinched nose cloud: "phew" puff, 240 x 200 */
export const fxPhew = (p: Pen) => { for (const [x, y, r] of [[70, 110, 44], [124, 82, 54], [176, 116, 40]] as [number, number, number][]) p.ell(x, y, r, r * 0.8, "#b7e36a", 9); for (const [x, y, r] of [[70, 110, 36], [124, 82, 46], [176, 116, 32]] as [number, number, number][]) p.ell(x, y, r, r * 0.8, "#b7e36a", 0); p.stroke([[96, 96], [112, 110]], 8); p.stroke([[150, 96], [134, 110]], 8); p.arc(124, 132, 18, 10, 200, 340, 7); };
/** a red and gold winner's podium block with a star, 300 x 300 */
export const fxPodium = (p: Pen) => { // 440 x 300
  p.poly([[20, 286], [420, 286], [402, 236], [38, 236]], "#a81f1a", 10); p.poly([[48, 236], [392, 236], [386, 70], [54, 70]], "#e2332b", 10); p.poly([[28, 70], [412, 70], [398, 26], [42, 26]], "#f7c81e", 10);
  const s: P2[] = []; for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + (i * Math.PI) / 5, r = i % 2 ? 24 : 56; s.push([220 + r * Math.cos(a), 156 + r * Math.sin(a)]); } p.poly(s, "#f7c81e", 8);
};
