// "El espejo": a small bathroom at night, packed with colourful things, and a mirror with a world behind it.
// World units: the floor line is GY; the mirror glass is GL. The props are shaded with gradients ("real" objects); the
// room uses thin soft lines. A light pass (light.js) darkens everything that no light reaches.
import { ctx, S, P, ell, rr, fill, stroke, line, withT, clipTo, lerp, clamp, ramp, ease, TAU, alpha, mix, rng, hash, vgrad, rgrad } from "./eng.js";

export const GY = 900;
export const GL = { x0: 66, x1: 434, y0: 64, y1: 640 };          // the mirror glass
export const MX = (GL.x0 + GL.x1) / 2;
export const TOP = 690;                                          // the counter top
const SOFT = "#2a1440";
const lerpC = (a, b, u) => mix(a, b, clamp(u));

// ---------- the room ----------
// o: {t, dawn (0 night .. 1 morning)}
export const room = (o = {}) => {
  const t = o.t ?? 0, dn = o.dawn ?? 0;
  // upper wall: coral with a printed pattern
  ctx.fillStyle = vgrad(-1700, 520, [[0, "#b8325f"], [1, "#ef5d7a"]]); ctx.fillRect(-1700, -1700, 3400, 2230);
  for (let y = -1640; y < 500; y += 92) for (let x = -1680; x < 1700; x += 92) { const ox = ((y / 92) & 1) * 46; withT(x + ox, y, 0, 1, 1, () => { S([[0, -13], [10, 0], [0, 13], [-10, 0]], true, 0.2); fill(alpha("#ffd1dc", 0.32)); ell(0, 0, 3.4, 3.4); fill(alpha("#ffe58a", 0.6)); }); }
  // wall tiles, turquoise with a few patterned ones
  const TY = 470; ctx.fillStyle = vgrad(TY, GY, [[0, "#26c6c0"], [1, "#139a9f"]]); ctx.fillRect(-1700, TY, 3400, GY - TY);
  for (let y = TY, j = 0; y < GY; y += 72, j++) for (let x = -1690, i = 0; x < 1700; x += 72, i++) {
    if (hash(i * 7.1 + j * 13.3) < 0.18) withT(x + 36, y + 36, 0, 1, 1, () => { rr(-33, -33, 66, 66, 3); fill("#1d4fb8"); for (let k = 0; k < 4; k++) { const a = k * TAU / 4 + TAU / 8; ell(Math.cos(a) * 15, Math.sin(a) * 15, 11, 6, a); fill("#ffd23f"); } ell(0, 0, 8, 8); fill("#ff6fae"); [[-33, -33], [33, -33], [33, 33], [-33, 33]].forEach(([cx, cy]) => { ell(cx, cy, 10, 10); fill("#ffffff"); }); });
    ell(x + 22, y + 18, 16, 6, -0.5); fill(alpha("#ffffff", 0.16));
  }
  for (let y = TY; y <= GY; y += 72) line(-1700, y, 1700, y, alpha("#e9fffb", 0.85), 4);
  for (let x = -1690; x < 1700; x += 72) line(x, TY, x, GY, alpha("#e9fffb", 0.85), 4);
  rr(-1700, TY - 16, 3400, 20, 4); ctx.fillStyle = vgrad(TY - 16, TY + 4, [[0, "#fff7d6"], [1, "#d9b65a"]]); ctx.fill(); line(-1700, TY + 4, 1700, TY + 4, alpha(SOFT, 0.5), 3);
  // floor: a checker of mustard and teal, rows deeper as they come forward
  ctx.fillStyle = "#16756f"; ctx.fillRect(-1700, GY, 3400, 1400);
  let y = GY, h = 34; for (let r = 0; r < 14; r++) { for (let x = -1700, i = 0; x < 1700; x += 120, i++) if ((i + r) % 2 === 0) { ctx.beginPath(); ctx.rect(x, y, 120, h); fill("#f2b632"); } y += h; h *= 1.28; }
  ctx.fillStyle = vgrad(GY, GY + 120, [[0, alpha("#2a1440", 0.5)], [1, alpha("#2a1440", 0)]]); ctx.fillRect(-1700, GY, 3400, 120);
  line(-1700, GY, 1700, GY, alpha(SOFT, 0.7), 4);
  window_(-330, -300, dn, t);
  shelf(-640, 60, t); towel(-700, 330); plant(560, 140, t);
};

