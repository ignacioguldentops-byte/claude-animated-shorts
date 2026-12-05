// The cast of "la escoba" (an invented story; our own doodle designs, no real likenesses, no crests, no flags, no names on kits).
import { Char } from "./toon";
export const GOLD = "#f7c81e", CREAM = "#fbfaf4";
const KIT = { top: "#e8262a", collar: GOLD, legs: "#e8262a", shorts: "#14204a", bare: true, socks: CREAM, shoes: "#f7f7f2" } as const;
/** Paco: dark curls, stubble, number 1 */
export const PACO: Char = { ...KIT, skin: "#e9b48a", hair: { k: "curly", c: "#2a1a10" }, num: "1", build: "adult" };
/** Toni: spiky tuft, a yellow sweatband, number 2 */
export const TONI: Char = { ...KIT, skin: "#f3cfa8", hair: { k: "side", c: "#c0561a" }, num: "2", build: "adult" };
/** the same two as boys in the village */
export const PACOK: Char = { skin: "#e9b48a", hair: { k: "curly", c: "#2a1a10" }, top: "#16a6e8", pat: { k: "h", c: "#fbfaf4" }, legs: "#14204a", shorts: "#ff8a12", bare: true, socks: CREAM, shoes: "#e8262a", build: "kid" };
export const TONIK: Char = { skin: "#f3cfa8", hair: { k: "side", c: "#c0561a" }, top: "#ffd21a", legs: "#14204a", shorts: "#22b04a", bare: true, socks: CREAM, shoes: "#2850e0", build: "kid" };
/** the grandmother: grey bun, round glasses, flowered dress, apron */
export const ABU: Char = { skin: "#f0c8a4", hair: { k: "bun", c: "#c9c6cc" }, glasses: "round", top: "#2850e0", pat: { k: "flower", c: "#ff4f9a" }, apron: "#fbfaf4", skirt: "#2850e0", legs: "#e8c8a8", shoes: "#3a2418", build: "stout" };
/** the official: purple blazer over white, orange cap, grey moustache, glasses */
export const JUEZ: Char = { skin: "#e8b98f", hair: { k: "short", c: "#b9b6bd" }, stache: "#b9b6bd", glasses: "round", hat: { k: "cap", c: "#ff7a10" }, top: CREAM, vest: "#7a2fc0", tie: GOLD, collar: CREAM, legs: "#24407a", shoes: "#16100c", build: "stout" };
/** village neighbours */
export const VEC1: Char = { skin: "#d9a07a", hair: { k: "bald", c: "#555" }, stache: "#3a2a20", top: "#22b04a", legs: "#3a3a48", shoes: "#16100c", build: "stout" };
export const VEC2: Char = { skin: "#f0c8a4", hair: { k: "long", c: "#1a120c" }, top: "#ff4f9a", skirt: "#ffd21a", legs: "#f0c8a4", shoes: "#c02fd0", build: "adult" };
