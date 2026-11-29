// 3D sets for "La camiseta rosa": the Turin laundry courtyard (1903, and a washing machine today), the 1903 pitch in a
// park with the Alps behind, Savage's study and the Nottingham parlour (rooms in sets2.buildRoom kinds 2/3).
import * as THREE from "three";
import { NOINK } from "./ink";
import { ctex } from "./paint";
import { facadePainter } from "./paint2";
import { lam, add, box, ground, wall, repT, rc, el, ln, pg, mottle, vgrad } from "./kit";

export const CYX = 16000;   // courtyard: x CYX-4.5..CYX+4.5, z -4.5..4.5 (camera side open at +z)
export const PX = 18000;    // 1903 pitch: goal line at x = PX (faces +x)
const cyl = (r0: number, r1: number, h: number, x: number, y: number, z: number, seg = 18, open = false) => { const g = new THREE.CylinderGeometry(r0, r1, h, seg, 1, open); g.translate(x, y, z); return g; };

const cobbleT = () => repT(ctex("cobble", 512, 512, (g, r) => {
  g.fillStyle = "#8f8478"; g.fillRect(0, 0, 512, 512);
  for (let y = 0; y < 512; y += 32) for (let x = (y / 32) % 2 ? -24 : 0; x < 512; x += 48) {
    const c = ["#b8ab98", "#a89a86", "#c4b8a4", "#9c8f7e"][Math.floor(r() * 4)]; g.fillStyle = c; g.beginPath(); g.roundRect(x + 3, y + 3, 42, 26, 8); g.fill(); g.strokeStyle = "#5a5048"; g.lineWidth = 3; g.stroke();
  }
  mottle(g, r, 0, 0, 512, 512, 40, ["#6a6058", "#d8ccb8"], 10, 50, 0.2);
}));
const tubT = () => repT(ctex("tubwood", 256, 128, (g) => { for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? "#a8703f" : "#9a6436"; g.fillRect(i * 32, 0, 32, 128); g.fillStyle = "#5a3820"; g.fillRect(i * 32, 0, 3, 128); } g.fillStyle = "#4a4a52"; g.fillRect(0, 18, 256, 12); g.fillRect(0, 98, 256, 12); }));
const machineT = () => ctex("washer", 300, 400, (g) => {
  rc(g, 6, 6, 288, 388, "#f4f6f8", 8, 18); rc(g, 6, 6, 288, 70, "#e2e6ea", 6, 18);
  el(g, 60, 40, 16, 16, "#9aa3ad", 4); for (let i = 0; i < 3; i++) el(g, 120 + i * 34, 40, 8, 8, ["#57c07a", "#f2c64a", "#d9373a"][i], 3); rc(g, 230, 26, 46, 28, "#2a3350", 4, 4);
  el(g, 150, 230, 118, 118, "#c9ced6", 8); el(g, 150, 230, 92, 92, "#9fd6f2", 6); g.fillStyle = "rgba(255,255,255,0.5)"; g.beginPath(); g.ellipse(115, 195, 26, 16, -0.6, 0, 7); g.fill();
});
/** Alps + Turin roofs, domes and one tall spire on a transparent sky, for the 1903 pitch ring */
const alpsT = () => { const t = ctex("alpsRing", 4096, 640, (g, r) => {
  g.clearRect(0, 0, 4096, 640);
  const peaks = (y0: number, amp: number, step: number, col: string, snow: boolean, seed: number) => {
    let s = seed; const rr = () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };
    const pts: number[][] = [[0, 640]]; let x = 0; while (x <= 4096) { pts.push([x, y0 - amp * (0.4 + 0.6 * rr())]); x += step * (0.6 + 0.8 * rr()); pts.push([x, y0 - amp * 0.15 * rr()]); x += step * 0.5; }
    pts.push([4096, 640]); pg(g, pts, col, 5);
    if (snow) for (let i = 1; i < pts.length - 2; i += 2) { const [px, py] = pts[i], [qx, qy] = pts[i + 1] ?? pts[i]; if (y0 - py > amp * 0.6) pg(g, [[px - (px - pts[i - 1][0]) * 0.28, py + (pts[i - 1][1] - py) * 0.28], [px, py], [px + (qx - px) * 0.28, py + (qy - py) * 0.28], [px + 6, py + 40], [px - 8, py + 34]], "#f6f8fc", 3); }
  };
  peaks(420, 330, 150, "#8fa6c8", true, 11); peaks(470, 200, 120, "#7d96b8", true, 23);
  pg(g, [[0, 640], [0, 470], [900, 440], [1800, 460], [2800, 430], [4096, 460], [4096, 640]], "#7fa06a", 4);
  let x = -20; let s = 5; const rr = () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };
  while (x < 4120) { const w = 70 + rr() * 80, h = 50 + rr() * 90, base = 560; rc(g, x, base - h, w, h, ["#efd9a8", "#e8c98e", "#f2e2c4", "#d9a77a", "#e6d2b0"][Math.floor(rr() * 5)], 4);
    for (let k = 0; k < Math.floor(h / 30); k++) for (let j = 0; j < Math.max(1, Math.floor(w / 28)); j++) rc(g, x + 8 + j * 26, base - h + 10 + k * 30, 10, 16, "#6a6a8a", 2);
    pg(g, [[x - 4, base - h], [x + w / 2, base - h - 26], [x + w + 4, base - h]], "#c4553a", 4);
    if (rr() < 0.06) { const cx = x + w / 2; el(g, cx, base - h - 18, 38, 46, "#a8b8b0", 4, Math.PI, Math.PI * 2); ln(g, [[cx, base - h - 64], [cx, base - h - 92]], 5, "#3c3a4a"); }
    x += w; }
  { const cx = 2100, base = 470; pg(g, [[cx - 60, base], [cx - 50, base - 140], [cx - 30, base - 210], [cx, base - 380], [cx + 30, base - 210], [cx + 50, base - 140], [cx + 60, base]], "#d9cdb4", 5); for (let k = 0; k < 6; k++) ln(g, [[cx - 40 + k * 2, base - 30 - k * 30], [cx + 40 - k * 2, base - 30 - k * 30]], 3, "#8a7a6a"); el(g, cx, base - 384, 6, 6, "#e8c45a", 2); }
  for (let x2 = -20; x2 < 4130; x2 += 26 + r() * 20) { const h = 50 + r() * 60; el(g, x2, 600 - h * 0.4, 28 + r() * 22, h * 0.55, ["#3f7a3a", "#4a8a42", "#356a34", "#58944a"][Math.floor(r() * 4)], 4); }
  g.fillStyle = "#3f6a34"; g.fillRect(0, 610, 4096, 30);
}); t.wrapS = THREE.RepeatWrapping; return t; };
const meadowT = () => repT(ctex("meadow", 1024, 1024, (g, r) => {
  g.fillStyle = "#6fae4a"; g.fillRect(0, 0, 1024, 1024);
  mottle(g, r, 0, 0, 1024, 1024, 300, ["#5e9c3c", "#86bf58", "#9a9a52", "#7ab24e"], 20, 80, 0.35);
  for (let i = 0; i < 9000; i++) { g.fillStyle = r() < 0.5 ? "rgba(40,80,20,0.16)" : "rgba(210,235,150,0.14)"; g.fillRect(r() * 1024, r() * 1024, 3, 7); }
  for (let i = 0; i < 120; i++) { g.fillStyle = ["#fbfbf6", "#f2d24a", "#f29ac0"][i % 3]; g.beginPath(); g.arc(r() * 1024, r() * 1024, 3, 0, 7); g.fill(); }
}));

