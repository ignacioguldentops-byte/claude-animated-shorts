// Characters of the 2D sketch engine. Own designs, drawn with the construction measured on the user's reference short
// (two frames of the screen recording of 2026-12-11): a big squircle head with a black line of 4.7 % of its width, no ears
// or nose, solid black eyes and mouth, thin black brows, a darker tone on the lower face; a body about 75 % as wide as the
// head; arms and legs are plain black lines of the same weight, hands only hinted by short strokes.
// Local units: the head is 200 wide before its 1.22 scale.
import { ctx, INK, S, P, ell, rr, fill, stroke, fs, line, quad, withT, clipTo, tube, dark, light, mix, shade, alpha, lerp, clamp, TAU, hash, rng } from "./eng.js";

// Line weights measured on the reference: the black line is 4.7 % of the head width, the same on head, body and limbs.
const OL = 9.4;  // head outline, head-local units (the head is 200 wide before the 1.22 scale)
const LW = 11.5; // body outline, arms and legs, body units
const BLACK = "#141014";

// ---------- head shape ----------
export const headPts = (c, n = 56) => {
  const rx = c.rx ?? 100, ry = c.ry ?? 94, e = c.sq ?? 2.7, out = [];
  for (let i = 0; i < n; i++) {
    const a = (i / n) * TAU, cs = Math.cos(a), sn = Math.sin(a);
    let x = rx * Math.sign(cs) * Math.pow(Math.abs(cs), 2 / e), y = ry * Math.sign(sn) * Math.pow(Math.abs(sn), 2 / e);
    x *= 1 + (c.jaw ?? 0.03) * sn; // a little wider at the cheeks
    out.push([x, y]);
  }
  return out;
};

// ---------- mouth ----------
// Flat black shapes, no tongue; teeth only for G (grit). M closed line, A E I O U S open shapes, D big laugh.
const mouth = (c, q) => {
  const sh = q.mouth ?? "M", mood = q.mood ?? 0, k = q.mouthK ?? 1, w0 = 28 * k, lift = -mood * 9;
  const chin = (y) => { quad([-9, y], [0, y + 3], [9, y]); stroke(alpha(BLACK, 0.5), 3.5); };
  if (sh === "M" || sh === "F") {
    const w = w0 * (sh === "F" ? 0.8 : 1) * (1 + Math.abs(mood) * 0.12);
    quad([-w, lift], [0, mood * 22 - lift * 0.2 + (q.pout ? -6 : 0)], [w, lift]); stroke(BLACK, 5.5);
    if (q.smirk) { quad([w - 4, lift - 6], [w + 6, lift - 2], [w + 2, lift + 7]); stroke(BLACK, 4); }
    chin(22 + Math.max(0, mood) * 8); return;
  }
  if (sh === "G") {
    const w = w0 * 1.15, h = 14, path = () => S([[-w, lift - 2], [0, -h + mood * 6], [w, lift - 2], [w * 0.9, h * 0.7 + lift], [0, h + mood * 8], [-w * 0.9, h * 0.7 + lift]]);
    path(); fill("#fbf7ee"); clipTo(path, () => { line(-w, mood * 5, w, mood * 5, BLACK, 3); for (let i = -2; i <= 2; i++) line(i * w * 0.36, -h, i * w * 0.36, h + 8, BLACK, 2.5); });
    path(); stroke(BLACK, 5.5); chin(h + 16); return;
  }
  const dims = { A: [24, 30], E: [28, 17], I: [26, 9], O: [13, 17], U: [9, 10], S: [18, 7], D: [36, 36] }[sh] || [18, 7];
  const w = dims[0] * k, h = dims[1] * k * (q.open ?? 1), round = sh === "O" || sh === "U";
  const pts = [[-w, lift], [-w * 0.45, -h * 0.12 + lift * 0.6], [w * 0.45, -h * 0.12 + lift * 0.6], [w, lift], [w * 0.74, h * 0.62], [0, h * (0.9 + mood * 0.1)], [-w * 0.74, h * 0.62]];
  if (round) ell(0, h * 0.25, w, h); else S(pts, true, 0.55);
  fill(BLACK); if (round) ell(0, h * 0.25, w, h); else S(pts, true, 0.55); stroke(BLACK, 4);
  chin((round ? h * 1.25 : h) + 14);
};

