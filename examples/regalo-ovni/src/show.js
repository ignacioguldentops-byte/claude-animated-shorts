// "El regalo": staging of every shot. A hill at night, a man, a visitor, a gift with a red button.
// Frames at 30 fps; every shot is keyed to the line, word and beat frames of timeline.json, so a re-timed voice keeps the staging.
import TL from "./timeline.json";
import ENV from "./env.json";
import * as E from "./eng.js";
import { ctx, W, H, S, P, ell, rr, fill, stroke, line, withT, clipTo, lerp, clamp, ramp, ease, easeOut, easeIn, outBack, alpha, mix, rgrad, TAU, hash, rng } from "./eng.js";
import { figure, PACO, ZORG, K, LW, visemes, mouthAt } from "./man.js";
import * as B from "./set.js";

export const TOTAL = TL.total;
const LN = TL.lines, BT = Object.fromEntries(Object.entries(TL.beats).map(([k, v]) => [k, v.f]));
const SC = 1.5, HY = B.GY - 322 * SC + 8;            // scale and head-centre height of both characters
const PX = -250, ZX = 250;                           // where they stand
const ORB = [0, HY + 240], OK = 1.15;                // the gift hovers between them
const L0 = (id) => LN[id].f0, L1 = (id) => LN[id].f1;
const wf = (id, start) => Math.round(LN[id].words.find((w) => w.w.toLowerCase().startsWith(start)).t * 30);

// ---------- tracks: [[frame, value, ease]], the ease belongs to the segment that arrives at the key ----------
const EZ = { s: ease, l: (t) => t, o: easeOut, i: easeIn, b: (t) => outBack(t, 1.5), B: (t) => outBack(t, 2.6), h: () => 0 };
const bl = (a, b, u) => (typeof a === "number" && typeof b === "number" ? a + (b - a) * u : Array.isArray(a) && Array.isArray(b) ? a.map((v, j) => bl(v, b[j], u))
  : a && b && typeof a === "object" && typeof b === "object" ? Object.fromEntries(Object.keys({ ...a, ...b }).map((k) => [k, k in a && k in b ? bl(a[k], b[k], u) : k in b ? b[k] : a[k]])) : u < 0.5 ? a : b);
const tr = (f, keys) => { if (f <= keys[0][0]) return keys[0][1]; for (let i = 1; i < keys.length; i++) if (f < keys[i][0]) { const [f0, v0] = keys[i - 1], [f1, v1, e] = keys[i]; return bl(v0, v1, EZ[e ?? "s"]((f - f0) / (f1 - f0))); } return keys[keys.length - 1][1]; };

// ---------- speech: mouth shapes from the word marks, opened by the loudness of the real voice track ----------
const envAt = (t) => { const i = t * 60, a = Math.floor(i); return lerp(ENV[a] ?? 0, ENV[a + 1] ?? 0, i - a); };
const fixWords = (ws) => ws.map((w) => { let t = w.t, n = 0; while (envAt(t) < 0.07 && n < 16) { t += 1 / 60; n++; } const end = w.t + w.d; return { ...w, t, d: Math.max(0.07, end - t) }; });
const VIS = Object.fromEntries(Object.entries(LN).map(([k, v]) => [k, visemes(fixWords(v.words))]));
const lineAt = (f, who) => { for (const k in LN) if (LN[k].who === who && f >= LN[k].f0 - 2 && f <= LN[k].f1 + 3) return k; return null; };
const speak = (id, f, rest) => { const t = f / 30, m = mouthAt(VIS[id], t, rest), e = clamp((envAt(t - 1 / 60) + envAt(t) + envAt(t + 1 / 60)) / 3), g = clamp(e * 3.2);
  const so = (m.talk ? Math.max(0.16, m.open) : 0.32) * (0.4 + 0.45 * e) * (rest.amp ?? 1);
  if (rest.keep) return { w: Math.max(rest.w - 4 * g * m.round, lerp(rest.w, m.w, g * 0.5)), open: Math.max(rest.open * (1 - 0.3 * g * (m.talk && m.open < 0.15 ? 1 : 0)), lerp(rest.open, so * 1.15, g)), round: m.round * g * 0.4, smile: rest.smile, e };
  return { w: lerp(rest.w, m.talk ? m.w : 26, g), open: lerp(rest.open, so, g), round: lerp(rest.round, m.round, g), smile: rest.smile * (1 - 0.35 * g), e }; };
const BLINKS = { P: [20, 118, 190, 262, 340, 415, 470, 560, 640], Z: [150, 236, 300, 388, 452] };
const blinkAuto = (f, who) => { for (const b of BLINKS[who]) { const d = f - b; if (d >= 0 && d < 7) return [0.5, 1, 1, 0.8, 0.5, 0.25, 0.1][d]; } return 0; };

