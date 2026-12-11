// "El espejo": staging of every shot. A bathroom at night, a man, his reflection, a deal: his life for the reflection's.
// Shot grammar after the user's note of 2026-12-11 on the reference: the light picks out a face, then the shot moves up and
// the light picks out a hand; close-ups, inserts, over-the-shoulder, low angle, wide - the framing changes on every beat.
// Frames at 30 fps; every shot is keyed to the line, word and beat frames of timeline.json.
import TL from "./timeline.json";
import ENV from "./env.json";
import * as E from "./eng.js";
import { ctx, W, H, S, P, ell, rr, fill, stroke, line, withT, clipTo, lerp, clamp, ramp, ease, easeOut, easeIn, outBack, alpha, mix, rgrad, vgrad, TAU, hash } from "./eng.js";
import { figure, PACO, K, LW, visemes, mouthAt } from "./man.js";
import * as B from "./set.js";
import { lightPass, emissive, toScr } from "./light.js";

export const TOTAL = TL.total;
const LN = TL.lines, BT = Object.fromEntries(Object.entries(TL.beats).map(([k, v]) => [k, v.f]));
const L0 = (id) => LN[id].f0, L1 = (id) => LN[id].f1;
const wf = (id, start) => Math.round(LN[id].words.find((w) => w.w.toLowerCase().replace(/[¿¡]/g, "").startsWith(start)).t * 30);

const SC = 1.5, HY = B.GY - 322 * SC + 8, PX = -250;      // the man outside the mirror
const RS = 1.18, RHY = 352, MX = B.MX;                    // the one inside the glass
const REFL = { ...PACO, mirror: true };                   // the reflection: the same man, hair parted on the other side
const SWAP = BT.swap[0] + 26;                             // from here Paco is inside and the reflection is out

// ---------- tracks ----------
const EZ = { s: ease, l: (t) => t, o: easeOut, i: easeIn, b: (t) => outBack(t, 1.5) };
const bl = (a, b, u) => (typeof a === "number" && typeof b === "number" ? a + (b - a) * u : Array.isArray(a) && Array.isArray(b) ? a.map((v, j) => bl(v, b[j], u))
  : a && b && typeof a === "object" && typeof b === "object" ? Object.fromEntries(Object.keys({ ...a, ...b }).map((k) => [k, k in a && k in b ? bl(a[k], b[k], u) : k in b ? b[k] : a[k]])) : u < 0.5 ? a : b);

// ---------- speech ----------
const envAt = (t) => { const i = t * 60, a = Math.floor(i); return lerp(ENV[a] ?? 0, ENV[a + 1] ?? 0, i - a); };
const fixWords = (ws) => ws.map((w) => { let t = w.t, n = 0; while (envAt(t) < 0.07 && n < 16) { t += 1 / 60; n++; } const end = w.t + w.d; return { ...w, t, d: Math.max(0.07, end - t) }; });
const VIS = Object.fromEntries(Object.entries(LN).map(([k, v]) => [k, visemes(fixWords(v.words))]));
const lineAt = (f, who) => { for (const k in LN) if (LN[k].who === who && f >= LN[k].f0 - 2 && f <= LN[k].f1 + 3) return k; return null; };
const speak = (id, f, rest) => { const t = f / 30, m = mouthAt(VIS[id], t, rest), e = clamp((envAt(t - 1 / 60) + envAt(t) + envAt(t + 1 / 60)) / 3), g = clamp(e * 3.2);
  const so = (m.talk ? Math.max(0.16, m.open) : 0.32) * (0.4 + 0.45 * e) * (rest.amp ?? 1);
  if (rest.keep) return { w: Math.max(rest.w - 4 * g * m.round, lerp(rest.w, m.w, g * 0.5)), open: Math.max(rest.open * (1 - 0.3 * g * (m.talk && m.open < 0.15 ? 1 : 0)), lerp(rest.open, so * 1.15, g)), round: m.round * g * 0.4, smile: rest.smile, e };
  return { w: lerp(rest.w, m.talk ? m.w : 26, g), open: lerp(rest.open, so, g), round: lerp(rest.round, m.round, g), smile: rest.smile * (1 - 0.35 * g), e }; };
const BLINKS = { P: [10, BT.blink[0] + 5, L0("R2") + 10, L0("R4") + 20, L0("P5") + 12], R: [L0("R2") - 12, L0("R2") + 50, L0("R4") + 4, L0("R5") + 12, BT.end[0] + 40] };
const blinkAuto = (f, who) => { for (const b of BLINKS[who]) { const d = f - b; if (d >= 0 && d < 7) return [0.5, 1, 1, 0.8, 0.5, 0.25, 0.1][d]; } return 0; };