// ---------- eyes and brows ----------
// Solid black ovals, no highlight. q.look, q.lid 0..1 (flat cut from above + lid line), q.lidL/lidR, q.squint, q.wide,
// q.eyes "happy" (arcs) | "shut" (>); q.brow [angle, height] or {l, r}: thin black arcs.
const eye = (c, q, side, ex, ey, k) => {
  const look = q.look ?? [0, 0], style = q.eyes ?? c.eyes ?? "dot";
  const lid = clamp(side < 0 ? q.lidL ?? q.lid ?? 0 : q.lidR ?? q.lid ?? 0), wide = (q.wide ?? 0) + (style === "white" ? 0.5 : 0), squint = q.squint ?? 0;
  const rx = 13.5 * k * (1 + wide * 0.3), ry = 17 * k * (1 + wide * 0.3);
  if (style === "happy") { quad([ex - rx * 1.3, ey + 6], [ex, ey - ry * 1.1], [ex + rx * 1.3, ey + 6]); stroke(BLACK, 6); return; }
  if (style === "shut") { ctx.beginPath(); ctx.moveTo(ex - rx * 1.2 * side, ey - 11); ctx.lineTo(ex + rx * 0.9 * side, ey); ctx.lineTo(ex - rx * 1.2 * side, ey + 11); stroke(BLACK, 6); return; }
  if (lid >= 0.97) { quad([ex - rx * 1.2, ey + 2], [ex, ey + 8], [ex + rx * 1.2, ey + 2]); stroke(BLACK, 5.5); return; }
  const px = ex + look[0] * 8 * k, py = ey + look[1] * 6 * k, tl = (q.lidTilt ?? 0) * side;
  const yl = py - ry * 1.05 + lid * ry * 2.1, ys = py + ry * 1.05 - squint * ry * 1.0;
  ctx.save(); ctx.beginPath(); ctx.moveTo(px - rx * 2, lid > 0.02 ? yl + tl * 7 : py - ry * 2); ctx.lineTo(px + rx * 2, lid > 0.02 ? yl - tl * 7 : py - ry * 2); ctx.lineTo(px + rx * 2, squint > 0.02 ? ys : py + ry * 2); ctx.lineTo(px - rx * 2, squint > 0.02 ? ys : py + ry * 2); ctx.closePath(); ctx.clip();
  ell(px, py, rx, ry); fill(BLACK); ctx.restore();
  if (lid > 0.02) line(px - rx * 1.45, yl + tl * 7, px + rx * 1.45, yl - tl * 7, BLACK, 4.5);
  if (squint > 0.02) { quad([px - rx * 1.3, ys + 2], [px, ys - 4], [px + rx * 1.3, ys + 2]); stroke(BLACK, 4); }
};
const brow = (c, q, side, ex, ey, k) => {
  const b = q.brow ?? [0, 0], bb = Array.isArray(b) ? b : side < 0 ? b.l : b.r;
  const ang = bb[0] * side, hgt = bb[1], curve = bb[2] ?? 0.4, w = 21 * k, y = ey - 35 * k - hgt * 14 - (q.wide ?? 0) * 8;
  ctx.save(); ctx.translate(ex, y); ctx.rotate(ang);
  quad([-w, 3], [0, -w * curve], [w, 3]); stroke(BLACK, (c.browW ?? 5) * k);
  ctx.restore();
};

