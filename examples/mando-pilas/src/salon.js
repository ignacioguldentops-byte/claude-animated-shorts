// "El mando": a living room at night, packed with colourful things - a raspberry sofa, a window on the town, a wall clock,
// a floor lamp, a plant, a coffee table with a mug and popcorn - and the props of the story: the golden remote and the cat.
// World units: the floor line is GY. Props are shaded with gradients ("real" objects); the room uses thin soft lines.
// A light pass (light.js) darkens everything that no light reaches.
import { ctx, S, P, ell, rr, fill, stroke, line, withT, clipTo, lerp, clamp, ramp, ease, TAU, alpha, mix, rng, hash, vgrad, rgrad } from "./eng.js";
import { K, LW } from "./man.js";

export const GY = 900;
export const SEAT = 640;                                  // top of the seat cushions
const SOFT = "#2a1440";
const lerpC = (a, b, u) => mix(a, b, clamp(u));
const hgrad = (x0, x1, stops) => { const g = ctx.createLinearGradient(x0, 0, x1, 0); stops.forEach(([t, c]) => g.addColorStop(t, c)); return g; };

// ---------- the room ----------
// o: {t, day (0 night .. 1 noon; FF flicks it), grow (0..1 the plant grows while time runs), web (0..1 cobwebs), clock (angle of the minute hand), hour}
export const room = (o = {}) => {
  const t = o.t ?? 0, dy = o.day ?? 0;
  // upper wall: teal with a mustard and coral retro print
  ctx.fillStyle = vgrad(-1700, 560, [[0, "#0f8f8a"], [1, "#22c2b4"]]); ctx.fillRect(-1800, -1800, 3600, 2380);
  for (let y = -1660, j = 0; y < 560; y += 110, j++) for (let x = -1760, i = 0; x < 1800; x += 110, i++) { const ox = (j & 1) * 55;
    withT(x + ox, y, 0, 1, 1, () => { ell(0, 0, 22, 22); fill(alpha("#ffd23f", 0.42)); ell(0, 0, 12, 12); fill(alpha("#ff6f61", 0.55)); [0, 1, 2, 3].forEach((k) => { const a = k * TAU / 4 + TAU / 8; ell(Math.cos(a) * 36, Math.sin(a) * 36, 9, 4, a); fill(alpha("#e9fffb", 0.35)); }); }); }
  // dado rail and the lower wall: raspberry panels
  const TY = 560; ctx.fillStyle = vgrad(TY, GY, [[0, "#c2266b"], [1, "#8e1450"]]); ctx.fillRect(-1800, TY, 3600, GY - TY);
  for (let x = -1760; x < 1800; x += 260) { rr(x + 20, TY + 40, 220, GY - TY - 70, 10); stroke(alpha("#ff8fc0", 0.55), 4); rr(x + 30, TY + 50, 200, GY - TY - 90, 8); stroke(alpha("#5a0a34", 0.4), 3); }
  rr(-1800, TY - 18, 3600, 24, 4); ctx.fillStyle = vgrad(TY - 18, TY + 6, [[0, "#fff3c4"], [1, "#d99a1c"]]); ctx.fill(); line(-1800, TY + 6, 1800, TY + 6, alpha(SOFT, 0.5), 3);
  // floor: warm boards and a patterned rug
  ctx.fillStyle = vgrad(GY, GY + 800, [[0, "#b8642a"], [1, "#7a3a14"]]); ctx.fillRect(-1800, GY, 3600, 1400);
  let y = GY, h = 30; for (let r = 0; r < 12; r++) { line(-1800, y, 1800, y, alpha("#5a2a0a", 0.5), 3); for (let x = -1800 + (r % 2) * 150; x < 1800; x += 300) line(x, y, x, y + h, alpha("#5a2a0a", 0.4), 3); y += h; h *= 1.3; }
  withT(0, GY + 120, 0, 1, 1, () => { ell(0, 0, 900, 120); fill("#ffb703"); ell(0, 0, 840, 104); fill("#3a86ff"); ell(0, 0, 760, 86); fill("#ff4f8b"); ell(0, 0, 640, 66); fill("#ffd23f");
    for (let i = 0; i < 18; i++) { const a = i * TAU / 18; ell(Math.cos(a) * 700, Math.sin(a) * 78, 22, 8); fill("#ffffff"); } ell(0, 0, 900, 120); stroke(alpha(SOFT, 0.5), 4); });
  ctx.fillStyle = vgrad(GY, GY + 100, [[0, alpha("#2a1440", 0.5)], [1, alpha("#2a1440", 0)]]); ctx.fillRect(-1800, GY, 3600, 100);
  line(-1800, GY, 1800, GY, alpha(SOFT, 0.7), 4);
  const show = o.show ?? (() => true);
  window_(WIN[0], WIN[1], dy, t, o.night ?? 0);
  FR.forEach((fr, i) => { if (show("fr" + i)) frame1(...fr); }); if (show("clock")) clock(CLOCK[0], CLOCK[1], o.clock ?? 0, o.hour ?? 0);
  if (show("shelf")) shelf(-1150, 260, t); plant(1060, GY, t, o.grow ?? 0); floorLamp(720, GY, o.lampOn ?? 1);
  if (o.web) cobweb(-1800 + 0, -500, o.web);
};

