// 3D sets for "El colchón": the Madrid pitch (1910, dry, the city behind), the Bilbao pitch (green hills), the English
// port street with the steamship, the sports shop (two stockings of the shelves), and the striped mattress.
import * as THREE from "three";
import { NOINK } from "./ink";
import { ctex } from "./paint";
import { facadePainter } from "./paint2";
import { lam, add, box, ground, wall, ceil, repT, rc, el, ln, pg, mottle, vgrad } from "./kit";

export const MX = 30000, BX = 34000, QX = 38000, HX = 42000;   // Madrid pitch, Bilbao pitch, port street, shop
const cyl = (r0: number, r1: number, h: number, x: number, y: number, z: number, seg = 18, open = false) => { const g = new THREE.CylinderGeometry(r0, r1, h, seg, 1, open); g.translate(x, y, z); return g; };

/** red-and-white mattress ticking */
export const tickingT = () => repT(ctex("ticking", 256, 256, (g, r) => {
  for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? "#d23b35" : "#f6f0e4"; g.fillRect(i * 32, 0, 32, 256); }
  for (let i = 0; i < 8; i++) { g.fillStyle = "rgba(120,20,20,0.25)"; g.fillRect(i * 32 + 14, 0, 3, 256); }
  mottle(g, r, 0, 0, 256, 256, 30, ["#ffffff", "#8a2020"], 8, 30, 0.08);
  for (let y = 16; y < 256; y += 64) for (let x = 16; x < 256; x += 64) { g.fillStyle = "#7a2222"; g.beginPath(); g.arc(x, y, 4, 0, 7); g.fill(); }
}));
const fieldT = (key: string, base: string, cols: string[]) => repT(ctex(key, 1024, 1024, (g, r) => {
  g.fillStyle = base; g.fillRect(0, 0, 1024, 1024);
  mottle(g, r, 0, 0, 1024, 1024, 300, cols, 20, 80, 0.35);
  for (let i = 0; i < 9000; i++) { g.fillStyle = r() < 0.5 ? "rgba(40,60,20,0.14)" : "rgba(230,230,160,0.12)"; g.fillRect(r() * 1024, r() * 1024, 3, 7); }
}));
/** ring backdrops: Madrid (flat ochre city, domes, a tall tower) and Bilbao (green hills, farmhouses, an iron bridge) */
const ringT = (kind: "madrid" | "bilbao") => { const t = ctex("ring_" + kind, 4096, 640, (g, r) => {
  g.clearRect(0, 0, 4096, 640);
  let s = kind === "madrid" ? 7 : 9; const rr = () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };
  if (kind === "bilbao") {
    for (const [y0, amp, col] of [[430, 260, "#5f9a5a"], [480, 180, "#4a8a48"]] as [number, number, string][]) { const pts: number[][] = [[0, 640]]; for (let x = 0; x <= 4096; x += 64) pts.push([x, y0 - amp * (0.45 + 0.35 * Math.sin(x / 380 + y0) + 0.2 * Math.sin(x / 97))]); pts.push([4096, 640]); pg(g, pts, col, 5); }
    for (let i = 0; i < 26; i++) { const x = rr() * 4096, y = 380 + rr() * 120; rc(g, x, y - 34, 50, 34, "#f4ecd6", 3); pg(g, [[x - 6, y - 34], [x + 25, y - 54], [x + 56, y - 34]], "#c4553a", 3); }
    { const y = 560; ln(g, [[1500, y], [2500, y]], 10, "#4a4a56"); for (let k = 0; k <= 10; k++) ln(g, [[1500 + k * 100, y], [1550 + k * 100, y - 60], [1600 + k * 100, y]], 5, "#4a4a56"); }
  } else {
    pg(g, [[0, 640], [0, 500], [1400, 480], [2800, 495], [4096, 485], [4096, 640]], "#b8a878", 4);
    let x = -20; while (x < 4120) { const w = 70 + rr() * 90, h = 50 + rr() * 110, base = 560; rc(g, x, base - h, w, h, ["#efd9a8", "#f2c88e", "#e6c49a", "#f4e2c4", "#d9a77a"][Math.floor(rr() * 5)], 4);
      for (let k = 0; k < Math.floor(h / 30); k++) for (let j = 0; j < Math.max(1, Math.floor(w / 28)); j++) rc(g, x + 8 + j * 26, base - h + 10 + k * 30, 10, 16, "#5a6a8a", 2);
      pg(g, [[x - 4, base - h], [x + w / 2, base - h - 18], [x + w + 4, base - h]], "#b8553a", 4);
      if (rr() < 0.05) { const cx = x + w / 2; el(g, cx, base - h - 14, 40, 48, "#8a9aa8", 4, Math.PI, Math.PI * 2); ln(g, [[cx, base - h - 62], [cx, base - h - 90]], 5, "#3c3a4a"); }
      if (rr() < 0.03) { const cx = x + w / 2; rc(g, cx - 18, base - h - 160, 36, 160, "#e6d2b0", 4); pg(g, [[cx - 22, base - h - 160], [cx, base - h - 220], [cx + 22, base - h - 160]], "#5a6a7a", 4); }
      x += w; }
  }
  for (let x2 = -20; x2 < 4130; x2 += 30 + r() * 24) { const h = 40 + r() * 50; el(g, x2, 610 - h * 0.4, 26 + r() * 20, h * 0.5, kind === "madrid" ? ["#6a8a3a", "#7a9a48", "#5a7a34"][Math.floor(r() * 3)] : ["#3f7a3a", "#4a8a42", "#356a34"][Math.floor(r() * 3)], 4); }
  g.fillStyle = kind === "madrid" ? "#7a8a48" : "#3f6a34"; g.fillRect(0, 615, 4096, 25);
}); t.wrapS = THREE.RepeatWrapping; return t; };

