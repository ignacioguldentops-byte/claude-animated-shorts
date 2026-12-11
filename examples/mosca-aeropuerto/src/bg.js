// Painted flat backgrounds and props: the airport men's room (two walls), the runway, the cockpit.
import { ctx, S, P, ell, rr, fill, stroke as stroke0, quad, withT, clipTo, dark, light, mix, alpha, lerp, clamp, TAU, hash, rng, vgrad, rgrad } from "./eng.js";
// Background linework is thin and softer than the characters' black line, as in the reference.
const INK = "#3d3348", LK = 0.6;
const stroke = (c = INK, w = 6, cap = "round") => stroke0(c, w * LK, cap);
const fs = (c, w = 6, ink = INK) => { fill(c); stroke(ink, w); };
const line = (x0, y0, x1, y1, c = INK, w = 6) => { ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1); stroke(c, w); };

export const FLOOR = 600;          // world y of the wall base
export const UR_X = [-640, -320, 0, 320, 640];
const TILE = "#35c4b6", TILE_D = "#27a79b", TILE_L = "#63d8cc", CREAM = "#fff0cc", ORANGE = "#ff8a3d", FL1 = "#ffd693", FL2 = "#ffb961";

const tiles = (x0, x1, y0, y1, sz, base, grout, seed = 1) => {
  rr(x0, y0, x1 - x0, y1 - y0, 0); fill(base);
  for (let x = Math.floor(x0 / sz) * sz; x < x1; x += sz) for (let y = Math.floor(y0 / sz) * sz; y < y1; y += sz) {
    const h = hash(x * 0.37 + y * 1.91 + seed);
    if (h > 0.8) { rr(x, y, sz, sz, 0); fill(alpha("#ffffff", 0.1)); } else if (h < 0.14) { rr(x, y, sz, sz, 0); fill(alpha("#0b5f58", 0.1)); }
    if (h > 0.62) { quad([x + 10, y + 30], [x + 10, y + 10], [x + 30, y + 10]); stroke(alpha("#ffffff", 0.3), 3.5); }
  }
  ctx.beginPath(); for (let x = Math.floor(x0 / sz) * sz; x <= x1; x += sz) { ctx.moveTo(x, y0); ctx.lineTo(x, y1); } for (let y = Math.floor(y0 / sz) * sz; y <= y1; y += sz) { ctx.moveTo(x0, y); ctx.lineTo(x1, y); } stroke(grout, 4, "butt");
};
// floor with a soft perspective: rows grow towards the viewer, columns fan out from a vanishing point
export const floor = (x0, x1, vpx = 0, wet = 0) => {
  const y0 = FLOOR, vpy = FLOOR - 520, rows = []; let y = y0;
  for (let i = 0; i < 12; i++) { rows.push(y); y += 46 * Math.pow(1.22, i); } rows.push(y);
  rr(x0 - 400, y0, x1 - x0 + 800, y - y0, 0); fill(FL1);
  const colW = 110, xAt = (c, yy) => vpx + c * colW * ((yy - vpy) / (y0 - vpy));
  for (let r = 0; r < rows.length - 1; r++) for (let c = Math.floor((x0 - vpx) / colW) - 6; c < (x1 - vpx) / colW + 6; c++) {
    if ((r + c) & 1) continue;
    P([[xAt(c, rows[r]), rows[r]], [xAt(c + 1, rows[r]), rows[r]], [xAt(c + 1, rows[r + 1]), rows[r + 1]], [xAt(c, rows[r + 1]), rows[r + 1]]]); fill(FL2);
  }
  ctx.beginPath(); rows.forEach((yy) => { ctx.moveTo(x0 - 400, yy); ctx.lineTo(x1 + 400, yy); }); stroke(alpha("#b86a1f", 0.35), 3, "butt");
  // shade near the wall, shine further out
  rr(x0 - 400, y0, x1 - x0 + 800, 70, 0); ctx.fillStyle = vgrad(y0, y0 + 70, [[0, alpha("#7a3d12", 0.32)], [1, alpha("#7a3d12", 0)]]); ctx.fill();
  line(x0 - 400, y0, x1 + 400, y0, INK, 6);
};
export const puddle = (x, y, k = 1, seed = 1, a = 1) => {
  const r = rng(seed), pts = []; for (let i = 0; i < 9; i++) { const an = (i / 9) * TAU, rad = (52 + r() * 26) * k; pts.push([x + Math.cos(an) * rad * 1.5, y + Math.sin(an) * rad * 0.42]); }
  ctx.globalAlpha = a; S(pts, true, 0.7); fill(alpha("#f7e45c", 0.86)); S(pts, true, 0.7); stroke(alpha("#b58a12", 0.8), 3.5);
  quad([x - 40 * k, y - 6 * k], [x - 10 * k, y - 14 * k], [x + 26 * k, y - 8 * k]); stroke(alpha("#ffffff", 0.85), 4); ctx.globalAlpha = 1;
};
export const sparkle = (x, y, r, t = 0, col = "#ffffff") => { const k = 0.6 + 0.4 * Math.sin(t * TAU); withT(x, y, t * 0.6, k, k, () => { S([[0, -r], [r * 0.2, -r * 0.2], [r, 0], [r * 0.2, r * 0.2], [0, r], [-r * 0.2, r * 0.2], [-r, 0], [-r * 0.2, -r * 0.2]], true, 0.05); fs(col, Math.min(3.5, r * 0.1)); }); };

