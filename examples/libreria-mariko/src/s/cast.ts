// The cast of "El fenómeno Mariko Aoki" (our own doodle designs, no real likenesses).
import { Char } from "./toon";
/** Mariko, 29: black hair to the shoulders, a yellow jumper with red dots, a red skirt, white socks, red shoes */
export const MARIKO: Char = { skin: "#f8d2b0", hair: { k: "long", c: "#1c1826" }, earring: "#ff4f9a",
  top: "#ffcf1a", pat: { k: "dots", c: "#e3262a" }, collar: "#ffffff", skirt: "#e3262a", legs: "#24346a", shoes: "#d81e3a", build: "adult" };
/** the bookseller: bald, round glasses, a white moustache, a green apron over a blue shirt */
export const LIBRERO: Char = { skin: "#f2c8a0", hair: { k: "bald", c: "#e8e4dc" }, glasses: "round", stache: "#f4f0e8",
  top: "#1f63e6", apron: "#17a84b", collar: "#ffffff", legs: "#6a4a2a", shoes: "#3a2418", build: "stout", head: 1.04 };
/** the magazine's editor: side-parted hair, round glasses, a pink shirt, a teal tie, braces look */
export const EDITOR: Char = { skin: "#f6caa4", hair: { k: "side", c: "#3a2418" }, glasses: "round",
  top: "#ff8fb0", tie: "#0c9c8c", collar: "#ffffff", legs: "#24346a", shoes: "#2a1a10", build: "adult" };
/** the TV scientist: a white coat, a grey tuft, a purple bow tie */
export const CIENT: Char = { skin: "#f4c6a0", hair: { k: "tuft", c: "#b8bcc8" }, glasses: "round", stache: "#b8bcc8",
  top: "#fbfaf4", buttons: "#3fd0ff", bow: "#7a2fd0", collar: "#ffffff", pocket: true, legs: "#7a2fd0", shoes: "#2a1a10", build: "adult", thin: 0.15 };
/** readers for the queue */
export const Q1: Char = { skin: "#e8b088", hair: { k: "short", c: "#2a1a10" }, hat: { k: "cap", c: "#1f63e6", c2: "#ffffff" }, top: "#f5701a", pat: { k: "h", c: "#ffffff" }, legs: "#24346a", shoes: "#ffffff", build: "stout" };
export const Q2: Char = { skin: "#f8d8bc", hair: { k: "bun", c: "#8a4a22" }, top: "#7a2fd0", pat: { k: "flower", c: "#ffcf1a" }, skirt: "#0c9c8c", legs: "#7a2fd0", shoes: "#ee4c96", necklace: "#ffffff", build: "adult" };
export const Q3: Char = { skin: "#f6c8a4", hair: { k: "curly", c: "#e8a03a" }, top: "#17a84b", pat: { k: "v", c: "#ffffff" }, legs: "#e3262a", shoes: "#1c1826", build: "kid" };
export const Q4: Char = { skin: "#d89a70", hair: { k: "short", c: "#1c1826" }, glasses: "sun", top: "#ee4c96", pat: { k: "check", c: "#ffffff" }, legs: "#1f63e6", shoes: "#ffcf1a", build: "adult", thin: 0.2 };