// ---------- the window: the town at night; o.day flicks it to day while time runs ----------
const STARS = (() => { const r = rng(4), o = []; for (let i = 0; i < 40; i++) o.push([r() * 300 - 150, r() * 330 - 180, 1.5 + r() * 2.4, r() * 9]); return o; })();
export const window_ = (x, y, dn, t) => withT(x, y, 0, 1, 1, () => {
  const w = 170, h = 220, glass = () => rr(-w, -h, w * 2, h * 2, 8);
  rr(-w - 30, -h - 30, w * 2 + 60, h * 2 + 60, 14); ctx.fillStyle = vgrad(-h, h, [[0, "#fffaf0"], [1, "#e7d6c0"]]); ctx.fill(); rr(-w - 30, -h - 30, w * 2 + 60, h * 2 + 60, 14); stroke(alpha(SOFT, 0.7), 4);
  clipTo(glass, () => {
    ctx.fillStyle = vgrad(-h, h, [[0, lerpC("#0b0f3a", "#3aa0ff", dn)], [0.6, lerpC("#2a1d78", "#9fe0ff", dn)], [1, lerpC("#5a2a8c", "#ffe9a8", dn)]]); ctx.fillRect(-w, -h, w * 2, h * 2);
    STARS.forEach(([sx, sy, r, ph]) => { ell(sx, sy, r, r); fill(alpha("#ffffff", (1 - dn * 1.6) * (0.6 + 0.4 * Math.sin(t * 2 + ph)))); });
    if (dn < 0.6) { ell(70, -110, 44, 44); fill(alpha("#fff4c2", 1 - dn * 1.6)); ell(84, -118, 38, 38); fill(lerpC("#0b0f3a", "#3aa0ff", dn)); }
    if (dn > 0.3) { ctx.globalAlpha = ramp(dn, 0.3, 0.8); ell(-60, -120, 50, 50); fill("#fff1a8"); ctx.fillStyle = rgrad(-60, -120, 20, 200, [[0, alpha("#fff3a0", 0.8)], [1, alpha("#fff3a0", 0)]]); ell(-60, -120, 200, 200); ctx.fill(); ctx.globalAlpha = 1; }
    P([[-w, h], [-w, 110], [-110, 110], [-110, 60], [-40, 60], [-40, 130], [30, 130], [30, 82], [110, 82], [110, 120], [w, 120], [w, h]]); fill(lerpC("#1a1240", "#e86a8a", dn));
    [[-90, 80], [-70, 80], [-90, 100], [60, 98], [80, 98], [-20, 145]].forEach(([wx, wy], i) => { rr(wx, wy, 12, 14, 2); fill(alpha("#ffd86b", (0.9 - dn) * (0.7 + 0.3 * Math.sin(t + i)))); });
    ctx.beginPath(); ctx.moveTo(-w, -h); ctx.lineTo(-w + 120, -h); ctx.lineTo(-w, -h + 160); ctx.closePath(); fill(alpha("#ffffff", 0.12));
  });
  line(0, -h, 0, h, "#fffaf0", 14); line(-w, 0, w, 0, "#fffaf0", 14); glass(); stroke(alpha(SOFT, 0.75), 5);
  [-1, 1].forEach((sd) => { const cx = sd * (w + 24), shp = () => S([[cx - sd * 10, -h - 46], [cx + sd * 42, -h - 46], [cx + sd * 52, -40], [cx + sd * 28, 40], [cx + sd * 50, h + 70], [cx - sd * 24, h + 70], [cx - sd * 4, 40], [cx - sd * 20, -40]], true, 0.4);
    shp(); ctx.fillStyle = vgrad(-h, h, [[0, "#ff9f1c"], [1, "#e85d04"]]); ctx.fill();
    clipTo(shp, () => { for (let k = -h - 40; k < h + 70; k += 40) for (let q = -24; q < 60; q += 30) { ell(cx + sd * q, k + ((q / 36) & 1) * 20, 7, 7); fill(alpha("#fff3c4", 0.7)); } });
    shp(); stroke(alpha(SOFT, 0.7), 4); });
  rr(-w - 80, -h - 60, w * 2 + 160, 14, 7); fill("#8a5a2b");
});

