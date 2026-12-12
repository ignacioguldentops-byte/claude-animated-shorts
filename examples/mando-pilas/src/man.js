// The sketch character, built from the user's notes of 2026-12-11 on the reference short (own design, same construction):
// a very big head, a pure black line of one weight on head, body and limbs, round black eyes, a flat black mouth that
// moves, very thin brows right above the eyes, the stubble as a darker tone with a clean edge (no dots), short hair
// hugging the head with its own line, clothes drawn inside the body shape, and line arms with an elbow that start on the
// outline where the head meets the body. Every face value is a number, so expressions change continuously.
// Local units: origin at the head centre, head 244 wide.
import { ctx, S, P, ell, rr, fill, stroke, line, quad, withT, clipTo, lerp, clamp, TAU, alpha, dark, light, rng } from "./eng.js";

export const K = "#000000", LW = 12.5;                 // the line: 5.1 % of the head width
const HRX = 122, HRY = 112, BW = 75, BTOP = 90, BH = 152, ARM = 86;
export const SHOULDER = (side) => [side * (BW - 1), BTOP + 24];
// the reflection: the same man, his hair parted on the other side
export const REFL_C = null;
export const PACO = { skin: "#f6c49c", tone: "#dfa57c", hair: "#4a2a18", shirt: "#2f6bff", shirtD: "#1f4fd1", flower: "#ffd23f", leaf: "#35d19b", collar: "#5b8cff" };

// the visitor: same construction (big head, one black line, round black eyes, line arms), own design: mint skin, two antennae, a magenta suit
export const ZORG = { alien: true, skin: "#7ee08a", tone: "#58c46e", shirt: "#c03cff", shirtD: "#8a22c9", trim: "#ffd23f", eyeK: 1.32, ball: "#ff5fa2" };

const headPts = (() => { const n = 72, e = 2.7, out = []; for (let i = 0; i < n; i++) { const a = (i / n) * TAU, c = Math.cos(a), s = Math.sin(a); out.push([HRX * Math.sign(c) * Math.pow(Math.abs(c), 2 / e) * (1 + 0.035 * s), HRY * Math.sign(s) * Math.pow(Math.abs(s), 2 / e)]); } return out; })();
const head = () => S(headPts, true, 0.5);

// two-bone arm: shoulder, target, bend (+1 / -1 picks the elbow side). Returns the elbow, the hand and the curve control point.
const ik = (sh, to, bend) => {
  let dx = to[0] - sh[0], dy = to[1] - sh[1], d = Math.hypot(dx, dy);
  const A = clamp(d / 2 + 1, ARM, ARM * 1.32), m = A * 2 - 1.5;            // a line arm may stretch a little when it reaches far
  if (d > m) { dx *= m / d; dy *= m / d; d = m; } if (d < 2) { d = 2; dy = 2; dx = 0; }
  const k = d / 2, h = Math.sqrt(Math.max(0, A * A - k * k)), ux = dx / d, uy = dy / d;
  const el = [sh[0] + ux * k - uy * h * bend, sh[1] + uy * k + ux * h * bend], hand = [sh[0] + dx, sh[1] + dy];
  return { el, hand, c: [2 * el[0] - (sh[0] + hand[0]) / 2, 2 * el[1] - (sh[1] + hand[1]) / 2] };
};
// bend +1: the elbow points away from the body for a hanging or reaching arm; -1: elbow down for a raised hand
const solve = (side, a = {}) => ik(SHOULDER(side), a.to ?? [side * (BW + 30), BTOP + 150], -(a.bend ?? 1) * side);
// where the hands are, in world units, without drawing
export const hands = (q) => { const s = q.s ?? 1, f = (side, a) => { const h = solve(side, a ?? {}).hand; return [(q.x ?? 0) + h[0] * s, (q.y ?? 0) + h[1] * s]; }; return { L: f(-1, q.armL), R: f(1, q.armR) }; };
const arm = (side, a = {}) => {
  const sh = SHOULDER(side), r = solve(side, a);
  if (a.hide) return r.hand;
  ctx.beginPath(); ctx.moveTo(sh[0], sh[1]); ctx.quadraticCurveTo(r.c[0], r.c[1], r.hand[0], r.hand[1]); stroke(K, LW);
  const ang = Math.atan2(r.hand[1] - r.c[1], r.hand[0] - r.c[0]), fa = a.fa ?? ang;
  if (a.hand === "open") [-0.6, 0, 0.6].forEach((d) => line(r.hand[0], r.hand[1], r.hand[0] + Math.cos(fa + d) * (a.fl ?? 20), r.hand[1] + Math.sin(fa + d) * (a.fl ?? 20), K, LW * 0.58));
  else if (typeof a.hand === "number") { const n = Math.round(a.hand); for (let i = 0; i < n; i++) { const d = -Math.PI / 2 + (i - (n - 1) / 2) * 0.42; line(r.hand[0], r.hand[1], r.hand[0] + Math.cos(d) * 25, r.hand[1] + Math.sin(d) * 25, K, LW * 0.58); } ell(r.hand[0], r.hand[1], LW * 0.62, LW * 0.62); fill(K); }
  else if (a.hand === "point") line(r.hand[0], r.hand[1], r.hand[0] + Math.cos(fa) * (a.fl ?? 26), r.hand[1] + Math.sin(fa) * (a.fl ?? 26), K, LW * 0.62);
  else if (a.hand === "fist") { ell(r.hand[0], r.hand[1], LW * 0.85, LW * 0.85); fill(K); }
  return r.hand;
};

