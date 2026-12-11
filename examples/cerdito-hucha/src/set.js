// The room (flat painted background with thin, soft lines) and the props, which are drawn with gradients, speculars and
// contact shadows: the user asked for one "bastante realista" object, as the hand in the reference.
import { ctx, S, P, ell, rr, fill, stroke, line, quad, withT, clipTo, lerp, clamp, TAU, alpha, dark, light, mix, rng, hash, vgrad, rgrad } from "./eng.js";

const BG = "#22405a";   // soft line colour of the background
const thin = (w = 3) => stroke(BG, w);
export const TABLE_Y = 400;   // back edge of the table top

const cloud = (x, y, k) => withT(x, y, 0, k, k, () => { const pts = [[-70, 14], [-52, -14], [-24, -18], [-6, -40], [28, -36], [44, -14], [72, -6], [74, 14]]; S(pts, true, 0.6); fill("#ffffff"); });
const lg = (x0, y0, x1, y1, stops) => { const g = ctx.createLinearGradient(x0, y0, x1, y1); stops.forEach(([t, c]) => g.addColorStop(t, c)); return g; };

export const room = (t = 0) => {
  // wall
  ctx.fillStyle = vgrad(-1300, 600, [[0, "#35c9b5"], [1, "#27ae9f"]]); ctx.fillRect(-1400, -1500, 3600, 2200);
  for (let x = -1400; x < 2200; x += 120) { ctx.fillStyle = alpha("#ffffff", 0.07); ctx.fillRect(x, -1500, 56, 2200); }
  for (let x = -1370; x < 2200; x += 120) for (let y = -1440; y < 600; y += 150) { withT(x, y + ((x / 120) & 1) * 75, 0.78, 1, 1, () => { rr(-9, -9, 18, 18, 4); fill(alpha("#ffffff", 0.16)); }); }
  // window
  clipTo(() => rr(-560, -640, 330, 430, 18), () => {
    ctx.fillStyle = vgrad(-640, -210, [[0, "#2f8cff"], [1, "#c9ecff"]]); ctx.fillRect(-580, -660, 380, 470);
    ell(-300, -560, 44, 44); fill("#fff3a8"); cloud(-470, -520, 0.8); cloud(-330, -420, 0.55);
    [[-560, 150, "#ff8a5c"], [-470, 110, "#ffd23f"], [-400, 180, "#ff6f91"], [-310, 130, "#9b7bff"]].forEach(([x, h, c]) => { rr(x, -210 - h, 86, h + 10, 4); fill(c); rr(x, -210 - h, 86, h + 10, 4); thin(2.5); for (let i = 0; i < 3; i++) for (let j = 0; j < Math.floor(h / 44); j++) { rr(x + 12 + i * 24, -200 - h + 14 + j * 40, 13, 20, 2); fill(alpha("#ffffff", 0.75)); } });
  });
  rr(-560, -640, 330, 430, 18); stroke("#ffffff", 16); rr(-568, -648, 346, 446, 22); thin(3); line(-395, -640, -395, -210, "#ffffff", 10); rr(-590, -214, 390, 26, 8); fill("#ffffff"); rr(-590, -214, 390, 26, 8); thin(3);
  [[-600, -1], [-250, 1]].forEach(([x, s]) => { S([[x - 40, -680], [x + 40, -680], [x + 46 + s * 10, -420], [x + 30, -200], [x - 30, -200], [x - 46 + s * 10, -420]], true, 0.4); fill("#ff6f6f"); S([[x - 40, -680], [x + 40, -680], [x + 46 + s * 10, -420], [x + 30, -200], [x - 30, -200], [x - 46 + s * 10, -420]], true, 0.4); thin(3); for (let i = -1; i <= 1; i++) line(x + i * 22, -670, x + i * 24, -210, alpha("#b83a3a", 0.5), 3); });
  rr(-660, -700, 520, 22, 10); fill("#8a5a2b"); rr(-660, -700, 520, 22, 10); thin(3);
  // calendar with crossed days
  rr(-170, -610, 170, 200, 10); fill("#fffdf5"); rr(-170, -610, 170, 50, 10); fill("#ff5a4f"); rr(-170, -610, 170, 200, 10); thin(3);
  for (let i = 0; i < 20; i++) { const x = -152 + (i % 5) * 31, y = -545 + Math.floor(i / 5) * 32; rr(x, y, 24, 24, 4); fill("#e9eef5"); if (i < 17) { line(x + 4, y + 4, x + 20, y + 20, "#ff5a4f", 3.5); line(x + 20, y + 4, x + 4, y + 20, "#ff5a4f", 3.5); } else if (i === 17) { ell(x + 12, y + 12, 13, 13); stroke("#2f6bff", 4); } }
  // shelf: globe, books, toy plane
  rr(90, -350, 420, 24, 8); fill("#b9772f"); rr(90, -350, 420, 24, 8); thin(3); P([[130, -326], [150, -326], [130, -290]]); fill("#8a5a2b"); P([[470, -326], [450, -326], [470, -290]]); fill("#8a5a2b");
  withT(180, -350, 0, 1, 1, () => { rr(-34, -14, 68, 14, 6); fill("#6b4a2b"); rr(-5, -36, 10, 26, 3); fill("#6b4a2b"); ctx.fillStyle = rgrad(-18, -112, 6, 78, [[0, "#9be2ff"], [0.6, "#2f8cff"], [1, "#1c4fb8"]]); ell(0, -92, 60, 60); ctx.fill();
    clipTo(() => ell(0, -92, 60, 60), () => { S([[-40, -130], [-8, -138], [6, -112], [-10, -92], [-34, -98]], true, 0.6); fill("#57d38c"); S([[14, -84], [40, -92], [50, -60], [26, -44], [10, -62]], true, 0.6); fill("#57d38c"); S([[-46, -70], [-24, -66], [-26, -44], [-44, -46]], true, 0.6); fill("#57d38c"); ell(-22, -116, 20, 12, -0.5); fill(alpha("#ffffff", 0.35)); });
    ell(0, -92, 60, 60); thin(3); ctx.beginPath(); ctx.ellipse(0, -92, 70, 70, 0, -1.2, 1.5); stroke("#d9a441", 5); });
  [[270, 112, "#ff5a4f"], [300, 96, "#ffd23f"], [328, 124, "#9b7bff"], [360, 104, "#ff8a5c"]].forEach(([x, h, c]) => { rr(x, -350 - h, 26, h, 4); fill(c); rr(x, -350 - h, 26, h, 4); thin(2.5); rr(x + 5, -350 - h + 14, 16, 8, 2); fill(alpha("#ffffff", 0.7)); });
  withT(440, -392, -0.22, 0.9, 0.9, () => { rr(-52, -12, 104, 24, 12); fill("#ffffff"); P([[-10, -8], [22, -8], [4, -46], [-12, -46]]); fill("#ff5a4f"); P([[-10, 8], [22, 8], [4, 40], [-12, 40]]); fill("#ff5a4f"); P([[-50, -6], [-36, -6], [-46, -30], [-54, -30]]); fill("#ff5a4f"); rr(-52, -12, 104, 24, 12); thin(2.5); for (let i = 0; i < 4; i++) { ell(-14 + i * 16, 0, 4, 4); fill("#2f6bff"); } });
  // floor to the right of the table, baseboard
  ctx.fillStyle = vgrad(560, 1100, [[0, "#f2a65a"], [1, "#d9853b"]]); ctx.fillRect(-1400, 560, 3600, 700); for (let x = -1400; x < 2200; x += 170) line(x, 560, x - 60, 1200, alpha("#a85f22", 0.45), 3);
  rr(-1400, 520, 3600, 44, 0); fill("#fffdf5"); line(-1400, 520, 2200, 520, BG, 3); line(-1400, 564, 2200, 564, BG, 3);
  // the big world map with the route, to the right
  withT(1080, -150, 0, 1, 1, () => {
    rr(-360, -330, 720, 470, 14); fill("#8fd6ff"); rr(-360, -330, 720, 470, 14); stroke("#fffdf5", 18); rr(-370, -340, 740, 490, 18); thin(3);
    clipTo(() => rr(-350, -320, 700, 450, 8), () => { const land = "#57d38c", l2 = "#3db877";
      S([[-300, -250], [-210, -280], [-150, -230], [-170, -150], [-220, -110], [-200, -40], [-240, -60], [-290, -150]], true, 0.6); fill(land);
      S([[-190, -10], [-140, -20], [-120, 60], [-160, 120], [-190, 60]], true, 0.6); fill(l2);
      S([[-40, -260], [40, -280], [60, -220], [20, -180], [-30, -200]], true, 0.6); fill(land);
      S([[-30, -150], [50, -160], [80, -60], [40, 60], [0, 40], [-40, -60]], true, 0.6); fill(l2);
      S([[80, -270], [260, -290], [320, -200], [280, -120], [180, -100], [110, -160]], true, 0.6); fill(land);
      S([[230, 20], [310, 10], [320, 80], [250, 90]], true, 0.6); fill(l2);
      ctx.setLineDash([16, 12]); S([[-10, -215], [-120, -90], [-160, 40], [10, -40], [200, -190], [275, 50]], false, 0.6); stroke("#ff3b3b", 6); ctx.setLineDash([]);
      [[-10, -215], [-160, 40], [10, -40], [200, -190], [275, 50]].forEach(([x, y], i) => { line(x, y, x, y - 30, BG, 3); ell(x, y - 36, 11, 11); fill(["#ff3b3b", "#ffd23f", "#9b7bff", "#ff8a5c", "#ff3b3b"][i]); ell(x - 3, y - 40, 3.5, 3.5); fill(alpha("#ffffff", 0.8)); }); });
  });
  // the packed suitcase with stickers and a sun hat
  withT(1090, 700, 0, 1, 1, () => {
    ell(0, 8, 230, 30); fill(alpha("#7a3d12", 0.3));
    rr(-200, -330, 400, 330, 34); ctx.fillStyle = lg(-200, 0, 200, 0, [[0, "#ff7a3d"], [0.7, "#ff5a2a"], [1, "#d9431a"]]); ctx.fill(); rr(-200, -330, 400, 330, 34); thin(3.5);
    for (let i = -1; i <= 1; i++) line(i * 100, -320, i * 100, -10, alpha("#b8350f", 0.5), 5);
    rr(-60, -372, 120, 50, 18); stroke("#3b2a55", 14); rr(-200, -200, 400, 22, 0); fill("#3b2a55"); rr(-26, -212, 52, 46, 8); fill("#ffd23f"); rr(-26, -212, 52, 46, 8); thin(3);
    withT(-120, -100, -0.2, 1, 1, () => { ell(0, 0, 44, 44); fill("#2f6bff"); ell(0, 0, 44, 44); stroke("#ffffff", 5); P([[-20, 10], [0, -22], [20, 10]]); fill("#ffffff"); });
    withT(110, -80, 0.15, 1, 1, () => { rr(-56, -34, 112, 68, 10); fill("#57d38c"); rr(-56, -34, 112, 68, 10); stroke("#ffffff", 5); ell(-18, 0, 16, 16); fill("#ffd23f"); line(10, -8, 40, -8, "#ffffff", 6); line(10, 10, 32, 10, "#ffffff", 6); });
    withT(20, -270, 0.1, 1, 1, () => { rr(-50, -26, 100, 52, 26); fill("#9b7bff"); rr(-50, -26, 100, 52, 26); stroke("#ffffff", 5); });
    withT(60, -350, -0.08, 1, 1, () => { ell(0, 6, 170, 30); fill("#ffe08a"); ell(0, 6, 170, 30); thin(3); S([[-80, 4], [-70, -60], [0, -84], [70, -60], [80, 4]], true, 0.5); fill("#ffe9a8"); S([[-80, 4], [-70, -60], [0, -84], [70, -60], [80, 4]], false, 0.5); thin(3); quad([-78, -6], [0, 14], [78, -6]); stroke("#ff5a4f", 12); });
  });
};
// the table, drawn over the man's lower body
export const table = () => {
  P([[-820, TABLE_Y], [600, TABLE_Y], [690, 730], [-900, 730]]); ctx.fillStyle = vgrad(TABLE_Y, 730, [[0, "#c98a45"], [1, "#e0a55c"]]); ctx.fill();
  clipTo(() => P([[-820, TABLE_Y], [600, TABLE_Y], [690, 730], [-900, 730]]), () => { for (let i = 0; i < 11; i++) { const y = TABLE_Y + 18 + i * i * 2.9; quad([-900, y], [-100 + i * 40, y + 10 - (i % 3) * 8], [700, y + 2]); stroke(alpha("#8a531f", 0.3), 3); } ctx.fillStyle = vgrad(TABLE_Y, TABLE_Y + 70, [[0, alpha("#5a3210", 0.35)], [1, alpha("#5a3210", 0)]]); ctx.fillRect(-900, TABLE_Y, 1600, 70); ell(-200, 640, 420, 60); fill(alpha("#ffffff", 0.1)); });
  P([[-820, TABLE_Y], [600, TABLE_Y], [690, 730], [-900, 730]]); thin(3.5);
  P([[-900, 730], [690, 730], [690, 800], [-900, 800]]); ctx.fillStyle = vgrad(730, 800, [[0, "#a8682c"], [1, "#8a531f"]]); ctx.fill(); P([[-900, 730], [690, 730], [690, 800], [-900, 800]]); thin(3.5);
  ctx.fillStyle = "#7a4a1c"; ctx.fillRect(-860, 800, 70, 600); ctx.fillRect(590, 800, 70, 600); ctx.fillStyle = alpha("#3b2a55", 0.25); ctx.fillRect(-900, 800, 1600, 40);
};

