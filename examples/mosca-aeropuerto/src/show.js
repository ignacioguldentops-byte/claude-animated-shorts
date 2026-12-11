// The sketch "La mosca": staging of every shot. Frames at 30 fps; the dialogue times come from timeline.json.
import TL from "./timeline.json";
import * as E from "./eng.js";
import { ctx, INK, W, H, S, P, ell, rr, fill, stroke, fs, line, quad, withT, clipTo, lerp, clamp, ramp, ease, easeOut, outBack, key, alpha, dark, light, TAU, hash, rng } from "./eng.js";
import { figure, hand, visemes, mouthAt } from "./char.js";
import * as B from "./bg.js";
import * as C from "./cast.js";

export const TOTAL = TL.total;
const L = TL.lines, BT = TL.beats;
const VIS = Object.fromEntries(Object.entries(L).map(([k, v]) => [k, visemes(v.words)]));
const wf = (id, i) => Math.round(L[id].words[i].t * 30);          // frame at which word i of a line starts
const we = (id, i) => Math.round((L[id].words[i].t + L[id].words[i].d) * 30);
// mouth of a speaker: held on twos; null when silent
const say = (id, f) => { const t = (Math.floor(f / 2) * 2 + 1) / 30 - 0.06; return mouthAt(VIS[id], t); };   // the word marks run about 0.06 s ahead of the sound
const talk = (id, f, rest = {}) => { const m = say(id, f); return m ? { mouth: m, bob: m === "A" || m === "E" || m === "O" ? -3 : 0 } : rest; };
const blink = (f, seed = 0, every = 82) => { const k = (f + seed * 37) % every; return k < 2 ? 0.7 : k < 4 ? 1 : k < 6 ? 0.5 : 0; };
const breathe = (f, seed = 0) => Math.sin((f + seed * 11) / 14) * 2.2;
const SC = 1.45;                 // figure scale in the room
const stand = (x, extra = {}) => ({ x, y: 16, s: SC, legs: true, ...extra });
// camera with a tiny settle at the start of a shot and a slow push
const cam = (f, f0, x, y, z, push = 0.04, len = 60) => { const k = 1 - easeOut(ramp(f, f0, f0 + 5)); return { x, y: y + k * 6, z: z * (1 - k * 0.035) * (1 + push * ramp(f, f0, f0 + len)) }; };
const shake = (f, f0, amp = 14, len = 9) => { const k = 1 - ramp(f, f0, f0 + len); return f >= f0 && k > 0 ? [Math.sin(f * 2.9) * amp * k, Math.cos(f * 3.7) * amp * k] : [0, 0]; };

