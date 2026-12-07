import { Pen } from "./toon";
import { jumper, POSE, JC } from "./fxs";
import { ERIK, TIMO, flaco } from "./cast";
(window as any).sheet = () => {
  const ks = Object.keys(POSE) as (keyof typeof POSE)[], S = 0.25, cv = document.createElement("canvas"); cv.width = JC * S * 4; cv.height = JC * S * 2;
  const g = cv.getContext("2d")!; g.fillStyle = "#cfe0f0"; g.fillRect(0, 0, cv.width, cv.height);
  ks.forEach((k, i) => { g.setTransform(S, 0, 0, S, (i % 4) * JC * S, Math.floor(i / 4) * JC * S); g.strokeStyle = "#88a"; g.strokeRect(0, 0, JC, JC);
    jumper(new Pen(g), i % 2 ? flaco(TIMO, 0.6) : ERIK, POSE[k], 3, 0); });
  return cv.toDataURL("image/png");
};