// ---------- the window: night to morning ----------
const STARS = (() => { const r = rng(4), o = []; for (let i = 0; i < 40; i++) o.push([r() * 300 - 150, r() * 330 - 180, 1.5 + r() * 2.4, r() * 9]); return o; })();
const window_ = (x, y, dn, t) => withT(x, y, 0, 1, 1, () => {
  const w = 170, h = 210, glass = () => rr(-w, -h, w * 2, h * 2, 8);
  rr(-w - 30, -h - 30, w * 2 + 60, h * 2 + 60, 14); ctx.fillStyle = vgrad(-h, h, [[0, "#fffaf0"], [1, "#e7d6c0"]]); ctx.fill(); rr(-w - 30, -h - 30, w * 2 + 60, h * 2 + 60, 14); stroke(alpha(SOFT, 0.7), 4);
  clipTo(glass, () => {
    ctx.fillStyle = vgrad(-h, h, [[0, lerpC("#0b0f3a", "#58a8ff", dn)], [0.6, lerpC("#2a1d78", "#ffb36b", dn)], [1, lerpC("#5a2a8c", "#ff7a59", dn)]]); ctx.fillRect(-w, -h, w * 2, h * 2);
    STARS.forEach(([sx, sy, r, ph]) => { ell(sx, sy, r, r); fill(alpha("#ffffff", (1 - dn * 1.6) * (0.6 + 0.4 * Math.sin(t * 2 + ph)))); });
    const my = lerp(-110, 300, clamp(dn * 1.3)); ell(70, my, 44, 44); fill("#fff4c2"); ell(84, my - 8, 38, 38); fill(lerpC("#0b0f3a", "#58a8ff", dn));          // the moon sets
    if (dn > 0.2) { const sy = lerp(260, 40, ease(ramp(dn, 0.2, 1))); ctx.fillStyle = rgrad(-40, sy, 10, 240, [[0, alpha("#fff3a0", 0.9)], [1, alpha("#ffb36b", 0)]]); ell(-40, sy, 240, 240); ctx.fill(); ell(-40, sy, 56, 56); fill("#fff1a8"); }   // the sun comes up
    // roofs and a lit window or two
    P([[-w, h], [-w, 110], [-110, 110], [-110, 70], [-40, 70], [-40, 130], [30, 130], [30, 92], [110, 92], [110, 120], [w, 120], [w, h]]); fill(lerpC("#1a1240", "#7a3a6a", dn));
    [[-90, 90], [-70, 90], [60, 108], [80, 108]].forEach(([wx, wy], i) => { rr(wx, wy, 12, 14, 2); fill(alpha("#ffd86b", 0.9 - dn * 0.6 + 0.1 * Math.sin(t + i))); });
    ctx.beginPath(); ctx.moveTo(-w, -h); ctx.lineTo(-w + 120, -h); ctx.lineTo(-w, -h + 160); ctx.closePath(); fill(alpha("#ffffff", 0.12));
  });
  line(0, -h, 0, h, "#fffaf0", 14); line(-w, 0, w, 0, "#fffaf0", 14); glass(); stroke(alpha(SOFT, 0.75), 5);
  // curtains
  [-1, 1].forEach((sd) => { const cx = sd * (w + 34); S([[cx - sd * 10, -h - 46], [cx + sd * 60, -h - 46], [cx + sd * 74, -40], [cx + sd * 40, 40], [cx + sd * 70, h + 60], [cx - sd * 30, h + 60], [cx - sd * 4, 40], [cx - sd * 26, -40]], true, 0.4);
    ctx.fillStyle = vgrad(-h, h, [[0, "#ffd23f"], [1, "#ff9f1c"]]); ctx.fill(); clipTo(() => S([[cx - sd * 10, -h - 46], [cx + sd * 60, -h - 46], [cx + sd * 74, -40], [cx + sd * 40, 40], [cx + sd * 70, h + 60], [cx - sd * 30, h + 60], [cx - sd * 4, 40], [cx - sd * 26, -40]], true, 0.4), () => { for (let k = -h - 40; k < h + 60; k += 34) for (let q = -20; q < 90; q += 34) { ell(cx + sd * q, k + ((q / 34) & 1) * 17, 7, 7); fill(alpha("#ff4f8b", 0.7)); } });
    S([[cx - sd * 10, -h - 46], [cx + sd * 60, -h - 46], [cx + sd * 74, -40], [cx + sd * 40, 40], [cx + sd * 70, h + 60], [cx - sd * 30, h + 60], [cx - sd * 4, 40], [cx - sd * 26, -40]], true, 0.4); stroke(alpha(SOFT, 0.7), 4); });
  rr(-w - 110, -h - 60, w * 2 + 220, 14, 7); fill("#8a5a2b");
});

