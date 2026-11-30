// The cast of "La servilleta" (all our own designs; no real likenesses).
import { Char } from "./toon";
const hs = (i: number, s = 0) => { const v = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - Math.floor(v); };
const pick = <T,>(a: T[], i: number, s: number) => a[Math.floor(hs(i, s) * a.length) % a.length];
export const SKY = "#62b5e5";
export const GENNARO: Char = { hair: { k: "bald", c: "#2a1d16" }, stache: "#2a1d16", top: "#f6f2e8", vest: "#2c2a38", bow: "#cf3a3a", buttons: "#e8c45a", legs: "#2c2a38", build: "stout" };
export const GENNARO_APRON: Char = { ...GENNARO, apron: "#fbf8f0", buttons: undefined };
export const GENNARO_OLD: Char = { ...GENNARO_APRON, hair: { k: "bald", c: "#b9b6bd" }, stache: "#c9c6cc", glasses: "round" };
export const DIEGO: Char = { hair: { k: "curly", c: "#2a1b17" }, top: SKY, collar: "#fbfbf6", num: "10", legs: "#1d2233", build: "stout", shorts: "#fbfbf6", bare: true, socks: SKY, skin: "#fbf1e6" };
export const DIEGO_TRACK: Char = { hair: { k: "curly", c: "#2a1b17" }, top: "#2b4fa8", collar: "#fbfbf6", pat: undefined, legs: "#2b4fa8", build: "stout", skin: "#fbf1e6", necklace: "#e8c45a" };
export const WIFE: Char = { hair: { k: "bun", c: "#8a3b24" }, earring: "#f2c64a", top: "#d9486a", pat: { k: "flower", c: "#fff4f0" }, skirt: "#d9486a", apron: "#f3efe4", legs: "#3b2a30", shoes: "#7a2f3a" };
export const NONNA: Char = { hat: { k: "scarf", c: "#6a4aa8", c2: "#f1e9ff" }, hair: { k: "short", c: "#cfcbd2" }, glasses: "round", top: "#3a3644", skirt: "#3a3644", necklace: "#f4f1ea", legs: "#3a3644", shoes: "#2a2630", build: "kid" };
export const TOURIST: Char = { hat: { k: "bucket", c: "#f2e3b6", c2: "#d95f43" }, glasses: "sun", top: "#f29a2e", pat: { k: "flower", c: "#fff7e0" }, shorts: "#e9e2cf", bare: true, socks: "#ffffff", legs: "#e9e2cf", shoes: "#7a5a3a", skin: "#ffe9dc" };
export const TOURIST2: Char = { hat: { k: "cap", c: "#d9463f" }, hair: { k: "short", c: "#d6b46a" }, top: "#3fa37a", pat: { k: "h", c: "#f4f1ea" }, legs: "#3b5b9a", shoes: "#f4f1ea" };
export const ATTENDANT: Char = { hair: { k: "bun", c: "#2a1d16" }, top: "#2b4fa8", scarf: ["#d9463f", "#ffffff"], skirt: "#2b4fa8", legs: "#2a2630", buttons: "#e8c45a" };
const TOPS = ["#d95f43", "#3f8fc9", "#e9b93c", "#57a05a", "#8a5ac9", "#e07a9a", "#f4f1ea", "#3c4a6a", "#c96a2c", "#2f9a94"];
const HAIRS = ["#2a1d16", "#3b2a1c", "#16100c", "#7a4a2a", "#c9a24a", "#b9b6bd", "#5a2f1c"];
/** deterministic townsfolk / fans; fan = sky-blue scarf or shirt */
export const folk = (i: number, fan = false): Char => {
  const top = fan && hs(i, 1) < 0.55 ? SKY : pick(TOPS, i, 2), r = hs(i, 3), pk = hs(i, 4), hr = hs(i, 5);
  const c: Char = { top, legs: pick(["#2c2a38", "#3b5b9a", "#4a3a30", "#3a4438", "#5a5560"], i, 6), build: hs(i, 7) < 0.25 ? "stout" : "adult" };
  if (pk < 0.22) c.pat = { k: "v", c: top === SKY ? "#fbfbf6" : pick(["#fbfbf6", "#2c2a38", "#ffe07a"], i, 8) };
  else if (pk < 0.38) c.pat = { k: "check", c: "rgba(30,20,40,0.45)" };
  else if (pk < 0.5) c.pat = { k: "h", c: pick(["#fbfbf6", "#2c2a38"], i, 8) };
  else if (pk < 0.58) c.pat = { k: "dots", c: "#fbfbf6" };
  if (hr < 0.16) c.hat = { k: "beanie", c: pick(["#e9b93c", SKY, "#d9463f", "#57a05a"], i, 9) };
  else if (hr < 0.3) c.hat = { k: "coppola", c: pick(["#8a7a66", "#5a5560", "#6a5a4a"], i, 9) };
  else if (hr < 0.4) c.hat = { k: "cap", c: pick([SKY, "#d9463f", "#2c2a38"], i, 9) };
  else if (hr < 0.48) { c.hair = { k: "bald", c: pick(HAIRS, i, 10) }; }
  else c.hair = { k: pick(["short", "side", "short", "long", "bun", "side"] as const, i, 11), c: pick(HAIRS, i, 10) };
  if (c.hat && hs(i, 12) < 0.5) c.hair = undefined;
  if (r < 0.2) c.glasses = "round"; else if (r < 0.26) c.glasses = "sun";
  if (hs(i, 13) < 0.2 && c.hair?.k !== "long" && c.hair?.k !== "bun") c.stache = pick(HAIRS, i, 10);
  if (c.hair?.k === "long" || c.hair?.k === "bun") { if (hs(i, 14) < 0.6) c.skirt = top; if (hs(i, 15) < 0.4) c.earring = "#f2c64a"; }
  if (fan && hs(i, 16) < 0.5) c.scarf = [SKY, "#fbfbf6"];
  else if (hs(i, 17) < 0.14) c.vest = shadeHex(top); else if (hs(i, 18) < 0.12) c.tie = "#c9373a"; else if (hs(i, 19) < 0.2) c.buttons = "#f4f1ea";
  if (hs(i, 20) < 0.15) c.stubble = true;
  return c;
};
const shadeHex = (h: string) => { const n = parseInt(h.slice(1), 16); const f = (v: number) => Math.round(v * 0.6).toString(16).padStart(2, "0"); return "#" + f(n >> 16) + f((n >> 8) & 255) + f(n & 255); };