// ---------- picture frames, wall clock, shelf, plant, lamp ----------
// [x, y, w, h, colour, picture]; two above the sofa where the medium shots see them whole, one on the right wall
export const FR = [[-330, 30, 100, 130, "#ffd23f", 0], [-200, 45, 84, 84, "#3a86ff", 2], [330, 150, 120, 120, "#ff4f8b", 1]];
export const WIN = [-760, 60];
const frame1 = (fx, fy, w, h, c, k) => {
  rr(fx - w / 2 - 14, fy - h / 2 - 14, w + 28, h + 28, 6); ctx.fillStyle = vgrad(fy - h / 2 - 14, fy + h / 2 + 14, [[0, mix(c, "#ffffff", 0.3)], [1, c]]); ctx.fill(); rr(fx - w / 2 - 14, fy - h / 2 - 14, w + 28, h + 28, 6); stroke(alpha(SOFT, 0.7), 4);
  rr(fx - w / 2, fy - h / 2, w, h, 3); ctx.fillStyle = vgrad(fy - h / 2, fy + h / 2, [[0, ["#7fd8ff", "#ffe08a", "#c8f7c5"][k]], [1, ["#2fa8ff", "#ff9f1c", "#3ddc84"][k]]]); ctx.fill();
  clipTo(() => rr(fx - w / 2, fy - h / 2, w, h, 3), () => {
    if (k === 0) { P([[fx - w / 2, fy + h / 2], [fx - w * 0.2, fy - h * 0.05], [fx + w * 0.05, fy + h * 0.15], [fx + w * 0.27, fy - h * 0.15], [fx + w / 2, fy + h / 2]]); fill("#2a6f97"); ell(fx + w * 0.22, fy - h * 0.3, 14, 14); fill("#fff3a0"); }
    if (k === 1) { ell(fx, fy + 22, 30, 36); fill("#ff6f61"); ell(fx, fy - 24, 22, 22); fill("#ffd6b0"); }
    if (k === 2) for (let i = 0; i < 3; i++) { ell(fx - 22 + i * 22, fy + 6, 10, 10); fill(["#ff4f8b", "#ffd23f", "#9b5bff"][i]); }
  });
  rr(fx - w / 2, fy - h / 2, w, h, 3); stroke(alpha(SOFT, 0.6), 3);
};
// world boxes of the small things on the wall [x0, y0, x1, y1], so a shot can leave out one it would only show in part
export const DECOR = Object.fromEntries([...FR.map(([x, y, w, h], i) => ["fr" + i, [x - w / 2 - 14, y - h / 2 - 14, x + w / 2 + 14, y + h / 2 + 14]]), ["clock", [200 - 98, -60 - 98, 200 + 98, -60 + 98]], ["bowl", [125, 860, 315, 960]], ["mags", [-365, 910, -150, 980]], ["shelf", [-1322, 120, -978, 284]]]);
// the clock: a ticking minute hand, an hour hand; when time runs (FF) both spin
export const CLOCK = [200, -60];
const clock = (x, y, a, hr) => withT(x, y, 0, 1, 1, () => {
  ell(0, 0, 96, 96); ctx.fillStyle = vgrad(-96, 96, [[0, "#fff1a8"], [0.5, "#e8b23a"], [1, "#8a5a0b"]]); ctx.fill(); ell(0, 0, 96, 96); stroke("#4a2a06", 5);
  ell(0, 0, 78, 78); ctx.fillStyle = rgrad(-20, -20, 4, 100, [[0, "#ffffff"], [1, "#f1e6d0"]]); ctx.fill(); ell(0, 0, 78, 78); stroke(alpha("#4a2a06", 0.7), 3);
  for (let i = 0; i < 12; i++) { const b = i * TAU / 12; line(Math.cos(b) * 62, Math.sin(b) * 62, Math.cos(b) * (i % 3 ? 70 : 74), Math.sin(b) * (i % 3 ? 70 : 74), "#2a1440", i % 3 ? 4 : 7); }
  line(0, 0, Math.cos(hr - Math.PI / 2) * 38, Math.sin(hr - Math.PI / 2) * 38, "#2a1440", 9); line(0, 0, Math.cos(a - Math.PI / 2) * 60, Math.sin(a - Math.PI / 2) * 60, "#e63946", 6);
  ell(0, 0, 8, 8); fill("#2a1440");
});
const shelf = (x, y, t) => withT(x, y, 0, 1, 1, () => {
  rr(-170, 0, 340, 22, 5); ctx.fillStyle = vgrad(0, 22, [[0, "#d39a5c"], [1, "#8a5a2b"]]); ctx.fill(); rr(-170, 0, 340, 22, 5); stroke(alpha(SOFT, 0.7), 3.5);
  [[-140, 120, 30, "#ff4f8b"], [-108, 140, 26, "#ffd23f"], [-80, 110, 34, "#3a86ff"], [-46, 132, 22, "#3ddc84"], [-22, 100, 28, "#9b5bff"]].forEach(([bx, h, w, c]) => { rr(bx - w / 2, -h, w, h, 3); ctx.fillStyle = hgrad(bx - w / 2, bx + w / 2, [[0, mix(c, "#000000", 0.25)], [0.4, mix(c, "#ffffff", 0.25)], [1, mix(c, "#000000", 0.35)]]); ctx.fill(); rr(bx - w / 2, -h, w, h, 3); stroke(alpha(SOFT, 0.7), 3); line(bx - w * 0.3, -h + 20, bx + w * 0.3, -h + 20, alpha("#ffffff", 0.6), 3); });
  withT(80, 0, 0, 1, 1, () => { P([[-40, 0], [-30, -70], [30, -70], [40, 0]]); ctx.fillStyle = vgrad(-70, 0, [[0, "#7df9ff"], [1, "#1f8fd1"]]); ctx.fill(); P([[-40, 0], [-30, -70], [30, -70], [40, 0]]); stroke(alpha(SOFT, 0.7), 3.5); ell(0, -96, 30, 30); fill("#ffd23f"); ell(0, -96, 30, 30); stroke(alpha(SOFT, 0.7), 3.5); });
});
const plant = (x, y, t, grow) => withT(x, y, 0, 1, 1, () => {
  const g = 1 + grow * 1.6;
  for (let i = 0; i < 11; i++) { const a = -Math.PI / 2 + (i - 5) * 0.27 + Math.sin(t * 1.2 + i) * 0.03, L = (170 + (i % 3) * 50) * g, ex = Math.cos(a) * L, ey = -150 + Math.sin(a) * L * 0.85;
    ctx.beginPath(); ctx.moveTo(0, -150); ctx.quadraticCurveTo(ex * 0.4, -150 + Math.sin(a) * L * 0.6, ex, ey); stroke("#1f7a4a", 8);
    withT(ex, ey, a + Math.PI / 2, g * 0.9 + 0.1, g * 0.9 + 0.1, () => { S([[0, 0], [-34, -40], [0, -110], [34, -40]], true, 0.6); ctx.fillStyle = hgrad(-34, 34, [[0, "#1f9e5a"], [0.5, "#5be38f"], [1, "#167a45"]]); ctx.fill(); S([[0, 0], [-34, -40], [0, -110], [34, -40]], true, 0.6); stroke(alpha("#0d4a2a", 0.8), 3); line(0, 0, 0, -100, alpha("#0d4a2a", 0.6), 2.5); }); }
  P([[-80, -150], [80, -150], [60, 0], [-60, 0]]); ctx.fillStyle = hgrad(-80, 80, [[0, "#c2410c"], [0.4, "#ffb36b"], [1, "#9a3412"]]); ctx.fill(); P([[-80, -150], [80, -150], [60, 0], [-60, 0]]); stroke(alpha(SOFT, 0.7), 4);
  for (let k = 0; k < 3; k++) line(-70 + k * 4, -110 + k * 36, 70 - k * 4, -110 + k * 36, alpha("#fff3c4", 0.6), 5);
  rr(-90, -168, 180, 22, 6); fill("#ffb36b"); rr(-90, -168, 180, 22, 6); stroke(alpha(SOFT, 0.7), 3.5);
});
export const LAMPXY = [720, GY - 640];
const floorLamp = (x, y, on) => withT(x, y, 0, 1, 1, () => {
  ell(0, -6, 90, 16); fill("#2a1440"); line(0, -10, 0, -600, "#3a2a1a", 12); line(0, -10, 0, -600, alpha("#ffd9a0", 0.4), 4);
  P([[-130, -560], [130, -560], [80, -720], [-80, -720]]); ctx.fillStyle = vgrad(-720, -560, [[0, mix("#a8325a", "#ffd23f", on)], [1, mix("#7a1f3a", "#ff8a3d", on)]]); ctx.fill();
  clipTo(() => P([[-130, -560], [130, -560], [80, -720], [-80, -720]]), () => { for (let i = -120; i < 140; i += 40) line(i, -560, i * 0.62, -720, alpha("#ffffff", 0.18), 6); });
  P([[-130, -560], [130, -560], [80, -720], [-80, -720]]); stroke(alpha(SOFT, 0.8), 4);
  for (let i = 0; i < 9; i++) { ell(-120 + i * 30, -552, 8, 8); fill("#ff4f8b"); }
});
export const lampGlow = (on = 1) => { if (on <= 0) return; const [x, y] = LAMPXY; ctx.fillStyle = rgrad(x, y + 40, 10, 330, [[0, alpha("#fff4c2", 0.6 * on)], [0.3, alpha("#ffd36b", 0.25 * on)], [1, alpha("#ffb347", 0)]]); ell(x, y + 40, 330, 330); ctx.fill(); };
const cobweb = (x, y, a) => { ctx.globalAlpha = a; withT(x, y, 0, 1, 1, () => { for (let i = 0; i < 6; i++) { const b = i * 0.3; line(0, 0, Math.cos(b) * 420, Math.sin(b) * 420, alpha("#ffffff", 0.7), 3); } for (let r = 80; r < 420; r += 70) { ctx.beginPath(); for (let i = 0; i < 6; i++) { const b = i * 0.3, px = Math.cos(b) * r, py = Math.sin(b) * r; i ? ctx.quadraticCurveTo(Math.cos(b - 0.15) * r * 0.86, Math.sin(b - 0.15) * r * 0.86, px, py) : ctx.moveTo(px, py); } stroke(alpha("#ffffff", 0.6), 2.5); } }); ctx.globalAlpha = 1; };

