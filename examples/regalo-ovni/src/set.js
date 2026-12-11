// The night hill of "El regalo": sky, far land, the hill, and the shaded "real" props (the saucer, the gift, the ash).
// The background uses thin soft lines; the props are shaded with gradients, as the reference does with its objects.
import { ctx, S, P, ell, rr, fill, stroke, line, withT, clipTo, lerp, clamp, ramp, ease, TAU, alpha, mix, rng, hash, vgrad, rgrad } from "./eng.js";

export const GY = 900;                                   // the crest of the hill, where the feet are
export const groundY = (x) => GY + 0.00012 * x * x;
const SOFT = "#141a3a";

// ---------- sky (drawn in its own slow layer; (0, 0) is the screen centre) ----------
const STARS = (() => { const r = rng(11), out = []; for (let i = 0; i < 230; i++) out.push([lerp(-1100, 1100, r()), lerp(-1500, 700, Math.pow(r(), 1.25)), 1.2 + Math.pow(r(), 3) * 4.2, r() * TAU, r()]); return out; })();
export const sky = (t, o = {}) => {
  ctx.fillStyle = vgrad(-1500, 900, [[0, "#070a2a"], [0.38, "#151a5e"], [0.62, "#3a1f8a"], [0.8, "#8a2f9c"], [0.9, "#e2508c"], [1, "#ff9a5c"]]); ctx.fillRect(-1600, -1600, 3200, 2600);
  withT(-80, -420, -0.62, 1, 1, () => { [[1500, 250, 0.1], [1300, 150, 0.1], [1100, 70, 0.12]].forEach(([w, h, a]) => { ctx.fillStyle = rgrad(0, 0, 0, w, [[0, alpha("#b9a6ff", a)], [1, alpha("#b9a6ff", 0)]]); ctx.save(); ctx.scale(1, h / w); ell(0, 0, w, w); ctx.fill(); ctx.restore(); }); });
  STARS.forEach(([x, y, r, ph, c]) => { const tw = 0.62 + 0.38 * Math.sin(t * (1.6 + c * 3) + ph), col = c < 0.12 ? "#ffd9a0" : c < 0.24 ? "#a9d4ff" : "#ffffff";
    ctx.globalAlpha = tw; if (r > 3.4) { const R = r * 3.1; S([[x, y - R], [x + R * 0.16, y - R * 0.16], [x + R, y], [x + R * 0.16, y + R * 0.16], [x, y + R], [x - R * 0.16, y + R * 0.16], [x - R, y], [x - R * 0.16, y - R * 0.16]], true, 0.05); fill(col); } else { ell(x, y, r, r); fill(col); } });
  ctx.globalAlpha = 1;
  // the moon
  const mx = o.moon?.[0] ?? -300, my = o.moon?.[1] ?? -560, R = 118;
  ctx.fillStyle = rgrad(mx, my, R * 0.9, R * 3.2, [[0, alpha("#fff3b8", 0.42)], [1, alpha("#fff3b8", 0)]]); ell(mx, my, R * 3.2, R * 3.2); ctx.fill();
  ell(mx, my, R, R); ctx.fillStyle = rgrad(mx - R * 0.35, my - R * 0.35, R * 0.1, R * 1.35, [[0, "#fffbe0"], [0.6, "#ffe98a"], [1, "#e9b949"]]); ctx.fill();
  clipTo(() => ell(mx, my, R, R), () => { [[-30, -22, 26], [38, 10, 18], [-8, 46, 15], [44, -48, 12], [-58, 30, 10], [10, -62, 9]].forEach(([dx, dy, r]) => { ell(mx + dx, my + dy, r, r * 0.92); fill(alpha("#d9a53a", 0.55)); ell(mx + dx + 2, my + dy + 3, r * 0.8, r * 0.7); fill(alpha("#f6d86a", 0.6)); }); ell(mx + R * 0.55, my + R * 0.4, R * 1.1, R * 1.1); fill(alpha("#c8872e", 0.16)); });
  ell(mx, my, R, R); stroke(alpha(SOFT, 0.55), 3);
  if (o.shoot !== undefined && o.shoot > 0 && o.shoot < 1) { const u = o.shoot, x = lerp(420, -40, u), y = lerp(-760, -500, u), a = Math.sin(u * Math.PI); const g = ctx.createLinearGradient(x, y, x + 210, y - 118); g.addColorStop(0, alpha("#ffffff", a)); g.addColorStop(1, alpha("#ffffff", 0)); ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + 210, y - 118); ctx.strokeStyle = g; ctx.lineWidth = 6; ctx.lineCap = "round"; ctx.stroke(); ell(x, y, 6, 6); fill(alpha("#ffffff", a)); }
};

