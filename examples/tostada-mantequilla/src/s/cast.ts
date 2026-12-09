// The cast of "La tostada" (our own doodle designs, no real likenesses).
import { Char } from "./toon";
/** Paco: curly brown hair, stubble, purple pyjamas with yellow dots, yellow slippers */
export const PACO: Char = { skin: "#f4c49c", hair: { k: "curly", c: "#5a3018" }, stubble: true,
  top: "#7a3fd6", pat: { k: "dots", c: "#ffd21a" }, collar: "#ffd21a", buttons: "#ffd21a", legs: "#7a3fd6", shoes: "#ffcf1a", build: "adult" };
/** the English physicist: a grey tuft, round glasses, a grey moustache, a blue checked jacket, a red bow tie */
export const FISICO: Char = { skin: "#f6d0b0", hair: { k: "tuft", c: "#c8ccd6" }, glasses: "round", stache: "#c8ccd6",
  top: "#1f63e6", pat: { k: "check", c: "#3fd0ff" }, bow: "#e3262a", collar: "#ffffff", pocket: true, legs: "#6a3a1a", shoes: "#2a1a10", build: "adult", thin: 0.1 };
/** the schoolchildren */
export const K1: Char = { skin: "#f8d2b0", hair: { k: "bun", c: "#e8a03a" }, top: "#e3262a", pat: { k: "h", c: "#ffffff" }, collar: "#ffffff", skirt: "#1f63e6", legs: "#24346a", shoes: "#1c1826", build: "kid" };
export const K2: Char = { skin: "#d89a70", hair: { k: "curly", c: "#1c1826" }, glasses: "round", top: "#ffcf1a", pat: { k: "v", c: "#17a84b" }, collar: "#ffffff", legs: "#17a84b", shoes: "#e3262a", build: "kid" };
export const K3: Char = { skin: "#f6c8a4", hair: { k: "short", c: "#8a4a22" }, hat: { k: "cap", c: "#0c9c8c", c2: "#ffffff" }, top: "#ff7a1a", pat: { k: "check", c: "#ffffff" }, legs: "#7a2fd0", shoes: "#ffffff", build: "kid" };
