// "El mando": staging of every shot. A living room at night, a man on his sofa, a cat, and a golden remote he finds in the
// cushions: it pauses, rewinds and fast-forwards real life - until he runs time on to Friday, grows old, and the battery dies.
// Shot grammar after the user's note of 2026-12-11: the light picks out one subject per shot (a face, then the hand with the
// remote as the shot moves up); close-ups, inserts, low angles and wides change on every beat.
// Frames at 30 fps; every shot is keyed to the line, word and beat frames of timeline.json.
import TL from "./timeline.json";
import ENV from "./env.json";
import * as E from "./eng.js";
import { ctx, W, H, S, P, ell, rr, fill, stroke, line, withT, clipTo, lerp, clamp, ramp, ease, easeOut, easeIn, outBack, alpha, mix, rgrad, vgrad, TAU, hash } from "./eng.js";
import { figure, PACO, K, LW, visemes, mouthAt } from "./man.js";
import * as B from "./salon.js";
import { lightPass, emissive, grade, toScr } from "./light.js";

export const TOTAL = TL.total;
const LN = TL.lines, BT = Object.fromEntries(Object.entries(TL.beats).map(([k, v]) => [k, v.f]));
const L0 = (id) => LN[id].f0, L1 = (id) => LN[id].f1;
const wf = (id, start) => { const w = LN[id].words.find((x) => x.w.toLowerCase().replace(/[¿¡.,!?]/g, "").startsWith(start)); return Math.round((w ? w.t : LN[id].t) * 30); };

const SC = 1.5, HY = 297, PX = -170;                        // Paco on the sofa
const CATAIR = [-110, 34], CATS = 0.8;                       // where the cat hangs in the air: right above his head
const SIT = [B.ARM_R[0] - 6, B.ARM_R[1] - 118 * CATS + 8];  // the cat on the right armrest
const HEADTOP = [PX, HY - 112 * SC];

// ---------- tracks ----------
const bl = (a, b, u) => (typeof a === "number" && typeof b === "number" ? a + (b - a) * u : Array.isArray(a) && Array.isArray(b) ? a.map((v, j) => bl(v, b[j], u))
  : a && b && typeof a === "object" && typeof b === "object" ? Object.fromEntries(Object.keys({ ...a, ...b }).map((k) => [k, k in a && k in b ? bl(a[k], b[k], u) : k in b ? b[k] : a[k]])) : u < 0.5 ? a : b);

// ---------- speech ----------
const envAt = (t) => { const i = t * 60, a = Math.floor(i); return lerp(ENV[a] ?? 0, ENV[a + 1] ?? 0, i - a); };
const fixWords = (ws) => ws.map((w) => { let t = w.t, n = 0; while (envAt(t) < 0.07 && n < 16) { t += 1 / 60; n++; } const end = w.t + w.d; return { ...w, t, d: Math.max(0.07, end - t) }; });
const VIS = Object.fromEntries(Object.entries(LN).map(([k, v]) => [k, visemes(fixWords(v.words))]));
const lineAt = (f) => { for (const k in LN) if (f >= LN[k].f0 - 2 && f <= LN[k].f1 + 3) return k; return null; };
const speak = (id, f, rest) => { const t = f / 30, m = mouthAt(VIS[id], t, rest), e = clamp((envAt(t - 1 / 60) + envAt(t) + envAt(t + 1 / 60)) / 3), g = clamp(e * 3.2);
  const so = (m.talk ? Math.max(0.16, m.open) : 0.32) * (0.4 + 0.45 * e) * (rest.amp ?? 1);
  if (rest.keep) return { w: Math.max(rest.w - 4 * g * m.round, lerp(rest.w, m.w, g * 0.5)), open: Math.max(rest.open * (1 - 0.3 * g * (m.talk && m.open < 0.15 ? 1 : 0)), lerp(rest.open, so * 1.15, g)), round: m.round * g * 0.4, smile: rest.smile, e };
  return { w: lerp(rest.w, m.talk ? m.w : 26, g), open: lerp(rest.open, so, g), round: lerp(rest.round, m.round, g), smile: rest.smile * (1 - 0.35 * g), e }; };
const BLINKS = [14, L0("P1") + 24, L0("P3") + 30, L0("P4") + 16, L0("P5") + 6, L0("P6") + 20, L0("P9") + 26];
const blinkAuto = (f) => { for (const b of BLINKS) { const d = f - b; if (d >= 0 && d < 7) return [0.5, 1, 1, 0.8, 0.5, 0.25, 0.1][d]; } return 0; };

// time runs on (FF): 0 young .. 1 old
const AGE = (f) => ease(ramp(f, BT.ff[0] + 8, BT.ff[1] - 6));
const LOOK = (f) => { const a = AGE(f); return { ...PACO, hair: mix(PACO.hair, "#e9e9f2", a), tone: mix(PACO.tone, "#e6d3c6", a) }; };