// a pose. who: "P" (Paco, the man) or "R" (the reflection) - the voice; where they stand comes from the swap or o.at.
// Arm targets are in the rig's local units (origin at the head centre, head 244 wide).
const POS = { out: { x: PX, y: HY, s: SC }, in: { x: MX, y: RHY, s: RS } };
const pose = (f, who, o = {}) => {
  const at = POS[o.at ?? ((who === "P") === (f < SWAP) ? "out" : "in")];
  const x = (o.x ?? at.x) + (o.dx ?? 0), y = (o.y ?? at.y) + (o.hop ?? 0), s = o.s ?? at.s;
  const rest = { w: 24, open: 0, smile: 0, round: 0, ...(o.rest ?? {}) }, id = o.mute ? null : lineAt(f, who === "P" ? "PACO" : "REFL"), m = id ? speak(id, f, rest) : { ...rest, e: 0 };
  const b = Math.max(o.noBlink ? 0 : blinkAuto(f, who), o.blink ?? 0), bw = o.browL ?? [0, 0, 0.5];
  return { x, y, s, legs: o.legs ?? true, face: o.face ?? 0, faceY: o.faceY ?? 0, tilt: (o.tilt ?? 0) + m.e * 0.014 * Math.sin(f * 0.9), hx: o.hx ?? 0, hy: (o.hy ?? 0) - m.e * 4.5 + Math.sin(f / 21 + (who === "R" ? 2 : 0)) * 0.8, hs: o.hs,
    eyes: { r: o.eyeR ?? 1, look: o.look ?? [0, 0], blink: b }, brow: { l: bw, r: o.browR ?? bw, a: 1 }, mouth: { w: m.w, open: m.open, smile: m.smile, round: m.round }, mouthDx: o.mouthDx ?? 0, bodyRot: o.rot,
    sweat: o.sweat, tears: o.tears, tt: f / 30, messy: o.messy, back: o.back, breathe: Math.sin(f / 13 + (who === "R" ? 1.3 : 0)), armL: o.L ?? REST(-1), armR: o.R ?? REST(1) };
};
const REST = (side, dy = 0) => ({ to: [side * 92, 265 + dy], bend: 1 });
const FIG = (c, q) => { figure(c, { ...q, pass: "body" }); figure(c, { ...q, pass: "arms" }); };
const hidden = (a) => ({ ...a, hide: true });
const toW = (q, lx, ly) => [q.x + lx * q.s, q.y + ly * q.s];
// a toothbrush held in a hand: the handle end at the hand, pointing along a
const brushAt = (h, a, k = 1.25, foam = 0) => B.toothbrush(h[0] - Math.cos(a) * 130 * k, h[1] - Math.sin(a) * 130 * k, a, k, foam);
const handW = (q, side) => { const a = side < 0 ? q.armL : q.armR; return toW(q, a.to[0], a.to[1]); };
const eyesW = (q) => { const fx = q.face * 26, ey = 2 + q.faceY, g = 41; return [toW(q, fx - g * (1 - q.face * 0.1) + q.eyes.look[0] * 7, ey + q.eyes.look[1] * 6), toW(q, fx + g * (1 + q.face * 0.1) + q.eyes.look[0] * 7, ey + q.eyes.look[1] * 6)]; };
const shades = (q, dy = 0) => { const [l, r] = eyesW(q), s = q.s, cx = (l[0] + r[0]) / 2, cy = (l[1] + r[1]) / 2 + dy * s; withT(cx, cy, q.tilt ?? 0, s, s, () => { [-1, 1].forEach((sd) => { rr(sd * 44 - 36, -22, 72, 46, [10, 10, 22, 22]); fill("#0b0b12"); rr(sd * 44 - 36, -22, 72, 46, [10, 10, 22, 22]); stroke(K, 6); line(sd * 44 - 22, -10, sd * 44 - 4, -10, alpha("#ffffff", 0.75), 5); }); line(-10, -8, 10, -8, K, 8); line(-80, -8, -122, -14, K, 7); line(80, -8, 122, -14, K, 7); }); };
const coconut = (x, y, k, t) => withT(x, y, 0, k, k, () => { line(10, -40, 34, -120, "#ff4f8b", 8); withT(-20, -60, -0.4, 1, 1, () => { P([[-50, 0], [0, -32], [50, 0]]); fill("#ffd23f"); P([[-50, 0], [0, -32], [50, 0]]); stroke(K, 4); line(0, -30, 0, 40, K, 4); });
  ell(0, 0, 52, 46); ctx.fillStyle = rgrad(-16, -14, 4, 60, [[0, "#c98a4a"], [1, "#5a3214"]]); ctx.fill(); ell(0, 0, 52, 46); stroke(K, 6); ell(0, -38, 34, 9); fill("#fff7e6"); ell(0, -38, 34, 9); stroke(K, 4); });
const drop = (x, y, k = 1) => withT(x, y, 0, k, k, () => { S([[0, -15], [9, 2], [0, 11], [-9, 2]], true, 0.7); fill("#8fdcff"); S([[0, -15], [9, 2], [0, 11], [-9, 2]], true, 0.7); stroke("#22405a", 2.5); });
const starEyes = (q, k = 1, t = 0) => eyesW(q).forEach(([x, y], i) => B.sparkle(x - 4 * q.s, y - 5 * q.s, 9 * q.s * k, t + i * 0.3, "#ffffff", "#ffffff"));