// ---------- far land (its own layer): mountains, a town with lights, dark pine hills ----------
const PINES = (() => { const r = rng(5), out = []; for (let i = 0; i < 26; i++) out.push([lerp(-1300, 1300, r()), 34 + r() * 46, r()]); return out.sort((a, b) => a[2] - b[2]); })();
const TOWN = (() => { const r = rng(23), out = []; for (let i = 0; i < 70; i++) { const cl = r() < 0.6 ? -330 : 420; out.push([cl + (r() - 0.5) * 420 * (0.4 + r()), 560 + r() * 46, 2.2 + r() * 2.6, r()]); } return out; })();
export const far = (t) => {
  const m1 = []; for (let x = -1500; x <= 1500; x += 100) m1.push([x, 520 - 150 * Math.abs(Math.sin(x * 0.0041 + 1.3)) - 60 * Math.sin(x * 0.011)]);
  P([[-1500, 2600], ...m1, [1500, 2600]]); ctx.fillStyle = vgrad(300, 700, [[0, "#5a2c8f"], [1, "#3b2379"]]); ctx.fill(); P(m1, false); stroke(alpha(SOFT, 0.5), 3);
  const m2 = []; for (let x = -1500; x <= 1500; x += 80) m2.push([x, 610 - 46 * Math.sin(x * 0.006 + 0.4) - 24 * Math.sin(x * 0.017)]);
  P([[-1500, 2600], ...m2, [1500, 2600]]); ctx.fillStyle = vgrad(540, 900, [[0, "#2a2a7c"], [1, "#16306b"]]); ctx.fill();
  TOWN.forEach(([x, y, r, c]) => { const on = 0.7 + 0.3 * Math.sin(t * (1 + c * 2) + c * 40), col = c < 0.7 ? "#ffd86b" : c < 0.85 ? "#ff8f6b" : "#8fe3ff"; ell(x, y + 30, r * 3.2, r * 3.2); fill(alpha(col, 0.1 * on)); ell(x, y + 30, r, r); fill(alpha(col, on)); });
  const m3 = []; for (let x = -1500; x <= 1500; x += 70) m3.push([x, 700 - 34 * Math.sin(x * 0.0047 + 2.2) - 14 * Math.sin(x * 0.021)]);
  const yAt = (x) => 700 - 34 * Math.sin(x * 0.0047 + 2.2) - 14 * Math.sin(x * 0.021);
  PINES.forEach(([x, h]) => { const y = yAt(x) + 6; P([[x, y - h * 2.1], [x + h * 0.42, y - h * 0.9], [x + h * 0.24, y - h * 0.9], [x + h * 0.6, y], [x - h * 0.6, y], [x - h * 0.24, y - h * 0.9], [x - h * 0.42, y - h * 0.9]]); fill("#0f2a55"); });
  P([[-1500, 2600], ...m3, [1500, 2600]]); ctx.fillStyle = vgrad(660, 1100, [[0, "#103766"], [1, "#0c2a55"]]); ctx.fill(); P(m3, false); stroke(alpha(SOFT, 0.45), 3);
};