/** a 1910 pitch at x0 (goal at x0 facing +x), with a ring; the mattress lies at (x0 + 14, z 1.6) */
export function buildPitchX(R: THREE.Object3D, x0: number, kind: "madrid" | "bilbao"): THREE.Mesh {
  const A = (g: THREE.BufferGeometry, m: THREE.Material, cast = false) => add(R, g, m, cast);
  A(ground(x0 - 14, x0 + 46, -34, 34, 0, 60 / 8, 68 / 8), lam("field_" + kind, () => ({ map: kind === "madrid" ? fieldT("fM", "#8fae52", ["#a8a85a", "#7a9a48", "#c4b874", "#98b058"]) : fieldT("fB", "#5fa44a", ["#4f943c", "#76b85a", "#5a9a48", "#86c060"]) })));
  const chalk = lam("pChalk", () => ({ color: "#f6f4e8" }));
  A(box(x0 - 0.05, 0.002, -20, x0 + 0.05, 0.008, 20), chalk); A(box(x0, 0.002, -9, x0 + 5.5, 0.008, -8.9), chalk); A(box(x0, 0.002, 8.9, x0 + 5.5, 0.008, 9), chalk); A(box(x0 + 5.45, 0.002, -9, x0 + 5.55, 0.008, 9), chalk);
  const post = lam("pPost", () => ({ color: "#f2ede0" }));
  for (const z of [-3.66, 3.66]) A(box(x0 - 0.07, 0, z - 0.07, x0 + 0.07, 2.44, z + 0.07), post, true);
  A(box(x0 - 0.07, 2.37, -3.73, x0 + 0.07, 2.51, 3.73), post, true);
  const rail = lam("pRail", () => ({ color: "#f4f0e4" }));
  for (const z of [-22, 22]) { A(box(x0 - 8, 0.75, z - 0.04, x0 + 40, 0.82, z + 0.04), rail, true); for (let x = x0 - 8; x <= x0 + 40; x += 2.5) A(box(x - 0.04, 0, z - 0.04, x + 0.04, 0.82, z + 0.04), rail, true); }
  const leafM = ["#3f7a3a", "#4a8a42", "#356a34", "#5a9a4a"].map((c, i) => lam("tLeaf" + i, () => ({ color: c }))), trunk = lam("tTrunk", () => ({ color: "#6a4a32" }));
  const tree = (x: number, z: number, s: number, i: number) => {
    A(cyl(0.18 * s, 0.26 * s, 3.2 * s, x, 1.6 * s, z, 8), trunk, true);
    for (let k = 0; k < 3; k++) { const g = new THREE.IcosahedronGeometry((1.5 + 0.4 * ((i + k) % 3)) * s, 1); g.translate(x + [0, 0.9, -0.8][k] * s, (3.6 + [0.6, 0, 0.2][k]) * s, z + [0, 0.5, -0.4][k] * s); A(g, leafM[(i + k) % 4], true); }
  };
  let i = 0;
  for (let z = -26; z <= 26; z += 5.6) tree(x0 - 12 - (i % 2) * 2.5, z, 1.1, i++);
  for (let x = x0 - 6; x <= x0 + 42; x += 7) { tree(x, -26 - (i % 2) * 2, 1.05, i++); tree(x + 2.5, 26 + (i % 2) * 2, 1.05, i++); }
  const sk = ringT(kind); sk.repeat.set(2, 1);
  const ring = new THREE.Mesh(new THREE.CylinderGeometry(110, 110, 40, 96, 1, true), new THREE.MeshBasicMaterial({ map: sk, transparent: true, alphaTest: 0.5, side: THREE.BackSide, fog: true }));
  ring.position.set(x0 + 16, 16, 0); ring.rotation.y = 0.6; ring.layers.set(NOINK); R.add(ring);
  A(ground(x0 - 120, x0 + 150, -130, 130, -0.05, 24, 24), lam("pFar_" + kind, () => ({ color: kind === "madrid" ? "#8a9a52" : "#5a9444" })));
  // the striped mattress on the grass
  const tk = lam("ticking", () => ({ map: tickingT() }));
  const mat = new THREE.BoxGeometry(1.95, 0.2, 0.95, 1, 1, 1); mat.translate(x0 + 14, 0.1, 1.6);
  { const uv = mat.getAttribute("uv") as THREE.BufferAttribute; for (let k = 0; k < uv.count; k++) uv.setXY(k, uv.getX(k) * 2, uv.getY(k)); }
  return A(mat, tk, true);
}

