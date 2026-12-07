// The cast of "el traje de su padre" (invented ski jumpers and family; our own doodle designs, no real likenesses, no logos).
import { Char } from "./toon";
/** Lars: red suit with blue panels, red helmet with a white stripe, bib 5 */
export const LARS: Char = { skin: "#f0c8a4", hair: { k: "short", c: "#e8c04a" }, hat: { k: "ski", c: "#e3262a", c2: "#ffffff", c3: "#183070" },
  top: "#e3262a", pat: { k: "half", c: "#1f63e6" }, gloves: "#1f63e6", legs: "#e3262a", shoes: "#183070", num: "5", legK: 1.9, build: "adult" };
/** Bruno: yellow suit with purple panels, purple helmet with a yellow stripe, bib 9 */
export const BRUNO: Char = { skin: "#d9a07a", hair: { k: "short", c: "#3a2214" }, hat: { k: "ski", c: "#8a3cf0", c2: "#ffcf1a", c3: "#14204a" },
  top: "#ffcf1a", pat: { k: "half", c: "#8a3cf0" }, gloves: "#8a3cf0", legs: "#ffcf1a", shoes: "#14204a", num: "9", legK: 1.9, build: "adult" };
/** another jumper (the example measured at "Verás:"): teal with pink, bib 2 */
export const OTRO: Char = { skin: "#e8b48c", hair: { k: "short", c: "#5a3418" }, hat: { k: "ski", c: "#14b8b0", c2: "#ff4f9a", c3: "#14204a" },
  top: "#14b8b0", pat: { k: "half", c: "#ff4f9a" }, gloves: "#ff4f9a", legs: "#14b8b0", shoes: "#14204a", num: "2", legK: 1.9, build: "adult" };
/** Lars's father: a big old jumper in his old red suit (the suit Lars borrows) */
export const PAPA: Char = { skin: "#f0c0a0", hair: { k: "bald", c: "#8a5a34" }, stache: "#8a5a34", head: 1.08, top: "#e3262a", pat: { k: "half", c: "#1f63e6" },
  legs: "#e3262a", shoes: "#183070", gloves: "#1f63e6", legK: 2.3, build: "stout" };
/** ... and after lending it: vest and shorts, in the snow */
export const PAPA_VEST: Char = { skin: "#f0c0a0", hair: { k: "bald", c: "#8a5a34" }, stache: "#8a5a34", head: 1.08, top: "#fbf8f0", bare: true, shorts: "#1f63e6", socks: "#e3262a",
  legs: "#f0c0a0", shoes: "#183070", build: "stout" };
/** Bruno's grandmother: grey bun, round glasses, flowered cardigan, apron */
export const ABUELA: Char = { skin: "#f0c8a4", hair: { k: "bun", c: "#c9c6cc" }, glasses: "round", top: "#ff4f9a", pat: { k: "flower", c: "#ffcf1a" }, apron: "#fbfaf4",
  skirt: "#8a3cf0", legs: "#e8c8a8", shoes: "#3a2418", scarf: ["#1fb456", "#ffffff"], build: "stout" };
/** the equipment controller: blue anorak, orange beanie, round glasses */
export const JUEZ: Char = { skin: "#f3cfa8", hair: { k: "short", c: "#b9b6bd" }, stache: "#b9b6bd", glasses: "round", hat: { k: "beanie", c: "#ff7a14", c2: "#fbf8f0" },
  top: "#1f63e6", pat: { k: "half", c: "#3fe0ff" }, legs: "#14204a", shoes: "#16100c", build: "stout" };
/** a suit made bigger (k = 0 fitted .. 1 the father's .. 1.6 a tent) or shrunk in the wash */
export const traje = (c: Char, k: number, tight = false): Char => (tight ? { ...c, tight: true } : k <= 0.02 ? c : { ...c, baggy: Math.round(k * 20) / 20 });