// ---------- hair ----------
const hair = (c, q, under) => {
  const col = c.hairCol ?? "#3a2a22", hi = light(col, 0.22), kind = c.hair ?? "short", face = q.face ?? 0, f = face * 16;
  const strands = () => {};   // flat hair, as in the reference
  if (under) { // parts drawn behind the head
    if (kind === "long") { S([[-112, -30], [-124, 60], [-112, 150], [-70, 168], [-58, 60], [58, 60], [70, 168], [112, 150], [124, 60], [112, -30], [0, -110]]); fs(col, OL, BLACK); }
    if (kind === "bun") { ell(-10 - f * 0.5, -112, 46, 40); fs(col, OL, BLACK); }
    if (kind === "afro") { const cs = []; for (let i = 0; i < 13; i++) { const a = Math.PI * (0.98 + (i / 12) * 1.04), r = 112; cs.push([Math.cos(a) * r * 1.08, Math.sin(a) * r * 0.98 - 18, 46 + (i % 2) * 6]); } cs.push([-118, 24, 40], [118, 24, 40], [0, -60, 110]);
      cs.forEach(([x, y, r]) => { ell(x, y, r + OL * 0.5, r + OL * 0.5); fill(INK); }); cs.forEach(([x, y, r]) => { ell(x, y, r - OL * 0.5, r - OL * 0.5); fill(col); });
      }
    if (kind === "pony") { S([[60, -70], [140, -60], [168, 20], [150, 96], [128, 40], [96, -10]]); fs(col, OL, BLACK); }
    return;
  }
  const head = () => S(headPts(c), true, 0.5);
  if (kind === "bald") return;
  if (kind === "short" || kind === "bun" || kind === "pony" || kind === "side") {
    // cap with a fringe; the fringe line runs across the forehead with spikes
    const y0 = c.fringeY ?? -34, sp = c.spikes ?? [[-78, 10], [-46, -8], [-14, 14], [18, -6], [50, 12], [80, -4]];
    const fr = [[-118, y0 + 30 + (kind === "side" ? 30 : 0)]];
    sp.forEach(([x, dy], i) => { fr.push([x + f - 14, y0 + dy - 14 + (i % 2 ? 4 : 0)]); fr.push([x + f + 6, y0 + dy + 10]); });
    fr.push([118, y0 + 26]);
    const shape = () => { ctx.beginPath(); ctx.moveTo(-130, y0 + 30); ctx.lineTo(-130, -140); ctx.lineTo(130, -140); ctx.lineTo(130, y0 + 26); for (let i = fr.length - 1; i >= 0; i--) ctx.lineTo(fr[i][0], fr[i][1]); ctx.closePath(); };
    clipTo(head, () => { shape(); fill(col); P(fr, false); stroke(BLACK, OL * 0.62); strands([[[-60 + f, -84], [-30 + f, -70], [-22 + f, -44]], [[-6 + f, -90], [22 + f, -78], [34 + f, -52]], [[44 + f, -82], [66 + f, -66], [70 + f, -46]]]); });
    return;
  }
  if (kind === "afro") { // front curls over the forehead
    const cs = [[-78, -66, 34], [-40, -78, 34], [0, -82, 34], [40, -78, 34], [78, -66, 34]].map(([x, y, r]) => [x + f * 0.5, y, r]);
    clipTo(head, () => { cs.forEach(([x, y, r]) => { ell(x, y, r + OL * 0.45, r + OL * 0.45); fill(INK); }); rr(-140, -160, 280, 92, 0); fill(col); cs.forEach(([x, y, r]) => { ell(x, y, r - OL * 0.45, r - OL * 0.45); fill(col); }); strands([[[-60, -84], [-44, -96], [-26, -86]], [[10, -92], [28, -102], [46, -90]]]); });
    return;
  }
  if (kind === "long") {
    const fr = [[-116, 40], [-96, -10], [-50 + f, -44], [-4 + f, -30], [30 + f, -52], [84, -18], [116, 40]];
    const shape = () => { ctx.beginPath(); ctx.moveTo(-130, 40); ctx.lineTo(-130, -140); ctx.lineTo(130, -140); ctx.lineTo(130, 40); for (let i = fr.length - 1; i >= 0; i--) ctx.lineTo(fr[i][0], fr[i][1]); ctx.closePath(); };
    clipTo(head, () => { shape(); fill(col); S(fr, false, 0.5); stroke(BLACK, OL * 0.62); strands([[[-50, -86], [-74, -60], [-84, -24]], [[10, -92], [50, -80], [76, -44]]]); });
    return;
  }
  if (kind === "spiky") {
    const pts = [[-110, -20], [-120, -70], [-84, -64], [-88, -118], [-46, -94], [-30, -146], [4, -104], [36, -150], [50, -100], [92, -124], [86, -70], [122, -72], [110, -20], [70 + f, -44], [36 + f, -26], [0 + f, -48], [-36 + f, -28], [-72 + f, -46]];
    P(pts); fs(col, OL, BLACK); strands([[[-60, -70], [-50, -92], [-34, -110]], [[10, -70], [24, -96], [34, -118]], [[64, -66], [76, -84], [86, -98]]]);
    return;
  }
};