// ---------- props ----------
const shadow = (rx, ry, a = 0.42) => { ctx.save(); ctx.scale(1, ry / rx); ctx.fillStyle = rgrad(0, 0, rx * 0.2, rx, [[0, `rgba(70,30,8,${a})`], [1, "rgba(70,30,8,0)"]]); ctx.beginPath(); ctx.arc(0, 0, rx, 0, TAU); ctx.fill(); ctx.restore(); };
const PIGL = "#7a2846";
const pigBody = () => S([[-150, -112], [-128, -178], [-60, -218], [20, -224], [96, -196], [140, -140], [146, -92], [118, -40], [40, -16], [-50, -14], [-118, -40]], true, 0.5);
// the ceramic piggy bank; base centre at (x, y), about 330 wide. o.sq squash, o.wob wobble angle, o.crack 0..1
export const pig = (x, y, k = 1, o = {}) => withT(x, y, o.wob ?? 0, k, k * (o.sq ?? 1), () => {
  withT(0, 2, 0, 1, 1, () => shadow(200, 34));
  const leg = (lx, far) => { rr(lx - 24, -46, 48, 48, [10, 10, 16, 16]); ctx.fillStyle = vgrad(-46, 2, [[0, far ? "#d0668a" : "#f48fb0"], [1, far ? "#a8476a" : "#c75f85"]]); ctx.fill(); rr(lx - 24, -46, 48, 48, [10, 10, 16, 16]); stroke(PIGL, 2.6); rr(lx - 20, -8, 40, 9, 4); fill(alpha("#5a1a33", 0.45)); };
  leg(-70, true); leg(92, true);
  quad([-146, -120], [-190, -150], [-172, -108]); stroke("#e0709a", 9); quad([-172, -108], [-158, -84], [-184, -86]); stroke("#e0709a", 9);   // tail
  // far ear
  S([[30, -206], [44, -262], [86, -232], [76, -196]], true, 0.5); fill("#d0668a"); S([[30, -206], [44, -262], [86, -232], [76, -196]], true, 0.5); stroke(PIGL, 2.6);
  pigBody(); ctx.fillStyle = rgrad(-46, -176, 8, 250, [[0, "#ffe6ee"], [0.22, "#ffbccf"], [0.62, "#f58fb1"], [1, "#b9486f"]]); ctx.fill();
  clipTo(pigBody, () => {
    ell(10, -8, 170, 40); fill(alpha("#ffcf8a", 0.4));                                   // warm bounce from the table
    ell(120, -110, 70, 110); fill(alpha("#a33a62", 0.22));                                // form shadow
    [[-70, -96, 1], [-10, -70, 0.8], [-104, -140, 0.7]].forEach(([fx, fy, s], i) => withT(fx, fy, i, s, s, () => { for (let p = 0; p < 5; p++) { ell(Math.cos(p * TAU / 5) * 12, Math.sin(p * TAU / 5) * 12, 9.5, 9.5); fill(i === 1 ? "#ffe066" : "#6fb7ff"); } ell(0, 0, 6.5, 6.5); fill(i === 1 ? "#ff8a5c" : "#fff3a8"); }));   // painted flowers
    [[-36, -108], [-54, -60]].forEach(([lx, ly]) => { ell(lx, ly, 11, 5, 0.7); fill("#4fcf8f"); });
    ell(-66, -184, 62, 20, -0.42); ctx.fillStyle = rgrad(-66, -184, 2, 62, [[0, "rgba(255,255,255,0.95)"], [1, "rgba(255,255,255,0)"]]); ctx.fill();   // glaze highlights
    ell(-112, -128, 9, 16, 0.3); fill(alpha("#ffffff", 0.7)); quad([-120, -60], [-60, -28], [20, -24]); stroke(alpha("#ffffff", 0.35), 5);
  });
  pigBody(); stroke(PIGL, 3);
  leg(-104, false); leg(56, false);
  // near ear
  S([[-22, -214], [-20, -276], [30, -248], [34, -212]], true, 0.5); ctx.fillStyle = lg(-20, -276, 30, -212, [[0, "#ffb3c8"], [1, "#e87aa0"]]); ctx.fill(); S([[-22, -214], [-20, -276], [30, -248], [34, -212]], true, 0.5); stroke(PIGL, 2.8); S([[-10, -220], [-10, -256], [18, -240], [20, -218]], true, 0.5); fill(alpha("#c2557c", 0.7));
  // coin slot
  rr(-92, -214, 62, 12, 6); fill("#3a0f20"); rr(-92, -214, 62, 4, 2); fill(alpha("#ffffff", 0.35)); rr(-92, -214, 62, 12, 6); stroke(PIGL, 2);
  // snout
  ell(138, -118, 40, 46); ctx.fillStyle = rgrad(126, -134, 4, 56, [[0, "#ffd0dc"], [0.6, "#f9a3bf"], [1, "#cf6088"]]); ctx.fill(); ell(138, -118, 40, 46); stroke(PIGL, 2.8);
  ell(128, -118, 6.5, 11); fill("#5a1a33"); ell(152, -118, 6.5, 11); fill("#5a1a33"); ell(126, -124, 2.2, 3.5); fill(alpha("#ffffff", 0.7));
  // eyes: glossy black beads
  [[70, -164, 12], [108, -170, 9]].forEach(([ex, ey2, r]) => { ell(ex, ey2, r, r * 1.1); fill("#1a0a12"); ell(ex - r * 0.3, ey2 - r * 0.4, r * 0.34, r * 0.34); fill("#ffffff"); ell(ex + r * 0.3, ey2 + r * 0.4, r * 0.18, r * 0.18); fill(alpha("#ffffff", 0.6)); });
  ell(56, -126, 20, 12); fill(alpha("#ff5f8f", 0.45)); quad([84, -84], [108, -70], [130, -78]); stroke(PIGL, 3.2);
  if (o.crack) { ctx.globalAlpha = clamp(o.crack * 2); P([[-30, -220], [-12, -170], [-40, -130], [-8, -90], [-30, -40]], false); stroke("#5a1a33", 3.5); P([[-12, -170], [30, -150], [50, -110]], false); stroke("#5a1a33", 3); ctx.globalAlpha = 1; }
});
// hammer: the grip point is the origin, the handle goes up (-y), the steel head sits on top
export const hammer = (x, y, rot, k = 1) => withT(x, y, rot, k, k, () => {
  rr(-13, -250, 26, 300, 10); ctx.fillStyle = lg(-13, 0, 13, 0, [[0, "#e9b877"], [0.45, "#c98a45"], [1, "#8a531f"]]); ctx.fill();
  clipTo(() => rr(-13, -250, 26, 300, 10), () => { for (let i = 0; i < 7; i++) { quad([-8 + i * 3, -250], [-2 + i * 3 + (i % 2) * 6, -100], [-9 + i * 3.4, 50]); stroke(alpha("#6b3d12", 0.35), 1.6); } rr(-13, 4, 26, 46, 0); fill(alpha("#5a3210", 0.35)); });
  rr(-13, -250, 26, 300, 10); stroke("#4a2a0e", 2.6);
  const hd = () => { ctx.beginPath(); ctx.moveTo(-78, -296); ctx.lineTo(40, -296); ctx.lineTo(54, -306); ctx.lineTo(88, -300); ctx.lineTo(88, -236); ctx.lineTo(54, -230); ctx.lineTo(40, -240); ctx.lineTo(-78, -240); ctx.quadraticCurveTo(-92, -268, -78, -296); ctx.closePath(); };
  hd(); ctx.fillStyle = vgrad(-306, -230, [[0, "#f4f7fb"], [0.3, "#aeb9c6"], [0.55, "#6f7c8c"], [0.8, "#48525f"], [1, "#7c8896"]]); ctx.fill();
  clipTo(hd, () => { rr(-90, -292, 190, 9, 4); fill(alpha("#ffffff", 0.75)); rr(54, -310, 40, 90, 0); fill(alpha("#2b323c", 0.25)); rr(-22, -300, 44, 70, 0); fill(alpha("#2b323c", 0.18)); });
  hd(); stroke("#1f252d", 2.8);
});
export const coin = (x, y, r = 22, sy = 1, rot = 0) => withT(x, y, rot, 1, sy, () => { ell(0, 0, r, r); ctx.fillStyle = rgrad(-r * 0.3, -r * 0.3, 1, r * 1.3, [[0, "#fff6b8"], [0.5, "#ffd23f"], [1, "#c98a12"]]); ctx.fill(); ell(0, 0, r, r); stroke("#8a5a0a", 2.4); ell(0, 0, r * 0.72, r * 0.72); stroke(alpha("#8a5a0a", 0.6), 1.8); ell(-r * 0.3, -r * 0.34, r * 0.22, r * 0.14, -0.6); fill(alpha("#ffffff", 0.85)); });
// ceramic shards: pink glaze outside, white clay edge
const SH = [[[-40, -20], [10, -44], [46, -8], [20, 30], [-30, 24]], [[-30, -30], [30, -24], [40, 20], [-10, 36]], [[-24, -16], [20, -30], [34, 10], [-6, 28], [-34, 12]], [[-18, -24], [26, -10], [10, 26], [-26, 14]],
  [[-46, -10], [0, -34], [44, -14], [30, 22], [-20, 30]], [[-20, -20], [22, -18], [26, 16], [-14, 22]], [[-30, -8], [6, -30], [32, 0], [8, 26], [-24, 18]], [[-16, -14], [18, -16], [20, 12], [-12, 18]], [[-36, -18], [14, -30], [40, 6], [0, 30], [-34, 14]]];
