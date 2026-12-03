import { Pen, figure } from "./toon";
import { OLD, FAN16 } from "./cast";
(window as any).sheet = () => {
  const cv = document.createElement("canvas"); cv.width = 3600; cv.height = 1000; const g = cv.getContext("2d")!; g.fillStyle = "#5a965a"; g.fillRect(0, 0, 3600, 1000);
  const L: [any, any][] = [[OLD, { legs: "sit", expr: "neutral", armL: "front", armR: "front", holdR: "cane", seed: 40 }], [OLD, { legs: "sit", expr: "relief_open", armL: "front", armR: "front", holdR: "cane", seed: 40 }],
    [FAN16(1), { expr: "laugh", armR: "up", holdR: "beer", seed: 31 }], [FAN16(2), { legs: "sit", expr: "grin", armL: "front", armR: "front", seed: 32 }], [FAN16(3), { expr: "smile", seed: 33 }], [FAN16(4), { expr: "laugh", seed: 34 }]];
  L.forEach(([c, o], i) => { g.setTransform(1, 0, 0, 1, i * 600, 0); figure(new Pen(g), c, o); });
  return cv.toDataURL("image/png");
};