// ---------- hands ----------
// As in the reference, arms are plain black lines. A hand is only a hint: three short strokes ("open"), one ("point"), or nothing.
export const hand = (c, x, y, rot, pose = "relaxed", side = 1, k = 1) => {
  withT(x, y, rot, k * side, k, () => {
    if (pose === "open" || pose === "claw" || pose === "flat") [-0.62, 0, 0.62].forEach((a) => line(0, 0, Math.sin(a) * 19, -Math.cos(a) * 19, BLACK, LW * 0.6));
    else if (pose === "point" || pose === "two") { line(0, 0, 0, -24, BLACK, LW * 0.66); line(0, 2, -11, -5, BLACK, LW * 0.55); }
  });
};

// ---------- body ----------
// outfit kinds: shirt (collar, optional tie, pattern), tee, apron, hoodie, suit, robe, dress, overall
const torsoPts = (c, lean = 0) => { const sw = (c.sw ?? 60) + 22, bw = (c.bw ?? 76) + 14, h = c.bh ?? 210, y0 = 62; return [[-sw + lean * 0.2, y0], [0, y0 - 12], [sw + lean * 0.2, y0], [bw + 6 + lean, y0 + h * 0.55], [bw * 0.86 + lean, y0 + h], [0 + lean, y0 + h + 10], [-bw * 0.86 + lean, y0 + h], [-bw - 6 + lean, y0 + h * 0.55]]; };
const torso = (c, q) => {
  const o = c.outfit ?? { kind: "tee", col: "#4a90d9" }, lean = q.lean ?? 0, pts = torsoPts(c, lean), path = () => S(pts, true, 0.5);
  path(); fill(o.col);
  clipTo(path, () => {
    // flat shadow on the side away from the light and under the head
    ctx.save(); ctx.translate(46, 30); path(); ctx.restore();
    ctx.globalCompositeOperation = "source-atop";
    ell(-10, 70, 92, 46); fill(alpha(dark(o.col, 0.72), 0.55));
    ctx.globalCompositeOperation = "source-over";
    ctx.beginPath(); ctx.rect(46 + lean * 0.6, 40, 200, 400); fill(alpha(dark(o.col, 0.74), 0.5));
    if (o.pattern === "check") { for (let i = -6; i <= 6; i++) { line(i * 24 + lean * 0.5, 40, i * 24 + lean, 320, alpha(o.pcol ?? "#ffffff", 0.55), 3); line(-120, 70 + (i + 6) * 24, 140, 70 + (i + 6) * 24, alpha(o.pcol ?? "#ffffff", 0.55), 3); } }
    if (o.pattern === "stripe") for (let i = 0; i < 9; i++) { rr(-130, 80 + i * 34, 280, 15, 0); fill(alpha(o.pcol ?? "#ffffff", 0.7)); }
    if (o.pattern === "dots") for (let i = 0; i < 60; i++) { ell(-90 + (i % 7) * 30 + ((i / 7) | 0) % 2 * 15, 86 + ((i / 7) | 0) * 28, 5.5, 5.5); fill(alpha(o.pcol ?? "#ffffff", 0.8)); }
    if (o.kind === "apron") { rr(-52 + lean, 118, 104, 200, 14); fs(o.apron ?? "#f4efe2", 5); rr(-26 + lean, 180, 52, 40, 8); stroke(alpha(INK, 0.6), 4); line(-52 + lean, 122, -34, 60, o.apron ?? "#f4efe2", 9); line(52 + lean, 122, 34, 60, o.apron ?? "#f4efe2", 9); }
    if (o.kind === "suit") { P([[-34, 50], [34, 50], [6 + lean * 0.4, 176], [-6 + lean * 0.4, 176]]); fill(o.shirt ?? "#fbf7ee"); P([[-58, 52], [-30, 50], [0 + lean * 0.4, 182], [-30 + lean * 0.3, 150]]); fs(light(o.col, 0.12), 4.5); P([[58, 52], [30, 50], [0 + lean * 0.4, 182], [30 + lean * 0.3, 150]]); fs(light(o.col, 0.12), 4.5); line(lean * 0.4, 182, lean, 330, alpha(INK, 0.55), 4); ell(8 + lean * 0.6, 214, 5, 5); fs(o.btn ?? "#ffd400", 3); ell(8 + lean * 0.8, 252, 5, 5); fs(o.btn ?? "#ffd400", 3); }
    if (o.kind === "overall") { rr(-46 + lean, 130, 92, 190, 10); fs(o.bib ?? "#3f6fb5", 5); line(-40 + lean, 134, -50, 56, o.bib ?? "#3f6fb5", 15); line(40 + lean, 134, 50, 56, o.bib ?? "#3f6fb5", 15); ell(-34 + lean, 146, 6, 6); fs("#e9c46a", 3); ell(34 + lean, 146, 6, 6); fs("#e9c46a", 3); }
    if (o.kind === "robe") { line(lean * 0.4, 60, lean, 330, alpha(INK, 0.5), 4); rr(-90 + lean, 196, 180, 22, 6); fs(o.belt ?? "#e9c46a", 4.5); }
    if (o.tie) { P([[-9, 80], [9, 80], [15 + lean * 0.5, 190], [0 + lean * 0.5, 214], [-15 + lean * 0.5, 190]]); fs(o.tie, 4.5); P([[-11, 62], [11, 62], [8, 84], [-8, 84]]); fs(dark(o.tie, 0.85), 4.5); }
    if (o.buttons) for (let i = 0; i < 4; i++) { ell(lean * (i / 4), 110 + i * 44, 6, 6); fs(o.buttons, 3.5); }
    if (o.kind === "shirt" || (o.collar && o.kind !== "suit")) { const cc = o.collar ?? light(o.col, 0.35); P([[-44, 52], [-6, 60], [-20, 96]]); fs(cc, 4.5); P([[44, 52], [6, 60], [20, 96]]); fs(cc, 4.5); }
    if (o.kind === "hoodie") { quad([-40, 60], [0, 108], [40, 60]); stroke(dark(o.col, 0.7), 12); line(-12, 96, -14, 150, "#fbf7ee", 4); line(12, 96, 14, 150, "#fbf7ee", 4); rr(-44 + lean, 210, 88, 50, 16); stroke(alpha(INK, 0.5), 4); }
    if (o.logo) o.logo(lean);
  });
  path(); stroke(BLACK, LW);
};
const legs = (c, q) => {
  const lean = q.lean ?? 0, y0 = 62 + (c.bh ?? 210) - 4, L = c.leg ?? 150, st = q.stance ?? 1, walk = q.walk ?? 0;
  [-1, 1].forEach((s) => {
    const ph = walk + (s > 0 ? Math.PI : 0), fx = s * 34 * st + lean * 0.3 + Math.sin(ph) * 30, fy = y0 + L - Math.max(0, Math.cos(ph)) * 18 * (walk ? 1 : 0);
    S([[s * 30 + lean, y0 - 6], [s * 32 * st + lean * 0.6 + Math.sin(ph) * 8, y0 + L * 0.5], [fx, fy]], false); stroke(BLACK, LW);
    line(fx, fy, fx + (walk ? Math.sign(q.face || 1) : s) * 24, fy + 2, BLACK, LW);
  });
};
// arm: {to: [x, y] hand position in local units (relative to the head centre), pose, rot, bend, front}
const arm = (c, q, side, a) => {
  if (!a) a = {};
  const lean = q.lean ?? 0;
  const sh = [side * ((c.sw ?? 60) + 12) + lean * 0.2, 104];
  const to = a.to ?? [side * ((c.bw ?? 76) + 34) + lean, 250];
  const mx = (sh[0] + to[0]) / 2, my = (sh[1] + to[1]) / 2, dx = to[0] - sh[0], dy = to[1] - sh[1], len = Math.hypot(dx, dy) || 1;
  const bend = (a.bend ?? 0.28) * side * (a.flip ? -1 : 1), el = [mx - (dy / len) * len * bend, my + (dx / len) * len * bend];
  const ang = a.rot ?? Math.atan2(to[1] - el[1], to[0] - el[0]) + Math.PI / 2;
  if (a.under) a.under(to, ang);
  S([sh, el, to], false, 0.5); stroke(BLACK, LW);
  hand(c, to[0], to[1], ang, a.pose ?? "relaxed", a.hside ?? side, a.k ?? 1);
  if (a.hold) a.hold(to, ang);
};

