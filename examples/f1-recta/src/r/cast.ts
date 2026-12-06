// The cast of "la recta" (invented drivers and teams; our own doodle designs, no real likenesses, no logos).
import { Char } from "./toon";
const YS = { top: "#ffd21a", pat: { k: "half", c: "#1f6bff" }, gloves: "#1f6bff", legs: "#ffd21a", shoes: "#1f6bff" } as const;   // Leo's team: yellow suits, blue
const PS = { top: "#8a3cf0", pat: { k: "half", c: "#b8f02a" }, gloves: "#b8f02a", legs: "#8a3cf0", shoes: "#14204a" } as const;   // Dani's team: purple suits, lime
/** Leo: the yellow car's driver, a yellow helmet with blue stripes */
export const LEO: Char = { ...YS, skin: "#e8b48c", hair: { k: "bald", c: "#3a2414" }, hat: { k: "helmet", c: "#ffd21a", c2: "#1f6bff", c3: "#e2332b" }, build: "adult" };
/** Dani: the purple car's driver, a purple helmet with lime stripes and a pink chin band */
export const DANI: Char = { ...PS, skin: "#f0c8a4", hair: { k: "bald", c: "#8a3414" }, hat: { k: "helmet", c: "#8a3cf0", c2: "#b8f02a", c3: "#ff4f9a" }, build: "adult" };
/** the pit-wall crews (headsets drawn as caps/beanies), in team shirts */
const YC = { top: "#ffd21a", pat: { k: "half", c: "#1f6bff" }, legs: "#14204a", shoes: "#16100c" } as const;
const PC = { top: "#8a3cf0", pat: { k: "half", c: "#b8f02a" }, legs: "#14204a", shoes: "#16100c" } as const;
export const Y1: Char = { ...YC, skin: "#f3cfa8", hair: { k: "short", c: "#3a2414" }, hat: { k: "cap", c: "#1f6bff" }, glasses: "round", build: "stout" };
export const Y2: Char = { ...YC, skin: "#c88a62", hair: { k: "curly", c: "#1a120c" }, hat: { k: "cap", c: "#ffd21a" }, build: "adult" };
export const Y3: Char = { ...YC, skin: "#e8b98f", hair: { k: "tuft", c: "#c0561a" }, stache: "#c0561a", build: "adult" };
export const P1: Char = { ...PC, skin: "#d9a07a", hair: { k: "bun", c: "#1a120c" }, hat: { k: "cap", c: "#b8f02a" }, earring: "#ffd21a", build: "adult" };
export const P2: Char = { ...PC, skin: "#f0c8a4", hair: { k: "side", c: "#e8c04a" }, glasses: "sun", build: "adult" };
export const P3: Char = { ...PC, skin: "#8a5a3c", hair: { k: "short", c: "#1a120c" }, beard: "#1a120c", hat: { k: "cap", c: "#8a3cf0" }, build: "stout" };
/** the marshal with the chequered flag (on the gantry platform) */
export const MARSHAL: Char = { skin: "#f0c8a4", hair: { k: "short", c: "#b9b6bd" }, stache: "#b9b6bd", hat: { k: "cap", c: "#ff6a1a" }, top: "#ff6a1a", vest: "#ffd21a", legs: "#3a3a48", shoes: "#16100c", build: "stout" };