// ---------- the hill ----------
const TUFT = (() => { const r = rng(31), out = []; for (let i = 0; i < 46; i++) out.push([lerp(-900, 900, r()), r() * r() * 430, 0.7 + r() * 0.8, r()]); return out; })();
const FLOW = (() => { const r = rng(77), out = []; for (let i = 0; i < 30; i++) out.push([lerp(-860, 860, r()), 40 + r() * 520, r(), r()]); return out; })();
export const hill = (t, o = {}) => {
  const top = []; for (let x = -1300; x <= 1300; x += 100) top.push([x, groundY(x)]);
  P([[-1300, 3200], ...top, [1300, 3200]]); ctx.fillStyle = vgrad(GY, GY + 900, [[0, "#2fd38d"], [0.12, "#1fb383"], [0.5, "#11827a"], [1, "#0a4f66"]]); ctx.fill();
  clipTo(() => P([[-1300, 3200], ...top, [1300, 3200]]), () => {
    ell(-300, GY + 20, 620, 74); fill(alpha("#b8ffcf", 0.2));                                           // moonlight on the crest
    if (o.glow) { const g = o.glow; ctx.fillStyle = rgrad(g[0], groundY(g[0]) + 30, 0, g[2], [[0, alpha(g[3] ?? "#7df9ff", 0.55 * g[1])], [1, alpha(g[3] ?? "#7df9ff", 0)]]); ctx.save(); ctx.translate(g[0], groundY(g[0]) + 30); ctx.scale(1, 0.3); ell(0, 0, g[2], g[2]); ctx.fill(); ctx.restore(); }
    FLOW.forEach(([x, d, c, k]) => { const y = groundY(x) + d, col = c < 0.3 ? "#ffd23f" : c < 0.55 ? "#ff6fae" : c < 0.8 ? "#ffffff" : "#ff8a3d", r = 6 + k * 5; line(x, y, x + 2, y + 18, alpha("#0a5f52", 0.9), 3); for (let p = 0; p < 5; p++) { ell(x + Math.cos(p * TAU / 5 + k) * r * 0.75, y + Math.sin(p * TAU / 5 + k) * r * 0.75, r * 0.55, r * 0.55); fill(col); } ell(x, y, r * 0.42, r * 0.42); fill(c < 0.3 ? "#ff8a3d" : "#ffd23f"); });
    [[-610, 250, 74], [560, 330, 92], [-120, 520, 60]].forEach(([x, d, r]) => { const y = groundY(x) + d; ell(x + 10, y + r * 0.42, r * 1.1, r * 0.22); fill(alpha("#06323f", 0.5)); S([[x - r, y + r * 0.4], [x - r * 0.8, y - r * 0.3], [x - r * 0.1, y - r * 0.6], [x + r * 0.7, y - r * 0.36], [x + r, y + r * 0.4]], true, 0.4); ctx.fillStyle = vgrad(y - r * 0.6, y + r * 0.4, [[0, "#9aa7d6"], [1, "#4a528f"]]); ctx.fill(); S([[x - r, y + r * 0.4], [x - r * 0.8, y - r * 0.3], [x - r * 0.1, y - r * 0.6], [x + r * 0.7, y - r * 0.36], [x + r, y + r * 0.4]], true, 0.4); stroke(alpha(SOFT, 0.7), 3.5); });
  });
  P(top, false); stroke(alpha(SOFT, 0.8), 4.5);
  TUFT.forEach(([x, d, k, c]) => { const y = groundY(x) + d + 3, sw = Math.sin(t * 1.5 + c * 9) * 3; [-1, 0, 1].forEach((i) => { ctx.beginPath(); ctx.moveTo(x + i * 7 * k, y); ctx.quadraticCurveTo(x + i * 9 * k, y - 14 * k, x + i * 15 * k + sw, y - (26 - Math.abs(i) * 7) * k); stroke(d < 6 ? "#0f6b5c" : alpha("#083f4c", 0.75), 3.6); }); });
};
export const shadow = (x, w, a = 0.42) => { ell(x, groundY(x) + 12, w, w * 0.16); fill(alpha("#06323f", a)); };

