// 3D sets for "Panenka": the modest Prague training ground (goal, fence, little wooden stand, clubhouse, trees,
// painted skyline ring), Antonín's bedroom and the German keeper's den. Boxes/quads + painted canvases; the ink pass
// draws the geometry edges.
import * as THREE from "three";
import { NOINK } from "./ink";
import { ctex } from "./paint";
import { facadePainter } from "./paint2";
import { lam, add, box, ground, wall, ceil, repT, rc, el, ln, pg, mottle, vgrad } from "./kit";

export const TX = 9000;          // training ground: goal line at x = TX (goal faces +x), penalty spot at TX + 11
export const SPOT: [number, number, number] = [TX + 11, 0, 0];
export const RX = 12000, DX = 14000; // bedroom, den (rooms x -2..2, z -2..2, h 2.7)
export const ROOM_LAMP_MATS: THREE.MeshBasicMaterial[] = [];
type G = CanvasRenderingContext2D;
const cyl = (r0: number, r1: number, h: number, x: number, y: number, z: number, seg = 16, open = false) => { const g = new THREE.CylinderGeometry(r0, r1, h, seg, 1, open); g.translate(x, y, z); return g; };
const hot = (c: [number, number, number]) => { const m = new THREE.MeshBasicMaterial({ color: new THREE.Color(...c) }); ROOM_LAMP_MATS.push(m); (m.userData as { hot: [number, number, number] }).hot = c; return m; };

