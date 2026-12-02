import { Pen, figure } from "./toon";
import { cule } from "./cast";
// crowd card i in state c: 0 calm, 1 furious (arms up, shouting)
(window as any).drawFolk = (i: number, c: number, k = 0.6) => {
  const cv = document.createElement("canvas"); cv.width = 600 * k; cv.height = 1000 * k;
  const g = cv.getContext("2d")!; g.setTransform(k, 0, 0, k, 0, 0);
  const ex = (["stern", "neutral", "grin", "nervous", "stern"] as const)[(i * 7) % 5];
  figure(new Pen(g), cule(i), { seed: i, legs: "sit", expr: c ? (i % 3 ? "stern" : "shock") : ex, armL: c ? "up" : "hip", armR: c ? (i % 2 ? "up" : "wave") : (i % 3 ? "hang" : "front"), look: ((i * 13) % 5 - 2) * 0.3 });
  return cv.toDataURL("image/png");
};