const body = (c, q) => {
  const path = () => rr(-BW, BTOP, BW * 2, BH, [30, 30, 44, 44]);
  path(); fill(c.shirt);
  if (c.alien) { clipTo(path, () => {
    ctx.beginPath(); ctx.rect(BW * 0.42, BTOP, BW, BH); fill(alpha(c.shirtD, 0.8));
    P([[-BW, BTOP], [BW, BTOP], [BW, BTOP + 30], [0, BTOP + 66], [-BW, BTOP + 30]]); fill(c.trim); P([[-BW, BTOP + 30], [0, BTOP + 66], [BW, BTOP + 30]], false); stroke(K, 4);
    ctx.beginPath(); ctx.rect(-BW, BTOP + 112, BW * 2, 18); fill(c.trim); line(-BW, BTOP + 112, BW, BTOP + 112, K, 3.5); line(-BW, BTOP + 130, BW, BTOP + 130, K, 3.5);
    ell(0, BTOP + 121, 15, 15); fill("#39e6ff"); ell(0, BTOP + 121, 15, 15); stroke(K, 3.5); ell(-4, BTOP + 117, 4.5, 3); fill("#ffffff");
    ell(0, BTOP + 88, 9, 9); fill("#39e6ff"); ell(0, BTOP + 88, 9, 9); stroke(K, 3);
  }); path(); stroke(K, LW); return; }
  clipTo(path, () => {
    ctx.beginPath(); ctx.rect(BW * 0.42, BTOP, BW, BH); fill(alpha(c.shirtD, 0.75));                      // side shade
    const r = rng(7); for (let i = 0; i < 9; i++) { const x = -BW + 14 + r() * (BW * 2 - 28), y = BTOP + 44 + r() * (BH - 50), a = r() * TAU;   // printed leaves and flowers
      if (i % 2) withT(x, y, a, 1, 1, () => { for (let p = 0; p < 5; p++) { ell(Math.cos(p * TAU / 5) * 8, Math.sin(p * TAU / 5) * 8, 6.5, 6.5); fill(c.flower); } ell(0, 0, 4.5, 4.5); fill("#ff7a59"); });
      else withT(x, y, a, 1, 1, () => { ell(0, 0, 17, 7); fill(c.leaf); line(-15, 0, 15, 0, alpha("#0d7a55", 0.8), 2); ell(9, 9, 13, 5.5, 0.9); fill(c.leaf); }); }
    if (q.back) return;
    P([[-46, BTOP + 12], [-4, BTOP + 22], [-2, BTOP + 74]]); fill(c.collar); P([[-46, BTOP + 12], [-4, BTOP + 22], [-2, BTOP + 74]]); stroke(K, 4);
    P([[46, BTOP + 12], [4, BTOP + 22], [2, BTOP + 74]]); fill(c.collar); P([[46, BTOP + 12], [4, BTOP + 22], [2, BTOP + 74]]); stroke(K, 4);
    line(0, BTOP + 70, 0, BTOP + BH, alpha(K, 0.55), 3); for (let i = 0; i < 2; i++) { ell(0, BTOP + 94 + i * 34, 5, 5); fill("#ffffff"); ell(0, BTOP + 94 + i * 34, 5, 5); stroke(K, 2.5); }
  });
  path(); stroke(K, LW);
};
const legs = () => { [-1, 1].forEach((s) => { line(s * 30, BTOP + BH - 4, s * 32, BTOP + BH + 78, K, LW); line(s * 32, BTOP + BH + 78, s * 32 + s * 24, BTOP + BH + 80, K, LW); }); };