const MUGH = { to: [-132, 172], bend: 1, hand: "fist" }, REMH = { to: [150, 112], bend: -1, hand: "fist" };
const pose = (f, o = {}) => {
  const x = (o.x ?? PX) + (o.dx ?? 0), y = (o.y ?? HY) + (o.hop ?? 0), s = o.s ?? SC, a = AGE(f);
  const rest = { w: 24, open: 0, smile: 0, round: 0, ...(o.rest ?? {}) }, id = o.mute ? null : lineAt(f), m = id ? speak(id, f, rest) : { ...rest, e: 0 };
  const b = Math.max(o.noBlink ? 0 : blinkAuto(f), o.blink ?? 0), bw = o.browL ?? [0, 0, 0.5];
  return { x, y, s, legs: false, face: o.face ?? 0, faceY: o.faceY ?? 0, tilt: (o.tilt ?? 0) + m.e * 0.014 * Math.sin(f * 0.9), hx: o.hx ?? 0, hy: (o.hy ?? 0) - m.e * 4.5 + Math.sin(f / 21) * 0.8, hs: o.hs,
    eyes: { r: o.eyeR ?? 1, look: o.look ?? [0, 0], blink: b }, brow: { l: bw, r: o.browR ?? bw, a: 1 }, mouth: { w: m.w, open: m.open, smile: m.smile, round: m.round }, mouthDx: o.mouthDx ?? 0,
    sweat: o.sweat, tears: o.tears, tt: f / 30, messy: o.messy, old: a, beard: a, breathe: Math.sin(f / 13), armL: o.L ?? MUGH, armR: o.R ?? REMH };
};
const toW = (q, lx, ly) => [q.x + lx * q.s, q.y + ly * q.s];
const handW = (q, side) => { const a = side < 0 ? q.armL : q.armR; return toW(q, a.to[0], a.to[1]); };
const eyesW = (q) => { const fx = q.face * 26, ey = 2 + q.faceY, g = 41; return [toW(q, fx - g * (1 - q.face * 0.1) + q.eyes.look[0] * 7, ey + q.eyes.look[1] * 6), toW(q, fx + g * (1 + q.face * 0.1) + q.eyes.look[0] * 7, ey + q.eyes.look[1] * 6)]; };
const starEyes = (q, k = 1, t = 0) => eyesW(q).forEach(([x, y], i) => B.sparkle(x - 4 * q.s, y - 5 * q.s, 9 * q.s * k, t + i * 0.3, "#ffffff", "#ffffff"));
// seated legs: from the front of the seat to the floor
const seatLegs = (q) => [-1, 1].forEach((sd) => { const x = q.x + sd * 34 * q.s / SC, fx = x + sd * 26, fy = B.GY - 14; line(x, B.SEAT + 96, x + sd * 4, fy - 10, K, LW * q.s / SC);
  // fluffy slippers: mint with a yellow pom-pom
  S([[fx - 46, fy + 12], [fx - 42, fy - 14], [fx - 10, fy - 26], [fx + 30, fy - 22], [fx + 50, fy - 2], [fx + 44, fy + 14]], true, 0.5); ctx.fillStyle = vgrad(fy - 26, fy + 14, [[0, "#7dffc8"], [1, "#16b47a"]]); ctx.fill();
  S([[fx - 46, fy + 12], [fx - 42, fy - 14], [fx - 10, fy - 26], [fx + 30, fy - 22], [fx + 50, fy - 2], [fx + 44, fy + 14]], true, 0.5); stroke(K, LW * 0.7);
  ctx.beginPath(); ctx.moveTo(fx - 30, fy - 18); ctx.quadraticCurveTo(fx - 2, fy - 2, fx + 34, fy - 16); stroke(alpha("#ffffff", 0.8), 5);
  ell(fx + sd * 8, fy - 24, 15, 13); fill("#ffd23f"); ell(fx + sd * 8, fy - 24, 15, 13); stroke(K, LW * 0.5); ell(fx + sd * 4, fy - 29, 5, 4); fill(alpha("#ffffff", 0.8)); });

// ---------- props held ----------
const REMK = 0.44;
const remoteIn = (q, f, o = {}) => { const h = handW(q, 1); B.remote(h[0] + 4, h[1] - 40, o.a ?? -0.28, REMK, { t: f / 30, ...o }); };
// coffee: the level in the mug and how far the spill has run (the rewind pulls it back)
const SPILL = (f) => { const out = ease(ramp(f, BT.spill[0] - 2, BT.spill[1] + 2)), back = easeIn(ramp(f, BT.rew[0] + 6, BT.rew[1] - 2)); return out * (1 - back); };
const mugIn = (q, f, o = {}) => { const h = handW(q, -1), sp = SPILL(f), frozen = f >= BT.pause[0] + 8 && f < BT.drop[0];
  const tilt = (o.tilt ?? 0) - 0.95 * Math.sin(clamp(sp * 1.4) * Math.PI / 2) * (sp > 0.02 ? 1 : 0);
  B.mug(h[0] + 2, h[1] - 22, 0.62, { tilt, fill: 1 - sp * 0.8, steam: frozen ? 0.8 : 1, frozen, t: frozen ? (BT.pause[0] + 8) / 30 : f / 30 });
  const lip = [h[0] - 26, h[1] - 52]; B.coffee(lip, [PX - 40, B.SEAT + 10], sp, f / 30); return h; };

// ---------- the cat: sits, leaps at pause, hangs in the air until the battery dies, then lands on his head ----------
const catAt = (f) => {
  const p0 = BT.pause[0], dr = BT.drop[0];
  if (f < p0 + 2) { const crouch = ease(ramp(f, p0 - 14, p0 + 2)); return { x: SIT[0], y: SIT[1] + crouch * 16, s: CATS, pose: "sit", flip: true, face: -0.4, look: [-0.8, 0.2 + crouch * 0.3], tail: f / 5, fur: 0, blink: f % 70 < 4 ? 1 : 0 }; }
  if (f < p0 + 8) { const u = ease(ramp(f, p0 + 2, p0 + 8)); return { x: lerp(SIT[0], CATAIR[0], u), y: lerp(SIT[1], CATAIR[1], u) - Math.sin(u * Math.PI) * 60, s: CATS, pose: "leap", flip: true, rot: lerp(0, 0.18, u), face: -0.3, look: [-1, 0.4], tail: 0, mouth: u * 0.8 }; }
  if (f < dr + 2) return { x: CATAIR[0], y: CATAIR[1], s: CATS, pose: "leap", flip: true, rot: 0.18, face: -0.3, look: [-1, 0.4], tail: 0, mouth: 0.8, frozen: true };
  const u = ease(ramp(f, dr + 2, dr + 9)), land = f >= dr + 9, sq = land ? Math.exp(-(f - dr - 9) / 4) * Math.sin((f - dr - 9) * 1.3) : 0;
  const head = [HEADTOP[0] + 10, HEADTOP[1] - 118 * CATS + 26];
  if (!land) return { x: lerp(CATAIR[0], head[0], u), y: lerp(CATAIR[1], head[1], u) - Math.sin(u * Math.PI) * 40, s: CATS, pose: "fall", flip: true, rot: lerp(0.18, -0.1, u), face: -0.2, look: [0, 1], fur: 1, mouth: 1, tail: f / 2 };
  return { x: head[0], y: head[1] + sq * 8, s: CATS, pose: "sit", flip: f % 90 < 45, face: 0, look: [0, 0.6], fur: clamp(1 - (f - dr - 9) / 14), mouth: f - dr - 9 < 10 ? 0.9 : 0, tail: f / 6, blink: (f - dr) % 50 < 3 ? 1 : 0 };
};