// ---------------- textures ----------------
const grassT = () => repT(ctex("tgrass", 1024, 1024, (g, r) => {
  for (let i = 0; i < 2; i++) { g.fillStyle = i ? "#4f9a3c" : "#5aa646"; g.fillRect(i * 512, 0, 512, 1024); }
  mottle(g, r, 0, 0, 1024, 1024, 260, ["#3f8a30", "#6db552", "#4a9238", "#7cc060"], 20, 70, 0.35);
  for (let i = 0; i < 9000; i++) { g.fillStyle = r() < 0.5 ? "rgba(30,80,20,0.16)" : "rgba(190,235,140,0.14)"; g.fillRect(r() * 1024, r() * 1024, 3, 7); }
}));
/** white lines of one penalty area (x 0..18 m from the goal line, z -21..21) at 40 px/m, transparent elsewhere */
const linesT = () => ctex("tlines", 720, 1680, (g) => {
  g.clearRect(0, 0, 720, 1680); g.strokeStyle = "#f6f7ef"; g.lineWidth = 5; g.lineCap = "round";
  const X = (m: number) => m * 40, Z = (m: number) => 840 + m * 40;
  g.beginPath(); g.moveTo(X(0.06), Z(-21)); g.lineTo(X(0.06), Z(21)); g.stroke();
  g.strokeRect(X(0), Z(-9.16), 5.5 * 40, 18.32 * 40); g.strokeRect(X(0), Z(-20.16), 16.5 * 40, 40.32 * 40);
  g.beginPath(); g.arc(X(11), Z(0), 9.15 * 40, -0.93, 0.93); g.stroke();
  g.fillStyle = "#f6f7ef"; g.beginPath(); g.arc(X(11), Z(0), 9, 0, Math.PI * 2); g.fill();
});
/** worn earth in the goalmouth and round the spot: soft brown blotch with alpha */
const wornT = () => ctex("tworn", 512, 512, (g, r) => {
  g.clearRect(0, 0, 512, 512);
  for (let i = 0; i < 260; i++) { const a = r() * Math.PI * 2, d = Math.pow(r(), 0.7) * 200; g.globalAlpha = 0.1 + 0.16 * r(); g.fillStyle = ["#c9a878", "#b8946a", "#d4b484", "#a8865c"][Math.floor(r() * 4)];
    g.beginPath(); g.ellipse(256 + d * Math.cos(a), 256 + d * Math.sin(a) * 0.8, 10 + r() * 34, 6 + r() * 18, r() * 3, 0, Math.PI * 2); g.fill(); }
  g.globalAlpha = 1;
});
const netT = () => repT(ctex("tnet", 256, 256, (g) => {
  g.clearRect(0, 0, 256, 256); g.strokeStyle = "#ffffff"; g.lineWidth = 3;
  for (let i = 0; i <= 256; i += 32) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i, 256); g.stroke(); g.beginPath(); g.moveTo(0, i); g.lineTo(256, i); g.stroke(); }
}));
const fenceT = () => repT(ctex("tfence", 512, 256, (g, r) => {
  for (let i = 0; i < 8; i++) { g.fillStyle = ["#3f7a5a", "#457f60", "#3a7454", "#4a8565"][i % 4]; g.fillRect(i * 64, 0, 64, 256); g.fillStyle = "#24453a"; g.fillRect(i * 64, 0, 4, 256); }
  g.fillStyle = "#f2efe4"; g.fillRect(0, 96, 512, 30); g.fillStyle = "#d9373a"; g.fillRect(0, 126, 512, 10);
  mottle(g, r, 0, 0, 512, 256, 60, ["#8a7a5a", "#2c3a30", "#c9c4a8"], 6, 30, 0.25);
  for (let i = 0; i < 16; i++) { g.fillStyle = "#2c2a38"; g.beginPath(); g.arc(30 + i * 32, 20, 3, 0, 7); g.fill(); g.beginPath(); g.arc(30 + i * 32, 236, 3, 0, 7); g.fill(); }
}));
const plankT = () => repT(ctex("tplank", 256, 256, (g, r) => {
  for (let i = 0; i < 4; i++) { g.fillStyle = ["#9a6a40", "#a87648", "#8f6038", "#a06e44"][i]; g.fillRect(0, i * 64, 256, 64); g.fillStyle = "#5a3820"; g.fillRect(0, i * 64, 256, 4); }
  mottle(g, r, 0, 0, 256, 256, 30, ["#6a4428", "#c08a58"], 10, 40, 0.3);
}));
const roofTileT = () => repT(ctex("troof", 256, 256, (g) => {
  g.fillStyle = "#b8472e"; g.fillRect(0, 0, 256, 256);
  for (let y = 0; y < 256; y += 32) for (let x = (y / 32) % 2 ? -16 : 0; x < 256; x += 32) { g.fillStyle = "#c95a3a"; g.beginPath(); g.ellipse(x + 16, y + 26, 15, 22, 0, 0, Math.PI); g.fill(); g.strokeStyle = "#7a2a1c"; g.lineWidth = 3; g.stroke(); }
}));
/** the skyline ring: tree line at the bottom, Prague-ish roofs, spires, domes and a castle on a hill; sky = transparent */
const skylineT = () => { const t = ctex("tskyline", 4096, 640, (g, r) => {
  g.clearRect(0, 0, 4096, 640);
  const base = 560;
  // far hill with a castle (a long palace + a cathedral with spires) at x 2600..3500
  pg(g, [[2300, base], [2500, 330], [2800, 300], [3300, 300], [3600, 360], [3800, base]], "#7d9a8a", 5);
  rc(g, 2700, 210, 700, 110, "#efe6d2", 5); for (let i = 0; i < 18; i++) rc(g, 2720 + i * 38, 240, 14, 26, "#7a6a8a", 2);
  pg(g, [[2690, 212], [3410, 212], [3380, 186], [2720, 186]], "#5f8f86", 5);
  for (const [x, h] of [[2950, 260], [3040, 330], [3120, 300]] as [number, number][]) { rc(g, x - 22, 300 - h + 60, 44, h - 60, "#d9cdb4", 5); pg(g, [[x - 26, 302 - h + 60], [x, 302 - h - 30], [x + 26, 302 - h + 60]], "#4f7f78", 5); }
  // city: rows of narrow houses with red roofs, towers with dark spires, green domes
  const row = (y0: number, hmin: number, hmax: number, seed: number) => {
    let x = -20; const rr = (() => { let s = seed; return () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; }; })();
    while (x < 4120) {
      const w = 60 + rr() * 70, h = hmin + rr() * (hmax - hmin), wall = ["#efe2c6", "#f2d2a8", "#e8c9a0", "#f4e8d4", "#e9b98f", "#d9c8b0"][Math.floor(rr() * 6)];
      rc(g, x, y0 - h, w, h, wall, 4);
      for (let k = 0; k < Math.floor(h / 34); k++) for (let j = 0; j < Math.max(1, Math.floor(w / 30)); j++) rc(g, x + 10 + j * 28, y0 - h + 14 + k * 34, 12, 18, "#6a6a8a", 2);
      const rf = rr();
      if (rf < 0.65) pg(g, [[x - 4, y0 - h], [x + w / 2, y0 - h - 30 - rr() * 30], [x + w + 4, y0 - h]], ["#c4553a", "#b8472e", "#d0643f"][Math.floor(rr() * 3)], 4);
      else pg(g, [[x - 4, y0 - h], [x + 10, y0 - h - 26], [x + w - 10, y0 - h - 26], [x + w + 4, y0 - h]], "#b8472e", 4);
      if (rr() < 0.09) { const tx = x + w / 2, th = 120 + rr() * 90; rc(g, tx - 18, y0 - h - th + 40, 36, th - 40 + h * 0.2, "#d9cdb4", 4); pg(g, [[tx - 24, y0 - h - th + 42], [tx - 14, y0 - h - th - 40], [tx, y0 - h - th - 90], [tx + 14, y0 - h - th - 40], [tx + 24, y0 - h - th + 42]], "#3c3a4a", 4); el(g, tx, y0 - h - th - 92, 6, 6, "#e8c45a", 2); }
      else if (rr() < 0.06) { const tx = x + w / 2; el(g, tx, y0 - h - 10, 34, 40, "#5f9a86", 4, Math.PI, Math.PI * 2); ln(g, [[tx, y0 - h - 50], [tx, y0 - h - 80]], 5, "#3c3a4a"); }
      x += w;
    }
  };
  row(base - 40, 70, 150, 7); row(base, 60, 120, 19);
  // the tree line in front
  for (let x = -20; x < 4130; x += 26 + r() * 20) { const h = 60 + r() * 70; el(g, x, base + 40 - h * 0.5, 30 + r() * 24, h * 0.6, ["#3f7a3a", "#4a8a42", "#356a34", "#58944a"][Math.floor(r() * 4)], 4); }
  g.fillStyle = "#3f6a34"; g.fillRect(0, base + 30, 4096, 640 - base - 30);
}); t.wrapS = THREE.RepeatWrapping; return t; };
const wallpaperT = (key: string, bg: string, a: string, b: string) => repT(ctex("wp" + key, 256, 256, (g) => {
  g.fillStyle = bg; g.fillRect(0, 0, 256, 256);
  for (const [x, y] of [[64, 64], [192, 192], [192, 64], [64, 192]]) { el(g, x, y, 50, 50, a, 0); el(g, x, y, 32, 32, bg, 0); el(g, x, y, 18, 18, b, 0); }
  for (const [x, y] of [[128, 128], [0, 0], [256, 0], [0, 256], [256, 256], [128, 0], [0, 128]]) el(g, x, y, 10, 10, b, 0);
}));
const panelT = () => repT(ctex("dpanel", 256, 256, (g, r) => {
  g.fillStyle = "#6a4428"; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? "#73492b" : "#654027"; g.fillRect(i * 32, 0, 32, 256); g.fillStyle = "#3f2616"; g.fillRect(i * 32, 0, 3, 256); }
  mottle(g, r, 0, 0, 256, 256, 30, ["#4a2e1a", "#8a5a34"], 6, 30, 0.3);
}));
const floorT = () => repT(ctex("rfloor", 512, 512, (g, r) => {
  for (let y = 0; y < 8; y++) { let x = -r() * 200; while (x < 512) { const w = 120 + r() * 160; g.fillStyle = ["#b07a48", "#a8703f", "#ba8452", "#9e6a3c"][Math.floor(r() * 4)]; g.fillRect(x, y * 64, w, 64); g.fillStyle = "#6a4426"; g.fillRect(x, y * 64, 3, 64); x += w; } g.fillStyle = "#6a4426"; g.fillRect(0, y * 64, 512, 3); }
}));
const rugT = (key: string, a: string, b: string) => ctex("rug" + key, 512, 340, (g) => {
  rc(g, 8, 8, 496, 324, a, 6, 20); rc(g, 40, 40, 432, 260, b, 4, 14); rc(g, 80, 80, 352, 180, a, 4, 10);
  for (let i = 0; i < 6; i++) el(g, 136 + i * 48, 170, 14, 14, b, 3);
});
const blanketT = () => repT(ctex("rblanket", 256, 256, (g) => {
  g.fillStyle = "#3f6aa8"; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 4; i++) { g.fillStyle = "#f2c64a"; g.fillRect(i * 64 + 26, 0, 12, 256); g.fillRect(0, i * 64 + 26, 256, 12); g.fillStyle = "#d9373a"; g.fillRect(i * 64 + 30, 0, 4, 256); g.fillRect(0, i * 64 + 30, 256, 4); }
}));
/** night view through the window: deep blue sky, the moon, a row of roofs with a few lit windows */
const nightViewT = (key: string, spire: boolean) => ctex("nv" + key, 512, 512, (g, r) => {
  g.fillStyle = vgrad(g, 0, 512, "#0b1550", "#2d48a8"); g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 40; i++) { g.fillStyle = "#e8eeff"; g.fillRect(r() * 512, r() * 300, 3, 3); }
  el(g, 360, 120, 52, 52, "#fff4cc", 0); el(g, 340, 104, 10, 10, "#f0e2b0", 0); el(g, 378, 136, 14, 14, "#f0e2b0", 0);
  let x = -10; while (x < 520) { const w = 60 + r() * 60, h = 90 + r() * 110; rc(g, x, 512 - h, w, h, "#1c2456", 3); pg(g, [[x - 3, 512 - h], [x + w / 2, 512 - h - 40], [x + w + 3, 512 - h]], "#141a40", 3);
    for (let k = 0; k < 3; k++) if (r() < 0.5) rc(g, x + 12 + r() * (w - 30), 512 - h + 20 + r() * (h - 40), 14, 18, "#ffcf6a", 0); x += w; }
  if (spire) { rc(g, 120, 280, 34, 240, "#1c2456", 3); pg(g, [[114, 282], [137, 150], [160, 282]], "#141a40", 3); }
});
const posterT = () => ctex("rposter", 300, 420, (g) => {
  rc(g, 6, 6, 288, 408, "#f4ecd6", 6); rc(g, 30, 30, 240, 250, "#3f8a4a", 4);
  el(g, 150, 160, 70, 70, "#fbfaf6", 6); for (let i = 0; i < 5; i++) { const a = (i / 5) * Math.PI * 2; el(g, 150 + 44 * Math.cos(a), 160 + 44 * Math.sin(a), 13, 13, "#2a2230", 0); } el(g, 150, 160, 15, 15, "#2a2230", 0);
  for (let i = 0; i < 3; i++) rc(g, 40 + i * 80, 310, 60, 70, ["#d9373a", "#fbfaf6", "#1f4fa0"][i], 4);
});
const tvT = () => ctex("dtv", 256, 200, (g) => {
  g.fillStyle = "#9ab8c8"; g.fillRect(0, 0, 256, 200);
  const cols = ["#f2efe4", "#f2c64a", "#62b5e5", "#57a05a", "#e07a9a", "#d9373a", "#2b4fa8"]; cols.forEach((c, i) => { g.fillStyle = c; g.fillRect(i * 256 / 7, 0, 256 / 7 + 1, 140); });
  g.fillStyle = "#241726"; g.fillRect(0, 140, 256, 60); el(g, 128, 100, 40, 40, null, 6);
});

