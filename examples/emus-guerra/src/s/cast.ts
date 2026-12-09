// The cast of "La guerra de los emús" (our own doodle designs, no real likenesses, no insignia or badges of any kind).
import { Char } from "./toon";
/** Bill, the wheat farmer: wide brown hat, red check flannel shirt, braces, moleskin trousers, a short beard */
export const BILL: Char = { skin: "#f0b890", hair: { k: "short", c: "#8a4a22" }, hat: { k: "akubra", c: "#9a6634", c2: "#3a2418" }, beard: "#8a4a22",
  top: "#e3262a", pat: { k: "check", c: "#8a1a14" }, collar: "#ffffff", legs: "#d8c08a", shoes: "#6a3a1a", build: "stout", head: 1.04 };
const KHAKI = "#b0964a", KPAT = "#9a823c", HAT = "#8e7448", BAND = "#d8c890";
/** the major: slouch hat, a huge ginger moustache, red collar tabs, gold buttons, a swagger stick */
export const MAYOR: Char = { skin: "#f6c8a4", hair: { k: "short", c: "#c8742c" }, hat: { k: "slouch", c: HAT, c2: BAND }, stache: "#d0762a",
  top: KHAKI, pat: { k: "half", c: KPAT }, collar: "#e3262a", buttons: "#ffd23a", gloves: "#7a5a34", legs: "#8e7a42", shoes: "#4a2a14", build: "stout", head: 1.06 };
/** the two soldiers who work the gun */
export const SARG: Char = { skin: "#f0c09a", hair: { k: "short", c: "#2a1a10" }, hat: { k: "slouch", c: HAT, c2: BAND }, stache: "#2a1a10",
  top: KHAKI, pat: { k: "half", c: KPAT }, buttons: "#d9c27a", legs: "#8e7a42", shoes: "#4a2a14", build: "adult" };
export const ARTI: Char = { skin: "#f8d4b8", hair: { k: "short", c: "#e8a03a" }, hat: { k: "slouch", c: HAT, c2: BAND }, stubble: true,
  top: KHAKI, pat: { k: "half", c: KPAT }, buttons: "#d9c27a", legs: "#8e7a42", shoes: "#4a2a14", thin: 0.25, build: "adult" };
