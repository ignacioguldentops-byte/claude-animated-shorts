// v2 (user 2026-12-06): the new narration is longer in places. The staging (race, camera, gags) is still written in the frames
// of the first cut ("old" frames); each new frame f plays the old frame oldOf(f), a smooth monotone time warp through anchors
// that put each beat on its new word. New gags are timed on N (new word frames) with the current new frame in CUR.fn.
import { TOTAL } from "./timing";
export const NEW_TOTAL = TOTAL;
/** [new frame, old frame] */
const A: [number, number][] = [
  [0, 0], [76, 52], [97, 71], [110, 100], [120, 110], [140, 128], [176, 166], [210, 200],   // hook (whips at old 52, 102), names
  [354, 298], [400, 351], [484, 446], [516, 480],                                           // Leo presses, passes; Dani presses, passes
  [586, 538], [600, 552], [661, 613],                                                       // both brake, "Espera", "Verás" (freeze)
  [717, 649], [781, 713], [802, 745], [842, 773],                                           // the line, the finish, "nadie", live again
  [879, 809], [915, 822], [946, 849], [976, 876], [1044, 944],                              // Dani over the line, Leo, the button, the win
];
// Fritsch-Carlson monotone cubic
const n = A.length, dx = A.slice(1).map((a, i) => a[0] - A[i][0]), sl = A.slice(1).map((a, i) => (a[1] - A[i][1]) / dx[i]);
const m = A.map((_, i) => (i === 0 ? sl[0] : i === n - 1 ? sl[n - 2] : sl[i - 1] * sl[i] <= 0 ? 0 : (3 * (dx[i - 1] + dx[i])) / ((2 * dx[i] + dx[i - 1]) / sl[i - 1] + (dx[i] + 2 * dx[i - 1]) / sl[i])));
export const oldOf = (f: number) => {
  if (f <= 0) return 0; if (f >= A[n - 1][0]) return A[n - 1][1] + (f - A[n - 1][0]);
  let i = 0; while (A[i + 1][0] < f) i++;
  const h = dx[i], t = (f - A[i][0]) / h, t2 = t * t, t3 = t2 * t;
  return (2 * t3 - 3 * t2 + 1) * A[i][1] + (t3 - 2 * t2 + t) * h * m[i] + (-2 * t3 + 3 * t2) * A[i + 1][1] + (t3 - t2) * h * m[i + 1];
};
export const CUR = { fn: 0 };
/** new word frames (voice/words_D.txt) */
export const N = {
  por: 4, frenan0: 42, gana0: 79,
  ultima: 110, leo: 136, dani: 174,
  regla: 210, menos: 239, segundo: 254, delante: 273, boton: 309, velocidad: 321, extra: 333,
  leo1: 343, aprieta: 354, acelera: 370, adelanta: 389,
  ahora: 404, daniD: 416, detras: 435, menos2: 451, segundo2: 467, aprieta2: 479, boton2: 496, adelanta2: 512,
  ultima2: 553, frenan: 586, espera: 600, frenar: 619,
  veras: 661, boton3: 681, reparte: 694, raya: 717, pasas: 737, segundo3: 745, tuyo: 764, meta: 781, nadie: 802, primero0: 829,
  leo2: 842, frena: 850, dani2: 871, pasa: 879, raya2: 890, primero: 898,
  leo3: 911, pasa3: 918, segundo4: 926, aprieta3: 944, boton4: 960, gana: 976, frenando: 988,
};