// the etched fly. k = 1 is about 26 units long. detail levels grow with k (close-ups)
export const fly = (x, y, k = 1, rot = 0, opts = {}) => withT(x, y, rot, k, k, () => {
  const ink = opts.ink ?? "#201a24";
  // legs
  [[-1, -6, -15, -12], [-1, 0, -17, 2], [-1, 5, -14, 13], [1, -6, 15, -12], [1, 0, 17, 2], [1, 5, 14, 13]].forEach(([s, y0, x1, y1]) => { ctx.beginPath(); ctx.moveTo(s * 4, y0); ctx.lineTo(s * 9, (y0 + y1) / 2 - 2); ctx.lineTo(x1, y1); stroke(ink, 1.5); });
  // wings
  [[-1], [1]].forEach(([s]) => { withT(s * 3, -1, s * 0.5, 1, 1, () => { ell(s * 5, 9, 5.2, 11.5); fill(alpha("#cfe9ff", 0.75)); ell(s * 5, 9, 5.2, 11.5); stroke(ink, 1.1); line(s * 4, 0, s * 6, 18, alpha(ink, 0.6), 0.6); line(s * 3, 2, s * 8, 12, alpha(ink, 0.6), 0.6); }); });
  ell(0, 4, 5.2, 8.5); fill(ink);                       // abdomen
  for (let i = 0; i < 3; i++) { line(-4, 2 + i * 3.2, 4, 2 + i * 3.2, alpha("#6f7f96", 0.9), 0.7); }
  ell(0, -5, 4.6, 4.6); fill("#2e2836");                // thorax
  ell(0, -10.5, 3.6, 3); fill(ink);                      // head
  ell(-2.5, -11, 1.9, 2.2); fill("#b3262e"); ell(2.5, -11, 1.9, 2.2); fill("#b3262e");
  ell(-3, -11.6, 0.6, 0.7); fill("#ffffff"); ell(2, -11.6, 0.6, 0.7); fill("#ffffff");
  ell(-1.2, -6.5, 1.4, 1.1); fill(alpha("#ffffff", 0.35));
});