// ---------- shelf with bottles, towel, plant ----------
const shelf = (x, y, t) => withT(x, y, 0, 1, 1, () => {
  rr(-150, 0, 300, 22, 5); ctx.fillStyle = vgrad(0, 22, [[0, "#d39a5c"], [1, "#8a5a2b"]]); ctx.fill(); rr(-150, 0, 300, 22, 5); stroke(alpha(SOFT, 0.7), 3.5);
  [[-110, 90, 36, "#ff4f8b", "#ffd23f"], [-62, 130, 30, "#5bd1ff", "#ffffff"], [-18, 70, 40, "#9b5bff", "#ffe14d"], [34, 110, 28, "#3ddc84", "#ff6b6b"], [80, 82, 34, "#ff9f1c", "#ffffff"], [122, 56, 24, "#ffd23f", "#ff4f8b"]].forEach(([bx, h, w, c, cap], i) => {
    rr(bx - w / 2, -h, w, h, [w * 0.35, w * 0.35, 5, 5]); ctx.fillStyle = vgrad(0, 0, [[0, c], [1, c]]); const g = ctx.createLinearGradient(bx - w / 2, 0, bx + w / 2, 0); g.addColorStop(0, mix(c, "#000000", 0.25)); g.addColorStop(0.35, mix(c, "#ffffff", 0.35)); g.addColorStop(1, mix(c, "#000000", 0.35)); ctx.fillStyle = g; ctx.fill();
    rr(bx - w / 2, -h, w, h, [w * 0.35, w * 0.35, 5, 5]); stroke(alpha(SOFT, 0.7), 3);
    rr(bx - w * 0.22, -h - 16, w * 0.44, 18, 3); fill(cap); rr(bx - w * 0.22, -h - 16, w * 0.44, 18, 3); stroke(alpha(SOFT, 0.7), 2.5);
    rr(bx - w * 0.36, -h * 0.62, w * 0.72, h * 0.3, 3); fill(alpha("#ffffff", 0.75)); line(bx - w * 0.2, -h * 0.5, bx + w * 0.2, -h * 0.5, alpha(c, 0.8), 3);
  });
});
const towel = (x, y) => withT(x, y, 0, 1, 1, () => {
  line(-130, -14, 130, -14, "#c9cfda", 12); ell(-130, -14, 12, 12); fill("#9aa3b8"); ell(130, -14, 12, 12); fill("#9aa3b8");
  const sh = () => S([[-110, -14], [110, -14], [118, 260], [80, 300], [-90, 296], [-116, 258]], true, 0.3);
  sh(); fill("#ff7a59"); clipTo(sh, () => { [["#ffd23f", 60], ["#ffffff", 84], ["#2fb6ff", 210], ["#ffffff", 234]].forEach(([c, yy]) => { ctx.beginPath(); ctx.rect(-130, yy, 260, 16); fill(c); }); ctx.beginPath(); ctx.rect(40, -20, 90, 340); fill(alpha("#7a1f3a", 0.25)); });
  sh(); stroke(alpha(SOFT, 0.7), 4);
});
const plant = (x, y, t) => withT(x, y, 0, 1, 1, () => {
  for (let i = 0; i < 9; i++) { const a = -Math.PI / 2 + (i - 4) * 0.32 + Math.sin(t * 1.2 + i) * 0.03, L = 150 + (i % 3) * 40; ctx.beginPath(); ctx.moveTo(0, -40); ctx.quadraticCurveTo(Math.cos(a) * L * 0.5, -40 + Math.sin(a) * L * 0.7, Math.cos(a) * L, -40 + Math.sin(a) * L * 0.6 + 40); stroke("#1f9e5a", 20); ctx.beginPath(); ctx.moveTo(0, -40); ctx.quadraticCurveTo(Math.cos(a) * L * 0.5, -40 + Math.sin(a) * L * 0.7, Math.cos(a) * L, -40 + Math.sin(a) * L * 0.6 + 40); stroke("#46d17a", 8); }
  P([[-62, -40], [62, -40], [46, 60], [-46, 60]]); ctx.fillStyle = vgrad(-40, 60, [[0, "#ff8a3d"], [1, "#c2410c"]]); ctx.fill(); P([[-62, -40], [62, -40], [46, 60], [-46, 60]]); stroke(alpha(SOFT, 0.7), 4); rr(-68, -52, 136, 18, 5); fill("#ff9f5a"); rr(-68, -52, 136, 18, 5); stroke(alpha(SOFT, 0.7), 3.5);
});