// ---------- what a shot may show: nothing small that the frame would cut ----------
let PROBE = null, CUR = null; const QA = (window.QA = []);
const scrBox = (c, b) => { const p = [[b[0], b[1]], [b[2], b[1]], [b[0], b[3]], [b[2], b[3]]].map(([x, y]) => toScr(c, x, y)); return [Math.min(...p.map((v) => v[0])), Math.min(...p.map((v) => v[1])), Math.max(...p.map((v) => v[0])), Math.max(...p.map((v) => v[1]))]; };
const inside = (c, b, m = 30) => { const s = scrBox(c, b); return s[0] >= m && s[1] >= m && s[2] <= W - m && s[3] <= H - m; };
const outside = (c, b) => { const s = scrBox(c, b); return s[2] <= 0 || s[0] >= W || s[3] <= 0 || s[1] >= H; };
const whole = (cams, b) => cams.every((c) => inside(c, b) || outside(c, b));
const catBox = (cq) => { const s = cq.s ?? 1, wide = cq.pose !== "sit"; return wide ? [cq.x - 130 * s, cq.y - 155 * s, cq.x + 250 * s, cq.y + 90 * s] : [cq.x - 160 * s, cq.y - 150 * s, cq.x + 100 * s, cq.y + 90 * s]; };
const showFn = (name) => !CUR || CUR.show[name] !== false;
const useCam = (c) => { if (PROBE) PROBE.push(c); return c; };
// the QA list: heads must sit in the safe zone, held props and the cat must be whole or gone
const qaBox = (f, c, name, b, safe) => { const s = scrBox(c, b); if (safe) { if (s[0] < 0.08 * W || s[2] > 0.92 * W || s[1] < 0.07 * H || s[3] > 0.88 * H) QA.push([f, CUR?.name, name, "safe", s.map(Math.round)]); }
  else if (!(s[0] >= 12 && s[1] >= 12 && s[2] <= W - 12 && s[3] <= H - 12) && !(s[2] <= 0 || s[0] >= W || s[3] <= 0 || s[1] >= H)) QA.push([f, CUR?.name, name, "cut", s.map(Math.round)]); };

// ---------- the scene ----------
// o: {P (pose), cat (false = none), day, grow, web, lights, amb, tint, front(), glows(), mug, remote (opts), noTable, lampOn}
const TV = (q, a = 0.75, f = 0) => ({ x: q.x + 40, y: q.y + 40, r: 640, col: "#8fc8ff", a: a * (0.85 + 0.15 * Math.sin(f * 0.7) * Math.sin(f * 0.23)) });
const LAMP = (a = 0.85) => ({ x: B.LAMPXY[0], y: B.LAMPXY[1] + 60, r: 900, col: "#ffcf8a", a });
const CLOCK = (f) => { const fr = f >= BT.pause[0] + 8 && f < BT.drop[0], tt = fr ? (BT.pause[0] + 8) / 30 : f / 30, ff = ramp(f, BT.ff[0], BT.ff[1]); return { m: tt * 0.5 + ff * 120, h: 0.6 + ff * 10 }; };
const scene = (c, f, o = {}) => {
  if (PROBE) { PROBE.push(c); return; }
  const t = f / 30, q = o.P, ck = CLOCK(f), ffu = ramp(f, BT.ff[0], BT.ff[1]);
  const cq = o.cat === false || !showFn("cat") ? null : catAt(f), early = cq && cq.pose === "sit" && f < BT.pause[0] + 2;
  E.camera(c, () => {
    B.room({ show: showFn, t, day: o.day ?? 0, grow: o.grow ?? (f >= BT.ff[0] ? ease(ffu) : 0), web: o.web ?? (f >= BT.ff[0] ? ease(ramp(f, BT.ff[0] + 20, BT.ff[1])) : 0), clock: ck.m, hour: ck.h, lampOn: o.lampOn ?? 1 });
    B.sofaBack();
    if (early) B.cat(cq);
    if (q) figure(LOOK(f), { ...q, pass: "body" });
    B.sofaFront(); if (q) seatLegs(q);
    if (q) { figure(LOOK(f), { ...q, pass: "arms" }); if (o.mug !== false) mugIn(q, f); if (o.remote !== false) remoteIn(q, f, o.remote ?? {}); }
    if (cq && !early) B.cat(cq);
    if (o.noTable !== true) B.coffeeTable({ t, bowl: showFn("bowl"), mags: showFn("mags") });
    o.front?.();
  });
  if (q) { qaBox(f, c, "head", [q.x - 128 * q.s, q.y - 120 * q.s, q.x + 128 * q.s, q.y + 60 * q.s], true);
    if (o.mug !== false) { const h = handW(q, -1); qaBox(f, c, "mug", [h[0] - 52, h[1] - 80, h[0] + 40, h[1] + 12]); }
    if (o.remote !== false) { const h = handW(q, 1); qaBox(f, c, "remote", [h[0] - 34, h[1] - 120, h[0] + 44, h[1] + 40]); } }
  if (cq) qaBox(f, c, "cat", catBox(cq));
  lightPass(c, (o.lights ?? [LAMP(), q ? TV(q, 0.7, f) : null]).filter(Boolean), o.amb ?? "#3c3482");
  E.camera(c, () => emissive(() => { B.lampGlow(o.lampOn ?? 1); o.glows?.(); }));
  if (o.tint) { ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalCompositeOperation = "soft-light"; ctx.fillStyle = o.tint; ctx.fillRect(0, 0, W, H); ctx.restore(); }
};
const cam = (f, f0, x, y, z, push = 0.03, len = 60) => { const k = 1 - easeOut(ramp(f, f0, f0 + 6)); return { x, y: y + k * 8, z: z * (1 - k * 0.03) * (1 + push * ramp(f, f0, f0 + len)) }; };
const shake = (c, f, f0, amp = 16, len = 10) => { const k = 1 - ramp(f, f0, f0 + len); return f >= f0 && k > 0 ? { ...c, x: c.x + Math.sin(f * 2.9) * amp * k, y: c.y + Math.cos(f * 3.7) * amp * k } : c; };
const flash = (a, col = "#ffffff") => { if (a <= 0) return; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = alpha(col, clamp(a)); ctx.fillRect(0, 0, W, H); ctx.restore(); };
const FACE = (q, r = 420, col = "#ffd9b0", a = 0.8) => ({ x: q.x + q.face * 26 * q.s, y: q.y + 10 * q.s, r, col, a });
// screen effects: the pause ring, VHS rewind lines, fast-forward streaks
const ring = (x, y, u, col = "#bff3ff") => { if (u <= 0 || u >= 1) return; for (let i = 0; i < 3; i++) { const v = clamp(u * 1.3 - i * 0.15); if (v <= 0) continue; ell(x, y, 40 + v * 1500, 40 + v * 1500); stroke(alpha(col, (1 - v) * 0.85), 26 - i * 6); } };
const vhs = (f, a) => { if (a <= 0) return; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); for (let i = 0; i < 7; i++) { const y = ((f * 53 + i * 311) % H), h = 10 + (i % 3) * 14; ctx.fillStyle = alpha(i % 2 ? "#ffffff" : "#ff9f1c", 0.22 * a); ctx.fillRect(0, y, W, h); }
  ctx.globalCompositeOperation = "soft-light"; ctx.fillStyle = alpha("#ff7a1a", 0.5 * a); ctx.fillRect(0, 0, W, H); ctx.restore(); };
