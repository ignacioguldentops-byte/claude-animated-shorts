// The cast of the goat reel (all our own designs; no real likenesses, no crests).
import { Char } from "./toon";
const hs = (i: number, s = 0) => { const v = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - Math.floor(v); };
const pick = <T,>(a: T[], i: number, s: number) => a[Math.floor(hs(i, s) * a.length) % a.length];
export const ROYAL = "#1f5fe0", RED = "#e2332b", CREAM = "#fbfaf4", GOLD = "#f7c81e", GRN = "#17a84b";
/** the tavern keeper: stout, moustache and goatee, green vest, red bow tie, apron */
export const BILLY: Char = { skin: "#e8b98f", hair: { k: "side", c: "#2a1d16" }, stache: "#2a1d16", top: CREAM, vest: GRN, bow: RED, apron: CREAM, collar: CREAM, legs: "#4a3a8a", shoes: "#16100c", build: "stout" };
/** the same man on his way to the ballpark: flat cap, no apron */
export const BILLY_OUT: Char = { ...BILLY, apron: undefined, hat: { k: "coppola", c: "#c9402a" } };
/** his nephew behind the same bar, 2016 */
export const BILLY2: Char = { skin: "#e8b98f", hair: { k: "short", c: "#b9b6bd" }, stache: "#b9b6bd", top: CREAM, vest: ROYAL, bow: GOLD, apron: CREAM, collar: CREAM, legs: "#4a3a8a", shoes: "#16100c", build: "stout" };
/** the usher at the gate: red cap, royal blue uniform with gold buttons */
export const USHER: Char = { skin: "#f2d2b0", hair: { k: "short", c: "#7a4a2a" }, hat: { k: "cap", c: RED }, top: ROYAL, buttons: GOLD, collar: GOLD, tie: RED, legs: "#16306a", shoes: "#16100c", build: "adult" };
/** the home team: white with blue pinstripes, blue cap, blue socks */
export const CUB = (i: number): Char => ({ skin: pick(["#f2d2b0", "#e8b98f", "#c99067", "#8a5a3c"], i, 5), hair: { k: pick(["short", "side", "curly", "tuft"] as const, i, 3), c: pick(["#16100c", "#3b2a1c", "#7a4a2a", "#c9a24a"], i, 4) },
  hat: { k: "cap", c: ROYAL }, top: CREAM, pat: { k: "v", c: "#5f8ff0" }, collar: ROYAL, num: String(3 + (i * 7) % 30), legs: CREAM, shorts: CREAM, socks: ROYAL, shoes: "#16100c", stubble: hs(i, 9) < 0.3 });
/** fans and regulars of 1945: hats, ties, colourful jackets */
export const FAN45 = (i: number): Char => ({ skin: pick(["#f2d2b0", "#e8b98f", "#c99067"], i, 25), hair: { k: pick(["short", "bald", "side", "curly", "long"] as const, i, 23), c: pick(["#b9b6bd", "#3b2a1c", "#7a4a2a", "#c9a24a"], i, 24) },
  hat: i % 3 === 2 ? undefined : { k: i % 2 ? "bucket" : "coppola", c: pick(["#8a3fd1", "#c9402a", "#17a84b", "#f5831f"], i, 29) }, top: CREAM, vest: pick(["#2f8fe2", "#ee5c96", "#8a3fd1", "#f5831f", "#17a84b"], i, 26), tie: pick([RED, GOLD, ROYAL], i, 30),
  legs: pick(["#3a4a8a", "#4a3a2a", "#5b2a9a"], i, 27), shoes: "#16100c", stache: hs(i, 28) < 0.4 ? "#7a4a2a" : undefined, build: i % 3 === 0 ? "stout" : "adult" });
/** fans of 2016: blue caps, team shirts */
export const FAN16 = (i: number): Char => ({ skin: pick(["#f2d2b0", "#e8b98f", "#c99067", "#8a5a3c"], i, 35), hair: { k: pick(["short", "long", "curly", "bun"] as const, i, 33), c: pick(["#16100c", "#3b2a1c", "#c9a24a", "#c9402a"], i, 34) },
  hat: i % 2 ? { k: "cap", c: ROYAL } : undefined, top: pick([ROYAL, RED, "#ee5c96", GOLD], i, 36), collar: CREAM, legs: pick(["#3a4a8a", "#4a3a2a"], i, 37), shoes: pick([CREAM, "#16100c", RED], i, 38), build: i % 3 === 1 ? "stout" : "adult" });
/** the club man who walks the goats: suit, round glasses */
export const EXEC: Char = { skin: "#f2d2b0", hair: { k: "side", c: "#d8d5dc" }, glasses: "round", top: CREAM, vest: "#c2317a", tie: GOLD, legs: "#c2317a", shoes: "#16100c", build: "stout" };
/** the fan who waited 71 years: white beard, cane */
export const OLD: Char = { skin: "#f2d2b0", hair: { k: "side", c: "#f4f1ea" }, beard: "#f4f1ea", beardLong: 1.12, stache: "#f4f1ea", hat: { k: "cap", c: ROYAL }, top: RED, collar: CREAM, legs: "#3a4a8a", shoes: "#16100c", build: "adult" };
