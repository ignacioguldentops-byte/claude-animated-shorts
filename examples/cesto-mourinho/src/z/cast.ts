// The cast of the laundry-basket reel (all our own designs; no real likenesses, no crests).
import { Char } from "./toon";
const hs = (i: number, s = 0) => { const v = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - Math.floor(v); };
const pick = <T,>(a: T[], i: number, s: number) => a[Math.floor(hs(i, s) * a.length) % a.length];
export const BLUE = "#1c5cf0", NAVY = "#1a2f86";
/** the manager: long grey overcoat, dark jumper, stubble */
export const MOU: Char = { skin: "#efc9a4", hair: { k: "side", c: "#3a3a42" }, stubble: true, top: "#7d8492", vest: "#7d8492", collar: "#2a2c34", buttons: "#3a3d46", scarf: ["#e2332b", "#c9261f"], legs: "#2a2c34", shoes: "#16100c", build: "adult" };
/** the kit man: blue tracksuit, cap, moustache, stout */
export const STU: Char = { hair: { k: "short", c: "#7a4a2a" }, hat: { k: "cap", c: BLUE }, stache: "#7a4a2a", top: BLUE, collar: "#f4f1ea", legs: NAVY, shoes: "#f4f1ea", build: "stout" };
/** the two inspectors: navy suits, lanyards, one with glasses, one with sunglasses */
export const INSP1: Char = { hair: { k: "side", c: "#b9b6bd" }, glasses: "round", top: "#f6f3ec", vest: "#a01f45", tie: "#f7c81e", necklace: "#2fb455", legs: "#a01f45", shoes: "#16100c", build: "adult" };
export const INSP2: Char = { hair: { k: "bald", c: "#2a1d16" }, glasses: "sun", stache: "#2a1d16", top: "#f6f3ec", vest: "#1f8a4f", tie: "#e2332b", necklace: "#f7c81e", legs: "#1f8a4f", shoes: "#16100c", build: "stout" };
/** the home players: all blue, white socks */
export const PLAYER = (i: number): Char => ({ hair: { k: pick(["short", "side", "bald", "curly", "long", "tuft"] as const, i, 3), c: pick(["#16100c", "#3b2a1c", "#7a4a2a", "#c9a24a"], i, 4) }, top: BLUE, collar: "#f4f1ea", num: String(2 + (i * 7) % 24), legs: BLUE, shorts: BLUE, socks: "#f4f1ea", shoes: pick(["#f7c81e", "#f4f1ea", "#e2332b", "#2fb455", "#f5831f"], i, 6), bare: true, skin: pick(["#f2d2b0", "#e8b98f", "#c99067", "#8a5a3c"], i, 5), stubble: hs(i, 9) < 0.3 });