const dayViewT = (key: string, grey: boolean) => ctex("dv" + key, 512, 512, (g, r) => {
  g.fillStyle = vgrad(g, 0, 512, grey ? "#9aa6b8" : "#5f9ae0", grey ? "#d8dce4" : "#cfe3f6"); g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 3; i++) el(g, 80 + i * 170, 90 + (i % 2) * 40, 70, 26, grey ? "#e8eaf0" : "#ffffff", 0);
  let x = -10; while (x < 520) { const w = 60 + r() * 60, h = 110 + r() * 120; rc(g, x, 512 - h, w, h, grey ? ["#8a4a3a", "#7a4234", "#94523f"][Math.floor(r() * 3)] : ["#efd9a8", "#e8c98e", "#d9a77a"][Math.floor(r() * 3)], 3);
    pg(g, [[x - 3, 512 - h], [x + w / 2, 512 - h - 36], [x + w + 3, 512 - h]], grey ? "#4a4a56" : "#c4553a", 3);
    if (grey) { rc(g, x + w * 0.6, 512 - h - 50, 14, 40, "#6a4a3a", 3); for (let k = 0; k < 3; k++) el(g, x + w * 0.62 + k * 10, 512 - h - 70 - k * 22, 14 + k * 4, 10 + k * 3, "#c8ccd4", 0); }
    for (let k = 0; k < 4; k++) rc(g, x + 10 + (k % 2) * (w - 34), 512 - h + 20 + Math.floor(k / 2) * 50, 14, 22, "#6a6a8a", 2); x += w; }
});
const booksT = () => ctex("books", 300, 600, (g, r) => {
  g.fillStyle = "#4a2a16"; g.fillRect(0, 0, 300, 600);
  for (let s = 0; s < 5; s++) { const y = 20 + s * 118; let x = 10; while (x < 285) { const w = 12 + r() * 16, h = 70 + r() * 30; rc(g, x, y + 100 - h, w, h, ["#8a2f3a", "#2f4a7a", "#3f6a4a", "#c9a24a", "#6a4a8a", "#e9d9a8"][Math.floor(r() * 6)], 2); x += w + 1; } g.fillStyle = "#6a3f22"; g.fillRect(0, y + 100, 300, 14); }
});
const mapT = () => ctex("smap", 400, 280, (g) => {
  rc(g, 4, 4, 392, 272, "#c8901f", 6); rc(g, 20, 20, 360, 240, "#f2e6c4", 3);
  pg(g, [[60, 60], [120, 40], [150, 90], [130, 150], [90, 170], [70, 120]], "#c9d8a8", 3); pg(g, [[220, 150], [300, 130], [340, 200], [290, 240], [230, 220]], "#c9d8a8", 3);
  ln(g, [[110, 110], [180, 150], [270, 185]], 4, "#d9373a"); el(g, 110, 110, 7, 7, "#d9373a", 2); el(g, 270, 185, 7, 7, "#d9373a", 2);
});
const scarfT = () => ctex("bwscarf", 440, 120, (g) => { for (let i = 0; i < 11; i++) { g.fillStyle = i % 2 ? "#1c1a22" : "#fbfbf6"; g.fillRect(i * 40, 0, 40, 120); } g.strokeStyle = "#241726"; g.lineWidth = 6; g.strokeRect(3, 3, 434, 114); });
const pennantT = () => ctex("bwpennant", 200, 300, (g) => { g.clearRect(0, 0, 200, 300); pg(g, [[10, 10], [190, 10], [100, 290]], "#fbfbf6", 6); for (let i = 0; i < 4; i++) pg(g, [[10 + i * 45, 10], [32 + i * 45, 10], [100, 290]], "#1c1a22", 0); pg(g, [[10, 10], [190, 10], [100, 290]], null, 6); });