// ---------- the counter under the mirror ----------
export const counter = (o = {}) => {
  const t = o.t ?? 0, x0 = MX - 250, x1 = MX + 250;
  rr(x0 + 10, TOP + 18, x1 - x0 - 20, GY - TOP - 18, 6); ctx.fillStyle = vgrad(TOP, GY, [[0, "#ffb3c7"], [1, "#e07a9c"]]); ctx.fill(); rr(x0 + 10, TOP + 18, x1 - x0 - 20, GY - TOP - 18, 6); stroke(alpha(SOFT, 0.7), 4);
  [[x0 + 26, MX - 6], [MX + 6, x1 - 26]].forEach(([a, b]) => { rr(a, TOP + 40, b - a, GY - TOP - 60, 10); fill(alpha("#ffffff", 0.18)); rr(a, TOP + 40, b - a, GY - TOP - 60, 10); stroke(alpha(SOFT, 0.5), 3); });
  [MX - 30, MX + 30].forEach((kx) => { ell(kx, TOP + 110, 9, 9); fill("#ffd23f"); ell(kx, TOP + 110, 9, 9); stroke(alpha(SOFT, 0.7), 3); });
  rr(x0 - 6, TOP - 6, x1 - x0 + 12, 26, 6); ctx.fillStyle = vgrad(TOP - 6, TOP + 20, [[0, "#ffffff"], [0.6, "#e7e4f2"], [1, "#b8b2cf"]]); ctx.fill();
  clipTo(() => rr(x0 - 6, TOP - 6, x1 - x0 + 12, 26, 6), () => { for (let i = 0; i < 6; i++) { ctx.beginPath(); ctx.moveTo(x0 + i * 90, TOP - 6); ctx.quadraticCurveTo(x0 + i * 90 + 30, TOP + 6, x0 + i * 90 + 70, TOP + 20); stroke(alpha("#9a93b8", 0.5), 2); } });
  rr(x0 - 6, TOP - 6, x1 - x0 + 12, 26, 6); stroke(alpha(SOFT, 0.7), 3.5);
  // basin and tap
  ell(MX, TOP - 6, 120, 18); ctx.fillStyle = vgrad(TOP - 24, TOP + 12, [[0, "#c9d2ea"], [1, "#ffffff"]]); ctx.fill(); ell(MX, TOP - 6, 120, 18); stroke(alpha(SOFT, 0.6), 3);
  rr(MX - 9, TOP - 80, 18, 70, 6); ctx.fillStyle = (() => { const g = ctx.createLinearGradient(MX - 9, 0, MX + 9, 0); g.addColorStop(0, "#7d86a8"); g.addColorStop(0.4, "#ffffff"); g.addColorStop(1, "#5b6488"); return g; })(); ctx.fill();
  ctx.beginPath(); ctx.moveTo(MX, TOP - 74); ctx.quadraticCurveTo(MX, TOP - 104, MX + 46, TOP - 98); stroke("#cfd6ea", 15); ctx.beginPath(); ctx.moveTo(MX, TOP - 74); ctx.quadraticCurveTo(MX, TOP - 104, MX + 46, TOP - 98); stroke(alpha("#ffffff", 0.8), 5);
  [-1, 1].forEach((sd) => { ell(MX + sd * 40, TOP - 22, 16, 9); fill(sd < 0 ? "#ff5a5a" : "#4fa8ff"); ell(MX + sd * 40, TOP - 22, 16, 9); stroke(alpha(SOFT, 0.6), 3); });
  // cup with toothbrushes, soap, duck
  if (!o.noCup) withT(MX + 172, TOP - 6, 0, 1, 1, () => { [[-12, -118, -0.12, "#3ddc84"], [10, -112, 0.14, "#ff4f8b"]].forEach(([bx, by, a, c]) => withT(bx, 0, a, 1, 1, () => { rr(-6, by, 12, 120, 6); fill(c); rr(-6, by, 12, 120, 6); stroke(alpha(SOFT, 0.6), 2.5); rr(-8, by - 26, 16, 28, 3); fill("#ffffff"); rr(-8, by - 26, 16, 28, 3); stroke(alpha(SOFT, 0.6), 2.5); }));
    P([[-30, -66], [30, -66], [24, 0], [-24, 0]]); ctx.fillStyle = vgrad(-66, 0, [[0, "#ffe14d"], [1, "#f2a20c"]]); ctx.fill(); P([[-30, -66], [30, -66], [24, 0], [-24, 0]]); stroke(alpha(SOFT, 0.7), 3.5); });
  withT(MX - 190, TOP - 6, 0, 1, 1, () => { ell(0, -26, 30, 26); fill("#ffd23f"); ell(22, -58, 19, 18); fill("#ffd23f"); P([[36, -58], [54, -52], [36, -48]]); fill("#ff7a1a"); ell(26, -62, 3.5, 3.5); fill("#000000"); ell(0, -26, 30, 26); stroke(alpha(SOFT, 0.6), 3); ell(22, -58, 19, 18); stroke(alpha(SOFT, 0.6), 3); });
  if (o.phone !== false) phone(MX - 112, TOP - 10, 0.42, { t, flat: true, ring: o.ring ?? 0, on: o.phoneOn ?? 0 });
};