/** the English port street: brick shops both sides, the quay and the steamship at the end (-z) */
export function buildPort(R: THREE.Object3D) {
  const A = (g: THREE.BufferGeometry, m: THREE.Material, cast = false) => add(R, g, m, cast);
  A(ground(QX - 3.5, QX + 3.5, -14, 6, 0, 7 / 1.5, 20 / 1.5), lam("cobble", () => ({ map: repT(ctex("cobble", 512, 512, (g, r) => {
    g.fillStyle = "#8f8478"; g.fillRect(0, 0, 512, 512);
    for (let y = 0; y < 512; y += 32) for (let x = (y / 32) % 2 ? -24 : 0; x < 512; x += 48) { g.fillStyle = ["#b8ab98", "#a89a86", "#c4b8a4", "#9c8f7e"][Math.floor(r() * 4)]; g.beginPath(); g.roundRect(x + 3, y + 3, 42, 26, 8); g.fill(); g.strokeStyle = "#5a5048"; g.lineWidth = 3; g.stroke(); }
  })) })));
  const pals = [{ wall: "#a8503a", lite: "#d8a888", dark: "#7a3424", shutter: "#2f4a3a", seed: 61 }, { wall: "#8f4a3a", lite: "#c89a7a", dark: "#6a3020", shutter: "#3a3a5a", seed: 62 }, { wall: "#b86a4a", lite: "#e0b898", dark: "#8a4430", shutter: "#2f5a4a", seed: 63 }];
  const fac = (x0: number, z0: number, x1: number, z1: number, k: number) => {
    const wm = Math.hypot(x1 - x0, z1 - z0), h = 11, P = facadePainter(wm, h, { ...pals[k % 3], shop: k }, false), key = `qF${k}_${wm.toFixed(1)}`;
    A(wall(x0, z0, x1, z1, 0, h), lam(key, () => ({ map: ctex(key, Math.round(P.w * 0.5), Math.round(P.h * 0.5), (g, r) => { g.save(); g.scale(0.5, 0.5); P.draw(g, r); g.restore(); }) })));
  };
  fac(QX - 3.5, 6, QX - 3.5, -2, 0); fac(QX - 3.5, -2, QX - 3.5, -10, 1); fac(QX + 3.5, -10, QX + 3.5, -2, 2); fac(QX + 3.5, -2, QX + 3.5, 6, 3);
  for (const s of [-1, 1]) A(box(QX + s * 3.52 + (s > 0 ? 0 : -0.5), 0, -10, QX + s * 3.52 + (s > 0 ? 0.5 : 0), 11, 6), lam("qBody", () => ({ color: "#7a3424" })), true);
  // quay edge, bollards, the sea, the steamship
  A(box(QX - 3.5, 0, -10.3, QX + 3.5, 0.02, -10), lam("qEdge", () => ({ color: "#cfc4b0" })));
  for (const x of [-2.5, 2.5]) A(cyl(0.16, 0.2, 0.55, QX + x, 0.28, -9.6, 12), lam("qBoll", () => ({ color: "#2c2a38" })), true);
  const sea = new THREE.Mesh(ground(QX - 200, QX + 200, -400, -10.3, -0.4), new THREE.MeshLambertMaterial({ map: repT(ctex("sea", 256, 256, (g, r) => { g.fillStyle = "#3f7ab8"; g.fillRect(0, 0, 256, 256); for (let i = 0; i < 80; i++) { g.strokeStyle = r() < 0.5 ? "#7fb0e0" : "#2f5a90"; g.lineWidth = 3; const x = r() * 256, y = r() * 256; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + 12, y - 6, x + 24, y); g.stroke(); } })) }));
  (sea.material as THREE.MeshLambertMaterial).map!.repeat.set(60, 60); sea.layers.set(NOINK); R.add(sea);
  const hull = lam("shipHull", () => ({ color: "#2c2a38" })), deck = lam("shipDeck", () => ({ color: "#f4ecd6" })), red = lam("shipRed", () => ({ color: "#c9373a" }));
  const sx = QX + 1.5, sz = -16;
  A(box(sx - 9, -0.4, sz - 1.8, sx + 9, 1.6, sz + 1.8), hull, true); A(box(sx - 9.02, 0.6, sz - 1.82, sx + 9.02, 0.75, sz + 1.82), red);
  A(box(sx - 5, 1.6, sz - 1.4, sx + 3, 3.0, sz + 1.4), deck, true);
  for (const dx of [-2.5, 0.5]) { A(cyl(0.5, 0.5, 3.2, sx + dx, 4.4, sz, 16), red, true); A(cyl(0.52, 0.52, 0.6, sx + dx, 5.8, sz, 16), lam("shipBlack", () => ({ color: "#1c1a22" }))); }
  A(box(sx + 5.5, 1.6, sz - 0.06, sx + 5.62, 8.5, sz + 0.06), hull); A(box(sx - 7.5, 1.6, sz - 0.06, sx - 7.38, 7.5, sz + 0.06), hull);
  for (let k = 0; k < 8; k++) { const p = new THREE.Mesh(new THREE.CircleGeometry(0.18, 12), lam("porthole", () => ({ color: "#ffe9a8" }))); p.position.set(sx - 7 + k * 1.9, 1.05, sz + 1.81); R.add(p); }
}