// ---- La servilleta ----
export const BLAU = "#1f3f9a", GRANA = "#a5003c";
export const PERE: Char = { hair: { k: "side", c: "#3b2a1c" }, stache: "#3b2a1c", top: "#fbf8f0", vest: "#7a2f3a", bow: "#241726", apron: "#fbf8f0", legs: "#2c2a38" };
export const PERE_OLD: Char = { ...PERE, hair: { k: "side", c: "#c9c6cc" }, stache: "#d6d3d9", glasses: "round", build: "stout" };
export const DIRECTOR: Char = { hair: { k: "side", c: "#4a3426" }, glasses: "round", top: "#5a5f74", vest: "#3f4356", tie: GRANA, collar: "#fbfbf6", scarf: [GRANA, BLAU], legs: "#3f4356", build: "stout" };
export const AGENT1: Char = { hair: { k: "bald", c: "#2a1d16" }, stache: "#2a1d16", top: "#8a5a34", vest: "#6a4226", tie: "#e9b93c", collar: "#fbfbf6", legs: "#5a3b22", build: "stout" };
export const AGENT2: Char = { hair: { k: "curly", c: "#16100c" }, glasses: "sun", top: "#2c3a5a", tie: "#62b5e5", collar: "#fbfbf6", legs: "#2c3a5a" };
export const KID: Char = { hair: { k: "short", c: "#5a3b22" }, top: "#c9373a", pat: { k: "v", c: "#241726" }, shorts: "#241726", bare: true, socks: "#c9373a", legs: "#241726", build: "kid", skin: "#fbefe2" };
export const KID_BARCA: Char = { ...KID, top: GRANA, pat: { k: "v", c: BLAU }, shorts: BLAU, socks: BLAU, num: "10", name: "MESSI" };
export const STAR: Char = { hair: { k: "side", c: "#4a3020" }, beard: "#4a3020", top: GRANA, pat: { k: "v", c: BLAU }, num: "10", name: "MESSI", shorts: BLAU, bare: true, socks: BLAU, legs: BLAU, skin: "#fbefe2" };
export const STAR_ALBI: Char = { ...STAR, top: "#8ec9ee", pat: { k: "v", c: "#ffffff" }, shorts: "#241726", socks: "#ffffff", legs: "#241726", cape: ["#17141d", "#e9b93c"] };
export const MATE_ALBI = (i: number): Char => ({ ...STAR_ALBI, beard: undefined, cape: undefined, name: undefined, num: ["7", "11", "23", "24", "9"][i % 5], hair: { k: (["curly", "short", "long", "bald", "tuft"] as const)[i % 5], c: ["#2a1b17", "#5a3b22", "#c9a05a", "#2a1b17", "#3a2a1f"][i % 5] }, skin: ["#fbefe2", "#e9c6a0", "#fbf1e6", "#c98d62", "#fbefe2"][i % 5], build: i % 3 === 2 ? "stout" : "adult" });
export const AUCTIONEER: Char = { hair: { k: "bald", c: "#b9b6bd" }, stache: "#b9b6bd", glasses: "round", top: "#fbfbf6", vest: "#241726", bow: "#241726", buttons: "#e8c45a", legs: "#241726", build: "stout" };
/** big kids in other clubs' kits (generic colours) */
export const bigKid = (i: number): Char => ({ hair: { k: (["short", "tuft", "side", "curly"] as const)[i % 4], c: ["#2a1d16", "#7a4a2a", "#c9a24a", "#16100c"][i % 4] }, top: ["#2f8a4a", "#e9b93c", "#3f8fc9", "#8a5ac9"][i % 4], pat: i % 2 ? { k: "h", c: "#fbfbf6" } : undefined, shorts: "#fbfbf6", bare: true, socks: ["#2f8a4a", "#e9b93c", "#3f8fc9", "#8a5ac9"][i % 4], legs: "#fbfbf6", skin: ["#fbefe2", "#e2b088", "#f1c9a2", "#c99067"][i % 4] });

