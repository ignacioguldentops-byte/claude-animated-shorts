// The world of "The Hair": a Naples café + alley, a plane cabin, a night sky and the stadium bowl. Same look modules as
// the bridge short (two-tone world, lit cards, ink, lens, grade) plus real point lights and a night preset.
// update(id, f, cam, scene) poses everything for shot id at frame f (pure function of id + f).
import * as THREE from "three";
import { Pool, Actor, Fx, SU } from "./pool";
import { NOINK } from "./ink";
import { TONE, CHAR, untone } from "./shade";
import { LIGHTS, LOOK, LightK } from "./lights";
import { ctex, rep, rng, grassHD, facadeHD, cloudHD } from "./paint";
import { Pen, figure, Char, Pose, fxBurst, fxContact, fxPuff, fxStars, fxRing, fxCloud, INK } from "./toon";
import { fxBall, fxCup, fxConfetti, fxFlash, fxQ, fxThink, fxShirt, fxBubbles, fxDrops, fxLetter, fxEnvelope, fxCrate } from "./props";
import { FPS, SHOTS, W, V3, camAt, smooth, clamp01, lerp, ramp, lampsAt, LINE_Y, LINE_Z, SX, NX } from "./story";
import { lam, add, box, ground, repT } from "./kit";
import { buildRoom, ROOM_LAMP_MATS } from "./sets2";
import { buildCourt, buildPitch, CourtRefs, CYX, PX } from "./sets3";
import { folk, STUDENT, SAVAGE, WASHER, WASHER_NOW, FRIEND, JUVE, NOTTS, JUVE_PINK, pinkAt, PINK } from "./cast";
const GX = 52.5;
const CKEY = new WeakMap<Char, string>();
const outQ = (x: number) => 1 - (1 - clamp01(x)) ** 3;
void [FPS, SU, rep, rng, grassHD, facadeHD, fxPuff, fxStars, fxRing, fxBall, fxCup, INK, W, box, fxCloud, outQ, fxCup, fxBurst, folk, clamp01];

// ---------------- painted textures ----------------
const pitchTex = () => ctex("pitch", 2100, 1360, (g) => {
  const S = 20; // px per metre
  for (let i = 0; i < 18; i++) { g.fillStyle = i % 2 ? "#3f7f34" : "#478c3a"; g.fillRect(i * 2100 / 18, 0, 2100 / 18 + 1, 1360); }
  const r = rng(7);
  for (let i = 0; i < 9000; i++) { g.fillStyle = r() < 0.5 ? "rgba(30,70,20,0.10)" : "rgba(170,220,120,0.10)"; g.fillRect(r() * 2100, r() * 1360, 3, 6); }
  g.strokeStyle = "#f4f6ee"; g.lineWidth = 0.14 * S;
  const X = (m: number) => 1050 + m * S, Z = (m: number) => 680 + m * S;
  g.strokeRect(X(-52.5), Z(-34), 105 * S, 68 * S);
  g.beginPath(); g.moveTo(X(0), Z(-34)); g.lineTo(X(0), Z(34)); g.stroke();
  g.beginPath(); g.arc(X(0), Z(0), 9.15 * S, 0, Math.PI * 2); g.stroke();
  for (const s of [-1, 1]) {
    g.strokeRect(s < 0 ? X(-52.5) : X(52.5 - 16.5), Z(-20.16), 16.5 * S, 40.32 * S);
    g.strokeRect(s < 0 ? X(-52.5) : X(52.5 - 5.5), Z(-9.16), 5.5 * S, 18.32 * S);
    g.beginPath(); g.arc(X(s * 41.5), Z(0), 9.15 * S, s < 0 ? -0.93 : Math.PI - 0.93, s < 0 ? 0.93 : Math.PI + 0.93); g.stroke();
    g.fillStyle = "#f4f6ee"; g.beginPath(); g.arc(X(s * 41.5), Z(0), 4, 0, Math.PI * 2); g.fill();
  }
  g.fillStyle = "#f4f6ee"; g.beginPath(); g.arc(X(0), Z(0), 5, 0, Math.PI * 2); g.fill();
});
const surroundTex = () => ctex("surround", 512, 512, (g, r) => {
  g.fillStyle = "#3d7a33"; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 4000; i++) { g.fillStyle = r() < 0.5 ? "rgba(30,70,20,0.12)" : "rgba(170,220,120,0.10)"; g.fillRect(r() * 512, r() * 512, 3, 5); }
});
/** stepped terraces packed with people: bean heads + shirts big enough to read, fan blocks by colour, stair aisles */
const crowdTex = () => ctex("crowd", 2048, 1024, (g, r) => {
  const rows = 12, rh = 1024 / rows;
  const blocks = [["#1c1a22", "#ffffff", "#1c1a22", "#f4f3ee"], ["#ffffff", "#e8e4da", "#1c1a22", "#f4f3ee"], ["#1c1a22", "#ffffff", "#f28cb8", "#f2c94c"], ["#ffffff", "#1c1a22", "#ffffff", "#e8e4da"]];
  const skins = ["#fde3cc", "#f1c9a2", "#e2b088", "#fff0e0", "#c99067"], hairs = ["#2a1d16", "#4a3426", "#16100c", "#8a5a34", "#d6b46a"];
  for (let y = 0; y < rows; y++) {
    g.fillStyle = y % 2 ? "#5a5670" : "#625e7a"; g.fillRect(0, y * rh, 2048, rh);
    g.fillStyle = "#3d3a52"; g.fillRect(0, y * rh + rh * 0.84, 2048, rh * 0.16);
    for (let x = 6; x < 2048; x += 36 + r() * 8) {
      const blk = blocks[Math.floor(x / 512) % 4], c = blk[Math.floor(r() * blk.length)], up = r() < 0.22;
      const cx = x + 16, by = y * rh + rh * 0.86, hy = by - rh * 0.56 - (up ? 6 : 0);
      g.fillStyle = "#241726"; g.beginPath(); g.ellipse(cx, by - rh * 0.2, 17, rh * 0.3, 0, 0, Math.PI * 2); g.fill();
      g.fillStyle = c; g.beginPath(); g.ellipse(cx, by - rh * 0.2, 14, rh * 0.27, 0, 0, Math.PI * 2); g.fill();
      if (up) { g.strokeStyle = "#241726"; g.lineWidth = 5; g.beginPath(); g.moveTo(cx - 12, by - rh * 0.34); g.lineTo(cx - 20, hy - 18); g.moveTo(cx + 12, by - rh * 0.34); g.lineTo(cx + 20, hy - 18); g.stroke(); }
      g.fillStyle = "#241726"; g.beginPath(); g.arc(cx, hy, 16, 0, Math.PI * 2); g.fill();
      g.fillStyle = skins[Math.floor(r() * skins.length)]; g.beginPath(); g.arc(cx, hy, 13, 0, Math.PI * 2); g.fill();
      g.fillStyle = hairs[Math.floor(r() * hairs.length)]; g.beginPath(); g.arc(cx, hy - 2, 13, Math.PI * 1.05, Math.PI * 1.95); g.fill();
    }
    if (r() < 0.7) { const fx = r() * 1900, fy = y * rh + 2; g.fillStyle = "#241726"; g.fillRect(fx - 3, fy - 3, 96, 46);
      if (r() < 0.65) { for (let q = 0; q < 6; q++) { g.fillStyle = q % 2 ? "#1c1a22" : "#ffffff"; g.fillRect(fx + q * 15, fy, 15, 40); } }
      else { g.fillStyle = "#2f8a4a"; g.fillRect(fx, fy, 30, 40); g.fillStyle = "#ffffff"; g.fillRect(fx + 30, fy, 30, 40); g.fillStyle = "#d64a3c"; g.fillRect(fx + 60, fy, 30, 40); } }
  }
  for (const ax of [0, 1024]) { g.fillStyle = "#cfc9bd"; g.fillRect(ax, 0, 44, 1024); for (let y = 0; y < 1024; y += rh / 2) { g.fillStyle = "#8d8a9a"; g.fillRect(ax, y, 44, 5); } }
});
/** the noon shadow of the roof on the pitch: hard curved edge + the spidery shadow of the hanging speaker rig */
const roofShadeTex = () => ctex("roofShade2", 1024, 512, (g) => {
  g.fillStyle = "#ffffff"; g.fillRect(0, 0, 1024, 512);
  g.fillStyle = "#6f78c4";
  g.beginPath(); g.moveTo(0, 0); g.lineTo(1024, 0); g.lineTo(1024, 296);
  for (let i = 32; i >= 0; i--) { const x = (i / 32) * 1024; g.lineTo(x, 300 + 26 * Math.cos((x / 1024 - 0.5) * 3.0)); }
  g.closePath(); g.fill();
  g.strokeStyle = "#6f78c4"; g.lineCap = "round"; // the "spider"
  g.fillStyle = "#6f78c4"; g.beginPath(); g.ellipse(560, 404, 26, 18, 0, 0, Math.PI * 2); g.fill();
  g.lineWidth = 5; for (let i = 0; i < 8; i++) { const a = (i / 8) * Math.PI * 2 + 0.2; g.beginPath(); g.moveTo(560, 404); g.lineTo(560 + Math.cos(a) * 250, 404 + Math.sin(a) * 110); g.stroke(); }
});
/** restaurant textures */
const checkTex = () => ctex("check", 256, 256, (g) => { for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) { g.fillStyle = (x + y) % 2 ? "#e9dcc6" : "#7a2f3a"; g.fillRect(x * 64, y * 64, 64, 64); } });
const wallpaperTex = () => ctex("wallpaper", 256, 512, (g) => {
  g.fillStyle = "#a8433f"; g.fillRect(0, 0, 256, 512);
  for (let x = 0; x < 256; x += 64) { g.fillStyle = "#96383a"; g.fillRect(x, 0, 30, 512); }
  g.fillStyle = "#5a3324"; g.fillRect(0, 340, 256, 172); g.fillStyle = "#6e4230"; for (let x = 6; x < 256; x += 64) g.fillRect(x, 356, 52, 140);
  g.fillStyle = "#3d2218"; g.fillRect(0, 332, 256, 12);
});
const boardTex = () => ctex("boards", 1024, 64, (g) => {
  const cols = ["#d23b35", "#ffffff", "#1f4fa0", "#f2c230", "#2f8a4a", "#ffffff"];
  for (let i = 0; i < 12; i++) {
    g.fillStyle = cols[i % 6]; g.fillRect(i * 1024 / 12, 0, 1024 / 12, 64);
    g.fillStyle = cols[(i + 2) % 6]; g.fillRect(i * 1024 / 12 + 14, 22, 1024 / 12 - 28, 20); // abstract shapes, no brands
  }
});
const roofTex = () => ctex("roofband", 512, 128, (g) => {
  g.fillStyle = "#d9d6cf"; g.fillRect(0, 0, 512, 128);
  for (let x = 0; x < 512; x += 32) { g.fillStyle = "#b5b1aa"; g.fillRect(x, 0, 4, 128); }
});
const netTex = () => ctex("net2", 256, 256, (g) => {
  g.clearRect(0, 0, 256, 256); g.strokeStyle = "#ffffff"; g.lineWidth = 2;
  for (let i = 0; i <= 256; i += 32) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i, 256); g.stroke(); g.beginPath(); g.moveTo(0, i); g.lineTo(256, i); g.stroke(); }
});
const dirtTex = () => ctex("dirt", 1024, 1024, (g, r) => {
  g.fillStyle = "#b98d5c"; g.fillRect(0, 0, 1024, 1024);
  for (let i = 0; i < 900; i++) { const c = ["#a77c4e", "#c79c69", "#9c7247", "#cfa877"][Math.floor(r() * 4)]; g.fillStyle = c; g.beginPath(); g.ellipse(r() * 1024, r() * 1024, 10 + r() * 40, 6 + r() * 20, r() * 3, 0, Math.PI * 2); g.fill(); }
  for (let i = 0; i < 2500; i++) { g.fillStyle = r() < 0.5 ? "#7d5a3a" : "#e2c9a0"; g.fillRect(r() * 1024, r() * 1024, 3 + r() * 4, 3 + r() * 3); }
  g.fillStyle = "rgba(90,60,35,0.25)"; g.fillRect(300, 0, 60, 1024); g.fillRect(660, 0, 60, 1024); // wheel ruts
});
const tinTex = () => ctex("tin", 256, 256, (g, r) => {
  for (let x = 0; x < 256; x += 16) { g.fillStyle = "#9aa0a6"; g.fillRect(x, 0, 8, 256); g.fillStyle = "#7c8288"; g.fillRect(x + 8, 0, 8, 256); }
  for (let i = 0; i < 30; i++) { g.fillStyle = "rgba(150,80,40,0.35)"; g.beginPath(); g.ellipse(r() * 256, r() * 256, 8 + r() * 20, 5 + r() * 12, 0, 0, Math.PI * 2); g.fill(); }
});
const plasterTex = (key: string, col: string) => ctex("plaster" + key, 512, 512, (g, r) => {
  g.fillStyle = col; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 120; i++) { g.fillStyle = r() < 0.5 ? "rgba(0,0,0,0.05)" : "rgba(255,255,255,0.06)"; g.beginPath(); g.ellipse(r() * 512, r() * 512, 10 + r() * 50, 6 + r() * 30, 0, 0, Math.PI * 2); g.fill(); }
});
const windowTex = () => ctex("window", 256, 256, (g) => {
  const gr = g.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, "#ffe2a8"); gr.addColorStop(1, "#ffb067");
  g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  g.fillStyle = "#5a3b2a"; g.fillRect(122, 0, 12, 256); g.fillRect(0, 122, 256, 12);
});
const blanketTex = () => ctex("blanket", 256, 256, (g) => {
  for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) { g.fillStyle = (x + y) % 2 ? "#c9473d" : "#e9d9b8"; g.fillRect(x * 32, y * 32, 32, 32); }
});

