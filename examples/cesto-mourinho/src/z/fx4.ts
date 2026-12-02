// Gag cards of the laundry-basket reel.
import { Pen } from "./toon";
type P2 = [number, number];
const INK = "#241726";
/** skull, 300x320 */
export const fxSkull = (p: Pen) => {
  p.ell(150, 130, 118, 112, "#f6f1e6", 12);
  p.poly([[86, 200], [214, 200], [206, 286], [94, 286]], "#f6f1e6", 12);
  for (const x of [118, 150, 182]) p.stroke([[x, 232], [x, 286]], 7, INK);
  p.ell(104, 138, 30, 36, INK, 0); p.ell(196, 138, 30, 36, INK, 0);
  p.poly([[150, 170], [136, 200], [164, 200]], INK, 0);
};
/** a cup with big handles (generic), 300x360 */
export const fxBigCup = (p: Pen) => {
  p.arc(78, 120, 52, 70, 80, 280, 16, "#c9ccd4"); p.arc(222, 120, 52, 70, -100, 100, 16, "#c9ccd4");
  p.poly([[84, 30], [216, 30], [204, 170], [176, 222], [124, 222], [96, 170]], "#dfe2e8", 12);
  p.poly([[132, 222], [168, 222], [164, 282], [136, 282]], "#c9ccd4", 10);
  p.poly([[92, 282], [208, 282], [222, 336], [78, 336]], "#aeb2bc", 12);
  p.stroke([[112, 52], [118, 150]], 12, "#ffffff");
};
/** a football shirt, 300x300 */
export const fxShirtIcon = (p: Pen, col: string, trim: string) => {
  p.poly([[96, 34], [204, 34], [282, 92], [246, 148], [214, 126], [214, 272], [86, 272], [86, 126], [54, 148], [18, 92]], col, 12);
  p.poly([[118, 34], [182, 34], [150, 72]], trim, 8);
};
/** "versus" bolt, 200x300 */
export const fxBoltVs = (p: Pen) => { p.poly([[120, 8], [40, 160], [96, 160], [70, 292], [168, 124], [108, 124], [150, 8]], "#ffd75a", 12); };
/** prohibition sign over an icon: k 0 = bench, 1 = door; 360x360 */
export const fxBan = (p: Pen, k: number) => {
  p.ell(180, 180, 164, 164, "#fbfaf4", 14);
  if (k === 0) { p.poly([[80, 196], [280, 196], [280, 222], [80, 222]], "#8a5a30", 8); p.poly([[92, 140], [268, 140], [268, 176], [92, 176]], "#8a5a30", 8); for (const x of [104, 256]) p.stroke([[x, 222], [x, 268]], 12, INK); }
  else { p.poly([[122, 78], [238, 78], [238, 284], [122, 284]], "#1f47a8", 10); p.dot(218, 186, 9, "#ffd75a"); }
  const g = p.g; g.lineWidth = 34; g.strokeStyle = "#e23a3a"; g.beginPath(); g.arc(180, 180, 150, 0, Math.PI * 2); g.stroke();
  g.beginPath(); g.moveTo(180 - 106, 180 - 106); g.lineTo(180 + 106, 180 + 106); g.stroke();
};
/** tear-off calendar page with a year, 300x340 */
export const fxCalendar = (p: Pen, txt: string, top = "#e23a3a") => {
  p.poly([[20, 40], [280, 40], [280, 320], [20, 320]], "#fbfaf4", 12); p.poly([[20, 40], [280, 40], [280, 112], [20, 112]], top, 12);
  for (const x of [90, 210]) { p.stroke([[x, 18], [x, 66]], 14, INK); }
  const g = p.g; g.fillStyle = INK; g.font = "900 104px Arial Black, Arial, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(txt, 150, 222);
};
/** green stink waves, 300x300; t 0..1 loops */
export const fxStink = (p: Pen, t: number) => {
  for (let k = 0; k < 3; k++) { const pts: P2[] = []; const x0 = 70 + k * 80;
    for (let i = 0; i <= 12; i++) { const u = i / 12; pts.push([x0 + 22 * Math.sin(u * 7 + t * 6.28 + k * 2), 280 - u * 250]); }
    p.stroke(pts, 20, INK); p.stroke(pts, 10, "#9bd84a"); }
};
/** a dirty sock, 240x300 */
export const fxSock = (p: Pen, col = "#f4f1ea", toe = "#1f47a8") => {
  p.poly([[70, 16], [150, 16], [156, 170], [226, 222], [226, 258], [196, 286], [120, 284], [64, 214]], col, 12);
  p.poly([[70, 16], [150, 16], [151, 52], [69, 52]], toe, 8);
  p.poly([[196, 206], [226, 222], [226, 258], [196, 286], [176, 268], [174, 228]], toe, 8);
  p.ell(110, 130, 12, 9, "#b7a98a", 0); p.ell(128, 200, 16, 11, "#b7a98a", 0);
};
/** scoreboard, 520x260 */
export const fxScore = (p: Pen, a: string, b: string) => {
  p.poly([[14, 14], [506, 14], [506, 246], [14, 246]], "#1a1d26", 12);
  p.poly([[40, 40], [226, 40], [226, 220], [40, 220]], "#1f47a8", 8); p.poly([[294, 40], [480, 40], [480, 220], [294, 220]], "#c8281e", 8);
  const g = p.g; g.fillStyle = "#fbfaf4"; g.font = "900 150px Arial Black, Arial, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(a, 133, 136); g.fillText(b, 387, 136);
  p.dot(260, 104, 10, "#fbfaf4"); p.dot(260, 160, 10, "#fbfaf4");
};
/** two eyes in the dark, 360x150; look -1..1, wide 0..1, lid 0..1 */
export const fxEyes = (p: Pen, look = 0, wide = 0, lid = 0) => {
  for (const cx of [110, 250]) {
    const ry = (34 + 14 * wide) * (1 - 0.85 * lid);
    p.ell(cx, 75, 48, ry, "#fbfaf4", 9);
    if (lid < 0.7) p.dot(cx + look * 20, 75 + 4, 15 - 4 * wide, INK);
  }
};
/** crown, 300x220 */
export const fxCrown = (p: Pen) => {
  p.poly([[30, 190], [20, 60], [90, 120], [150, 24], [210, 120], [280, 60], [270, 190]], "#ffd75a", 12);
  p.poly([[30, 160], [270, 160], [270, 196], [30, 196]], "#f2b22e", 10);
  for (const [x, y, c] of [[20, 56, "#e23a3a"], [150, 22, "#3fa0e8"], [280, 56, "#e23a3a"]] as [number, number, string][]) p.dot(x, y, 14, c);
};
/** hand-held microphone, 200x340 */
export const fxMic = (p: Pen) => {
  p.poly([[82, 150], [118, 150], [112, 326], [88, 326]], "#3a3d4a", 10);
  p.ell(100, 92, 62, 70, "#8d939e", 12);
  for (const y of [60, 92, 124]) p.stroke([[48, y], [152, y]], 5, INK);
  p.poly([[70, 150], [130, 150], [130, 176], [70, 176]], "#e23a3a", 8);
};
/** magnifying glass, 260x300 */
export const fxMagnifier = (p: Pen) => {
  p.stroke([[150, 170], [230, 276]], 34, INK); p.stroke([[156, 178], [226, 270]], 18, "#8a5a30");
  p.ell(110, 110, 92, 92, "#d6effa", 14); p.arc(110, 110, 62, 62, 200, 270, 10, "#ffffff");
};
/** breath puff "ffff", 260x160 */
export const fxBreath = (p: Pen, t: number) => {
  for (let k = 0; k < 3; k++) { const u = (t + k / 3) % 1; p.ell(40 + u * 180, 80 + 16 * Math.sin(u * 6 + k), 14 + 22 * u, 12 + 16 * u, null, 7); }
};
/** knock lines, 200x200 */
export const fxKnock = (p: Pen) => { for (const a of [-0.7, 0, 0.7]) p.stroke([[60 + 30 * Math.cos(a), 100 + 30 * Math.sin(a)], [60 + 120 * Math.cos(a), 100 + 120 * Math.sin(a)]], 14, "#ffd75a"); };
/** a hand sticking out, fingers spread, 220x260 */
export const fxPalm = (p: Pen, skin = "#f2d2b0") => {
  p.poly([[78, 250], [142, 250], [150, 150], [70, 150]], "#757a84", 10);
  p.ell(110, 120, 52, 56, skin, 10);
  for (const [a, l] of [[-1.0, 62], [-0.45, 80], [0, 86], [0.45, 80], [1.05, 60]] as P2[]) { const x = 110 + Math.sin(a) * 44, y = 100 - Math.cos(a) * 40; p.stroke([[x, y], [x + Math.sin(a) * l * 0.6, y - Math.cos(a) * l * 0.6]], 26, INK); p.stroke([[x, y], [x + Math.sin(a) * l * 0.6, y - Math.cos(a) * l * 0.6]], 14, skin); }
};