// ---- Panenka (all invented looks: no real likenesses) ----
export const STACHE = "#4a3020";
/** Antonín at his Prague club: green-and-white hoops, big moustache, wavy 70s hair */
export const ANTONIN: Char = { hair: { k: "curly", c: STACHE }, stache: STACHE, top: "#2f8a4a", pat: { k: "h", c: "#fbfbf6" }, shorts: "#fbfbf6", bare: true, socks: "#2f8a4a", legs: "#fbfbf6", skin: "#fbefe2" };
/** Antonín in the national kit for the final */
export const ANTONIN_NAT: Char = { ...ANTONIN, top: "#d23b35", pat: undefined, collar: "#fbfbf6", num: "7", shorts: "#fbfbf6", socks: "#2b4fa8", legs: "#fbfbf6" };
/** Antonín in his pyjamas */
export const ANTONIN_PJ: Char = { hair: { k: "curly", c: STACHE }, stache: STACHE, top: "#8fb8e8", pat: { k: "h", c: "#fbfbf6" }, legs: "#8fb8e8", skin: "#fbefe2" };
/** the club keeper: big, flat cap, black jersey, white gloves */
export const KEEPER: Char = { hat: { k: "cap", c: "#5a5560" }, stubble: true, top: "#2c2a38", collar: "#5a5560", gloves: "#f4f1ea", shorts: "#2c2a38", bare: true, socks: "#2c2a38", legs: "#2c2a38", build: "stout", skin: "#f1c9a2" };
/** the German keeper of the final: black kit, dark hair, gloves */
export const DKEEPER: Char = { hair: { k: "side", c: "#16100c" }, top: "#1c1a22", collar: "#fbfbf6", gloves: "#f4f1ea", num: "1", shorts: "#1c1a22", bare: true, socks: "#1c1a22", legs: "#1c1a22", skin: "#fbefe2" };
/** the same keeper years later at home: cardigan, slippers */
export const DKEEPER_HOME: Char = { hair: { k: "side", c: "#5a5560" }, stache: "#5a5560", top: "#8a5a34", buttons: "#e8c45a", collar: "#fbfbf6", legs: "#4a4458", shoes: "#7a2f3a", build: "stout", skin: "#fbefe2" };
/** team-mates: red national kit; Germans: white shirts, black shorts */
export const CZ = (i: number): Char => ({ hair: { k: (["short", "side", "curly", "bald", "tuft", "long"] as const)[i % 6], c: ["#2a1d16", "#5a3b22", "#c9a24a", "#2a1b17", "#7a4a2a", "#3a2a1f"][i % 6] }, stache: i % 3 === 1 ? "#3a2a1f" : undefined, top: "#d23b35", collar: "#fbfbf6", num: ["2", "4", "9", "11", "5", "8"][i % 6], shorts: "#fbfbf6", bare: true, socks: "#2b4fa8", legs: "#fbfbf6", skin: ["#fbefe2", "#f1c9a2", "#fbf1e6", "#e9c6a0"][i % 4], build: i % 4 === 3 ? "stout" : "adult" });
export const DE = (i: number): Char => ({ hair: { k: (["side", "short", "curly", "tuft", "long", "short"] as const)[i % 6], c: ["#c9a24a", "#2a1d16", "#5a3b22", "#d6b46a", "#3a2a1f", "#7a4a2a"][i % 6] }, top: "#fbfbf6", collar: "#1c1a22", num: ["3", "5", "6", "10", "13", "4"][i % 6], shorts: "#1c1a22", bare: true, socks: "#fbfbf6", legs: "#1c1a22", skin: ["#fbefe2", "#f1c9a2", "#fbf1e6"][i % 3], build: i % 3 === 2 ? "stout" : "adult" });
/** today: a kid with the name on his back, and a kid keeper */
export const KID_P: Char = { hair: { k: "short", c: "#7a4a2a" }, top: "#2f8a4a", pat: { k: "v", c: "#fbfbf6" }, num: "7", name: "PANENKA", shorts: "#fbfbf6", bare: true, socks: "#2f8a4a", legs: "#fbfbf6", build: "kid", skin: "#fbefe2" };
export const KID_K: Char = { hair: { k: "tuft", c: "#2a1d16" }, top: "#f29a2e", gloves: "#fbfbf6", shorts: "#2c2a38", bare: true, socks: "#f29a2e", legs: "#2c2a38", build: "kid", skin: "#e2b088" };