// ---------- gag props ----------
const reticle = (x, y, r, t, col = "#e63946") => { withT(x, y, t * 1.2, 1, 1, () => { ell(0, 0, r, r); stroke(col, r * 0.08); ell(0, 0, r * 0.55, r * 0.55); stroke(col, r * 0.06); for (let i = 0; i < 4; i++) { const a = i * TAU / 4; line(Math.cos(a) * r * 0.75, Math.sin(a) * r * 0.75, Math.cos(a) * r * 1.25, Math.sin(a) * r * 1.25, col, r * 0.08); } }); ell(x, y, r * 0.07, r * 0.07); fill(col); };
const drops = (x, y, t, n = 9, col = "#f7e45c", spread = 1, k = 1) => { for (let i = 0; i < n; i++) { const a = -Math.PI * (0.12 + 0.76 * hash(i * 3.1)), v = (120 + hash(i * 7.7) * 170) * spread, px = x + Math.cos(a) * v * t, py = y + Math.sin(a) * v * t + 330 * t * t; withT(px, py, Math.atan2(Math.sin(a) * v + 660 * t, Math.cos(a) * v) - Math.PI / 2, k, k, () => { S([[0, -10], [6, 2], [0, 8], [-6, 2]], true, 0.7); fs(col, 2.5); }); } };
const note = (x, y, k, col = "#1d1420") => withT(x, y, -0.2, k, k, () => { ell(0, 0, 11, 8, -0.4); fill(col); line(9, -2, 9, -40, col, 4.5); quad([9, -40], [26, -34], [22, -18]); stroke(col, 4.5); });
const puff = (x, y, r, a = 1) => { ctx.globalAlpha = a; [[0, 0, 1], [-0.7, 0.2, 0.7], [0.7, 0.25, 0.75], [0.1, -0.5, 0.7]].forEach(([dx, dy, k]) => { ell(x + dx * r, y + dy * r, r * k, r * k * 0.85); fill("#f4f1ea"); }); [[0, 0, 1], [-0.7, 0.2, 0.7], [0.7, 0.25, 0.75], [0.1, -0.5, 0.7]].forEach(([dx, dy, k]) => { ell(x + dx * r, y + dy * r, r * k, r * k * 0.85, 0, Math.PI * 0.9, TAU * 0.98); stroke(alpha("#8a8f99", 0.9), 4); }); ctx.globalAlpha = 1; };
const suitcase = (x, y, k = 1, tilt = 0) => withT(x, y, tilt, k, k, () => { line(-30, -150, -30, -260, "#8a8f99", 8); line(30, -150, 30, -260, "#8a8f99", 8); rr(-40, -272, 80, 18, 8); fs("#5a6675", 5); rr(-70, -160, 140, 160, 22); fs("#14b8a6", 6.5); rr(30, -160, 40, 160, 16); fill(alpha("#0b5f58", 0.3)); rr(-70, -160, 140, 160, 22); stroke(INK, 6.5); for (let i = -1; i <= 1; i++) line(i * 34, -140, i * 34, -20, alpha("#0b5f58", 0.55), 5); rr(-28, -110, 56, 40, 8); fs("#ffd400", 4.5); ell(-44, 6, 14, 14); fs("#2b2230", 5); ell(44, 6, 14, 14); fs("#2b2230", 5); });
// clipboard with a falling chart; t 0..1 draws the line
const clipboard = (t = 1) => { rr(-78, -104, 156, 208, 14); fs("#b5773b", 6); rr(-66, -90, 132, 184, 8); fs("#ffffff", 4.5); rr(-28, -118, 56, 28, 8); fs("#c9d3de", 5);
  line(-50, 70, 54, 70, INK, 4); line(-50, 70, -50, -60, INK, 4); const pts = [[-50, -52], [-24, -44], [-4, -6], [18, 30], [50, 56]], n = Math.max(2, Math.ceil(t * pts.length)); S(pts.slice(0, n), false, 0.4); stroke("#e63946", 7); if (t >= 1) { P([[50, 56], [34, 52], [46, 40]]); fs("#e63946", 3); }
  ctx.fillStyle = "#e63946"; ctx.font = "900 34px Inter, sans-serif"; ctx.textAlign = "center"; ctx.textBaseline = "middle"; if (t > 0.6) ctx.fillText("−80%", 14, -62); };
const postcard = () => { rr(-96, -66, 192, 132, 10); fs("#ffffff", 5.5); clipTo(() => rr(-86, -56, 172, 112, 6), () => { ctx.fillStyle = E.vgrad(-56, 56, [[0, "#5ab8ff"], [1, "#d8f1ff"]]); ctx.fillRect(-90, -60, 180, 80); rr(-90, 14, 180, 50, 0); fill("#63c267");
  for (let i = 0; i < 9; i++) { const x = -78 + i * 20; line(x, 44, x, 26, "#2f8f46", 3); ell(x, 22, 6.5, 8); fill(["#e63946", "#ffd400", "#ff7ab8"][i % 3]); }
  P([[20, 20], [34, -30], [56, -30], [70, 20]]); fs("#b5773b", 3.5); P([[30, -30], [45, -46], [60, -30]]); fs("#8f1f4a", 3.5); withT(45, -30, 0.5, 1, 1, () => { for (let i = 0; i < 4; i++) { ctx.rotate(TAU / 4); rr(-4, -44, 8, 44, 2); fs("#fff7e6", 2.5); } }); });
  rr(-86, -56, 172, 112, 6); stroke(INK, 3.5); };
const starEyes = (x, y, r, t) => { B.sparkle(x, y, r, t, "#ffd400"); };