// ---------- the scene ----------
// o: {P, R: poses (who is inside the glass follows the swap), beach, dawn, glassGlow, glassCol, lampOn, lights, amb, ring, phoneOn,
//     inMirror(), afterGlass(), front(), glows(), noCounter, blind}
const LAMP = (a = 0.95, r = 1000) => ({ x: MX, y: B.LAMPY + 120, r, col: "#ffcf8a", a });
const scene = (c, f, o = {}) => {
  const t = f / 30, inside = [], outside = [];
  for (const [who, q] of [["P", o.P], ["R", o.R]]) if (q) ((q.x > B.GL.x0 && q.y < B.GL.y1 && !o.allOut) ? inside : outside).push([who === "P" ? PACO : REFL, q]);
  E.camera(c, () => {
    B.room({ t, dawn: o.dawn ?? 0 }); B.lamp({ on: o.lampOn ?? 1 }); B.mirrorFrame();
    clipTo(B.glassPath, () => { B.mirrorWorld({ t, beach: o.beach ?? 0 }); inside.forEach(([cc, q]) => FIG(cc, q)); o.inMirror?.();
      if (o.blind) { const yb = lerp(B.GL.y0, B.GL.y1 + 10, o.blind); ctx.beginPath(); ctx.rect(B.GL.x0, B.GL.y0, B.GL.x1 - B.GL.x0, yb - B.GL.y0); ctx.fillStyle = vgrad(B.GL.y0, yb, [[0, "#ffd23f"], [1, "#ff9f1c"]]); ctx.fill();
        for (let yy = B.GL.y0 + 30; yy < yb; yy += 44) line(B.GL.x0, yy, B.GL.x1, yy, alpha("#c2410c", 0.45), 4); rr(B.GL.x0, yb - 22, B.GL.x1 - B.GL.x0, 22, 8); fill("#ff4f8b"); rr(B.GL.x0, yb - 22, B.GL.x1 - B.GL.x0, 22, 8); stroke(K, 5); line(MX, yb, MX, yb + 46, K, 4); ell(MX, yb + 54, 10, 10); fill("#ffd23f"); ell(MX, yb + 54, 10, 10); stroke(K, 4); } });
    B.glassFX({ glow: o.glassGlow, col: o.glassCol }); o.afterGlass?.();
    if (!o.noCounter) B.counter({ t, ring: o.ring, phoneOn: o.phoneOn, noCup: o.noCup });
    outside.forEach(([cc, q]) => { if (q.legs && !q.back) { ell(q.x, B.GY + 12, 150 * q.s / SC, 22); fill(alpha("#0b3a3a", 0.35)); } FIG(cc, q); });
    o.front?.();
  });
  lightPass(c, o.lights ?? [LAMP()], o.amb ?? "#4a3f8a");
  E.camera(c, () => emissive(() => { B.lampGlow(o.lampOn ?? 1); o.glows?.(); }));
};
const cam = (f, f0, x, y, z, push = 0.03, len = 60) => { const k = 1 - easeOut(ramp(f, f0, f0 + 6)); return { x, y: y + k * 8, z: z * (1 - k * 0.03) * (1 + push * ramp(f, f0, f0 + len)) }; };
const shake = (c, f, f0, amp = 16, len = 10) => { const k = 1 - ramp(f, f0, f0 + len); return f >= f0 && k > 0 ? { ...c, x: c.x + Math.sin(f * 2.9) * amp * k, y: c.y + Math.cos(f * 3.7) * amp * k } : c; };
const flash = (a, col = "#ffffff") => { if (a <= 0) return; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = alpha(col, clamp(a)); ctx.fillRect(0, 0, W, H); ctx.restore(); };
const FACE = (q, r = 420, col = "#ffd9b0", a = 0.8) => ({ x: q.x + q.face * 26 * q.s, y: q.y + 10 * q.s, r, col, a });

// ---------- A: brushing his teeth, worn out. "Uf. Mañana, lunes." Face in a pool of light ----------
const shotA = (f) => {
  const ma = wf("P1", "ma"), out = ease(ramp(f, ma - 7, ma)), brush = f < ma - 7 ? Math.sin(f * 1.7) * 8 : 0;
  const hIn = [150 + brush, 72], hOut = [150, 240];
  const q = pose(f, "P", { face: 0.14, look: bl([0.35, 0.15], [0.5, 0.05], out), blink: 0.42, eyeR: 1.02, browL: [0.15, 0.32, 0.35], tilt: -0.04 + 0.03 * Math.sin(f / 14),
    rest: out < 0.5 ? { w: 19, open: 0.24, round: 0.7 } : { w: 25, smile: -0.35 }, R: { to: bl(hIn, hOut, out), bend: -1, hand: "fist" }, L: REST(-1) });
  const hw = handW(q, 1), foam = 1 - ramp(f, ma - 3, ma + 8);
  scene(cam(f, 0, PX + 20, HY + 40, 2.15, 0.07, BT.blink[0]), f, { P: q, R: pose(f, "R", { face: -0.14, mute: true, blink: 0.42, look: [-0.35, 0.15], browL: [0.15, 0.32, 0.35] }), amb: "#3a3070",
    lights: [{ x: PX + 70, y: HY - 30, r: 540, col: "#ffd9a8", a: 1 }, LAMP(0.6, 800)],
    front: () => { brushAt(hw, lerp(0.04, 1.35, out), 1.25, foam); if (foam > 0) { const [mx, my] = toW(q, q.face * 26, 60); for (let i = 0; i < 7; i++) { ell(mx - 30 + i * 11 + Math.sin(i * 3) * 3, my + Math.cos(i * 2.1) * 8, 9 * foam, 8 * foam); fill("#ffffff"); ell(mx - 30 + i * 11, my, 9 * foam, 8 * foam); stroke(alpha("#9fd8ff", 0.8), 2); } } } });
};

// ---------- B: the blink. He blinks, the reflection does not - and it smiles ----------
const shotB = (f) => {
  const f0 = BT.blink[0], g = ease(ramp(f, f0 + 10, f0 + 17)), n = ease(ramp(f, f0 + 16, f0 + 21));
  const brP = { to: [150, 230], bend: -1, hand: "fist" }, brR = { to: [-150, 230], bend: -1, hand: "fist" };
  const P_ = pose(f, "P", { face: 0.55, look: bl([0.9, 0.05], [1, -0.1], n), blink: 0.42 * (1 - n), eyeR: 1 + 0.3 * n, browL: bl([0.15, 0.32, 0.35], [1.3, 0.35, 0.8], n), rest: { w: lerp(25, 15, n), smile: lerp(-0.35, 0, n), open: n * 0.25, round: n }, R: brP });
  const R_ = pose(f, "R", { face: -0.55, look: bl([-0.9, 0.05], [-1, 0], g), blink: 0.42 * (1 - g), noBlink: true, browL: bl([0.15, 0.32, 0.35], [0.2, -0.25, 0.5], g), browR: bl([0.15, 0.32, 0.35], [1.1, 0.1, 0.8], g),
    rest: { w: lerp(25, 36, g), smile: lerp(-0.35, 0.95, g) }, L: brR, mute: true });
  const c = cam(f, f0, 40, 360, 1.0, 0.04, 23);
  scene(c, f, { P: P_, R: R_, amb: "#4a3f8a", lights: [LAMP(0.9, 900), FACE(P_, 380, "#ffd9b0", 0.55)],
    inMirror: () => brushAt(handW(R_, -1), Math.PI - 1.35, 1.25 * RS / SC), front: () => brushAt(handW(P_, 1), 1.35, 1.25) });
};