// ---------- the saucer: shaded metal, a glass dome, running lights ----------
// o: {t, tilt, beam (0..1), dome(fn) draws inside the glass, sx, sy}
export const ufo = (x, y, k = 1, o = {}) => withT(x, y, o.tilt ?? 0, k * (o.sx ?? 1), k * (o.sy ?? 1), () => {
  const t = o.t ?? 0;
  if (o.beam) { const b = o.beam, len = o.beamLen ?? 700; const g = ctx.createLinearGradient(0, 40, 0, 40 + len); g.addColorStop(0, alpha("#aaffee", 0.62 * b)); g.addColorStop(1, alpha("#aaffee", 0.05 * b)); P([[-70, 46], [70, 46], [70 + len * 0.3, 40 + len], [-70 - len * 0.3, 40 + len]]); ctx.fillStyle = g; ctx.fill(); }
  ctx.fillStyle = rgrad(0, 44, 10, 330, [[0, alpha("#7df9ff", 0.4)], [1, alpha("#7df9ff", 0)]]); ctx.save(); ctx.scale(1, 0.42); ell(0, 110, 330, 330); ctx.fill(); ctx.restore();
  // dome
  const dome = () => { ctx.beginPath(); ctx.moveTo(-112, -8); ctx.bezierCurveTo(-112, -168, 112, -168, 112, -8); ctx.closePath(); };
  dome(); ctx.fillStyle = vgrad(-150, 0, [[0, "#c9f7ff"], [0.5, "#6fd8ff"], [1, "#2f8fe0"]]); ctx.globalAlpha = 0.5; ctx.fill(); ctx.globalAlpha = 1;
  if (o.dome) clipTo(dome, o.dome);
  dome(); ctx.fillStyle = vgrad(-150, 0, [[0, alpha("#ffffff", 0.2)], [1, alpha("#7fd8ff", 0.12)]]); ctx.fill();
  ctx.beginPath(); ctx.moveTo(-86, -40); ctx.bezierCurveTo(-82, -96, -52, -122, -22, -130); ctx.strokeStyle = alpha("#ffffff", 0.85); ctx.lineWidth = 11; ctx.lineCap = "round"; ctx.stroke(); ell(-90, -20, 5, 8); fill(alpha("#ffffff", 0.85));
  dome(); stroke("#0b1030", 7);
  // hull
  const hull = () => { ctx.beginPath(); ctx.moveTo(-250, 4); ctx.bezierCurveTo(-250, -24, -130, -30, 0, -30); ctx.bezierCurveTo(130, -30, 250, -24, 250, 4); ctx.bezierCurveTo(250, 34, 120, 56, 0, 56); ctx.bezierCurveTo(-120, 56, -250, 34, -250, 4); ctx.closePath(); };
  hull(); ctx.fillStyle = vgrad(-30, 56, [[0, "#f4f7ff"], [0.3, "#b9c3e6"], [0.55, "#7783b8"], [0.8, "#4a5290"], [1, "#2c2f66"]]); ctx.fill();
  clipTo(hull, () => { ctx.fillStyle = rgrad(-110, -40, 0, 170, [[0, alpha("#ffffff", 0.85)], [1, alpha("#ffffff", 0)]]); ctx.fillRect(-260, -40, 520, 100); ell(0, 2, 252, 13); fill(alpha("#20245a", 0.75)); ell(0, -1, 252, 10); fill("#ff4fa3");
    for (let i = 0; i < 9; i++) { const a = (i / 9) * Math.PI + 0.17, lx = -Math.cos(a) * 226, ly = 1 + Math.sin(a) * 5, on = (Math.floor(t * 9) + i) % 3 === 0; const col = ["#ffe14d", "#5bff9a", "#58c8ff"][i % 3]; if (on) { ell(lx, ly, 26, 20); fill(alpha(col, 0.4)); } ell(lx, ly, 11, 8.5); fill(on ? "#ffffff" : col); ell(lx, ly, 11, 8.5); stroke("#0b1030", 2.5); } });
  hull(); stroke("#0b1030", 7.5);
  ctx.beginPath(); ctx.moveTo(-96, 53); ctx.bezierCurveTo(-70, 92, 70, 92, 96, 53); ctx.closePath(); ctx.fillStyle = vgrad(52, 86, [[0, "#3a3f80"], [1, o.beam ? "#aaffee" : "#63e8ff"]]); ctx.fill(); stroke("#0b1030", 6.5);
  ell(0, 76, 40, 9); fill(alpha("#eaffff", 0.75 + 0.2 * Math.sin(t * 11)));
});