// urinal, elevation. origin: centre, rim top at y = 150, bottom y = 480.
export const urinal = (x, opts = {}) => withT(x, 0, 0, 1, 1, () => {
  // wall shadow, pipe and flush plate
  ctx.save(); ctx.translate(22, 16); S([[-92, 150], [0, 132], [92, 150], [104, 300], [72, 452], [0, 486], [-72, 452], [-104, 300]], true, 0.55); fill(alpha("#0b5f58", 0.3)); ctx.restore();
  rr(-11, 20, 22, 130, 4); fs("#c9d3de", 5); line(-4, 26, -4, 144, alpha("#ffffff", 0.8), 3);
  rr(-40, -34, 80, 60, 10); fs("#dfe6ee", 5); ell(0, -4, 15, 15); fs("#aab6c4", 4.5); ell(-4, -8, 5, 5); fill(alpha("#ffffff", 0.8));
  const body = () => S([[-92, 150], [0, 132], [92, 150], [104, 300], [72, 452], [0, 486], [-72, 452], [-104, 300]], true, 0.55);
  body(); fill("#ffffff");
  clipTo(body, () => {
    ctx.beginPath(); ctx.rect(34, 100, 100, 420); fill(alpha("#b9cde0", 0.55));           // side shade
    S([[-64, 196], [0, 180], [64, 196], [70, 320], [48, 420], [0, 446], [-48, 420], [-70, 320]], true, 0.55); fill("#dbe7f3");   // bowl
    clipTo(() => S([[-64, 196], [0, 180], [64, 196], [70, 320], [48, 420], [0, 446], [-48, 420], [-70, 320]], true, 0.55), () => {
      S([[-64, 196], [0, 180], [64, 196], [66, 240], [0, 224], [-66, 240]], true, 0.5); fill(alpha("#8fa9c4", 0.55));           // shadow under the rim
      ell(8, 330, 40, 86); fill(alpha("#ffffff", 0.5));
      if (opts.wet) { ell(0, 420, 44, 16); fill(alpha("#f7e45c", 0.75)); }
    });
    S([[-64, 196], [0, 180], [64, 196], [70, 320], [48, 420], [0, 446], [-48, 420], [-70, 320]], true, 0.55); stroke(alpha("#5c7896", 0.9), 4);
    quad([-80, 180], [-88, 290], [-66, 410]); stroke(alpha("#ffffff", 0.95), 7);
  });
  body(); stroke(INK, 6.5);
  // drain
  ell(0, 404, 17, 9); fs("#9fb0c2", 3.5); for (let i = -1; i <= 1; i++) { ell(i * 7, 404, 2, 2); fill(INK); }
  if (opts.fly !== false) fly(-20, 356, opts.flyK ?? 1.25, -0.35);
});
export const divider = (x) => { rr(x - 9, 60, 18, 440, 5); fs(ORANGE, 5.5); rr(x - 9, 60, 7, 440, 3); fill(alpha("#ffffff", 0.3)); rr(x + 12, 80, 14, 430, 4); fill(alpha("#0b5f58", 0.25)); };
export const wetSign = (x, y, k = 1) => withT(x, y, 0, k, k, () => {
  P([[-64, 0], [-18, -190], [18, -190], [64, 0]]); fs("#ffd400", 6); P([[30, 0], [18, -190], [34, -182], [84, -8]]); fs("#d9a800", 6);
  P([[0, -150], [-34, -78], [34, -78]]); fs("#ffffff", 4.5); rr(-4, -128, 8, 28, 3); fill(INK); ell(0, -90, 5, 5); fill(INK);
  // slipping figure
  ell(-8, -56, 7, 7); fill(INK); line(-6, -48, 6, -30, INK, 6); line(6, -30, 24, -34, INK, 5); line(6, -30, -4, -14, INK, 5); line(-6, -44, -22, -40, INK, 4.5); line(-4, -42, 12, -50, INK, 4.5);
});
export const mopBucket = (x, y, k = 1) => withT(x, y, 0, k, k, () => {
  ell(0, 6, 78, 16); fill(alpha("#7a3d12", 0.25));
  P([[-62, -120], [62, -120], [50, 0], [-50, 0]]); fs("#4f7df0", 6); P([[18, -120], [62, -120], [50, 0], [14, 0]]); fill(alpha("#1f3a99", 0.35)); P([[-62, -120], [62, -120], [50, 0], [-50, 0]]); stroke(INK, 6);
  ell(0, -120, 62, 15); fs("#8fd0ff", 6); ell(-16, -122, 26, 6); fill(alpha("#ffffff", 0.7));
  quad([-62, -116], [0, -210], [62, -116]); stroke("#c9d3de", 7); quad([-62, -116], [0, -210], [62, -116]); stroke(INK, 2);
  rr(-30, -80, 60, 34, 6); fs("#ffffff", 4); for (let i = 0; i < 3; i++) line(-20, -72 + i * 9, 20, -72 + i * 9, alpha(INK, 0.5), 3);
});
export const mop = (x, y, rot = 0, k = 1) => withT(x, y, rot, k, k, () => {
  rr(-7, -470, 14, 440, 6); fs("#e0a85a", 5); rr(-22, -44, 44, 26, 6); fs("#4f7df0", 5);
  for (let i = 0; i < 9; i++) { const xx = -40 + i * 10; quad([xx * 0.5, -20], [xx + Math.sin(i * 2.1) * 8, 20], [xx * 1.25 + Math.sin(i) * 6, 58 + (i % 3) * 8]); stroke(INK, 15); }
  for (let i = 0; i < 9; i++) { const xx = -40 + i * 10; quad([xx * 0.5, -20], [xx + Math.sin(i * 2.1) * 8, 20], [xx * 1.25 + Math.sin(i) * 6, 58 + (i % 3) * 8]); stroke(i % 2 ? "#f4efe2" : "#dcd6c4", 9); }
});

