// "El cesto": timeline (voice_z timing), sets and cameras. Blender coordinates: Z up, metres.
// Sets (one .blend each): lav (the kit man's laundry: folding table at y 0.5..1.2, machines on the back wall y 2.5),
// vest (the dressing room: cubbies on the back wall y 2.5, door on the right wall), pas (the corridor along x, dressing
// room door at x 0 on the +y wall, tunnel mouth at +x), dentro (inside the basket).
import { TOTAL as T_ } from "./timing";
export const FPS = 30;
export const TOTAL = T_;
export type V3 = [number, number, number];
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const u = clamp01(x); return u * u * u * (u * (u * 6 - 15) + 10); };
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const lerp3 = (a: V3, b: V3, t: number): V3 => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
export const ramp = (f: number, a: number, b: number) => clamp01((f - a) / (b - a));

export type SetId = "lav" | "vest" | "pas" | "dentro";
export type ShotDef = { id: number; a: number; b: number; set: SetId };
export const SHOTS: ShotDef[] = [
  { id: 1, a: 0, b: 84, set: "lav" },        // hook: a laundry basket nearly killed Mourinho
  { id: 2, a: 84, b: 138, set: "lav" },      // Stuart is the kit man
  { id: 3, a: 138, b: 236, set: "lav" },     // washes shirts, folds socks, nothing ever happens to him
  { id: 4, a: 236, b: 302, set: "vest" },    // until April 2005
  { id: 5, a: 302, b: 358, set: "vest" },    // Champions League quarter-final against Bayern
  { id: 6, a: 358, b: 414, set: "pas" },     // and his manager, Jose Mourinho
  { id: 7, a: 414, b: 514, set: "pas" },     // is banned: neither the bench nor the dressing room
  { id: 8, a: 514, b: 630, set: "pas" },     // but he sneaks into the dressing room at midday, seven hours before
  { id: 9, a: 630, b: 704, set: "vest" },    // and stays hidden until the players arrive
  { id: 10, a: 704, b: 764, set: "vest" },   // wait... and how does he get out?
  { id: 11, a: 764, b: 846, set: "vest" },   // Stuart puts him in the laundry basket
  { id: 12, a: 846, b: 908, set: "vest" },   // with the lid a little open so he can breathe
  { id: 13, a: 908, b: 988, set: "pas" },    // but the inspectors follow them down the corridor
  { id: 14, a: 988, b: 1032, set: "pas" },   // and Stuart shuts the lid
  { id: 15, a: 1032, b: 1146, set: "dentro" }, // inside, among sweaty socks, he runs out of air
  { id: 16, a: 1146, b: 1226, set: "lav" },  // when they finally open the basket he comes out half dead
  { id: 17, a: 1226, b: 1278, set: "vest" }, // Chelsea won 4-2
  { id: 18, a: 1278, b: 1350, set: "lav" },  // it took him fourteen years to confess
  { id: 19, a: 1350, b: 1454, set: "pas" },  // the manager who introduced himself saying "I am special"
  { id: 20, a: 1454, b: TOTAL, set: "pas" }, // left the dressing room with the laundry
];
export const shotAt = (f: number) => SHOTS.find((s) => f >= s.a && f < s.b) ?? SHOTS[SHOTS.length - 1];

// ---------------- beats (frames, from the narration) ----------------
export const W = {
  mata: 33, cesto0: 45, ropa0: 58, stuart: 88, utillero: 108, lava: 138, dobla: 170, nunca: 201, nada: 222,
  hasta: 238, abril: 250, cuartos: 305, champions: 322, bayern: 343, entrenador: 365, mourinho: 386, sancionado: 418, nopuede: 446, banquillo: 472, vestuario: 494,
  pero: 518, cuela: 541, mediodia: 568, siete: 585, escondido: 645, llegan: 668, espera: 708, como: 727,
  veras: 766, mete: 792, cesto: 808, tapa: 849, respire: 890, pasillo: 928, siguen: 943, uefa: 975, cierra: 1000, tapa2: 1012,
  dentro: 1035, calcetines: 1060, sinaire: 1112, cuando: 1150, abren: 1172, medio: 1196, gano: 1240, cuatro: 1252,
  catorce: 1303, confesar: 1326, asi: 1354, presento: 1396, soy: 1430, salio: 1457, colada: 1488,
};

