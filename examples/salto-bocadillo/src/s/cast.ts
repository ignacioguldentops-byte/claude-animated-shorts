// The cast of "el bocadillo" (invented ski jumpers; our own doodle designs, no real likenesses, no logos).
import { Char } from "./toon";
/** Erik: orange suit with navy panels, orange helmet with a navy stripe, bib 7 */
export const ERIK: Char = { skin: "#f0c8a4", hair: { k: "short", c: "#e8c04a" }, hat: { k: "ski", c: "#ff7a14", c2: "#183070", c3: "#183070" },
  top: "#ff7a14", pat: { k: "half", c: "#183070" }, gloves: "#183070", legs: "#ff7a14", shoes: "#183070", num: "7", legK: 1.9, build: "adult" };
/** Timo: green suit with yellow panels, green helmet with a yellow stripe, bib 3 */
export const TIMO: Char = { skin: "#e8b48c", hair: { k: "short", c: "#5a3418" }, hat: { k: "ski", c: "#1fb456", c2: "#ffcf1a", c3: "#14204a" },
  top: "#1fb456", pat: { k: "half", c: "#ffcf1a" }, gloves: "#ffcf1a", legs: "#1fb456", shoes: "#14204a", num: "3", legK: 1.9, build: "adult" };
/** the weigh-in official (a stout controller in a red anorak, with a clipboard) */
export const JUEZ: Char = { skin: "#f3cfa8", hair: { k: "short", c: "#b9b6bd" }, stache: "#b9b6bd", glasses: "round", hat: { k: "beanie", c: "#e3262a", c2: "#fbf8f0" },
  top: "#e3262a", pat: { k: "half", c: "#fbf8f0" }, legs: "#14204a", shoes: "#16100c", build: "stout" };
/** the cook at the snack table (white apron, chef's hat) */
export const COCINERA: Char = { skin: "#d9a07a", hair: { k: "bun", c: "#1a120c" }, hat: { k: "chef", c: "#fbf8f0" }, top: "#ff4f9a", apron: "#fbf8f0", legs: "#3a3a48", shoes: "#16100c", earring: "#ffd21a", build: "stout" };
/** a jumper made thinner: k = 0 (normal) .. 1 (skin and bones) */
export const flaco = (c: Char, k: number): Char => (k <= 0.001 ? c : { ...c, thin: Math.round(k * 20) / 20 });