// ---------- the sofa: drawn in two parts so a man can sit in it (back, then him, then the front of the seat) ----------
export const SOFA = { x0: -470, x1: 470 };
export const sofaBack = () => {
  const { x0, x1 } = SOFA;
  rr(x0, 330, x1 - x0, 360, 60); ctx.fillStyle = vgrad(330, 690, [[0, "#ff4f8b"], [1, "#b0124f"]]); ctx.fill(); rr(x0, 330, x1 - x0, 360, 60); stroke(alpha(SOFT, 0.8), 5);
  [-1, 1].forEach((sd, i) => { const cx = sd * 205; rr(cx - 200, 370, 400, 290, 50); ctx.fillStyle = vgrad(370, 660, [[0, "#ff74a4"], [1, "#d61f66"]]); ctx.fill(); rr(cx - 200, 370, 400, 290, 50); stroke(alpha(SOFT, 0.6), 4);
    for (let k = 0; k < 3; k++) { ell(cx - 100 + k * 100, 470, 7, 7); fill("#8e1450"); } });
  // a striped throw over the left back
  S([[x0 + 30, 360], [x0 + 230, 340], [x0 + 260, 560], [x0 + 30, 600]], true, 0.3); fill("#ffd23f"); clipTo(() => S([[x0 + 30, 360], [x0 + 230, 340], [x0 + 260, 560], [x0 + 30, 600]], true, 0.3), () => { for (let k = 0; k < 8; k++) { ctx.beginPath(); ctx.rect(x0 + k * 40, 300, 16, 340); fill(alpha(["#3a86ff", "#ff6f61"][k % 2], 0.85)); } }); S([[x0 + 30, 360], [x0 + 230, 340], [x0 + 260, 560], [x0 + 30, 600]], true, 0.3); stroke(alpha(SOFT, 0.6), 4);
  // a cushion on the right
  withT(250, 560, 0.18, 1, 1, () => { rr(-80, -80, 160, 150, 40); ctx.fillStyle = rgrad(-20, -30, 10, 140, [[0, "#7df9ff"], [1, "#1f8fd1"]]); ctx.fill(); rr(-80, -80, 160, 150, 40); stroke(alpha(SOFT, 0.7), 4); ell(0, -5, 26, 26); fill("#ffd23f"); ell(0, -5, 26, 26); stroke(alpha(SOFT, 0.5), 3); });
};
export const sofaFront = () => {
  const { x0, x1 } = SOFA;
  rr(x0 + 70, SEAT - 30, x1 - x0 - 140, 120, 30); ctx.fillStyle = vgrad(SEAT - 30, SEAT + 90, [[0, "#ff74a4"], [1, "#c2185b"]]); ctx.fill(); rr(x0 + 70, SEAT - 30, x1 - x0 - 140, 120, 30); stroke(alpha(SOFT, 0.7), 4);
  line(0, SEAT - 24, 0, SEAT + 84, alpha(SOFT, 0.45), 4);
  rr(x0 + 40, SEAT + 70, x1 - x0 - 80, 140, 24); ctx.fillStyle = vgrad(SEAT + 70, SEAT + 210, [[0, "#d61f66"], [1, "#7a0c3a"]]); ctx.fill(); rr(x0 + 40, SEAT + 70, x1 - x0 - 80, 140, 24); stroke(alpha(SOFT, 0.7), 4);
  for (let k = 0; k < 14; k++) { ell(x0 + 70 + k * 62, SEAT + 200, 10, 10); fill("#ffd23f"); }
  [x0, x1 - 110].forEach((ax) => { rr(ax, 500, 110, 360, 44); ctx.fillStyle = hgrad(ax, ax + 110, [[0, "#b0124f"], [0.45, "#ff5c95"], [1, "#a0104a"]]); ctx.fill(); rr(ax, 500, 110, 360, 44); stroke(alpha(SOFT, 0.8), 5); });
  [x0 + 50, x1 - 50].forEach((lx) => { P([[lx - 18, 860], [lx + 18, 860], [lx + 10, GY + 6], [lx - 10, GY + 6]]); fill("#5a2a0a"); });
};
export const ARM_R = [SOFA.x1 - 55, 500];                 // top of the right armrest (the cat's seat)

