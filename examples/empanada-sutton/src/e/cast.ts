// The cast of the pie reel (all our own designs; no real likenesses, no crests).
import { Char } from "./toon";
const hs = (i: number, s = 0) => { const v = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - Math.floor(v); };
const pick = <T,>(a: T[], i: number, s: number) => a[Math.floor(hs(i, s) * a.length) % a.length];
export const AMB = "#f7a81b", BRN = "#5a3216", RED = "#e2332b", GRN = "#22c05a";
/** the reserve goalkeeper: big, green keeper's top, orange gloves */
export const WAYNE: Char = { skin: "#f2c9a8", hair: { k: "short", c: "#5a3a22" }, stubble: true, top: GRN, collar: "#0f6a32", num: "13", legs: "#16803a", shorts: "#16803a", socks: GRN, shoes: "#fbfaf4", gloves: "#f5831f", build: "stout" };
/** the same man the day after, in his own clothes */
export const WAYNE_OFF: Char = { skin: "#f2c9a8", hair: { k: "short", c: "#5a3a22" }, stubble: true, top: "#2f8fe2", vest: "#ee5c96", collar: "#fbfaf4", legs: "#3a4a8a", shoes: "#fbfaf4", build: "stout" };
/** the home substitutes: amber shirts, chocolate shorts */
export const SUB = (i: number): Char => ({ hair: { k: pick(["short", "side", "curly", "tuft", "bald"] as const, i, 3), c: pick(["#16100c", "#3b2a1c", "#7a4a2a", "#c9a24a"], i, 4) }, top: AMB, collar: BRN, num: String(12 + (i * 5) % 9), legs: BRN, shorts: BRN, socks: AMB,
  shoes: pick(["#2f8fe2", "#fbfaf4", "#e2332b", "#2fb455"], i, 6), bare: true, skin: pick(["#f2d2b0", "#e8b98f", "#c99067", "#8a5a3c"], i, 5), stubble: hs(i, 9) < 0.3 });
/** the visitors from the top division: red shirts, white shorts */
export const VIS = (i: number): Char => ({ hair: { k: pick(["short", "side", "curly", "long", "tuft"] as const, i, 13), c: pick(["#16100c", "#3b2a1c", "#c9a24a", "#7a4a2a"], i, 14) }, top: RED, collar: "#fbfaf4", num: String(4 + (i * 7) % 20), legs: "#fbfaf4", shorts: "#fbfaf4", socks: "#fbfaf4",
  shoes: pick(["#f7c81e", "#16100c", "#2f8fe2"], i, 16), bare: true, skin: pick(["#f2d2b0", "#e8b98f", "#c99067", "#8a5a3c"], i, 15) });
/** the barmaid of the clubhouse */
export const BAR: Char = { skin: "#e8b98f", hair: { k: "bun", c: "#c9402a" }, top: "#17b8b0", apron: AMB, collar: "#fbfaf4", earring: "#f7c81e", legs: "#3a2a5a", shoes: "#16100c", build: "adult" };
/** regulars in club colours */
export const FAN = (i: number): Char => ({ skin: pick(["#f2d2b0", "#e8b98f", "#c99067"], i, 25), hair: { k: pick(["short", "bald", "side", "curly"] as const, i, 23), c: pick(["#b9b6bd", "#3b2a1c", "#7a4a2a"], i, 24) }, hat: i % 2 ? { k: "beanie", c: AMB, c2: BRN } : undefined,
  top: pick(["#2f8fe2", "#ee5c96", "#8a3fd1", "#2fb455"], i, 26), scarf: [AMB, BRN], legs: pick(["#3a4a8a", "#4a3a2a"], i, 27), shoes: "#16100c", stache: hs(i, 28) < 0.4 ? "#7a4a2a" : undefined, build: i % 3 === 0 ? "stout" : "adult" });
/** the bookmaker: flat cap, check jacket, sunglasses */
export const BOOKIE: Char = { skin: "#e8b98f", hair: { k: "side", c: "#16100c" }, hat: { k: "coppola", c: "#8a3fd1" }, glasses: "sun", stache: "#16100c", top: "#fbfaf4", vest: "#8a3fd1", pat: { k: "check", c: "#b07af0" }, tie: "#f7c81e", legs: "#5b2a9a", shoes: "#fbfaf4", build: "adult" };
/** the disciplinary panel */
export const JUDGE1: Char = { skin: "#f2d2b0", hair: { k: "side", c: "#d8d5dc" }, glasses: "round", top: "#fbfaf4", vest: "#3a2f9a", tie: RED, legs: "#3a2f9a", shoes: "#16100c", build: "adult" };
export const JUDGE2: Char = { skin: "#c99067", hair: { k: "bald", c: "#2a1d16" }, stache: "#2a1d16", top: "#fbfaf4", vest: "#0f8a8a", tie: "#f7c81e", legs: "#0f8a8a", shoes: "#16100c", build: "stout" };
export const JUDGE3: Char = { skin: "#f2d2b0", hair: { k: "bun", c: "#3b2a1c" }, glasses: "round", top: "#fbfaf4", vest: "#c2317a", necklace: "#f7c81e", legs: "#c2317a", shoes: "#16100c", build: "adult" };
