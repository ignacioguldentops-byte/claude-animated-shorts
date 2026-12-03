import { Pen } from "./toon";
import * as F from "./fx6";
(window as any).sheet = () => {
  const cv = document.createElement("canvas"); cv.width = 3000; cv.height = 1700; const g = cv.getContext("2d")!; g.fillStyle = "#6a9a5a"; g.fillRect(0, 0, 3000, 1700);
  const goats: F.Goat[] = [{}, { chew: 1, blanket: true }, { walk: 0.6, blanket: true, ticket: true }, { walk: 2.4, eyes: "happy", mouth: "smile", garland: true }, { eyes: "sad", mouth: "sad", blanket: true, ticket: true }, { eyes: "smug", crown: true, blanket: true }, { shades: true, crown: true, mouth: "smile" }, { eyes: "shock", mouth: "bleat" }, { eyes: "closed", mouth: "bleat", tilt: -0.15 }];
  goats.forEach((o, i) => { g.setTransform(0.58, 0, 0, 0.58, (i % 5) * 600 + 20, Math.floor(i / 5) * 420 + 60); F.fxGoat(new Pen(g), o); });
  const fx: [number, number, (p: Pen) => void][] = [[300, 180, (p) => F.fxTicket(p)], [620, 420, (p) => F.fxStorm(p, 1)], [340, 380, (p) => F.fxYears(p, "71", "AÑOS")], [460, 320, (p) => F.fxTelegram(p, 1)], [200, 200, F.fxBaseball], [360, 360, F.fxBanCup], [360, 300, F.fxGoatSign], [300, 240, (p) => F.fxPennant(p)], [240, 200, F.fxPhew]];
  fx.forEach(([w, h, d], i) => { const k = 0.8; g.setTransform(k, 0, 0, k, (i % 6) * 500 + 20, 960 + Math.floor(i / 6) * 380); void w; void h; d(new Pen(g)); });
  return cv.toDataURL("image/png");
};
