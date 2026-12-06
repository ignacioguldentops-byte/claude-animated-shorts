// Gag cards of "la escoba": the grandmother's broom (straight / bent), a village sign with "3", the endless jump-off
// bubble, the TV picture of the two champions, fireworks, a steam puff. Our own drawings; no logos, no real text.
import { Pen, ellPts, rrect, INK } from "./toon";
type P2 = [number, number];
const txt = (p: Pen, s: string, x: number, y: number, px: number, col = INK, stroke = 0) => {
  const g = p.g; g.save(); g.font = `900 ${px}px Arial Black, Arial, sans-serif`; g.textAlign = "center"; g.textBaseline = "middle";
  if (stroke) { g.lineJoin = "round"; g.lineWidth = stroke; g.strokeStyle = INK; g.strokeText(s, x, y); }
  g.fillStyle = col; g.fillText(s, x, y); g.restore();
};
const disc = (p: Pen, cx: number, cy: number, r: number) => {
  const g = p.g, gr = g.createRadialGradient(cx - r * 0.35, cy - r * 0.4, r * 0.1, cx, cy, r);
  gr.addColorStop(0, "#fff3a8"); gr.addColorStop(0.45, "#ffd21a"); gr.addColorStop(1, "#d99a10");
  p.poly(ellPts(cx, cy, r, r), null, 0); g.fillStyle = gr; g.fill(); p.ell(cx, cy, r, r, null, r * 0.12); p.ell(cx, cy, r * 0.68, r * 0.68, null, r * 0.05);
  p.arc(cx, cy, r * 0.84, r * 0.84, 200, 250, r * 0.09, "#fffbe0");
};
/** the broom's straw head at P, pointing along d (unit), width w */
export const broomHead = (p: Pen, P: P2, d: P2, w: number) => {
  const n: P2 = [-d[1], d[0]], L = w * 1.25;
  const at = (a: number, b: number): P2 => [P[0] + d[0] * a + n[0] * b, P[1] + d[1] * a + n[1] * b];
  const head = [at(0, -w * 0.22), at(0, w * 0.22), at(L * 0.35, w * 0.32), at(L, w * 0.55), at(L * 1.02, 0), at(L, -w * 0.55), at(L * 0.35, -w * 0.32)];
  p.poly(head, "#f2c14a", w * 0.07);
  for (let i = -4; i <= 4; i++) p.stroke([at(L * 0.3, i * w * 0.06), at(L * 0.98, i * w * 0.12)], w * 0.03, "#c8922a");
  p.stroke([at(L * 0.18, -w * 0.28), at(L * 0.18, w * 0.28)], w * 0.09, "#e2332b"); p.stroke([at(L * 0.3, -w * 0.31), at(L * 0.3, w * 0.31)], w * 0.07, "#e2332b");
};
/** the broom, tip of the stick on the left, straw head on the right; bend 0..1 (a bow like a vaulting pole); 1200 x 300 */
export const fxBroom = (p: Pen, bend = 0) => {
  const pts: P2[] = []; for (let i = 0; i <= 40; i++) { const t = i / 40; pts.push([30 + 900 * t, 150 - bend * 230 * 4 * t * (1 - t)]); }
  p.stroke(pts, 34, INK); p.stroke(pts, 22, "#b5713a"); p.stroke(pts.map(([x, y]) => [x, y - 5] as P2), 6, "#e0a56a");
  p.dot(30, 150, 18, "#3a7ad8");
  const e = pts[40], d0 = pts[39], l = Math.hypot(e[0] - d0[0], e[1] - d0[1]);
  broomHead(p, e, [(e[0] - d0[0]) / l, (e[1] - d0[1]) / l], 210);
};
/** a village sign: a wooden board with a big "3" and three little houses; 300 x 360 */
export const fxSign3 = (p: Pen) => {
  p.stroke([[150, 200], [150, 352]], 26, INK); p.stroke([[150, 200], [150, 352]], 14, "#9a5a2a");
  p.poly(rrect(20, 20, 280, 220, 26), "#2fb24c", 11); p.poly(rrect(36, 36, 264, 204, 18), null, 5);
  txt(p, "3", 110, 120, 150, "#fbfaf4", 14);
  for (let i = 0; i < 3; i++) { const x = 210, y = 58 + i * 50; p.poly([[x - 26, y + 18], [x - 26, y], [x, y - 18], [x + 26, y], [x + 26, y + 18]], ["#ff4f9a", "#ffd21a", "#16a6e8"][i], 5); }
};
/** inside a thought bubble: jump after jump after jump (dashed arcs over little bars) and an infinity sign */
export const thinkEndless = (p: Pen) => {
  for (let j = 0; j < 4; j++) { const x0 = 90 + j * 115;
    p.stroke([[x0, 300], [x0 + 80, 300]], 9, "#e2332b"); p.stroke([[x0, 300], [x0, 340]], 6); p.stroke([[x0 + 80, 300], [x0 + 80, 340]], 6);
    const a: P2[] = []; for (let i = 0; i <= 12; i++) { const t = i / 12; a.push([x0 - 25 + 130 * t, 330 - 120 * 4 * t * (1 - t)]); }
    for (let i = 0; i < 12; i += 2) p.stroke([a[i], a[i + 1]], 7, "#6a7090"); }
  txt(p, "∞", 310, 150, 210, "#ff7a10", 16);
};
/** the TV picture: the two champions on a podium under fireworks; 450 x 340 */
export const fxTVTwo = (p: Pen, t = 0) => {
  const g = p.g, gr = g.createLinearGradient(0, 0, 0, 340); gr.addColorStop(0, "#241a6a"); gr.addColorStop(1, "#6a2fb0");
  g.fillStyle = gr; g.fillRect(0, 0, 450, 340);
  for (let k = 0; k < 3; k++) { const cx = 80 + k * 145, cy = 70 + (k % 2) * 30, r = 34 + 10 * ((t + k * 0.3) % 1);
    for (let i = 0; i < 10; i++) { const a = (i / 10) * Math.PI * 2; p.stroke([[cx + 0.35 * r * Math.cos(a), cy + 0.35 * r * Math.sin(a)], [cx + r * Math.cos(a), cy + r * Math.sin(a)]], 6, ["#ffd21a", "#ff4f9a", "#3fe0ff"][k]); } }
  p.poly([[120, 270], [330, 270], [330, 340], [120, 340]], "#fbfaf4", 6);
  for (const [x, c, h] of [[180, "#e8262a", "#2a1a10"], [270, "#e8262a", "#c0561a"]] as [number, string, string][]) {
    p.ell(x, 238, 26, 34, c, 6); p.ell(x, 186, 28, 28, "#f0c8a4", 6); p.arc(x, 178, 28, 26, 190, 350, 14, h);
    p.stroke([[x - 22, 222], [x - 40, 160]], 8); p.stroke([[x + 22, 222], [x + 40, 160]], 8); disc(p, x, 246, 11);
  }
  p.ell(225, 196, 16, 14, "#ff4f9a", 4);
};
/** a firework burst (t 0..1 grows and fades), 300 x 300 */
export const fxFirework = (p: Pen, t: number, col: string) => {
  const g = p.g; g.save(); g.globalAlpha = Math.min(1, 2.2 * (1 - t)); const r0 = 30 + 110 * t, r1 = 50 + 140 * t;
  for (let i = 0; i < 14; i++) { const a = (i / 14) * Math.PI * 2; p.stroke([[150 + r0 * Math.cos(a), 150 + r0 * Math.sin(a)], [150 + r1 * Math.cos(a), 150 + r1 * Math.sin(a)]], 12, col);
    p.dot(150 + (r1 + 12) * Math.cos(a), 150 + (r1 + 12) * Math.sin(a), 7, "#fffbe0"); }
  g.restore();
};
/** angry steam puffs (two little clouds and lines), 300 x 200 */
export const fxSteam = (p: Pen) => {
  for (const [x, y, r] of [[70, 120, 46], [120, 80, 56], [176, 112, 42], [230, 86, 40]] as [number, number, number][]) p.ell(x, y, r, r * 0.8, "#fbfaf6", 9);
  for (const [x, y, r] of [[70, 120, 30], [120, 80, 38], [176, 112, 26], [230, 86, 24]] as [number, number, number][]) p.ell(x, y, r, r * 0.8, "#fbfaf6", 0);
};