// o: pose in world terms. L / R: {to: [wx, wy], bend, hand}; rest: mouth at rest. who: "P" (the man) or "Z" (the visitor)
const pose = (f, who, o = {}) => {
  const x = (who === "P" ? PX : ZX) + (o.dx ?? 0), y = HY + (o.lean ?? 0) + (o.hop ?? 0), s = o.s ?? SC;
  const loc = (a) => a && { ...a, to: [(a.to[0] - x) / s, (a.to[1] - y) / s] };
  const rest = { w: 24, open: 0, smile: 0, round: 0, ...(o.rest ?? {}) }, id = o.mute ? null : lineAt(f, who === "P" ? "PACO" : "ALIEN"), m = id ? speak(id, f, rest) : { ...rest, e: 0 };
  const b = Math.max(o.noBlink ? 0 : blinkAuto(f, who), o.blink ?? 0), bw = o.browL ?? [0, 0, 0.5];
  return { x, y, s, legs: o.legs ?? true, face: o.face ?? 0, faceY: o.faceY ?? 0, tilt: (o.tilt ?? 0) + m.e * 0.014 * Math.sin(f * 0.9), hx: o.hx ?? 0, hy: (o.hy ?? 0) - m.e * 4.5 + Math.sin(f / 21 + (who === "Z" ? 2 : 0)) * 0.8, hs: o.hs,
    eyes: { r: o.eyeR ?? 1, look: o.look ?? [0, 0], blink: b, blinkL: o.blinkL === undefined ? undefined : Math.max(b, o.blinkL), blinkR: o.blinkR === undefined ? undefined : Math.max(b, o.blinkR) },
    brow: { l: bw, r: o.browR ?? bw, a: 1 }, mouth: { w: m.w, open: m.open, smile: m.smile, round: m.round }, mouthDx: o.mouthDx ?? 0, bodyRot: o.rot,
    sweat: o.sweat, breathe: Math.sin(f / 13 + (who === "Z" ? 1.3 : 0)), ant: o.ant ?? Math.sin(f / 9) * 0.1 + m.e * 0.2 * Math.sin(f * 0.8), antDrop: o.antDrop, armL: loc(o.L), armR: loc(o.R) };
};
const rest = (x, side, dy = 0) => ({ to: [x + side * 138, HY + 398 + dy], bend: 1 });

// ---------- the gift over time ----------
const POP = L0("A3") + 9, ZAP = BT.zap[0], FALL = ZAP + 30;
const orbAt = (f) => {
  if (f < POP) return null;
  const pop = outBack(ramp(f, POP, POP + 7), 2.2), bob = Math.sin(f / 8) * 7;
  if (f < FALL) return { x: ORB[0], y: ORB[1] + bob * (f < ZAP ? 1 : 0), k: OK * pop, t: f / 30, glow: 0.9 };
  const u = ramp(f, FALL, FALL + 9), g = B.groundY(40) - 20, bounce = f < FALL + 9 ? 0 : Math.abs(Math.sin((f - FALL - 9) * 0.55)) * 26 * Math.exp(-(f - FALL - 9) / 5);
  return { x: lerp(ORB[0], 40, u), y: lerp(ORB[1], g, easeIn(u)) - bounce, k: OK, t: f / 30, glow: 0.3, rot: lerp(0, 0.55, u) };
};

// ---------- the scene ----------
// o: {P, Z: poses or null, ufo: {x, y, k, ...} | false, orb: overrides | false, glow, shoot, back(), mid(), post(), ash: {...}}
const UFO0 = { x: 300, y: -130, k: 0.85 };
const scene = (c, f, o = {}) => {
  const t = f / 30;
  E.camera(c, () => B.sky(t, { shoot: o.shoot }), 0.12); E.camera(c, () => B.far(t), 0.45);
  E.camera(c, () => {
    const ob = o.orb === false ? null : (() => { const a = orbAt(f); return a || o.orb ? { ...(a ?? {}), ...(o.orb ?? {}) } : null; })();
    B.hill(t, { glow: o.glow ?? (ob && ob.k > 0.5 ? [ob.x, 0.7 * (ob.glow ?? 0.6), 300, ob.charge > 0.3 ? "#ff5a5a" : "#7df9ff"] : undefined) });
    if (o.ufo !== false) { const u = { ...UFO0, ...(o.ufo ?? {}) }; B.ufo(u.x, u.y + Math.sin(f / 14) * 10 * (u.still ? 0 : 1), u.k, { t, ...u }); }
    o.back?.();
    if (o.ash) B.ash(ZX, B.groundY(ZX) + 8, { t, ...o.ash });
    if (o.Z) { B.shadow(o.Z.x, 150); figure(ZORG, { ...o.Z, pass: "body" }); figure(ZORG, { ...o.Z, pass: "arms" }); }
    if (o.P) { if (!o.noShadowP) B.shadow(o.P.x, 150); figure(PACO, { ...o.P, pass: "body" }); }
    o.mid?.();
    if (ob && ob.k > 0.02) B.orb(ob.x, ob.y, ob.k, ob);
    if (o.P) figure(PACO, { ...o.P, pass: "arms" });
    o.post?.(ob);
  });
};
const cam = (f, f0, x, y, z, push = 0.03, len = 60) => { const k = 1 - easeOut(ramp(f, f0, f0 + 6)); return { x, y: y + k * 8, z: z * (1 - k * 0.03) * (1 + push * ramp(f, f0, f0 + len)) }; };
const shake = (c, f, f0, amp = 16, len = 10) => { const k = 1 - ramp(f, f0, f0 + len); return f >= f0 && k > 0 ? { ...c, x: c.x + Math.sin(f * 2.9) * amp * k, y: c.y + Math.cos(f * 3.7) * amp * k } : c; };
const drop = (x, y, k = 1) => withT(x, y, 0, k, k, () => { S([[0, -15], [9, 2], [0, 11], [-9, 2]], true, 0.7); fill("#8fdcff"); S([[0, -15], [9, 2], [0, 11], [-9, 2]], true, 0.7); stroke("#22405a", 2.5); });
const TWO = (f, f0, z = 1.03, push = 0.03, len = 70) => cam(f, f0, 0, 345, z, push, len);