// ---- wall A: the urinals ----
export const wallA = (o = {}) => {
  const x0 = -1500, x1 = 1500;
  rr(x0, -1400, x1 - x0, 1400 - 250, 0); fill(CREAM);
  // ceiling lamps
  for (let i = -3; i <= 3; i++) { rr(i * 420 - 110, -760, 220, 30, 12); fs("#ffffff", 5); ctx.fillStyle = rgrad(i * 420, -730, 10, 330, [[0, alpha("#fff7b8", 0.5)], [1, alpha("#fff7b8", 0)]]); ctx.fillRect(i * 420 - 340, -740, 680, 420); }
  // direction sign
  rr(-250, -640, 500, 150, 22); fs("#2d5be3", 6); rr(-250, -640, 500, 60, 22); fill(alpha("#ffffff", 0.14));
  ctx.fillStyle = "#ffffff"; ctx.font = "800 62px Inter, sans-serif"; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText("PUERTAS A–D", 44, -562);
  withT(-204, -566, 0.9, 1.25, 1.25, () => planeIcon("#ffffff"));
  rr(x0, -250, x1 - x0, 36, 0); fill(ORANGE); line(x0, -250, x1, -250, INK, 5); line(x0, -214, x1, -214, INK, 5);
  tiles(x0, x1, -214, FLOOR, 80, TILE, TILE_D, 3);
  UR_X.forEach((x, i) => urinal(x, { fly: o.fly !== false, wet: o.wet }));
  [-800, -480, -160, 160, 480, 800].forEach((x) => divider(x));
};
// ---- wall B: sinks, mirrors, the door and a window to the apron ----
export const wallB = (o = {}) => {
  const x0 = -1500, x1 = 1500, t = o.t ?? 0;
  rr(x0, -1400, x1 - x0, 1400 - 250, 0); fill(CREAM);
  for (let i = -3; i <= 3; i++) { rr(i * 420 - 110 + 200, -760, 220, 30, 12); fs("#ffffff", 5); }
  // window with the apron: sky, a tail fin going by
  clipTo(() => rr(120, -660, 560, 330, 26), () => {
    ctx.fillStyle = vgrad(-660, -330, [[0, "#3aa0ff"], [1, "#bfe6ff"]]); ctx.fillRect(100, -680, 600, 370);
    cloud(260, -560, 0.9); cloud(560, -470, 0.7);
    withT(lerp(760, 60, (t * 0.07) % 1), -420, 0, 1, 1, () => { P([[0, 0], [60, -170], [120, -170], [150, 0]]); fs("#ff5d5d", 6); rr(-200, 0, 520, 120, 30); fs("#ffffff", 6); for (let i = 0; i < 6; i++) { rr(-170 + i * 62, 26, 34, 30, 10); fs("#3a6ea5", 4); } });
    rr(100, -350, 600, 30, 0); fill("#8ccf5a");
  });
  rr(120, -660, 560, 330, 26); stroke(INK, 7); line(400, -660, 400, -330, INK, 6); rr(104, -336, 592, 22, 8); fs("#ffffff", 5);
  rr(x0, -250, x1 - x0, 36, 0); fill(ORANGE); line(x0, -250, x1, -250, INK, 5); line(x0, -214, x1, -214, INK, 5);
  tiles(x0, x1, -214, FLOOR, 80, TILE, TILE_D, 7);
  // mirrors and sinks
  [-760, -420, -80].forEach((x, i) => {
    rr(x - 120, -150, 240, 300, 20); fs("#bfe9ff", 6.5); clipTo(() => rr(x - 120, -150, 240, 300, 20), () => { P([[x - 80, -150], [x - 20, -150], [x - 120, 30], [x - 120, -60]]); fill(alpha("#ffffff", 0.6)); P([[x + 20, -150], [x + 50, -150], [x - 90, 150], [x - 120, 150]]); fill(alpha("#ffffff", 0.35)); });
    rr(x - 120, -150, 240, 300, 20); stroke(INK, 6.5);
    rr(x - 130, 232, 260, 70, 22); fs("#ffffff", 6.5); ell(x, 246, 96, 20); fs("#dbe7f3", 4.5); rr(x - 9, 180, 18, 52, 6); fs("#c9d3de", 5); rr(x - 9, 176, 60, 16, 8); fs("#c9d3de", 5);
    rr(x - 24, 302, 48, 120, 8); fs("#f0f4f8", 6); rr(x + 150, -40, 36, 70, 10); fs("#ff7ab8", 5); rr(x + 158, 30, 20, 16, 4); fs("#ffffff", 4);
  });
  // hand dryer
  rr(840, -60, 150, 190, 26); fs("#f0f4f8", 6.5); rr(868, 80, 94, 26, 10); fs("#5a6675", 4.5); ell(915, 0, 30, 30); fs("#ff8a3d", 5);
  // door
  rr(-1300, -330, 330, 930, 12); fs("#ff8a3d", 7); rr(-1270, -290, 270, 380, 14); fs(light("#ff8a3d", 0.25), 5); rr(-1270, 130, 270, 420, 14); fs(light("#ff8a3d", 0.25), 5); ell(-1010, 150, 18, 18); fs("#ffe08a", 5);
  rr(-1215, -470, 160, 110, 18); fs("#2d5be3", 6); ell(-1135, -438, 16, 16); fill("#ffffff"); P([[-1160, -418], [-1110, -418], [-1118, -376], [-1152, -376]]); fill("#ffffff");
};
export const cloud = (x, y, k = 1, col = "#ffffff") => withT(x, y, 0, k, k, () => {
  const pts = [[-110, 20], [-84, -22], [-40, -30], [-12, -62], [42, -56], [66, -22], [112, -8], [116, 22]];
  S(pts, true, 0.6); fill(col); clipTo(() => S(pts, true, 0.6), () => { S(pts.map(([a, b]) => [a + 14, b + 20]), true, 0.6); ctx.globalCompositeOperation = "source-atop"; ell(0, 34, 150, 26); fill(alpha("#9cc8ee", 0.55)); ctx.globalCompositeOperation = "source-over"; });
  S(pts.slice(0, 8), false, 0.6); stroke(alpha("#6fa6d6", 0.9), 4);
});
export const planeIcon = (col = "#ffffff") => { P([[0, -30], [6, -10], [34, 6], [34, 12], [6, 6], [4, 22], [14, 30], [14, 34], [0, 30], [-14, 34], [-14, 30], [-4, 22], [-6, 6], [-34, 12], [-34, 6], [-6, -10]]); fill(col); };