// ---------- the phone ----------
// o: {t, ring (0..1), on (screen light 0..1), flat}
export const phone = (x, y, k, o = {}) => {
  const t = o.t ?? 0, ring = o.ring ?? 0, bz = ring ? Math.sin(t * 90) * 4 * ring : 0;
  withT(x + bz, y, ring ? Math.sin(t * 70) * 0.04 * ring : 0, k, k, () => {
    if (o.flat) { rr(-120, -26, 240, 26, 10); fill("#1b1b2a"); rr(-120, -26, 240, 26, 10); stroke("#000000", 5); rr(-104, -26, 208, 6, 3); fill(o.on ? mix("#1b1b2a", "#9fe8ff", o.on) : "#33334a"); return; }
    ctx.fillStyle = rgrad(0, 0, 60, 520, [[0, alpha("#bfefff", 0.5 * (o.on ?? 1))], [1, alpha("#bfefff", 0)]]); ell(0, 0, 520, 520); ctx.fill();
    rr(-150, -290, 300, 580, 42); ctx.fillStyle = vgrad(-290, 290, [[0, "#3a3a52"], [1, "#11111c"]]); ctx.fill(); rr(-150, -290, 300, 580, 42); stroke("#000000", 9);
    rr(-134, -270, 268, 540, 30); ctx.fillStyle = vgrad(-270, 270, [[0, mix("#10102a", "#3d7bff", o.on ?? 1)], [0.55, mix("#10102a", "#9b5bff", o.on ?? 1)], [1, mix("#10102a", "#ff6fae", o.on ?? 1)]]); ctx.fill();
    if ((o.on ?? 1) > 0.2) {
      ctx.fillStyle = "#ffffff"; ctx.font = "bold 112px Arial, sans-serif"; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText("6:00", 0, -130);
      withT(0, 60, Math.sin(t * 40) * 0.3 * ring, 1, 1, () => { S([[-46, 30], [-40, -20], [-22, -48], [0, -56], [22, -48], [40, -20], [46, 30]], false, 0.5); ctx.lineTo(-46, 30); ctx.closePath(); fill("#ffd23f"); ell(0, 42, 13, 13); fill("#ffd23f"); ell(0, -62, 8, 8); fill("#ffd23f"); });
      rr(-104, 180, 208, 50, 25); fill(alpha("#ffffff", 0.9)); rr(-30, 196, 60, 18, 9); fill(alpha("#ff4f8b", 0.9));
    }
    ell(0, -252, 34, 7); fill("#000000"); ctx.beginPath(); ctx.moveTo(-110, -250); ctx.lineTo(-40, -250); ctx.lineTo(-130, -110); ctx.closePath(); fill(alpha("#ffffff", 0.12));
    if (ring) for (let i = 0; i < 3; i++) { const u = ((t * 3 + i / 3) % 1); [-1, 1].forEach((sd) => { ctx.beginPath(); ctx.arc(0, -60, 200 + u * 160, sd < 0 ? Math.PI * 0.85 : -Math.PI * 0.15, sd < 0 ? Math.PI * 1.15 : Math.PI * 0.15); stroke(alpha("#ffffff", (1 - u) * ring), 10); }); }
  });
};