// ---------- the coffee table in the foreground, with the mug and the popcorn ----------
export const TABLE = { y: 930 };
export const coffeeTable = (o = {}) => withT(0, TABLE.y, 0, 1, 1, () => {
  P([[-420, 0], [420, 0], [470, 60], [-470, 60]]); ctx.fillStyle = vgrad(0, 60, [[0, "#ffcf8a"], [1, "#c97a2a"]]); ctx.fill(); P([[-420, 0], [420, 0], [470, 60], [-470, 60]]); stroke(alpha(SOFT, 0.7), 4);
  rr(-470, 60, 940, 30, 6); fill("#8a4a14"); rr(-470, 60, 940, 30, 6); stroke(alpha(SOFT, 0.7), 4);
  [-420, 420].forEach((lx) => { rr(lx - 16, 90, 32, 220, 8); fill("#7a3a14"); });
  // magazines
  if (o.mags !== false) withT(-260, 20, -0.08, 1, 1, () => { rr(-90, -14, 180, 26, 4); fill("#3a86ff"); rr(-80, -26, 170, 18, 4); fill("#ffd23f"); rr(-80, -26, 170, 18, 4); stroke(alpha(SOFT, 0.6), 3); });
  if (o.bowl !== false) bowl(220, 14, o.t ?? 0, o.pop ?? 0);
});
const POP = (() => { const r = rng(9), o = []; for (let i = 0; i < 22; i++) o.push([r() * 150 - 75, -r() * 50 - 10, 9 + r() * 6, r() * TAU]); return o; })();
const bowl = (x, y, t, pop) => withT(x, y, 0, 1, 1, () => {
  POP.forEach(([px, py, r, a]) => withT(px, py, a, 1, 1, () => { S([[-r, 0], [-r * 0.5, -r], [r * 0.4, -r * 0.9], [r, 0], [r * 0.3, r * 0.8], [-r * 0.6, r * 0.7]], true, 0.7); fill("#fff7e0"); S([[-r, 0], [-r * 0.5, -r], [r * 0.4, -r * 0.9], [r, 0], [r * 0.3, r * 0.8], [-r * 0.6, r * 0.7]], true, 0.7); stroke(alpha("#c98a16", 0.8), 2); }));
  P([[-110, -16], [110, -16], [80, 40], [-80, 40]]); ctx.fillStyle = hgrad(-110, 110, [[0, "#c1121f"], [0.4, "#ff6b6b"], [1, "#9d0208"]]); ctx.fill();
  clipTo(() => P([[-110, -16], [110, -16], [80, 40], [-80, 40]]), () => { for (let k = -100; k < 120; k += 44) { ctx.beginPath(); ctx.rect(k, -20, 20, 70); fill(alpha("#ffffff", 0.85)); } });
  P([[-110, -16], [110, -16], [80, 40], [-80, 40]]); stroke(alpha(SOFT, 0.8), 4);
});
// popcorn pieces flying (the cat knocks the bowl): pieces at [x, y] with a spin
export const popcorn = (x, y, r, a) => withT(x, y, a, 1, 1, () => { S([[-r, 0], [-r * 0.5, -r], [r * 0.4, -r * 0.9], [r, 0], [r * 0.3, r * 0.8], [-r * 0.6, r * 0.7]], true, 0.7); fill("#fff7e0"); S([[-r, 0], [-r * 0.5, -r], [r * 0.4, -r * 0.9], [r, 0], [r * 0.3, r * 0.8], [-r * 0.6, r * 0.7]], true, 0.7); stroke(alpha("#c98a16", 0.8), 2.5); });