const streaks = (f, a, col = "#7dffb0") => { if (a <= 0) return; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); for (let i = 0; i < 16; i++) { const y = (hash(i * 3.3) * H + f * 37 * (1 + i % 3)) % H, x = ((f * 90 + i * 233) % (W + 600)) - 300, L = 200 + hash(i) * 380; ctx.fillStyle = alpha(i % 3 ? "#ffffff" : col, 0.35 * a); ctx.fillRect(x, y, L, 6 + (i % 2) * 6); } ctx.restore(); };
// a big remote seen close, with a line arm and a fist that presses one button
const remoteInsert = (f, o) => {
  const c = useCam(o.cam); if (PROBE) return; E.camera(c, () => {
    B.room({ show: showFn, t: f / 30, clock: 0, hour: 0.6, day: o.day ?? 0 }); B.sofaBack(); B.sofaFront();
    B.remote(0, 640, o.a ?? -0.18, 1.6, { t: f / 30, press: o.press, p: o.p, glow: o.glow, dead: o.dead, lowBat: o.lowBat });
    if (o.thumb) { const [bx, by] = o.thumb; ctx.beginPath(); ctx.moveTo(bx + 520, by + 680); ctx.quadraticCurveTo(bx + 330, by + 180, bx + 40, by + 10); stroke(K, LW * 2.1); ell(bx + 22, by + 2, LW * 2.3, LW * 2.3); fill(K); line(bx + 22, by + 2, bx - 26, by - 18, K, LW * 1.4); }
  });
  lightPass(c, o.lights, o.amb ?? "#2e2662");
  E.camera(c, () => emissive(() => o.glows?.()));
};
// the button positions on the insert remote (world), for the fist
const BTNW = (id, a = -0.18) => { const by = { pause: -70, rew: 10, ff: 90 }[id] * 1.6, ca = Math.cos(a), sa = Math.sin(a); return [-by * sa, 640 + by * ca]; };

// ---------- A: the hand digs in the cushions and pulls out a remote that glows gold ----------
const shotA = (f) => {
  const f1 = BT.dig[1], u = ease(ramp(f, 8, f1 + 2)), dig = f < 8 ? Math.sin(f * 1.4) * 14 : 0;
  const rx = lerp(40, 60, u) + dig, ry = lerp(B.SEAT - 20, B.SEAT - 330, u), ra = lerp(0.5, -0.25, u);
  const c = useCam(cam(f, 0, 40, B.SEAT - 150, 2.3, 0.06, f1 + 20)); if (PROBE) return;
  E.camera(c, () => {
    B.room({ show: showFn, t: f / 30, clock: 0, hour: 0.6 }); B.sofaBack();
    if (u > 0.05) B.remote(rx, ry, ra, 0.62, { t: f / 30, glow: 1 });
    B.sofaFront();
    ctx.fillStyle = rgrad(40, B.SEAT - 30, 5, 220, [[0, alpha("#fff3a0", 0.9 * (1 - u))], [1, alpha("#ffd23f", 0)]]); ell(40, B.SEAT - 34, 220, 50); ctx.fill();
    const hx = rx + 30, hy = u > 0.05 ? ry + 90 : B.SEAT - 20;
    ctx.beginPath(); ctx.moveTo(-420, B.SEAT - 520); ctx.quadraticCurveTo(-200, hy - 160, hx - 20, hy); stroke(K, LW * 1.5); ell(hx - 10, hy, LW * 1.4, LW * 1.4); fill(K);
  });
  lightPass(c, [{ x: rx, y: ry, r: 520, col: "#ffe08a", a: 1 }, { x: 40, y: B.SEAT - 30, r: 400, col: "#ffd23f", a: 0.8 * (1 - u) }], "#2e2662");
  E.camera(c, () => emissive(() => { B.glow(rx, ry, 240, "#ffd23f", 0.6 + 0.2 * Math.sin(f * 0.5)); for (let i = 0; i < 5; i++) { const a = i * 1.26 + f * 0.06, r = 150 + 20 * Math.sin(f * 0.3 + i); B.sparkle(rx + Math.cos(a) * r, ry + Math.sin(a) * r, 14, f / 16 + i * 0.2); } }));
};