const mouth = (m) => {
  const w = m.w ?? 26, open = clamp(m.open ?? 0), sm = m.smile ?? 0, round = m.round ?? 0, yc = -sm * 7;
  if (open < 0.07) { ctx.beginPath(); ctx.moveTo(-w, yc); ctx.quadraticCurveTo(0, yc + sm * 26, w, yc); stroke(K, 6.5); return; }
  const h = open * 50, top = -round * h * 0.55 + Math.max(0, sm) * 3;
  ctx.beginPath(); ctx.moveTo(-w, yc); ctx.bezierCurveTo(-w, yc + top * 1.33, w, yc + top * 1.33, w, yc); ctx.bezierCurveTo(w * (1 + sm * 0.1), yc + h * 1.33, -w * (1 + sm * 0.1), yc + h * 1.33, -w, yc); ctx.closePath(); fill(K); stroke(K, 5);
};

// q: {x, y, s, face, tilt, hx, hy, eyes: {r, blink, look}, brow: {l: [raise, angle, curve], r: [...], a}, mouth: {w, open, smile, round},
//     tears (0..1), tt (time for the tears), armL, armR: {to: [x, y], bend, hand, back}, legs, bodyRot, breathe}
// Returns the hands in world units: {L: [x, y], R: [x, y]}.
export const figure = (c, q = {}) => {
  const s = q.s ?? 1, face = q.face ?? 0, aL = q.armL ?? {}, aR = q.armR ?? {};
  ctx.save(); ctx.translate(q.x ?? 0, q.y ?? 0); ctx.scale(s, s); if (q.bodyRot) { ctx.translate(0, BTOP + BH); ctx.rotate(q.bodyRot); ctx.translate(0, -BTOP - BH); }
  const br = q.breathe ?? 0; let hL, hR;
  if (q.pass === "arms") { hL = arm(-1, aL); hR = arm(1, aR); ctx.restore(); const wx0 = (p) => [(q.x ?? 0) + p[0] * s, (q.y ?? 0) + p[1] * s]; return { L: wx0(hL), R: wx0(hR) }; }
  if (q.legs) legs();
  if (aL.back) hL = arm(-1, aL); if (aR.back) hR = arm(1, aR);
  ctx.save(); ctx.translate(0, BTOP + BH); ctx.scale(1 + br * 0.012, 1 - br * 0.012); ctx.translate(0, -BTOP - BH); body(c, q); ctx.restore();
  // ---- head ----
  ctx.save(); ctx.translate((q.hx ?? 0), (q.hy ?? 0) - br * 1.6 + 96); ctx.rotate(q.tilt ?? 0); if (q.hs) ctx.scale(q.hs[0], q.hs[1]); ctx.translate(0, -96);
  if (c.alien) { const an = q.ant ?? 0; [-1, 1].forEach((sd) => { const bx = sd * 50 + face * 14, tx = sd * 92 + face * 20 + an * 26 * (sd > 0 ? 1 : 0.8), ty = -206 + Math.abs(an) * 16 + (q.antDrop ?? 0) * 70;
    ctx.beginPath(); ctx.moveTo(bx, -98); ctx.quadraticCurveTo(bx + sd * 6 + an * 30, -170, tx, ty); stroke(K, LW);
    ell(tx, ty, 19, 19); fill(c.ball); ell(tx, ty, 19, 19); stroke(K, LW * 0.8); ell(tx - 6, ty - 6, 5, 4, -0.6); fill(alpha("#ffffff", 0.85)); }); }
  if (q.back) {   // seen from behind: hair over most of the head, the nape below, no face
    head(); fill(c.skin); clipTo(head, () => { S([[-150, 150], [-150, -150], [150, -150], [150, 150], [96, 150], [104, 52], [60, 66], [0, 58], [-60, 66], [-104, 52], [-96, 150]], true, 0.3); fill(c.hair);
      S([[-104, 52], [-60, 66], [0, 58], [60, 66], [104, 52]], false, 0.4); stroke(K, LW * 0.62); ctx.beginPath(); ctx.moveTo(-20, -96); ctx.quadraticCurveTo(10, -40, -6, 20); stroke(alpha(K, 0.35), 4); });
    head(); stroke(K, LW); ctx.restore(); if (q.pass !== "body") { hL = arm(-1, aL); hR = arm(1, aR); } ctx.restore(); return null; }
  head(); fill(c.skin);
  if (c.alien) clipTo(head, () => { const f = face * 22; ell(f * 0.4, 150, 170, 96); fill(c.tone); ell(-64 + f, 34, 20, 11); fill(alpha("#3fae5a", 0.55)); ell(72 + f, 34, 20, 11); fill(alpha("#3fae5a", 0.55));
    [[-70, -66, 15], [-38, -84, 9], [66, -72, 12]].forEach(([x, y, r]) => { ell(x + f, y, r, r * 0.8); fill(alpha("#58c46e", 0.9)); }); });
  else clipTo(head, () => {
    const f = face * 22;   // stubble: a darker tone on the lower face with a clean edge
    S([[-150, 26], [-104 + f * 0.5, 32], [-64 + f, 42], [-30 + f, 35], [f, 31], [30 + f, 35], [64 + f, 42], [104 + f * 0.5, 32], [150, 26], [150, 160], [-150, 160]], true, 0.5); fill(c.tone);
    // hair: a short cap that hugs the head, with sideburns, and its own line
    let hl = [[-150, 36], [-112, 30], [-104 + f * 0.4, -18], [-80 + f * 0.6, -50], [-34 + f, -58], [8 + f, -50], [36 + f, -66], [80 + f * 0.6, -54], [106 + f * 0.4, -20], [112, 30], [150, 36]];
    if (c.mirror) hl = hl.map(([x, y]) => [2 * f - x, y]).reverse();
    ctx.beginPath(); ctx.moveTo(-150, 36); ctx.lineTo(-150, -150); ctx.lineTo(150, -150); ctx.lineTo(150, 36); for (let i = hl.length - 1; i >= 0; i--) ctx.lineTo(hl[i][0], hl[i][1]); ctx.closePath(); fill(c.hair);
    P(hl, false); stroke(K, LW * 0.62);
  });
  head(); stroke(K, LW);
  // old age (the fast-forward gag): forehead lines and a long beard drawn on purpose - a clean shape with its line and a few strands
  if (q.old) { ctx.globalAlpha = clamp(q.old * 2); const f2 = face * 26; [[-44, -60], [-36, -44]].forEach(([dx, yy], i) => { ctx.beginPath(); ctx.moveTo(f2 + dx, yy); ctx.quadraticCurveTo(f2, yy - 7, f2 - dx, yy); stroke(K, 3.2); });
    [-1, 1].forEach((sd) => { ctx.beginPath(); ctx.moveTo(f2 + sd * 64, 18); ctx.quadraticCurveTo(f2 + sd * 76, 30, f2 + sd * 70, 44); stroke(alpha(K, 0.55), 3); }); ctx.globalAlpha = 1; }
  if (q.beard) { const L = q.beard * 125, f2 = face * 24, sw = Math.sin((q.tt ?? 0) * 2.2) * 4 * q.beard;
    // a pointed beard drawn on purpose: it starts under the cheekbones, leaves the mouth free, narrows in soft tufts and
    // ends in a curled tip; strands flow in S-curves of different lengths (CLAUDE.md: "La barba larga esta muy mal hecha")
    const side = (sd) => { const o = []; for (let i = 0; i <= 10; i++) { const u = i / 10, w = 98 * Math.pow(1 - u, 0.8) * (1 + 0.12 * Math.sin(u * Math.PI)) + 8 * Math.abs(Math.sin(u * Math.PI * 4.5)) * (1 - u);
      o.push([sd * w + f2 * (0.4 + 0.7 * u) + sw * u, 36 + (92 + L) * u]); } return o; };
    const lt = side(-1), rt = side(1).reverse(), tip = [f2 * 1.1 + sw, 128 + L];
    const bp = [...lt.slice(0, -1), [tip[0] - 8, tip[1] - 4], [tip[0] + 6, tip[1] + 6], [tip[0] + 20, tip[1] - 8], [tip[0] + 12, tip[1] - 22], ...rt.slice(1), [74 + f2, 52], [44 + f2, 88], [f2, 98], [-44 + f2, 88], [-74 + f2, 52]];
    const shp = () => S(bp, true, 0.45);
    ctx.globalAlpha = clamp(q.beard * 4); shp(); ctx.fillStyle = (() => { const g = ctx.createLinearGradient(0, 40, 0, 128 + L); g.addColorStop(0, "#ffffff"); g.addColorStop(0.6, "#f1f0fa"); g.addColorStop(1, "#cfd0e6"); return g; })(); ctx.fill();
    clipTo(shp, () => {
      ctx.fillStyle = (() => { const g = ctx.createLinearGradient(-110 + f2, 0, 110 + f2, 0); g.addColorStop(0, alpha("#9ea0c8", 0.35)); g.addColorStop(0.3, alpha("#ffffff", 0)); g.addColorStop(0.7, alpha("#ffffff", 0)); g.addColorStop(1, alpha("#9ea0c8", 0.4)); return g; })(); ctx.fillRect(-140 + f2, 30, 280, 140 + L);
      ell(f2, 100, 60, 16); fill(alpha("#a9abd0", 0.35));   // the shadow under the lip
      [[-3, 0.62], [-2, 0.86], [-1, 0.7], [0, 0.95], [1, 0.74], [2, 0.82], [3, 0.58]].forEach(([k, len]) => { const x0 = f2 + k * 26, y0 = 104 + Math.abs(k) * 4, y1 = 104 + (L + 10) * len, x1 = f2 * (0.6 + 0.5 * len) + k * 10 + sw * len;
        ctx.beginPath(); ctx.moveTo(x0, y0); ctx.bezierCurveTo(x0 + 10 + k * 2, y0 + (y1 - y0) * 0.35, x1 - 12, y0 + (y1 - y0) * 0.65, x1, y1); stroke(alpha("#a2a4c8", 0.85), 3.2); });
      for (let i = 0; i < 9; i++) { const u = 0.25 + i * 0.08, y = 36 + (92 + L) * u, w = 98 * Math.pow(1 - u, 0.8); [-1, 1].forEach((sd) => { const x = sd * (w - 10) + f2 * (0.4 + 0.7 * u) + sw * u; ctx.beginPath(); ctx.moveTo(x, y - 12); ctx.quadraticCurveTo(x - sd * 6, y, x - sd * 2, y + 12); stroke(alpha("#b8b9d8", 0.8), 2.6); }); }
    });
    shp(); stroke(K, LW * 0.62); ctx.globalAlpha = 1; }
  if (q.messy) [[-70, -100, -0.5], [-20, -112, -0.15], [34, -110, 0.25], [80, -94, 0.6]].forEach(([tx, ty, a]) => withT(tx + face * 20, ty, a, q.messy, q.messy, () => { P([[-20, 12], [0, -34], [20, 12]]); fill(c.hair); ctx.beginPath(); ctx.moveTo(-20, 8); ctx.lineTo(0, -34); ctx.lineTo(20, 8); stroke(K, LW * 0.62); }));
  // face
  const fx = face * 26, ey = 2 + (q.faceY ?? 0), e = q.eyes ?? {}, look = e.look ?? [0, 0], EK = c.eyeK ?? 1, R = 15.5 * (e.r ?? 1) * EK, gap = 41 + (EK - 1) * 26;
  const exs = [fx - gap * (1 - face * 0.1), fx + gap * (1 + face * 0.1)];
  if (q.tears) clipTo(head, () => { exs.forEach((x, i) => { const w = 15 * q.tears, t = q.tt ?? 0;   // blue streams down the cheeks
    S([[x - w * 0.5, ey + R * 0.6], [x - w * 0.7 + Math.sin(t * 2 + i) * 2, ey + 50], [x - w * 0.8 + (i ? 6 : -6), ey + 130], [x + w * 0.8 + (i ? 6 : -6), ey + 130], [x + w * 0.7 + Math.sin(t * 2 + i) * 2, ey + 50], [x + w * 0.5, ey + R * 0.6]], true, 0.5); fill("#39a9ff");
    for (let k2 = 0; k2 < 3; k2++) { const u = ((t * 0.9 + k2 / 3 + i * 0.17) % 1); ell(x + (i ? 4 : -4) * u, ey + R + u * 96, w * 0.26, w * 0.5); fill("#bfe6ff"); } }); });
  exs.forEach((x, i) => { const bl = clamp(i ? e.blinkR ?? e.blink ?? 0 : e.blinkL ?? e.blink ?? 0), px = x + look[0] * 7, py = ey + look[1] * 6;
    if (bl > 0.86) { ctx.beginPath(); ctx.moveTo(px - R * 1.1, py + 1); ctx.quadraticCurveTo(px, py + 7, px + R * 1.1, py + 1); stroke(K, 5.5); } else { ell(px, py, R, R * (c.alien ? 1.22 : 1) * (1 - bl * 0.9)); fill(K); if (c.alien && bl < 0.5) { ell(px - R * 0.32, py - R * 0.42, R * 0.24, R * 0.2); fill("#ffffff"); } } });
  const b = q.brow ?? {}, ba = b.a ?? 1;
  if (ba > 0.02) { ctx.globalAlpha = ba; exs.forEach((x, i) => { const v = (i ? b.r : b.l) ?? [0, 0, 0.5], side = i ? 1 : -1;
    ctx.save(); ctx.translate(x + look[0] * 3, ey - R - 9 - v[0] * 15); ctx.rotate(v[1] * side); ctx.beginPath(); ctx.moveTo(-17, 2); ctx.quadraticCurveTo(0, -(v[2] ?? 0.5) * 13, 17, 2); stroke(K, 4.4); ctx.restore(); }); ctx.globalAlpha = 1; }
  ctx.save(); ctx.translate(fx + (q.mouthDx ?? 0), 60 + (q.faceY ?? 0)); mouth(q.mouth ?? {}); ctx.restore();
  if (q.beard > 0.3) { ctx.globalAlpha = clamp((q.beard - 0.3) * 3); withT(fx + (q.mouthDx ?? 0), 44 + (q.faceY ?? 0), 0, 1, 1, () => { const sh = () => S([[0, -6], [-22, -12], [-50, -4], [-62, 12], [-40, 8], [-18, 10], [0, 6], [18, 10], [40, 8], [62, 12], [50, -4], [22, -12]], true, 0.4);
    sh(); fill("#f4f4fa"); sh(); stroke(K, LW * 0.5); }); ctx.globalAlpha = 1; }
  if (q.sweat) { const t = q.sweat % 1; withT(-HRX * 0.72, -30 + t * 34, 0, 1, 1, () => { S([[0, -15], [9, 2], [0, 11], [-9, 2]], true, 0.7); fill("#8fdcff"); S([[0, -15], [9, 2], [0, 11], [-9, 2]], true, 0.7); stroke(K, 3); }); }
  ctx.restore();
  if (q.tears && q.tears > 0.5) { const t = q.tt ?? 0; [-1, 1].forEach((sd, i) => { const u = (t * 0.8 + i * 0.5) % 1; ell(face * 26 + sd * 44, (q.hy ?? 0) + HRY + 6 + u * 70, 6, 9); fill("#39a9ff"); }); }
  if (q.pass !== "body") { if (!aL.back) hL = arm(-1, aL); if (!aR.back) hR = arm(1, aR); }
  ctx.restore();
  if (q.pass === "body") return null;
  const wx = (p) => [(q.x ?? 0) + p[0] * s, (q.y ?? 0) + p[1] * s];
  return { L: wx(hL), R: wx(hR) };
};

