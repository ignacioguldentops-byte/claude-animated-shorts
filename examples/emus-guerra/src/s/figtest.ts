import { Pen, figure } from "./toon";
import { emu, EW, EH, EmuPose } from "./fxe";
import { BILL, MAYOR, SARG, ARTI } from "./cast";
(window as any).sheet = () => {
  const S = 0.32, cv = document.createElement("canvas"); cv.width = 2600; cv.height = 1400;
  const g = cv.getContext("2d")!; g.fillStyle = "#e8c870"; g.fillRect(0, 0, cv.width, cv.height);
  const ps: EmuPose[] = [{ mode: "stand" }, { mode: "run", phase: 0 }, { mode: "run", phase: 1.6 }, { mode: "walk", phase: 0.8, expr: "smug" }, { mode: "peck", phase: 0.3, wheat: true, expr: "chew", bulge: 1 },
    { mode: "alarm", phase: 0.4, plume: true }, { mode: "hop", expr: "happy" }, { mode: "stand", expr: "angry", plume: true, medal: true }, { mode: "run", phase: 3, expr: "shock", sweat: true }, { mode: "sit", expr: "happy" }];
  ps.forEach((q, i) => { g.setTransform(S, 0, 0, S, (i % 5) * EW * S * 1.02, Math.floor(i / 5) * EH * S); emu(new Pen(g), q); });
  const figs = [BILL, MAYOR, SARG, ARTI];
  figs.forEach((c, i) => { g.setTransform(0.6, 0, 0, 0.6, 1320 + i * 320, 700); figure(new Pen(g), c, { expr: i === 0 ? "shock" : "stern", armL: "hang", armR: i === 1 ? "point" : "hang", seed: i + 1 }); });
  return cv.toDataURL("image/png");
};