// ---------- B: "¿Y este mando? Este no es mío." Medium close-up, the TV's blue light on his face, the cat behind ----------
const shotB = (f) => {
  const f0 = L0("P1") - 1, es = wf("P1", "este") + 12, u = ease(ramp(f, es - 4, es + 4));
  const q = pose(f, { face: lerp(0.35, 0.05, u), look: bl([0.7, -0.4], [0, 0], u), browL: bl([0.9, 0.25, 0.7], [0.5, 0.35, 0.5], u), browR: bl([1.2, 0.1, 0.8], [0.3, -0.1, 0.5], u), rest: { w: 24, smile: lerp(0, -0.2, u) },
    R: { to: bl([110, 20], [140, 100], u), bend: -1, hand: "fist" } });
  const h = handW(q, 1);
  scene(cam(f, f0, PX + 10, 390, 1.6, 0.05, L1("P1") - f0), f, { P: q, remote: { a: lerp(-0.5, -0.28, u), glow: 0.7 },
    lights: [TV(q, 0.85, f), LAMP(0.6), { x: h[0], y: h[1] - 60, r: 300, col: "#ffe08a", a: 0.6 }],
    glows: () => B.glow(h[0], h[1] - 50, 160, "#ffd23f", 0.4) });
};

// ---------- C: insert. The thumb presses PAUSE ----------
const shotC = (f) => {
  const f0 = BT.pause[0], d = f - f0, press = ease(ramp(d, 2, 5)) * (1 - ease(ramp(d, 8, 11))), bt = BTNW("pause");
  remoteInsert(f, { cam: cam(f, f0, 0, 640, 1.35, 0.02, 10), press: "pause", p: press, glow: press, thumb: [bt[0] + 10 + (1 - press) * 60, bt[1] - (1 - press) * 40],
    lights: [{ x: 0, y: 640, r: 620, col: "#ffe08a", a: 1 }, { x: bt[0], y: bt[1], r: 400, col: "#9fe0ff", a: press }],
    glows: () => { if (d >= 5) { const v = ramp(d, 5, 9); ell(bt[0], bt[1], 60 + v * 500, 60 + v * 500); stroke(alpha("#bff3ff", 1 - v), 16); } } });
  if (d >= 5 && d < 8) flash([0.55, 0.3, 0.1][d - 5], "#dff6ff");
};

// ---------- D: the pause. The cat hangs in the air mid-leap; the steam and the clock stop; a ring of cold light ----------
const shotD = (f) => {
  const f0 = BT.pause[0] + 9, d = f - f0, look = ease(ramp(d, 4, 12));
  const q = pose(f, { face: lerp(0.2, 0.55, look), look: bl([0.2, 0], [0.3, -1], look), eyeR: 1 + 0.25 * look, noBlink: true, browL: [0.9 * look, 0.2, 0.7], rest: { w: lerp(24, 16, look), open: 0.3 * look, round: look } });
  const cq = catAt(f);
  scene(cam(f, f0, -90, 400, 0.98, 0.05, L0("P2") - f0), f, { P: q, tint: alpha("#7fd3ff", 0.35),
    lights: [TV(q, 0.6, f), LAMP(0.65), { x: cq.x - 60, y: cq.y, r: 420, col: "#bff3ff", a: 0.9 }],
    glows: () => { ring(handW(q, 1)[0], handW(q, 1)[1], ramp(d, -4, 14)); for (let i = 0; i < 6; i++) B.sparkle(cq.x - 120 + i * 50, cq.y - 120 + (i % 2) * 220, 10, 0.25, "#ffffff", "#7df9ff"); } });
};

// ---------- E: "¿Pero qué...? ¡El gato!" Close-up; he jumps and the coffee flies ----------
const shotE = (f) => {
  const f0 = L0("P2") - 1, g = wf("P2", "gato"), jump = outBack(ramp(f, g - 6, g), 2) * (1 - ease(ramp(f, BT.spill[1] + 2, BT.spill[1] + 8)));
  const q = pose(f, { face: lerp(0.5, 0.3, jump), look: bl([0.5, -0.9], [0.2, -1], jump), eyeR: 1.25 + 0.15 * jump, noBlink: true, hop: -jump * 30, messy: jump, browL: [1.2 + 0.3 * jump, 0.3, 0.8], tilt: -0.04 * jump,
    rest: { w: lerp(18, 34, jump), open: lerp(0.35, 0.8, jump), round: lerp(1, 0.4, jump), keep: jump > 0.5 }, sweat: (f - f0) / 13,
    L: bl(MUGH, { to: [-140, 70], bend: -1, hand: "fist" }, jump), R: bl(REMH, { to: [160, 40], bend: -1, hand: "fist" }, jump) });
  const c = shake(cam(f, f0, PX + 10, 390, 1.68, 0.04, 40), f, g - 1, 14, 12);
  scene(c, f, { P: q, tint: alpha("#7fd3ff", 0.3), lights: [TV(q, 0.8, f), LAMP(0.5), FACE(q, 380, "#ffd9b0", 0.5)] });
};

