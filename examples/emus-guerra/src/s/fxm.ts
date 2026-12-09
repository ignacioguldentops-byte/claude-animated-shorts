// Gag drawings of "La guerra de los emús": the drum-fed machine gun on its tripod (idle / firing / jammed), the wall telephone,
// the white flag, big numbers, the calendar page, the major's dream bubble, the shield with the emu, red dust, tracer dashes.
import { Pen, INK, rrect, P2, ellPts, curve } from "./toon";
import { emu } from "./fxe";
const txt = (p: Pen, s: string, x: number, y: number, px: number, col = INK, stroke = 0, rot = 0) => {
  const g = p.g; g.save(); g.translate(x, y); g.rotate(rot); g.font = `900 ${px}px Arial, sans-serif`; g.textAlign = "center"; g.textBaseline = "middle";
  if (stroke) { g.lineJoin = "round"; g.lineWidth = stroke; g.strokeStyle = INK; g.strokeText(s, 0, 0); } g.fillStyle = col; g.fillText(s, 0, 0); g.restore();
};
const hs = (k: number) => { const v = Math.sin(k * 77.3 + 5.1) * 43758.5453; return v - Math.floor(v); };

/** the machine gun on a tripod, side view, muzzle to the right, 760x420. state 0 idle, 1 firing (t flickers), 2 jammed */
export const fxGun = (p: Pen, state: number, t = 0) => {
  const OL = "#4a5040", DK = "#2e3228", WOOD = "#a0642e";
  // tripod legs
  p.line([[330, 250], [180, 410]], DK, 16); p.line([[330, 250], [420, 410]], DK, 16); p.line([[330, 250], [300, 410]], "#22261e", 14);
  // stock and grip
  p.poly([[60, 190], [190, 178], [200, 222], [70, 262], [48, 236]], WOOD, 9);
  p.poly([[200, 222], [228, 222], [222, 290], [196, 290]], WOOD, 8);
  // body, the fat cooling shroud with fins, the thin muzzle
  p.poly(rrect(180, 168, 330, 232, 14), OL, 9);
  p.poly(rrect(320, 160, 600, 240, 30), OL, 10);
  for (let k = 0; k < 9; k++) p.stroke([[345 + k * 28, 166], [345 + k * 28, 234]], 5, DK);
  p.stroke([[340, 182], [580, 182]], 6, "rgba(255,255,255,0.25)");
  p.poly(rrect(598, 186, 690, 214, 10), DK, 8);
  // the flat drum magazine on top
  p.poly(ellPts(255, 152, 105, 26), "#5c6248", 9); p.poly([[150, 152], [360, 152], [360, 140], [150, 140]], "#5c6248", 0); p.poly(ellPts(255, 140, 105, 26), "#6c7458", 9);
  for (let k = 0; k < 12; k++) { const a = (k / 12) * Math.PI * 2; p.stroke([[255 + 40 * Math.cos(a), 140 + 10 * Math.sin(a)], [255 + 96 * Math.cos(a), 140 + 24 * Math.sin(a)]], 3, DK); }
  p.ell(255, 140, 22, 7, DK, 5);
  if (state === 1) {      // muzzle flash and empty cases
    const k = Math.floor(t * 10) % 3, r = 70 + 20 * k, pts: P2[] = [];
    for (let i = 0; i < 16; i++) { const a = (i / 16) * Math.PI * 2, rr = i % 2 ? r * 0.45 : r * (0.8 + 0.3 * hs(i + k)); pts.push([700 + rr * Math.cos(a) * 1.3, 200 + rr * Math.sin(a) * 0.8]); }
    p.poly(pts, "#ffd23a", 8); p.poly(pts.map(([x, y]) => [700 + (x - 700) * 0.5, 200 + (y - 200) * 0.5] as P2), "#fff6c0", 0);
    for (let i = 0; i < 3; i++) { const x = 250 + 30 * i + 20 * k, y = 260 + 40 * ((i + k) % 3); p.poly(rrect(x, y, x + 12, y + 26, 4), "#e8b830", 4); }
  }
  if (state === 2) {      // jammed: a puff of smoke, a spring popping out, a bent muzzle drooping
    p.poly(rrect(600, 186, 650, 214, 8), DK, 8); p.line([[650, 200], [690, 230], [700, 270]], DK, 22);
    const sp: P2[] = []; for (let i = 0; i <= 40; i++) { const a = i * 0.9; sp.push([270 + 14 * Math.cos(a), 120 - i * 3.2 + 6 * Math.sin(a)]); } p.stroke(sp, 6, "#c8ccd0");
    for (let i = 0; i < 5; i++) { const x = 600 + 40 * i - 60, y = 110 - 18 * i; p.ell(x, y, 34 - 3 * i, 28 - 3 * i, "#e8e8ec", 5); }
  }
};
/** a wooden wall telephone with two bells, a crank and a horn mouthpiece, 300x460 */
export const fxPhone = (p: Pen, ring = 0) => {
  p.poly(rrect(50, 40, 250, 420, 18), "#a8642a", 10); p.poly(rrect(70, 60, 230, 160, 12), "#c07a3a", 7);
  for (const x of [105, 195]) { p.ell(x + ring * 6, 110, 34, 34, "#e8c050", 8); p.dot(x + ring * 6, 110, 6, INK); }
  p.line([[150, 210], [150, 280]], "#2a2420", 14); p.poly([[118, 272], [182, 272], [196, 316], [104, 316]], "#2a2420", 6);
  p.line([[250, 230], [292, 230], [292, 270]], "#2a2420", 10); p.ell(292, 284, 12, 16, "#e8c050", 5);
  p.poly(rrect(14, 250, 50, 330, 12), "#2a2420", 6);
  if (ring) for (const s of [-1, 1]) for (let k = 0; k < 3; k++) p.arc(150 + s * (130 + k * 18), 110, 20 + k * 16, 30 + k * 18, s > 0 ? -50 : 130, s > 0 ? 50 : 230, 7, "#ffd23a");
};
/** a white flag on a stick, waving (t), 360x420 */
export const fxFlag = (p: Pen, t: number) => {
  p.line([[60, 400], [60, 30]], "#8a5a30", 14); p.dot(60, 26, 14, "#ffd23a");
  const pts: P2[] = []; for (let i = 0; i <= 10; i++) { const x = 70 + 26 * i; pts.push([x, 50 + 16 * Math.sin(i * 0.7 + t * 6)]); }
  const bot = pts.map(([x, y]) => [x, y + 150 + 6 * Math.sin(x * 0.03 + t * 6)] as P2).reverse();
  p.poly([...pts, ...bot], "#ffffff", 9); for (let i = 2; i < 10; i += 3) p.stroke([[70 + 26 * i, 70], [80 + 26 * i, 180]], 4, "#d8dde6");
};
/** a big bold number with a coloured fill and ink outline (e.g. "20.000"), w x 300 */
export const fxBig = (p: Pen, s: string, w: number, col = "#ffd23a") => {
  txt(p, s, w / 2, 160, 210, "#00000044", 0); txt(p, s, w / 2 - 6, 150, 210, col, 26); txt(p, s, w / 2 - 6, 150, 210, col, 0);
};
/** a calendar page "NOVIEMBRE / 1932", 340x400 */
export const fxCal = (p: Pen, month: string, year: string) => {
  p.poly(rrect(20, 40, 320, 380, 24), "#fffdf6", 10); p.poly(rrect(20, 40, 320, 140, 24), "#e3262a", 10); p.poly([[20, 110], [320, 110], [320, 140], [20, 140]], "#e3262a", 0);
  for (const x of [90, 250]) p.ell(x, 40, 16, 16, "#c9c6cc", 7);
  txt(p, month, 170, 92, 40, "#ffffff", 0); txt(p, year, 170, 262, 120, "#1f63e6", 12);
};
/** the major's dream: a thought bubble with emus in slouch hats marching, 900x700; t marches them */
export const fxDream = (p: Pen, t: number) => {
  const g = p.g, bub: P2[] = [];
  for (let i = 0; i < 26; i++) { const a = (i / 26) * Math.PI * 2, r = 1 + 0.09 * (i % 2 ? 1 : -0.3); bub.push([450 + 400 * r * Math.cos(a), 290 + 250 * r * Math.sin(a)]); }
  p.poly(bub, "#fffaf0", 12);
  p.clip(bub, () => {
    g.fillStyle = "#ffe08a"; g.fillRect(0, 400, 900, 300);
    for (let k = 0; k < 4; k++) { g.save(); g.translate(130 + k * 170 + (t * 60) % 40, 150); g.scale(0.36, 0.36); emu(p, { mode: "walk", phase: t * 6 + k, hat: true, expr: "angry" }); g.restore(); }
  });
  p.poly(bub, null, 12);
  p.ell(170, 600, 46, 34, "#fffaf0", 10); p.ell(110, 670, 26, 20, "#fffaf0", 8);
};
/** a heraldic shield (not any real arms): gold rim, blue field, the emu standing proud, a red ribbon, 600x760 */
export const fxShield = (p: Pen) => {
  const sh: P2[] = [[60, 60], [540, 60], [540, 360], ...curve([540, 360], [520, 600], [300, 720], 10), ...curve([300, 720], [80, 600], [60, 360], 10)];
  p.poly(sh, "#ffcf1a", 14);
  const inner = sh.map(([x, y]) => [300 + (x - 300) * 0.86, 360 + (y - 360) * 0.88] as P2);
  p.poly(inner, "#1f63e6", 8);
  p.clip(inner, () => { const g = p.g; for (let k = 0; k < 6; k++) { const a = -Math.PI / 2 + (k - 2.5) * 0.35; p.poly([[300, 330], [300 + 600 * Math.cos(a - 0.08), 330 + 600 * Math.sin(a - 0.08)], [300 + 600 * Math.cos(a + 0.08), 330 + 600 * Math.sin(a + 0.08)]], "#3a7af0", 0); }
    g.save(); g.translate(130, 110); g.scale(0.5, 0.5); emu(p, { mode: "stand", expr: "smug", medal: true }); g.restore(); });
  const rib: P2[] = [[20, 640], [580, 640], [560, 700], [580, 760], [20, 760], [40, 700]];
  p.poly(rib, "#e3262a", 10);
  for (const [x, y] of [[120, 40], [300, 20], [480, 40]] as P2[]) { const st: P2[] = []; for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + (i * Math.PI) / 5, r = i % 2 ? 14 : 34; st.push([x + r * Math.cos(a), y + 10 + r * Math.sin(a)]); } p.poly(st, "#ffffff", 6); }
};
/** red dust puff (t 0..1 grows and fades), 300x260 */
export const fxDust = (p: Pen, t: number) => {
  const k = 1 - t, g = p.g; g.save(); g.globalAlpha = Math.min(1, 1.5 * k);
  for (let i = 0; i < 7; i++) {
    const a = ((160 + i * 47) * Math.PI) / 180, d = 30 + 80 * t, r = (32 + 16 * (i % 3)) * (1 - 0.4 * t), x = 150 + d * Math.cos(a), y = 170 + d * 0.5 * Math.sin(a) - 30 * t;
    p.ell(x, y + 5, r, r * 0.82, "#b8582c", 0); p.ell(x - 4, y, r * 0.92, r * 0.76, "#e0884a", 3);
  }
  g.restore();
};
/** tracer dashes flying right, 800x120 */
export const fxTracer = (p: Pen, t: number) => {
  for (let i = 0; i < 4; i++) { const x = ((i * 230 + t * 800) % 900) - 60; p.line([[x, 60 + (i % 2 ? 18 : -18)], [x + 90, 60 + (i % 2 ? 18 : -18)]], "#ffd23a", 10, false); p.dot(x + 92, 60 + (i % 2 ? 18 : -18), 8, "#fff6c0"); }
};
/** a feather drifting, 120x200 */
export const fxFeather = (p: Pen) => {
  p.poly([[60, 10], [90, 60], [80, 150], [60, 190], [40, 150], [30, 60]], "#5e4434", 6); p.stroke([[60, 30], [60, 195]], 4, "#2a1a10");
};
