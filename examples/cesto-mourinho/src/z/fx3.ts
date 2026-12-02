// Gag cards of the cochinillo reel: the roast piglet (head, tray), padlock, thrown objects, insults, fine, papers, TV.
import { Pen, rrect, ellPts, INK } from "./toon";
type P2 = [number, number];
const ROAST = "#dc8c36", ROAST_D = "#b5651f", ROAST_L = "#f2b95e";

/** the roast piglet's head, 3/4 view, eyes shut, tongue out (canvas 420x360) */
export const fxPigHead = (p: Pen, wob = 0) => {
  // ears
  p.poly([[92, 120], [70, 26], [158, 84]], ROAST_D, 11); p.poly([[250, 78], [330, 20], [318, 122]], ROAST_D, 11);
  p.poly([[100, 100], [88, 52], [136, 86]], "#f2b8a0", 0); p.poly([[268, 84], [314, 46], [306, 104]], "#f2b8a0", 0);
  // head
  const head = ellPts(205, 190, 138, 118);
  p.poly(head, ROAST, 12);
  p.clip(head, () => { p.ell(150, 120, 70, 40, ROAST_L, 0); p.ell(300, 260, 80, 50, ROAST_D, 0); p.ell(110, 270, 60, 40, ROAST_D, 0); });
  p.poly(head, null, 12);
  // snout
  p.ell(205 + wob, 236, 66, 46, "#f2b08a", 10); p.ell(184 + wob, 234, 10, 15, "#7a3a2a", 0); p.ell(226 + wob, 234, 10, 15, "#7a3a2a", 0);
  // shut eyes (crosses)
  for (const x of [140, 270]) { p.stroke([[x - 16, 150], [x + 16, 178]], 9); p.stroke([[x + 16, 150], [x - 16, 178]], 9); }
  // tongue
  p.poly([[236, 280], [262, 284], [262, 318], [246, 326], [232, 312]], "#e2566a", 7);
  // shine
  p.stroke([[112, 132], [128, 108], [152, 96]], 9, "#fff3d6");
};

/** the roast piglet on a steel tray, side view, head on the left; head=false leaves a clean cut (canvas 760x380) */
export const fxPigTray = (p: Pen, head: boolean) => {
  // tray
  p.ell(380, 300, 350, 62, "#c9ccd2", 12); p.ell(380, 292, 312, 44, "#e4e7ea", 0);
  // garnish
  for (const [x, y] of [[120, 300], [170, 318], [600, 316], [650, 298], [560, 326], [220, 326]] as P2[]) p.ell(x, y, 22, 16, "#e9c860", 6);
  for (const [x, y] of [[250, 322], [520, 322], [690, 310]] as P2[]) { p.ell(x, y, 16, 12, "#3f9a4a", 5); p.ell(x + 14, y - 8, 12, 10, "#57b85a", 5); }
  // tail
  p.stroke([[640, 200], [676, 178], [664, 150], [640, 160], [652, 184]], 20); p.stroke([[640, 200], [676, 178], [664, 150], [640, 160], [652, 184]], 9, ROAST);
  // legs tucked
  for (const x of [300, 540]) p.poly(rrect(x, 250, x + 92, 296, 18), ROAST_D, 10);
  // body
  const body = ellPts(430, 210, 220, 96);
  p.poly(body, ROAST, 12);
  p.clip(body, () => { p.ell(400, 150, 170, 40, ROAST_L, 0); p.ell(520, 290, 160, 50, ROAST_D, 0); for (let i = 0; i < 5; i++) p.stroke([[330 + i * 50, 140], [350 + i * 50, 250]], 6, ROAST_D); });
  p.poly(body, null, 12);
  p.stroke([[330, 150], [400, 128], [470, 126]], 10, "#fff3d6");
  if (head) {
    p.poly([[196, 150], [150, 84], [236, 126]], ROAST_D, 10);
    const h = ellPts(170, 206, 96, 84);
    p.poly(h, ROAST, 12); p.clip(h, () => { p.ell(140, 160, 50, 28, ROAST_L, 0); }); p.poly(h, null, 12);
    p.ell(92, 232, 42, 32, "#f2b08a", 9); p.ell(78, 230, 7, 10, "#7a3a2a", 0); p.ell(104, 230, 7, 10, "#7a3a2a", 0);
    p.stroke([[150, 178], [176, 196]], 8); p.stroke([[176, 178], [150, 196]], 8);
  } else {
    p.ell(222, 210, 34, 78, "#f6d2b0", 10); p.ell(222, 210, 16, 40, "#e2566a", 0); p.ell(222, 210, 6, 14, "#fbf3e6", 0);
  }
};