// ---------- F: the rewind. VHS lines, the coffee flies back into the mug ----------
const shotF = (f) => {
  const f0 = BT.rew[0], d = f - f0, press = ease(ramp(d, 0, 3)), back = ramp(f, BT.rew[0] + 6, BT.rew[1] - 2);
  const q = pose(f, { face: 0.35, look: [-0.9, 0.5], eyeR: 1.2, noBlink: true, browL: [1.0, 0.2, 0.7], rest: { w: 16, open: 0.35, round: 1 }, L: bl({ to: [-140, 70], bend: -1, hand: "fist" }, MUGH, ease(back)), R: { to: [140, 60], bend: -1, hand: "fist" } });
  const h = handW(q, 1);
  scene(cam(f, f0, PX - 60, HY + 260, 1.15, 0.03, 30), f, { P: q, remote: { press: "rew", p: press, glow: 1, a: -0.4 },
    lights: [TV(q, 0.6, f), LAMP(0.6), { x: PX - 240, y: B.GY - 100, r: 520, col: "#ffcf8a", a: 0.8 }, { x: h[0], y: h[1], r: 300, col: "#ff9f1c", a: 0.8 }],
    glows: () => B.glow(h[0], h[1] - 40, 140, "#ff9f1c", 0.7) });
  vhs(f, 1 - ramp(d, 24, 30));
};

// ---------- G: "¡Hala! ¡Qué pasada!" Low-angle close-up, stars in his eyes ----------
const shotG = (f) => {
  const f0 = L0("P3") - 1, u = outBack(ramp(f, f0, f0 + 6), 2);
  const q = pose(f, { face: 0.12, look: [0.3, -0.5], eyeR: 1.35, noBlink: true, browL: [1.5, 0.3, 0.9], tilt: 0.04, rest: { w: 32, open: 0.5, smile: 0.7, keep: true },
    L: { to: [-112, 160], bend: 1, hand: "fist" }, R: bl(REMH, { to: [150, 40], bend: -1, hand: "fist" }, u) });
  const c = { ...cam(f, f0, PX + 20, 390, 1.66, 0.04, 30), r: 0.04 };
  scene(c, f, { P: q, remote: { glow: 0.8, a: -0.1 }, lights: [FACE(q, 520, "#ffe08a", 1), TV(q, 0.4, f)], glows: () => starEyes(q, 1 + 0.2 * Math.sin(f * 0.9), f / 20) });
};

// ---------- H: insert. The phone buzzes: the boss, 7:00 ----------
const shotH = (f) => {
  const f0 = BT.buzz[0], d = f - f0, on = ease(ramp(d, 0, 3));
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.fillStyle = vgrad(0, H, [[0, "#ff74a4"], [1, "#b0124f"]]); ctx.fillRect(0, 0, W, H);
  for (let i = 0; i < 6; i++) { ell(160 + (i % 3) * 380, 300 + Math.floor(i / 3) * 1300, 80, 80); fill(alpha("#8e1450", 0.8)); }
  B.phone(W / 2 + (d < 20 ? Math.sin(f * 3.1) * 7 : 0), H / 2 - 40, 1.38, { t: f / 30, ring: on, on, msg: ramp(d, 2, 8) });
  ctx.restore();
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalCompositeOperation = "multiply"; ctx.fillStyle = rgrad(W / 2, H / 2, 300, 1200, [[0, "#ffffff"], [1, "#3c3482"]]); ctx.fillRect(0, 0, W, H); ctx.restore();
};

// ---------- I: "¿Mañana a las siete? Ni de broma." Lit from below by the phone; then a sly look ----------
const shotI = (f) => {
  const f0 = L0("P4") - 1, nb = wf("P4", "ni"), sly = ease(ramp(f, nb - 4, nb + 4));
  const q = pose(f, { face: lerp(0.15, -0.15, sly), look: bl([0.3, 0.6], [-0.6, -0.1], sly), blink: lerp(0.3, 0.35, sly), browL: bl([0.4, 0.3, 0.5], [0.1, -0.3, 0.4], sly), browR: bl([1.1, 0.1, 0.8], [1.2, 0.2, 0.8], sly),
    rest: { w: lerp(22, 30, sly), smile: lerp(-0.25, 0.6, sly) }, L: { to: [-120, 130], bend: -1, hand: "fist" }, R: bl({ to: [140, 100], bend: -1, hand: "fist" }, { to: [150, 70], bend: -1, hand: "fist" }, sly) });
  const ph = handW(q, -1);
  scene(cam(f, f0, PX + 10, 390, 1.68, 0.04, 40), f, { P: q, mug: false, remote: { glow: 0.5 * sly },
    lights: [{ x: ph[0] + 30, y: ph[1] - 40, r: 520 + 80 * sly, col: "#cfeeff", a: 1 }, LAMP(0.3)],
    front: () => B.phone(ph[0] + 10, ph[1] - 50, 0.2, { t: f / 30, on: 1, msg: 1 }), glows: () => B.glow(ph[0] + 10, ph[1] - 50, 140, "#bfe8ff", 0.6) });
};

// ---------- J: "Avance rápido... ¡hasta el viernes!" From his face the shot goes up to the hand with the remote held high ----------
const shotJ = (f) => {
  const f0 = L0("P5") - 1, vi = wf("P5", "hasta"), up = ease(ramp(f, f0 + 2, vi)), press = ease(ramp(f, L1("P5") - 2, L1("P5") + 1));
  const q = pose(f, { face: 0.1, look: bl([0.1, 0], [0.6, -0.9], up), eyeR: 1.1, browL: [0.5, -0.2, 0.5], browR: [1.2, 0.15, 0.8], rest: { w: 32, smile: 0.8 },
    R: { to: bl([150, 70], [215, -60], up), bend: -1, hand: "fist" } });
  const h = handW(q, 1), mv = ease(ramp(f, f0 + 4, vi + 4));
  const c = { x: lerp(PX + 10, -70, mv), y: lerp(390, 380, mv), z: lerp(1.68, 1.5, mv) };
  scene(c, f, { P: q, remote: { press: "ff", p: press, glow: 0.6 + 0.4 * press, a: -0.1 },
    lights: [FACE(q, 440, "#ffd9b0", 1 - 0.75 * mv), { x: h[0], y: h[1] - 40, r: 460, col: "#c8ffd8", a: 0.3 + 0.7 * mv }, TV(q, 0.3, f)],
    glows: () => { B.glow(h[0], h[1] - 40, 200, "#7dffb0", 0.4 + 0.5 * press); if (press > 0) for (let i = 0; i < 6; i++) { const a = i * TAU / 6 + f * 0.1, r = 90 + 120 * press; B.sparkle(h[0] + Math.cos(a) * r, h[1] - 40 + Math.sin(a) * r, 14, i * 0.3, "#eaffef", "#3ddc84"); } } });
  if (f >= L1("P5") + 1) flash(0.5 * (1 - ramp(f, L1("P5") + 1, L1("P5") + 4)), "#eaffef");
};

