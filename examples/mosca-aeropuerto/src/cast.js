// The cast (own designs). Colours are saturated on purpose ("mucho color").
import { ctx, INK, S, P, ell, rr, fill, stroke, fs, line, quad, withT, clipTo, dark, light, alpha } from "./eng.js";
// Jos: head of cleaning, calm, ex-soldier. Blue overall, yellow rubber gloves, grey moustache.
export const JOS = { seed: 5, skin: "#f2b98a", rx: 104, ry: 92, hair: "side", hairCol: "#9aa3ad", fringeY: -66, spikes: [[-84, 26], [-60, 6], [60, 4], [86, 24]], browCol: "#6f7780", browW: 10,
  moustache: "#9aa3ad", nose: true, mouthY: 40, eyeGap: 38, stubble: null, sw: 66, bw: 84,
  outfit: { kind: "overall", col: "#2d6be3", bib: "#1f4fb8", sleeve: "#2d6be3", pants: "#1f4fb8", shoes: "#3a2a22", cuff: "#ffd400", collar: "#5c93ff",
    logo: (lean) => { rr(-30 + lean, 176, 60, 30, 6); fs("#ffffff", 4); ctx.fillStyle = "#e63946"; ctx.font = "800 22px Inter, sans-serif"; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText("JOS", lean, 192); } },
  gloves: "#ffd400" };
// the director: bun, red glasses, magenta suit
export const DIRA = { seed: 9, skin: "#ffd9b8", rx: 96, ry: 94, hair: "bun", hairCol: "#b5452c", fringeY: -40, spikes: [[-74, 16], [-40, -2], [-6, 12], [30, -8], [64, 8]], browCol: "#7a2c1c", browW: 7.5,
  glasses: { col: "#e63946", round: false }, lips: "#e63975", eyeGap: 40, sw: 58, bw: 70,
  outfit: { kind: "suit", col: "#d6336c", shirt: "#fff7e6", sleeve: "#d6336c", pants: "#8f1f4a", shoes: "#3a1626", cuff: "#fff7e6" }, earrings: "#ffd400" };
// the traveller: curly hair, flowered shirt
export const VIA = { seed: 14, skin: "#b8794a", rx: 100, ry: 96, hair: "afro", hairCol: "#2a1c16", browCol: "#2a1c16", stubble: "#8a5632", eyeGap: 40, sw: 62, bw: 80,
  outfit: { kind: "shirt", col: "#ff8a3d", pattern: "dots", pcol: "#fff3a0", sleeve: "#ff8a3d", short: true, pants: "#2fa58a", shoes: "#ffffff", collar: "#ffb36b", buttons: "#ffffff" } };
// the row of men
export const SUIT = { seed: 21, skin: "#f6c9a0", rx: 96, ry: 96, hair: "short", hairCol: "#3a2a22", glasses: { col: "#33303a", round: true }, eyeGap: 38,
  outfit: { kind: "suit", col: "#3b4a9a", shirt: "#ffffff", tie: "#ffd400", sleeve: "#3b4a9a", pants: "#2a356e", shoes: "#1d1420" } };
export const OLD = { seed: 30, skin: "#f0c2a2", rx: 98, ry: 90, hair: "bald", moustache: "#f4f1ea", browCol: "#c9ccd1", nose: true, mouthY: 40, eyeGap: 38,
  outfit: { kind: "shirt", col: "#7bc96f", pattern: "check", pcol: "#eaffd8", sleeve: "#7bc96f", pants: "#8a6a4a", shoes: "#3a2a22", buttons: "#ffffff" } };
export const KID = { seed: 37, skin: "#8a5a3c", rx: 98, ry: 96, hair: "spiky", hairCol: "#1d1420", browCol: "#1d1420", eyeGap: 40,
  outfit: { kind: "hoodie", col: "#9b5de5", sleeve: "#9b5de5", pants: "#3b4a6b", shoes: "#ffffff" } };
export const BEARD = { seed: 44, skin: "#f4cfa8", rx: 100, ry: 94, hair: "short", hairCol: "#c4682b", stubble: "#c4682b", browCol: "#9a4f1e", eyeGap: 40, fringeY: -44,
  outfit: { kind: "tee", col: "#f15bb5", sleeve: "#f15bb5", pants: "#2b2f3a", shoes: "#ffd400" } };
// the pilot: cap, aviator glasses
export const PIL = { seed: 50, skin: "#f6c9a0", rx: 98, ry: 94, hair: "short", hairCol: "#5a3b2a", fringeY: -52, glasses: { col: "#c9a227", round: true }, eyeGap: 40, nose: true, mouthY: 42,
  outfit: { kind: "shirt", col: "#ffffff", sleeve: "#ffffff", short: false, tie: "#1d2b53", pants: "#1d2b53", collar: "#ffffff", cuff: "#1d2b53" },
  hat: () => { S([[-104, -52], [-90, -112], [0, -134], [90, -112], [104, -52], [0, -66]], true, 0.5); fs("#1d2b53", 6.5); P([[-110, -50], [0, -64], [110, -50], [120, -30], [0, -44], [-120, -30]]); fs("#101a36", 6); rr(-98, -66, 196, 16, 6); fs("#ffd400", 4.5); S([[-16, -98], [0, -112], [16, -98], [0, -82]], true, 0.3); fs("#ffd400", 4); } };