export type CourtRefs = { tub: THREE.Group; machine: THREE.Group };
export function buildCourt(R: THREE.Object3D): CourtRefs {
  const A = (g: THREE.BufferGeometry, m: THREE.Material, cast = false, G: THREE.Object3D = R) => add(G, g, m, cast);
  A(ground(CYX - 4.5, CYX + 4.5, -4.5, 6, 0, 9 / 1.5, 10.5 / 1.5), lam("cobble", () => ({ map: cobbleT() })));
  const pals = [{ wall: "#e8c98e", lite: "#f6e2b8", dark: "#b98f5a", shutter: "#3f6a4a", seed: 41 }, { wall: "#d9a77a", lite: "#f0c8a2", dark: "#a8744a", shutter: "#5a4a3a", seed: 42 }, { wall: "#e6d2b0", lite: "#f6eacc", dark: "#b8a07a", shutter: "#3f5a7a", seed: 43 }];
  const fac = (x0: number, z0: number, x1: number, z1: number, k: number) => {
    const wm = Math.hypot(x1 - x0, z1 - z0), h = 12, P = facadePainter(wm, h, { ...pals[k], shop: k }, false), key = `cyF${k}_${wm.toFixed(1)}`;
    const m = lam(key, () => ({ map: ctex(key, Math.round(P.w * 0.5), Math.round(P.h * 0.5), (g, r) => { g.save(); g.scale(0.5, 0.5); P.draw(g, r); g.restore(); }) }));
    A(wall(x0, z0, x1, z1, 0, h), m);
  };
  fac(CYX - 4.5, -4.5, CYX + 4.5, -4.5, 0); fac(CYX - 4.5, 6, CYX - 4.5, -4.5, 1); fac(CYX + 4.5, -4.5, CYX + 4.5, 6, 2);
  A(box(CYX - 5, 0, -5, CYX + 5, 12, -4.52), lam("cyBody", () => ({ color: "#b98f5a" })), true);
  for (const s of [-1, 1]) A(box(CYX + s * 4.52 - (s > 0 ? 0 : 0.5) + (s > 0 ? 0 : 0), 0, -4.5, CYX + s * 4.52 + (s > 0 ? 0.5 : 0), 12, 6), lam("cyBody", () => ({ color: "#b98f5a" })), true);
  // clotheslines across the courtyard (the shirts on them are cards staged per shot)
  const iron = lam("cyIron", () => ({ color: "#2c2a38" }));
  for (const [y, z] of [[2.55, -1.2], [3.6, -2.6], [6.9, -1.8], [10.1, -3.0]]) A(box(CYX - 4.5, y - 0.008, z - 0.008, CYX + 4.5, y + 0.008, z + 0.008), iron);
  // a stone basin along the back wall, a pump, a bench, baskets
  const stone = lam("cyStone", () => ({ color: "#cfc4b0" }));
  A(box(CYX + 1.6, 0, -4.5, CYX + 3.9, 0.75, -3.6), stone, true); A(box(CYX + 1.7, 0.6, -4.4, CYX + 3.8, 0.76, -3.7), lam("cyWater", () => ({ color: "#7fb8d8" })));
  A(box(CYX + 3.3, 0.75, -4.48, CYX + 3.42, 1.7, -4.36), iron, true); A(box(CYX + 3.2, 1.55, -4.48, CYX + 3.42, 1.62, -4.0), iron);
  A(box(CYX - 3.9, 0, -4.3, CYX - 2.3, 0.45, -3.9), lam("cyBench", () => ({ color: "#8a5630" })), true);
  for (const [x, z] of [[-3.4, -2.8], [2.9, -2.5]]) { A(cyl(0.3, 0.24, 0.32, CYX + x, 0.16, z, 16, false), lam("cyBasket", () => ({ color: "#c9a060" })), true); }
  // the 1903 washtub on a trestle; today's washing machine in its place
  const tub = new THREE.Group(), machine = new THREE.Group(); R.add(tub, machine);
  A(cyl(0.46, 0.38, 0.42, CYX, 0.66, -1.6, 22, true), lam("cyTub", () => ({ map: tubT(), side: THREE.DoubleSide })), true, tub);
  A(cyl(0.38, 0.38, 0.02, CYX, 0.46, -1.6, 22), lam("cyTubB", () => ({ color: "#6a4428" })), false, tub);
  { const w = new THREE.Mesh(new THREE.CircleGeometry(0.43, 24), lam("cySuds", () => ({ color: "#f2f6fb" }))); w.rotation.x = -Math.PI / 2; w.position.set(CYX, 0.8, -1.6); tub.add(w); }
  for (const [a, b] of [[-0.35, -0.3], [0.3, 0.35]]) for (const [c, d] of [[-1.95, -1.9], [-1.3, -1.25]]) A(box(CYX + a, 0, c, CYX + b, 0.46, d), lam("cyTrestle", () => ({ color: "#7a4a2a" })), true, tub);
  A(box(CYX - 0.45, 0.42, -1.98, CYX + 0.45, 0.47, -1.22), lam("cyTrestle", () => ({ color: "#7a4a2a" })), true, tub);
  A(box(CYX - 0.42, 0, -2.0, CYX + 0.42, 1.12, -1.25), lam("cyWasher", () => ({ color: "#eef1f4" })), true, machine);
  A(wall(CYX - 0.42, -1.245, CYX + 0.42, -1.245, 0.0, 1.12), lam("cyWasherF", () => ({ map: machineT() })), false, machine);
  return { tub, machine };
}