// ---------- C: over his shoulder, into the mirror. "¿Te lo cambio?" ----------
const shotC = (f) => {
  const f0 = L0("R1") - 1;
  const R_ = pose(f, "R", { face: 0, look: [0, 0.05], noBlink: true, browL: [0.25, -0.28, 0.5], browR: [1.15, 0.12, 0.8], tilt: 0.06, rest: { w: 34, smile: 0.95, keep: true }, L: REST(-1), R: { to: [150, 80], bend: -1, hand: 2 } });
  const Pb = { ...pose(f, "P", { back: true, mute: true, legs: false }), x: MX - 330, y: RHY + 395, s: 1.55, tilt: 0.08 };
  scene(cam(f, f0, MX - 10, RHY + 70, 1.55, 0.2, L0("P2") - f0), f, { R: R_, P: null, amb: "#352b6e", noCounter: false,
    lights: [{ x: MX, y: RHY - 30, r: 460, col: "#ffd9a8", a: 1 }, LAMP(0.5, 700), { x: MX - 300, y: RHY + 420, r: 300, col: "#8a7acc", a: 0.35 }],
    front: () => FIG(PACO, Pb) });
};

// ---------- D: the scream. Crash zoom, the brush flies, the bulbs flicker ----------
const shotD = (f) => {
  const f0 = L0("P2") - 1, d = f - f0, hop = -Math.sin(clamp(d / 15) * Math.PI) * 70, down = ease(ramp(f, L1("P2") - 1, L1("P2") + 6)), up = outBack(ramp(d, 0, 5), 2) * (1 - down * 0.5);
  const q = pose(f, "P", { face: 0.22, look: [0.75, -0.1], hop, eyeR: 1.38, noBlink: true, messy: ease(ramp(d, 0, 4)), browL: [1.6, 0.45, 0.9], tilt: -0.05, hs: [1 - 0.05 * up, 1 + 0.08 * up],
    rest: down < 1 ? { w: 41, open: 0.95, round: 0.4, smile: -0.1, keep: true } : { w: 16, open: 0.3, round: 1 }, sweat: d / 12,
    L: bl(REST(-1), { to: [-162, -70], bend: -1, hand: "open", fa: -1.95 }, up), R: bl({ to: [150, 230], bend: -1, hand: "fist" }, { to: [162, -70], bend: -1, hand: "open", fa: -1.2 }, up) });
  const on = d < 22 ? [1, 0.25, 1, 1, 0.15, 1, 0.4, 1][Math.floor(d / 3) % 8] : 1;
  let c = cam(f, f0, PX + 40, HY + 60, 1.5, 0.02, 20); c.z *= 1 + 0.09 * easeOut(ramp(d, 0, 4)); c = shake(c, f, f0, 16, 16);
  const bu = ramp(d, 1, 24), bx = PX + 230 + bu * 420, by = HY + 40 - Math.sin(bu * Math.PI) * 520 + bu * 200;
  scene(c, f, { P: q, lampOn: on, amb: "#3a3070", lights: [{ x: PX + 60, y: HY - 20, r: 600, col: "#ffd9a8", a: 0.6 + 0.4 * on }, LAMP(0.6 * on, 800)],
    front: () => { if (bu < 1) B.toothbrush(bx, by, d * 0.7, 1.25, 0); if (d < 14) [[-1, 0], [1, 4]].forEach(([sd, k]) => { const u = ((d + k) % 10) / 10; ctx.globalAlpha = 1 - u; drop(q.x + sd * (200 + u * 50) * q.s / SC, q.y - 170 - 30 * Math.sin(u * 3), 1.6); ctx.globalAlpha = 1; }); } });
};

// ---------- E: "Tu vida por la mía." The reflection leans on the glass ----------
const shotE = (f) => {
  const f0 = L0("R2") - 2, mi = wf("R2", "m"), u = ease(ramp(f, mi - 4, mi + 2));
  const R_ = pose(f, "R", { s: RS * 1.12, x: MX - 40, y: RHY + 14, face: -0.08, look: [-0.15, 0.05], browL: [0.3, -0.25, 0.5], browR: [1.05, 0.15, 0.8], rest: { w: 30, smile: 0.8 },
    R: { to: [148, -40], bend: -1, hand: "open", fa: -1.45, fl: 30 }, L: bl({ to: [-150, 240], bend: 1 }, { to: [-26, 175], bend: 1, hand: "point", fa: -0.9 }, u) });
  const hw = handW(R_, 1);
  scene(cam(f, f0, MX, RHY + 70, 1.78, 0.05, 50), f, { R: R_, P: null, amb: "#352b6e", glassGlow: 0.35 + 0.15 * Math.sin(f / 4), glassCol: "#7df9ff",
    lights: [{ x: MX - 20, y: RHY, r: 520, col: "#bfefff", a: 0.85 }, LAMP(0.55, 700)],
    inMirror: () => B.ripples(hw[0], hw[1] - 10, f / 30, 0.6), glows: () => { B.glow(hw[0], hw[1] - 12, 170, "#7df9ff", 0.75); B.glow(hw[0], hw[1] - 12, 70, "#ffffff", 0.4); } });
};