// ---------------- cameras ----------------
export type Cam = { pos: V3; look: V3; fov: number; roll: number };
type Key = { f: number; pos: V3; look: V3; fov?: number; roll?: number; e?: "s" | "o" | "cut"; d?: number };
const outE = (x: number) => { const u = clamp01(x); return 1 - (1 - u) ** 3.2; };
const path = (keys: Key[], f: number, creep = 0.0016): Cam => {
  let i = 0; while (i + 1 < keys.length && f >= keys[i + 1].f - (keys[i + 1].e === "cut" ? 0 : keys[i + 1].d ?? 14)) i++;
  const k = keys[i];
  let pos = k.pos, look = k.look, fov = k.fov ?? 45, roll = k.roll ?? 0;
  if (i > 0 && k.e !== "cut" && f < k.f) {
    const p = keys[i - 1], d = k.d ?? 14, t = (f - (k.f - d)) / d, e = k.e === "s" ? smooth(t) : outE(t);
    const hold0 = Math.max(0, (k.f - d) - p.f), z0 = 1 - Math.min(0.12, hold0 * creep);
    const pp = lerp3(p.look, p.pos, z0);
    pos = lerp3(pp, k.pos, e); look = lerp3(p.look, k.look, e); fov = lerp(p.fov ?? 45, fov, e); roll = lerp(p.roll ?? 0, roll, e);
    return { pos, look, fov, roll };
  }
  const hold = Math.max(0, f - k.f), z = 1 - Math.min(0.12, hold * creep);
  pos = lerp3(look, pos, z);
  return { pos, look, fov, roll };
};
export const KICKS: number[] = [W.cesto0 + 2, W.sancionado, W.banquillo, W.vestuario, W.llegan + 4, W.como, W.cesto + 6, W.cierra, W.abren + 6, W.cuatro, W.soy + 2, W.colada + 2];
const kick = (f: number) => { for (const k of KICKS) { const d = f - k; if (d >= 0 && d < 7) return (d % 2 ? -1 : 1) * 0.035 * (1 - d / 7); } return 0; };

// ---------------- fixed places ----------------
export const STU_LAV: V3 = [0.15, 1.45, 0];            // behind the folding table
export const B_HOOK: V3 = [0.05, -0.75, 0.1];           // basket (x, y, yaw) in the hook
export const B_PARK: V3 = [1.75, -0.2, 0.25];           // parked in the laundry
export const B_VEST: V3 = [1.1, -1.35, 0.0];            // where he climbs in
export const B_OPEN: V3 = [0.25, -0.75, 0.06];          // where it is opened in the laundry
export const M_PAS: V3 = [1.0, 0.1, 0];                 // Mourinho in the corridor
/** basket position in the corridor shots (x along the corridor) */
export const bx13 = (f: number) => lerp(3.4, 0.9, ramp(f, 908, 988));
export const bx20 = (f: number) => lerp(0.6, 4.6, ramp(f, 1454, 1543));