export const shard = (i, x, y, rot, k = 1, withShadow = true) => { const p = SH[i % SH.length];
  if (withShadow) withT(x, y + 14 * k, 0, k, k, () => shadow(52, 12, 0.3));
  withT(x, y, rot, k, k, () => { P(p.map(([a, b]) => [a + 5, b + 6])); fill("#fff6ee"); P(p.map(([a, b]) => [a + 5, b + 6])); stroke(alpha(PIGL, 0.7), 1.6);
    P(p); ctx.fillStyle = lg(-40, -40, 40, 40, [[0, "#ffd0dc"], [0.5, "#f58fb1"], [1, "#c2557c"]]); ctx.fill(); clipTo(() => P(p), () => { ell(-10, -14, 26, 9, -0.5); fill(alpha("#ffffff", 0.6)); if (i % 3 === 0) { for (let q2 = 0; q2 < 5; q2++) { ell(8 + Math.cos(q2 * TAU / 5) * 9, 4 + Math.sin(q2 * TAU / 5) * 9, 7, 7); fill("#6fb7ff"); } } }); P(p); stroke(PIGL, 2.2); }); };
// the note: folded (open 0) to open (1); text shows when open
export const note = (x, y, rot, k = 1, open = 1, text = true) => withT(x, y, rot, k, k, () => {
  const h = lerp(120, 330, open), w = 400;
  withT(8, h / 2 + 10, 0, 1, 1, () => shadow(w * 0.56, 26, 0.3 * open + 0.1));
  rr(-w / 2, -h / 2, w, h, 6); ctx.fillStyle = lg(-w / 2, -h / 2, w / 2, h / 2, [[0, "#fffdf2"], [1, "#f3e9cf"]]); ctx.fill();
  clipTo(() => rr(-w / 2, -h / 2, w, h, 6), () => { for (let i = 1; i < 3; i++) { const yy = -h / 2 + (h * i) / 3; ctx.fillStyle = vgrad(yy - 10, yy + 10, [[0, "rgba(120,90,40,0)"], [0.5, "rgba(120,90,40,0.16)"], [1, "rgba(255,255,255,0.3)"]]); ctx.fillRect(-w / 2, yy - 10, w, 20); }
    if (text && open > 0.75) { const ga = clamp((open - 0.75) * 4), la = (i) => ga * (Array.isArray(text) ? text[i] ?? 1 : 1); ctx.globalAlpha = ga; ctx.fillStyle = "#1f3a8a"; ctx.textAlign = "left"; ctx.textBaseline = "middle"; ctx.font = "italic 700 40px Caladea, 'Bitstream Charter', serif";
      ["Cariño:", "cogí lo del cerdito.", "Ya he dado YO", "la vuelta al mundo.", "Te traje un imán."].forEach((s, i) => { ctx.globalAlpha = la(i); ctx.save(); ctx.translate(-w / 2 + 30, -h / 2 + 46 + i * 52); ctx.rotate((hash(i * 3.3) - 0.5) * 0.03); ctx.fillText(s, 0, 0); ctx.restore(); });
      ctx.globalAlpha = la(5); ctx.font = "italic 700 36px Caladea, serif"; ctx.fillStyle = "#e0245e"; ctx.fillText("♥ Marta", 4, h / 2 - 34); ctx.globalAlpha = 1; }
    ell(-w / 2 + 40, -h / 2 + 20, 80, 30); fill(alpha("#ffffff", 0.35)); });
  rr(-w / 2, -h / 2, w, h, 6); stroke("#a8946a", 2.2);
});
// souvenir fridge magnet
export const magnet = (x, y, rot = 0, k = 1) => withT(x, y, rot, k, k, () => {
  withT(6, 62, 0, 1, 1, () => shadow(96, 16, 0.35));
  const box = () => rr(-90, -62, 180, 124, 20);
  box(); fill("#ffffff"); clipTo(() => rr(-80, -52, 160, 104, 13), () => {
    ctx.fillStyle = vgrad(-52, 20, [[0, "#ff5f6d"], [0.55, "#ffb347"], [1, "#ffe08a"]]); ctx.fillRect(-90, -62, 180, 90); ell(20, 14, 30, 30); fill("#fff3a8");
    ctx.fillStyle = vgrad(14, 52, [[0, "#1fb5c9"], [1, "#0f7f99"]]); ctx.fillRect(-90, 14, 180, 50); for (let i = 0; i < 3; i++) line(-6 + i * 4, 24 + i * 9, 46 - i * 6, 24 + i * 9, alpha("#fff3a8", 0.7), 3);
    quad([-52, 52], [-58, 0], [-40, -30]); stroke("#3b2414", 7); [[-0.9, 34], [-0.3, 38], [0.4, 34], [2.6, 30], [3.3, 32]].forEach(([a, l]) => { quad([-40, -30], [-40 + Math.cos(a) * l * 0.6, -30 + Math.sin(a) * l * 0.6 - 10], [-40 + Math.cos(a) * l, -30 + Math.sin(a) * l]); stroke("#1f8a4c", 7); });
    ctx.fillStyle = "#ffffff"; ctx.font = "900 34px Inter, sans-serif"; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText("BALI", 30, -28);
    ell(-40, -44, 70, 16, -0.2); fill(alpha("#ffffff", 0.3)); });
  box(); stroke("#6b7785", 2.6); rr(-80, -52, 160, 104, 13); stroke(alpha("#6b7785", 0.6), 1.6);
});
export const sparkle = (x, y, r, t = 0, col = "#fff6a8") => { const k = 0.6 + 0.4 * Math.sin(t * TAU); withT(x, y, t * 0.6, k, k, () => { S([[0, -r], [r * 0.2, -r * 0.2], [r, 0], [r * 0.2, r * 0.2], [0, r], [-r * 0.2, r * 0.2], [-r, 0], [-r * 0.2, -r * 0.2]], true, 0.05); fill(col); S([[0, -r], [r * 0.2, -r * 0.2], [r, 0], [r * 0.2, r * 0.2], [0, r], [-r * 0.2, r * 0.2], [-r, 0], [-r * 0.2, -r * 0.2]], true, 0.05); stroke("#b8860b", Math.min(3, r * 0.08)); }); };
export const dust = (x, y, r, a = 1) => { ctx.globalAlpha = a; [[0, 0, 1], [-0.7, 0.2, 0.7], [0.7, 0.25, 0.75], [0.1, -0.5, 0.7]].forEach(([dx, dy, k]) => { ell(x + dx * r, y + dy * r, r * k, r * k * 0.85); fill("#fff1f5"); }); ctx.globalAlpha = 1; };