// ---- La camiseta rosa (all invented looks) ----
export const PINK = "#f28cb8";
const mixHex = (a: string, b: string, t: number) => { const pa = parseInt(a.slice(1), 16), pb = parseInt(b.slice(1), 16); const c = (s: number) => Math.round(((pa >> s) & 255) * (1 - t) + ((pb >> s) & 255) * t); return "#" + [16, 8, 0].map((s) => c(s).toString(16).padStart(2, "0")).join(""); };
/** a pink that has been washed f times over (0 = new, 1 = almost white) */
export const pinkAt = (f: number) => mixHex(PINK, "#f6f0ec", Math.max(0, Math.min(1, f)));
/** the 1903 students: pink shirts with a black tie (or faded / striped), long black shorts */
export const STUDENT = (i: number, kit: "pink" | "stripes" = "pink", fade = 0): Char => ({
  hair: { k: (["side", "short", "curly", "tuft", "side", "short"] as const)[i % 6], c: ["#2a1d16", "#5a3b22", "#16100c", "#7a4a2a", "#3a2a1f", "#2a1b17"][i % 6] },
  stache: i % 3 === 0 ? ["#2a1d16", "#5a3b22", "#16100c"][i % 3] : undefined, glasses: i === 4 ? "round" : undefined,
  top: kit === "pink" ? pinkAt(fade) : "#fbfbf6", pat: kit === "stripes" ? { k: "v", c: "#1c1a22" } : undefined, tie: kit === "pink" ? "#1c1a22" : undefined, collar: kit === "pink" ? "#fbfbf6" : "#1c1a22",
  shorts: "#1c1a22", bare: true, socks: "#1c1a22", legs: "#1c1a22", skin: ["#fbefe2", "#f1c9a2", "#fbf1e6", "#e9c6a0"][i % 4], build: i % 4 === 3 ? "stout" : "adult" });
/** Savage, the Englishman: ginger hair and moustache */
export const SAVAGE = (kit: "pink" | "suit" = "pink", fade = 0): Char => kit === "suit"
  ? { hair: { k: "side", c: "#c96a2c" }, stache: "#c96a2c", top: "#7a6a5a", vest: "#5a4a3a", collar: "#fbfbf6", tie: "#2f4a7a", legs: "#5a4a3a", skin: "#fde3cc" }
  : { ...STUDENT(1, "pink", fade), hair: { k: "side", c: "#c96a2c" }, stache: "#c96a2c", skin: "#fde3cc" };
