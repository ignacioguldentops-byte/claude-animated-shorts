// Gag drawings of "Laponia": the place sign, the calendar page, the flattened soldier, speed streaks, the searchlight beam, a snail.
import { Pen, figure, Char, INK, rrect, P2 } from "./toon";
import { skiShape } from "./fxs";
const txt = (p: Pen, s: string, x: number, y: number, px: number, col = INK, stroke = 0, rot = 0) => {
  const g = p.g; g.save(); g.translate(x, y); g.rotate(rot); g.font = `900 ${px}px Arial, sans-serif`; g.textAlign = "center"; g.textBaseline = "middle";
  if (stroke) { g.lineJoin = "round"; g.lineWidth = stroke; g.strokeStyle = INK; g.strokeText(s, 0, 0); } g.fillStyle = col; g.fillText(s, 0, 0); g.restore();
};
/** a wooden arrow sign "LAPONIA" with snow on top and two little reindeer antlers, 760x380 */
export const fxSign = (p: Pen) => {
  const b: P2[] = [[40, 110], [600, 110], [720, 205], [600, 300], [40, 300]];
  p.poly(b, "#b0703a", 12); for (const y of [150, 200, 250]) p.stroke([[60, y], [600, y + 4]], 4, "#8a5428");
  p.poly(rrect(52, 124, 590, 286, 18), "#ffcf1a", 8); txt(p, "LAPONIA", 322, 208, 118, "#e3262a", 14);
  const snow: P2[] = [[30, 118]]; for (let i = 0; i <= 12; i++) snow.push([30 + i * 50, 92 - 22 * Math.abs(Math.sin(i * 1.7)) - (i % 3) * 6]); snow.push([640, 112], [600, 120]);
  p.poly(snow, "#ffffff", 9);
  for (const s of [-1, 1]) { const x = 690 + s * 0; p.stroke([[x - 30 + s * 0, 140], [x - 40 + s * 30, 70], [x - 60 + s * 40, 40]], 12, "#7a4a22"); }
  for (let k = 0; k < 6; k++) { const x = 70 + k * 120, y = 345 + 14 * Math.sin(k); p.stroke([[x - 14, y], [x + 14, y]], 6, "#bfe8ff"); p.stroke([[x, y - 14], [x, y + 14]], 6, "#bfe8ff"); }
};
/** a tear-off calendar page, 340x400 */
export const fxCal = (p: Pen, year: string) => {
  p.poly(rrect(20, 40, 320, 380, 24), "#fffdf6", 10); p.poly(rrect(20, 40, 320, 140, 24), "#e3262a", 10); p.poly([[20, 110], [320, 110], [320, 140], [20, 140]], "#e3262a", 0);
  for (const x of [90, 250]) { p.ell(x, 40, 16, 16, "#c9c6cc", 7); }
  txt(p, "ENERO", 170, 92, 54, "#ffffff", 0); txt(p, year, 170, 262, 120, "#1f63e6", 12);
  p.stroke([[60, 350], [280, 350]], 6, "#e6ddd0");
};
/** Fritz flattened on the truck: squashed figure, arms and legs out, skis crossed over him, 760x980 */
export const fxSplat = (p: Pen, ch: Char, seed: number) => {
  const g = p.g; g.save(); g.translate(380, 520); g.scale(1.3, 0.92); g.translate(-300, -560);
  figure(p, ch, { expr: "dazed", armL: "up", armR: "up", seed }); g.restore();
  for (const [a, dx] of [[36, -10], [-36, 10]] as [number, number][]) { g.save(); g.translate(380 + dx, 700); g.rotate((a * Math.PI) / 180); g.scale(0.62, 0.62); skiShape(p, 1020, "#6c7a60", "#fbf8f0", 1); g.restore(); }
};
/** speed streaks (behind a skier going right), 700x240; t scrolls them */
export const fxStreak = (p: Pen, t: number) => {
  for (let k = 0; k < 6; k++) { const y = 30 + k * 36, x0 = 20 + ((k * 97 + t * 400) % 160), L = 260 + (k * 53) % 200;
    p.stroke([[x0, y], [x0 + L, y]], 14, INK); p.stroke([[x0, y], [x0 + L, y]], 7, k % 2 ? "#ffffff" : "#bfe8ff"); }
};
/** the searchlight beam: a soft warm wedge, narrow at the top, 400x1000 */
export const fxBeam = (p: Pen) => {
  const g = p.g, gr = g.createLinearGradient(0, 0, 0, 1000); gr.addColorStop(0, "rgba(255,246,200,0.6)"); gr.addColorStop(0.7, "rgba(255,240,180,0.22)"); gr.addColorStop(1, "rgba(255,240,180,0.0)");
  g.fillStyle = gr; g.beginPath(); g.moveTo(185, 0); g.lineTo(215, 0); g.lineTo(390, 1000); g.lineTo(10, 1000); g.closePath(); g.fill();
};
/** a snail with a tiny helmet, 320x220 */
export const fxSnail = (p: Pen, t: number) => {
  const st = 6 * Math.sin(t * 6);
  p.poly([[30, 190], [250 + st, 190], [290 + st, 170], [300 + st, 120], [270 + st, 110], [250 + st, 160], [60, 168]], "#f2c08a", 8);
  for (const d of [0, 22]) { p.stroke([[276 + st + d * 0.3, 118], [262 + st + d, 60]], 7); p.ell(262 + st + d, 56, 9, 9, "#ffffff", 5); p.dot(264 + st + d, 57, 4, INK); }
  p.ell(150, 120, 92, 82, "#ff7a14", 9); p.arc(150, 120, 60, 54, 0, 300, 9, "#c94a0a"); p.arc(152, 122, 30, 28, 40, 340, 8, "#c94a0a");
  p.ell(282 + st, 104, 26, 14, "#6c7a60", 6);
};
/** a puff of powder snow (white, blue-shaded, thin ink), 300x260; t 0..1 grows and fades */
export const fxSnow = (p: Pen, t: number) => {
  const k = 1 - t, g = p.g; g.save(); g.globalAlpha = Math.min(1, 1.6 * k);
  for (let i = 0; i < 7; i++) {
    const a = ((160 + i * 47) * Math.PI) / 180, d = 30 + 80 * t, r = (30 + 16 * (i % 3)) * (1 - 0.5 * t), x = 150 + d * Math.cos(a), y = 170 + d * 0.5 * Math.sin(a) - 30 * t;
    p.ell(x, y + 5, r, r * 0.82, "#c9daf2", 0); p.ell(x - 4, y, r * 0.92, r * 0.76, "#ffffff", 3);
  }
  for (let i = 0; i < 6; i++) { const a = i * 1.1 + 0.4, d = 60 + 110 * t; p.dot(150 + d * Math.cos(a), 150 + d * 0.6 * Math.sin(a) - 40 * t, 6 * k + 2, "#ffffff"); }
  g.restore();
};
/** a camp fire drawn as flames (orange, yellow, a pale core, ink outline), 400x520; t flickers */
export const fxFire = (p: Pen, t: number) => {
  const fl = (cx: number, w: number, h: number, col: string, ph: number, ink: number) => {
    const pts: P2[] = []; const n = 18;
    for (let i = 0; i <= n; i++) { const a = i / n, y = 500 - h * Math.sin(Math.PI * a) ** 0.6 * (a < 0.5 ? 1 : 1), x = cx + (a - 0.5) * 2 * w;
      pts.push([x + 14 * Math.sin(ph + a * 7 + t * 6.28), a === 0 || a === 1 ? 500 : y]); }
    const tip: P2 = [cx + 20 * Math.sin(t * 6.28 * 2 + ph), 500 - h - 40 - 20 * Math.sin(t * 6.28 + ph)];
    const shape: P2[] = [pts[0], ...pts.slice(1, n / 2), tip, ...pts.slice(n / 2 + 1)];
    p.poly(shape, col, ink);
  };
  fl(150, 70, 230, "#ff6a10", 0.5, 9); fl(260, 70, 260, "#ff6a10", 2.1, 9); fl(205, 120, 340, "#ff8a1a", 1.2, 10);
  fl(205, 80, 250, "#ffc21a", 3.0, 0); fl(205, 40, 150, "#fff3b0", 4.2, 0);
  for (let k = 0; k < 4; k++) { const y = 500 - ((t * 300 + k * 120) % 480), x = 205 + 60 * Math.sin(k * 2.1 + t * 9); p.dot(x, y, 7 * (1 - (500 - y) / 520) + 2, "#ffd75a"); }
};