// ---------- F: "Aquí dentro no hay lunes." The beach behind the glass; its light falls on his face ----------
const shotF = (f) => {
  const f0 = wf("R2", "aqu") - 2, bc = ease(ramp(f, f0 + 1, f0 + 9)), aw = ease(ramp(f, f0 + 6, f0 + 12));
  const R_ = pose(f, "R", { face: -0.45, look: [-0.85, 0], browL: [0.7, -0.1, 0.7], rest: { w: 30, smile: 0.85 }, L: bl(REST(-1), { to: [-165, -30], bend: -1, hand: "open", fa: -2.2 }, bc), R: bl(REST(1), { to: [165, -30], bend: -1, hand: "open", fa: -0.9 }, bc) });
  const P_ = pose(f, "P", { face: 0.55, look: [0.95, -0.05], eyeR: 1 + 0.32 * aw, noBlink: true, browL: [1.3 * aw, 0.15, 0.8], rest: { w: lerp(24, 16, aw), open: 0.45 * aw, round: 1 }, L: REST(-1), R: { to: [150, 230], bend: -1, hand: "fist" } });
  const c = cam(f, f0, 40, 360, 1.12, 0.05, L1("R2") - f0);
  scene(c, f, { P: P_, R: R_, beach: bc, amb: "#3a3070", glassGlow: 0.2 * bc, glassCol: "#ffe08a",
    lights: [LAMP(0.55, 800), { x: MX, y: RHY, r: 560, col: "#ffe9a8", a: 0.9 * bc }, { ...FACE(P_, 440, "#ffd36b", 0.95 * bc) }],
    front: () => brushAt(handW(P_, 1), 1.35, 1.25),
    glows: () => { ctx.globalAlpha = 0.32 * bc; P([[B.GL.x0, B.GL.y0 + 40], [B.GL.x0, B.GL.y1 - 60], [PX - 120, HY + 420], [PX - 160, HY - 260]]); ctx.fillStyle = (() => { const g = ctx.createLinearGradient(B.GL.x0, 0, PX - 160, 0); g.addColorStop(0, "#ffe08a"); g.addColorStop(1, "rgba(255,224,138,0)"); return g; })(); ctx.fill(); ctx.globalAlpha = 1; } });
};

// ---------- G: "¿¡No hay lunes!?" Low-angle close-up, stars in his eyes ----------
const shotG = (f) => {
  const f0 = L0("P3") - 2, u = outBack(ramp(f, f0, f0 + 6), 2);
  const q = pose(f, "P", { face: 0.3, look: [0.6, -0.35], eyeR: 1.4, noBlink: true, browL: [1.5, 0.3, 0.9], tilt: 0.04, rest: { w: 30, open: 0.5, smile: 0.5, keep: true },
    L: bl(REST(-1), { to: [-142, 40], bend: -1, hand: "open", fa: -1.7 }, u), R: bl({ to: [150, 230], bend: -1, hand: "fist" }, { to: [142, 40], bend: -1, hand: "open", fa: -1.4 }, u) });
  const c = { ...cam(f, f0, PX + 40, HY + 10, 1.95, 0.06, 24), r: -0.06 };
  scene(c, f, { P: q, beach: 1, amb: "#352b6e", lights: [{ x: PX + 170, y: HY - 50, r: 560, col: "#ffd36b", a: 1 }, LAMP(0.4, 600)],
    glows: () => starEyes(q, 1 + 0.2 * Math.sin(f * 0.9), f / 20) });
};

// ---------- H: from his face, the shot goes up to the hand that comes out of the glass. "Ni jefe." ----------
const shotH = (f) => {
  const f0 = L1("P3"), mv = ease(ramp(f, f0 + 1, f0 + 15)), out = ease(ramp(f, f0, f0 + 12));
  const hand = { to: bl([-110, 120], [-198, -14], out), bend: 1, hand: "open", fa: lerp(-2.6, -2.0, out), fl: 26 };
  const R_ = pose(f, "R", { face: -0.5, look: [-0.9, 0.1], browL: [0.4, -0.2, 0.6], browR: [0.9, 0.1, 0.8], rest: { w: 28, smile: 0.8 }, L: hand });
  const P_ = pose(f, "P", { face: 0.5, look: bl([0.8, -0.2], [0.7, -0.75], out), eyeR: 1.3, noBlink: true, browL: [1.3, 0.2, 0.8], rest: { w: 16, open: 0.4, round: 1 }, L: REST(-1), R: { to: [150, 230], bend: -1, hand: "fist" } });
  const hw = handW(R_, -1), c = { x: lerp(PX + 40, hw[0] + 60, mv), y: lerp(HY + 30, hw[1] + 70, mv), z: lerp(1.75, 1.95, mv) };
  scene(c, f, { P: P_, R: { ...R_, armL: hidden(R_.armL) }, beach: 1, amb: "#2e2662", glassGlow: 0.25, glassCol: "#ffe08a",
    lights: [{ ...FACE(P_, 420, "#ffd9a8", 1 - mv * 0.7) }, { x: hw[0], y: hw[1], r: 480, col: "#bff6ff", a: 0.35 + 0.65 * mv }, LAMP(0.4, 600)],
    afterGlass: () => { figure(REFL, { ...R_, pass: "arms", armR: hidden(R_.armR) }); B.ripples(B.GL.x0 + 40, hw[1] + 40, f / 30, 0.8, "#dffbff"); },
    front: () => brushAt(handW(P_, 1), 1.35, 1.25),
    glows: () => { B.glow(hw[0], hw[1], 190 + 20 * Math.sin(f * 0.7), "#7df9ff", 0.9); B.glow(hw[0], hw[1], 90, "#ffffff", 0.6); for (let i = 0; i < 5; i++) { const a = i * 1.3 + f * 0.05, r = 110 + 30 * Math.sin(f * 0.3 + i); B.sparkle(hw[0] + Math.cos(a) * r, hw[1] + Math.sin(a) * r, 12, f / 18 + i * 0.2, "#ffffff", "#7df9ff"); } } });
};

