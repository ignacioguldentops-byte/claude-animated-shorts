// Core helpers of the 2D sketch engine: one 1080x1920 canvas, a 2D camera, ink outlines, colour maths.
export const W = 1080, H = 1920, FPS = 30;
export const INK = "#1d1420";
export let ctx = null;
export const setCtx = (c) => { ctx = c; };

export const lerp = (a, b, t) => a + (b - a) * t;
export const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const ramp = (f, a, b) => clamp((f - a) / (b - a));
export const ease = (t) => t * t * (3 - 2 * t);
export const easeOut = (t) => 1 - Math.pow(1 - t, 3);
export const easeIn = (t) => t * t * t;
export const outBack = (t, c = 1.70158) => { const u = t - 1; return 1 + (c + 1) * u * u * u + c * u * u; };
export const TAU = Math.PI * 2;

// deterministic random
export const rng = (seed) => { let a = (seed * 2654435761) >>> 0; return () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };
export const hash = (n) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };

// colours
export const rgb = (h) => { const n = parseInt(h.slice(1), 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; };
export const hex = (c) => "#" + c.map((v) => Math.round(clamp(v, 0, 255)).toString(16).padStart(2, "0")).join("");
export const mix = (a, b, t) => { const A = rgb(a), B = rgb(b); return hex([lerp(A[0], B[0], t), lerp(A[1], B[1], t), lerp(A[2], B[2], t)]); };
export const shade = (c, k) => hex(rgb(c).map((v) => v * k));
// a darker, slightly cooler and more saturated tone: the flat cartoon shadow
export const dark = (c, k = 0.78) => { const [r, g, b] = rgb(c); return hex([r * k * 0.97, g * k * 0.95, b * k * 1.04]); };
export const light = (c, k = 0.25) => mix(c, "#ffffff", k);
export const alpha = (c, a) => { const [r, g, b] = rgb(c); return `rgba(${r},${g},${b},${a})`; };

// paths
export const P = (pts, closed = true) => { ctx.beginPath(); pts.forEach((p, i) => (i ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1]))); if (closed) ctx.closePath(); };
// smooth curve through points (Catmull-Rom as beziers)
export const S = (pts, closed = true, tension = 0.5) => {
  const n = pts.length; ctx.beginPath(); if (n < 2) return;
  const g = (i) => (closed ? pts[(i + n) % n] : pts[clamp(i, 0, n - 1)]);
  ctx.moveTo(pts[0][0], pts[0][1]);
  const m = closed ? n : n - 1;
  for (let i = 0; i < m; i++) {
    const p0 = g(i - 1), p1 = g(i), p2 = g(i + 1), p3 = g(i + 2), k = tension / 3 * 2;
    ctx.bezierCurveTo(p1[0] + (p2[0] - p0[0]) * k / 2, p1[1] + (p2[1] - p0[1]) * k / 2, p2[0] - (p3[0] - p1[0]) * k / 2, p2[1] - (p3[1] - p1[1]) * k / 2, p2[0], p2[1]);
  }
  if (closed) ctx.closePath();
};
export const ell = (x, y, rx, ry, rot = 0, a0 = 0, a1 = TAU) => { ctx.beginPath(); ctx.ellipse(x, y, Math.abs(rx), Math.abs(ry), rot, a0, a1); };
export const rr = (x, y, w, h, r) => { ctx.beginPath(); ctx.roundRect(x, y, w, h, r); };
export const fill = (c) => { ctx.fillStyle = c; ctx.fill(); };
export const stroke = (c = INK, w = 6, cap = "round") => { ctx.strokeStyle = c; ctx.lineWidth = w; ctx.lineCap = cap; ctx.lineJoin = "round"; ctx.stroke(); };
export const fs = (c, w = 6, ink = INK) => { fill(c); stroke(ink, w); };
export const line = (x0, y0, x1, y1, c = INK, w = 6) => { ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1); stroke(c, w); };
export const quad = (a, k, b) => { ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.quadraticCurveTo(k[0], k[1], b[0], b[1]); };
export const withT = (x, y, rot, sx, sy, fn) => { ctx.save(); ctx.translate(x, y); if (rot) ctx.rotate(rot); ctx.scale(sx, sy === undefined ? sx : sy); fn(); ctx.restore(); };
export const clipTo = (pathFn, fn) => { ctx.save(); pathFn(); ctx.clip(); fn(); ctx.restore(); };
// a tube with an ink outline (arms, legs, stems): pts is a smooth open curve
export const tube = (pts, col, w, ol = 5, ink = INK) => { S(pts, false); stroke(ink, w + ol * 2); S(pts, false); stroke(col, w); };
export const vgrad = (y0, y1, stops) => { const g = ctx.createLinearGradient(0, y0, 0, y1); stops.forEach(([t, c]) => g.addColorStop(t, c)); return g; };
export const rgrad = (x, y, r0, r1, stops) => { const g = ctx.createRadialGradient(x, y, r0, x, y, r1); stops.forEach(([t, c]) => g.addColorStop(t, c)); return g; };

// camera: world -> screen. cam = {x, y, z, r}: the world point (x, y) lands at the screen centre, z = zoom.
export const camera = (cam, fn, par = 1) => {
  ctx.save(); ctx.translate(W / 2, H / 2); if (cam.r) ctx.rotate(cam.r); const z = lerp(1, cam.z, par) * (par < 1 ? lerp(1, 1, par) : 1);
  ctx.scale(z, z); ctx.translate(-cam.x * par, -cam.y * par); fn(); ctx.restore();
};
// pose-to-pose keys: keys = [[frame, value], ...] (numbers or arrays or flat objects of numbers); snaps in `d` frames with a little overshoot
export const key = (f, keys, d = 5, ov = 1.2) => {
  let i = 0; while (i + 1 < keys.length && f >= keys[i + 1][0]) i++;
  const cur = keys[i][1]; if (i === 0) return cur;
  const t = ramp(f, keys[i][0], keys[i][0] + d); if (t >= 1) return cur;
  const u = ov ? outBack(t, ov) : ease(t), prev = keys[i - 1][1];
  const bl = (a, b) => (typeof a === "number" && typeof b === "number" ? lerp(a, b, u) : Array.isArray(a) && Array.isArray(b) ? a.map((v, j) => bl(v, b[j])) : a && typeof a === "object" && b && typeof b === "object" ? Object.fromEntries(Object.keys({ ...a, ...b }).map((k) => [k, k in a && k in b ? bl(a[k], b[k]) : (t > 0.5 ? (k in b ? b[k] : undefined) : (k in a ? a[k] : b[k]))])) : t > 0.4 ? b : a);
  return bl(prev, cur);
};