const shelfT = (key: string, red: boolean) => ctex("shelf_" + key, 1024, 640, (g, r) => {
  g.fillStyle = "#6a3f22"; g.fillRect(0, 0, 1024, 640);
  for (let s = 0; s < 4; s++) { const y = 40 + s * 150; g.fillStyle = "#4a2a16"; g.fillRect(0, y + 110, 1024, 20);
    let x = 20; while (x < 990) { const w = 70 + r() * 14, h = 26;
      for (let k = 0; k < 4; k++) { const yy = y + 104 - (k + 1) * h; if (red) { rc(g, x, yy, w, h - 2, "#f6f0e4", 3, 4); g.save(); g.beginPath(); g.rect(x, yy, w, h - 2); g.clip(); for (let q = 0; q < w; q += 18) { g.fillStyle = "#d23b35"; g.fillRect(x + q, yy, 9, h); } g.restore(); g.strokeStyle = "#241726"; g.lineWidth = 3; g.strokeRect(x, yy, w, h - 2); }
        else rc(g, x, yy, w, h - 2, ["#2f8a4a", "#e9b93c", "#6a4a8a", "#2c2a38", "#c96a2c", "#8fb8e8", "#e07a9a"][Math.floor(r() * 7)], 3, 4); }
      x += w + 10; } }
});
export type ShopRefs = { mixed: THREE.Mesh; red: THREE.Mesh };
/** the sports shop: shelves of folded shirts on the back wall, a counter, a window with the street */
export function buildShop(R: THREE.Object3D): ShopRefs {
  const A = (g: THREE.BufferGeometry, m: THREE.Material, cast = false) => add(R, g, m, cast);
  const x0 = HX, H = 2.8;
  A(ground(x0 - 2.5, x0 + 2.5, -2.2, 2.6, 0, 5 / 1.2, 4.8 / 1.2), lam("shopFloor", () => ({ map: repT(ctex("shopFloor", 256, 256, (g) => { for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) { g.fillStyle = (x + y) % 2 ? "#e9dcc6" : "#3a3644"; g.fillRect(x * 64, y * 64, 64, 64); } })) })));
  const wp = lam("shopWall", () => ({ map: repT(ctex("shopWall", 256, 256, (g) => { g.fillStyle = "#2f5a48"; g.fillRect(0, 0, 256, 256); for (let x = 0; x < 256; x += 32) { g.fillStyle = "#285040"; g.fillRect(x, 0, 14, 256); } })) }));
  A(wall(x0 - 2.5, -2.2, x0 + 2.5, -2.2, 0, H, 5 / 1.2, H / 1.2), wp); A(wall(x0 - 2.5, 2.6, x0 - 2.5, -2.2, 0, H, 4.8 / 1.2, H / 1.2), wp); A(wall(x0 + 2.5, -2.2, x0 + 2.5, 2.6, 0, H, 4.8 / 1.2, H / 1.2), wp);
  A(ceil(x0 - 2.5, x0 + 2.5, -2.2, 2.6, H), lam("shopCeil", () => ({ color: "#f2ead8" })));
  A(box(x0 - 2.7, 0, -2.45, x0 + 2.7, H, -2.23), lam("shopShell", () => ({ color: "#2f5a48" })), true);
  const mixed = A(wall(x0 - 2.0, -2.19, x0 + 2.0, -2.19, 0.3, 2.6), lam("shelfMixed", () => ({ map: shelfT("m", false) })));
  const red = A(wall(x0 - 2.0, -2.185, x0 + 2.0, -2.185, 0.3, 2.6), lam("shelfRed", () => ({ map: shelfT("r", true) })));
  // counter with a brass till
  A(box(x0 - 1.6, 0, -1.15, x0 + 1.6, 0.95, -0.75, 1), lam("shopCounter", () => ({ color: "#7a4a2a" })), true);
  A(box(x0 - 1.65, 0.95, -1.2, x0 + 1.65, 1.0, -0.7), lam("shopTop", () => ({ color: "#4a2a16" })), true);
  A(box(x0 + 0.9, 1.0, -1.1, x0 + 1.35, 1.32, -0.82), lam("rBrass", () => ({ color: "#c8901f" })), true);
  // a mannequin torso on a stand by the side wall
  A(cyl(0.02, 0.02, 1.1, x0 - 2.0, 0.55, 0.4, 8), lam("mStand", () => ({ color: "#2c2a38" })));
  const lampM = new THREE.MeshBasicMaterial({ color: new THREE.Color(3, 2.6, 1.8) });
  for (const dx of [-1.2, 1.2]) { A(box(x0 + dx - 0.01, 2.3, -0.4, x0 + dx + 0.01, H, -0.38), lam("cIron", () => ({ color: "#2c2a38" }))); const b = new THREE.Mesh(new THREE.SphereGeometry(0.13, 16, 10), lampM); b.position.set(x0 + dx, 2.2, -0.39); b.layers.set(NOINK); R.add(b); }
  void [vgrad, el, ln, pg];
  return { mixed, red };
}
