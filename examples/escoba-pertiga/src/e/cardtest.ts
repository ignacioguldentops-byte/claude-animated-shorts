import { Pen } from "./toon";
import * as F from "./fx7";
import { fxThink } from "./props";
(window as any).sheet = () => {
  const cv = document.createElement("canvas"); cv.width = 3000; cv.height = 1500; const g = cv.getContext("2d")!; g.fillStyle = "#3a7a9a"; g.fillRect(0, 0, 3000, 1500);
  const fx: ((p: Pen) => void)[] = [(p) => F.fxMedal(p, 1), (p) => F.fxBook(p, 0), (p) => F.fxBook(p, 1), (p) => F.fxBook(p, 2), (p) => F.fxBook(p, 3), F.fxAskTwo, F.fxJumpOff, F.fxCast, F.fxEq, F.fxCross, (p) => F.fxHeight(p, "2,37"), F.fxGoldQ, F.fxX4, F.fxThumb, (p) => fxThink(p, F.thinkHug)];
  fx.forEach((d, i) => { g.setTransform(0.8, 0, 0, 0.8, (i % 6) * 500 + 20, 20 + Math.floor(i / 6) * 420); d(new Pen(g)); });
  g.setTransform(0.5, 0, 0, 0.5, 20, 1300); F.fxBar(new Pen(g)); g.setTransform(0.5, 0, 0, 0.5, 900, 1240); F.fxPole(new Pen(g), 0, "#1f6fe8"); g.setTransform(0.5, 0, 0, 0.5, 1600, 1240); F.fxPole(new Pen(g), 1, "#ff4f9a");
  return cv.toDataURL("image/png");
};