// ---------- the mirror ----------
export const mirrorFrame = (o = {}) => {
  const { x0, x1, y0, y1 } = GL, b = 34;
  rr(x0 - b, y0 - b, x1 - x0 + b * 2, y1 - y0 + b * 2, 46); ctx.fillStyle = vgrad(y0 - b, y1 + b, [[0, "#fff1a8"], [0.3, "#e8b23a"], [0.55, "#fff3c4"], [0.8, "#c98a16"], [1, "#8a5a0b"]]); ctx.fill();
  rr(x0 - b, y0 - b, x1 - x0 + b * 2, y1 - y0 + b * 2, 46); stroke("#4a2a06", 6);
  for (let i = 0; i < 14; i++) { const u = i / 14, px = lerp(x0 - b / 2, x1 + b / 2, u); ell(px + 13, y0 - b / 2, 7, 7); fill("#fff6cf"); ell(px + 13, y1 + b / 2, 7, 7); fill("#c98a16"); }
  for (let i = 0; i < 20; i++) { const u = i / 20, py = lerp(y0, y1, u); ell(x0 - b / 2, py + 14, 6, 6); fill("#fff3c4"); ell(x1 + b / 2, py + 14, 6, 6); fill("#c98a16"); }
  withT(MX, y0 - b - 6, 0, 1, 1, () => { S([[-70, 10], [-40, -30], [0, -46], [40, -30], [70, 10]], false, 0.5); ctx.lineTo(-70, 10); ctx.closePath(); ctx.fillStyle = vgrad(-46, 10, [[0, "#fff6cf"], [1, "#d99a1c"]]); ctx.fill(); stroke("#4a2a06", 5); ell(0, -14, 14, 14); fill("#ff4f8b"); ell(0, -14, 14, 14); stroke("#4a2a06", 4); ell(-4, -18, 4, 3); fill("#ffffff"); });
  rr(x0, y0, x1 - x0, y1 - y0, 26); stroke("#4a2a06", 5);
};
export const glassPath = () => rr(GL.x0, GL.y0, GL.x1 - GL.x0, GL.y1 - GL.y0, 26);
// the glass on top of what is inside: a cool tint, two highlight streaks. o: {glow (0..1), col}
export const glassFX = (o = {}) => clipTo(glassPath, () => {
  ctx.fillStyle = vgrad(GL.y0, GL.y1, [[0, alpha("#bff3ff", 0.12)], [1, alpha("#7fb6ff", 0.16)]]); ctx.fillRect(GL.x0, GL.y0, GL.x1 - GL.x0, GL.y1 - GL.y0);
  [[GL.x0 + 40, 70, 0.22], [GL.x0 + 150, 30, 0.16]].forEach(([sx, w, a]) => { P([[sx, GL.y1], [sx + w, GL.y1], [sx + w + 260, GL.y0], [sx + 260, GL.y0]]); fill(alpha("#ffffff", a)); });
  if (o.glow) { ctx.fillStyle = rgrad(MX, (GL.y0 + GL.y1) / 2, 40, 420, [[0, alpha(o.col ?? "#7df9ff", 0.5 * o.glow)], [1, alpha(o.col ?? "#7df9ff", 0.15 * o.glow)]]); ctx.fillRect(GL.x0, GL.y0, GL.x1 - GL.x0, GL.y1 - GL.y0); }
});

