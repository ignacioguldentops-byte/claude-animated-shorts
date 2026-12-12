// The light pass: a light map (ambient colour plus additive pools of light) multiplied over the finished frame, so only
// what a light reaches stays bright - the face in one shot, the hand in the next - as a film lights its shots.
import { ctx, W, H, TAU, mix } from "./eng.js";
// how far the dark is lifted towards white: the shadows keep their colour but never go muddy (user, 2026-12-12: "me falta mas color")
export const LIFT = 0.42;
let LC = null;
// world -> screen with the camera of eng.js (x, y, z, r)
export const toScr = (cam, x, y) => { let dx = (x - cam.x) * cam.z, dy = (y - cam.y) * cam.z; if (cam.r) { const c = Math.cos(cam.r), s = Math.sin(cam.r); [dx, dy] = [dx * c - dy * s, dx * s + dy * c]; } return [W / 2 + dx, H / 2 + dy]; };
// lights: [{x, y, r, col, a, sy}] in world units; ambient: the colour of the dark
export const lightPass = (cam, lights, ambient = "#4a3f8a") => {
  if (!LC) { LC = document.createElement("canvas"); LC.width = W; LC.height = H; }
  const l = LC.getContext("2d");
  l.globalCompositeOperation = "source-over"; l.fillStyle = mix(ambient, "#ffffff", LIFT); l.fillRect(0, 0, W, H);
  l.globalCompositeOperation = "lighter";
  for (const s of lights) {
    if (!s || (s.a ?? 1) <= 0.01) continue;
    const [x, y] = toScr(cam, s.x, s.y), r = s.r * cam.z, a = s.a ?? 1, c = s.col;
    const n = parseInt(c.slice(1), 16), rgb = `${(n >> 16) & 255},${(n >> 8) & 255},${n & 255}`;
    const g = l.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, `rgba(${rgb},${a})`); g.addColorStop(0.45, `rgba(${rgb},${a * 0.62})`); g.addColorStop(1, `rgba(${rgb},0)`);
    l.save(); l.translate(x, y); l.scale(1, s.sy ?? 1); l.translate(-x, -y); l.fillStyle = g; l.beginPath(); l.arc(x, y, r, 0, TAU); l.fill(); l.restore();
  }
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalCompositeOperation = "multiply"; ctx.drawImage(LC, 0, 0); ctx.restore();
};
// things that shine on their own, drawn after the pass with additive blending
export const emissive = (fn) => { ctx.save(); ctx.globalCompositeOperation = "lighter"; fn(); ctx.restore(); };
// the grade over the finished frame: richer colour that survives the platforms' re-encode
let GC = null;
export const grade = (sat = 1.3, con = 1.05, bri = 1.03) => {
  if (!GC) { GC = document.createElement("canvas"); GC.width = W; GC.height = H; }
  const g = GC.getContext("2d"); g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = "copy"; g.drawImage(ctx.canvas, 0, 0);
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalCompositeOperation = "copy"; ctx.filter = `saturate(${sat}) contrast(${con}) brightness(${bri})`; ctx.drawImage(GC, 0, 0); ctx.restore();
};
