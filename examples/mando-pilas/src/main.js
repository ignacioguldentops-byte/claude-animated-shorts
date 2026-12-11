import * as E from "./eng.js";
import { drawFrame, TOTAL, SHOTS } from "./show.js";
window.TOTAL = TOTAL; window.SHOTS = SHOTS;
let ready = false;
window.drawFrame = (f) => { if (!ready) { E.setCtx(document.getElementById("c").getContext("2d")); ready = true; } drawFrame(f); };
