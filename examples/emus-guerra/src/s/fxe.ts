// The emus of "La guerra de los emús": our own doodle design (side view, facing right; the card is mirrored for the other way).
// A big shaggy dark-brown body with a feather fringe, a long blue neck, a small head with big cartoon eyes and a flat beak,
// long scaly legs with three toes. Poses: run / walk / stand / peck (eating) / alarm (the lookout shouting) / hop.
// Design space EW x EH units, soles at y = 975; about 1.9 m tall.
import { Pen, P2, INK, curve, ellPts, mix, shade } from "./toon";
export const EW = 800, EH = 1000;
export const ESU = 1.95 / 1000;           // metres per unit
export type EmuMode = "run" | "walk" | "stand" | "peck" | "alarm" | "hop" | "sit";
export type EmuExpr = "norm" | "happy" | "angry" | "shock" | "smug" | "chew";
export type EmuPose = {
  mode?: EmuMode; phase?: number; expr?: EmuExpr; open?: number;   // open: beak opening 0..1
  wheat?: boolean;          // an ear of wheat sticking out of the beak
  plume?: boolean;          // the lookout: a black crest and a darker, bigger body
  flap?: number;            // little wings up 0..1
  blink?: number; look?: number; // eyelid 0..1; pupils left/right -1..1
  sweat?: boolean; bulge?: number; // cheeks full of wheat
  medal?: boolean;
  hat?: boolean;            // a soldier's slouch hat (the major's dream)
};
const R = (d: number) => (d * Math.PI) / 180;
const hsh = (k: number) => { const v = Math.sin(k * 91.7 + 13.3) * 43758.5453; return v - Math.floor(v); };
const add = (a: P2, b: P2): P2 => [a[0] + b[0], a[1] + b[1]];
const rotA = (q: P2, a: number, c: P2): P2 => [c[0] + (q[0] - c[0]) * Math.cos(a) - (q[1] - c[1]) * Math.sin(a), c[1] + (q[0] - c[0]) * Math.sin(a) + (q[1] - c[1]) * Math.cos(a)];

/** a two-bone bird leg from hip H to foot F with the ankle bent backwards */
const legIK = (H: P2, F: P2, L1: number, L2: number): P2 => {
  const dx = F[0] - H[0], dy = F[1] - H[1], d = Math.min(Math.hypot(dx, dy), L1 + L2 - 1);
  const a = Math.acos((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d)), base = Math.atan2(dy, dx);
  const t = base + a;      // canvas y down: +a swings the joint towards -x (backwards) for a leg pointing down
  return [H[0] + L1 * Math.cos(t), H[1] + L1 * Math.sin(t)];
};