const PTUP = { to: [PX + 238, HY - 128], bend: -1, hand: "point", fa: -1.3 };
// ---------- A: he looks at the stars. "¿Habrá alguien ahí arriba?" ----------
const shotA = (f) => {
  const pt = ease(ramp(f, wf("P1", "ah") - 5, wf("P1", "ah") + 2));
  const q = pose(f, "P", { face: 0.12, faceY: -26, tilt: -0.09, look: [0.15, -1], browL: [0.75, 0.25, 0.7], eyeR: 1.08, rest: { w: 24, smile: 0.45 },
    L: rest(PX, -1), R: bl(rest(PX, 1), PTUP, pt) });
  scene(cam(f, 0, PX + 40, HY - 150, 1.3, 0.07, L1("P1")), f, { P: q, ufo: false, shoot: ramp(f, 4, 22) });
};

// ---------- B: "Sí." He is not alone. The slow look, the scream ----------
const shotB = (f) => {
  const f0 = L0("A1") - 1, T = BT.turn[0], SCR = L0("P2"), end = L0("A2") - 2;
  const eyes = ease(ramp(f, T + 3, T + 8)), turn = ease(ramp(f, T + 9, T + 14)), scr = f >= SCR ? 1 : 0, su = ramp(f, SCR, SCR + 5), down = ease(ramp(f, L1("P2") - 2, L1("P2") + 5));
  const hop = scr ? -Math.sin(clamp((f - SCR) / 16) * Math.PI) * 120 : 0, up = scr * outBack(su, 2) * (1 - down * 0.45);
  const sx = PX - scr * 6 * su, sy = HY + hop;
  const P_ = pose(f, "P", { face: lerp(0.12, 0.62, turn), faceY: lerp(-26, 0, eyes), tilt: lerp(-0.07, 0.03, turn) - scr * 0.05, look: bl([0.15, -1], [1, 0.05], eyes), hop, dx: -scr * 6 * su,
    browL: bl([0.75, 0.25, 0.7], [1.5, 0.5, 0.9], Math.max(turn * 0.7, scr)), eyeR: 1.08 + turn * 0.25 + scr * 0.28, hs: scr ? [1 - 0.05 * up, 1 + 0.09 * up] : undefined, noBlink: f > T,
    rest: scr && !down ? { w: 41, open: 0.92, round: 0.4, smile: -0.1, keep: true } : { w: lerp(24, 15, turn), smile: lerp(0.45, -0.5, eyes), open: turn * 0.2 + down * 0.25, round: turn },
    sweat: scr ? (f - SCR) / 12 : undefined, L: bl(rest(PX, -1), { to: [sx - 238, sy - 120], bend: -1, hand: "open", fa: -1.9 }, up), R: bl(bl(PTUP, rest(PX, 1), ease(ramp(f, f0 + 2, f0 + 9))), { to: [sx + 238, sy - 120], bend: -1, hand: "open", fa: -1.2 }, up) });
  const zt = ease(ramp(f, T + 10, T + 16));
  const Z_ = pose(f, "Z", { face: lerp(0.1, -0.55, zt), faceY: lerp(-12, 0, zt), tilt: lerp(-0.05, 0.02, zt), look: bl([-0.1, -1], [-0.8, 0.05], zt), browL: [0.4, 0, 0.6], rest: { w: 22, smile: lerp(0.3, 0.6, zt) },
    L: bl(rest(ZX, -1), { to: [ZX - 228 + Math.sin(f * 0.9) * 14, HY + 40], bend: -1, hand: "open", fa: -1.6 }, ease(ramp(f, SCR + 6, SCR + 12))), R: rest(ZX, 1), ant: scr ? Math.sin(f * 1.3) * 0.5 * (1 - down) : undefined });
  let c = TWO(f, f0, 1.0, 0.03, end - f0); c.z *= 1 + 0.035 * easeOut(ramp(f, SCR, SCR + 4)); c = shake(c, f, SCR, 14, 14);
  scene(c, f, { P: P_, Z: Z_, post: () => { if (scr && f < SCR + 16) [[-1, 0], [1, 5]].forEach(([sd, d]) => { const u = ((f - SCR + d) % 12) / 12; ctx.globalAlpha = 1 - u; drop(sx + sd * (210 + u * 60), sy - 150 - 40 * Math.sin(u * 3), 1.5); ctx.globalAlpha = 1; }); } });
};

// ---------- C: "Tranquilo, humano. Vengo en paz." ----------
const shotC = (f) => {
  const f0 = L0("A2") - 2, V = wf("A2", "vengo"), pat = f < V - 4 ? Math.sin(((f - f0) / 9) * Math.PI) ** 2 * 26 : 0, pz = outBack(ramp(f, V - 3, V + 4), 2), u = ease(ramp(f, V - 4, V + 2));
  const q = pose(f, "Z", { face: -0.22, tilt: lerp(0.02, -0.05, u), look: [-0.5, 0.05], browL: [0.55, 0.12, 0.7], blink: 0.9 * ease(ramp(f, V + 10, V + 15)), rest: { w: 24, smile: lerp(0.35, 0.7, u) },
    L: bl({ to: [ZX - 225, HY + 190 + pat], bend: 1, hand: "open" }, rest(ZX, -1), u), R: bl({ to: [ZX + 225, HY + 190 + pat], bend: 1, hand: "open" }, { to: [ZX + 246, HY - 60], bend: -1, hand: 2 }, pz) });
  scene(cam(f, f0, ZX + 10, HY + 20, 1.4, 0.05, L1("A2") - f0), f, { Z: q, ufo: { x: 250, y: -45 } });
};

