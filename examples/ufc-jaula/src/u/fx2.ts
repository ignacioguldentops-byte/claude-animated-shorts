// Gag drawings for "La jaula": crocodiles, sparks, the death cage sketch, the karate film on the TV, popcorn.
import { Pen, INK } from "./toon";
type P2 = [number, number];
const G1 = "#6f9a3c", G2 = "#4f7a2a", BELLY = "#d9d48a";
/** crocodile head + back above the water line, facing right. 640 x 360 units, water line at y = 300.
 *  open 0..1 = jaw, eye 0..1 = lids (1 = closed), look = pupil shift */
export const fxCroc = (p: Pen, open: number, eye = 0, look = 0) => {
  const a = -0.55 * open; // upper jaw rotation around the hinge (180, 250)
  const hx = 200, hy = 252;
  const R = (x: number, y: number): P2 => [hx + (x - hx) * Math.cos(a) - (y - hy) * Math.sin(a), hy + (x - hx) * Math.sin(a) + (y - hy) * Math.cos(a)];
  // back bumps behind the head
  for (let i = 0; i < 4; i++) p.ell(110 - i * 26, 284 - (i % 2) * 6, 20, 14, G2, 7);
  p.poly([[20, 300], [40, 262], [150, 236], [210, 250], [210, 300]], G1, 9);
  // lower jaw + teeth
  p.poly([[180, 258], [560, 266], [600, 284], [560, 300], [180, 300]], G1, 9);
  if (open > 0.05) {
    p.poly([[205, 262], [550, 268], [550, 282], [205, 284]], "#c94a5a", 0);
    for (let x = 230; x < 540; x += 30) p.poly([[x, 268], [x + 12, 248], [x + 24, 268]], "#fffdf6", 4);
  }
  // upper jaw with teeth
  const up: P2[] = [[150, 214], [300, 210], [560, 236], [610, 254], [590, 266], [200, 262], [150, 258]].map(([x, y]) => R(x, y));
  if (open > 0.05) for (let x = 240; x < 560; x += 32) p.poly([R(x, 262), R(x + 12, 282), R(x + 24, 263)], "#fffdf6", 4);
  p.poly(up, G1, 9);
  p.ell(...R(585, 240), 9, 6, G2, 4); // nostril
  for (let x = 300; x < 520; x += 46) p.ell(...R(x, 232), 7, 4, G2, 0);
  // eyes on bumps
  for (const [ex, k] of [[205, 1], [255, 0.92]] as [number, number][]) {
    const [cx, cy] = R(ex, 200);
    p.ell(cx, cy, 30 * k, 30 * k, G1, 8);
    p.ell(cx + 2, cy - 2, 21 * k, 21 * k, "#fffdf2", 5);
    if (eye < 0.9) p.ell(cx + 4 + 8 * look, cy, 6 * k, 11 * k, INK, 0);
    if (eye > 0) p.poly([[cx - 24 * k, cy - 22 * k], [cx + 26 * k, cy - 22 * k], [cx + 26 * k, cy - 22 * k + 44 * k * eye], [cx - 24 * k, cy - 22 * k + 44 * k * eye]], G1, 5);
  }
  // water ripples
  p.arc(300, 304, 260, 12, 190, 350, 5, "#e8f4ff");
};
/** a crocodile sitting like a fan: bean body, long snout, holding popcorn. 600 x 1000 (sole at 975) */
export const fxCrocFan = (p: Pen, chew: number, eye = 0, pop = true) => {
  p.stroke([[250, 760], [240, 975]], 22, INK); p.stroke([[250, 760], [240, 975]], 12, G2);
  p.stroke([[350, 760], [360, 975]], 22, INK); p.stroke([[350, 760], [360, 975]], 12, G2);
  p.ell(300, 620, 135, 190, G1, 10); p.ell(300, 660, 85, 140, BELLY, 6);
  for (let y = 560; y < 780; y += 40) p.stroke([[235, y], [365, y]], 4, "#b9b46a");
  // tail
  p.poly([[180, 720], [70, 860], [60, 900], [120, 860], [200, 780]], G1, 9);
  // head: snout to the right
  p.ell(300, 380, 110, 95, G1, 10);
  const j = 8 * Math.abs(Math.sin(chew));
  p.poly([[330, 400 + j], [540, 410 + j], [550, 440 + j], [330, 450 + j]], G1, 9);
  p.poly([[330, 330], [520, 360], [560, 392], [540, 412], [330, 410]], G1, 9);
  for (let x = 380; x < 530; x += 30) p.poly([[x, 410], [x + 10, 424], [x + 20, 410]], "#fffdf6", 3);
  p.ell(545, 380, 7, 5, G2, 0);
  for (const ex of [260, 330]) { p.ell(ex, 300, 30, 30, G1, 8); p.ell(ex + 2, 296, 21, 21, "#fffdf2", 5); if (eye < 0.9) p.ell(ex + 6, 298, 6, 11, INK, 0);
    if (eye > 0) p.poly([[ex - 24, 274], [ex + 26, 274], [ex + 26, 274 + 44 * eye], [ex - 24, 274 + 44 * eye]], G1, 5); }
  // arms + popcorn bucket
  p.stroke([[200, 560], [250, 640], [300, 640]], 20, INK); p.stroke([[200, 560], [250, 640], [300, 640]], 11, G1);
  p.stroke([[400, 560], [350, 640], [320, 640]], 20, INK); p.stroke([[400, 560], [350, 640], [320, 640]], 11, G1);
  if (pop) {
    for (let i = 0; i < 9; i++) p.ell(250 + (i % 5) * 25, 560 - Math.floor(i / 5) * 22 + (i % 2) * 6, 18, 15, "#fff6d8", 4);
    p.poly([[240, 570], [370, 570], [355, 690], [255, 690]], "#fbfaf6", 8);
    for (const x of [265, 300, 335]) p.poly([[x, 572], [x + 16, 572], [x + 13, 688], [x + 3, 688]], "#d9373a", 0);
    p.poly([[240, 570], [370, 570], [355, 690], [255, 690]], null, 8);
  }
};
/** zigzag lightning bolt, 200 x 400, seed varies the zigzag */
export const fxBolt = (p: Pen, seed: number) => {
  const r = (i: number) => { const v = Math.sin(i * 91.7 + seed * 12.9) * 4375.5; return v - Math.floor(v); };
  const pts: P2[] = [[100, 0]]; let x = 100;
  for (let i = 1; i <= 7; i++) { x = 100 + (r(i) - 0.5) * 120; pts.push([x, i * 56]); }
  p.stroke(pts, 30, "#2a3a8a"); p.stroke(pts, 18, "#9fe0ff"); p.stroke(pts, 7, "#ffffff");
};
/** burst of sparks: star of short rays, 256 x 256 */
export const fxSparks = (p: Pen, seed: number, col = "#ffd75a") => {
  for (let i = 0; i < 12; i++) {
    const a = i / 12 * Math.PI * 2 + seed, r0 = 20 + 10 * ((i * 7 + seed * 3) % 3), r1 = 70 + 50 * (((i * 13 + seed * 5) % 7) / 7);
    p.stroke([[128 + r0 * Math.cos(a), 128 + r0 * Math.sin(a)], [128 + r1 * Math.cos(a), 128 + r1 * Math.sin(a)]], 9, col);
    p.stroke([[128 + r0 * Math.cos(a), 128 + r0 * Math.sin(a)], [128 + r1 * 0.8 * Math.cos(a), 128 + r1 * 0.8 * Math.sin(a)]], 4, "#ffffff");
  }
  p.ell(128, 128, 20, 20, "#ffffff", 0);
};
/** whiteboard doodles (1000 x 600, transparent): k 0 = octagon, 1 = moat with crocs, 2 = fence + lightning, 3 = cage from the ceiling;
 *  t 0..1 draws the strokes progressively; cross = red cross over it */