// the world behind the glass. o: {t, beach (0..1), dawn}
export const mirrorWorld = (o = {}) => {
  const t = o.t ?? 0, bc = o.beach ?? 0;
  // the reflected room: the opposite wall, a blue door, a bathrobe on a hook
  ctx.fillStyle = vgrad(GL.y0, GL.y1, [[0, "#c43a6a"], [1, "#f06b86"]]); ctx.fillRect(GL.x0 - 400, GL.y0 - 400, 1200, 1200);
  ctx.fillStyle = vgrad(520, 700, [[0, "#26c6c0"], [1, "#139a9f"]]); ctx.fillRect(GL.x0 - 400, 520, 1200, 400); for (let x = GL.x0 - 30; x < GL.x1 + 40; x += 60) line(x, 520, x, 700, alpha("#e9fffb", 0.7), 3); line(GL.x0 - 40, 580, GL.x1 + 40, 580, alpha("#e9fffb", 0.7), 3);
  rr(GL.x0 + 236, 120, 150, 480, 6); fill("#3d6bff"); rr(GL.x0 + 236, 120, 150, 480, 6); stroke(alpha(SOFT, 0.6), 4); rr(GL.x0 + 256, 150, 110, 170, 6); stroke(alpha("#ffffff", 0.35), 4); ell(GL.x0 + 258, 380, 9, 9); fill("#ffd23f");
  S([[GL.x0 + 40, 150], [GL.x0 + 92, 150], [GL.x0 + 118, 440], [GL.x0 + 20, 440]], true, 0.3); fill("#9b5bff"); S([[GL.x0 + 40, 150], [GL.x0 + 92, 150], [GL.x0 + 118, 440], [GL.x0 + 20, 440]], true, 0.3); stroke(alpha(SOFT, 0.6), 4); line(GL.x0 + 66, 170, GL.x0 + 66, 430, alpha("#ffffff", 0.4), 5);
  if (bc > 0) { ctx.globalAlpha = bc;   // the beach that lives behind the glass
    ctx.fillStyle = vgrad(GL.y0, 460, [[0, "#2fa8ff"], [1, "#9fe8ff"]]); ctx.fillRect(GL.x0 - 10, GL.y0 - 10, GL.x1 - GL.x0 + 20, 480);
    ctx.fillStyle = rgrad(GL.x1 - 90, GL.y0 + 110, 20, 260, [[0, alpha("#fff7b0", 1)], [0.25, alpha("#ffe14d", 0.9)], [1, alpha("#ffe14d", 0)]]); ctx.fillRect(GL.x0, GL.y0, GL.x1 - GL.x0, 480); ell(GL.x1 - 90, GL.y0 + 110, 50, 50); fill("#fff5b8");
    [[180, "#7fd8ff"], [140, "#ffffff"]].forEach(([yy, c], i) => { ell(GL.x0 + 90 + i * 180, yy, 40, 14); fill(alpha(c, 0.9)); ell(GL.x0 + 120 + i * 180, yy - 10, 34, 14); fill(alpha(c, 0.9)); });
    ctx.fillStyle = vgrad(440, 560, [[0, "#1fb8d6"], [1, "#0a7fae"]]); ctx.fillRect(GL.x0 - 10, 440, GL.x1 - GL.x0 + 20, 130); for (let i = 0; i < 6; i++) { const yy = 462 + i * 18, ph = t * 2 + i; line(GL.x0 + 20 + Math.sin(ph) * 20, yy, GL.x0 + 100 + Math.sin(ph) * 20, yy, alpha("#ffffff", 0.5), 4); line(GL.x1 - 120 + Math.cos(ph) * 20, yy + 8, GL.x1 - 40 + Math.cos(ph) * 20, yy + 8, alpha("#ffffff", 0.5), 4); }
    ctx.fillStyle = vgrad(560, GL.y1, [[0, "#ffe3a0"], [1, "#f2b632"]]); ctx.fillRect(GL.x0 - 10, 560, GL.x1 - GL.x0 + 20, 120);
    withT(GL.x0 + 52, 640, -0.18, 1, 1, () => { ctx.beginPath(); ctx.moveTo(0, 0); ctx.quadraticCurveTo(10, -240, 60, -430); stroke("#8a5a2b", 22); for (let i = 0; i < 6; i++) { const a = -Math.PI / 2 + (i - 2.5) * 0.55 + Math.sin(t * 1.4 + i) * 0.05; ctx.beginPath(); ctx.moveTo(60, -430); ctx.quadraticCurveTo(60 + Math.cos(a) * 90, -430 + Math.sin(a) * 90 - 30, 60 + Math.cos(a) * 170, -430 + Math.sin(a) * 120 + 40); stroke("#1f9e5a", 24); ctx.beginPath(); ctx.moveTo(60, -430); ctx.quadraticCurveTo(60 + Math.cos(a) * 90, -430 + Math.sin(a) * 90 - 30, 60 + Math.cos(a) * 170, -430 + Math.sin(a) * 120 + 40); stroke("#46d17a", 9); } ell(52, -420, 14, 14); fill("#8a5a2b"); ell(70, -416, 14, 14); fill("#8a5a2b"); });
    ctx.globalAlpha = 1; }
};