// ---------- I: "¡Trato!" The handshake at the glass ----------
const shotI = (f) => {
  const f0 = L0("P4") - 1, CL = f0 + 6, u = ease(ramp(f, f0, CL)), cl = f >= CL, d = f - CL;
  const ptP = [-20, 290], R0 = pose(f, "R", { face: -0.5, look: [-0.9, 0.1], rest: { w: 28, smile: 0.9 } }), P0 = pose(f, "P", { face: 0.5, look: [0.8, -0.6], eyeR: 1.3, rest: { w: 30, smile: 0.8, open: 0.2 } });
  const lp = (q, w) => [(w[0] - q.x) / q.s, (w[1] - q.y) / q.s];
  const rH = cl ? { to: lp(R0, ptP), bend: 1, hand: "fist" } : { to: [-198, -14], bend: 1, hand: "open", fa: -2.0, fl: 26 };
  const pH = cl ? { to: lp(P0, ptP), bend: 1, hand: "fist" } : { to: lp(P0, [lerp(-150, -34, u), lerp(470, 296, u)]), bend: 1, hand: "open", fa: -0.4, fl: 24 };
  const R_ = { ...R0, armL: rH }, P_ = { ...P0, armR: pH };
  let c = cam(f, f0, -20, 300, 2.5, 0.04, 14); c = shake(c, f, CL, 14, 10);
  scene(c, f, { P: P_, R: { ...R_, armL: hidden(rH) }, beach: 1, amb: "#2e2662", glassGlow: 0.3, glassCol: "#ffe08a",
    lights: [{ x: ptP[0], y: ptP[1], r: 520, col: "#bff6ff", a: 1 }, LAMP(0.4, 600)],
    afterGlass: () => figure(REFL, { ...R_, pass: "arms", armR: hidden(R_.armR) }),
    glows: () => { B.glow(ptP[0], ptP[1], 210, "#7df9ff", 0.9); if (cl) { for (let i = 0; i < 3; i++) { const v = ramp(d, i * 2, i * 2 + 10); ell(ptP[0], ptP[1], 40 + v * 320, 40 + v * 320); stroke(alpha("#ffffff", 1 - v), 10); } for (let i = 0; i < 8; i++) { const a = i * TAU / 8, r = 60 + ramp(d, 0, 10) * 220; B.sparkle(ptP[0] + Math.cos(a) * r, ptP[1] + Math.sin(a) * r, 20 * (1 - ramp(d, 0, 12)) + 4, i * 0.3, "#fff6a8", "#ffd23f"); } } } });
  if (cl) flash(0.8 * (1 - ramp(d, 0, 4)));
};

// ---------- J: the swap. A flash, the room spins, one goes in and the other comes out ----------
const shotJ = (f) => {
  const f0 = BT.swap[0], d = f - f0, u = ease(ramp(d, 5, 24)), spin = Math.sin(clamp(d / 28) * Math.PI);
  const inq = POS.in, outq = POS.out;
  const P_ = pose(f, "P", { x: lerp(outq.x, inq.x, u), y: lerp(outq.y, inq.y, u) - spin * 60, s: lerp(outq.s, inq.s, u), at: "out", rot: spin * 0.9 * Math.sin(d * 0.5), face: lerp(0.5, -0.4, u), eyeR: 1.4, noBlink: true, messy: 1 - u, mute: true,
    browL: [1.6, 0.4, 0.9], rest: { w: 18, open: 0.55, round: 1 }, legs: u < 0.5, L: { to: [-160, -60], bend: -1, hand: "open", fa: -2 }, R: { to: [160, -60], bend: -1, hand: "open", fa: -1.1 } });
  const R_ = pose(f, "R", { x: lerp(inq.x, outq.x, u), y: lerp(inq.y, outq.y, u) - spin * 60, s: lerp(inq.s, outq.s, u), at: "in", rot: -spin * 0.9 * Math.sin(d * 0.5 + 1), face: lerp(-0.5, 0.4, u), eyeR: 1.4, noBlink: true, mute: true,
    browL: [1.5, 0.3, 0.9], rest: { w: 24, open: 0.5, round: 0.6, smile: 0.4 }, legs: u > 0.5, L: { to: [-160, -60], bend: -1, hand: "open", fa: -2 }, R: { to: [160, -60], bend: -1, hand: "open", fa: -1.1 } });
  let c = { ...cam(f, f0, 40, 370, 1.04, 0.0, 10), r: spin * 0.32 * Math.sin(d * 0.21) }; c = shake(c, f, f0 + 2, 18, 24);
  const transit = d >= 5 && d < 24;
  scene(c, f, { P: P_, R: R_, allOut: transit, beach: 1, amb: "#3a3070", glassGlow: 0.8 * spin, glassCol: "#ff9ff0",
    lights: [{ x: MX - 120, y: 420, r: 900, col: "#ffd0f5", a: 0.4 + 0.6 * spin }, LAMP(0.6, 900)],
    glows: () => { const cx = MX - 120, cy = 400; for (let i = 0; i < 9; i++) { const a0 = i * TAU / 9 + d * 0.32; ctx.beginPath(); for (let k = 0; k <= 30; k++) { const v = k / 30, r = 40 + v * 620 * spin, a = a0 + v * 2.6; const px = cx + Math.cos(a) * r, py = cy + Math.sin(a) * r * 0.9; k ? ctx.lineTo(px, py) : ctx.moveTo(px, py); } stroke(alpha(["#7df9ff", "#ffd23f", "#ff6fae"][i % 3], 0.55 * spin), 16); } } });
  flash(1 - ramp(d, 0, 6)); if (d >= 23 && d < 27) flash([0.6, 0.35, 0.15, 0.05][d - 23], "#ffe9ff");
};

