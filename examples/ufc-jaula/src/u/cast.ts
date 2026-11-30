// The cast of "La jaula" (all our own designs; no real likenesses).
import { Char } from "./toon";
const hs = (i: number, s = 0) => { const v = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - Math.floor(v); };
const pick = <T,>(a: T[], i: number, s: number) => a[Math.floor(hs(i, s) * a.length) % a.length];
/** the publicist: 1993 suit, big glasses, slicked hair */
export const DAVIE: Char = { hair: { k: "side", c: "#5a3b22" }, glasses: "round", top: "#f6f3ec", vest: "#2e3b5c", tie: "#c9373a", legs: "#2e3b5c", shoes: "#2a1d16", build: "adult" };
/** the jiu-jitsu master: white gi */
export const GRACIE: Char = { hair: { k: "short", c: "#1e1612" }, top: "#f7f5ef", collar: "#f7f5ef", legs: "#f7f5ef", bare: true, skin: "#f2d2b0", build: "adult", buttons: undefined };
/** the art director: cap, check shirt, jeans */
export const CUSSON: Char = { hat: { k: "cap", c: "#2c2a38" }, stubble: true, top: "#c9473f", pat: { k: "check", c: "rgba(30,20,40,0.45)" }, legs: "#3b5b9a", shoes: "#7a5a3a", build: "adult" };
const SKINT = ["#f2d2b0", "#e8b98f", "#c99067", "#a56d48"];
/** shirtless fighters in trunks */
export const FIGHTER = (i: number, gloves = false): Char => ({ hair: i % 2 ? { k: "short", c: "#1e1612" } : { k: "bald", c: "#1e1612" }, stache: i === 2 ? "#2a1d16" : undefined,
  top: SKINT[i % 4], skin: SKINT[i % 4], legs: ["#c9373a", "#2b4fa8", "#2c2a38", "#e9b93c"][i % 4], shorts: ["#c9373a", "#2b4fa8", "#2c2a38", "#e9b93c"][i % 4], bare: true,
  build: i === 3 ? "stout" : "adult", gloves: gloves ? (i % 2 ? "#2b4fa8" : "#c9373a") : undefined });
/** a karate man in a black gi (the film on the TV) */
export const KARATE: Char = { hair: { k: "side", c: "#7a4a2a" }, top: "#22202a", collar: "#22202a", legs: "#22202a", bare: true, build: "adult" };
export const REF: Char = { hair: { k: "short", c: "#3b2a1c" }, top: "#f4f1ea", pat: { k: "v", c: "#2c2a38" }, bow: "#2c2a38", legs: "#2c2a38", shoes: "#16100c" };
const TOPS = ["#d95f43", "#3f8fc9", "#e9b93c", "#57a05a", "#8a5ac9", "#e07a9a", "#f4f1ea", "#3c4a6a", "#c96a2c", "#2f9a94", "#2c2a38", "#9a3b48"];
const HAIRS = ["#2a1d16", "#3b2a1c", "#16100c", "#7a4a2a", "#c9a24a", "#b9b6bd", "#5a2f1c"];
/** 1993 crowd */
export const folk = (i: number): Char => {
  const top = pick(TOPS, i, 2), pk = hs(i, 4), hr = hs(i, 5);
  const c: Char = { top, legs: pick(["#2c2a38", "#3b5b9a", "#4a3a30", "#3a4438", "#5a5560"], i, 6), build: hs(i, 7) < 0.25 ? "stout" : "adult" };
  if (pk < 0.2) c.pat = { k: "check", c: "rgba(30,20,40,0.45)" }; else if (pk < 0.3) c.pat = { k: "h", c: "#fbfbf6" };
  if (hr < 0.22) c.hat = { k: "cap", c: pick(["#d9463f", "#2c2a38", "#3f8fc9", "#f4f1ea"], i, 9) };
  else if (hr < 0.3) c.hair = { k: "bald", c: pick(HAIRS, i, 10) };
  else c.hair = { k: pick(["short", "side", "curly", "long", "bun", "side", "short"] as const, i, 11), c: pick(HAIRS, i, 10) };
  if (hs(i, 13) < 0.25) c.glasses = hs(i, 14) < 0.5 ? "round" : "sun";
  if (hs(i, 15) < 0.22 && c.hair?.k !== "long" && c.hair?.k !== "bun") c.stache = pick(HAIRS, i, 10);
  if (c.hair?.k === "long" || c.hair?.k === "bun") { if (hs(i, 16) < 0.4) c.earring = "#f2c64a"; }
  if (hs(i, 20) < 0.15) c.stubble = true;
  return c;
};