// ---------- the lamp over the mirror: a brass bar with three bulbs ----------
export const lamp = (o = {}) => {
  const on = o.on ?? 1, y = GL.y0 - 112;
  rr(MX - 190, y - 12, 380, 24, 12); ctx.fillStyle = vgrad(y - 12, y + 12, [[0, "#fff1a8"], [0.5, "#d99a1c"], [1, "#7a4a06"]]); ctx.fill(); rr(MX - 190, y - 12, 380, 24, 12); stroke("#4a2a06", 5);
  [-130, 0, 130].forEach((dx) => { rr(MX + dx - 14, y + 8, 28, 22, 4); fill("#b88a2a"); ell(MX + dx, y + 58, 34, 34); ctx.fillStyle = rgrad(MX + dx - 8, y + 50, 2, 40, [[0, "#ffffff"], [0.5, mix("#8a7a6a", "#fff4c2", on)], [1, mix("#5a4a3a", "#ffc94d", on)]]); ctx.fill(); ell(MX + dx, y + 58, 34, 34); stroke(alpha("#4a2a06", 0.8), 4); });
};
export const LAMPY = GL.y0 - 112 + 58;
// glows drawn after the light pass (they light themselves)
export const lampGlow = (on = 1) => { if (on <= 0) return; [-130, 0, 130].forEach((dx) => { ctx.fillStyle = rgrad(MX + dx, LAMPY, 10, 150, [[0, alpha("#fff4c2", 0.75 * on)], [0.3, alpha("#ffd36b", 0.32 * on)], [1, alpha("#ffb347", 0)]]); ell(MX + dx, LAMPY, 150, 150); ctx.fill(); }); };

// ---------- small things ----------
export const toothbrush = (x, y, a, k = 1, foam = 0) => withT(x, y, a, k, k, () => {
  rr(-8, -10, 150, 20, 10); ctx.fillStyle = vgrad(-10, 10, [[0, "#7dffb0"], [1, "#1f9e5a"]]); ctx.fill(); rr(-8, -10, 150, 20, 10); stroke("#000000", 5);
  rr(-40, -30, 40, 22, 4); fill("#ffffff"); for (let i = 0; i < 5; i++) line(-36 + i * 8, -30, -36 + i * 8, -10, alpha("#8fdcff", 0.9), 3); rr(-40, -30, 40, 22, 4); stroke("#000000", 4);
  if (foam) for (let i = 0; i < 5; i++) { ell(-34 + i * 8, -36 - (i % 2) * 6, 9 * foam, 8 * foam); fill("#ffffff"); }
});
export const sparkle = (x, y, r, t = 0, col = "#fff6a8", edge = "#b8860b") => { const k = 0.6 + 0.4 * Math.sin(t * TAU); withT(x, y, t * 0.6, k, k, () => { const p = [[0, -r], [r * 0.2, -r * 0.2], [r, 0], [r * 0.2, r * 0.2], [0, r], [-r * 0.2, r * 0.2], [-r, 0], [-r * 0.2, -r * 0.2]]; S(p, true, 0.05); fill(col); S(p, true, 0.05); stroke(edge, Math.min(3, r * 0.08)); }); };
// ripples on the glass where something goes through
export const ripples = (x, y, t, k = 1, col = "#bff3ff") => { for (let i = 0; i < 4; i++) { const u = ((t * 1.6 + i / 4) % 1); ell(x, y, (30 + u * 150) * k, (22 + u * 110) * k); stroke(alpha(col, (1 - u) * 0.8), 6 * k); } };
export const glow = (x, y, r, col, a = 1) => { ctx.fillStyle = rgrad(x, y, 0, r, [[0, alpha(col, 0.7 * a)], [0.35, alpha(col, 0.3 * a)], [1, alpha(col, 0)]]); ell(x, y, r, r); ctx.fill(); };