// ---------- K: "¡Libre! ¡Por fin libre!" Wide: the room, and Paco waving from the beach in the glass ----------
const shotK = (f) => {
  const f0 = L0("R4") - 1, d = f - f0, pf = wf("R4", "por"), sp = ramp(f, pf - 2, pf + 16), hop = -Math.abs(Math.sin(d * 0.36)) * 70;
  const R_ = pose(f, "R", { face: Math.sin(sp * TAU * 1.5) * 0.6, hop, look: [0, -0.4], blink: 1, noBlink: true, browL: [1.1, -0.1, 0.9], rest: { w: 34, smile: 1, open: 0.2, keep: true },
    L: { to: [-165, -95 + Math.sin(d * 0.7) * 12], bend: -1, hand: "open", fa: -2.1 }, R: { to: [165, -95 + Math.cos(d * 0.7) * 12], bend: -1, hand: "open", fa: -1.0 } });
  const P_ = pose(f, "P", { face: -0.1, look: [-0.5, 0], rest: { w: 30, smile: 0.9 }, browL: [0.6, 0, 0.7], R: { to: [160, -70 + Math.sin(d * 0.9) * 20], bend: -1, hand: "open", fa: -1.3 + Math.sin(d * 0.9) * 0.4 } });
  scene(cam(f, f0, 30, 330, 0.84, 0.03, 42), f, { P: P_, R: R_, beach: 1, amb: "#4f44a0", lights: [LAMP(0.8, 1100), { x: MX, y: RHY, r: 620, col: "#ffe08a", a: 0.7 }, FACE(R_, 420, "#ffd9b0", 0.5)],
    glows: () => { for (let i = 0; i < 6; i++) { const a = i * 1.1 + d * 0.08, r = 260 + 30 * Math.sin(d * 0.2 + i); B.sparkle(R_.x + Math.cos(a) * r, R_.y - 40 + Math.sin(a) * r * 0.8, 16, d / 14 + i * 0.25, "#fff6a8", "#ffd23f"); } } });
};

// ---------- L: the night goes by in the window ----------
const shotL = (f) => {
  const f0 = BT.dawn[0], u = ease(ramp(f, f0 + 2, BT.alarm[0] - 4));
  const c = cam(f, f0, -330, -250, 1.45, 0.08, BT.alarm[0] - f0);
  scene(c, f, { P: null, R: null, dawn: u, lampOn: 0, amb: mix("#231d58", "#9a86d0", u), lights: [{ x: -330, y: -300, r: 700, col: "#ffcf9a", a: 0.15 + 0.8 * u }, { x: -330, y: 200, r: 900, col: "#ffb36b", a: 0.5 * u }] });
};

// ---------- M: the alarm. Insert of the phone on the counter ----------
const shotM = (f) => {
  const f0 = BT.alarm[0], d = f - f0, on = ease(ramp(d, 0, 3));
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.fillStyle = vgrad(0, H, [[0, "#f3effa"], [1, "#c9c0e0"]]); ctx.fillRect(0, 0, W, H);
  for (let i = 0; i < 9; i++) { ctx.beginPath(); ctx.moveTo(-50, 120 + i * 230); ctx.bezierCurveTo(300, 40 + i * 230, 700, 260 + i * 230, 1150, 140 + i * 230); stroke(alpha("#9a8fc0", 0.35), 3 + (i % 3)); }
  const sh = d < 24 ? Math.sin(f * 3.1) * 6 : 0;
  B.phone(W / 2 + sh, H / 2 - 40, 1.38, { t: f / 30, ring: on, on });
  ctx.restore();
  // a little darkness at the edges (the room is still asleep)
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalCompositeOperation = "multiply"; ctx.fillStyle = rgrad(W / 2, H / 2, 300, 1200, [[0, "#ffffff"], [1, "#4a4290"]]); ctx.fillRect(0, 0, W, H); ctx.restore();
};

// ---------- N: "¿Qué es ese ruido?" The reflection, now outside, lit from below by the phone ----------
const PHONE_HAND = { to: [150, 150], bend: -1, hand: "fist" };
const phoneInHand = (q, f, ring = 1) => { const h = handW(q, 1); B.phone(h[0] - 20, h[1] - 64, 0.21, { t: f / 30, ring, on: 1 }); return h; };
const shotN = (f) => {
  const f0 = L0("R5") - 1;
  const q = pose(f, "R", { face: 0.18, look: [0.45, 0.55], blink: 0.45, messy: 1, browL: [0.35, 0.3, 0.4], browR: [1.15, 0.1, 0.8], tilt: 0.05, rest: { w: 22, smile: -0.2 }, R: PHONE_HAND });
  const h = handW(q, 1);
  scene(cam(f, f0, PX + 30, HY + 60, 1.95, 0.05, 30), f, { R: q, P: null, beach: 1, dawn: 1, lampOn: 0, amb: "#4a4a9a", phoneOn: 1,
    lights: [{ x: h[0] - 40, y: h[1] - 40, r: 560, col: "#cfeeff", a: 1 }, { x: -330, y: -300, r: 800, col: "#ffcf9a", a: 0.4 }],
    front: () => phoneInHand(q, f), glows: () => B.glow(h[0] - 20, h[1] - 64, 150, "#bfe8ff", 0.6) });
};

// ---------- O: "El lunes." Paco on the beach behind the glass ----------
const shotO = (f) => {
  const f0 = L0("P5") - 2, sip = ease(ramp(f, L1("P5") + 2, L1("P5") + 6));
  const q = pose(f, "P", { face: 0.05, look: [0, 0], rest: { w: 26, smile: 0.4 }, tilt: -0.04, browL: [0.3, -0.1, 0.5], L: { to: bl([-140, 120], [-70, 96], sip), bend: -1, hand: "fist" }, R: { to: [150, 190], bend: 1, hand: "fist" } });
  const cc = handW(q, -1);
  scene(cam(f, f0, MX, RHY + 70, 1.78, 0.05, 30), f, { P: q, R: null, beach: 1, dawn: 1, lampOn: 0, amb: "#d6ccff", lights: [{ x: MX + 120, y: RHY - 160, r: 700, col: "#fff2b0", a: 1 }],
    inMirror: () => { shades(q); coconut(cc[0], cc[1] - 40 * q.s, 0.95 * q.s, f / 30); } });
};

