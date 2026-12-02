import { Pen, figure } from "./toon";
import { MOU, STU, INSP1, INSP2, PLAYER } from "./cast";
import * as F from "./fx4";
(window as any).sheet = () => {
  const cv = document.createElement("canvas"); cv.width = 2400; cv.height = 1500; const g = cv.getContext("2d")!; g.fillStyle = "#6a7a8a"; g.fillRect(0, 0, 2400, 1500);
  const figs: [any, any][] = [[MOU, { expr: "stern", armL: "hip", armR: "hang" }], [MOU, { expr: "dazed", armL: "up", armR: "up", sweat: 2 }], [MOU, { expr: "nervous", legs: "sit", armL: "chin" }], [STU, { expr: "whistle", armL: "front", armR: "front", holdR: "rag" }], [INSP1, { expr: "stern", armR: "front", holdR: "pad" }], [INSP2, { expr: "stern", armL: "hip" }], [PLAYER(1), { expr: "grin", legs: "sit" }], [PLAYER(4), { expr: "laugh", armL: "up", armR: "up" }]];
  figs.forEach(([c, po], i) => { g.setTransform(0.5, 0, 0, 0.5, i * 300, 0); figure(new Pen(g), c, { seed: i, ...po }); g.setTransform(1, 0, 0, 1, 0, 0); g.strokeStyle = "#fff"; g.strokeRect(i * 300, 0, 300, 500); for (let y = 100; y < 500; y += 100) { g.fillStyle = "#fff"; g.fillRect(i * 300, y, 12, 1); } });
  const fx: [number, number, (p: Pen) => void][] = [[300, 320, F.fxSkull], [300, 360, F.fxBigCup], [300, 300, (p) => F.fxShirtIcon(p, "#1f47a8", "#f4f1ea")], [300, 300, (p) => F.fxShirtIcon(p, "#c8281e", "#f4f1ea")], [200, 300, F.fxBoltVs], [360, 360, (p) => F.fxBan(p, 0)], [360, 360, (p) => F.fxBan(p, 1)], [300, 340, (p) => F.fxCalendar(p, "2005")],
    [300, 300, (p) => F.fxStink(p, 0.2)], [240, 300, (p) => F.fxSock(p)], [520, 260, (p) => F.fxScore(p, "4", "2")], [360, 150, (p) => F.fxEyes(p, 0.5, 0.5)], [300, 220, F.fxCrown], [200, 340, F.fxMic], [260, 300, F.fxMagnifier], [260, 160, (p) => F.fxBreath(p, 0.3)], [220, 260, (p) => F.fxPalm(p)], [300, 340, (p) => F.fxCalendar(p, "2019", "#1f47a8")]];
  fx.forEach(([w, h, d], i) => { const k = 0.6; g.setTransform(k, 0, 0, k, (i % 9) * 265, 520 + Math.floor(i / 9) * 260); d(new Pen(g)); });
  return cv.toDataURL("image/png");
};