/** padlock; open = shackle swung up (canvas 300x380) */
export const fxPadlock = (p: Pen, open = false) => {
  const g = p.g;
  g.lineCap = "round";
  const sh: P2[] = open ? [[92, 190], [92, 96], [112, 52], [150, 36], [188, 52], [208, 96], [208, 120]] : [[92, 190], [92, 120], [112, 76], [150, 60], [188, 76], [208, 120], [208, 190]];
  p.stroke(sh, 50); p.stroke(sh, 28, "#c4c8cc");
  p.poly(rrect(50, 170, 250, 350, 26), "#e9b93c", 13);
  p.stroke([[78, 196], [78, 324]], 12, "#f6d67a");
  p.ell(150, 244, 22, 22, INK, 0); p.poly([[138, 250], [162, 250], [168, 308], [132, 308]], INK, 0);
};

/** stadium bowl with a padlock and "x2" (canvas 640x460) */
export const fxStadiumLock = (p: Pen) => {
  p.poly(rrect(10, 10, 630, 450, 40), "#fbf6e6", 13);
  p.ell(250, 300, 200, 96, "#8a96a8", 12); p.ell(250, 280, 200, 96, "#b9c4d2", 12); p.ell(250, 280, 132, 56, "#4aa85a", 9);
  p.stroke([[250, 226], [250, 334]], 6, "#ffffff"); p.ell(250, 280, 26, 14, null, 6);
  for (let i = 0; i < 9; i++) { const a = (i / 9) * Math.PI * 2; p.dot(250 + 166 * Math.cos(a), 280 + 76 * Math.sin(a), 9, i % 2 ? "#9c1f3f" : "#1f4a9c"); }
  g_save(p, 250, 150, 0.62, () => fxPadlock(p));
  const g = p.g; g.save(); g.font = "900 150px Arial, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.lineWidth = 16; g.strokeStyle = INK; g.fillStyle = "#d9373a";
  g.strokeText("×2", 530, 150); g.fillText("×2", 530, 150); g.restore();
};
const g_save = (p: Pen, cx: number, cy: number, s: number, fn: () => void) => { const g = p.g; g.save(); g.translate(cx - 150 * s, cy - 190 * s); g.scale(s, s); fn(); g.restore(); };