// ---------- D: "Te traigo un regalo." The gift pops up and hovers ----------
const shotD = (f) => {
  const f0 = L0("A3") - 2, pop = ramp(f, POP, POP + 7), give = ease(ramp(f, f0 + 2, POP));
  const Z_ = pose(f, "Z", { face: -0.5, tilt: -0.02, look: bl([-0.8, 0.05], [-0.8, 0.5], pop), browL: [0.6, 0.1, 0.7], rest: { w: 24, smile: 0.6 },
    L: bl(rest(ZX, -1), { to: [ORB[0] + 66, ORB[1] + 92 + (1 - pop) * 10], bend: 1, hand: "open", fa: -Math.PI / 2 }, give), R: rest(ZX, 1) });
  const P_ = pose(f, "P", { face: 0.6, dx: lerp(-22, 0, pop), tilt: lerp(-0.04, 0.03, pop), look: bl([1, 0.1], [0.9, 0.75], pop), browL: bl([0.9, 0.55, 0.8], [1.2, 0.15, 0.8], pop), eyeR: lerp(1.1, 1.3, pop), rest: { w: lerp(18, 16, pop), smile: -0.35 * (1 - pop), open: pop * 0.42, round: 1 },
    L: bl({ to: [PX - 212, HY + 120], bend: -1, hand: "fist" }, rest(PX, -1), pop), R: bl({ to: [PX + 205, HY + 120], bend: -1, hand: "fist" }, rest(PX, 1), pop) });
  let c = TWO(f, f0, 1.05, 0.04, 50); c.z *= 1 + 0.05 * easeOut(ramp(f, POP, POP + 5));
  scene(c, f, { P: P_, Z: Z_, post: (ob) => { if (ob && f < POP + 16) for (let i = 0; i < 7; i++) { const a = i * 0.9 + 0.3, u = ramp(f, POP, POP + 14), r = 70 + u * 120; B.sparkle(ob.x + Math.cos(a) * r, ob.y + Math.sin(a) * r * 0.9, 26 * (1 - u) + 5, u + i * 0.13, "#eaffff", "#2aa7c9"); } } });
};

// ---------- I: "Cura todas las enfermedades." The gift projects what it does, above their heads ----------
const HOLO = { holoY: 480, holoK: 1.5 };
const shotI = (f) => {
  const f0 = L0("A3b") - 2, h = ease(ramp(f, f0 + 2, f0 + 9));
  const Z_ = pose(f, "Z", { face: -0.42, faceY: -4 * h, tilt: -0.03, look: bl([-0.8, 0.5], [-0.75, -0.5], h), browL: [0.7, 0.05, 0.7], rest: { w: 24, smile: 0.6 }, L: { to: [ORB[0] + 66, ORB[1] + 92], bend: 1, hand: "open", fa: -Math.PI / 2 }, R: bl(rest(ZX, 1), { to: [ZX + 240, HY - 70], bend: -1, hand: "point", fa: -2.2 }, h) });
  const P_ = pose(f, "P", { face: 0.5, faceY: lerp(0, -16, h), tilt: -0.05 * h, look: bl([0.9, 0.75], [0.7, -0.9], h), eyeR: 1.32, noBlink: true, browL: [1.4, 0.15, 0.9], rest: { w: 17, open: 0.45, round: 1 }, L: rest(PX, -1), R: rest(PX, 1) });
  scene(cam(f, f0, 0, 292, 1.03, 0.04, L1("A3b") - f0), f, { P: P_, Z: Z_, orb: { holo: h, ...HOLO },
    post: (ob) => { for (let i = 0; i < 7; i++) { const u = ((f - f0) / 26 + i / 7) % 1, a = i * 0.9 + 0.4; B.sparkle(ob.x + Math.cos(a) * (215 + 30 * Math.sin(i * 3)), ob.y - HOLO.holoY * OK + Math.sin(a) * 190, 8 + 18 * Math.sin(u * Math.PI), u, "#d6ffe6", "#1f9e5a"); } } });
};

// ---------- E: "¿¡Todas!? ¿Y cómo funciona?" ----------
const shotE = (f) => {
  const f0 = L0("P3") - 2, Y = wf("P3", "y") - 3, u = ease(ramp(f, Y, Y + 6)), inn = outBack(ramp(f, f0, f0 + 5), 2);
  const q = pose(f, "P", { face: lerp(0.5, 0.62, u), tilt: lerp(-0.03, 0.07, u), faceY: lerp(-2, 3, u), look: bl([0.85, 0.05], [0.95, 0.62], u), eyeR: lerp(1.42, 1.15, u), browL: bl([1.6, 0.2, 0.9], [0.9, -0.1, 0.6], u), browR: bl([1.6, 0.2, 0.9], [1.3, 0.2, 0.8], u), noBlink: true,
    rest: { w: lerp(27, 23, u), open: lerp(0.5, 0, u), smile: lerp(0.2, 0.4, u), keep: u < 0.5 },
    L: bl({ to: [PX - 196, HY + 70 - inn * 20], bend: -1, hand: "open", fa: -1.9 }, rest(PX, -1), u), R: bl({ to: [PX + 196, HY + 70 - inn * 20], bend: -1, hand: "open", fa: -1.2 }, { to: [PX + 128, HY + 222], bend: 1, hand: "point", fa: 0.1 }, u) });
  scene(cam(f, f0, PX + 40, HY + 40, 1.42, 0.05, L1("P3") - f0), f, { P: q, ufo: false });
};

