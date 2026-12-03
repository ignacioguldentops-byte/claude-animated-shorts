import { Pen, figure } from "./toon";
import { WAYNE, WAYNE_OFF, SUB, VIS, BAR, FAN, BOOKIE, JUDGE1, JUDGE2, JUDGE3 } from "./cast";
import * as F from "./fx5";
(window as any).sheet = () => {
  const cv = document.createElement("canvas"); cv.width = 3000; cv.height = 1700; const g = cv.getContext("2d")!; g.fillStyle = "#6a7a8a"; g.fillRect(0, 0, 3000, 1700);
  const figs: [any, any][] = [[WAYNE, { legs: "sit", armR: "mouth", holdR: "pie" }], [WAYNE, { legs: "sit", armR: [-8, -22, 22], holdR: "pie1", expr: "grin" }], [WAYNE, { armR: [4, -30, 24], holdR: "pie2", expr: "smile_closed" }], [WAYNE, { armR: [14, -26, 20], holdR: "pie1", expr: "lick" }], [WAYNE, { armR: "wave", holdR: "pie", expr: "grin" }],
    [WAYNE_OFF, { expr: "pained", holdL: "bag" }], [SUB(3), { expr: "shock" }], [VIS(1), { expr: "stern", armL: "hip", armR: "hip" }], [BAR, { armR: "front", holdR: "rag" }], [FAN(1), { back: true, armL: "up" }], [BOOKIE, { expr: "grin", armR: "front", holdR: "pad" }], [JUDGE1, { legs: "sit", armR: "up", holdR: "gavel" }], [JUDGE2, {}], [JUDGE3, {}], [FAN(2), {}], [FAN(3), { back: true }]];
  figs.forEach(([c, po], i) => { g.setTransform(0.5, 0, 0, 0.5, (i % 10) * 300, Math.floor(i / 10) * 500); figure(new Pen(g), c, { seed: i, ...po }); g.setTransform(1, 0, 0, 1, 0, 0); });
  const fx: [number, number, (p: Pen) => void][] = [[300, 240, (p) => F.fxPie(p, 0)], [300, 240, (p) => F.fxPie(p, 2)], [260, 300, (p) => F.fxGlove(p)], [300, 360, (p) => F.fxRosette(p, "5ª")], [420, 150, (p) => F.fxScale(p, 0)], [320, 300, (p) => F.fxWeight(p, "+100")], [420, 400, (p) => F.fxVacuum(p, 0)], [300, 300, F.fxCobweb], [320, 340, (p) => F.fxGlobe(p)],
    [420, 240, (p) => F.fxMinute(p, "82'")], [420, 200, (p) => F.fxSubs(p, 2)], [200, 200, (p) => F.fxRec(p, true)], [200, 200, F.fxCorner], [120, 180, F.fxTear], [360, 340, F.fxBox], [420, 520, (p) => F.fxSlip(p, "8-1")], [300, 260, F.fxTVIcon], [160, 160, F.fxCoin], [560, 300, (p) => F.fxTag(p, "375 £")], [520, 320, (p) => F.fxMonths(p, 1)], [360, 360, F.fxBallBan], [200, 200, F.fxChip], [240, 90, F.fxHalo], [300, 300, (p) => F.fxCrumbs(p, 0.4)]];
  fx.forEach(([w, h, d], i) => { const k = 0.55; g.setTransform(k, 0, 0, k, (i % 10) * 300, 1010 + Math.floor(i / 10) * 300); d(new Pen(g)); });
  return cv.toDataURL("image/png");
};
