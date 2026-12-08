// The cast of "Laponia" (invented: the Finnish ski guerrillas and a grey army that can't ski; our own doodle designs,
// no real likenesses, no insignia or symbols of any kind).
import { Char } from "./toon";
/** Aki: white snow smock, red bobble beanie, blue-and-white scarf, red mittens */
export const AKI: Char = { skin: "#f3cfa8", hair: { k: "short", c: "#f0c850" }, hat: { k: "beanie", c: "#e3262a", c2: "#fbf8f0" }, stubble: true,
  top: "#f6f4ee", pat: { k: "half", c: "#dfe6f0" }, scarf: ["#1f63e6", "#ffffff"], gloves: "#e3262a", legs: "#eef0f2", shoes: "#6a3a22", legK: 1.8, build: "adult" };
/** the other guerrillas: white smocks, coloured beanies and scarves */
export const G1: Char = { skin: "#e8b48c", hair: { k: "short", c: "#5a3418" }, hat: { k: "beanie", c: "#ffcf1a", c2: "#1f63e6" }, beard: "#7a4a22", beardLong: 0.5,
  top: "#f6f4ee", pat: { k: "half", c: "#dfe6f0" }, scarf: ["#1fb456", "#ffffff"], gloves: "#1fb456", legs: "#eef0f2", shoes: "#6a3a22", build: "stout" };
export const G2: Char = { skin: "#f0c8a4", hair: { k: "long", c: "#c86a2a" }, hat: { k: "beanie", c: "#8a3cf0", c2: "#ff4f9a" },
  top: "#f6f4ee", pat: { k: "half", c: "#dfe6f0" }, scarf: ["#ff4f9a", "#ffffff"], gloves: "#ff4f9a", legs: "#eef0f2", shoes: "#6a3a22", thin: 0.3, build: "adult" };
export const G3: Char = { skin: "#d9a07a", hair: { k: "short", c: "#2a1a10" }, hat: { k: "beanie", c: "#ff7a14", c2: "#183070" }, stache: "#2a1a10",
  top: "#f6f4ee", pat: { k: "half", c: "#dfe6f0" }, scarf: ["#e3262a", "#ffcf1a"], gloves: "#ff7a14", legs: "#eef0f2", shoes: "#6a3a22", build: "adult" };
export const GUERRA = [AKI, G1, G2, G3];
/** the grey soldiers: field-grey coat, round helmet, red cheeks of cold; small variations */
const GREY = "#8c969e", HELM = "#6c7a60";
export const sold = (v: number): Char => ({
  skin: ["#f3cfa8", "#f0c0a0", "#e8b48c", "#f5d2b2"][v % 4], hair: { k: "short", c: ["#5a3418", "#e8c04a", "#2a1a10", "#a0522d"][v % 4] },
  hat: { k: "army", c: HELM }, stache: v % 3 === 1 ? "#5a3418" : undefined, top: GREY, pat: { k: "half", c: "#7a848c" }, buttons: "#d9dde0",
  scarf: v % 2 ? ["#e8e2d0", "#c9c2b0"] : undefined, gloves: "#5a5f66", legs: "#6e7880", shoes: "#2a2420", build: v % 3 === 2 ? "stout" : "adult",
});
export const SOLD = [0, 1, 2, 3, 4, 5].map(sold);
/** Fritz, the one who tries the skis */
export const FRITZ: Char = { ...sold(0), hair: { k: "short", c: "#e8c04a" }, scarf: ["#e3262a", "#ffffff"] };
/** the officer: peaked cap, moustache, long coat */
export const OFICIAL: Char = { skin: "#f0c0a0", hair: { k: "short", c: "#b9b6bd" }, hat: { k: "cap", c: "#5a6470", c2: "#2a2420" }, stache: "#4a3020", glasses: "round",
  top: "#7a848c", pat: { k: "half", c: "#6a737a" }, buttons: "#e8c45a", gloves: "#2a2420", legs: "#5e6870", shoes: "#16100c", build: "stout", head: 1.05 };
/** the cook: chef's hat, apron */
export const COCINERO: Char = { skin: "#f5d2b2", hair: { k: "bald", c: "#8a5a34" }, hat: { k: "chef", c: "#fbf8f0" }, stache: "#8a5a34",
  top: GREY, apron: "#fbfaf4", legs: "#6e7880", shoes: "#2a2420", build: "stout", head: 1.08 };