// ---------- F: "Muy fácil. Pero no toques el botón roj-" (he is already reaching) ----------
const BTN = [ORB[0], ORB[1] - 86 * OK];           // top of the red button
const NEAR = { to: [BTN[0] - 44, BTN[1] - 74], bend: -1, hand: "point", fa: 1.0 };
const shotF = (f) => {
  const f0 = L0("A4") - 2, Pe = wf("A4", "pero"), Bo = wf("A4", "bot"), reach = ease(ramp(f, Pe - 2, Bo + 6));
  const Z_ = pose(f, "Z", { face: -0.3, tilt: -0.06, faceY: -3, look: [-0.4, 0], blink: 1, noBlink: true, browL: [0.9, -0.05, 0.8], rest: { w: 24, smile: 0.55 },
    L: rest(ZX, -1), R: bl({ to: [ZX + 240, HY - 30], bend: -1, hand: 1 }, { to: [ZX + 246, HY - 62 + Math.sin(f * 0.7) * 10], bend: -1, hand: 1 }, ramp(f, Pe - 2, Pe + 3)) });
  const P_ = pose(f, "P", { face: 0.62, tilt: 0.07 + reach * 0.03, faceY: 4, dx: reach * 16, look: [0.95, 0.7], eyeR: 1.18, browL: [0.9, -0.12, 0.6], browR: [1.25, 0.15, 0.8], rest: { w: 15, open: 0.18 * reach, smile: 0.25, round: 1 },
    L: rest(PX, -1), R: bl({ to: [PX + 128, HY + 222], bend: 1, hand: "point", fa: 0.1 }, NEAR, reach) });
  scene(TWO(f, f0, 1.05, 0.05, 80), f, { P: P_, Z: Z_ });
};

// ---------- insert: the finger and the button. "¿Este?" Click ----------
const PRESS = L0("P4") + 3;
const shotPress = (f) => {
  const f0 = wf("A4", "bot") + 5, pr = ramp(f, PRESS, PRESS + 2), ch = ramp(f, PRESS + 2, ZAP + 1), app = ease(ramp(f, f0, PRESS)), hover = Math.sin(f * 0.9) * 3 * (1 - pr);
  const tip = [BTN[0] + 2, BTN[1] - 4 - (1 - app) * 52 + pr * 13 * OK + hover], fa = 1.12, hd = [tip[0] - Math.cos(fa) * 44, tip[1] - Math.sin(fa) * 44];
  // a detail shot on a flat backdrop with focus lines, as cartoons do for an insert
  ctx.fillStyle = rgrad(W / 2, H / 2, 60, 1250, [[0, mix("#6a35e0", "#ff3b3b", ch)], [0.55, mix("#2a1a8a", "#8a1030", ch)], [1, "#0d0830"]]); ctx.fillRect(0, 0, W, H);
  for (let i = 0; i < 30; i++) { const a = (i / 30) * TAU + hash(i * 3 + Math.floor(f / 2)) * 0.12, r0 = 520 + hash(i * 7 + Math.floor(f / 2)) * 190, wd = 0.02 + hash(i) * 0.03; P([[W / 2 + Math.cos(a) * r0, H / 2 + Math.sin(a) * r0], [W / 2 + Math.cos(a - wd) * 1700, H / 2 + Math.sin(a - wd) * 1700], [W / 2 + Math.cos(a + wd) * 1700, H / 2 + Math.sin(a + wd) * 1700]]); fill(alpha("#ffffff", 0.16 + ch * 0.2)); }
  let c = cam(f, f0, 0, ORB[1] - 70, 2.55, 0.08, ZAP + 4 - f0); c = shake(c, f, PRESS + 1, 9, 6); if (ch > 0) { c.x += Math.sin(f * 4.1) * 6 * ch; c.y += Math.cos(f * 5.3) * 6 * ch; }
  E.camera(c, () => {
    B.orb(ORB[0], ORB[1], OK, { t: f / 30, press: pr, charge: ch, glow: 1 });
    ctx.beginPath(); ctx.moveTo(hd[0] - 300, hd[1] - 330); ctx.quadraticCurveTo(hd[0] - 60, hd[1] - 200, hd[0], hd[1]); stroke(K, LW * SC); line(hd[0], hd[1], tip[0], tip[1], K, LW * SC * 0.66);
    if (f >= PRESS && f < PRESS + 7) { const u = (f - PRESS) / 7; for (let i = 0; i < 6; i++) { const a = -Math.PI * (0.1 + i * 0.16); if (i === 3) continue; line(BTN[0] + Math.cos(a) * (48 + u * 30), BTN[1] + 12 + Math.sin(a) * (40 + u * 30), BTN[0] + Math.cos(a) * (70 + u * 52), BTN[1] + 12 + Math.sin(a) * (58 + u * 52), alpha("#ffffff", 1 - u), 6); } }
  });
};