// ---------------- the training ground ----------------
export function buildTraining(R: THREE.Object3D) {
  const A = (g: THREE.BufferGeometry, m: THREE.Material, cast = false) => add(R, g, m, cast);
  const white = lam("tPost", () => ({ color: "#f7f7f2" })), wood = lam("tWood", () => ({ map: plankT() })), dark = lam("tDark", () => ({ color: "#3a2a22" }));
  A(ground(TX - 14, TX + 46, -34, 34, 0, 60 / 8, 68 / 8), lam("tGrass", () => ({ map: grassT() })));
  const lines = new THREE.Mesh(ground(TX, TX + 18, -21, 21, 0.006), new THREE.MeshLambertMaterial({ map: linesT(), transparent: true, depthWrite: false }));
  lines.layers.set(NOINK); lines.receiveShadow = true; R.add(lines);
  const wm = new THREE.MeshLambertMaterial({ map: wornT(), transparent: true, depthWrite: false });
  for (const [x, z, w, d] of [[TX + 2.2, 0, 6, 9], [TX + 11, 0, 3.2, 2.6], [TX + 0.3, 0, 2.2, 8]] as [number, number, number, number][]) { const m = new THREE.Mesh(ground(x - w / 2, x + w / 2, z - d / 2, z + d / 2, 0.004), wm); m.layers.set(NOINK); m.receiveShadow = true; R.add(m); }
  // the goal (posts at z +-3.66, bar 2.44 m, net 2 m deep behind x = TX)
  for (const z of [-3.66, 3.66]) A(box(TX - 0.06, 0, z - 0.06, TX + 0.06, 2.44, z + 0.06), white, true);
  A(box(TX - 0.06, 2.38, -3.72, TX + 0.06, 2.5, 3.72), white, true);
  for (const z of [-3.66, 3.66]) { A(box(TX - 2.03, 0, z - 0.03, TX - 1.97, 1.6, z + 0.03), white); A(box(TX - 2.03, 1.57, z - 0.03, TX - 0.05, 1.63, z + 0.03), white); }
  const nm = new THREE.MeshLambertMaterial({ map: netT(), transparent: true, alphaTest: 0.3, side: THREE.DoubleSide });
  const netQ = (g: THREE.BufferGeometry, tu: number, tv: number) => { const uv = g.getAttribute("uv") as THREE.BufferAttribute; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * tu, uv.getY(i) * tv); const m = new THREE.Mesh(g, nm); m.layers.set(NOINK); R.add(m); };
  netQ(wall(TX - 2, 3.66, TX - 2, -3.66, 0, 1.6), 7.32 / 0.22 / 4, 1.6 / 0.22 / 4);
  { const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute([TX, 2.44, -3.66, TX, 2.44, 3.66, TX - 2, 1.6, 3.66, TX - 2, 1.6, -3.66], 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute([0, 0, 1, 0, 1, 1, 0, 1], 2)); g.setIndex([0, 1, 2, 0, 2, 3]); g.computeVertexNormals(); netQ(g, 7.32 / 0.88, 2.2 / 0.88); }
  for (const s of [-1, 1]) { const z = s * 3.66, g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute([TX, 0, z, TX - 2, 0, z, TX - 2, 1.6, z, TX, 2.44, z], 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute([0, 0, 1, 0, 1, 0.66, 0, 1], 2)); g.setIndex([0, 1, 2, 0, 2, 3]); g.computeVertexNormals(); netQ(g, 2 / 0.88, 2.44 / 0.88); }
  // fence round the ground (x TX-9..TX+42, z -25..25), 1.15 m of painted boards
  const fm = lam("tFence", () => ({ map: fenceT() }));
  A(box(TX - 9.1, 0, -25, TX - 8.9, 1.15, 25, 1.15 * 2), fm, true); A(box(TX + 41.9, 0, -25, TX + 42.1, 1.15, 25, 2.3), fm, true);
  for (const z of [-25, 25]) A(box(TX - 9, 0, z - 0.1, TX + 42, 1.15, z + 0.1, 2.3), fm, true);
  // the little wooden stand on the +z side: three steps of benches, back wall, a slanted roof on posts
  const SZ = 26.2;
  for (let k = 0; k < 4; k++) A(box(TX + 3, 0, SZ + k * 0.7, TX + 27, 0.4 + k * 0.42, SZ + 0.7 + k * 0.7, 1), wood, true);
  A(box(TX + 3, 0, SZ + 2.8, TX + 27, 4.2, SZ + 3.0, 1), wood, true);
  const rf = new THREE.BoxGeometry(25, 0.14, 4.0); rf.rotateX(-0.22); rf.translate(TX + 15, 4.35, SZ + 1.4); A(rf, lam("tRoofTin", () => ({ color: "#6a7f9a" })), true);
  for (const x of [3.2, 11, 19, 26.8]) A(box(TX + x - 0.08, 0, SZ - 0.1, TX + x + 0.08, 3.95, SZ + 0.06), dark, true);
  for (const x of [3, 27]) A(box(TX + x - 0.1, 0, SZ, TX + x + 0.1, 4.2, SZ + 3.0, 1), wood, true);
  // clubhouse on the -z side: plaster facade, tiled hip roof, a little clock
  { const x0 = TX + 8, x1 = TX + 22, z = -28.5, h = 5.2;
    const P = facadePainter(x1 - x0, h, { wall: "#efd9a8", lite: "#f8ead0", dark: "#c4a46a", shutter: "#3f7a5a", seed: 31, shop: 0 }, false);
    const mt = lam("tClub", () => ({ map: ctex("tclubF", Math.round(P.w * 0.5), Math.round(P.h * 0.5), (g, r) => { g.save(); g.scale(0.5, 0.5); P.draw(g, r); g.restore(); }) }));
    A(box(x0, 0, z - 6, x1, h, z, 1), lam("tClubBody", () => ({ color: "#d9be86" })), true); A(wall(x0, z + 0.01, x1, z + 0.01, 0, h), mt);
    const roof = new THREE.CylinderGeometry(0.01, 9.8, 2.6, 4, 1); roof.rotateY(Math.PI / 4); roof.scale(1, 1, 0.45); roof.translate((x0 + x1) / 2, h + 1.3, z - 3); A(roof, lam("tRoofT", () => ({ map: roofTileT() })), true); }
  // floodlight poles at the corners (a modest club: four thin masts)
  for (const [x, z] of [[TX - 7, -23], [TX - 7, 23], [TX + 40, -23], [TX + 40, 23]]) { A(box(x - 0.15, 0, z - 0.15, x + 0.15, 16, z + 0.15), lam("tMast", () => ({ color: "#8f96a0" })), true); A(box(x - 1.2, 16, z - 0.3, x + 1.2, 17.2, z + 0.3), lam("tLampBox", () => ({ color: "#d9d6cf" }))); }
  // trees behind the fences: trunk + three ink-edged leaf balls
  const leafM = ["#3f7a3a", "#4a8a42", "#356a34", "#5a9a4a"].map((c, i) => lam("tLeaf" + i, () => ({ color: c }))), trunk = lam("tTrunk", () => ({ color: "#6a4a32" }));
  const tree = (x: number, z: number, s: number, i: number) => {
    A(cyl(0.18 * s, 0.26 * s, 3.2 * s, x, 1.6 * s, z, 8), trunk, true);
    for (let k = 0; k < 3; k++) { const g = new THREE.IcosahedronGeometry((1.5 + 0.4 * ((i + k) % 3)) * s, 1); g.translate(x + [0, 0.9, -0.8][k] * s, (3.6 + [0.6, 0, 0.2][k]) * s, z + [0, 0.5, -0.4][k] * s); A(g, leafM[(i + k) % 4], true); }
  };
  let i = 0;
  for (let z = -27; z <= 27; z += 3.4) tree(TX - 12 - (i % 2) * 2.2, z, 1.1 + 0.25 * ((i * 7) % 3) / 2, i++);
  for (let x = TX + 26; x <= TX + 44; x += 3.6) tree(x, -30 - (i % 2) * 2, 1.1, i++);
  for (let x = TX - 8; x <= TX + 6; x += 3.4) tree(x, -29 - (i % 2) * 1.8, 1.0, i++);
  for (let z = -27; z <= 27; z += 4) tree(TX + 46 + (i % 2) * 2, z, 1.15, i++);
  for (let x = TX - 8; x <= TX + 1; x += 3.4) tree(x, 29 + (i % 2) * 1.6, 1.05, i++);
  for (let x = TX + 29; x <= TX + 44; x += 3.4) tree(x, 29 + (i % 2) * 1.6, 1.05, i++);
  // painted skyline ring (Prague roofs, spires, the castle) round the whole ground
  const sk = skylineT(); sk.repeat.set(2, 1);
  const ring = new THREE.Mesh(new THREE.CylinderGeometry(95, 95, 34, 96, 1, true), new THREE.MeshBasicMaterial({ map: sk, transparent: true, alphaTest: 0.5, side: THREE.BackSide, fog: true }));
  ring.position.set(TX + 16, 13.5, 0); ring.rotation.y = 2.2; ring.layers.set(NOINK); R.add(ring);
  A(ground(TX - 100, TX + 130, -110, 110, -0.05, 24, 24), lam("tFar", () => ({ color: "#4a8a3c" })));
}