// ---------- K: time runs. Wide: day and night flick in the window, the clock spins, the plant grows, he grows old; the cat stays in the air ----------
const shotK = (f) => {
  const f0 = BT.ff[0], f1 = BT.ff[1], u = ramp(f, f0, f1), day = 0.5 + 0.5 * Math.sin(u * TAU * 5 - Math.PI / 2);
  const q = pose(f, { face: 0.05, look: [0, -0.2], eyeR: 1.2 + 0.1 * Math.sin(f), noBlink: true, mute: true, browL: [1.3, 0.2, 0.8], rest: { w: 18, open: 0.55, round: 1 }, hop: Math.sin(f * 2.1) * 3,
    R: { to: [150, -20], bend: -1, hand: "fist" }, tilt: Math.sin(f * 1.7) * 0.02 });
  const h = handW(q, 1);
  scene(shake(cam(f, f0, -290, 400, 0.72, 0.08, f1 - f0), f, f0, 6, f1 - f0), f, { P: q, day, remote: { press: "ff", p: 1, glow: 1, a: -0.1 },
    amb: mix("#3c3482", "#b8b0e8", day), lights: [{ x: -680, y: 60, r: 1100, col: "#fff3c4", a: 0.25 + 0.7 * day }, LAMP(0.7 * (1 - day)), TV(q, 0.5 * (1 - day), f)],
    glows: () => B.glow(h[0], h[1] - 40, 220, "#7dffb0", 0.8) });
  streaks(f, 1 - ramp(f, f1 - 6, f1));
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalCompositeOperation = "soft-light"; ctx.fillStyle = alpha("#3ddc84", 0.35 * (1 - ramp(f, f1 - 6, f1))); ctx.fillRect(0, 0, W, H); ctx.restore();
};

// ---------- L: "Uy... creo que me he pasado." Close-up of old Paco and his beard ----------
const shotL = (f) => {
  const f0 = L0("P6") - 1;
  const q = pose(f, { face: 0.25, look: bl([0, 0.7], [0.4, 0.4], ease(ramp(f, f0, f0 + 20))), eyeR: 1.05, blink: 0.25, browL: [0.9, 0.5, 0.6], tilt: -0.05, rest: { w: 22, smile: -0.4 } });
  scene(cam(f, f0, PX + 10, 390, 1.65, 0.05, 40), f, { P: q, day: 1, amb: "#8a80c8", lampOn: 0, lights: [{ x: -680, y: 60, r: 1100, col: "#fff3c4", a: 0.7 }, FACE(q, 520, "#fff1d6", 0.9)] });
};

// ---------- M0: "¡Atrás! ¡Atrás!" Old Paco hammers the button, the battery light blinks red on his face ----------
const M1 = () => L0("P7") + Math.round((L1("P7") - L0("P7")) * 0.62);
const shotM0 = (f) => {
  const f0 = L0("P7") - 1, d = f - f0, tap = Math.max(0, Math.sin(d * 0.75));
  const q = pose(f, { face: 0.3, look: [0.9, 0.4], eyeR: 1.1, noBlink: true, browL: [0.2, -0.45, 0.4], browR: [0.3, -0.5, 0.4], tilt: -0.04, rest: { w: 28, smile: -0.4 }, R: { to: [150, lerp(90, 120, tap)], bend: -1, hand: "fist" } });
  const h = handW(q, 1), blink = Math.sin(f / 30 * 22) > 0 ? 1 : 0;
  scene(cam(f, f0, PX + 30, 390, 1.6, 0.05, 40), f, { P: q, day: 1, amb: "#8a80c8", lampOn: 0, remote: { press: "rew", p: tap, glow: 0.4 * tap, lowBat: true, a: -0.28 },
    lights: [{ x: -680, y: 60, r: 1100, col: "#fff3c4", a: 0.6 }, FACE(q, 480, "#fff1d6", 0.8), { x: h[0], y: h[1] - 60, r: 300, col: "#ff2a2a", a: 0.7 * blink }],
    glows: () => { if (blink) B.glow(h[0] - 6, h[1] - 100, 60, "#ff2a2a", 0.8); } });
};
// ---------- M: insert. He hammers REWIND; the battery light blinks red; then it dies ----------
const shotM = (f) => {
  const f0 = M1(), d = f - f0, dd = BT.dead[0], dead = ease(ramp(f, dd, dd + 6)), tap = f < dd ? Math.max(0, Math.sin(d * 0.75)) : 0, bt = BTNW("rew");
  remoteInsert(f, { cam: shake(cam(f, f0, 0, 640, 1.3, 0.03, 40), f, dd, 10, 10), day: 1, press: "rew", p: tap, glow: tap * (1 - dead), dead, lowBat: f < dd + 4, thumb: [bt[0] + 10 + (1 - tap) * 30, bt[1] - (1 - tap) * 30],
    lights: [{ x: 0, y: 640, r: 620, col: mix("#fff1d6", "#b8b0e8", dead), a: 1 }, { x: 0, y: 420, r: 260, col: "#ff2a2a", a: f < dd + 4 && Math.sin(f / 30 * 22) > 0 ? 0.9 : 0 }], amb: "#5a5094",
    glows: () => { if (f >= dd && f < dd + 14) { const v = ramp(f, dd, dd + 14); for (let i = 0; i < 3; i++) { ell(30 + i * 20, 380 - v * 260 - i * 40, 30 + v * 40, 30 + v * 40); fill(alpha("#cfcfe0", 0.5 * (1 - v))); } } } });
  if (f >= dd && f < dd + 3) flash(0.25, "#000000");
};

