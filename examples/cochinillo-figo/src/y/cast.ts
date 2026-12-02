// The cast of the cochinillo reel (all our own designs; no real likenesses, no crests).
import { Char } from "./toon";
const hs = (i: number, s = 0) => { const v = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - Math.floor(v); };
const pick = <T,>(a: T[], i: number, s: number) => a[Math.floor(hs(i, s) * a.length) % a.length];
export const GRANA = "#9c1f3f", BLAU = "#1f4a9c";
/** the barman: bald, moustache, white shirt, black waistcoat, apron */
export const MANOLO: Char = { hair: { k: "bald", c: "#3b2a1c" }, stache: "#3b2a1c", top: "#f6f3ec", vest: "#26232c", apron: "#f4f1ea", legs: "#26232c", shoes: "#16100c", build: "stout" };
/** the winger who left: all white, number 10 */
export const FIGO: Char = { hair: { k: "side", c: "#16100c" }, stubble: true, top: "#fbfbf8", num: "10", legs: "#fbfbf8", shorts: "#fbfbf8", socks: "#fbfbf8", shoes: "#16100c", bare: true, skin: "#e8b98f", build: "adult" };
export const WHITE = (i: number): Char => ({ hair: { k: pick(["short", "side", "bald", "curly"] as const, i, 3), c: pick(["#16100c", "#3b2a1c", "#7a4a2a"], i, 4) }, top: "#fbfbf8", num: String(2 + (i * 3) % 9), legs: "#fbfbf8", shorts: "#fbfbf8", socks: "#fbfbf8", shoes: "#16100c", bare: true, skin: pick(["#f2d2b0", "#e8b98f", "#c99067"], i, 5) });
export const HOME = (i: number): Char => ({ hair: { k: pick(["short", "side", "curly", "long"] as const, i, 3), c: pick(["#16100c", "#3b2a1c", "#c9a24a"], i, 4) }, top: GRANA, pat: { k: "v", c: BLAU }, num: String(3 + (i * 5) % 8), legs: BLAU, shorts: BLAU, socks: BLAU, shoes: "#16100c", bare: true, skin: pick(["#f2d2b0", "#e8b98f", "#c99067"], i, 5) });
export const REF: Char = { hair: { k: "short", c: "#2a1d16" }, top: "#f2d53c", collar: "#22202a", legs: "#22202a", shorts: "#22202a", socks: "#22202a", shoes: "#16100c", bare: true };
/** the federation official: grey suit, glasses */
export const OFFICIAL: Char = { hair: { k: "side", c: "#b9b6bd" }, glasses: "round", top: "#f6f3ec", vest: "#5a5f6a", tie: "#2c3a5c", legs: "#5a5f6a", shoes: "#16100c", build: "stout" };
/** the club lawyer: navy suit, club tie */
export const LAWYER: Char = { hair: { k: "side", c: "#2a1d16" }, top: "#f6f3ec", vest: "#1d2a4a", tie: GRANA, legs: "#1d2a4a", shoes: "#2a1d16", build: "adult" };
const TOPS = ["#d95f43", "#3f8fc9", "#e9b93c", "#57a05a", "#8a5ac9", "#f4f1ea", "#3c4a6a", "#c96a2c", "#2c2a38", "#9a3b48"];
const HAIRS = ["#2a1d16", "#3b2a1c", "#16100c", "#7a4a2a", "#c9a24a", "#b9b6bd", "#5a2f1c"];
/** home fans: most in claret-and-blue stripes, many with a scarf */
export const cule = (i: number): Char => {
  const kit = hs(i, 1) < 0.62, hr = hs(i, 5);
  const c: Char = { top: kit ? GRANA : pick(TOPS, i, 2), legs: pick(["#2c2a38", "#3b5b9a", "#4a3a30", "#3a4438", "#5a5560"], i, 6), build: hs(i, 7) < 0.25 ? "stout" : "adult" };
  if (kit) c.pat = { k: "v", c: BLAU };
  if (hs(i, 8) < 0.4) c.scarf = hs(i, 18) < 0.7 ? [GRANA, BLAU] : ["#e9b93c", "#c9373a"];
  if (hr < 0.2) c.hat = { k: hs(i, 21) < 0.5 ? "beanie" : "cap", c: pick([GRANA, BLAU, "#2c2a38", "#e9b93c"], i, 9) };
  else if (hr < 0.3) c.hair = { k: "bald", c: pick(HAIRS, i, 10) };
  else c.hair = { k: pick(["short", "side", "curly", "long", "bun", "side", "short"] as const, i, 11), c: pick(HAIRS, i, 10) };
  if (hs(i, 13) < 0.2) c.glasses = "round";
  if (hs(i, 15) < 0.25 && c.hair?.k !== "long" && c.hair?.k !== "bun") c.stache = pick(HAIRS, i, 10);
  if (c.hair?.k === "long" || c.hair?.k === "bun") { if (hs(i, 16) < 0.4) c.earring = "#f2c64a"; }
  if (hs(i, 20) < 0.15) c.stubble = true;
  return c;
};
