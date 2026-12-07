import { Pen, figure } from "./toon";
import { jumper, POSE, JC } from "./fxs";
import { LARS, BRUNO, PAPA, PAPA_VEST, ABUELA, JUEZ, OTRO, traje } from "./cast";
(window as any).sheet = () => {
  const ks = Object.keys(POSE) as (keyof typeof POSE)[], S = 0.25, cv = document.createElement("canvas"); cv.width = JC * S * 4; cv.height = JC * S * 3 + 1000 * 0.45;
  const g = cv.getContext("2d")!; g.fillStyle = "#cfe0f0"; g.fillRect(0, 0, cv.width, cv.height);
  ks.forEach((k, i) => { g.setTransform(S, 0, 0, S, (i % 4) * JC * S, Math.floor(i / 4) * JC * S); g.strokeStyle = "#88a"; g.strokeRect(0, 0, JC, JC);
    jumper(new Pen(g), i % 2 ? traje(BRUNO, 0.5) : traje(LARS, 1), { ...POSE[k], flap: i }, 3, 0); });
  [0.4, 1, 1.6].forEach((b, i) => { g.setTransform(S, 0, 0, S, i * JC * S, 2 * JC * S); jumper(new Pen(g), traje(LARS, b), { ...POSE.fly, flap: 2 }, 3, 0); });
  const figs = [traje(LARS, 0), traje(LARS, 1), traje(BRUNO, 1.6), traje(BRUNO, 0, true), PAPA, PAPA_VEST, ABUELA, JUEZ, traje(OTRO, 0.8)];
  figs.forEach((c, i) => { g.setTransform(0.45, 0, 0, 0.45, i * 600 * 0.45 * 0.66, 3 * JC * S); figure(new Pen(g), c, { expr: i % 2 ? "grin" : "nervous", armL: "hang", armR: i === 8 ? "up" : "hang", seed: i + 1 }); });
  return cv.toDataURL("image/png");
};