export const fxSketch = (p: Pen, k: number, t = 1, cross = 0) => {
  const g = p.g; g.save(); g.lineCap = "round"; g.lineJoin = "round";
  const pen = (pts: P2[], col = "#1d2a6a", w = 9) => { const n = Math.max(2, Math.ceil(pts.length * Math.min(1, t))); p.stroke(pts.slice(0, n), w * 1.7, col); };
  const oct = (cx: number, cy: number, r: number): P2[] => { const o: P2[] = []; for (let i = 0; i <= 8; i++) { const a = Math.PI / 8 + i * Math.PI / 4; o.push([cx + r * Math.cos(a), cy + 0.55 * r * Math.sin(a)]); } return o; };
  if (k === 0) { pen(oct(500, 320, 260)); for (let i = 0; i < 8; i++) { const a = Math.PI / 8 + i * Math.PI / 4; pen([[500 + 260 * Math.cos(a), 320 + 143 * Math.sin(a)], [500 + 260 * Math.cos(a), 320 + 143 * Math.sin(a) - 130]]); } }
  if (k === 1) { pen(oct(500, 300, 200)); const w: P2[] = []; for (let i = 0; i <= 40; i++) { const a = i / 40 * Math.PI * 2; w.push([500 + 360 * Math.cos(a), 300 + 190 * Math.sin(a) + 8 * Math.sin(a * 9)]); } pen(w, "#2a7a9a");
    for (const [x, y] of [[180, 300], [790, 330], [500, 480]]) { pen([[x - 50, y], [x + 50, y - 10], [x + 70, y]], "#3a8a3a", 8); pen([[x - 50, y + 10], [x + 70, y + 8]], "#3a8a3a", 8); for (let i = 0; i < 4; i++) pen([[x - 30 + i * 22, y + 2], [x - 22 + i * 22, y + 12]], "#3a8a3a", 4); } }
  if (k === 2) { pen(oct(500, 330, 280)); for (let i = 0; i < 18; i++) pen([[230 + i * 31, 170 + 30 * Math.sin(i)], [245 + i * 31, 150 + 30 * Math.sin(i)], [260 + i * 31, 170 + 30 * Math.sin(i)]], "#5a5560", 6);
    pen([[460, 60], [420, 160], [500, 150], [450, 260]], "#d9a91a", 12); }
  if (k === 3) { pen([[300, 0], [300, 120]], "#5a5560", 6); pen([[700, 0], [700, 120]], "#5a5560", 6); pen([[260, 120], [740, 120], [740, 420], [260, 420], [260, 120]]); for (let x = 300; x < 740; x += 55) pen([[x, 120], [x, 420]]);
    pen([[500, 470], [500, 560]], "#c9373a", 10); pen([[460, 520], [500, 570], [540, 520]], "#c9373a", 10); }
  if (cross > 0) { const c = Math.min(1, cross); p.stroke([[150, 60], [150 + 700 * c, 60 + 480 * c]], 26, "#d9373a"); if (cross > 1) { const d = Math.min(1, cross - 1); p.stroke([[850, 60], [850 - 700 * d, 60 + 480 * d]], 26, "#d9373a"); } }
  g.restore();
};
/** the TV picture: a dojo silhouette with a karate kick (k 0..1), 640 x 480, opaque (scanlines added) */
export const fxKarate = (p: Pen, k: number, flash = 0) => {
  const g = p.g; const gr = g.createLinearGradient(0, 0, 0, 480); gr.addColorStop(0, "#f29a3e"); gr.addColorStop(1, "#7a2a3a"); g.fillStyle = gr; g.fillRect(0, 0, 640, 480);
  // an octagon window/frame behind
  const o: P2[] = []; for (let i = 0; i <= 8; i++) { const a = Math.PI / 8 + i * Math.PI / 4; o.push([320 + 170 * Math.cos(a), 220 + 170 * Math.sin(a)]); } p.poly(o, "#fff1c8", 14);
  p.poly([[0, 400], [640, 400], [640, 480], [0, 480]], "#2a1820", 0);
  const fig = (x: number, kick: number, dir: number, col: string) => {
    p.ell(x, 210, 26, 26, col, 0); p.stroke([[x, 236], [x, 320]], 26, col);
    p.stroke([[x, 320], [x - dir * 30, 400]], 16, col); p.stroke([[x, 320], [x + dir * (40 + 110 * kick), 400 - 150 * kick]], 16, col);
    p.stroke([[x, 260], [x - dir * 50, 230]], 13, col); p.stroke([[x, 260], [x + dir * 50, 280 - 40 * kick]], 13, col);
  };
  fig(250, k, 1, "#1a1018"); fig(430 + 30 * k, 0, -1, "#1a1018");
  if (k > 0.8) { for (let i = 0; i < 6; i++) { const a = i * 1.05; p.stroke([[410 + 40 * Math.cos(a), 250 + 40 * Math.sin(a)], [410 + 70 * Math.cos(a), 250 + 70 * Math.sin(a)]], 8, "#ffffff"); } }
  g.fillStyle = "rgba(0,0,0,0.18)"; for (let y = 0; y < 480; y += 6) g.fillRect(0, y, 640, 2);
  if (flash) { g.fillStyle = `rgba(255,255,255,${flash})`; g.fillRect(0, 0, 640, 480); }
};
/** smoke ring puff burst for landings, 400 x 240 (uses fxPuff look but wider) */
export const fxDust = (p: Pen, t: number) => {
  for (let i = 0; i < 9; i++) { const a = Math.PI * (0.05 + i / 8 * 0.9), d = 60 + 150 * t, r = (38 + 14 * (i % 3)) * (1 - 0.5 * t);
    p.ell(200 - d * Math.cos(a), 200 - d * 0.35 * Math.sin(a), r, r * 0.75, `rgba(222,214,200,${(0.95 * (1 - t)).toFixed(3)})`, 0); }
};
/** "!" alert, 120 x 260 */
export const fxBang = (p: Pen) => { p.poly([[30, 10], [95, 10], [78, 170], [47, 170]], "#ffd75a", 10); p.ell(62, 220, 26, 26, "#ffd75a", 10); };
/** yawn "z" trio, 260 x 200 */
export const fxZzz = (p: Pen) => { for (const [x, y, s] of [[40, 160, 0.6], [110, 100, 0.85], [190, 40, 1.1]] as [number, number, number][]) p.line([[x, y], [x + 50 * s, y], [x, y + 50 * s], [x + 50 * s, y + 50 * s]], "#ffffff", 10 * s); };
/** a VHS cassette with a karate kick on the label, 640 x 400 */
export const fxVHS = (p: Pen) => {
  p.poly([[20, 40], [620, 40], [620, 360], [20, 360]], "#1d1c22", 14);
  p.poly([[50, 66], [590, 66], [590, 200], [50, 200]], "#fbf6e6", 8);                // label
  p.poly([[50, 66], [590, 66], [590, 92], [50, 92]], "#d9373a", 0); p.poly([[50, 66], [590, 66], [590, 200], [50, 200]], null, 8);
  const col = "#1d1c22";
  p.ell(230, 118, 15, 15, col, 0); p.stroke([[230, 133], [236, 172]], 13, col); p.stroke([[236, 172], [222, 196]], 9, col);
  p.stroke([[236, 172], [300, 140]], 9, col); p.stroke([[232, 146], [200, 132]], 8, col); p.stroke([[232, 146], [262, 128]], 8, col);
  for (let i = 0; i < 5; i++) { const a = -0.6 + i * 0.3; p.stroke([[318 + 14 * Math.cos(a), 136 + 14 * Math.sin(a)], [318 + 36 * Math.cos(a), 136 + 36 * Math.sin(a)]], 5, "#d9373a"); }
  for (const y of [120, 146, 172]) p.stroke([[380, y], [560, y]], 6, "#b9b2a0");
  p.poly([[150, 226], [490, 226], [490, 330], [150, 330]], "#3a3a44", 8);              // window with the two reels
  for (const x of [220, 420]) { p.ell(x, 278, 40, 40, "#fbf6e6", 7); p.ell(x, 278, 14, 14, "#1d1c22", 0); for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3; p.stroke([[x + 18 * Math.cos(a), 278 + 18 * Math.sin(a)], [x + 30 * Math.cos(a), 278 + 30 * Math.sin(a)]], 5, "#1d1c22"); } }
  p.poly([[262, 250], [378, 250], [378, 306], [262, 306]], "#5a4a3a", 5);
};