// ---------- the whole figure ----------
// c: character sheet. q: pose {x, y, s, flip, tilt, face, look, brow, lid, mouth, mood, armL, armR, lean, legs, bob, ...}
export const figure = (c, q = {}) => {
  const s = q.s ?? 1, face = q.face ?? 0;
  ctx.save(); ctx.translate(q.x ?? 0, q.y ?? 0); ctx.scale(s * (q.flip ? -1 : 1), s);
  if (q.rot) ctx.rotate(q.rot);
  const hx = (q.hx ?? 0) + (q.lean ?? 0) * 0.1, hy = (q.hy ?? 0) + (q.bob ?? 0), tilt = q.tilt ?? 0;
  const aL = q.armL ?? {}, aR = q.armR ?? {};
  if (q.legs) legs(c, q);
  if (!q.noBody) {
    if (!aL.front) arm(c, q, -1, aL); if (!aR.front) arm(c, q, 1, aR);
    torso(c, q);
  }
  // head
  ctx.save(); ctx.translate(hx, hy + 76); ctx.rotate(tilt); { const hk = c.hk ?? 1.22; ctx.scale(hk * (q.hs ? q.hs[0] : 1), hk * (q.hs ? q.hs[1] : 1)); } ctx.translate(0, -76);
  hair(c, q, true);
  const hp = headPts(c), head = () => S(hp, true, 0.5);
  head(); fill(c.skin);
  clipTo(head, () => {
    // flat skin with a darker tone on the lower part of the face, as in the reference
    head(); fill(c.shadeCol ?? dark(c.skin, 0.86));
    ell(-4 + face * 6, -34, (c.rx ?? 100) * 1.3, (c.ry ?? 94) * 1.08); fill(c.skin);
    if (c.stubble) { const r = rng(c.seed ?? 3); for (let i = 0; i < 26; i++) { const x = (r() - 0.5) * 170 + face * 12, y = 40 + r() * 50; ell(x, y, 2.2, 2.2); fill(alpha(BLACK, 0.5)); } }
  });
  head(); stroke(BLACK, OL);
  hair(c, q, false);
  if (c.hair !== "bald") { head(); stroke(BLACK, OL); }
  // face
  const fx = face * 24, fy = c.faceY ?? 6, k = c.eyeK ?? 1, gap = c.eyeGap ?? 40;
  const exL = fx - gap * (1 - face * 0.12), exR = fx + gap * (1 + face * 0.12), ey = fy - 6 + (q.eyeDy ?? 0);
  const kL = k * (1 - Math.max(0, face) * 0.1), kR = k * (1 + Math.min(0, face) * 0.1);
  eye(c, q, -1, exL, ey, kL); eye(c, q, 1, exR, ey, kR);
  if (c.glasses) {
    const g = c.glasses, gw = 37 * k, gh = 31 * k, gy = ey - 1;
    [[exL, kL], [exR, kR]].forEach(([x, kk]) => { rr(x - gw * kk, gy - gh, gw * 2 * kk, gh * 2, g.round ? gh : 11); fill(alpha("#cfe8ff", 0.2)); rr(x - gw * kk, gy - gh, gw * 2 * kk, gh * 2, g.round ? gh : 11); stroke(g.col ?? "#33303a", 7.5); });
    line(exL + gw * kL, gy - 4, exR - gw * kR, gy - 4, g.col ?? "#33303a", 7.5);
    line(exL - gw * kL, gy - 6, -(c.rx ?? 100) + 4, gy - 12, g.col ?? "#33303a", 6.5); line(exR + gw * kR, gy - 6, (c.rx ?? 100) - 4, gy - 12, g.col ?? "#33303a", 6.5);
  }
  if ((q.eyes ?? c.eyes) !== "happy" || true) { brow(c, q, -1, exL, ey, kL); brow(c, q, 1, exR, ey, kR); }
  if (false) { quad([fx + 2, fy + 14], [fx + 12 + face * 6, fy + 22], [fx + 2, fy + 27]); stroke(dark(c.skin, 0.62), 4.5); }
  if (c.moustache) { S([[fx - 34, fy + 40], [fx - 14, fy + 28], [fx, fy + 34], [fx + 14, fy + 28], [fx + 34, fy + 40], [fx + 16, fy + 44], [fx, fy + 40], [fx - 16, fy + 44]], true, 0.6); fs(c.moustache, 4.5); }
  ctx.save(); ctx.translate(fx + (q.mouthDx ?? 0), fy + (c.mouthY ?? 46) + (c.moustache ? 10 : 0)); if (q.mouthRot) ctx.rotate(q.mouthRot); mouth(c, q); ctx.restore();
  // extras
  if (q.tears) { [exL, exR].forEach((x, i) => { const t = (q.tears + i * 0.37) % 1; ell(x + (i ? 8 : -8), ey + 22 + t * 54, 6.5, 10); fs("#7fd3ff", 3.5); ell(x, ey + 16, 15, 6); fill(alpha("#7fd3ff", 0.85)); }); }
  if (q.sweat) { const t = q.sweat % 1; withT(-(c.rx ?? 100) * 0.78 * (face >= 0 ? 1 : -1), -52 + t * 30, 0, 1, 1, () => { S([[0, -15], [9, 2], [0, 11], [-9, 2]], true, 0.7); fs("#8fdcff", 4); }); }
  if (q.vein) { withT(72, -62, 0.2, 1, 1, () => { line(-12, 0, -3, -3, "#e63946", 5); line(3, -12, 0, -3, "#e63946", 5); line(12, 0, 3, 3, "#e63946", 5); line(-3, 12, 0, 3, "#e63946", 5); }); }
  if (c.hat) c.hat(q);
  ctx.restore();
  if (!q.noBody) { if (aL.front) arm(c, q, -1, aL); if (aR.front) arm(c, q, 1, aR); }
  ctx.restore();
};