// the mug, in a hand or on the table. o: {tilt, fill (0..1 coffee level), steam (0..1), t}
export const mug = (x, y, k, o = {}) => withT(x, y, o.tilt ?? 0, k, k, () => {
  ctx.beginPath(); ctx.arc(44, -8, 22, -Math.PI / 2, Math.PI / 2); stroke("#000000", 17); ctx.beginPath(); ctx.arc(44, -8, 22, -Math.PI / 2, Math.PI / 2); stroke("#ffd23f", 8);
  rr(-42, -48, 84, 92, [6, 6, 18, 18]); ctx.fillStyle = hgrad(-42, 42, [[0, "#e09a00"], [0.35, "#fff1a8"], [1, "#c27a00"]]); ctx.fill();
  clipTo(() => rr(-42, -48, 84, 92, [6, 6, 18, 18]), () => { ell(-6, 0, 16, 16); fill("#ff4f8b"); ell(14, -8, 10, 10); fill("#ff4f8b"); ell(-14, 18, 8, 8); fill("#3a86ff"); });
  rr(-42, -48, 84, 92, [6, 6, 18, 18]); stroke("#000000", 6);
  ell(0, -48, 42, 10); fill("#5a2a0a"); if ((o.fill ?? 1) > 0.05) { ell(0, -46, 36, 7); fill("#3a1a06"); ell(-10, -48, 10, 3); fill(alpha("#d9a066", 0.7)); } ell(0, -48, 42, 10); stroke("#000000", 5);
  if (o.steam) for (let i = 0; i < 3; i++) { const u = ((o.t ?? 0) * 0.6 + i / 3) % 1, sx = -18 + i * 18; ctx.beginPath(); ctx.moveTo(sx, -60 - u * 20); ctx.bezierCurveTo(sx + 14, -80 - u * 40, sx - 14, -100 - u * 50, sx + 4, -130 - u * 70); stroke(alpha("#ffffff", (o.frozen ? 0.55 : 0.5 * (1 - u)) * o.steam), 6); }
});
// spilled coffee: a stream from the cup's lip to a splash point; u is how far the coffee has got (rewind runs it backwards)
export const coffee = (from, to, u, t) => {
  if (u <= 0.01) return; const n = 16, L = [], R = [];
  const at = (v) => [lerp(from[0], to[0], v) + Math.sin(v * 9 + t * 6) * 6 * v, lerp(from[1], to[1], v * v) - Math.sin(v * Math.PI) * 70];
  for (let i = 0; i <= n; i++) { const v = i / n * u, p = at(v), q2 = at(Math.min(1, v + 0.01)), dx = q2[0] - p[0], dy = q2[1] - p[1], d = Math.hypot(dx, dy) || 1, w = 16 * (1 - v * 0.55) + 4 * Math.sin(v * 14 + t * 9);
    L.push([p[0] - dy / d * w, p[1] + dx / d * w]); R.push([p[0] + dy / d * w, p[1] - dx / d * w]); }
  const rib = () => S([...L, ...R.reverse()], true, 0.4); R.reverse();
  rib(); ctx.fillStyle = vgrad(from[1] - 80, to[1], [[0, "#8a4a1a"], [1, "#4a220a"]]); ctx.fill(); rib(); stroke("#000000", 4.5);
  S(L.slice(1, -1).map(([x, y], i) => [x + (R[i + 1][0] - x) * 0.3, y + (R[i + 1][1] - y) * 0.3]), false, 0.5); stroke(alpha("#e8b27a", 0.75), 4);
  for (let i = 0; i < 7; i++) { const v = clamp((i + 0.5) / 7 * u + 0.04 * Math.sin(i * 5 + t * 4)), p = at(v), ox = Math.sin(i * 3.1 + t * 3) * 34, oy = Math.cos(i * 2.2 + t * 2) * 24, r = 7 + (i % 3) * 3;
    S([[p[0] + ox, p[1] + oy - r * 1.4], [p[0] + ox + r, p[1] + oy], [p[0] + ox, p[1] + oy + r], [p[0] + ox - r, p[1] + oy]], true, 0.7); fill("#6b3410"); stroke("#000000", 3.5); ell(p[0] + ox - r * 0.3, p[1] + oy - r * 0.3, r * 0.3, r * 0.25); fill(alpha("#f3c58f", 0.8)); }
  if (u > 0.92) { const k = ramp(u, 0.92, 1), [x, y] = to; S([[x - 90 * k, y], [x - 60 * k, y - 16 * k], [x - 20 * k, y - 10 * k], [x + 20 * k, y - 18 * k], [x + 80 * k, y - 4], [x + 60 * k, y + 12 * k], [x, y + 16 * k], [x - 60 * k, y + 12 * k]], true, 0.5); fill("#5a2a0a"); stroke("#000000", 4); ell(x - 20 * k, y - 4, 26 * k, 5 * k); fill(alpha("#e8b27a", 0.6)); }
};

// ---------- the golden remote ----------
// o: {press: "pause"|"rew"|"ff"|null, p (0..1 press depth), glow (0..1), dead (0..1 battery gone), lowBat (blink), t}
export const remote = (x, y, a, k, o = {}) => withT(x, y, a, k, k, () => {
  const dead = o.dead ?? 0, t = o.t ?? 0;
  if ((o.glow ?? 0) > 0 && dead < 1) { ctx.fillStyle = rgrad(0, 0, 20, 260, [[0, alpha("#fff3a0", 0.55 * o.glow * (1 - dead))], [1, alpha("#ffd23f", 0)]]); ell(0, 0, 260, 260); ctx.fill(); }
  rr(-52, -170, 104, 340, 44); ctx.fillStyle = hgrad(-52, 52, [[0, "#8a5a0b"], [0.25, "#fff1a8"], [0.5, "#e8b23a"], [0.8, "#fff3c4"], [1, "#a8740f"]]); ctx.fill(); rr(-52, -170, 104, 340, 44); stroke("#000000", 8);
  rr(-36, -150, 72, 30, 12); fill("#1b1b2a"); ell(-18, -135, 7, 7);                       // the battery light
  const lb = o.lowBat ? (Math.sin(t * 22) > 0 ? 1 : 0.15) : 0; fill(dead >= 1 ? "#3a1a1a" : lb ? mix("#ff2a2a", "#ff9090", lb) : "#3ddc84");
  [0, 1, 2].forEach((i) => { rr(0 + i * 10 - 2, -142, 7, 14, 2); fill(dead >= 1 ? "#333" : lb ? "#ff2a2a" : "#3ddc84"); });
  const BTN = [["pause", -70, "#3a86ff"], ["rew", 10, "#ff9f1c"], ["ff", 90, "#3ddc84"]];
  BTN.forEach(([id, by, c]) => { const pr = o.press === id ? (o.p ?? 0) : 0, col = dead ? mix(c, "#4a4a5a", dead) : c;
    ell(0, by + 6, 38, 34); fill("#000000"); ell(0, by + pr * 6, 36, 32); ctx.fillStyle = rgrad(-10, by - 10 + pr * 6, 4, 50, [[0, mix(col, "#ffffff", 0.5)], [1, col]]); ctx.fill(); ell(0, by + pr * 6, 36, 32); stroke("#000000", 5);
    const yy = by + pr * 6; ctx.fillStyle = "#ffffff";
    if (id === "pause") { rr(-13, yy - 14, 9, 28, 2); ctx.fill(); rr(4, yy - 14, 9, 28, 2); ctx.fill(); }
    else { const d = id === "ff" ? 1 : -1; [-1, 1].forEach((j) => { P([[j * 9 - d * 9, yy - 13], [j * 9 + d * 10, yy], [j * 9 - d * 9, yy + 13]]); fill("#ffffff"); }); }
    if (o.press === id && dead < 1 && (o.glow ?? 0) > 0) { ell(0, yy, 36 + 20 * o.glow, 32 + 20 * o.glow); stroke(alpha("#ffffff", 0.6 * o.glow), 6); } });
  ctx.beginPath(); ctx.moveTo(-30, -160); ctx.lineTo(-10, -160); ctx.lineTo(-40, 100); ctx.closePath(); fill(alpha("#ffffff", 0.22));
});