// ---------- the room, drawn through a camera ----------
const roomA = (c, f, fn, o = {}) => E.camera(c, () => { B.wallA(o); B.floor(-1500, 1500, c.x * 0.4); fn(); });
const roomB = (c, f, fn, o = {}) => E.camera(c, () => { B.wallB({ t: f, ...o }); B.floor(-1500, 1500, c.x * 0.4); fn(); });
// the rim of a urinal in the foreground (wall point of view)
const rimFG = (x, y = 660, k = 1) => withT(x, y, 0, k, k, () => {
  const shape = (w, top, r) => { ctx.beginPath(); ctx.moveTo(-w, 1200); ctx.lineTo(-w, top + r); ctx.quadraticCurveTo(-w, top, -w + r, top); ctx.lineTo(w - r, top); ctx.quadraticCurveTo(w, top, w, top + r); ctx.lineTo(w, 1200); ctx.closePath(); };
  rr(-13, -96, 26, 80, 6); fs("#c9d3de", 5); rr(-46, -140, 92, 54, 14); fs("#dfe6ee", 5.5); ell(0, -113, 14, 14); fs("#aab6c4", 4.5); ell(-4, -117, 4.5, 4.5); fill(alpha("#ffffff", 0.85));
  shape(190, -30, 96); fill("#ffffff"); clipTo(() => shape(190, -30, 96), () => { rr(112, -40, 90, 1300, 0); fill(alpha("#b9cde0", 0.6)); quad([-190, 30], [0, -8], [190, 30]); stroke(alpha("#b9cde0", 0.5), 5); });
  shape(190, -30, 96); stroke(INK, 8); quad([-150, 40], [-158, 200], [-150, 420]); stroke(alpha("#b9cde0", 0.75), 7);
});
const divFG = (x, y = 300) => { rr(x - 22, y, 44, 1400, 10); fs("#ff8a3d", 7); rr(x - 22, y, 16, 1400, 6); fill(alpha("#ffffff", 0.3)); };

// ---------- expressions ----------
const ANGRY = { brow: [-0.5, -0.45], mood: -0.7, wide: 0.15 };
const SMUG = { brow: [0.08, 0.15], lid: 0.5, mood: 0.55 };
const AIM = { brow: [-0.42, -0.62], lid: 0.42, lidTilt: -0.7, squint: 0.35, mood: -0.15, look: [0, 0.95] };

const dira = (f, q) => figure(C.DIRA, { ...q, lid: Math.max(q.lid ?? 0, blink(f, 1)) });
const jos = (f, q) => figure(C.JOS, { ...q, lid: Math.max(q.lid ?? 0, blink(f, 2, 96)) });

// ================= shots =================
const shots = [];
const add = (f0, f1, draw) => shots.push({ f0, f1, draw });

