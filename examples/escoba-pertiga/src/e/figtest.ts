import { Pen, figure } from "./toon";
import { PACO, TONI, PACOK, TONIK, ABU, JUEZ, VEC1, VEC2 } from "./cast";
(window as any).sheet = () => {
  const cv = document.createElement("canvas"); cv.width = 4800; cv.height = 2000; const g = cv.getContext("2d")!; g.fillStyle = "#c84a2a"; g.fillRect(0, 0, 4800, 2000);
  const L: [any, any][] = [[PACO, { expr: "grin", armL: "hip", armR: "up", seed: 1 }], [TONI, { expr: "shock", armL: "front", armR: "front", seed: 2 }], [PACOK, { legs: "run", phase: 0.25, facing: 1, expr: "laugh", seed: 3 }],
    [TONIK, { expr: "grin", armL: "wave", armR: "hang", seed: 4 }], [ABU, { expr: "stern", armL: "hip", armR: "hip", seed: 5 }], [JUEZ, { expr: "nervous", armL: "front", armR: "front", holdR: "pad", seed: 6, sweat: 2 }], [VEC1, { expr: "laugh", armL: "up", armR: "up", seed: 7 }],
    [VEC2, { expr: "smile", armL: "wave", armR: "hang", seed: 8 }]];
  L.forEach(([c, o], i) => { g.setTransform(1, 0, 0, 1, i * 600, 0); figure(new Pen(g), c, o); });
  const E = ["neutral", "stern", "grin", "laugh", "nervous", "shock", "relief", "pained"];
  E.forEach((e, i) => { g.setTransform(2.2, 0, 0, 2.2, i * 600 - 360, 1000 - 280); figure(new Pen(g), i % 2 ? TONI : PACO, { expr: e as any, seed: 1 + i, sweat: e === "nervous" ? 2 : 0 }); });
  return cv.toDataURL("image/png");
};