/** disposable lighter (canvas 160x300) */
export const fxLighter = (p: Pen, col: string) => {
  p.poly(rrect(34, 96, 126, 290, 18), col, 11); p.stroke([[54, 120], [54, 264]], 10, "rgba(255,255,255,0.55)");
  p.poly(rrect(40, 44, 120, 100, 8), "#c4c8cc", 10); p.ell(100, 52, 20, 20, "#8a8f96", 8); p.poly(rrect(44, 30, 84, 52, 6), "#d9373a", 8);
};
/** 2002 mobile phone with a stub antenna (canvas 200x340) */
export const fxMobile = (p: Pen) => {
  p.poly(rrect(120, 6, 146, 70, 8), "#2c2f3a", 9);
  p.poly(rrect(34, 50, 166, 330, 30), "#3a4050", 12); p.poly(rrect(54, 78, 146, 164, 8), "#a8d8a0", 8);
  for (let r = 0; r < 4; r++) for (let c = 0; c < 3; c++) p.poly(rrect(56 + c * 32, 186 + r * 32, 80 + c * 32, 208 + r * 32, 5), "#d9dde4", 5);
  p.stroke([[66, 100], [104, 100]], 6, "#3a6a3a"); p.stroke([[66, 122], [126, 122]], 6, "#3a6a3a");
};
/** billiard ball with its number (canvas 240x240) */
export const fxBilliard = (p: Pen, n: number) => {
  const col = ["#16161a", "#e9c21c", "#1d3fb0", "#c9202a", "#7a2a9a", "#e2622a", "#1f7a3a", "#7a1820", "#16161a"][n % 9];
  p.ell(120, 120, 104, 104, col, 12); p.ell(120, 112, 46, 46, "#fbfbf6", 0);
  const g = p.g; g.save(); g.font = "900 64px Arial, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillStyle = INK; g.fillText(String(n), 120, 116); g.restore();
  p.arc(120, 120, 84, 84, 200, 250, 12, "rgba(255,255,255,0.75)");
};
/** whisky bottle, upright (canvas 240x620) */
export const fxWhisky = (p: Pen) => {
  p.poly(rrect(92, 10, 148, 60, 8), "#c9202a", 10);
  p.poly([[98, 56], [142, 56], [146, 170], [196, 250], [196, 580], [176, 604], [64, 604], [44, 580], [44, 250], [94, 170]], "#2f7a3a", 13);
  p.poly([[60, 330], [180, 330], [180, 560], [60, 560]], "#c98a2a", 0);
  p.poly(rrect(54, 300, 186, 470, 8), "#f6ecd0", 9); p.poly(rrect(74, 326, 166, 372, 6), "#c9202a", 6); p.stroke([[78, 400], [162, 400]], 9); p.stroke([[88, 430], [152, 430]], 7);
  p.stroke([[70, 250], [70, 290]], 10, "rgba(255,255,255,0.6)"); p.stroke([[70, 490], [70, 572]], 10, "rgba(255,255,255,0.6)");
};
/** speech balloon full of swearing symbols (canvas 520x360); k picks the symbols */
export const fxGrawlix = (p: Pen, k: number) => {
  p.poly([[40, 30], [480, 30], [500, 60], [500, 240], [480, 270], [200, 270], [130, 340], [150, 270], [40, 270], [20, 240], [20, 60]], "#fffdf6", 13);
  const sy = ["#", "@", "!", "%", "&", "*", "¡", "$"]; const cols = ["#d9373a", INK, "#1f4a9c", "#d9373a", INK];
  const g = p.g; g.save(); g.font = "900 120px Arial, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle";
  for (let i = 0; i < 4; i++) { g.fillStyle = cols[(i + k) % 5]; g.save(); g.translate(90 + i * 112, 150 + (i % 2 ? 12 : -8)); g.rotate((i % 2 ? 0.14 : -0.12)); g.fillText(sy[(i * 3 + k * 5) % 8], 0, 0); g.restore(); }
  g.restore();
};
/** money bag with a euro sign (canvas 320x380) */
export const fxMoneyBag = (p: Pen) => {
  p.poly([[110, 70], [96, 24], [136, 44], [160, 18], [184, 44], [224, 24], [210, 70]], "#c9a24a", 11);
  p.poly([[112, 78], [208, 78], [276, 200], [290, 300], [250, 356], [70, 356], [30, 300], [44, 200]], "#e2bb5a", 13);
  p.stroke([[104, 84], [216, 84]], 16, "#8a5a2a");
  const g = p.g; g.save(); g.font = "900 170px Arial, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillStyle = "#6a4a1a"; g.fillText("€", 160, 236); g.restore();
};
/** paper pile of n sheets-bundles (canvas 360x560); grows upward from the bottom */
export const fxPapers = (p: Pen, n: number) => {
  for (let i = 0; i < n; i++) {
    const y = 520 - i * 34, dx = ((i * 37) % 23) - 11, c = i % 4 === 2 ? "#f2e2b0" : i % 5 === 3 ? "#e9d0d0" : "#fbf8ee";
    p.poly([[40 + dx, y], [320 + dx, y - 6], [326 + dx, y + 26], [46 + dx, y + 32]], c, 8);
    if (i % 3 === 0) p.stroke([[70 + dx, y + 12], [200 + dx, y + 9]], 5, "#9aa0aa");
  }
};
/** the fine: a price tag "4.000 €" (canvas 560x300) */
export const fxFine = (p: Pen) => {
  p.poly([[120, 20], [530, 20], [540, 40], [540, 260], [530, 280], [120, 280], [20, 150]], "#fbf6e6", 13);
  p.ell(96, 150, 20, 20, "#c9ccd2", 9);
  const g = p.g; g.save(); g.font = "900 128px Arial, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillStyle = "#d9373a"; g.fillText("4.000€", 328, 156); g.restore();
};
/** the match on the bar's TV: pitch, stand, a small player in white (canvas 640x480); k animates */
export const fxTVMatch = (p: Pen, k: number) => {
  const g = p.g;
  g.fillStyle = "#2a3a6a"; g.fillRect(0, 0, 640, 210);
  for (let i = 0; i < 80; i++) { const x = (i * 53) % 640, y = 20 + ((i * 97) % 170); g.fillStyle = i % 3 ? "#9c1f3f" : i % 2 ? "#1f4a9c" : "#f2d2b0"; g.fillRect(x, y, 16, 16); }
  g.fillStyle = "#3f9a4a"; g.fillRect(0, 210, 640, 270); g.fillStyle = "#4aa85a"; for (let i = 0; i < 4; i++) g.fillRect(i * 180 - 20, 210, 90, 270);
  g.strokeStyle = "#f4f4ee"; g.lineWidth = 8; g.beginPath(); g.moveTo(0, 440); g.lineTo(640, 440); g.stroke(); g.beginPath(); g.arc(60, 440, 60, -Math.PI / 2, 0); g.stroke();
  g.fillStyle = "#e9c21c"; g.fillRect(56, 300, 8, 140); g.fillStyle = "#c9202a"; g.beginPath(); g.moveTo(64, 300); g.lineTo(110, 316); g.lineTo(64, 334); g.fill();
  const x = 330 + 30 * Math.sin(k * 6.3), y = 330;
  g.fillStyle = "#f2d2b0"; g.beginPath(); g.arc(x, y - 70, 26, 0, 6.3); g.fill(); g.fillStyle = "#2a1d16"; g.beginPath(); g.arc(x, y - 78, 26, Math.PI, 0); g.fill();
  g.fillStyle = "#fbfbf8"; g.fillRect(x - 24, y - 44, 48, 60); g.fillStyle = "#f2d2b0"; g.fillRect(x - 18, y + 16, 12, 50); g.fillRect(x + 6, y + 16, 12, 50);
  g.fillStyle = "#16161a"; g.font = "900 34px Arial, sans-serif"; g.textAlign = "center"; g.fillText("10", x, y - 4);
  g.fillStyle = "rgba(255,255,255,0.08)"; for (let i = 0; i < 480; i += 6) g.fillRect(0, i, 640, 2);
};
/** an exclamation flash for impacts (canvas 300x300) */
export const fxImpact = (p: Pen, col = "#ffd75a") => {
  const pts: P2[] = []; for (let i = 0; i < 16; i++) { const a = (i / 16) * Math.PI * 2, r = i % 2 ? 60 : 140; pts.push([150 + r * Math.cos(a), 150 + r * Math.sin(a)]); }
  p.poly(pts, col, 10);
};
/** a football shirt on a hanger-less flat (canvas 300x300): claret-and-blue stripes or plain white */
export const fxKit = (p: Pen, home: boolean) => {
  const body: P2[] = [[96, 40], [130, 58], [170, 58], [204, 40], [284, 96], [250, 150], [216, 128], [216, 270], [84, 270], [84, 128], [50, 150], [16, 96]];
  p.poly(body, home ? "#9c1f3f" : "#fbfbf8", 12);
  if (home) p.clip(body, () => { for (let i = 0; i < 4; i++) p.poly([[100 + i * 34, 30], [117 + i * 34, 30], [117 + i * 34, 280], [100 + i * 34, 280]], "#1f4a9c", 0); p.poly([[16, 60], [84, 60], [84, 160], [16, 160]], "#1f4a9c", 0); });
  p.poly(body, null, 12);
  if (!home) { const g = p.g; g.save(); g.font = "900 110px Arial, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillStyle = "#26232c"; g.fillText("10", 150, 176); g.restore(); }
};
/** heart, whole or broken (canvas 200x200) */
export const fxHeart = (p: Pen, broken: boolean) => {
  const pts: P2[] = []; for (let i = 0; i <= 40; i++) { const t = (i / 40) * Math.PI * 2; pts.push([100 + 5.2 * 16 * Math.sin(t) ** 3, 92 - 5.2 * (13 * Math.cos(t) - 5 * Math.cos(2 * t) - 2 * Math.cos(3 * t) - Math.cos(4 * t))]); }
  p.poly(pts, "#e2374a", 11);
  if (broken) p.stroke([[100, 44], [84, 84], [116, 106], [96, 140], [104, 172]], 12, "#fffdf6");
};
/** referee's whistle blast lines (canvas 200x200) */
export const fxPeep = (p: Pen) => { for (const a of [-0.5, 0, 0.5]) p.stroke([[40 + 30 * Math.cos(a), 100 + 60 * Math.sin(a)], [40 + 150 * Math.cos(a), 100 + 150 * Math.sin(a)]], 14, "#ffffff"); };
