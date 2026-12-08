// The hook of "el traje de su padre": the father's suit blows up like a hot-air balloon round the boy; only his head,
// his gloves and his boots (on the skis) stick out. Card BC x BC, the boots (binding) at FOOT.
import { Pen, figure, figPts, Char, Expr, P2, INK, mix, shade } from "./toon";
import { skiShape } from "./fxs";
export const BC = 2600;
export const FOOT: P2 = [1300, 2420];
const rad = (d: number) => (d * Math.PI) / 180;
const txt = (p: Pen, s: string, x: number, y: number, px: number, col: string, stroke = 0) => {
  const g = p.g; g.save(); g.font = `900 ${px}px Arial, sans-serif`; g.textAlign = "center"; g.textBaseline = "middle";
  if (stroke) { g.lineJoin = "round"; g.lineWidth = stroke; g.strokeStyle = INK; g.strokeText(s, x, y); } g.fillStyle = col; g.fillText(s, x, y); g.restore();
};
/** k 0..1: how blown up; t: time (s) for the wobble and the flailing; ski: ski angle (deg) */
export const balloonJumper = (p: Pen, ch: Char, k: number, t: number, expr: Expr, seed: number, blink: number, ski = 8) => {
  const g = p.g, r = 300 + 520 * k, [fx, fy] = FOOT, stub = 130, cx = fx, cy = fy - stub - 0.93 * r;
  const top = ch.top, half = ch.pat?.c ?? shade(top, 0.8), glove = ch.gloves ?? half, ink = 16;
  // skis dangling under the boots
  const hc = ch.hat?.c ?? "#ff7a14", hs = ch.hat?.c2 ?? "#ffffff";
  g.save(); g.translate(fx - 10, fy - 4); g.rotate(rad(ski - 5)); skiShape(p, 760, hc, hs, 0.72); g.restore();
  // leg stubs and boots kicking
  for (const s of [-1, 1]) { const kx = fx + s * 55, kick = 18 * Math.sin(t * 14 + s);
    p.stroke([[kx, cy + 0.85 * r], [kx + kick, fy - 30]], 64, INK); p.stroke([[kx, cy + 0.85 * r], [kx + kick, fy - 30]], 46, ch.legs);
    p.ell(kx + kick + 14, fy - 18, 46, 26, ch.shoes ?? "#183070", 7); }
  g.save(); g.translate(fx + 6, fy + 4); g.rotate(rad(ski)); skiShape(p, 760, hc, hs, 1); g.restore();
  // little arms poking out of the sides, flailing
  for (const s of [-1, 1]) { const a = rad(-25 + 35 * Math.sin(t * 11 + (s > 0 ? 0 : 2))), x0 = cx + s * 0.95 * r, y0 = cy - 0.05 * r;
    const al = 130 + 70 * k, x1 = x0 + s * al * Math.cos(a), y1 = y0 + al * Math.sin(a);
    p.stroke([[x0 - s * 30, y0], [x1, y1]], 84, INK); p.stroke([[x0 - s * 30, y0], [x1, y1]], 64, top);
    p.ell(x1 + s * 22, y1, 44, 40, glove, 9); }
  // the balloon of suit cloth (wobbling outline)
  const pts: P2[] = [], N = 72;
  for (let i = 0; i < N; i++) { const a = (i / N) * Math.PI * 2, w = 1 + 0.012 * Math.sin(a * 6 + t * 9) + 0.007 * Math.sin(a * 11 - t * 13);
    pts.push([cx + r * w * Math.cos(a), cy + 0.95 * r * w * Math.sin(a)]); }
  p.poly(pts, top, 0);
  p.clip(pts, () => {
    p.poly([[cx, cy - 2 * r], [cx + 2 * r, cy - 2 * r], [cx + 2 * r, cy + 2 * r], [cx, cy + 2 * r]], half, 0);   // the half panel
    for (let m = -2; m <= 2; m++) { if (!m) continue; const x = cx + m * 0.42 * r, b = 0.18 * r * Math.sign(m);  // seams bulging out
      const seam: P2[] = []; for (let i = 0; i <= 20; i++) { const v = -1 + i / 10, y = cy + 0.95 * r * v; seam.push([x + b * (1 - v * v), y]); }
      p.stroke(seam, 6, mix(m < 0 ? top : half, INK, 0.5));
      for (let i = 2; i < 19; i += 2) { const [sx, sy] = seam[i]; p.stroke([[sx - 14, sy - 6], [sx + 14, sy + 6]], 5, "#ffffff"); } }
    p.ell(cx - 0.42 * r, cy - 0.5 * r, 0.22 * r, 0.12 * r, "rgba(255,255,255,0.45)", 0, 0, 360, -35);      // shine
    p.ell(cx + 0.55 * r, cy + 0.45 * r, 0.16 * r, 0.12 * r, shade(half, 0.85), 5);                  // a sewn patch
    for (let i = 0; i < 6; i++) { const a = (i / 6) * Math.PI * 2; p.stroke([[cx + 0.55 * r + 0.13 * r * Math.cos(a), cy + 0.45 * r + 0.1 * r * Math.sin(a)], [cx + 0.55 * r + 0.19 * r * Math.cos(a), cy + 0.45 * r + 0.15 * r * Math.sin(a)]], 4, INK); }
  });
  p.poly(pts, null, ink);
  txt(p, ch.num ?? "5", cx, cy + 0.08 * r, 0.75 * r, "#ffffff", 0.05 * r);
  // the head sticking out of the collar on top
  const q = { expr, seed, blink, armL: "hang" as const, armR: "hang" as const }, P = figPts(ch, q), nx = P.neck[0], ny = P.neck[1];
  p.ell(cx, cy - 0.9 * r, 0.5 * P.HH, 0.1 * P.HH, shade(top, 0.75), 7);                              // the collar
  const HS = 1.7; g.save(); g.translate(cx, cy - 0.93 * r + 0.06 * P.HH * HS); g.scale(HS, HS); g.translate(-nx, -ny);
  g.beginPath(); g.rect(nx - 400, ny - 1200, 800, 1200 + 0.04 * P.HH); g.clip(); figure(p, ch, q); g.restore();
};
