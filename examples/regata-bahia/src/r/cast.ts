// The cast of "la regata" (invented crews; our own doodle designs, no real likenesses, no logos).
import { Char } from "./toon";
const YT = { top: "#ffd21a", vest: "#ff6a1a", legs: "#14204a", shorts: "#14204a", bare: true, shoes: "#fbfaf4" } as const;   // Bruno's crew: yellow tops, orange life vests
const BT = { top: "#2850e0", vest: "#16c8d8", legs: "#fbfaf4", shorts: "#fbfaf4", bare: true, shoes: "#2850e0" } as const;   // Lola's crew: blue tops, turquoise vests
/** Bruno: the yellow boat's helmsman, dark short hair, a yellow cap, stubble-free, square jaw */
export const BRUNO: Char = { ...YT, skin: "#e8b48c", hair: { k: "short", c: "#3a2414" }, hat: { k: "cap", c: "#ffd21a" }, build: "adult" };
export const Y2: Char = { ...YT, skin: "#f3cfa8", hair: { k: "tuft", c: "#c0561a" }, hat: { k: "bucket", c: "#ff8a12" }, build: "adult" };
export const Y3: Char = { ...YT, skin: "#c88a62", hair: { k: "curly", c: "#1a120c" }, hat: { k: "beanie", c: "#e2332b" }, build: "stout" };
/** Lola: the blue boat's helmswoman, auburn bun, a turquoise cap */
export const LOLA: Char = { ...BT, skin: "#f0c8a4", hair: { k: "bun", c: "#8a3414" }, hat: { k: "cap", c: "#16c8d8" }, earring: "#ffd21a", build: "adult" };
export const B2: Char = { ...BT, skin: "#d9a07a", hair: { k: "short", c: "#1a120c" }, stache: "#1a120c", build: "stout" };
export const B3: Char = { ...BT, skin: "#f3cfa8", hair: { k: "side", c: "#e8c04a" }, hat: { k: "bucket", c: "#ff4f9a" }, build: "adult" };
/** the umpires (in the RIB): white polos, red life vests */
export const UMP1: Char = { skin: "#e8b98f", hair: { k: "short", c: "#b9b6bd" }, stache: "#b9b6bd", glasses: "round", hat: { k: "cap", c: "#14204a" }, top: "#fbfaf4", vest: "#e2332b", legs: "#24407a", shoes: "#16100c", build: "stout" };
export const UMP2: Char = { skin: "#c88a62", hair: { k: "bun", c: "#1a120c" }, top: "#fbfaf4", vest: "#e2332b", legs: "#24407a", shoes: "#16100c", build: "adult" };
/** the race officer with the horn (committee boat) */
export const COM: Char = { skin: "#f0c8a4", hair: { k: "bald", c: "#555" }, beard: "#c9c6cc", hat: { k: "bucket", c: "#fbfaf4" }, top: "#22b04a", vest: "#ffd21a", legs: "#3a3a48", shoes: "#16100c", build: "stout" };