// ---------- the gift: a small machine, a shaded metal ball with a glowing band and a red button on top ----------
// o: {t, glow (0..1), press (0..1), holo (0..1), charge (0..1)}
export const orb = (x, y, k = 1, o = {}) => withT(x, y, o.rot ?? 0, k, k, () => {
  const t = o.t ?? 0, R = 62, gl = o.glow ?? 0.6, ch = o.charge ?? 0;
  ctx.fillStyle = rgrad(0, 0, R * 0.6, R * (2.6 + ch * 1.4), [[0, alpha(ch > 0.3 ? "#ff5a5a" : "#7df9ff", 0.5 * gl + 0.4 * ch)], [1, alpha("#7df9ff", 0)]]); ell(0, 0, R * 4, R * 4); ctx.fill();
  // button
  const pr = o.press ?? 0; rr(-23, -R - 24 + pr * 13, 46, 34, 9); ctx.fillStyle = vgrad(-R - 24, -R + 8, [[0, "#ff8a8a"], [0.45, "#ff2d2d"], [1, "#a80f1c"]]); ctx.fill(); rr(-23, -R - 24 + pr * 13, 46, 34, 9); stroke("#2a0a12", 4.5); ell(-8, -R - 15 + pr * 13, 8, 4); fill(alpha("#ffffff", 0.8));
  rr(-32, -R - 3, 64, 18, 6); ctx.fillStyle = vgrad(-R - 3, -R + 15, [[0, "#e9edf9"], [1, "#6c76a8"]]); ctx.fill(); rr(-32, -R - 3, 64, 18, 6); stroke("#0b1030", 4.5);
  // ball
  ell(0, 0, R, R); ctx.fillStyle = rgrad(-R * 0.36, -R * 0.4, R * 0.05, R * 1.5, [[0, "#ffffff"], [0.22, "#cfd6f2"], [0.55, "#7f8ac0"], [0.85, "#3c4280"], [1, "#23265a"]]); ctx.fill();
  clipTo(() => ell(0, 0, R, R), () => { ell(0, R * 0.7, R * 0.9, R * 0.3); fill(alpha("#7df9ff", 0.35)); ctx.beginPath(); ctx.rect(-R, -13, R * 2, 26); fill("#10143c");
    const pulse = 0.65 + 0.35 * Math.sin(t * 7); ctx.beginPath(); ctx.rect(-R, -8, R * 2, 16); fill(ch > 0.3 ? mix("#7df9ff", "#ff3b3b", ch) : mix("#1fb8d6", "#9dfcff", pulse * gl));
    for (let i = 0; i < 6; i++) { const u = ((t * 0.9 + i / 6) % 1), bx = lerp(-R - 10, R + 10, u); ctx.beginPath(); ctx.rect(bx - 5, -8, 10, 16); fill(alpha("#ffffff", 0.75)); }
    [[-30, 30], [0, 38], [30, 30]].forEach(([rx, ry], i) => { ell(rx, ry, 5, 5); fill((Math.floor(t * 6) + i) % 3 ? "#35d19b" : "#eaffff"); }); });
  ell(0, 0, R, R); stroke("#0b1030", 6); line(-R + 3, -13, R - 3, -13, "#0b1030", 3.5); line(-R + 3, 13, R - 3, 13, "#0b1030", 3.5);
  ell(-R * 0.36, -R * 0.48, R * 0.24, R * 0.13, -0.6); fill(alpha("#ffffff", 0.9));
  if (o.holo) { const h = o.holo, hk = o.holoK ?? 1, hy = -(o.holoY ?? R + 150); ctx.globalAlpha = h * (0.82 + 0.18 * Math.sin(t * 23));
    P([[-20, -R - 22], [20, -R - 22], [92 * hk, hy + 60 * hk], [-92 * hk, hy + 60 * hk]]); ctx.fillStyle = vgrad(hy + 60 * hk, -R - 22, [[0, alpha("#5bff9a", 0.08)], [1, alpha("#5bff9a", 0.45)]]); ctx.fill();
    withT(0, hy, 0, hk * (1 + 0.05 * Math.sin(t * 6)), hk * (1 + 0.05 * Math.sin(t * 6)), () => { ell(0, 0, 86, 86); fill(alpha("#0e5a3a", 0.62)); clipTo(() => ell(0, 0, 86, 86), () => { P([[-17, -54], [17, -54], [17, -17], [54, -17], [54, 17], [17, 17], [17, 54], [-17, 54], [-17, 17], [-54, 17], [-54, -17], [-17, -17]]); fill("#5bff9a"); for (let i = -4; i <= 4; i++) line(-90, i * 24 + ((t * 40) % 24) - 12, 90, i * 24 + ((t * 40) % 24) - 12, alpha("#d6ffe6", 0.22), 3); }); ell(0, 0, 86, 86); stroke("#5bff9a", 5); });
    ctx.globalAlpha = 1; }
});