// top view of an airliner, nose up (-y), about 520 long
export const planeTop = (k = 1, gear = 0) => {
  const body = "#ffffff", ac = "#ff5d5d";
  // wings
  P([[-30, -40], [-330, 110], [-330, 150], [-30, 70]]); fs("#e8eef5", 7); P([[30, -40], [330, 110], [330, 150], [30, 70]]); fs("#e8eef5", 7);
  [-1, 1].forEach((s) => { rr(s * 150 - 24, 10, 48, 92, 20); fs("#5a6675", 6); ell(s * 150, 18, 20, 10); fs("#2b2f3a", 4); P([[s * 300, 96], [s * 330, 110], [s * 330, 150], [s * 306, 142]]); fs(ac, 6); });
  // tail
  P([[-20, 200], [-120, 262], [-120, 286], [-18, 262]]); fs("#e8eef5", 7); P([[20, 200], [120, 262], [120, 286], [18, 262]]); fs("#e8eef5", 7);
  S([[0, -260], [34, -216], [42, -120], [42, 180], [20, 276], [0, 292], [-20, 276], [-42, 180], [-42, -120], [-34, -216]], true, 0.5); fs(body, 7);
  clipTo(() => S([[0, -260], [34, -216], [42, -120], [42, 180], [20, 276], [0, 292], [-20, 276], [-42, 180], [-42, -120], [-34, -216]], true, 0.5), () => { ctx.beginPath(); ctx.rect(14, -300, 60, 620); fill(alpha("#9fb0c2", 0.45)); rr(-60, 150, 120, 160, 0); fill(ac); });
  S([[0, -260], [34, -216], [42, -120], [42, 180], [20, 276], [0, 292], [-20, 276], [-42, 180], [-42, -120], [-34, -216]], true, 0.5); stroke(INK, 7);
  S([[-24, -212], [0, -234], [24, -212], [18, -196], [-18, -196]], true, 0.4); fs("#2d5be3", 5);
  rr(-6, 170, 12, 110, 6); fs(dark(ac, 0.8), 5);
};
// ---- runway seen from above and behind: a trapezoid to the horizon ----
export const runway = (o = {}) => {
  const hz = -260, t = o.t ?? 0;
  ctx.fillStyle = vgrad(-1300, hz, [[0, "#2f8cff"], [0.7, "#8fd0ff"], [1, "#d8f1ff"]]); ctx.fillRect(-1600, -1400, 3200, 1400 + hz);
  cloud(-330, -760, 1.5); cloud(380, -620, 1.2); cloud(-80, -480, 0.8); cloud(520, -930, 1.0);
  // far hills, terminal and tower
  S([[-1600, hz], [-900, hz - 120], [-500, hz - 50], [-120, hz - 150], [300, hz - 60], [760, hz - 140], [1600, hz]], true, 0.5); fill("#6fc46a");
  withT(-420, hz, 0, 1, 1, () => { rr(-250, -110, 420, 110, 10); fs("#ffd400", 6); for (let i = 0; i < 6; i++) { rr(-230 + i * 66, -84, 46, 46, 6); fs("#3a6ea5", 4.5); } rr(-250, -128, 420, 22, 6); fs("#ff5d5d", 5); rr(200, -330, 50, 330, 6); fs("#f0f4f8", 6); P([[160, -330], [290, -330], [270, -400], [180, -400]]); fs("#3a6ea5", 6); rr(170, -420, 110, 20, 6); fs("#ff5d5d", 5); line(225, -420, 225, -480, INK, 5); ell(225, -486, 8, 8); fill("#ff5d5d"); });
  // grass
  ctx.fillStyle = vgrad(hz, 1200, [[0, "#8fe06a"], [1, "#3fae4d"]]); ctx.fillRect(-1600, hz, 3200, 3200);
  for (let i = 0; i < 24; i++) { const yy = hz + 30 + i * i * 6.4; rr(-1600, yy, 3200, 10 + i * 2.2, 0); fill(alpha("#2f9441", 0.22)); }
  line(-1600, hz, 1600, hz, INK, 5);
  // runway: vanishing point (0, hz)
  const X = (u, yy) => u * ((yy - hz) / (1100 - hz));
  P([[X(-560, hz + 4), hz + 4], [X(560, hz + 4), hz + 4], [X(560, 2600), 2600], [X(-560, 2600), 2600]]); fs("#59606e", 7);
  clipTo(() => P([[X(-560, hz + 4), hz + 4], [X(560, hz + 4), hz + 4], [X(560, 2600), 2600], [X(-560, 2600), 2600]]), () => {
    for (let i = 0; i < 40; i++) { const a = hz + 12 + Math.pow(i / 26, 2.1) * 1500, b = hz + 12 + Math.pow((i + 0.5) / 26, 2.1) * 1500; P([[X(-16, a), a], [X(16, a), a], [X(16, b), b], [X(-16, b), b]]); fill("#ffffff"); }
    [-1, 1].forEach((s) => { P([[X(s * 520, hz), hz], [X(s * 500, hz), hz], [X(s * 500, 2600), 2600], [X(s * 520, 2600), 2600]]); fill("#ffffff"); });
    // piano keys at the threshold
    for (let i = -5; i <= 5; i++) { if (i === 0) continue; const a = 700, b = 900; P([[X(i * 84 - 26, a), a], [X(i * 84 + 26, a), a], [X(i * 84 + 26, b), b], [X(i * 84 - 26, b), b]]); fill("#ffffff"); }
    if (o.skid) { [-1, 1].forEach((s) => { P([[X(s * 70 - 12, 120), 120], [X(s * 70 + 12, 120), 120], [X(s * 70 + 14, 330), 330], [X(s * 70 - 14, 330), 330]]); fill(alpha("#15131a", 0.55 * o.skid)); }); }
  });
  // the giant painted fly in the touchdown zone (squashed by the perspective)
  if (o.fly !== false) withT(0, 250, 0, 1, 0.5, () => fly(0, 0, 9.5, 0));
  // edge lights
  for (let i = 0; i < 17; i++) { const yy = hz + 20 + Math.pow(i / 12, 2) * 1300; [-1, 1].forEach((s) => { ell(X(s * 600, yy), yy, 5 + i * 1.1, 5 + i * 1.1); fs((i + Math.floor(t / 6)) % 2 ? "#ffe08a" : "#ff8a3d", 3); }); }
};
// ---- cockpit: seen through the windscreen ----
export const cockpit = () => {
  ctx.fillStyle = vgrad(-900, 900, [[0, "#1d2b53"], [1, "#324a8a"]]); ctx.fillRect(-1200, -1300, 2400, 2600);
  // overhead panel
  rr(-420, -780, 840, 250, 30); fs("#2a355e", 7); for (let i = 0; i < 40; i++) { const x = -370 + (i % 10) * 82, y = -730 + Math.floor(i / 10) * 52; rr(x - 22, y - 13, 44, 26, 8); fs(["#ff5d5d", "#ffd400", "#63d8cc", "#f0f4f8", "#ff8a3d"][(i * 7) % 5], 4); }
  // seat
  rr(-250, -260, 500, 900, 90); fs("#5b4bd6", 7); rr(-190, -330, 380, 220, 70); fs("#6c5cf0", 7); rr(-250, -260, 120, 900, 50); fill(alpha("#ffffff", 0.08));
};
export const cockpitFront = (post = true) => {
  // instrument board and yoke in front of the pilot
  rr(-700, 330, 1400, 700, 60); fs("#2a355e", 8); rr(-700, 330, 1400, 60, 30); fill(alpha("#ffffff", 0.12));
  [[-380, 520, "#63d8cc"], [-160, 520, "#ffd400"], [160, 520, "#ff8a3d"], [380, 520, "#63d8cc"]].forEach(([x, y, c]) => { ell(x, y, 86, 86); fs("#101626", 6); ell(x, y, 66, 66); fs(c, 4); line(x, y, x + 40, y - 36, INK, 7); ell(x, y, 9, 9); fill(INK); });
  // frame of the windscreen
  ctx.beginPath(); ctx.rect(-1200, -1300, 2400, 2600); ctx.moveTo(-470, -830); ctx.lineTo(-560, 360); ctx.lineTo(560, 360); ctx.lineTo(470, -830); ctx.closePath(); ctx.fillStyle = "#e8eef5"; ctx.fill("evenodd");
  P([[-470, -830], [470, -830], [560, 360], [-560, 360]]); stroke(INK, 10);
  rr(-1200, 420, 2400, 900, 0); fill("#e8eef5"); line(-1200, 420, 1200, 420, INK, 8); rr(-1200, 500, 2400, 70, 0); fill("#ff5d5d"); line(-1200, 500, 1200, 500, INK, 6); line(-1200, 570, 1200, 570, INK, 6);
  if (post) line(-14, -830, -14, 360, INK, 8);
};
export { TILE, CREAM, ORANGE };
