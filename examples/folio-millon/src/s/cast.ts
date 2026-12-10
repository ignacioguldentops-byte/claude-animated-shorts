// The cast of "El folio" (our own doodle designs, no real likenesses).
import { Char } from "./toon";
/** Toni, the waiter: dark curls, a white shirt, a red waistcoat, a black bow tie */
export const TONI: Char = { skin: "#e8b088", hair: { k: "curly", c: "#3a2418" }, top: "#ffffff", vest: "#e3262a", bow: "#1c1826", collar: "#ffffff", buttons: "#ffd21a", legs: "#1c1826", shoes: "#1c1826", build: "adult" };
/** the millionaire: a purple top hat with a gold band, a white moustache, round glasses, a purple suit, a gold tie */
export const RICO: Char = { skin: "#f2c8a4", hair: { k: "short", c: "#e8ecf4" }, hat: { k: "top", c: "#7a2fd0", c2: "#ffd21a" }, stache: "#e8ecf4", glasses: "round",
  top: "#7a2fd0", tie: "#ffd21a", collar: "#ffffff", buttons: "#ffd21a", pocket: true, legs: "#4a1a9a", shoes: "#ffffff", build: "stout" };
/** the student of the record: an auburn bun, a yellow sweatshirt with pink dots, blue jeans */
export const EVA: Char = { skin: "#f0c09a", hair: { k: "bun", c: "#a8421a" }, top: "#ffd21a", pat: { k: "dots", c: "#ee4c96" }, collar: "#ee4c96", legs: "#1f63e6", shoes: "#ee4c96", build: "adult", thin: 0.1 };
/** the astronaut: an orange suit, a white helmet */
export const ASTRO: Char = { skin: "#e8b088", hair: { k: "short", c: "#3a2418" }, hat: { k: "helmet", c: "#ffffff", c2: "#ff7a10" }, top: "#ff7a10", collar: "#ffffff", buttons: "#3fd0ff", pocket: true, gloves: "#ffffff", legs: "#ff7a10", shoes: "#ffffff", build: "adult" };