export const emu = (p: Pen, q: EmuPose = {}) => {
  const mode = q.mode ?? "stand", ph = q.phase ?? 0, ex = q.expr ?? "norm", lead = !!q.plume;
  const u = 1, sole = 975;
  const BODY = lead ? "#3e2c22" : "#5e4434", BODY_SH = lead ? "#231812" : "#3a281e", STREAK_L = lead ? "#6a5244" : "#8e6e54", STREAK_D = lead ? "#1a120c" : "#34241a";
  const NECK = "#4f93dc", NECK_SH = "#2f63a8", LEG = "#8c7c6c", LEG_SH = "#5e5248", BEAK = "#3c3a42";
  // ------------------------------------------------ body placement and lean
  const run = mode === "run", walk = mode === "walk", peck = mode === "peck", alarm = mode === "alarm", hop = mode === "hop", sit = mode === "sit";
  const bob = run ? 26 * Math.abs(Math.sin(ph)) : walk ? 10 * Math.abs(Math.sin(ph)) : peck ? 6 * Math.sin(ph * 2) : 0;
  const lean = run ? -14 : walk ? -6 : peck ? 10 : alarm ? -4 : hop ? -10 : 0;
  const by = (sit ? 720 : hop ? 360 : 420) - bob + (run ? 6 : 0);
  const C: P2 = [370, by], Hp: P2 = [395, by + 120];
  const rb = (pt: P2): P2 => rotA(pt, R(lean), C);
  // ------------------------------------------------ legs (drawn first: the far one darker)
  const L1 = 230, L2 = 250;
  const foot = (k: number): P2 => {
    if (sit) return [Hp[0] + (k ? 90 : 40), sole];
    if (hop) return [Hp[0] + (k ? -40 : 30), Hp[1] + 300];
    if (run || walk) {
      const a = ph + k * Math.PI, st = run ? 175 : 95, lf = run ? 120 : 50;
      return [Hp[0] + 40 + st * Math.sin(a), sole - lf * Math.max(0, Math.cos(a))];
    }
    if (peck) return [Hp[0] + (k ? 70 : -20), sole];
    return [Hp[0] + (k ? 55 : -25), sole];
  };
  const hipW = rb(Hp);
  const drawLeg = (k: number, far: boolean) => {
    const F = foot(k), J = legIK(hipW, F, L1, L2), col = far ? LEG_SH : LEG;
    p.line([hipW, J], col, 34 * u); p.line([J, F], col, 22 * u);
    for (let i = 0; i < 6; i++) { const t = 0.2 + i * 0.13, x = J[0] + (F[0] - J[0]) * t, y = J[1] + (F[1] - J[1]) * t; p.stroke([[x - 9, y - 2], [x + 9, y + 2]], 2.2, shade(col, 0.7)); }
    const toe = (ang: number, len: number) => { const e: P2 = [F[0] + len * Math.cos(R(ang)), F[1] + len * Math.sin(R(ang)) * 0.4]; p.line([F, e], col, 13 * u); p.dot(e[0] + 3 * Math.cos(R(ang)), e[1], 5, INK); };
    const lift = sole - F[1] > 10 ? 30 : 0;
    toe(-8 + lift, 78); toe(16 + lift, 66); toe(170, 34);
  };
  drawLeg(1, true);
  // ------------------------------------------------ body: a shaggy egg with a feather fringe hanging below
  const n = 90, bp: P2[] = [];
  for (let i = 0; i < n; i++) {
    const t = (i / n) * Math.PI * 2, low = Math.max(0, Math.sin(t)), back = Math.max(0, -Math.cos(t));
    const rx = 215 + 30 * back, ry = 150;
    const fr = 1 + 0.035 * Math.sin(t * 17) + low * (0.13 * Math.abs(Math.sin(t * 13 + 0.5)) + 0.05) + back * 0.06 * Math.abs(Math.sin(t * 11));
    bp.push(rb([C[0] + rx * fr * Math.cos(t) - 20 * back, C[1] + ry * fr * Math.sin(t) + 16 * low * low - 30 * back * back * (Math.sin(t) < 0 ? 0.6 : -0.4)]));
  }
  p.gradFill(bp, BODY, BODY_SH, R(-60), 0.28);
  p.clip(bp, () => {
    for (let k = 0; k < 70; k++) {
      const x = C[0] - 230 + 460 * hsh(k), y = C[1] - 150 + 300 * hsh(k + 99), w = 24 + 30 * hsh(k + 7);
      const P0 = rb([x, y]), P1 = rb([x + w * 0.5, y + w * 0.55]), P2_ = rb([x - w * 0.2, y + w]);
      p.stroke(curve(P0, P1, P2_, 5), 3.2, k % 3 ? STREAK_D : STREAK_L);
    }
    p.stroke([rb([C[0] - 120, C[1] - 120]), rb([C[0] + 40, C[1] - 138]), rb([C[0] + 160, C[1] - 108])], 12, "rgba(255,240,220,0.22)");
  });
  p.poly(bp, null, 9);
  // the near wing: a little feathered flap (up when alarmed)
  const fl = q.flap ?? (alarm ? 0.5 + 0.5 * Math.sin(ph * 3) : 0);
  const W0 = rb([C[0] + 70, C[1] - 40]);
  const wing: P2[] = [];
  for (let i = 0; i <= 10; i++) { const t = i / 10, a = R(-100 + 200 * t - 70 * fl), r = 70 + (i % 2 ? 18 : 0); wing.push(add(W0, [r * Math.cos(a) * 0.9 + 10, r * Math.sin(a) * 0.7 + 20 - 40 * fl])); }
  wing.push(W0);
  p.poly(wing, mix(BODY, "#000000", 0.25), 6); for (let k = 0; k < 4; k++) p.stroke([add(W0, [14 + k * 6, 6]), add(W0, [50 + k * 8, (-30 + 22 * k) - 50 * fl])], 3, STREAK_L);
  // ------------------------------------------------ neck and head
  const N0 = rb([C[0] + 175, C[1] - 70]);
  const sway = Math.sin(ph * (run ? 2 : 1)) * (run ? 10 : walk ? 6 : 0);
  let Hd: P2, Kc: P2, ba: number;   // head centre, neck curve control point, beak angle (deg, canvas: + = down)
  if (peck) { const dip = 0.5 + 0.5 * Math.sin(ph * 2); Hd = [N0[0] + 170 + 10 * dip, N0[1] + 300 + 160 * dip]; Kc = [N0[0] + 170, N0[1] - 40]; ba = 55 + 25 * dip; }
  else if (alarm) { Hd = [N0[0] + 10, N0[1] - 330]; Kc = [N0[0] - 40, N0[1] - 160]; ba = -30; }
  else if (run) { Hd = [N0[0] + 140, N0[1] - 230 + sway]; Kc = [N0[0] + 10, N0[1] - 150]; ba = 6; }
  else if (hop) { Hd = [N0[0] + 120, N0[1] - 250]; Kc = [N0[0] + 10, N0[1] - 150]; ba = -5; }
  else if (sit) { Hd = [N0[0] + 70, N0[1] - 250]; Kc = [N0[0] - 20, N0[1] - 140]; ba = 8; }
  else { Hd = [N0[0] + 80, N0[1] - 270 + sway]; Kc = [N0[0] - 20, N0[1] - 150]; ba = 10; }
  const neck = curve(N0, Kc, Hd, 14);
  // feathered base of the neck, then the bare blue neck on top
  p.line(neck.slice(0, 4), BODY, 96, true);
  p.line(neck, NECK, 52, true);
  p.line(neck.slice(0, 4), BODY, 88, false);
  for (let k = 0; k < 4; k++) { const a = neck[Math.min(3, k)]; p.stroke([[a[0] - 22 + 8 * k, a[1] - 6], [a[0] - 8 + 8 * k, a[1] + 24]], 3, STREAK_D); }
  p.stroke(neck.slice(4, 13).map(([x, y]) => [x - 9, y + 3] as P2), 9, NECK_SH);
  for (let k = 5; k < 13; k += 2) { const a = neck[k]; p.stroke([[a[0] - 4, a[1] - 12], [a[0] + 2, a[1] - 2]], 2.4, "#244a80"); }
  // head
  const hr = 78, hcx = Hd[0], hcy = Hd[1];
  const B = (dx: number, dy: number): P2 => rotA([hcx + dx, hcy + dy], R(ba * 0.6), [hcx, hcy]);
  const headPts = ellPts(hcx, hcy, hr * 1.12, hr * 0.92, 0, 360, ba * 0.6, 40);
  // beak (under the head outline at its root)
  const op = q.open ?? (alarm ? 0.6 + 0.4 * Math.abs(Math.sin(ph * 4)) : ex === "shock" ? 0.5 : 0);
  const bRoot = B(66, 12), bTip = B(170, 20), bLow = rotA(bTip, R(30 * op), bRoot);
  if (op > 0.05) { p.poly([bRoot, B(120, 16), bLow, B(64, 30)], "#e86e78", 6); p.poly([B(64, 22), rotA(B(130, 22), R(30 * op), bRoot), bLow, rotA(B(124, 34), R(30 * op), bRoot)], BEAK, 6); }
  p.poly([B(56, -10), B(128, -8), bTip, B(128, 16), bRoot], BEAK, 7);
  p.dot(...B(104, 0), 4, "#9aa0a8"); p.stroke([B(80, -4), B(118, -2)], 3, "rgba(255,255,255,0.35)");
  if (q.wheat) {                                                   // a stalk of wheat in the beak
    const w0 = B(110, 12), w1 = B(210, -50); p.stroke([w0, w1], 5, "#c99a30");
    for (let k = 0; k < 5; k++) { const t = 0.55 + k * 0.1, m: P2 = [w0[0] + (w1[0] - w0[0]) * t, w0[1] + (w1[1] - w0[1]) * t]; p.ell(m[0], m[1], 9, 5, "#f0c040", 2, 0, 360, -30); }
  }
  p.gradFill(headPts, NECK, NECK_SH, R(-70), 0.3);
  // the dark feathered crown, fuzzy
  const cap: P2[] = [];
  for (let i = 0; i <= 16; i++) { const t = R(180 + 180 * (i / 16)); cap.push(B(Math.cos(t) * hr * 1.12, Math.sin(t) * hr * 0.92 + 2 + (i % 2 ? -9 : 0))); }
  cap.push(B(hr * 0.5, -8), B(-hr * 0.6, -4));
  p.poly(cap, lead ? "#120c08" : "#3a2a20", 0);
  p.poly(headPts, null, 8);
  if (lead) {                                                      // the lookout's black crest
    for (let k = 0; k < 6; k++) { const a = B(-44 + k * 14, -hr * 0.85); p.line([a, add(a, [-40 + k * 8, -64 - 14 * hsh(k)])], "#120c08", 12); }
  }
  if (q.bulge) p.ell(...B(20, 44), 44 * q.bulge, 32 * q.bulge, NECK, 6);
  // eye(s): one big cartoon eye on the near side and a bit of the far one
  const E = B(10, -16), er = 40, bl = q.blink ?? 0, lk = q.look ?? 0;
  const eyeFar = B(52, -22);
  if (ex === "happy") { for (const [w, c] of [[16, "#ffffff"], [8, INK]] as [number, string][]) { p.arc(E[0], E[1] + 14, er * 0.8, er * 0.62, 200, 340, w, c); p.arc(eyeFar[0], eyeFar[1] + 10, er * 0.5, er * 0.4, 210, 330, w * 0.8, c); } }
  else {
    p.ell(eyeFar[0], eyeFar[1], er * 0.62, er * 0.8, "#ffffff", 5);
    p.ell(E[0], E[1], er, er * 1.08, "#ffffff", 6);
    const pr = ex === "shock" ? 8 : ex === "angry" ? 14 : 17, px = 10 + 12 * lk;
    p.dot(E[0] + px, E[1] + 2, pr, INK); p.dot(eyeFar[0] + px * 0.6, eyeFar[1] + 2, pr * 0.7, INK);
    if (ex !== "shock") { p.dot(E[0] + px - 6, E[1] - 4, 4.5, "#ffffff"); }
    const lid = ex === "smug" ? 0.5 : ex === "angry" ? 0.3 : ex === "chew" ? 0.35 : 0;
    const L = Math.max(lid, bl);
    if (L > 0.02) { p.poly(ellPts(E[0], E[1], er + 2, er * 1.1, 180, 360).map(([x, y]) => [x, E[1] - er * 1.1 + (y - (E[1] - er * 1.1)) * (2 * L)] as P2), NECK, 0); p.stroke([[E[0] - er, E[1] - er * 1.08 + 2.16 * er * L], [E[0] + er, E[1] - er * 1.08 + 2.16 * er * L]], 5); }
    if (ex === "angry") { p.stroke([B(-30, -66), B(50, -42)], 12); }
    if (ex === "shock") { p.stroke([B(-28, -74), B(40, -78)], 8); }
  }
  if (ex === "chew") { for (let k = 0; k < 3; k++) p.stroke([B(-14 + k * 14, 40), B(-6 + k * 14, 52)], 4, "#244a80"); }
  if (q.sweat) { const s0 = B(-72, -44); p.poly([[s0[0], s0[1] - 18], [s0[0] + 10, s0[1]], [s0[0], s0[1] + 8], [s0[0] - 10, s0[1]]], "#8ad8ff", 4); }
  if (q.hat) {                                                     // a slouch hat with one side pinned up
    const yb = -hr * 0.62; p.ell(...B(0, yb), hr * 1.5, 16, "#7a6440", 6, 0, 360, ba * 0.6);
    const crown: P2[] = [B(-hr * 0.8, yb), B(-hr * 0.7, yb - 56), B(0, yb - 46), B(hr * 0.7, yb - 56), B(hr * 0.8, yb)];
    p.poly(crown, "#8e7448", 6); p.band([B(-hr * 0.8, yb - 10), B(hr * 0.8, yb - 10)], "#d8c890", 13, 3);
    p.poly([B(-hr * 0.7, yb - 4), B(-hr * 1.45, yb - 6), B(-hr * 1.3, yb - 70), B(-hr * 0.75, yb - 40)], "#8a7246", 6);
  }
  // ------------------------------------------------ the near leg on top
  drawLeg(0, false);
  if (q.medal) { const m0 = add(N0, [-10, 60]); p.stroke([add(m0, [-26, -40]), m0, add(m0, [26, -40])], 10, "#e3262a"); p.ell(m0[0], m0[1] + 26, 28, 28, "#ffcf1a", 6); p.ell(m0[0], m0[1] + 26, 14, 14, null, 3); }
};
