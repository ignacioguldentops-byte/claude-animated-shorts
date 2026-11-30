// Browser entry: window.exportFrame(f) -> the frame's camera, set controls and cards (+ PNG data for unseen cards).
import { Pen } from "./toon";
import { stage, Card } from "./stage";
import { SHOTS, shotAt, TOTAL, HOOK_END, toOld } from "./story";
const seen = new Set<string>();
const STEPS = [0.25, 0.35, 0.5, 0.7, 1, 1.4, 2, 2.8, 3.6];
const fnv = (s: string) => { let h = 0x811c9dc5; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193) >>> 0; } return h.toString(16).padStart(8, "0") + s.length.toString(16); };
const out = (id: number, f: number) => {
  const fr = stage(id, f), cam = fr.cam, imgs: Record<string, string> = {};
  const tanH = Math.tan((cam.fov * Math.PI) / 360);
  const cards = fr.cards.map((c: Card) => {
    const cz = c.kind === "fig" ? c.z + c.h * 0.475 : c.z;
    const d = Math.max(0.3, Math.hypot(c.x - cam.pos[0], c.y - cam.pos[1], cz - cam.pos[2]));
    const px = (c.h / (2 * d * tanH)) * 1920 * 1.15;
    let k = STEPS[STEPS.length - 1]; for (const s of STEPS) if (s * c.ch >= px) { k = s; break; }
    k = Math.min(k, 4096 / Math.max(c.cw, c.ch));
    const W = Math.max(8, Math.round(c.cw * k)), H = Math.max(8, Math.round(c.ch * k));
    const file = fnv(`${W}x${H}|${c.key}`);
    if (!seen.has(file)) {
      seen.add(file);
      const cv = document.createElement("canvas"); cv.width = W; cv.height = H;
      const g = cv.getContext("2d")!; g.setTransform(W / c.cw, 0, 0, H / c.ch, 0, 0); c.draw(new Pen(g));
      imgs[file] = cv.toDataURL("image/png");
    }
    const { draw, key, ...rest } = c; void draw; void key;
    return { ...rest, file };
  });
  return { id, cam, cards, crowd: fr.crowd, props: fr.props, lights: fr.lights, hide: fr.hide ?? null, imgs };
};
(window as any).exportFrame = (f: number) => {
  if (f < HOOK_END) { const s = SHOTS[0]; return { f, set: s.set, v: s.v, ...out(1, f) }; }
  const fo = toOld(f), s = shotAt(Math.floor(fo)); return { f, set: s.set, v: s.v, ...out(s.id, fo) };
};
(window as any).TOTAL = TOTAL; (window as any).SHOTS = SHOTS;
