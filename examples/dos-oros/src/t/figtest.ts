import { Pen, figure } from "./toon";
import { BAR, TAM, KAT, NIN, JUEZ, JUEZ2, OTRO } from "./cast";
(window as any).sheet = () => {
  const cv = document.createElement("canvas"); cv.width = 4800; cv.height = 1000; const g = cv.getContext("2d")!; g.fillStyle = "#c84a2a"; g.fillRect(0, 0, 4800, 1000);
  const L: [any, any][] = [[BAR, { expr: "smile", armL: "hip", armR: "hip", seed: 1 }], [TAM, { expr: "laugh", armL: "up", armR: "up", seed: 2 }], [KAT, { legs: "run", phase: 0.25, facing: -1, expr: "stern", armL: "front", armR: "front", seed: 3 }],
    [NIN, { expr: "grin", armL: "wave", armR: "hang", seed: 4 }], [JUEZ, { expr: "shock", armL: "front", armR: "front", holdR: "pad", seed: 5 }], [JUEZ2, { expr: "smile", armL: "hip", armR: "up", seed: 6 }], [OTRO, { legs: "run", phase: 0.75, facing: 1, expr: "stern", armL: "hang", armR: "hang", seed: 7 }],
    [KAT, { legs: "sit", expr: "shock", armL: "front", armR: "front", seed: 3 }]];
  L.forEach(([c, o], i) => { g.setTransform(1, 0, 0, 1, i * 600, 0); figure(new Pen(g), c, o); g.strokeStyle = "#00ffff"; g.lineWidth = 3; for (const y of [100, 200, 300, 400, 500, 600, 700, 800, 900]) { g.beginPath(); g.moveTo(0, y); g.lineTo(30, y); g.stroke(); } });
  return cv.toDataURL("image/png");
};