// ---------- P: from inside the glass: the reflection pressed against it. "Oye... ¿cambiamos otra vez?" ----------
const shotP = (f) => {
  const f0 = L0("R6") - 2, ot = wf("R6", "otra"), cry = ease(ramp(f, ot - 2, ot + 8));
  const q = pose(f, "R", { x: MX, y: RHY - 30, s: 1.6, face: 0, look: [0, 0.05], eyeR: 1.15 + 0.1 * cry, messy: 1, noBlink: true, browL: [1.2, 0.45, 0.9], hs: [1.05, 0.97], legs: false, rest: { w: 24, smile: -0.4, open: 0.1 },
    sweat: (f - f0) / 14, tears: cry * 0.7, L: { to: [-140, -26], bend: -1, hand: "open", fa: -1.9, fl: 24 }, R: { to: [140, -26], bend: -1, hand: "open", fa: -1.25, fl: 24 } });
  const c = cam(f, f0, MX, RHY + 30, 1.7, 0.06, 50), t = f / 30;
  E.camera(c, () => {
    B.mirrorWorld({ t, beach: 0 });                                   // the room, seen from behind the glass
    FIG(REFL, q);
    [handW(q, -1), handW(q, 1)].forEach(([x, y]) => { ell(x, y - 18, 42, 50); fill(alpha("#ffffff", 0.16)); });
    ctx.fillStyle = vgrad(-400, 1200, [[0, alpha("#bff3ff", 0.1)], [1, alpha("#7fb6ff", 0.14)]]); ctx.fillRect(-400, -500, 1400, 1800);
    [[-80, 90, 0.2], [120, 40, 0.14], [470, 60, 0.16]].forEach(([sx, w, a]) => { P([[sx, 1100], [sx + w, 1100], [sx + w + 520, -400], [sx + 520, -400]]); fill(alpha("#ffffff", a)); });
  });
  lightPass(c, [{ x: q.x, y: q.y, r: 560, col: "#ffd98a", a: 0.95 }], "#4a4a9a");
};

// ---------- Q: "No." He lowers his sunglasses, then pulls the blind down ----------
const shotQ = (f) => {
  const f0 = L0("P6") - 2, low = ease(ramp(f, f0, f0 + 5)) * (1 - ease(ramp(f, L1("P6") + 4, L1("P6") + 8))), pull = ease(ramp(f, L1("P6") + 8, L1("P6") + 13)), bd = easeIn(ramp(f, L1("P6") + 12, L1("P6") + 20));
  const q = pose(f, "P", { face: 0.05, look: [0, -0.1], blink: 0.2, rest: { w: 26, smile: 0.25 }, browL: [0.2, -0.2, 0.5], browR: [0.9, 0.1, 0.7], L: { to: [-150, 150], bend: -1, hand: "fist" },
    R: pull > 0 ? { to: bl([150, 60], [60, -210], pull), bend: -1, hand: "fist" } : bl({ to: [150, 190], bend: 1, hand: "fist" }, { to: [62, -2], bend: -1, hand: "point", fa: -2.4 }, Math.min(1, low * 2)) });
  const cc = handW(q, -1);
  scene(cam(f, f0, MX, RHY + 70, 1.78, 0.04, 30), f, { P: q, R: null, beach: 1, dawn: 1, lampOn: 0, amb: "#d6ccff", blind: bd, lights: [{ x: MX + 120, y: RHY - 160, r: 700, col: "#fff2b0", a: 1 - 0.5 * bd }],
    inMirror: () => { shades(q, 16 * low); coconut(cc[0], cc[1] - 40 * q.s, 0.95 * q.s, f / 30); } });
};

// ---------- R: the alarm again. He cries blue ----------
const shotR = (f) => {
  const f0 = BT.end[0] + 22, d = f - f0, cry = ease(ramp(d, 4, 14));
  const q = pose(f, "R", { face: 0.15, look: [0.3, 0.5], blink: 0.3 * (1 - cry), messy: 1, browL: [0.9 * cry + 0.3, 0.55 * cry + 0.2, 0.6], tilt: 0.04 - 0.05 * cry, rest: { w: lerp(22, 30, cry), smile: -0.2 - 0.7 * cry, open: 0.05 + 0.15 * cry * (0.5 + 0.5 * Math.sin(f * 1.3)) }, tears: cry, R: PHONE_HAND, mute: true });
  const h = handW(q, 1);
  scene(cam(f, f0, PX + 30, HY + 50, 1.9, 0.08, TOTAL - f0), f, { R: q, P: null, beach: 0, blind: 1, dawn: 1, lampOn: 0, amb: "#4a4a9a",
    lights: [{ x: h[0] - 40, y: h[1] - 40, r: 560, col: "#cfeeff", a: 1 }, { x: -330, y: -300, r: 800, col: "#ffcf9a", a: 0.4 }],
    front: () => phoneInHand(q, f, d < 30 ? 1 : 0.5), glows: () => B.glow(h[0] - 20, h[1] - 64, 150, "#bfe8ff", 0.6) });
};

const CUTS = [["A", 0, shotA], ["B", BT.blink[0], shotB], ["C", L0("R1") - 1, shotC], ["D", L0("P2") - 1, shotD], ["E", L0("R2") - 2, shotE], ["F", wf("R2", "aqu") - 2, shotF], ["G", L0("P3") - 2, shotG], ["H", L1("P3"), shotH],
  ["I", L0("P4") - 1, shotI], ["J", BT.swap[0], shotJ], ["K", L0("R4") - 1, shotK], ["L", BT.dawn[0], shotL], ["M", BT.alarm[0], shotM], ["N", L0("R5") - 1, shotN], ["O", L0("P5") - 2, shotO], ["P", L0("R6") - 2, shotP],
  ["Q", L0("P6") - 2, shotQ], ["R", BT.end[0] + 22, shotR]];
export const SHOTS = CUTS.map(([n, f]) => [n, f]);
export const drawFrame = (f) => {
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.globalCompositeOperation = "source-over"; ctx.fillStyle = "#151a5e"; ctx.fillRect(0, 0, W, H);
  let s = CUTS[0]; for (const c of CUTS) if (f >= c[1]) s = c; s[2](f);
};