// ---------- G: the zap. The visitor becomes a heap of ash ----------
const ZFILL = [{ alien: true, skin: "#ffffff", tone: "#ffffff", shirt: "#ffffff", shirtD: "#ffffff", trim: "#ffffff", ball: "#ffffff", eyeK: 1.5 }, { alien: true, skin: "#fff36b", tone: "#ffd23f", shirt: "#ff8a3d", shirtD: "#ff5a3d", trim: "#ffffff", ball: "#ffffff", eyeK: 1.7 }];
const shotG = (f) => {
  const d = f - ZAP, hit = d >= 4 && d < 20, crumble = ramp(d, 20, 27), pile = outBack(ramp(d, 22, 30), 1.8), after = ease(ramp(d, 30, 40));
  const fear = ease(ramp(d, 0, 4));
  const P_ = pose(f, "P", { face: 0.62, dx: 16 - 46 * ease(ramp(d, 4, 9)), tilt: 0.05 - 0.1 * ease(ramp(d, 4, 9)), look: bl([0.95, 0.7], [1, 0.35], ease(ramp(d, 2, 6))), eyeR: 1.18 + 0.3 * ease(ramp(d, 4, 8)), noBlink: true, mute: true,
    browL: bl([0.9, -0.12, 0.6], [1.6, 0.4, 0.9], ease(ramp(d, 3, 7))), rest: { w: 17, open: 0.3 + 0.25 * ease(ramp(d, 4, 8)) - 0.35 * after, round: 1 }, hs: hit ? [1 + Math.sin(f * 2) * 0.01, 1] : undefined,
    L: bl(rest(PX, -1), { to: [PX - 170, HY + 150], bend: 0.8, hand: "open", fa: -2.2 }, ease(ramp(d, 4, 9)) * (1 - after * 0.6)), R: { to: [NEAR.to[0] - 34 * ease(ramp(d, 4, 9)), NEAR.to[1] + 14], bend: -1, hand: "point", fa: 1.0 } });
  const zq = pose(f, "Z", { face: -0.42, mute: true, noBlink: true, blink: 0, tilt: 0.03 * fear + (hit ? Math.sin(f * 2.4) * 0.05 : 0), look: [-0.85, 0.5], eyeR: 1 + 0.45 * fear, browL: [1.7 * fear, 0.5 * fear, 0.9], rest: { w: 19, open: 0.55 * fear, round: 1, smile: -0.2 },
    hop: hit ? -22 + Math.sin(f * 2.2) * 8 : 0, ant: hit ? Math.sin(f * 2.6) * 0.9 : 0.3 * fear,
    L: bl(rest(ZX, -1), { to: [ZX - 232, HY + 40 + (hit ? Math.sin(f * 3.1) * 26 : 0)], bend: -1, hand: "open", fa: -2.3 }, fear), R: bl({ to: [ZX + 246, HY - 62], bend: -1, hand: 1 }, { to: [ZX + 232, HY + 30 + (hit ? Math.cos(f * 2.7) * 26 : 0)], bend: -1, hand: "open", fa: -0.8 }, fear) });
  let c = TWO(f, ZAP, 0.98, 0.0, 10); c.z *= 1 + 0.04 * easeOut(ramp(d, 4, 8)); if (hit) { c.x += Math.sin(f * 4.3) * 13; c.y += Math.cos(f * 5.1) * 11; } c = shake(c, f, ZAP + 20, 20, 10);
  const charge = d < 20 ? 1 : 1 - ramp(d, 20, 26);
  scene(c, f, { P: P_, Z: null, orb: d < 30 ? { y: ORB[1] + (d < 4 ? Math.sin(f * 5) * 5 : 0), press: 1 - ramp(d, 20, 23), charge, glow: 1 } : undefined, ash: pile > 0 ? { k: pile, smoke: after } : null,
    glow: hit ? [ZX, 1.4, 520, "#ff6b8a"] : undefined,
    back: () => { if (crumble < 1) { const sq = 1 - easeIn(crumble); ctx.save(); ctx.translate(ZX, B.groundY(ZX)); ctx.scale(1 + crumble * 0.35, sq); ctx.translate(-ZX, -B.groundY(ZX));
        B.shadow(ZX, 150); const col = hit ? ZFILL[f % 2] : crumble > 0 ? { ...ZFILL[0], skin: "#c9cbd8", tone: "#8d90a6", shirt: "#8d90a6", shirtD: "#55586f", trim: "#c9cbd8", ball: "#c9cbd8" } : ZORG;
        figure(col, { ...zq, pass: "body" }); figure(col, { ...zq, pass: "arms" }); ctx.restore(); } },
    post: (ob) => {
      if (d >= 1 && d < 5) for (let i = 0; i < 3; i++) { const u = ((d - 1) / 4 + i / 3) % 1; ell(ORB[0], ORB[1], 200 * (1 - u) + 60, 200 * (1 - u) + 60); stroke(alpha("#ff6b6b", u), 7); }
      if (hit) { B.bolt(ORB[0] + 60, ORB[1] - 10, ZX - 40, HY + 40 + Math.sin(f) * 40, f, 20); B.bolt(ORB[0] + 56, ORB[1] + 14, ZX - 20, HY + 250, f + 40, 14); if (f % 2) B.bolt(ORB[0] + 50, ORB[1] - 30, ZX + 30, HY - 150, f + 80, 10);
        for (let i = 0; i < 6; i++) { const a = hash(f * 3.3 + i) * TAU, r = 150 + hash(f + i * 9) * 150; B.sparkle(ZX + Math.cos(a) * r, HY + 120 + Math.sin(a) * r * 1.3, 14 + hash(i + f) * 24, hash(i * 7 + f), "#ffffff", "#ff4d6d"); } }
      if (d >= 20 && d < 34) { const u = (d - 20) / 14; [[-110, -20, 110], [120, -60, 130], [0, -220, 120], [-60, -380, 100], [80, -300, 90]].forEach(([dx, dy, r], i) => B.puff(ZX + dx * (1 + u * 0.5), B.groundY(ZX) + dy - u * 70 - i * 6, r * (0.6 + u * 0.7), (1 - u) * 0.9, i % 2 ? "#e6e8f5" : "#b9bcd0")); }
    } });
  if (d >= 4 && d < 7) { ctx.fillStyle = alpha("#ffffff", [0.85, 0.5, 0.2][d - 4]); ctx.fillRect(0, 0, W, H); }
  if (d >= 19 && d < 22) { ctx.fillStyle = alpha("#ffffff", [0.4, 0.7, 0.3][d - 19]); ctx.fillRect(0, 0, W, H); }
};