export const SAFE = 1.12;
export const camAt = (id: number, f: number): Cam => {
  let cam: Cam;
  switch (id) {
    case 1: cam = path([ // the rattling basket; crash in at "cesto"
      { f: 0, pos: [0.65, -3.4, 1.7], look: [0.08, -0.5, 0.95], fov: 56, roll: 0.02 },
      { f: W.cesto0 + 2, d: 7, pos: [0.4, -3.4, 1.45], look: [0.08, -0.75, 1.1], fov: 50, roll: -0.01 },
    ], f); break;
    case 2: cam = path([ // Stuart at his folding table
      { f: 84, pos: [-1.3, -3.3, 1.75], look: [0.1, 1.4, 1.3], fov: 54 },
      { f: 136, d: 50, e: "s", pos: [-0.6, -2.4, 1.6], look: [0.15, 1.45, 1.35], fov: 46 },
    ], f); break;
    case 3: cam = path([ // closer: washing, folding, nothing happens
      { f: 138, pos: [0.75, -1.9, 1.5], look: [0.1, 1.45, 1.38], fov: 46 },
      { f: 232, d: 92, e: "s", pos: [0.55, -1.5, 1.5], look: [0.12, 1.45, 1.4], fov: 46 },
    ], f); break;
    case 4: cam = path([ // the dressing room before the big night
      { f: 236, pos: [1.2, -3.3, 2.1], look: [0.0, 1.5, 1.2], fov: 56 },
      { f: 300, d: 62, e: "s", pos: [0.5, -3.0, 1.75], look: [0.0, 1.6, 1.3], fov: 54 },
    ], f); break;
    case 5: cam = path([ // the cup; the shirts collide at "Bayern"
      { f: 302, pos: [-0.5, -3.1, 1.6], look: [0.0, 1.2, 1.5], fov: 50 },
      { f: W.bayern + 2, d: 7, pos: [-0.2, -2.8, 1.6], look: [0.0, 1.2, 1.55], fov: 53 },
    ], f); break;
    case 6: cam = path([ // the manager, low angle, slow push
      { f: 358, pos: [-2.9, -0.55, 1.05], look: [1.0, 0.1, 1.25], fov: 46 },
      { f: 412, d: 52, e: "s", pos: [-1.8, -0.4, 1.12], look: [1.0, 0.1, 1.32], fov: 44 },
    ], f); break;
    case 7: cam = path([ // banned
      { f: 414, pos: [-2.7, 0.1, 1.45], look: [1.0, 0.1, 1.3], fov: 50 },
      { f: W.sancionado, d: 4, pos: [-2.4, 0.1, 1.45], look: [1.0, 0.1, 1.38], fov: 50 },
      { f: 510, d: 80, e: "s", pos: [-2.2, 0.1, 1.45], look: [1.0, 0.1, 1.42], fov: 50 },
    ], f); break;
    case 8: { // he tiptoes to the door: the camera backs away in front of him
      const x = lerp(-4.6, 0.25, ramp(f, 518, 602));
      cam = { pos: [x + 3.6, -0.75, 1.35], look: [x + 0.2, 0.5, 1.32], fov: 48, roll: 0 }; break;
    }
    case 9: cam = path([ // hidden behind the tactics board; the players walk in
      { f: 630, pos: [-0.2, -1.2, 1.55], look: [-1.25, 1.6, 1.3], fov: 46 },
      { f: W.llegan + 6, d: 8, pos: [-2.6, -2.6, 1.65], look: [0.1, 0.3, 1.3], fov: 56 },
    ], f); break;
    case 10: cam = path([ // "wait...": eyes at the porthole
      { f: 704, pos: [-1.3, 0.35, 1.55], look: [3.4, -2.05, 1.4], fov: 50 },
      { f: W.como, d: 6, pos: [-1.1, 0.25, 1.55], look: [3.4, -2.05, 1.45], fov: 53 },
    ], f); break;
    case 11: cam = path([ // into the basket
      { f: 764, pos: [-2.5, -3.3, 1.7], look: [0.9, -1.3, 1.05], fov: 56 },
      { f: W.cesto + 8, d: 7, pos: [-2.0, -3.2, 1.6], look: [1.05, -1.3, 1.15], fov: 52 },
    ], f); break;
    case 12: cam = path([ // the lid comes down, a gap to breathe
      { f: 846, pos: [-1.1, -3.3, 1.3], look: [1.22, -1.35, 1.0], fov: 58 },
      { f: 904, d: 56, e: "s", pos: [-1.0, -3.2, 1.25], look: [1.22, -1.35, 1.0], fov: 55 },
    ], f); break;
    case 13: { // the convoy comes down the corridor towards us
      const x = bx13(f);
      cam = { pos: [x - 3.4, -0.75, 1.3], look: [x + 0.6, 0.05, 1.12], fov: 47, roll: 0 }; break;
    }
    case 14: cam = path([ // the lid slams
      { f: 988, pos: [-1.9, -0.6, 1.4], look: [1.6, 0.05, 1.1], fov: 52 },
      { f: W.cierra + 1, d: 4, pos: [-1.6, -0.6, 1.4], look: [1.6, 0.05, 1.1], fov: 50 },
    ], f); break;
    case 15: cam = path([ // inside
      { f: 1032, pos: [0.1, -2.5, 1.15], look: [0.0, 0.3, 0.95], fov: 48 },
      { f: 1142, d: 108, e: "s", pos: [0.0, -2.3, 1.12], look: [0.0, 0.3, 1.02], fov: 47 },
    ], f); break;
    case 16: cam = path([ // the basket is opened
      { f: 1146, pos: [-2.0, -3.2, 1.55], look: [0.5, -0.7, 1.0], fov: 50 },
      { f: W.abren + 6, d: 7, pos: [-1.8, -3.1, 1.5], look: [0.5, -0.72, 1.2], fov: 50 },
    ], f); break;
    case 17: cam = path([ // 4-2: the dressing room goes wild
      { f: 1226, pos: [0.5, -3.3, 1.7], look: [0.0, 1.0, 1.45], fov: 58 },
      { f: W.cuatro, d: 6, pos: [0.3, -3.2, 1.65], look: [0.0, 1.0, 1.5], fov: 57 },
    ], f); break;
    case 18: cam = path([ // fourteen years of silence
      { f: 1278, pos: [0.0, -3.4, 1.6], look: [0.58, 0.3, 1.25], fov: 54 },
      { f: 1348, d: 68, e: "s", pos: [0.15, -3.2, 1.58], look: [0.62, 0.3, 1.3], fov: 53 },
    ], f); break;
    case 19: cam = path([ // "I am special": heroic low angle
      { f: 1350, pos: [-1.9, -0.6, 0.85], look: [1.0, 0.1, 1.32], fov: 48 },
      { f: W.soy + 2, d: 7, pos: [-1.5, -0.5, 0.95], look: [1.0, 0.1, 1.45], fov: 50 },
    ], f); break;
    default: { // out of the dressing room and away with the laundry: the camera backs away in front of the basket
      const x = bx20(f), z = smooth(ramp(f, W.colada, W.colada + 8));
      cam = { pos: [x + 3.3, 0.85, 1.3], look: lerp3([x - 0.4, 0.05, 1.05], [x, 0.36, 1.0], z), fov: lerp(50, 31, z), roll: 0 }; break;
    }
  }
  // every framing is opened by SAFE so that faces and gag cards stay inside the phone-safe zone (platforms crop the edges)
  return { ...cam, fov: (360 / Math.PI) * Math.atan(Math.tan((cam.fov * Math.PI) / 360) * SAFE), roll: cam.roll + kick(f) };
};