export function buildPitch(R: THREE.Object3D) {
  const A = (g: THREE.BufferGeometry, m: THREE.Material, cast = false) => add(R, g, m, cast);
  A(ground(PX - 14, PX + 46, -34, 34, 0, 60 / 8, 68 / 8), lam("meadow", () => ({ map: meadowT() })));
  const chalk = lam("pChalk", () => ({ color: "#f6f4e8" }));
  A(box(PX - 0.05, 0.002, -20, PX + 0.05, 0.008, 20), chalk); A(box(PX, 0.002, -9, PX + 5.5, 0.008, -8.9), chalk); A(box(PX, 0.002, 8.9, PX + 5.5, 0.008, 9), chalk); A(box(PX + 5.45, 0.002, -9, PX + 5.55, 0.008, 9), chalk);
  { const s = new THREE.Mesh(new THREE.CircleGeometry(0.12, 16), chalk); s.rotation.x = -Math.PI / 2; s.position.set(PX + 11, 0.006, 0); R.add(s); }
  // the goal: square wooden posts, a bar, a simple net
  const post = lam("pPost", () => ({ color: "#f2ede0" }));
  for (const z of [-3.66, 3.66]) A(box(PX - 0.07, 0, z - 0.07, PX + 0.07, 2.44, z + 0.07), post, true);
  A(box(PX - 0.07, 2.37, -3.73, PX + 0.07, 2.51, 3.73), post, true);
  const nm = new THREE.MeshLambertMaterial({ map: repT(ctex("pnet", 256, 256, (g) => { g.clearRect(0, 0, 256, 256); g.strokeStyle = "#f4f0e4"; g.lineWidth = 3; for (let i = 0; i <= 256; i += 32) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i, 256); g.stroke(); g.beginPath(); g.moveTo(0, i); g.lineTo(256, i); g.stroke(); } })), transparent: true, alphaTest: 0.3, side: THREE.DoubleSide });
  { const g = wall(PX - 1.6, 3.66, PX - 1.6, -3.66, 0, 2.2); const uv = g.getAttribute("uv") as THREE.BufferAttribute; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * 8, uv.getY(i) * 2.5); const m = new THREE.Mesh(g, nm); m.layers.set(NOINK); R.add(m); }
  // a low white rail round the field and a few trees
  const rail = lam("pRail", () => ({ color: "#f4f0e4" }));
  for (const z of [-22, 22]) { A(box(PX - 8, 0.75, z - 0.04, PX + 40, 0.82, z + 0.04), rail, true); for (let x = PX - 8; x <= PX + 40; x += 2.5) A(box(x - 0.04, 0, z - 0.04, x + 0.04, 0.82, z + 0.04), rail, true); }
  A(box(PX - 8.04, 0.75, -22, PX - 7.96, 0.82, 22), rail, true); for (let z = -22; z <= 22; z += 2.5) A(box(PX - 8.04, 0, z - 0.04, PX - 7.96, 0.82, z + 0.04), rail, true);
  const leafM = ["#3f7a3a", "#4a8a42", "#356a34", "#5a9a4a"].map((c, i) => lam("tLeaf" + i, () => ({ color: c }))), trunk = lam("tTrunk", () => ({ color: "#6a4a32" }));
  const tree = (x: number, z: number, s: number, i: number) => {
    A(cyl(0.18 * s, 0.26 * s, 3.2 * s, x, 1.6 * s, z, 8), trunk, true);
    for (let k = 0; k < 3; k++) { const g = new THREE.IcosahedronGeometry((1.5 + 0.4 * ((i + k) % 3)) * s, 1); g.translate(x + [0, 0.9, -0.8][k] * s, (3.6 + [0.6, 0, 0.2][k]) * s, z + [0, 0.5, -0.4][k] * s); A(g, leafM[(i + k) % 4], true); }
  };
  let i = 0;
  for (let z = -26; z <= 26; z += 5.2) tree(PX - 12 - (i % 2) * 2.5, z, 1.15, i++);
  for (let x = PX - 6; x <= PX + 42; x += 6.5) { tree(x, -26 - (i % 2) * 2, 1.1, i++); tree(x + 2.5, 26 + (i % 2) * 2, 1.1, i++); }
  const sk = alpsT(); sk.repeat.set(2, 1);
  const ring = new THREE.Mesh(new THREE.CylinderGeometry(110, 110, 40, 96, 1, true), new THREE.MeshBasicMaterial({ map: sk, transparent: true, alphaTest: 0.5, side: THREE.BackSide, fog: true }));
  ring.position.set(PX + 16, 16, 0); ring.rotation.y = 0.6; ring.layers.set(NOINK); R.add(ring);
  A(ground(PX - 120, PX + 150, -130, 130, -0.05, 24, 24), lam("pFar", () => ({ color: "#6a9e48" })));
}
void [vgrad];