export const sparkle = (x, y, r, t = 0, col = "#fff6a8", edge = "#b8860b") => { const k = 0.6 + 0.4 * Math.sin(t * TAU); withT(x, y, t * 0.6, k, k, () => { const p = [[0, -r], [r * 0.2, -r * 0.2], [r, 0], [r * 0.2, r * 0.2], [0, r], [-r * 0.2, r * 0.2], [-r, 0], [-r * 0.2, -r * 0.2]]; S(p, true, 0.05); fill(col); S(p, true, 0.05); stroke(edge, Math.min(3, r * 0.08)); }); };
export const puff = (x, y, r, a = 1, col = "#cfd3e6") => { ctx.globalAlpha = a; [[0, 0, 1], [-0.7, 0.2, 0.7], [0.7, 0.25, 0.75], [0.1, -0.5, 0.7]].forEach(([dx, dy, k]) => { ell(x + dx * r, y + dy * r, r * k, r * k * 0.85); fill(col); }); ctx.globalAlpha = 1; };
// a jagged electric bolt between two points
export const bolt = (x0, y0, x1, y1, seed, w = 16, col = "#ffffff", glow = "#ff4d6d") => {
  const n = 9, pts = [[x0, y0]], dx = x1 - x0, dy = y1 - y0, d = Math.hypot(dx, dy), nx = -dy / d, ny = dx / d;
  for (let i = 1; i < n; i++) { const u = i / n, j = (hash(seed * 13.1 + i * 7.7) - 0.5) * d * 0.2; pts.push([x0 + dx * u + nx * j, y0 + dy * u + ny * j]); } pts.push([x1, y1]);
  P(pts, false); stroke(alpha(glow, 0.45), w * 3.2); P(pts, false); stroke(glow, w * 1.7); P(pts, false); stroke(col, w * 0.8);
};
// the ash: a grey heap with the two antennae sticking out. o: {k (0..1 grown), t, droop (0..1), blow (0..1)}
export const ash = (x, y, o = {}) => withT(x, y, 0, 1, 1, () => {
  const g = o.k ?? 1, t = o.t ?? 0, w = 190 * (0.6 + 0.4 * g), h = 120 * g;
  ell(8, 12, w * 1.08, 26); fill(alpha("#06323f", 0.45));
  const an = (sd) => { const dr = sd > 0 ? (o.droop ?? 0) : 0, bx = sd * 44, tx = sd * 78 + dr * 62, ty = -h - 96 * g + dr * 150; ctx.beginPath(); ctx.moveTo(bx, -h * 0.7); ctx.quadraticCurveTo(bx + sd * 10, -h - 70 * g + dr * 10, tx, ty); stroke("#000000", 18.5); ell(tx, ty, 28, 28); fill("#ff5fa2"); ell(tx, ty, 28, 28); stroke("#000000", 15); ell(tx - 9, ty - 9, 7, 5.5, -0.6); fill(alpha("#ffffff", 0.85)); };
  if (g > 0.3) { an(-1); an(1); }
  const heap = [[-w, 8], [-w * 0.82, -h * 0.34], [-w * 0.46, -h * 0.74], [-w * 0.1, -h], [w * 0.3, -h * 0.82], [w * 0.7, -h * 0.4], [w, 8]];
  S(heap, true, 0.45); ctx.fillStyle = vgrad(-h, 10, [[0, "#c9cbd8"], [0.5, "#8d90a6"], [1, "#55586f"]]); ctx.fill();
  clipTo(() => S(heap, true, 0.45), () => { const r = rng(9); for (let i = 0; i < 46; i++) { const px = lerp(-w, w, r()), py = lerp(-h, 8, r()), pr = 3 + r() * 7; ell(px, py, pr, pr * 0.7); fill(r() < 0.5 ? alpha("#3b3d52", 0.55) : alpha("#eceef7", 0.6)); } ell(-w * 0.3, -h * 0.62, w * 0.34, h * 0.2, -0.4); fill(alpha("#ffffff", 0.3)); });
  S(heap, true, 0.45); stroke("#000000", 13);
  if (o.smoke) for (let i = 0; i < 3; i++) { const u = ((t * 0.55 + i / 3) % 1), sx = (i - 1) * 60 + Math.sin(t * 2 + i * 2) * 16 * u; ctx.globalAlpha = o.smoke * (1 - u) * 0.7; ctx.beginPath(); ctx.moveTo(sx, -h * 0.8 - u * 150); ctx.bezierCurveTo(sx + 26, -h * 0.8 - u * 150 - 30, sx - 26, -h * 0.8 - u * 150 - 62, sx + 4, -h * 0.8 - u * 150 - 96); stroke("#e6e8f5", 9 + u * 6); ctx.globalAlpha = 1; }
});