// ---------- speech: mouth targets from the word times, blended over time so the mouth moves like a mouth ----------
const VOW = { a: "A", á: "A", e: "E", é: "E", i: "I", í: "I", o: "O", ó: "O", u: "U", ú: "U", ü: "U" };
const TGT = { A: [27, 0.8, 0], E: [30, 0.46, 0], I: [30, 0.26, 0], O: [18, 0.62, 1], U: [13, 0.4, 1], M: [22, 0, 0], F: [21, 0.12, 0], S: [23, 0.2, 0] };
export const visemes = (words) => {
  const out = [];
  for (const w of words) {
    const letters = w.w.toLowerCase().replace(/[^a-záéíóúüñ]/g, ""); if (!letters) continue; const seq = [];
    for (let i = 0; i < letters.length; i++) { const ch = letters[i]; let v = VOW[ch];
      if (ch === "u" && (letters[i - 1] === "q" || (letters[i - 1] === "g" && "eiéí".includes(letters[i + 1] ?? "")))) continue;
      if (!v) { if ("mbpv".includes(ch)) v = "M"; else if (ch === "f") v = "F"; else if (ch === "h") continue; else v = "S"; }
      const wt = v === "S" || v === "M" || v === "F" ? 0.55 : 1.25; if (seq.length && seq[seq.length - 1][0] === v) seq[seq.length - 1][1] += wt * 0.6; else seq.push([v, wt]); }
    const tot = seq.reduce((a, b2) => a + b2[1], 0) || 1; let t = w.t; for (const [v, wt] of seq) { const d = (w.d * wt) / tot; out.push({ t, d, v }); t += d; }
  }
  return out;
};
const rawAt = (vis, t) => { for (const v of vis) { if (t >= v.t && t < v.t + v.d + 0.02) return TGT[v.v]; if (v.t > t) break; } return null; };
// returns {w, open, round, talk}: a short moving average over the targets (rest = null -> closed)
export const mouthAt = (vis, t, rest = { w: 24 }) => {
  let w = 0, o = 0, r = 0, n = 0, talk = 0; const taps = [-0.05, -0.025, 0, 0.025, 0.05];
  for (const d of taps) { const g = rawAt(vis, t + d); if (g) { w += g[0]; o += g[1]; r += g[2]; talk++; } else { w += rest.w ?? 24; } n++; }
  return { w: w / n, open: o / n, round: talk ? r / talk : 0, talk: talk / n };
};