// ---------- the cat: same construction as the man (one black line, round black eyes, flat colours with a darker tone) ----------
// q: {x, y, s, pose: "sit"|"leap"|"fall"|"head", face (-1..1), look, blink, mouth (0..1 open), tail (phase), fur (0..1 puffed)}
const CAT = { fur: "#ff9f1c", furD: "#e07000", belly: "#fff1d6", stripe: "#c25a00", nose: "#ff6fae" };
export const cat = (q) => withT(q.x, q.y, q.rot ?? 0, (q.flip ? -1 : 1) * (q.s ?? 1), q.s ?? 1, () => {
  const c = CAT, ps = q.pose ?? "sit", fur = q.fur ?? 0, f = (q.face ?? 0) * 18;
  const leg = (x0, y0, x1, y1) => { line(x0, y0, x1, y1, K, LW * 0.9); ell(x1, y1, 9, 7); fill(K); };
  // tail
  const tp = q.tail ?? 0; ctx.beginPath();
  if (ps === "leap" || ps === "fall") { ctx.moveTo(-95, 10); ctx.bezierCurveTo(-170, -10, -200, -80 + Math.sin(tp) * 10, -230, -60); }
  else { ctx.moveTo(-70, 70); ctx.bezierCurveTo(-150, 80, -150, -20 + Math.sin(tp) * 14, -110, -50 + Math.sin(tp) * 10); }
  stroke(K, 30 + fur * 14); ctx.beginPath();
  if (ps === "leap" || ps === "fall") { ctx.moveTo(-95, 10); ctx.bezierCurveTo(-170, -10, -200, -80 + Math.sin(tp) * 10, -230, -60); }
  else { ctx.moveTo(-70, 70); ctx.bezierCurveTo(-150, 80, -150, -20 + Math.sin(tp) * 14, -110, -50 + Math.sin(tp) * 10); }
  stroke(c.fur, 30 + fur * 14 - LW * 2 + 6);
  // body and legs
  if (ps === "leap" || ps === "fall") {
    const sp = ps === "leap" ? 1 : 0.6;
    leg(-60, 30, -120, 60 + 20 * sp); leg(-40, 30, -90, 90 * sp + 20); leg(60, 30, 130 * sp + 20, 40); leg(80, 24, 150 * sp + 10, -10);
    ell(0, 10, 110 + fur * 12, 56 + fur * 10); fill(c.fur); clipTo(() => ell(0, 10, 110 + fur * 12, 56 + fur * 10), () => { ell(10, 50, 90, 30); fill(c.belly); [-50, -15, 20].forEach((sx) => { P([[sx, -50], [sx + 22, -50], [sx + 12, -10]]); fill(c.stripe); }); });
    ell(0, 10, 110 + fur * 12, 56 + fur * 10); stroke(K, LW * 0.9);
  } else if (ps === "sit") {
    leg(-30, 80, -34, 118); leg(30, 80, 34, 118);
    ell(0, 60, 70, 66); fill(c.fur); clipTo(() => ell(0, 60, 70, 66), () => { ell(0, 80, 40, 56); fill(c.belly); [-60, 50].forEach((sx) => { P([[sx, 20], [sx + 20 * Math.sign(-sx), 30], [sx, 50]]); fill(c.stripe); }); }); ell(0, 60, 70, 66); stroke(K, LW * 0.9);
  }
  // head
  const hx = ps === "leap" || ps === "fall" ? 120 : 0, hy = ps === "leap" || ps === "fall" ? -40 : -30;
  withT(hx, hy, q.htilt ?? 0, 1, 1, () => {
    [-1, 1].forEach((sd) => { P([[sd * 34 + f * 0.4, -50], [sd * 62 + f * 0.6, -112 - fur * 16], [sd * 78 + f * 0.4, -26]]); fill(c.fur); P([[sd * 34 + f * 0.4, -50], [sd * 62 + f * 0.6, -112 - fur * 16], [sd * 78 + f * 0.4, -26]]); stroke(K, LW * 0.8); P([[sd * 46 + f * 0.4, -52], [sd * 60 + f * 0.6, -92], [sd * 68 + f * 0.4, -40]]); fill(c.nose); });
    ell(0, 0, 86, 70); fill(c.fur); clipTo(() => ell(0, 0, 86, 70), () => { ell(f, 50, 70, 40); fill(c.belly); [[-14, -70], [8, -70]].forEach(([sx, sy]) => { P([[sx + f * 0.5, sy], [sx + 12 + f * 0.5, sy], [sx + 6 + f * 0.5, sy + 34]]); fill(c.stripe); }); });
    ell(0, 0, 86, 70); stroke(K, LW * 0.9);
    const look = q.look ?? [0, 0], R = 12 * (q.eyeR ?? 1), bl = q.blink ?? 0;
    [-1, 1].forEach((sd) => { const ex = f + sd * 32 + look[0] * 5, ey = -6 + look[1] * 5; if (bl > 0.8) { ctx.beginPath(); ctx.moveTo(ex - 13, ey); ctx.quadraticCurveTo(ex, ey + 6, ex + 13, ey); stroke(K, 5); } else { ell(ex, ey, R, R * (1 - bl * 0.9)); fill(K); } });
    P([[f - 9, 18], [f + 9, 18], [f, 27]]); fill(c.nose); P([[f - 9, 18], [f + 9, 18], [f, 27]]); stroke(K, 3);
    const mo = q.mouth ?? 0; if (mo > 0.08) { ell(f, 40, 14, 16 * mo); fill(K); } else { ctx.beginPath(); ctx.moveTo(f - 16, 32); ctx.quadraticCurveTo(f - 8, 40, f, 30); ctx.quadraticCurveTo(f + 8, 40, f + 16, 32); stroke(K, 4); }
    [-1, 1].forEach((sd) => { for (let i = 0; i < 2; i++) line(f + sd * 40, 22 + i * 10, f + sd * (96 + fur * 10), 14 + i * 18, K, 3); });
  });
});
// a frozen-time sparkle and the ring that spreads from the remote
export const sparkle = (x, y, r, t = 0, col = "#fff6a8", edge = "#b8860b") => { const k = 0.6 + 0.4 * Math.sin(t * TAU); withT(x, y, t * 0.6, k, k, () => { const p = [[0, -r], [r * 0.2, -r * 0.2], [r, 0], [r * 0.2, r * 0.2], [0, r], [-r * 0.2, r * 0.2], [-r, 0], [-r * 0.2, -r * 0.2]]; S(p, true, 0.05); fill(col); S(p, true, 0.05); stroke(edge, Math.min(3, r * 0.08)); }); };
export const glow = (x, y, r, col, a = 1) => { ctx.fillStyle = rgrad(x, y, 0, r, [[0, alpha(col, 0.7 * a)], [0.35, alpha(col, 0.3 * a)], [1, alpha(col, 0)]]); ell(x, y, r, r); ctx.fill(); };

