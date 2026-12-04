// The cast of the "dos oros" reel (our own doodle designs; no real likenesses, no crests, no names on the kits).
import { Char } from "./toon";
export const GOLD = "#f7c81e", CREAM = "#fbfaf4";
/** the high jumper from the Gulf: maroon kit with white trim, short black hair, short beard */
export const BAR: Char = { skin: "#b07a52", hair: { k: "short", c: "#16100c" }, stubble: true, top: "#8e1538", collar: CREAM, num: "1", legs: "#8e1538", shorts: "#8e1538", bare: true, socks: CREAM, shoes: "#f7f7f2", build: "adult" };
/** the Italian high jumper: azure kit, dark curls, stubble */
export const TAM: Char = { skin: "#efc39d", hair: { k: "curly", c: "#3b2a1c" }, stubble: true, top: "#1f8ef0", collar: CREAM, num: "2", legs: "#1f8ef0", shorts: "#1352b8", bare: true, socks: CREAM, shoes: "#f7f7f2", build: "adult" };
/** the American pole vaulter: navy kit with red, blonde bun */
export const KAT: Char = { skin: "#f2d2b0", hair: { k: "bun", c: "#e8c060" }, top: "#1d3a9a", collar: "#e2332b", num: "3", legs: "#1d3a9a", shorts: "#e2332b", bare: true, socks: CREAM, shoes: "#f7f7f2", build: "adult" };
/** the Australian pole vaulter: green kit with gold, auburn bun */
export const NIN: Char = { skin: "#f6d6b6", hair: { k: "bun", c: "#a8452a" }, top: "#0f9a4a", collar: GOLD, num: "4", legs: "#0f9a4a", shorts: GOLD, bare: true, socks: CREAM, shoes: "#f7f7f2", build: "adult" };
/** the official of the high jump: orange cap, teal jacket, yellow tie */
export const JUEZ: Char = { skin: "#e8b98f", hair: { k: "short", c: "#b9b6bd" }, stache: "#b9b6bd", glasses: "round", hat: { k: "cap", c: "#ff7a10" }, top: CREAM, vest: "#0e9e9a", tie: GOLD, collar: CREAM, legs: "#24407a", shoes: "#16100c", build: "stout" };
/** the official of the pole vault, two years later: purple jacket */
export const JUEZ2: Char = { skin: "#c99067", hair: { k: "side", c: "#16100c" }, hat: { k: "cap", c: GOLD }, top: CREAM, vest: "#7a2fc0", tie: "#ff4f9a", collar: CREAM, legs: "#24407a", shoes: "#16100c", build: "adult" };
/** another high jumper (shot 3): green kit */
export const OTRO: Char = { skin: "#8a5a3c", hair: { k: "tuft", c: "#16100c" }, top: "#16b050", collar: GOLD, num: "7", legs: "#16b050", shorts: "#0d7a36", bare: true, socks: CREAM, shoes: "#f7f7f2", build: "adult" };