// ---------------- rooms: Antonín's bedroom (kind 0) and the German keeper's den (kind 1) ----------------
export function buildRoom(R: THREE.Object3D, x0: number, kind: 0 | 1 | 2 | 3) {
  const A = (g: THREE.BufferGeometry, m: THREE.Material, cast = false) => add(R, g, m, cast);
  const H = 2.7, k = ["b", "d", "s", "p"][kind];
  const WP: [string, string, string][] = [["#e9a35a", "#c96a2c", "#f6e2b8"], ["#7d9a5a", "#5f7f44", "#e9d9a8"], ["#5f7a5a", "#4a6248", "#c9b27a"], ["#b8504a", "#963a38", "#ecd9b0"]];
  const wp = lam(k + "Wall", () => ({ map: wallpaperT(k, ...WP[kind]) }));
  A(ground(x0 - 2, x0 + 2, -2, 2.6, 0, 4 / 1.6, 4.6 / 1.6), lam("rFloor", () => ({ map: floorT() })));
  A(wall(x0 - 2, -2, x0 + 2, -2, 0, H, 4 / 0.9, H / 0.9), wp);
  A(wall(x0 - 2, 2.6, x0 - 2, -2, 0, H, 4.6 / 0.9, H / 0.9), wp); A(wall(x0 + 2, -2, x0 + 2, 2.6, 0, H, 4.6 / 0.9, H / 0.9), wp);
  A(wall(x0 + 2, 2.6, x0 - 2, 2.6, 0, H, 4 / 0.9, H / 0.9), wp);
  A(ceil(x0 - 2, x0 + 2, -2, 2.6, H), lam("rCeil", () => ({ color: "#f2ead8" })));
  // shell (shadow casters) + skirting + picture rail
  A(box(x0 - 2.2, 0, -2.25, x0 + 2.2, H, -2.03), lam("rShell", () => ({ color: "#d9c8a8" })), true);
  const trim = lam(k + "Trim", () => ({ color: kind ? "#4a2e1a" : "#f4ecd6" })), K1 = kind === 1 || kind === 3, K2 = kind === 2;
  for (const [ax, az, bx, bz] of [[-2, -2, 2, -1.98], [-2, -2, -1.98, 2.6], [1.98, -2, 2, 2.6]]) { A(box(x0 + ax, 0, az, x0 + bx, 0.1, bz), trim); A(box(x0 + ax, 2.2, az, x0 + bx, 2.24, bz), trim); }
  if (kind) A(box(x0 - 2, 0, -1.99, x0 + 2, 1.0, -1.96, 0.5), lam("dPanel", () => ({ map: panelT() })));
  void K1;
  // window in the back wall (night view + frame + sill + curtains)
  const wx = kind === 0 ? x0 + 1.25 : x0 - 1.15;
  A(wall(wx - 0.5, -1.985, wx + 0.5, -1.985, 1.05, 2.05), new THREE.MeshBasicMaterial({ map: kind >= 2 ? dayViewT(k, kind === 3) : nightViewT(k, !kind), fog: false }));
  const frm = lam("rFrame", () => ({ color: "#fbf8f0" }));
  for (const [a, b, c, d] of [[-0.56, -0.5, 1.0, 2.1], [0.5, 0.56, 1.0, 2.1], [-0.56, 0.56, 2.04, 2.1], [-0.56, 0.56, 1.0, 1.06], [-0.03, 0.03, 1.05, 2.05], [-0.5, 0.5, 1.53, 1.57]]) A(box(wx + a, c, -1.99, wx + b, d, -1.94), frm);
  A(box(wx - 0.62, 0.98, -2.0, wx + 0.62, 1.02, -1.84), frm, true);
  const cur = lam(k + "Curtain", () => ({ color: ["#3f7a5a", "#c9a24a", "#8a2f3a", "#2f4a7a"][kind] }));
  for (const s of [-1, 1]) A(box(wx + s * 0.62 - 0.12, 0.9, -1.95, wx + s * 0.62 + 0.12, 2.2, -1.88), cur, true);
  A(box(wx - 0.8, 2.2, -1.96, wx + 0.8, 2.23, -1.9), lam("rRod", () => ({ color: "#c8901f" })));
  if (kind === 2) {
    // Savage's study, 1903: desk + chair, an oil lamp, an inkwell, a bookcase, a framed map
    const wood = lam("sDesk", () => ({ color: "#6a3f22" })), dk = lam("sDeskD", () => ({ color: "#4a2a16" }));
    A(box(x0 - 0.35, 0.72, -1.4, x0 + 1.25, 0.78, -0.8), wood, true);
    for (const [a, b] of [[-0.33, -1.38], [1.15, -1.38], [-0.33, -0.9], [1.15, -0.9]]) A(box(x0 + a, 0, b, x0 + a + 0.08, 0.72, b + 0.08), dk, true);
    A(box(x0 - 0.34, 0.1, -0.86, x0 + 1.24, 0.72, -0.82), dk, true);
    A(box(x0 + 0.1, 0.46, -1.98, x0 + 0.8, 1.15, -1.9), dk, true);
    A(cyl(0.07, 0.09, 0.05, x0 + 1.0, 0.805, -1.2), lam("rBrass", () => ({ color: "#c8901f" }))); A(cyl(0.05, 0.07, 0.18, x0 + 1.0, 0.92, -1.2, 14, true), lam("sGlass", () => ({ color: "#f2e6c0", side: THREE.DoubleSide })));
    const bl = new THREE.Mesh(new THREE.SphereGeometry(0.05, 12, 8), hot([3.2, 2.6, 1.6])); bl.position.set(x0 + 1.0, 0.9, -1.2); bl.layers.set(NOINK); R.add(bl);
    A(cyl(0.035, 0.035, 0.05, x0 - 0.15, 0.805, -1.15), lam("sInk", () => ({ color: "#1c1a22" })));
    A(box(x0 + 1.55, 0, -1.95, x0 + 1.98, 2.1, -0.6), wood, true);
    A(wall(x0 + 1.545, -0.62, x0 + 1.545, -1.93, 0.1, 2.05), lam("sBooks", () => ({ map: booksT() })));
    A(wall(x0 - 0.05, -1.985, x0 + 0.95, -1.985, 1.25, 1.95), lam("sMap", () => ({ map: mapT() })));
    A(ground(x0 - 1.2, x0 + 1.2, -0.9, 1.2, 0.005), lam("sRug", () => ({ map: rugT("s", "#8a2f3a", "#e9c46a") })));
  } else if (kind === 3) {
    // the Nottingham parlour: table with the crate, fireplace, a black-and-white scarf and pennant on the wall
    const wood = lam("pTable", () => ({ color: "#6a3f22" }));
    A(box(x0 - 0.55, 0.72, -1.4, x0 + 0.75, 0.78, -0.75), wood, true);
    for (const [a, b] of [[-0.52, -1.37], [0.65, -1.37], [-0.52, -0.85], [0.65, -0.85]]) A(box(x0 + a, 0, b, x0 + a + 0.07, 0.72, b + 0.07), wood, true);
    A(box(x0 - 2.0, 0, -1.4, x0 - 1.7, 1.25, -0.2), lam("pFire", () => ({ color: "#8a8478" })), true);
    A(box(x0 - 1.705, 0.15, -1.05, x0 - 1.69, 0.75, -0.55), lam("pFireHole", () => ({ color: "#1c1416" })));
    const fl = new THREE.Mesh(new THREE.BoxGeometry(0.02, 0.3, 0.36), hot([3.4, 1.6, 0.5])); fl.position.set(x0 - 1.68, 0.3, -0.8); fl.layers.set(NOINK); R.add(fl);
    A(box(x0 - 2.0, 1.25, -1.5, x0 - 1.6, 1.3, -0.1), wood, true);
    A(wall(x0 + 0.2, -1.985, x0 + 1.3, -1.985, 1.35, 1.65), lam("pScarf", () => ({ map: scarfT() })));
    A(wall(x0 + 1.4, -1.985, x0 + 1.9, -1.985, 1.2, 1.95), lam("pPennant", () => ({ map: pennantT(), transparent: true, alphaTest: 0.5 })));
    A(ground(x0 - 1.2, x0 + 1.2, -1.0, 1.2, 0.005), lam("pRug", () => ({ map: rugT("p", "#2f4a7a", "#e9d9a8") })));
  } else if (!kind) {
    // bed: head against the back wall, foot towards the camera (x -0.5..0.5, z -2..0)
    const bw = lam("bBed", () => ({ color: "#8a5630" }));
    A(box(x0 - 0.55, 0, -2.0, x0 + 0.55, 1.05, -1.9), bw, true); A(box(x0 - 0.55, 0, 0.02, x0 + 0.55, 0.62, 0.12), bw, true);
    A(box(x0 - 0.5, 0.2, -1.9, x0 + 0.5, 0.48, 0.02), lam("bSheet", () => ({ color: "#f6f2e6" })), true);
    A(box(x0 - 0.38, 0.48, -1.95, x0 + 0.38, 0.68, -1.78), lam("bPillow", () => ({ color: "#fbfaf4" })), true);
    // the blanket over his legs (z -1.45..0)
    A(box(x0 - 0.52, 0.46, -1.42, x0 + 0.52, 0.62, 0.04, 0.5), lam("bBlanket", () => ({ map: blanketT() })), true);
    // nightstand + lamp + radio, a wardrobe, a poster, a chair with the kit on it
    A(box(x0 + 0.7, 0, -1.95, x0 + 1.15, 0.55, -1.55), bw, true);
    A(cyl(0.05, 0.07, 0.04, x0 + 0.92, 0.57, -1.75), lam("rBrass", () => ({ color: "#c8901f" }))); A(cyl(0.015, 0.015, 0.3, x0 + 0.92, 0.72, -1.75), lam("rBrass", () => ({ color: "#c8901f" })));
    A(cyl(0.09, 0.17, 0.2, x0 + 0.92, 0.94, -1.75, 18, true), lam("bShade", () => ({ color: "#f2d48a", side: THREE.DoubleSide })));
    const bl = new THREE.Mesh(new THREE.SphereGeometry(0.06, 12, 8), hot([3.2, 2.6, 1.6])); bl.position.set(x0 + 0.92, 0.88, -1.75); bl.layers.set(NOINK); R.add(bl);
    A(box(x0 - 2.0, 0, -1.3, x0 - 1.45, 2.05, 0.1), lam("bWard", () => ({ color: "#a8703f" })), true);
    A(box(x0 - 1.46, 0.1, -1.25, x0 - 1.44, 1.95, -0.6), lam("bWardD", () => ({ color: "#94602f" }))); A(box(x0 - 1.46, 0.1, -0.55, x0 - 1.44, 1.95, 0.05), lam("bWardD", () => ({ color: "#94602f" })));
    A(wall(x0 - 0.3, -1.985, x0 + 0.3, -1.985, 1.3, 2.14), lam("bPoster", () => ({ map: posterT() })));
    A(ground(x0 - 1.1, x0 + 1.1, 0.2, 1.6, 0.005), lam("bRug", () => ({ map: rugT("b", "#c96a2c", "#f2c64a") })));
  } else {
    // armchair, floor lamp, TV on a cabinet, a shelf with a trophy and gloves
    const brown = lam("dChair", () => ({ color: "#8a3f2c" }));
    A(box(x0 - 1.85, 0, 0.6, x0 - 1.0, 0.45, 1.4), brown, true); A(box(x0 - 1.95, 0, 0.55, x0 - 1.75, 1.05, 1.45), brown, true);
    for (const z of [0.55, 1.35]) A(box(x0 - 1.85, 0.45, z, x0 - 1.0, 0.65, z + 0.1), brown, true);
    A(box(x0 + 1.2, 0, -1.95, x0 + 1.95, 0.55, -1.45), lam("dCab", () => ({ color: "#5a3a22" })), true);
    A(box(x0 + 1.3, 0.55, -1.9, x0 + 1.85, 1.0, -1.5), lam("dTvBody", () => ({ color: "#3a3644" })), true);
    A(wall(x0 + 1.36, -1.495, x0 + 1.79, -1.495, 0.62, 0.94), new THREE.MeshBasicMaterial({ map: tvT() }));
    A(box(x0 - 0.2, 2.02, -1.98, x0 + 1.3, 2.06, -1.78), lam("dShelf", () => ({ color: "#4a2e1a" })), true);
    A(cyl(0.012, 0.012, 1.5, x0 - 1.45, 0.75, -1.6), lam("rBrass", () => ({ color: "#c8901f" }))); A(cyl(0.12, 0.22, 0.28, x0 - 1.45, 1.6, -1.6, 18, true), lam("dShade", () => ({ color: "#f2e2b8", side: THREE.DoubleSide })));
    A(cyl(0.2, 0.2, 0.03, x0 - 1.45, 0.015, -1.6), lam("rBrass", () => ({ color: "#c8901f" })));
    const bl = new THREE.Mesh(new THREE.SphereGeometry(0.08, 12, 8), hot([3.2, 2.6, 1.6])); bl.position.set(x0 - 1.45, 1.55, -1.6); bl.layers.set(NOINK); R.add(bl);
    A(ground(x0 - 1.3, x0 + 1.3, -0.6, 1.4, 0.005), lam("dRug", () => ({ map: rugT("d", "#2f5a48", "#c9a24a") })));
  }
}