// ---------- the phone with a message from the boss ----------
export const phone = (x, y, k, o = {}) => {
  const t = o.t ?? 0, ring = o.ring ?? 0, bz = ring ? Math.sin(t * 90) * 4 * ring : 0, on = o.on ?? 1;
  withT(x + bz, y, ring ? Math.sin(t * 70) * 0.04 * ring : 0, k, k, () => {
    ctx.fillStyle = rgrad(0, 0, 60, 520, [[0, alpha("#bfefff", 0.45 * on)], [1, alpha("#bfefff", 0)]]); ell(0, 0, 520, 520); ctx.fill();
    rr(-150, -290, 300, 580, 42); ctx.fillStyle = vgrad(-290, 290, [[0, "#3a3a52"], [1, "#11111c"]]); ctx.fill(); rr(-150, -290, 300, 580, 42); stroke("#000000", 9);
    rr(-134, -270, 268, 540, 30); ctx.fillStyle = vgrad(-270, 270, [[0, mix("#10102a", "#3d7bff", on)], [0.55, mix("#10102a", "#9b5bff", on)], [1, mix("#10102a", "#ff6fae", on)]]); ctx.fill();
    if (on > 0.2) {
      // the boss: a round bald angry face in a bubble
      const pop = ease(clamp((o.msg ?? 1)));
      withT(-40, -90, 0, pop, pop, () => { ell(0, 0, 66, 66); fill("#ffe0c0"); ell(0, 0, 66, 66); stroke("#000000", 7); line(-36, -22, -12, -12, "#000000", 7); line(36, -22, 12, -12, "#000000", 7); ell(-24, 0, 8, 8); fill("#000000"); ell(24, 0, 8, 8); fill("#000000"); ctx.beginPath(); ctx.moveTo(-22, 34); ctx.quadraticCurveTo(0, 20, 22, 34); stroke("#000000", 7); ell(-62, 6, 12, 16); fill("#ffe0c0"); ell(62, 6, 12, 16); fill("#ffe0c0"); });
      withT(20, 70, 0, pop, pop, () => { rr(-110, -54, 220, 108, 26); fill("#ffffff"); P([[-110, 20], [-136, 50], [-90, 40]]); fill("#ffffff"); ctx.fillStyle = "#e63946"; ctx.font = "bold 84px Arial, sans-serif"; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText("7:00", 0, 4); });
      withT(70, -170, 0, pop, pop, () => { ell(0, 0, 34, 34); fill("#ff2a2a"); ctx.fillStyle = "#ffffff"; ctx.font = "bold 46px Arial, sans-serif"; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText("!", 0, 3); });
    }
    ell(0, -252, 34, 7); fill("#000000"); ctx.beginPath(); ctx.moveTo(-110, -250); ctx.lineTo(-40, -250); ctx.lineTo(-130, -110); ctx.closePath(); fill(alpha("#ffffff", 0.12));
    if (ring) for (let i = 0; i < 3; i++) { const u = ((t * 3 + i / 3) % 1); [-1, 1].forEach((sd) => { ctx.beginPath(); ctx.arc(0, -60, 200 + u * 160, sd < 0 ? Math.PI * 0.85 : -Math.PI * 0.15, sd < 0 ? Math.PI * 1.15 : Math.PI * 0.15); stroke(alpha("#ffffff", (1 - u) * ring), 10); }); }
  });
};