// --- 1. the director shouts at the fly (L1) ---
const mosca0 = wf("L1", 3), todos0 = wf("L1", 5);
add(0, mosca0 + 2, (f) => {
  const c = cam(f, 0, -150, 150, 1.5, 0.1, mosca0); const sh = shake(f, 2, 10, 8); c.x += sh[0]; c.y += sh[1];
  roomA(c, f, () => {
    B.puddle(90, 700, 0.9, 4);
    const pt = key(f, [[0, [150, 120]], [4, [196, 262]]], 5);
    dira(f, { ...stand(-250), face: 0.5, ...ANGRY, look: [0.7, 0.5], vein: true, tilt: 0.06 + Math.sin(f / 3) * 0.012, ...talk("L1", f, { mouth: "G" }), armR: { to: pt, pose: "point", front: true, bend: -0.12 }, armL: { to: [-128, 196], pose: "fist", bend: 0.5 }, hy: breathe(f) });
  });
});
// insert: the fly
add(mosca0 + 2, todos0, (f) => {
  const f0 = mosca0 + 2, z = lerp(5.5, 8.2, easeOut(ramp(f, f0, f0 + 7)));
  E.camera({ x: -22, y: 356, z }, () => { B.wallA(); });
  B.sparkle(790, 620, 46, (f - f0) / 9, "#fff6a8"); B.sparkle(250, 1250, 34, (f - f0) / 7 + 0.4, "#fff6a8");
});
// whip along the row, landing on Jos
add(todos0, L.L2.f0 - 1, (f) => {
  const u = ease(ramp(f, todos0, todos0 + 15)), x = lerp(-640, 520, u), blur = u > 0.04 && u < 0.96;
  const draw = (dx, a) => { ctx.globalAlpha = a; roomA({ x: x + dx, y: 190, z: 1.42 }, f, () => { B.mop(692, 566, 0, 1.25); B.puddle(90, 700, 0.9, 4);
      dira(f, { ...stand(-250), face: 0.5, ...ANGRY, look: [0.7, 0.5], vein: true, ...talk("L1", f, { mouth: "G" }), armR: { to: [196, 262], pose: "point", front: true, bend: -0.12 }, armL: { to: [-128, 196], pose: "fist", bend: 0.5 } }); jos(f, { ...stand(540), face: -0.45, ...SMUG, look: [-0.6, 0], armR: { to: [104, 150], pose: "grip", front: true, bend: 0.3 }, armL: { to: [-116, 250], pose: "relaxed" }, hy: breathe(f, 3) }); }); ctx.globalAlpha = 1; };
  if (blur) { const v = (ease(ramp(f + 1, todos0, todos0 + 15)) - ease(ramp(f - 1, todos0, todos0 + 15))) * 580; draw(-v, 1); draw(-v * 0.5, 0.5); draw(v * 0.5, 0.34); draw(0, 0.4); } else draw(0, 1);
});
// --- 2. Jos, calm (L2) ---
const uno0 = wf("L2", 3), por0 = wf("L2", 4), uno1 = wf("L2", 5);
add(L.L2.f0 - 1, L.L3.f0 - 2, (f) => {
  const f0 = L.L2.f0 - 1, c = cam(f, f0, 505, 150, 1.62, 0.07, 70);
  roomA(c, f, () => {
    B.mop(692, 566, 0, 1.25);
    const tap = f >= uno0 ? key(f, [[uno0, [-150, 40]], [uno0 + 3, [-150, 64]], [por0, [-120, 30]], [por0 + 3, [-120, 56]], [uno1, [-90, 22]], [uno1 + 3, [-90, 50]]], 3, 0) : [-120, 250];
    jos(f, { ...stand(540), face: -0.4, ...SMUG, look: f >= uno0 ? [-0.3, -0.1] : [-0.7, 0], tilt: key(f, [[f0, -0.02], [uno0, 0.05]], 6), ...talk("L2", f, { mouth: "M", mood: 0.6, smirk: true }),
      armR: { to: [104, 150], pose: "grip", front: true, bend: 0.3 }, armL: f >= uno0 ? { to: tap, pose: "point", front: true, bend: 0.3 } : { to: [-116, 250], pose: "relaxed" }, hy: breathe(f, 3) });
  });
});
// --- 3. "I asked for clean toilets!" (L3) then the floor ---
const mira0 = wf("L3", 4);
add(L.L3.f0 - 2, mira0 - 1, (f) => {
  const f0 = L.L3.f0 - 2, c = cam(f, f0, -250, 110, 1.75, 0.08, 40); const sh = shake(f, f0 + 2, 8, 7); c.x += sh[0]; c.y += sh[1];
  roomA(c, f, () => {
    const up = key(f, [[f0, 0], [f0 + 3, 1]], 4);
    dira(f, { ...stand(-250), face: 0.35, ...ANGRY, look: [0.8, 0], vein: true, tilt: Math.sin(f / 2.5) * 0.02, ...talk("L3", f, { mouth: "G" }), sweat: 0,
      armR: { to: [lerp(110, 190, up), lerp(200, -50, up) + Math.sin(f / 2) * 7], pose: "open", front: true, bend: 0.45 }, armL: { to: [lerp(-110, -190, up), lerp(200, -50, up) + Math.cos(f / 2) * 7], pose: "open", front: true, bend: 0.45 }, hy: breathe(f) });
  });
});
add(mira0 - 1, L.L4.f0 - 1, (f) => {
  const f0 = mira0 - 1, u = easeOut(ramp(f, f0, f0 + 8)), c = { x: lerp(-250, -60, u), y: lerp(200, 950, u), z: 1.25 };
  roomA(c, f, () => {
    B.puddle(-420, 760, 1.5, 2); B.puddle(60, 880, 1.9, 5); B.puddle(300, 690, 0.9, 7); B.puddle(-150, 1010, 1.3, 9); B.puddle(420, 1060, 1.7, 11);
    B.wetSign(250, 960, 1.5); B.mopBucket(-390, 1030, 1.35);
    dira(f, { ...stand(-250), face: 0.35, ...ANGRY, look: [0.3, 0.9], ...talk("L3", f, { mouth: "G" }), armR: { to: [150, 290], pose: "point", front: true, bend: -0.2 }, armL: { to: [-128, 196], pose: "fist", bend: 0.5 } });
    // drips from the urinals to the floor
    for (let i = 0; i < 3; i++) { const t = ((f + i * 9) % 22) / 22; ell(-330 + i * 320, 500 + t * 110, 5, 8); fs("#f7e45c", 2.5); }
  });
});
// --- 4. "Wait... and watch." (L4) ---
const ymira = wf("L4", 1);
add(L.L4.f0 - 1, BT.enter.f[0], (f) => {
  const f0 = L.L4.f0 - 1, c = cam(f, f0, 480, 120, 1.62, 0.06, 36);
  roomA(c, f, () => {
    B.mop(692, 566, 0, 1.25);
    const up = key(f, [[f0, [-120, 250]], [f0 + 2, [-196, -36]], [ymira, [-150, 60]]], 5);
    jos(f, { ...stand(540), face: f >= ymira ? -0.75 : -0.3, brow: [0.05, 0.35], lid: 0.38, mood: 0.4, look: f >= ymira ? [-1, 0] : [-0.2, 0], tilt: f >= ymira ? -0.06 : 0.03, ...talk("L4", f, { mouth: "M", mood: 0.5, smirk: true }),
      armR: { to: [104, 150], pose: "grip", front: true, bend: 0.3 }, armL: { to: up, pose: "point", front: true, bend: f >= ymira ? 0.25 : 0.42, rot: f >= ymira ? -1.4 : 0 }, hy: breathe(f, 3) });
  });
});
// --- 5. the traveller walks in (wall point of view) ---
const via = (f, q) => figure(C.VIA, { ...q, lid: Math.max(q.lid ?? 0, blink(f, 5, 70)) });
add(BT.enter.f[0], L.L5.f0 - 1, (f) => {
  const f0 = BT.enter.f[0], f1 = L.L5.f0 - 1, u = ramp(f, f0, f1 - 8), ue = ease(u), x = lerp(-900, 0, ue), s = lerp(1.15, 1.75, ue), walking = u < 1;
  const c = { x: lerp(-260, 0, ue), y: lerp(-40, -70, ue), z: lerp(1.0, 1.18, ue) };
  roomB(c, f, () => {
    suitcase(x - 250 * (s / 1.45), 640 + (s - 1.15) * 130, s * 0.85, walking ? Math.sin(f / 2) * 0.03 : 0);
    via(f, { x, y: 16 - (s - 1.45) * 300 + (walking ? Math.abs(Math.sin(f / 2.4)) * -14 : 0), s, legs: true, walk: walking ? f / 2.4 : 0, face: walking ? 0.5 : 0, eyes: walking ? "happy" : undefined, brow: [0.1, 0.3], mouth: walking ? "U" : "M", mood: 0.5, look: [0, 0.3],
      armL: { to: [-150, 230 + Math.sin(f / 2.4) * 16], pose: "grip" }, armR: { to: [96 + Math.sin(f / 2.4) * 22, 250], pose: "relaxed" }, tilt: walking ? Math.sin(f / 2.4) * 0.04 : 0 });
    if (walking) for (let i = 0; i < 2; i++) { const t = ((f - f0 + i * 11) % 22) / 22; ctx.globalAlpha = 1 - t; note(x + 150 + t * 60 + i * 40, -170 - t * 120 - i * 30, 1.5 + i * 0.3, i ? "#e63946" : "#2d5be3"); ctx.globalAlpha = 1; }
  });
  E.camera(c, () => { divFG(-330); divFG(330); rimFG(0, 440, 1.45); });
});
// --- 6. "Got you..." (L5): the face locks on ---
add(L.L5.f0 - 1, BT.aim.f[0] + 4, (f) => {
  const f0 = L.L5.f0 - 1, c = cam(f, f0, 0, -60, 1.42, 0.1, 24), lock = easeOut(ramp(f, f0, f0 + 6));
  roomB(c, f, () => {
    via(f, { x: 0, y: 16 - 0.3 * 300, s: 1.75, face: 0, brow: [lerp(0.1, -0.42, lock), lerp(0.3, -0.62, lock)], lid: lerp(0, 0.42, lock), lidTilt: -0.7 * lock, squint: 0.35 * lock, look: [0, 0.95], mood: lerp(0.4, -0.1, lock), ...talk("L5", f, { mouth: "M", smirk: lock > 0.5 }), sweat: f > f0 + 8 ? (f - f0) / 30 : 0, tilt: -0.03 * lock,
      armL: { to: [-46, 300], pose: "fist" }, armR: { to: [46, 300], pose: "fist" } });
  });
  E.camera(c, () => { divFG(-330); divFG(330); rimFG(0, 440, 1.45); });
});
// --- 7. the target: reticle on the fly, then the hit ---
add(BT.aim.f[0] + 4, L.L6.f0 - 2, (f) => {
  const f0 = BT.aim.f[0] + 4, f1 = L.L6.f0 - 2, hit = f0 + 15, z = lerp(5.2, 6.2, ease(ramp(f, f0, f1))); const sh = shake(f, hit, 5, 8);
  E.camera({ x: -22 + sh[0] / 5, y: 352 + sh[1] / 5, z }, () => {
    B.wallA({ wet: f >= hit });
    const k = easeOut(ramp(f, f0, hit - 3)), wob = (1 - k) * 34;
    if (f < hit + 6) reticle(-20 + Math.sin(f * 1.3) * wob, 356 + Math.cos(f * 1.7) * wob, lerp(58, 24, k), (f - f0) / 20, f >= hit - 3 && (f % 4 < 2) ? "#ffd400" : "#e63946");
    if (f >= hit) { // the stream comes from above the frame
      const t = ramp(f, hit, hit + 5); quad([-34, 356 - 300], [-30, 356 - 150], [-20, 356]); stroke(alpha("#f7e45c", 0.95), 7); quad([-34, 356 - 300], [-30, 356 - 150], [-20, 356]); stroke(alpha("#fff9b0", 0.9), 2.5);
      drops(-20, 356, ((f - hit) % 9) / 9 * 0.3 + 0.03, 7, "#f7e45c", 0.22, 0.3);
      B.sparkle(26, 300, 8, (f - hit) / 8, "#ffffff");
    }
  });
});
// --- 8. the director whispers (L6) ---
add(L.L6.f0 - 2, L.L7.f0 - 2, (f) => {
  const f0 = L.L6.f0 - 2, c = cam(f, f0, -830, 110, 1.3, 0.05, 30);
  roomB(c, f, () => {
    jos(f, { ...stand(-630), face: 0.5, ...SMUG, look: [0.9, 0.1], mouth: "M", smirk: true, armR: { to: [116, 250], pose: "relaxed" }, armL: { to: [-110, 250], pose: "relaxed" }, hy: breathe(f, 3) });
    dira(f, { ...stand(-1010, { y: 70 }), face: 0.6, brow: { l: [0.35, 0.5], r: [-0.2, 0.2] }, wide: 0.55, eyes: "white", look: [0.9, 0.1], mood: -0.3, ...talk("L6", f, { mouth: "S" }), lean: 26, tilt: 0.08,
      armL: { to: [-84, 100], pose: "flat", front: true, bend: 0.55, rot: 0.2 }, armR: { to: [96, 206], pose: "point", front: true, bend: -0.2, rot: 1.5 }, hy: breathe(f) });
  });
});
// --- 9. "You'll see: no man sees a fly there... and doesn't aim." (L7) ---
const ning0 = wf("L7", 1), yno0 = wf("L7", 7), apunta0 = wf("L7", 10);
add(L.L7.f0 - 2, BT.row.f[0], (f) => {
  const f0 = L.L7.f0 - 2, c = cam(f, f0, -770, 90, 1.6, 0.08, 95);
  roomB(c, f, () => {
    const aim = f >= yno0;
    const hl = key(f, [[f0, [-110, 250]], [f0 + 2, [-196, -36]], [ning0 + 4, [-170, 110]], [yno0, [-130, 30]], [apunta0, [-142, 36]]], 5);
    jos(f, { ...stand(-720), face: aim ? -0.25 : 0.15, brow: aim ? { l: [-0.4, -0.5], r: [0.15, 0.4] } : [0.08, 0.3], lid: aim ? 0 : 0.4, lidL: aim ? 1 : undefined, lidR: aim ? 0.25 : undefined, mood: 0.45, look: aim ? [-0.8, 0.1] : [0.1, 0], tilt: aim ? -0.07 : 0.03, ...talk("L7", f, { mouth: "M", mood: 0.6, smirk: true }),
      armL: { to: hl, pose: aim ? "point" : f < ning0 + 4 ? "point" : "open", front: true, bend: aim ? 0.22 : 0.42, rot: aim ? -1.45 : undefined }, armR: { to: [116, 250], pose: "relaxed" }, hy: breathe(f, 3) + (f >= apunta0 && f < apunta0 + 4 ? -8 : 0) });
    if (f >= apunta0 + 2 && f < apunta0 + 12) { const t = (f - apunta0 - 2) / 10; B.sparkle(-720 - 322, 60, 30 * (1 - t * 0.5), t, "#ffd400"); }
  });
});
// --- 10. the row: everybody aims ---
const ROW = [C.SUIT, C.OLD, C.VIA, C.KID, C.BEARD];
add(BT.row.f[0], L.L8.f0 - 1, (f) => {
  const f0 = BT.row.f[0], f1 = L.L8.f0 - 1, u = ramp(f, f0, f1), c = { x: lerp(-520, 520, ease(u)), y: -70, z: 1.2 };
  roomB(c, f, () => {
    for (let i = 0; i < 9; i++) B.sparkle(-800 + i * 200 + (i % 2) * 60, 700 + (i % 3) * 110, 30, ((f + i * 5) % 20) / 20, "#ffffff");
    ROW.forEach((ch, i) => { const x = -760 + i * 380, on = ramp(f, f0 + i * 2, f0 + i * 2 + 5);
      figure(ch, { x, y: 16 - 0.1 * 300, s: 1.55, face: 0, ...AIM, lid: 0.42 * on, squint: 0.35 * on, brow: [-0.42 * on, -0.62 * on], mouth: i % 2 ? "M" : "G", sweat: i === 1 || i === 3 ? (f + i * 7) / 24 : 0, tilt: Math.sin(f / 5 + i) * 0.02, armL: { to: [-46, 300], pose: "fist" }, armR: { to: [46, 300], pose: "fist" }, hy: breathe(f, i) }); });
  });
  E.camera(c, () => { for (let i = 0; i <= 5; i++) divFG(-950 + i * 380, 280); for (let i = 0; i < 5; i++) rimFG(-760 + i * 380, 440, 1.25); });
});
// --- 11. "Eighty per cent less splashing!" (L8) ---
const quiero0 = wf("L8", 7);
add(L.L8.f0 - 1, quiero0 - 2, (f) => {
  const f0 = L.L8.f0 - 1, c = cam(f, f0, -250, 150, 1.6, 0.08, 70);
  roomA(c, f, () => {
    for (let i = 0; i < 5; i++) B.sparkle(-560 + i * 150, 690 + (i % 2) * 50, 30, ((f + i * 6) % 20) / 20);
    const pop = outBack(ramp(f, f0, f0 + 7));
    dira(f, { ...stand(-250), face: 0.1, brow: [0.25, 0.75], wide: 0.6, eyes: "white", look: [0.45, 0.75], mood: 0.8, ...talk("L8", f, { mouth: "D" }), tilt: Math.sin(f / 4) * 0.02,
      armL: { to: [-126, 200], pose: "fist", bend: 0.5 }, armR: { to: [92, lerp(330, 196, pop)], pose: "grip", front: true, bend: -0.45, rot: 0.2, under: (to, ang) => withT(to[0] + 40, to[1] - 92, 0.1, 0.95, 0.95, () => clipboard(ramp(f, f0 + 6, f0 + 26))) }, hy: breathe(f) });
  });
});
add(quiero0 - 2, BT.runway.f[0], (f) => {
  const f0 = quiero0 - 2, c = cam(f, f0, -250, 70, 1.72, 0.12, 34); const sh = shake(f, f0 + 1, 9, 8); c.x += sh[0]; c.y += sh[1];
  roomA(c, f, () => {
    const up = outBack(ramp(f, f0, f0 + 6));
    dira(f, { ...stand(-250), face: 0, brow: [0.3, 0.9], eyes: "happy", mood: 0.9, ...talk("L8", f, { mouth: "D" }), tilt: Math.sin(f / 2.2) * 0.035,
      armL: { to: [lerp(-126, -150, up), lerp(200, -70, up) + Math.sin(f / 1.7) * 9], pose: "open", front: true, bend: 0.4 }, armR: { to: [lerp(110, 150, up), lerp(200, -70, up) + Math.cos(f / 1.7) * 9], pose: "open", front: true, bend: 0.4 }, hy: breathe(f) - 6 * up });
    for (let i = 0; i < 6; i++) starEyes(-250 + Math.cos(i * 1.05 + f / 9) * 330, -30 + Math.sin(i * 1.05 + f / 9) * 300, 22, ((f + i * 4) % 16) / 16);
  });
});
// --- 12. the runway with the giant fly ---
const planeAt = (u) => ({ y: lerp(1500, 300, u), k: lerp(1.5, 0.62, u), alt: lerp(260, 0, u) });
const runwayShot = (f, f0, f1, land) => {
  const u = land ? 1 : ease(ramp(f, f0, f1)) * 0.82, td = land ? f0 : 9999, p = planeAt(land ? lerp(0.82, 1, easeOut(ramp(f, f0 - 6, f0))) : u);
  const sh = shake(f, td, 22, 12), roll = land ? ramp(f, f0, f1) : 0, c = { x: sh[0], y: lerp(330, 250, land ? 1 : u) + sh[1], z: lerp(0.62, 0.8, land ? 1 : u) };
  E.camera(c, () => {
    B.runway({ t: f, skid: land ? ramp(f, f0, f0 + 5) : 0 });
    const py = p.y - roll * 250, pk = p.k * (1 - roll * 0.3);
    // shadow on the ground, then the aircraft
    withT(p.alt * 0.45, py + 40 * pk, 0, pk, pk * 0.5, () => { const a = lerp(0.34, 0.16, clamp(p.alt / 260)); ell(0, 16, 44, 276); fill(alpha("#15131a", a)); P([[-30, -40], [-330, 110], [-330, 150], [-30, 70]]); fill(alpha("#15131a", a)); P([[30, -40], [330, 110], [330, 150], [30, 70]]); fill(alpha("#15131a", a)); P([[-20, 200], [-120, 262], [-120, 286], [120, 286], [120, 262], [20, 200]]); fill(alpha("#15131a", a)); });
    if (land) for (let i = 0; i < 6; i++) { const t = ramp(f, f0 + i, f0 + i + 16); if (t > 0 && t < 1) puff((i % 2 ? 1 : -1) * (80 + i * 24) + (i % 2 ? 1 : -1) * t * 90, 300 + i * 12 - t * 60, 46 + t * 50, 1 - t); }
    withT(0, py - p.alt, land ? Math.sin(roll * 9) * 0.02 * (1 - roll) : Math.sin(f / 6) * 0.03, pk, pk * 0.62, () => B.planeTop());
  });
};
add(BT.runway.f[0], L.L9.f0 - 1, (f) => runwayShot(f, BT.runway.f[0], BT.land.f[0] + 6, false));
// --- 13. the pilot (L9) ---
add(L.L9.f0 - 1, BT.land.f[0] + 3, (f) => {
  const f0 = L.L9.f0 - 1, c = cam(f, f0, 0, -30, 1.25, 0.14, 22), lock = easeOut(ramp(f, f0, f0 + 5));
  E.camera(c, () => {
    B.cockpit();
    figure(C.PIL, { x: 0, y: -40, s: 1.9, face: 0, brow: [-0.42 * lock, -0.62 * lock], lid: 0.42 * lock, lidTilt: -0.7 * lock, squint: 0.3 * lock, look: [0, 0.95], mood: -0.1, ...talk("L9", f, { mouth: "M", smirk: true }), sweat: (f - f0) / 26, tilt: Math.sin(f / 3) * 0.012,
      armL: { to: [-120, 300], pose: "grip", front: true }, armR: { to: [120, 300], pose: "grip", front: true }, hy: Math.sin(f * 1.9) * 2 });
    B.cockpitFront(false);
  });
});
// --- 14. touchdown on the fly ---
add(BT.land.f[0] + 3, L.L10.f0 - 2, (f) => runwayShot(f, BT.land.f[0] + 9, L.L10.f0 - 2, true));
// --- 15. Jos to the camera (L10) ---
const amst0 = wf("L10", 7), lo2 = wf("L10", 10), todavia0 = wf("L10", 13);
add(L.L10.f0 - 2, TOTAL, (f) => {
  const f0 = L.L10.f0 - 2, c = cam(f, f0, 400, 20, 1.7, 0.07, 150);
  roomB(c, f, () => {
    const card = f >= amst0 - 3 && f < lo2 - 2, up = outBack(ramp(f, amst0 - 3, amst0 + 4)) * (1 - ease(ramp(f, lo2 - 8, lo2 - 2)));
    const shrug = f >= lo2 ? outBack(ramp(f, todavia0 - 2, todavia0 + 5)) : 0;
    jos(f, { ...stand(400), face: f >= lo2 && f < todavia0 ? 0.55 : 0, brow: f >= todavia0 ? [0.3, 0.7] : f >= lo2 ? { l: [0.1, 0.2], r: [0.3, 0.6] } : [0.1, 0.3], lid: f >= todavia0 ? 0.15 : 0.35, mood: 0.5, look: f >= lo2 && f < todavia0 ? [0.9, -0.5] : [0, 0], tilt: f >= todavia0 ? 0.07 : 0.0, ...talk("L10", f, { mouth: "M", mood: 0.7, smirk: true }),
      armR: card ? { to: [112, lerp(470, 236, up)], pose: "grip", front: true, bend: 0.3, hold: (to) => withT(to[0] - 84, to[1] - 30, -0.05, 1.15, 1.15, postcard) } : { to: [lerp(116, 190, shrug), lerp(250, 96, shrug)], pose: shrug > 0.3 ? "open" : "relaxed", front: shrug > 0.3, bend: lerp(0.28, 0.5, shrug), rot: shrug > 0.3 ? 0.9 : undefined },
      armL: { to: [lerp(-116, -190, shrug), lerp(250, 96, shrug)], pose: shrug > 0.3 ? "open" : "relaxed", front: shrug > 0.3, bend: lerp(0.28, 0.5, shrug), rot: shrug > 0.3 ? -0.9 : undefined }, hy: breathe(f, 3) - shrug * 7 });
  }, { });
});

export const drawFrame = (f) => {
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.globalCompositeOperation = "source-over"; ctx.fillStyle = "#1d1420"; ctx.fillRect(0, 0, W, H);
  const sh = shots.find((s) => f >= s.f0 && f < s.f1) || shots[shots.length - 1];
  sh.draw(f);
};
export const SHOTS = shots.map((s) => [s.f0, s.f1]);