// ---------- H: "Uy." Then his eyes find the saucer ----------
const LOOKUP = BT.look[0] + 4, UCUT = BT.look[0] + 16;
const shotH = (f) => {
  const f0 = L0("P5") - 2, hide = ease(ramp(f, f0 + 6, f0 + 15)), lk = ease(ramp(f, LOOKUP, LOOKUP + 5));
  const q = pose(f, "P", { face: lerp(0.6, 0.5, lk), tilt: lerp(-0.03, -0.07, lk), faceY: lerp(4, -5, lk), look: bl([0.95, 0.75], [0.8, -0.85], lk), eyeR: 1.22, noBlink: f < f0 + 12, browL: bl([1.4, 0.45, 0.9], [1.1, 0, 0.8], lk), rest: { w: lerp(14, 20, lk), open: 0.06, round: 1, smile: -0.1 },
    L: bl({ to: [PX - 170, HY + 190], bend: 0.8 }, { to: [PX - 60, HY + 330], bend: 1, back: true }, hide), R: bl({ to: [NEAR.to[0] - 34, NEAR.to[1] + 14], bend: -1, hand: "point", fa: 1.0 }, { to: [PX + 60, HY + 330], bend: 1, back: true }, hide) });
  scene(cam(f, f0, PX + 50, HY + 40, 1.42, 0.04, UCUT - f0), f, { P: q, ufo: false });
};
// ---------- U: the saucer, empty, lights on ----------
const shotU = (f) => {
  const u = ramp(f, UCUT, L0("P6") - 2);
  scene(cam(f, UCUT, UFO0.x - 30, UFO0.y - 10, 1.38, 0.1, 22), f, { ufo: { beam: 0 }, post: () => { const t = ramp(f, UCUT + 4, UCUT + 14); if (t > 0 && t < 1) B.sparkle(UFO0.x - 86, UFO0.y - 128, 70 * Math.sin(t * Math.PI), t * 0.8, "#ffffff", "#63e8ff"); } });
};
// ---------- H2: "Pues me lo quedo." ----------
const shotH2 = (f) => {
  const f0 = L0("P6") - 2, sh = outBack(ramp(f, wf("P6", "que") - 2, wf("P6", "que") + 4), 2);
  const q = pose(f, "P", { face: 0.3, tilt: 0.05, faceY: 0, look: [0.5, -0.15], blink: 0.42, noBlink: true, eyeR: 1.05, browL: [0.2, -0.25, 0.5], browR: [1.3, 0.1, 0.9], rest: { w: 26, smile: 0.75 }, mouthDx: 5, lean: -sh * 6,
    L: bl(rest(PX, -1), { to: [PX - 190, HY + 215], bend: 0.5, hand: "open", fa: -2.6 }, sh), R: bl(rest(PX, 1), { to: [PX + 190, HY + 215], bend: 0.5, hand: "open", fa: -0.5 }, sh) });
  scene(cam(f, f0, PX + 40, HY + 40, 1.46, 0.05, 30), f, { P: q, ufo: false });
};
// ---------- board: the beam takes him up ----------
const UB = { x: -250, y: -330, k: 1.1 };
const shotBoard = (f) => {
  const f0 = BT.board[0], u = ramp(f, f0, L0("P7") - 1), up = easeIn(u);
  const q = pose(f, "P", { face: 0, faceY: -10, tilt: Math.sin(f * 0.8) * 0.05, look: [0, -0.9], hop: -up * 620, mute: true, eyeR: 1.15, browL: [1.2, 0, 0.8], rest: { w: 28, open: 0.6, smile: 0.7 },
    L: { to: [PX - 165, HY - 150 - up * 620], bend: -1, hand: "open", fa: -1.9 }, R: { to: [PX + 165, HY - 150 - up * 620], bend: -1, hand: "open", fa: -1.2 } });
  scene(cam(f, f0, -110, 240, 0.86, 0.02, 14), f, { P: q, noShadowP: true, ufo: { ...UB, beam: 1, beamLen: 1150, still: true }, ash: { k: 1, smoke: 0.6 }, glow: [PX, 1.2, 380, "#aaffee"] });
};
// ---------- dome: "¡A Benidorm!" ----------
const shades = (x, y, s) => withT(x, y, 0, s, s, () => { [-1, 1].forEach((sd) => { rr(sd * 44 - 36, -22, 72, 46, [10, 10, 22, 22]); fill("#0b0b12"); rr(sd * 44 - 36, -22, 72, 46, [10, 10, 22, 22]); stroke(K, 6); line(sd * 44 - 22, -10, sd * 44 - 4, -10, alpha("#ffffff", 0.75), 5); }); line(-10, -8, 10, -8, K, 8); line(-80, -8, -118, -16, K, 7); line(80, -8, 118, -16, K, 7); });
const shotDome = (f) => {
  const f0 = L0("P7") - 1, k = 1.55, ux = 0, uy = -330 + Math.sin(f * 0.9) * 6, s2 = 0.8, bobx = Math.sin(f * 1.1) * 5;
  const q = { ...pose(f, "P", { face: 0.2, tilt: -0.05, rest: { w: 30, open: 0.25, smile: 0.9, keep: true }, browL: [1.3, -0.1, 0.9], noBlink: true, s: s2 }), x: ux + bobx, y: uy - 94, s: s2, legs: false, armL: undefined, armR: undefined };
  const c = cam(f, f0, ux, uy - 50, 1.45, 0.08, 18);
  E.camera({ ...c, y: c.y - 3400 }, () => B.sky(f / 30, { moon: [-2000, 0] }), 0.12);        // high in the night sky: no horizon
  E.camera(c, () => { for (let i = 0; i < 18; i++) { const y = -1000 + hash(i * 3.1) * 1400, sp = 70 + hash(i) * 60, x = 900 - (((f - f0) * sp + hash(i * 7) * 2400) % 2400); line(x, y, x + 150 + sp, y, alpha("#ffffff", 0.3 + 0.3 * hash(i * 5)), 5); }
    B.ufo(ux + bobx, uy, k, { t: f / 30, tilt: -0.07, dome: () => { ctx.save(); ctx.scale(1 / k, 1 / k); ctx.translate(-(ux + bobx), -uy); figure(PACO, { ...q, pass: "body" }); shades(q.x + 0.2 * 26 * s2, q.y + 3 * s2, s2); ctx.restore(); } }); });
};
// ---------- fly: the saucer leaves ----------
const shotFly = (f) => {
  const f0 = BT.fly[0], d = f - f0, ant = ease(ramp(d, 0, 6)), go = ramp(d, 7, 12), gone = d >= 12;
  const x = UB.x - ant * 60 + easeIn(go) * 1700, y = UB.y + ant * 26 - easeIn(go) * 1000;
  scene(cam(f, f0, -110, 240, 0.86, 0.02, 20), f, { ufo: gone ? false : { x, y, k: 1.1, tilt: lerp(0, -0.53, ant), sx: 1 + go * 1.3 - ant * 0.1 * (1 - go), sy: 1 - go * 0.45 + ant * 0.06 * (1 - go), still: true }, ash: { k: 1, smoke: 0.5 },
    post: () => { if (d >= 9 && d < 20) { const a = 1 - ramp(d, 11, 20); ctx.beginPath(); ctx.moveTo(UB.x - 40, UB.y + 20); ctx.lineTo(UB.x + 560, UB.y - 330); ctx.strokeStyle = alpha("#eaffff", 0.75 * a); ctx.lineWidth = 26 * a + 2; ctx.lineCap = "round"; ctx.stroke(); }
      if (d >= 12) { const t = ramp(d, 12, 21); if (t < 1) B.sparkle(UB.x + 560, UB.y - 330, 90 * Math.sin(t * Math.PI), t * 0.7, "#ffffff", "#63e8ff"); } } });
};
// ---------- end: the heap, one antenna gives up ----------
const shotEnd = (f) => {
  const f0 = BT.end[0], d = f - f0, dr = d < 12 ? 0 : 1 - Math.cos((d - 12) * 0.5) * Math.exp(-(d - 12) / 6);
  scene(cam(f, f0, ZX - 60, B.GY - 150, 1.5, 0.07, TOTAL - f0), f, { ufo: false, ash: { k: 1, smoke: 0.8, droop: clamp(dr, 0, 1.25) },
    post: () => { if (d >= 14 && d < 26) { const u = (d - 14) / 12; B.puff(ZX + 150 + u * 40, B.groundY(ZX) - 190 + u * 150, 26 + u * 18, (1 - u) * 0.8, "#c9cbd8"); } } });
};

const CUTS = [["A", 0, shotA], ["B", L0("A1") - 1, shotB], ["C", L0("A2") - 2, shotC], ["D", L0("A3") - 2, shotD], ["I", L0("A3b") - 2, shotI], ["E", L0("P3") - 2, shotE], ["F", L0("A4") - 2, shotF], ["Press", wf("A4", "bot") + 5, shotPress],
  ["G", ZAP + 4, shotG], ["H", L0("P5") - 2, shotH], ["U", UCUT, shotU], ["H2", L0("P6") - 2, shotH2], ["Board", BT.board[0], shotBoard], ["Dome", L0("P7") - 1, shotDome], ["Fly", BT.fly[0], shotFly], ["End", BT.end[0], shotEnd]];
export const SHOTS = CUTS.map(([n, f]) => [n, f]);
export const drawFrame = (f) => {
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.fillStyle = "#151a5e"; ctx.fillRect(0, 0, W, H);
  let s = CUTS[0]; for (const c of CUTS) if (f >= c[1]) s = c; s[2](f);
};