// ---------------- geometry helpers ----------------
// ---------------- staging types ----------------
type Place = { key: string; draw: (p: Pen) => void; x: number; y: number; z: number; scale: number; mirror?: boolean; roll?: number; faceUp?: boolean; sx?: number; sy?: number };
type FxPlace = { key: string; cw: number; ch: number; draw: (p: Pen) => void; x: number; y: number; z: number; w: number; h: number; flat?: boolean; rot?: number; soft?: boolean; glow?: number; tint?: string };
type Stage = { places: Place[]; fx: FxPlace[] };

const tier = (d: number): [number, number, number] =>
  d < 3.2 ? [1800, 3000, 3.0] : d < 6.5 ? [1080, 1800, 1.8] : d < 16 ? [480, 800, 0.8] : [240, 400, 0.4];
const q = (v: number, n = 120) => Math.round(v * n) / n;
const fkey = (o: object) => JSON.stringify(o, (_k, v) => (typeof v === "number" ? q(v) : v));
/** blinks: 4-frame lid curve every 0.5-2.3 s, deterministic per seed */
const LID = [0.5, 1, 1, 0.5];
const lidAt = (f: number, seed: number) => {
  let s = Math.round(-60 * hs(seed, 9));
  for (let n = 0; s <= f && n < 400; n++) { const k = f - s; if (k >= 0 && k < 4) return LID[k]; s += Math.round(15 + 54 * hs(seed * 31 + n, 13)); }
  return 0;
};
const hs = (i: number, s = 0) => { const v = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - Math.floor(v); };
/** a point on the terraces: angle round the bowl, offset out from the pitch-side wall */
const standPt = (a: number, o: number): V3 => {
  const c = Math.cos(a), s = Math.sin(a), p = 4, k = Math.pow(Math.pow(Math.abs(c), p) + Math.pow(Math.abs(s), p), -1 / p);
  const x = c * k * 66, z = s * k * 46, L = Math.hypot(x, z);
  return [x * (1 + o / L), 3.4 + o * 0.74, z * (1 + o / L)];
};

export class World {
  root = new THREE.Group();
  private pool = new Pool();
  private actors: Actor[] = [];
  private fxs: Fx[] = [];
  private sun: THREE.DirectionalLight; private hemi: THREE.HemisphereLight;
  private sky: THREE.Mesh; private skyMat: THREE.ShaderMaterial;
  private fog = new THREE.Fog("#bccbec", 25, 420);
  private clouds: THREE.Mesh[] = [];
  private cloudMaps: Record<"day" | "golden", THREE.Texture[]>;
  private sunDisc: THREE.Sprite;
  private cam: THREE.Vector3 = new THREE.Vector3(); private right = new THREE.Vector3(); private sunDir = new THREE.Vector3();
  private light = "day" as LightK;
  private lamps: THREE.PointLight[] = [];
  private starPts!: THREE.Points;
  private lightAngle = -2;
  private court!: CourtRefs;
  private crowdTex!: THREE.Texture; private bowl!: THREE.Mesh; private roofMesh!: THREE.Mesh; private roofShade!: THREE.Mesh;