// ---------- speech ----------
// words: [{t, d, w}] seconds. Returns the mouth shape at time t (held on twos by the caller).
const VOW = { a: "A", á: "A", e: "E", é: "E", i: "I", í: "I", o: "O", ó: "O", u: "U", ú: "U", ü: "U" };
export const visemes = (words) => {
  const out = [];
  for (const w of words) {
    const letters = w.w.toLowerCase().replace(/[^a-záéíóúüñ]/g, ""); if (!letters) continue;
    const seq = [];
    for (let i = 0; i < letters.length; i++) {
      const ch = letters[i]; let v = VOW[ch];
      if (!v) { if ("mbp".includes(ch) || (ch === "v")) v = "M"; else if (ch === "f") v = "F"; else if (ch === "h" || (ch === "u" && letters[i - 1] === "q")) continue; else v = "S"; }
      if (ch === "u" && (letters[i - 1] === "q" || (letters[i - 1] === "g" && "eiéí".includes(letters[i + 1] ?? "")))) continue;
      const wt = v === "S" || v === "M" || v === "F" ? 0.55 : 1.25;
      if (seq.length && seq[seq.length - 1][0] === v) seq[seq.length - 1][1] += wt * 0.6; else seq.push([v, wt]);
    }
    const tot = seq.reduce((a, b) => a + b[1], 0) || 1; let t = w.t;
    for (const [v, wt] of seq) { const d = (w.d * wt) / tot; out.push({ t, d, v }); t += d; }
  }
  return out;
};
export const mouthAt = (vis, t) => {
  // binary search would be nicer; the lists are short
  for (let i = 0; i < vis.length; i++) { const v = vis[i]; if (t >= v.t && t < v.t + v.d + 0.03) return v.v; if (v.t > t) break; }
  return null;
};