/** the washerwoman, 1903, and today */
export const WASHER: Char = { hair: { k: "bun", c: "#3a2a1f" }, earring: "#f2c64a", top: "#5f8fb8", apron: "#f3efe4", skirt: "#3a4a6a", legs: "#3a3644", shoes: "#4a3426", build: "stout", skin: "#f1c9a2" };
export const WASHER_NOW: Char = { hair: { k: "bun", c: "#c9c6cc" }, glasses: "round", earring: "#f2c64a", top: "#d9486a", pat: { k: "dots", c: "#fbfbf6" }, skirt: "#3a3644", legs: "#3a3644", shoes: "#7a2f3a", build: "stout", skin: "#f1c9a2" };
/** the Nottingham friend: flat cap, black-and-white scarf */
export const FRIEND: Char = { hat: { k: "cap", c: "#5a5560" }, stache: "#7a4a2a", top: "#8a7a66", vest: "#4a4458", collar: "#fbfbf6", scarf: ["#1c1a22", "#fbfbf6"], legs: "#4a4458", build: "stout", skin: "#fde3cc" };
/** today: Juve stripes, the other striped side, and the pink kit */
export const JUVE = (i: number): Char => ({ ...STUDENT(i, "stripes"), stache: undefined, glasses: undefined, num: ["10", "7", "9", "4", "1", "8"][i % 6], shorts: "#fbfbf6", socks: "#fbfbf6", legs: "#fbfbf6" });
export const NOTTS = (i: number): Char => ({ ...STUDENT(i + 3, "stripes"), stache: i % 2 ? "#5a3b22" : undefined, glasses: undefined, collar: "#fbfbf6", num: ["5", "11", "2", "6"][i % 4], shorts: "#1c1a22", socks: "#1c1a22", legs: "#1c1a22" });
export const JUVE_PINK: Char = { ...STUDENT(2, "pink"), stache: undefined, tie: undefined, collar: "#1c1a22", num: "10", shorts: "#1c1a22", socks: PINK, legs: "#1c1a22" };
export const POSTMAN: Char = { hat: { k: "cap", c: "#2f4a7a" }, stache: "#2a1d16", top: "#2f4a7a", buttons: "#e8c45a", legs: "#2f4a7a", build: "stout", skin: "#f1c9a2" };

// ---- El colchón (all invented looks) ----
export const ROJO = "#d23b35", AZUL = "#2b4fa8";
/** 1903-1909: blue-and-white halves (both clubs) */
export const HALVES = (i: number, big = false): Char => ({ ...STUDENT(i, "pink"), top: "#fbfbf6", pat: { k: "half", c: "#3f7ac8" }, tie: undefined, collar: "#fbfbf6", shorts: "#fbfbf6", socks: "#1c1a22", legs: "#fbfbf6", build: big ? "stout" : STUDENT(i).build });
/** red-and-white stripes: Atlético (blue shorts) / Athletic (black shorts) */
export const ATM = (i: number): Char => ({ ...STUDENT(i, "stripes"), top: "#fbfbf6", pat: { k: "v", c: ROJO }, tie: undefined, collar: "#fbfbf6", shorts: AZUL, socks: ROJO, legs: AZUL });
export const ATH = (i: number): Char => ({ ...STUDENT(i + 2, "stripes"), top: "#fbfbf6", pat: { k: "v", c: ROJO }, tie: undefined, collar: "#fbfbf6", shorts: "#1c1a22", socks: "#1c1a22", legs: "#1c1a22", build: i % 2 ? "stout" : "adult" });
export const ELORDUY: Char = { hat: { k: "coppola", c: "#6a5a4a" }, stache: "#2a1d16", top: "#5a4a3a", vest: "#3f3428", collar: "#fbfbf6", tie: ROJO, legs: "#3f3428", skin: "#f1c9a2" };
export const SHOP1: Char = { hair: { k: "side", c: "#b9b6bd" }, stache: "#b9b6bd", stubble: true, top: "#fbfbf6", vest: "#2f4a3a", apron: "#e9dcc6", legs: "#2c2a38", build: "stout", skin: "#fde3cc" };
export const SHOP2: Char = { hair: { k: "bald", c: "#7a4a2a" }, stache: "#7a4a2a", glasses: "round", top: "#fbfbf6", bow: "#2b4fa8", vest: "#5a3a5a", legs: "#2c2a38", skin: "#fde3cc" };
export const SHOP3: Char = { hair: { k: "curly", c: "#c96a2c" }, stache: "#c96a2c", top: "#fbfbf6", bow: ROJO, apron: "#f4ecd6", legs: "#2c2a38", skin: "#fde3cc" };