  constructor() {
    const R = this.root;
    this.skyMat = new THREE.ShaderMaterial({
      uniforms: { c0: { value: new THREE.Color() }, c1: { value: new THREE.Color() }, c2: { value: new THREE.Color() }, c3: { value: new THREE.Color() }, c4: { value: new THREE.Color() }, e: { value: new THREE.Vector4() } },
      vertexShader: "varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
      fragmentShader: `uniform vec3 c0, c1, c2, c3, c4; uniform vec4 e; varying vec3 vP;
        void main(){ float el = asin(clamp(normalize(vP).y, -1.0, 1.0));
          vec3 c = mix(c0, c1, smoothstep(0.0, e.x, el)); c = mix(c, c2, smoothstep(e.x, e.y, el));
          c = mix(c, c3, smoothstep(e.y, e.z, el)); c = mix(c, c4, smoothstep(e.z, e.w, el)); gl_FragColor = vec4(c, 1.0); }`,
      side: THREE.BackSide, depthWrite: false, fog: false,
    });
    this.sky = new THREE.Mesh(new THREE.SphereGeometry(1100, 48, 24), this.skyMat);
    this.sky.renderOrder = -1; this.sky.frustumCulled = false; this.sky.layers.set(NOINK); R.add(this.sky);
    const disc = ctex("sunDisc", 128, 128, (g) => { const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, "#fff"); gr.addColorStop(0.7, "#fff"); gr.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gr; g.fillRect(0, 0, 128, 128); });
    this.sunDisc = new THREE.Sprite(new THREE.SpriteMaterial({ map: disc, color: new THREE.Color(5.0, 3.6, 2.0), fog: false, depthWrite: false }));
    this.sunDisc.layers.set(NOINK); this.sunDisc.frustumCulled = false; R.add(this.sunDisc);
    this.hemi = new THREE.HemisphereLight("#cfe6ff", "#6c5c8c", 0.5);
    this.sun = new THREE.DirectionalLight("#fff0d6", 2.6);
    this.sun.castShadow = true; this.sun.shadow.mapSize.set(2048, 2048);
    R.add(this.hemi, this.sun, this.sun.target);
    this.cloudMaps = { day: [0, 1, 2, 3].map((k) => cloudHD(k, LOOK.day.cloud)), golden: [0, 1, 2, 3].map((k) => cloudHD(k, LOOK.golden.cloud)) };
    for (let i = 0; i < 10; i++) {
      const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: this.cloudMaps.day[i % 4], color: new THREE.Color(1.1, 1.1, 1.1), transparent: true, depthWrite: false, fog: false }));
      m.layers.set(NOINK); this.clouds.push(m); R.add(m);
    }
    this.buildStadium(R);
    this.court = buildCourt(R); buildPitch(R); buildRoom(R, SX, 2); buildRoom(R, NX, 3);
    for (let i = 0; i < 6; i++) { const l = new THREE.PointLight("#ffffff", 0, 8, 2); this.lamps.push(l); R.add(l); }
    { const n = 500, pos = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const a = hs(i, 1) * Math.PI * 2, e = 0.08 + hs(i, 2) * 1.3, r = 900; pos[i * 3] = r * Math.cos(a) * Math.cos(e); pos[i * 3 + 1] = r * Math.sin(e); pos[i * 3 + 2] = r * Math.sin(a) * Math.cos(e); }
      const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(pos, 3));
      this.starPts = new THREE.Points(g, new THREE.PointsMaterial({ color: new THREE.Color(2.2, 2.2, 2.0), size: 2.6, sizeAttenuation: false, fog: false, depthWrite: false })); this.starPts.layers.set(NOINK); this.starPts.frustumCulled = false; R.add(this.starPts); }
    for (let i = 0; i < 96; i++) this.actors.push(new Actor(R));
    for (let i = 0; i < 240; i++) this.fxs.push(new Fx(R));
  }

  private buildStadium(R: THREE.Object3D) {
    const pitch = pitchTex(); pitch.anisotropy = 16;
    add(R, ground(-52.5 - 0.0, 52.5, -34, 34, 0), lam("pitch", () => ({ map: pitch })), false);
    const sur = repT(surroundTex());
    for (const [x0, x1, z0, z1] of [[-70, 70, -50, -34], [-70, 70, 34, 50], [-70, -52.5, -34, 34], [52.5, 70, -34, 34]])
      add(R, ground(x0, x1, z0, z1, -0.005, (x1 - x0) / 8, (z1 - z0) / 8), lam("surround", () => ({ map: sur })), false);
    // advertising boards (abstract colour blocks) around the pitch
    const bt = repT(boardTex());
    const bm = lam("boards", () => ({ map: bt }));
    for (const s of [-1, 1]) {
      add(R, box(-58, 0, s * 39 - 0.1, 58, 0.95, s * 39 + 0.1, 9.67), bm);
      add(R, box(s * 60 - 0.1, 0, -36, s * 60 + 0.1, 0.95, 36, 9.67), bm);
    }
    // the bowl: one sloped terrace ring from the boards to the rim, a fascia wall at the bottom, a roof band on top
    const N = 160, inner = (a: number): [number, number] => {
      const c = Math.cos(a), s = Math.sin(a), p = 4, k = Math.pow(Math.pow(Math.abs(c), p) + Math.pow(Math.abs(s), p), -1 / p);
      return [c * k * 66, s * k * 46];
    };
    const tiers: [number, number, number][] = [[0, 2.6, 0], [3, 22, 1], [27, 44, 1]]; // [out offset, y, terrace?]
    const pos: number[] = [], uv: number[] = [], idx: number[] = [], col: number[] = [];
    const rings = [[0, 2.6], [16, 14], [17.5, 15.5], [36, 33], [38, 33.5], [42, 41]];
    for (let i = 0; i <= N; i++) {
      const a = (i / N) * Math.PI * 2, [x, z] = inner(a), L = Math.hypot(x, z);
      rings.forEach(([o, y], j) => { pos.push(x * (1 + o / L), y, z * (1 + o / L)); uv.push((i / N) * 8, (o + y) / 14); const k = [1.05, 0.82, 0.3, 0.74, 0.34, 0.3][j]; col.push(k, k, k * 1.06); });
    }
    const M = rings.length;
    for (let i = 0; i < N; i++) for (let j = 0; j < M - 1; j++) { const a = i * M + j, b = (i + 1) * M + j; idx.push(a, b, a + 1, b, b + 1, a + 1); }
    const bowl = new THREE.BufferGeometry();
    bowl.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); bowl.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
    bowl.setAttribute("color", new THREE.Float32BufferAttribute(col, 3)); bowl.setIndex(idx); bowl.computeVertexNormals();
    const ct = repT(crowdTex());
    const crowd = add(R, bowl, lam("crowd", () => ({ map: ct, side: THREE.DoubleSide, vertexColors: true })), true);
    void tiers; this.crowdTex = ct; this.bowl = crowd;
    // fascia wall under the first tier
    const fpos: number[] = [], fidx: number[] = [];
    for (let i = 0; i <= N; i++) { const a = (i / N) * Math.PI * 2, [x, z] = inner(a); fpos.push(x, 0, z, x, 2.6, z); }
    for (let i = 0; i < N; i++) { const a = i * 2; fidx.push(a, a + 2, a + 1, a + 2, a + 3, a + 1); }
    const fas = new THREE.BufferGeometry(); fas.setAttribute("position", new THREE.Float32BufferAttribute(fpos, 3)); fas.setIndex(fidx); fas.computeVertexNormals();
    add(R, fas, lam("fascia", () => ({ color: "#d8d2c4", side: THREE.DoubleSide })));
    // roof band (cantilever) round the top
    const rpos: number[] = [], ruv: number[] = [], ridx: number[] = [];
    for (let i = 0; i <= N; i++) { const a = (i / N) * Math.PI * 2, [x, z] = inner(a), L = Math.hypot(x, z); for (const [o, y] of [[30, 46], [44, 46], [44, 41]]) { rpos.push(x * (1 + o / L), y, z * (1 + o / L)); ruv.push(i / N * 80, y / 5); } }
    for (let i = 0; i < N; i++) for (let j = 0; j < 2; j++) { const a = i * 3 + j, b = (i + 1) * 3 + j; ridx.push(a, b, a + 1, b, b + 1, a + 1); }
    const roof = new THREE.BufferGeometry(); roof.setAttribute("position", new THREE.Float32BufferAttribute(rpos, 3)); roof.setAttribute("uv", new THREE.Float32BufferAttribute(ruv, 2)); roof.setIndex(ridx); roof.computeVertexNormals();
    const rt = repT(roofTex());
    this.roofMesh = add(R, roof, lam("roof", () => ({ map: rt, side: THREE.DoubleSide })));
    // floodlight masts on the rim
    for (const a of [0.6, 2.55, 3.75, 5.7]) { const [x, z] = inner(a), L = Math.hypot(x, z), k = 1 + 46 / L; add(R, box(x * k - 0.6, 30, z * k - 0.6, x * k + 0.6, 62, z * k + 0.6), lam("mast", () => ({ color: "#b9b4ac" }))); add(R, box(x * k - 3, 62, z * k - 1, x * k + 3, 66, z * k + 1), lam("lamps", () => ({ color: "#f1ede0" }))); }
    // corner flags
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) {
      add(R, box(sx * 52.5 - 0.03, 0, sz * 34 - 0.03, sx * 52.5 + 0.03, 1.6, sz * 34 + 0.03), lam("post", () => ({ color: "#f7f7f2" })));
      add(R, box(sx * 52.5 - 0.02, 1.2, sz * 34, sx * 52.5 + 0.02, 1.6, sz * 34 + 0.5), lam("cflag", () => ({ color: "#f2c230" })));
    }
    // dugouts on the far touchline: bench + roof + back wall
    for (const dx of [-14, 14]) {
      add(R, box(dx - 5, 0, -37.6, dx + 5, 2.1, -37.4), lam("dugBack", () => ({ color: "#c9d6e2" })));
      add(R, box(dx - 5.2, 2.1, -37.7, dx + 5.2, 2.25, -35.6), lam("dugRoof", () => ({ color: "#2f5fae" })));
      for (const ex of [-5, 5]) add(R, box(dx + ex - 0.08, 0, -37.6, dx + ex + 0.08, 2.1, -35.8), lam("dugBack", () => ({ color: "#c9d6e2" })));
      add(R, box(dx - 4.6, 0.35, -37.2, dx + 4.6, 0.5, -36.7), lam("bench", () => ({ color: "#8a5a34" })));
    }
    // players' tunnel mouth in the fascia + big hanging banners (plain tricolours, no text)
    add(R, box(-4, 0, -46.6, 4, 2.4, -45.2), lam("tunnel", () => ({ color: "#2a2a34" })));
    const ban = (key: string, cols: string[]) => lam("ban" + key, () => ({ map: ctex("ban" + key, 96, 64, (g) => { cols.forEach((c, i) => { g.fillStyle = c; g.fillRect(0, (i * 64) / cols.length, 96, 64 / cols.length + 1); }); }) }));
    const bans: [number, string, string[]][] = [[-40, "j", ["#1c1a22", "#ffffff", "#1c1a22"]], [-24, "w", ["#ffffff", "#1c1a22", "#ffffff"]], [22, "j", ["#1c1a22", "#ffffff", "#1c1a22"]], [38, "p", ["#f28cb8", "#1c1a22", "#f28cb8"]]];
    for (const [bx, k, cols] of bans) for (const sz of [-1, 1]) add(R, box(bx - 4, 0.5, sz * 45.75 - 0.05, bx + 4, 2.4, sz * 45.75 + 0.05), ban(k, cols));
    // TV camera gantry on the near touchline
    add(R, box(-1.2, 0, 41, 1.2, 0.3, 43), lam("gantry", () => ({ color: "#5c5866" })));
    // noon shade thrown by the roof over the far third of the pitch (soft multiply band): gives the bowl depth
    const sh = new THREE.Mesh(ground(-72, 72, -50, 22, 0.012), new THREE.MeshBasicMaterial({ map: roofShadeTex(), blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.ZeroFactor, blendDst: THREE.SrcColorFactor, depthWrite: false, fog: false, toneMapped: false }));
    this.roofShade = sh;
    sh.layers.set(NOINK); sh.renderOrder = 0.2; R.add(sh);
    // goals: white posts + bar, net
    const post = lam("post", () => ({ color: "#f7f7f2" }));
    const nt = repT(netTex());
    const netM = new THREE.MeshLambertMaterial({ map: nt, transparent: true, alphaTest: 0.3, side: THREE.DoubleSide, depthWrite: true });
    for (const s of [-1, 1]) {
      const x = s * GX, d = s * 2.0;
      for (const z of [-3.66, 3.66]) add(R, box(x - 0.06, 0, z - 0.06, x + 0.06, 2.44, z + 0.06), post);
      add(R, box(x - 0.06, 2.38, -3.72, x + 0.06, 2.5, 3.72), post);
      const back = new THREE.PlaneGeometry(7.32, 2.44); back.rotateY(Math.PI / 2); back.translate(x + d, 1.22, 0);
      const top = new THREE.PlaneGeometry(2, 7.32); top.rotateX(-Math.PI / 2); top.translate(x + d / 2, 2.44, 0);
      const sideA = new THREE.PlaneGeometry(2, 2.44); sideA.translate(x + d / 2, 1.22, -3.66);
      const sideB = sideA.clone(); sideB.translate(0, 0, 7.32);
      for (const gg of [back, top, sideA, sideB]) {
        const uvA = gg.getAttribute("uv") as THREE.BufferAttribute; for (let i = 0; i < uvA.count; i++) uvA.setXY(i, uvA.getX(i) * 6, uvA.getY(i) * 2.5);
        const m = new THREE.Mesh(gg, netM); m.layers.set(NOINK); R.add(m);
      }
    }
  }

  // ---------------- staging ----------------
  private fig(st: Stage, ch: Char, seed: number, pos: V3, pose: Pose = {}, o: { scale?: number; roll?: number; sx?: number; sy?: number; shadow?: boolean; f?: number } = {}) {
    let ck = CKEY.get(ch); if (!ck) { ck = JSON.stringify(ch); CKEY.set(ch, ck); }
    const light = this.lightAngle, full: Pose = { blink: o.f !== undefined ? lidAt(o.f, seed) : 0, ...pose, light, seed };
    st.places.push({ key: `G|${ck}|${fkey(full)}`, x: pos[0], y: pos[1], z: pos[2], scale: o.scale ?? 1, roll: o.roll, sx: o.sx, sy: o.sy, draw: (p) => figure(p, ch, full) });
    if (o.shadow !== false) this.contact(st, pos[0], pos[2], (o.scale ?? 1) * (pose.legs === "kneel" ? 1.5 : 1), pos[1]);
  }
  private card(st: Stage, key: string, cw: number, chh: number, draw: (p: Pen) => void, pos: V3, w: number, h: number, o: Partial<FxPlace> = {}) {
    st.fx.push({ key, cw, ch: chh, draw, x: pos[0], y: pos[1], z: pos[2], w, h, ...o });
  }
  private conf(st: Stage, f: number, cx: number, cy: number, cz: number, n = 46, spread = 5) {
    const cols = ["#1c1a22", "#fbfbf6", "#f2c64a", "#fbfbf6", "#1c1a22"];
    for (let i = 0; i < n; i++) { const t = ((f * 0.012 + hs(i, 3)) % 1), x = cx + (hs(i, 1) - 0.5) * spread + 0.3 * Math.sin(f * 0.1 + i), y = cy + 3.2 - t * 4.2, z = cz + (hs(i, 2) - 0.5) * spread * 0.7;
      if (y > 0.05) this.card(st, `conf|${cols[i % 5]}`, 64, 64, (p) => fxConfetti(p, cols[i % 5]), [x, y, z], 0.09, 0.09, { rot: f * 0.2 + i }); }
  }

  // ---------------- penalties ----------------
  /** one penalty, posed at frame f (or a time-warped frame): taker run-up + kick, keeper bounce + dive, the ball.
   *  gx = goal line x, dir = direction of the shot along x, side = keeper's dive in world z. */
  private penalty(st: Stage, f: number, o: { gx: number; dir: 1 | -1; taker?: Char; keeper?: Char; tSeed?: number; kSeed?: number; fk: number; kind: "save" | "chip"; side: 1 | -1; fd: number; dd?: number;
    back?: boolean; run?: number; tExpr?: Pose["expr"]; kExpr?: Pose["expr"]; scale?: number; chipN?: number; chipT?: number; ballOnly?: boolean; noTaker?: boolean; fr?: number }) {
    const sc = o.scale ?? 1, sx = o.gx - o.dir * 11, run = o.run ?? 24, dd = o.dd ?? 11, fr = o.fr ?? f;
    // taker
    if (o.taker && !o.noTaker && !o.ballOnly) {
      const p0: V3 = [sx - o.dir * 3.4 * sc, 0, 1.25 * sc], p1: V3 = [sx - o.dir * 0.42 * sc, 0, 0.3 * sc];
      const t = ramp(f, o.fk - run, o.fk - 1), after = ramp(f, o.fk, o.fk + 12);
      const pos: V3 = f < o.fk ? [lerp(p0[0], p1[0], t), 0, lerp(p0[2], p1[2], t)] : [p1[0] + o.dir * 0.35 * sc * smooth(after), 0, p1[2] - 0.05 * after];
      const running = f >= o.fk - run && f < o.fk + 8, kickL = clamp01(1 - Math.abs(f - o.fk + 1) / 4);
      this.fig(st, o.taker, o.tSeed ?? 7, pos, { legs: running ? "run" : "stand", phase: (f - o.fk) / 7, back: o.back, expr: o.tExpr ?? "stern", facing: 0, liftR: kickL,
        armL: running ? [40, 40, 6] : "hang", armR: running ? [40, 40, 6] : "hang" }, { f: fr, scale: sc });
    }
    // keeper
    const kb: V3 = [o.gx - o.dir * 0.45, 0, 0], u = ramp(f, o.fd, o.fd + dd), e = smooth(u);
    const rollS = -o.side * Math.sign(this.right.z || 1), lift = 0.5 * sc * Math.sin(Math.PI * Math.min(1, u * 1.1)), feet: V3 = [kb[0], lift * (1 - 0.6 * e), kb[2] + o.side * 0.75 * sc * e], roll = rollS * 1.42 * e;
    const hands: V3 = [kb[0], feet[1] + 1.95 * sc * Math.cos(1.42 * e) + 0.05, feet[2] + o.side * 1.95 * sc * Math.sin(1.42 * e)];
    if (o.keeper && !o.ballOnly) {
      if (f < o.fd) this.fig(st, o.keeper, o.kSeed ?? 9, [kb[0], 0.06 * sc * Math.abs(Math.sin(f / 4)), kb[2] + 0.12 * sc * Math.sin(f / 9)], { expr: o.kExpr ?? "stern", facing: 0, armL: [46, 34, 4], armR: [46, 34, 4], legs: "stand" }, { f: fr, scale: sc });
      else {
        const caught = o.kind === "save" && f >= o.fk + 7;
        this.fig(st, o.keeper, o.kSeed ?? 9, feet, { expr: caught ? "grin" : u < 1 ? "shock" : o.kind === "chip" ? "dazed" : "grin", facing: 0, look: o.kind === "chip" && u >= 1 ? -o.side : 0, armL: "up", armR: "up", legs: "stand" }, { f: fr, scale: sc, roll, shadow: false });
        this.contact(st, kb[0], kb[2] + o.side * 1.35 * sc * e, 1.5 * sc);
      }
    }
    // ball
    if (f < o.fk) { this.ball(st, sx, 0, 0, f); return; }
    if (o.kind === "save") {
      const t = ramp(f, o.fk, o.fk + 7), p: V3 = t < 1 ? [lerp(sx, hands[0] - o.dir * 0.15, t), lerp(0, hands[1] - 0.1, t), lerp(0, hands[2], t)] : [hands[0] - o.dir * 0.15, hands[1] - 0.1, hands[2]];
      this.ball(st, p[0], p[1], p[2], f, p[1] < 1.6); return;
    }
    const N = o.chipN ?? 40, t = o.chipT ?? clamp01((f - o.fk) / N);
    const bx = sx + o.dir * 12.6 * t, by = 4 * 2.25 * t * (1 - t) + 0.55 * t;
    if (t < 1) this.ball(st, bx, by, 0.02, f);
    else { const k = clamp01((f - o.fk - N) / 8); this.ball(st, o.gx + o.dir * 1.6, 0.55 * (1 - k * k), 0.02, f); }
  }
  /** pop-in scale for gag cards */
  private pop(f: number, at: number) { if (f < at) return 0; const d = f - at; return 1 + 0.35 * Math.exp(-d / 3) * Math.cos(d * 0.9) - (d < 3 ? (1 - d / 3) * 0.8 : 0); }
  private think(st: Stage, f: number, at: number, key: string, inner: (p: Pen) => void, pos: V3, w: number, dark = false) {
    const s = this.pop(f, at); if (s <= 0) return;
    this.card(st, key, 600, 460, (p) => fxThink(p, inner, dark), pos, w * s, w * 460 / 600 * s);
  }

  private stage(id: number, f: number): Stage {
    const st: Stage = { places: [], fx: [] };
    const hop = (i: number, amp = 0.1, sp = 3) => amp * Math.abs(Math.sin(f / sp + i * 1.7));
    const G = (ch: Char, seed: number, pos: V3, pose: Pose = {}, o: Parameters<World["fig"]>[5] = {}) => this.fig(st, ch, seed, pos, pose, { f, ...o });
    const S = (ch: Char, seed: number, pos: V3, pose: Pose = {}) => this.fig(st, ch, seed, pos, { legs: "sit", ...pose }, { f, shadow: false });
    const spark = (p: V3, s: number) => this.spark(st, p[0], p[1], p[2], s, f);
    switch (id) {
      case 1: case 3: { // the courtyard: the clothesline, the washerwoman at the tub; the pink drains away
        const sway = (k: number) => Math.round(4 * Math.sin(f * 0.12 + k * 1.3)) / 4;
        const fadeHook = id === 1 ? smooth(ramp(f, W.fade0, W.fade0 + 18)) : 0.25 + 0.6 * ramp(f, 276, 405);
        const fq = Math.round(fadeHook * 12) / 12, pinkNow = pinkAt(fq);
        const line: [number, string, boolean, boolean][] = [[-1.7, "#fbfbf6", false, false], [-0.55, "#fbfbf6", true, false], [0.55, pinkNow, false, true], [1.7, "#8fb8e8", false, false]];
        for (const [x, col, stp, tie] of line) { const sw = sway(x); this.card(st, `shirt|${col}|${stp}|${tie}|${sw}`, 300, 300, (p) => fxShirt(p, col, stp, tie, sw), [CYX + x, LINE_Y - 0.3, LINE_Z], 0.62, 0.62, { rot: 0.05 * sw }); }
        if (id === 1 && f >= W.fade0 - 2) { const t = ((f - W.fade0) % 30) / 30; this.card(st, `drops|${Math.round(t * 20)}|${pinkNow}`, 200, 300, (p) => fxDrops(p, t, PINK), [CYX + 0.55, LINE_Y - 0.95, LINE_Z + 0.02], 0.4, 0.6);
          this.card(st, `bub|${Math.round(((f * 0.02) % 1) * 30)}`, 300, 300, (p) => fxBubbles(p, (f * 0.02) % 1), [CYX + 0.88, LINE_Y - 0.55, LINE_Z + 0.08], 0.32, 0.32); }
        if (id === 1 && f < W.pinkW) for (let k = 0; k < 3; k++) if ((f + k * 4) % 12 < 6) spark([CYX - 0.55 + 0.3 * Math.cos(k * 2.1 + f * 0.08), LINE_Y - 0.25 + 0.25 * Math.sin(k * 1.7), LINE_Z + 0.1], 0.14);
        // the washerwoman scrubbing at the tub (behind it), lifting the shirt to check it on each wash
        const lifts = id === 3 ? [W.wash1, W.wash2] : [], up = lifts.some((l) => f >= l - 2 && f < l + 14), sc = Math.sin(f * 0.6);
        if (id === 3) G(WASHER, 81, [CYX, 0, -2.2], { expr: up ? "shock" : "neutral", facing: 0, sweat: id === 3 && f > W.wash2 ? 1 : 0, armL: up ? "up" : [-26 + 6 * sc, 40, 14], armR: up ? "up" : [-26 - 6 * sc, 40, 14] });
        const hy = up ? 1.88 : 0.98 + 0.04 * sc, fw = id === 3 ? fq : 0.4;
        this.card(st, `shirt|${pinkAt(fw)}|false|true|0`, 300, 300, (p) => fxShirt(p, pinkAt(fw), false, true, 0), [CYX, hy, -1.95], 0.5, 0.5);
        const bt = (f * 0.03) % 1; this.card(st, `bub|${Math.round(bt * 30)}`, 300, 300, (p) => fxBubbles(p, bt), [CYX + 0.38, 1.0, -1.25], 0.42, 0.42);
        if (up) { const t = ((f % 30) / 30); this.card(st, `drops|${Math.round(t * 20)}|${PINK}`, 200, 300, (p) => fxDrops(p, t, PINK), [CYX, hy - 0.45, -1.9], 0.3, 0.45); }
        break;
      }
      case 2: case 4: case 5: case 7: case 8: case 11: { // the 1903 pitch: the team photo (pink, faded, then stripes)
        const kit: "pink" | "stripes" = id === 11 ? "stripes" : "pink", fade = id === 2 ? 0 : 0.9;
        const pointAt = id === 5 && f > 488, kneel = id === 2 || id === 11, jump = id === 7 && f >= W.caja && f < W.caja + 14 ? 0.25 * Math.sin(Math.PI * (f - W.caja) / 14) : 0;
        const back: [number, number][] = [[13.2, -0.75], [13.2, 0.0], [13.2, 0.75]], front: [number, number][] = [[13.95, -0.62], [13.95, 0.62]];
        const ex = (i: number): Pose["expr"] => id === 2 ? (i % 2 ? "grin" : "smile") : id === 4 ? (i % 2 ? "shock" : "nervous") : id === 8 ? "shock" : id === 11 ? (i % 2 ? "laugh" : "grin") : id === 7 ? "neutral" : "smile";
        back.forEach(([x, z], i) => {
          const sav = i === 1, ch = sav ? SAVAGE("pink", fade) : STUDENT(i, kit, fade);
          const chk = sav && id === 11 ? { ...SAVAGE("pink", 0), top: "#fbfbf6", pat: { k: "v" as const, c: "#1c1a22" }, tie: undefined, collar: "#1c1a22" } : ch;
          const pose: Pose = sav && id === 5 ? { expr: f > W.savage ? "grin" : "smile", armR: f > W.ingles ? "up" : "hip", holdR: f > W.ingles ? "cup" : undefined, armL: "hip" }
            : { expr: ex(i), facing: pointAt ? (i === 0 ? 1 : -1) : 0, look: id === 4 ? 0 : 0, headTilt: id === 4 ? 9 : 0, armL: pointAt && i === 2 ? "point" : id === 11 ? "hip" : "hang", armR: pointAt && i === 0 ? "point" : id === 11 ? "hip" : "hang", sweat: id === 4 ? 1 : 0 };
          G(chk, 60 + i, [PX + x, jump, z], pose);
        });
        front.forEach(([x, z], i) => {
          const ch = STUDENT(i + 3, kit, fade);
          G(ch, 70 + i, [PX + x, jump, z], { legs: kneel ? "kneel" : "stand", expr: ex(i + 3), facing: pointAt ? (z < 0 ? 1 : -1) : 0, armL: pointAt && z > 0 ? "point" : kneel ? "hip" : "hang", armR: pointAt && z < 0 ? "point" : kneel ? "hip" : "hang", headTilt: id === 4 ? 9 : 0, sweat: id === 4 ? 2 : 0,
            holdR: id === 2 && i === 0 && f > W.students ? "pad" : undefined });
        });
        if (kneel) this.ball(st, PX + 14.35, 0, 0.0, f);
        if (id === 2 && f > W.rosa) for (let k = 0; k < 4; k++) if ((f + k * 3) % 10 < 6) spark([PX + 13.6 + 0.2 * Math.cos(k), 1.4 + 0.5 * Math.sin(k * 1.9 + f * 0.1), 0.9 * Math.cos(k * 2.3 + f * 0.05)], 0.16);
        if (id === 11) { for (let k = 0; k < 5; k++) if ((f + k * 3) % 10 < 6) spark([PX + 13.6 + 0.2 * Math.cos(k), 1.2 + 0.6 * Math.sin(k * 1.9 + f * 0.1), 1.1 * Math.cos(k * 2.3 + f * 0.05)], 0.16);
          const kk = ramp(f, W.nunca, W.nunca + 16); if (kk < 1) this.card(st, "crate|o", 400, 320, (p) => fxCrate(p, true), [PX + 14.6 + 1.2 * kk, 0.32 + 1.6 * Math.sin(Math.PI * kk), 1.1 + 3 * kk], 0.62, 0.5, { rot: kk * 5 }); }
        if (id === 7 || id === 8) {
          const t = ramp(f, W.caja - 12, W.caja), y = id === 7 ? 0.32 + (1 - t * t) * 3.5 + (f > W.caja ? 0.12 * Math.abs(Math.sin((f - W.caja) * 0.5)) * Math.exp(-(f - W.caja) / 5) : 0) : 0.32;
          this.card(st, `crate|${id === 8 && f > 735 ? "o" : "c"}`, 400, 320, (p) => fxCrate(p, id === 8 && f > 735), [PX + 14.6, y, 0.4], 0.62, 0.5);
          if (id === 7 && f >= W.caja) { this.puffs(st, f, () => [PX + 14.6, 0.5], 4, 16, 0.6); const q = (f - W.caja) / 12; if (q < 1) this.card(st, `burst|${Math.round(q * 12)}`, 500, 500, (p) => fxBurst(p, q), [PX + 14.6, 0.5, 0.35], 1.0, 1.0); }
          if (id === 8) { for (let i = 0; i < 4; i++) { const t0 = 738 + i * 6, u = ramp(f, t0, t0 + 26); if (u <= 0) continue; this.card(st, "shirt|#fbfbf6|true|false|0", 300, 300, (p) => fxShirt(p, "#fbfbf6", true, false, 0), [PX + 14.6 + 0.4 * u, 0.45 + 2.3 * Math.sin(Math.PI * u), 0.4 + (i - 1.5) * 0.95 * u], 0.42, 0.42, { rot: (i - 1.5) * 0.8 * u }); }
            if (f >= W.rosas) { const q2 = 1 + 0.25 * Math.exp(-(f - W.rosas) / 4); this.card(st, "q", 200, 260, fxQ, [PX + 13.4, 2.25, 0.1], 0.3 * q2, 0.4 * q2, { rot: -0.15 }); } }
        }
        break;
      }
      case 6: { // the study: Savage writes to Nottingham; the envelope flies out of the window
        const w = ramp(f, 568, 640), wr = Math.sin(f * 1.3);
        this.fig(st, SAVAGE("suit"), 61, [SX + 0.45, 0.17, -1.7], { legs: "sit", expr: f > W.mandanos ? "grin" : "stern", facing: 0, look: 0.3, headTilt: 7, armR: f < 645 ? [-20 + 6 * wr, 52, 12] : "wave", holdR: f < 645 ? "pen" : undefined, armL: [-26, 50, 14] }, { f, shadow: false });
        const fly = ramp(f, 645, 661);
        if (f < 645) this.card(st, `letter|${Math.round(w * 40)}`, 400, 500, (p) => fxLetter(p, w), [SX + 0.42, 0.79, -1.08], 0.3, 0.375, { flat: true, rot: 0.05 });
        else this.card(st, "env", 300, 200, fxEnvelope, [lerp(SX + 0.42, SX - 1.15, fly), lerp(0.95, 1.6, fly) + 0.3 * Math.sin(Math.PI * fly), lerp(-1.08, -1.9, fly)], 0.24, 0.16, { rot: fly * 6 });
        if (f > W.mandanos && f < 645) for (let k = 0; k < 3; k++) if ((f + k * 4) % 12 < 6) spark([SX + 0.5 + 0.15 * Math.cos(k * 2 + f * 0.1), 0.9, -1.0], 0.08);
        break;
      }
      case 9: case 10: { // Nottingham: the friend (a Notts County fan) packs his own team's stripes
        const pack = id === 10, drops = [884, 900, 928], wink = pack && f > W.rayas - 4 && f < W.rayas + 30;
        G(FRIEND, 91, [NX + 0.1, 0, -1.78], { expr: !pack ? "laugh" : wink ? "grin" : "smile", facing: 0, armL: !pack ? "up" : "front", armR: !pack ? "up" : wink ? "up" : "front", headTilt: wink ? -6 : 0 });
        this.card(st, `crate|${pack && f > 950 ? "c" : "o"}`, 400, 320, (p) => fxCrate(p, !(pack && f > 950)), [NX + 0.1, 0.78 + 0.16, -1.05], 0.5, 0.4);
        if (!pack) { const sw = Math.round(4 * Math.sin(f * 0.2)) / 4; this.card(st, `shirt|#fbfbf6|true|false|${sw}`, 300, 300, (p) => fxShirt(p, "#fbfbf6", true, false, sw), [NX + 0.1, 2.1, -1.7], 0.5, 0.5, { rot: 0.15 * sw }); }
        else {
          if (wink) this.card(st, "shirt|#fbfbf6|true|false|0", 300, 300, (p) => fxShirt(p, "#fbfbf6", true, false, 0), [NX + 0.62, 1.72, -1.7], 0.4, 0.4, { rot: -0.2 });
          for (const d of drops) { const t = ramp(f, d, d + 8); if (t > 0 && t < 1) this.card(st, "shirt|#fbfbf6|true|false|0", 300, 300, (p) => fxShirt(p, "#fbfbf6", true, false, 0), [NX + lerp(0.42, 0.12, t), lerp(1.12, 0.98, t * t), -1.15], 0.32, 0.32, { rot: 0.2 * t }); }
          if (f > 950 && f < 960) spark([NX + 0.1, 1.15, -1.0], 0.2);
        }
        break;
      }
      case 12: { // more league titles than anyone in Italy: trophies drop onto a pile
        this.fig(st, JUVE(0), 101, [-0.12, hop(1, 0.12, 3.5), 0], { expr: "laugh", armL: "up", armR: "up" }, { f });
        const SL: [number, number][] = [[0.45, 0], [0.85, 0], [1.25, 0], [0.65, 0.62], [1.05, 0.62], [0.85, 1.24]];
        SL.forEach(([sx2, sy], i) => { const tl = W.ligas + i * 8; if (f < tl - 8) return; const t = clamp01((f - (tl - 8)) / 8), y = sy + 0.31 + (1 - t * t) * 3.4, sq = f >= tl ? 1 + 0.15 * Math.exp(-(f - tl) / 2.2) * Math.cos((f - tl) * 1.4) : 1;
          this.card(st, "cup", 300, 500, fxCup, [sx2, y, 0.1 + i * 0.002], 0.38 * sq, 0.62 / sq); if (f >= tl && f < tl + 5) spark([sx2 + 0.1, sy + 0.6, 0.2], 0.2); });
        this.conf(st, f, 0, 0, 0.5, 40, 5); this.flashes(st, f, 0.12);
        break;
      }
      case 13: { // 2011: fireworks; two striped teams; the captains shake hands
        if (f < 1236) { for (let i = 0; i < 4; i++) { G(JUVE(i), 101 + i, [-0.7 - i * 0.95, 0, 0.05 * (i % 2)], { expr: "smile", armL: "hang", armR: "hang" }); G(NOTTS(i), 121 + i, [0.7 + i * 0.95, 0, 0.05 * (i % 2)], { expr: "smile", armL: "hang", armR: "hang" }); }
          for (let k = 0; k < 7; k++) { const t0 = 1166 + k * 9, q = (f - t0) / 16; if (q < 0 || q >= 1) continue; const a = k * 2.2, col = ["#f2c64a", "#fbfbf6", "#f28cb8", "#9fd6f2"][k % 4];
            this.card(st, `fw|${col}|${Math.round(q * 16)}`, 500, 500, (p) => fxBurst(p, q, col, 14, 30, 240), [14 * Math.cos(a), 11 + 3 * Math.sin(k * 1.7), -14 + 4 * Math.sin(a)], 15, 15, { glow: 2.5 }); } }
        else {
          G(JUVE(0), 101, [-0.4, 0, 0], { expr: "grin", facing: 1, look: 1, armR: "point", armL: "hang" });
          G(NOTTS(0), 121, [0.4, 0, 0], { expr: "grin", facing: -1, look: -1, armL: "point", armR: "hang" });
          if (f >= W.partido) this.ball(st, 0, 0, 0.5, f);
        }
        this.flashes(st, f, 0.25);
        break;
      }
      case 14: { // the pink kit today
        const t = smooth(ramp(f, 1319, 1336));
        G(JUVE_PINK, 111, [lerp(-1.6, 0, t), hop(2, t < 1 ? 0.1 : 0.04, 3.5), 0], { legs: t < 1 ? "run" : "stand", phase: f / 6, expr: t < 1 ? "grin" : "laugh", armL: t < 1 ? [40, 40, 6] : "up", armR: t < 1 ? [40, 40, 6] : "hip" });
        if (f > 1336) for (let k = 0; k < 5; k++) if ((f + k * 3) % 10 < 6) spark([0.45 * Math.cos(k * 1.3 + f * 0.05), 0.5 + 1.3 * hs(k, 2), 0.15], 0.18);
        this.flashes(st, f, 0.14);
        break;
      }
      default: { // today: the washing machine; still bright pink
        const out = f >= 1460, t = ramp(f, 1460, 1472);
        G(WASHER_NOW, 82, [CYX + 0.78, 0, -0.95], { expr: out ? "grin" : "neutral", facing: out ? 0 : -1, look: out ? 0 : -1, armL: out ? "up" : "reach", armR: out ? "up" : "reach", headTilt: out ? -5 : 4 });
        this.card(st, `shirt|${PINK}|false|false|0`, 300, 300, (p) => fxShirt(p, PINK, false, false, 0), [lerp(CYX + 0.15, CYX + 0.62, t), lerp(0.62, 1.92, t), lerp(-1.2, -0.85, t)], lerp(0.32, 0.55, t), lerp(0.32, 0.55, t), { rot: (1 - t) * 1.5 });
        const line: [number, string, boolean][] = [[-1.7, "#fbfbf6", false], [-0.55, "#fbfbf6", true], [1.7, "#8fb8e8", false]];
        for (const [x, col, stp] of line) this.card(st, `shirt|${col}|${stp}|false|0`, 300, 300, (p) => fxShirt(p, col, stp, false, 0), [CYX + x, LINE_Y - 0.3, LINE_Z], 0.62, 0.62);
        if (f >= W.destine - 4) for (let k = 0; k < 6; k++) if ((f + k * 3) % 10 < 6) spark([CYX + 0.78 + 0.35 * Math.cos(k * 1.1 + f * 0.1), 2.05 + 0.3 * Math.sin(k * 1.7 + f * 0.1), -0.85], 0.12);
        break;
      }
    }
    return st;
  }

  private contact(st: Stage, x: number, z: number, s = 1, y = 0) {
    const cc = this.light === "day" ? "#55556e" : this.light === "night" ? "#3a3a66" : "#5e5070";
    st.fx.push({ key: `blob|contact|${cc}`, cw: 128, ch: 128, draw: (p) => fxContact(p, cc), x, y: y + 0.02, z, w: 0.6 * s, h: 0.45 * s, flat: true });
  }
  private ball(st: Stage, x: number, y: number, z: number, f: number, shadow = true) {
    const spin = Math.round((f * 0.35) % (Math.PI * 2 / 5) * 10) / 10;
    st.fx.push({ key: `ball|${spin}`, cw: 256, ch: 256, draw: (p) => fxBall(p, spin), x, y: y + 0.11, z, w: 0.24, h: 0.24 });
    if (shadow) this.contact(st, x, z, 0.45 * Math.max(0.3, 1 - y / 6));
  }

  /** camera flashes twinkling in the stands */
  private flashes(st: Stage, f: number, rate: number) {
    for (let i = 0; i < 90; i++) {
      if (hs(i * 7.3 + Math.floor(f / 2) * 13.1, 5) > rate) continue;
      const [x, y, z] = standPt(hs(i, 1) * Math.PI * 2, 3 + hs(i, 2) * 33);
      const sz = 3 + 3 * hs(i, 8); st.fx.push({ key: "flash", cw: 128, ch: 128, draw: fxFlash, x, y, z, w: sz, h: sz, soft: true, glow: 4, rot: i });
    }
  }
  private spark(st: Stage, x: number, y: number, z: number, s: number, f: number) {
    st.fx.push({ key: "flash", cw: 128, ch: 128, draw: fxFlash, x, y, z, w: s, h: s, soft: true, glow: 2.5, rot: f * 0.12 });
    st.fx.push({ key: "flash", cw: 128, ch: 128, draw: fxFlash, x: x + s * 0.55, y: y + s * 0.4, z, w: s * 0.4, h: s * 0.4, soft: true, glow: 2.5, rot: -f * 0.2 });
  }
  private puffs(st: Stage, f: number, at: (fe: number) => [number, number], every = 6, life = 16, size = 0.7) {
    for (let k = 0; k < Math.ceil(life / every); k++) {
      const fe = Math.floor((f - k * every) / every) * every, t = (f - fe) / life;
      if (t < 0 || t >= 1) continue;
      const [x, z] = at(fe);
      st.fx.push({ key: `puff|${Math.round(t * 16)}`, cw: 300, ch: 260, draw: (p) => fxPuff(p, t), x, y: 0.22 + t * 0.2, z, w: size, h: size * 0.87, soft: true });
    }
  }
  private stars(st: Stage, x: number, y: number, z: number, f: number) {
    const t = ((f * 0.04) % 1 + 1) % 1;
    st.fx.push({ key: `stars|${Math.round(t * 24)}`, cw: 420, ch: 220, draw: (p) => fxStars(p, t), x, y, z, w: 0.75, h: 0.4 });
  }

  update(id: number, f: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene) {
    const s = SHOTS[id - 1], L = LIGHTS[s.light], K = LOOK[s.light];
    this.light = s.light;
    const c = camAt(id, f);
    cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look); cam.rotateZ(c.roll);
    cam.fov = c.fov; cam.near = 0.1; cam.far = 1500; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    cam.layers.enable(NOINK);
    const focus = new THREE.Vector3(...c.look), dist = cam.position.distanceTo(focus);
    // camera-relative sun, frozen per shot (from the shot's first camera)
    const c0 = camAt(id, s.a), fx = c0.look[0] - c0.pos[0], fz = c0.look[2] - c0.pos[2], fl = Math.hypot(fx, fz) || 1;
    const yaw = s.sun ? THREE.MathUtils.degToRad(s.sun[0]) : Math.atan2(fx / fl, fz / fl) - THREE.MathUtils.degToRad(L.az);
    const el = THREE.MathUtils.degToRad(s.sun ? s.sun[1] : L.el);
    this.sunDir.set(Math.sin(yaw) * Math.cos(el), Math.sin(el), Math.cos(yaw) * Math.cos(el)).normalize();
    this.cam.copy(cam.position); this.right.set(1, 0, 0).applyQuaternion(cam.quaternion);
    this.lightAngle = Math.round(Math.atan2(-this.sunDir.y, this.sunDir.dot(this.right)) / (Math.PI / 4)) * (Math.PI / 4);
    this.hemi.color.set(L.sky); this.hemi.groundColor.set(L.ground); this.hemi.intensity = L.hemiI;
    this.sun.color.set(L.sunCol); this.sun.intensity = L.sunI;
    let Rr = THREE.MathUtils.clamp(dist * 1.15 + 7, 12, 95);
    if (s.light === "golden") Rr = Math.max(Rr, 30);
    if (s.place === "pitch") Rr = Math.max(Rr, 22);
    this.sun.position.copy(focus).addScaledVector(this.sunDir, 220); this.sun.target.position.copy(focus);
    const sc = this.sun.shadow.camera; sc.left = -Rr; sc.right = Rr; sc.top = Rr; sc.bottom = -Rr; sc.near = 20; sc.far = 480; sc.updateProjectionMatrix();
    this.sun.shadow.bias = L.bias; this.sun.shadow.normalBias = L.normalBias * (Rr / 12);
    TONE.uLitCol.value.set(...L.lit); TONE.uShadeCol.value.set(...L.shade); TONE.uShadeLift.value.set(...L.lift);
    TONE.uLambert.value = L.lambert; TONE.uSideK.value = L.sideK; TONE.uTerm.value = L.term; TONE.uBounce.value.set(...K.bounce); TONE.uSat.value = K.sat;
    CHAR.uCharTint.value.set(...L.charTint); CHAR.uCharShade.value = L.charShade; CHAR.uGrad.value = L.charGrad; CHAR.uBodyGrad.value = L.bodyGrad; CHAR.uSideTint.value.set(...L.sideTint);
    const su = this.skyMat.uniforms;
    K.sky.c.forEach((h, i) => untone(h, su["c" + i].value));
    const e = K.sky.e.map((deg) => THREE.MathUtils.degToRad(deg)); su.e.value.set(e[1], e[2], e[3], e[4]);
    this.sky.position.copy(cam.position);
    untone(L.fog, this.fog.color);
    this.fog.near = s.place === "stadium" ? 90 : L.fogNear; this.fog.far = s.place === "stadium" ? 600 : L.fogFar;
    if (s.place === "pitch") { this.fog.near = 60; this.fog.far = 420; }
    if (s.place === "court" || s.place === "study" || s.place === "parlour") { this.fog.near = 30; this.fog.far = 260; }
    this.court.tub.visible = id !== 15; this.court.machine.visible = id === 15;
    const night = s.light === "night";
    for (const lm of ROOM_LAMP_MATS) { const h = (lm.userData as { hot: [number, number, number] }).hot; lm.color.setRGB(h[0], h[1], h[2]); }
    this.starPts.visible = (night || s.light === "flood") && s.place === "stadium"; this.starPts.position.copy(cam.position);
    const lamps = lampsAt(id, f);
    this.lamps.forEach((l, i) => { const d = lamps[i]; if (d) { l.position.set(...d.p); l.color.set(d.c); l.intensity = d.i; l.distance = d.d; } else l.intensity = 0; });
    scene.fog = this.fog; scene.background = null;
    this.sunDisc.visible = s.light === "golden";
    this.sunDisc.position.copy(cam.position).addScaledVector(this.sunDir, 900); this.sunDisc.scale.setScalar(2 * 900 * Math.tan(THREE.MathUtils.degToRad(1.7)));
    this.clouds.forEach((m, i) => { if (s.light === "flood") { m.visible = false; return; }
      const a = (i / 10) * Math.PI * 2 + 0.3, d = 620 + (i % 3) * 60, w = 130 + (i % 4) * 30;
      m.position.set(cam.position.x + Math.cos(a) * d, 110 + (i % 4) * 40, cam.position.z + Math.sin(a) * d); m.scale.set(w, w / 2, 1);
      m.lookAt(cam.position.x, m.position.y, cam.position.z); (m.material as THREE.MeshBasicMaterial).map = this.cloudMaps[s.light === "golden" ? "golden" : "day"][i % 4]; m.visible = !night;
    });
    this.roofShade.visible = s.place === "stadium" && s.light === "day"; this.bowl.castShadow = this.roofMesh.castShadow = s.light === "day";
    const roar = id === 12 || id === 13;
    this.crowdTex.offset.y = roar ? 0.01 * Math.sin(f * 1.1) : 0.003 * Math.sin(f * 0.4);
    // ---- cast ----
    const st = this.stage(id, f);
    const reqs: { a: Actor; p: Place }[] = [];
    this.actors.forEach((a) => (a.mesh.visible = false));
    this.fxs.forEach((x) => (x.mesh.visible = false));
    st.places.slice(0, this.actors.length).forEach((p, i) => {
      const a = this.actors[i], d = cam.position.distanceTo(new THREE.Vector3(p.x, p.y + 1.2 * p.scale, p.z)) / p.scale;
      const [w, h, k] = tier(d);
      a.r = this.pool.req(p.key, w, h, k, p.draw);
      reqs.push({ a, p });
    });
    const fr: { e: Fx; p: FxPlace }[] = [];
    st.fx.slice(0, this.fxs.length).forEach((p, i) => { const e = this.fxs[i]; e.r = this.pool.req(p.key, p.cw, p.ch, 1, p.draw); fr.push({ e, p }); });
    this.pool.flush();
    for (const { a, p } of reqs) {
      a.bind();
      const m = a.mesh; m.visible = true; m.position.set(p.x, p.y, p.z);
      const yawA = Math.atan2(cam.position.x - p.x, cam.position.z - p.z);
      if (p.faceUp) { m.rotation.set(0, 0, 0); m.lookAt(cam.position); m.rotateZ(p.roll ?? 0); }
      else m.rotation.set(0, yawA, p.roll ?? 0);
      m.scale.set((p.mirror ? -1 : 1) * p.scale * (p.sx ?? 1), p.scale * (p.sy ?? 1), p.scale);
      m.castShadow = s.light === "golden";
    }
    for (const { e, p } of fr) {
      e.use(!!p.soft); e.bind(); if (p.tint) { e.soft.color.set(p.tint).multiplyScalar(p.glow ?? 1); e.mat.color.set(p.tint).multiplyScalar(p.glow ?? 1); } else { e.soft.color.setScalar(p.glow ?? 1); e.mat.color.setScalar(p.glow ?? 1); }
      const m = e.mesh; m.visible = true; m.position.set(p.x, p.y, p.z); m.scale.set(p.w, p.h, 1);
      if (p.flat) m.rotation.set(-Math.PI / 2, 0, p.rot ?? 0);
      else { m.rotation.set(0, 0, 0); m.lookAt(cam.position); if (p.rot) m.rotateZ(p.rot); }
    }
    return focus;
  }
}