// ---------- N: "No, no, no, no, no." Old Paco shakes his head ----------
const shotN = (f) => {
  const f0 = L0("P8") - 1, sh = Math.sin((f - f0) * 0.75);
  const q = pose(f, { face: sh * 0.45, look: [sh * 0.5, 0.2], eyeR: 1.15, noBlink: true, browL: [1.3, 0.55, 0.8], tilt: sh * 0.06, sweat: (f - f0) / 12, rest: { w: 22, smile: -0.5 },
    R: { to: [150, 60], bend: -1, hand: "fist" } });
  scene(cam(f, f0, PX + 10, 390, 1.68, 0.04, 40), f, { P: q, day: 1, amb: "#8a80c8", lampOn: 0, remote: { dead: 1, a: -0.4 }, lights: [{ x: -680, y: 60, r: 1100, col: "#fff3c4", a: 0.6 }, FACE(q, 480, "#fff1d6", 0.9)] });
};

// ---------- O: time comes back: the cat finishes its leap - onto his head ----------
const shotO = (f) => {
  const f0 = BT.drop[0], d = f - f0, hit = f >= f0 + 9, sq = hit ? Math.exp(-(d - 9) / 5) : 0;
  const q = pose(f, { face: 0.1, look: hit ? [0, -1] : [0.6, -0.6], eyeR: hit ? 1.35 : 1.1, noBlink: true, mute: true, browL: hit ? [1.5, 0.3, 0.9] : [1, 0.4, 0.7], hs: [1 + 0.08 * sq, 1 - 0.1 * sq], rest: hit ? { w: 18, open: 0.5, round: 1 } : { w: 22, smile: -0.5 },
    R: { to: [150, 60], bend: -1, hand: "fist" } });
  scene(shake(cam(f, f0, PX + 40, 440, 1.3, 0.04, 30), f, f0 + 9, 18, 12), f, { P: q, day: 1, amb: "#8a80c8", lampOn: 0, remote: { dead: 1, a: -0.4 },
    lights: [{ x: -680, y: 60, r: 1100, col: "#fff3c4", a: 0.6 }, FACE(q, 600, "#fff1d6", 0.9)],
    glows: () => { if (hit && d < 22) for (let i = 0; i < 6; i++) { const a = i * TAU / 6 + 0.3, r = 120 + ramp(d, 9, 20) * 160; B.sparkle(HEADTOP[0] + Math.cos(a) * r, HEADTOP[1] - 60 + Math.sin(a) * r * 0.6, 18 * (1 - ramp(d, 9, 22)) + 4, i * 0.2); } } });
  if (d === 2) flash(0.25, "#dff6ff");
};

// ---------- P: "¿Alguien tiene pilas?" Old Paco, the cat on his head, to camera ----------
const shotP = (f) => {
  const f0 = L0("P9") - 2;
  const q = pose(f, { face: 0, look: [0, 0], eyeR: 1, blink: 0.3, browL: [0.3, -0.2, 0.5], browR: [0.9, 0.1, 0.7], rest: { w: 24, smile: -0.15 }, R: { to: [150, 60], bend: -1, hand: "fist" } });
  scene(cam(f, f0, PX + 10, 470, 1.55, 0.05, TOTAL - f0), f, { P: q, day: 1, amb: "#8a80c8", lampOn: 0, remote: { dead: 1, a: -0.4 },
    lights: [{ x: -680, y: 60, r: 1100, col: "#fff3c4", a: 0.6 }, FACE(q, 640, "#fff1d6", 1)] });
};

const CUTS = [["A", 0, shotA], ["B", L0("P1") - 1, shotB], ["C", BT.pause[0], shotC], ["D", BT.pause[0] + 9, shotD], ["E", L0("P2") - 1, shotE], ["F", BT.rew[0], shotF], ["G", L0("P3") - 1, shotG], ["H", BT.buzz[0], shotH],
  ["I", L0("P4") - 1, shotI], ["J", L0("P5") - 1, shotJ], ["K", BT.ff[0], shotK], ["L", L0("P6") - 1, shotL], ["M0", L0("P7") - 1, shotM0], ["M", M1(), shotM], ["N", L0("P8") - 1, shotN], ["O", BT.drop[0], shotO], ["P", L0("P9") - 2, shotP]];
export const SHOTS = CUTS.map(([n, f]) => [n, f]);
const SHOWC = [];
export const drawFrame = (f) => {
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.globalCompositeOperation = "source-over"; ctx.fillStyle = "#151a5e"; ctx.fillRect(0, 0, W, H);
  let i = 0; for (let k = 0; k < CUTS.length; k++) if (f >= CUTS[k][1]) i = k; const s = CUTS[i];
  if (!SHOWC[i]) { const a = s[1], b = (CUTS[i + 1]?.[1] ?? TOTAL) - 1; PROBE = []; CUR = null; s[2](a); s[2](b); const cams = PROBE; PROBE = null;
    const show = Object.fromEntries(Object.entries(B.DECOR).map(([k, bx]) => [k, whole(cams, bx)]));
    show.cat = s[0] === "O" || [a, Math.round((a + b) / 2), b].every((g) => whole(cams, catBox(catAt(g))));
    SHOWC[i] = { name: s[0], show }; }
  CUR = SHOWC[i];
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.globalCompositeOperation = "source-over"; ctx.fillStyle = "#151a5e"; ctx.fillRect(0, 0, W, H);
  s[2](f); grade();
};
