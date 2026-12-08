# El traje de su padre (an invented ski-jumping duel; the suit rule is real)

`traje_reel_es.mp4`: 31.1 s, 1080x1920, 30 fps, 934 frames, on the ski-jump set of `examples/salto-bocadillo/`.
The camera never cuts: it uses whip pans where time jumps and smooth blends otherwise.

User's order (2026-12-07):

> Haz uno acerca de los esquiadores que tienen que hacer saltos gigantescos de estos enormes. Lo mismo con la misma dinámica de que la cámara se vaya moviendo y demás. Pero hazlo que tenga un gancho inicial, es decir, por ejemplo, el de la escoba ha sido buenísimo, se ha triunfado mucho. ¿Qué pasaría si un esquiador pierde una pierna en pleno vuelo? ¿Qué pasaría si un esquiador... ¿sabes? Algo así, ¿vale?

My reading, not the user's words:
- A "¿Qué pasaría si un saltador...?" first line about something absurd and visual.
- The same moving camera and "si pasa esto, hacen esto" chain as the regata, F1 and bocadillo reels.
- The "pierde una pierna" line was an example of the form, not the story.
- The everyday object is the father's suit, and the grandmother's hot wash is the payoff, echoing the broom reel's grandmother.

## Narration (es-ES-AlvaroNeural, +12 %)

0. ¿Qué pasaría si un chaval salta con el puto traje de su padre?
1. Mundial de saltos. Lars, traje rojo. Bruno, traje amarillo.
2. Si el traje te queda grande, hace de ala...
3. ...y con alas, vuelas más.
4. Así que Bruno se lo agranda... y vuela más.
5. Si Bruno vuela más, Lars se pone el traje de su padre...
6. ...y vuela más todavía.
7. Y así, trajes cada vez más grandes.
8. Espera... ¿y por qué no lo hace todo el mundo?
9. Verás: al bajar, te miden el traje. Si te sobra un dedo de tela... descalificado.
10. Lars vuela como nunca... y al medirle: ¡fuera!
11. Y gana Bruno... porque su abuela le lavó el traje con agua caliente. Y encogió.

The hook (v2, the user's order of 2026-12-08: "¿qué pasaría si un chaval salta con el puto traje de su padre? ... dale más gancho
... que sea aún más surrealista lo del traje"): Lars sits on the bar in his father's huge suit; at the take-off the suit blows up
into a giant red-and-blue balloon with a "5" on it, only his head, gloves and boots sticking out, and he floats up over the
trees, laughing, while a board shows "999 m". It is the absurd "what if"; the real answer (disqualified) comes at "Verás:".

## What is seen

| Frames | What happens |
|---|---|
| 0-82 | The hook: Lars in the huge suit on the bar ("?"), the in-run; at the take-off the suit blows up into a balloon (puffs, stitches popping) and he floats up past the trees; "999 m". |
| 83-190 | Both jumpers on the start deck in fitted suits, with sparkles at their names. |
| 191-292 | Bruno's jump in a slightly loose suit: the cloth balloons and the wind swirls under it. 125 m. |
| 293-330 | At the sewing table (a sewing machine, bolts of cloth, a dress form), Bruno stitches; puff, the suit is bigger. |
| 331-351 | Bruno lands further: 138 m. |
| 352-427 | On the deck, Lars sees "138 m" ("!"). His father, a big man in the same red suit, points at it; puff. Lars is in the huge suit and the father shivers in vest and shorts. |
| 428-460 | Lars flies with the suit full of air: 150 m. |
| 461-518 | On the out-run, by the control cabin, both suits grow puff by puff into tents. |
| 519-580 | "Espera...": the controller, frozen by the cabin with his tape measure, "?". The music drops out. |
| 581-709 | "Verás:" A third jumper in a loose suit walks in. The tape measure stretches across his suit, then a close-up card of fingers pinching a fold of spare cloth. "descalificado": a red cross, the cabin lamp flashes red, an alarm buzz. |
| 710-745 | Lars's biggest jump, with the tent-sized suit: 185 m. |
| 746-780 | At the cabin he is measured: a pinch, a red cross, the alarm. |
| 781-933 | Bruno in a shrunk suit (short sleeves and legs, belly showing) is measured: a tick, a "1" rosette, confetti. The controller walks off and his grandmother walks in. A washing machine card shows the yellow suit spinning in hot water, then shrinking at "encogió". |

## The facts

- **The rule.** The FIS equipment rules say a jumping suit must fit the body closely. Suits are checked after the jump, and a suit too big anywhere disqualifies the jump.
  - A bigger suit is a bigger surface: more lift, a longer flight.
- **Real cases.**
  - At the 2022 Olympics, five women were disqualified in the first mixed team event because their suits were too big.
  - At the same Games, Matthew Rowley (Canada) and Anders Johnson (USA) were disqualified from the large hill for the same reason.
- **Invented:** the jumpers, their names, the duel, the distances, the father's suit, the sewing table, the grandmother and the hot wash.
- **Simplified:**
  - The control is shown at a cabin on the out-run, with a tape measure and a pinch.
  - "Un dedo de tela" stands for the few centimetres the rules allow.

Sources:
- NPR, "5 women ski jumpers are disqualified at the Olympics over their jumpsuits" (2022-02-08):
  https://www.npr.org/2022/02/08/1079212805/women-ski-jumpers-disqualified-olympics-jumpsuits
- Sports Illustrated, "Five Olympic ski jumpers disqualified due to concerns over jumpsuits" (2022-02-09):
  https://www.si.com/olympics/2022/02/09/winter-olympics-ski-jumping-disqualifications-jumpsuits
- NBC Sports On Her Turf, "Ski jumping suit violations, 2022 Winter Olympics":
  https://www.nbcsports.com/on-her-turf/news/ski-jumping-suit-violations-2022-winter-olympics
- theScore, "Ski jumpers Rowley (Canada), Johnson (USA) disqualified from large hill for suit violations":
  https://www.thescore.com/wolym/news/432599
- FIS, "FIS ski jumping committee reviews equipment rules aiming to enhance athlete safety":
  https://www.fis-ski.com/ski-jumping/news/2025-26/fis-ski-jumping-committee-reviews-equipment-rules-aiming-to-enhance-athlete-safety

## Pipeline (based on `examples/salto-bocadillo/`)

### `src/s`, TypeScript

- `toon.ts` gains:
  - `baggy`, a suit too big: a wider torso, loose trouser legs with folds, wide sleeves that hang past the hands, sagging folds on the chest;
  - `tight`, a shrunk suit: bare forearms and ankles, a belly band.
- `fxs.ts`: the jumper card gains `sailBag`, a bag of cloth round the body that balloons on the back in flight.
  - Its size is the suit's bagginess times the pose's `sail` value; `flap` makes the edge flutter.
- `fxb.ts`: the hook's balloon suit (a wobbling ball of suit cloth with seams, a patch and the bib number; the head drawn 1.7x on top).
- `fxt.ts`: the new gags:
  - needle and thread;
  - tape measure;
  - fingers pinching spare cloth, with a double arrow;
  - the red cross;
  - the washing machine (spin, steam, a red thermometer, the suit shrinking);
  - a hanger (unused).
- `cast.ts`: Lars, Bruno, the third jumper, the father (in the suit, then in vest and shorts), the grandmother and the controller.
  - `traje(c, k, tight)` sets the bagginess.
- `story.ts`: the jumps (`hook`, `b1`, `b2`, `l1`, `l2`), the bagginess of each suit over time (`bagL`, `bagB`), the camera segments and the cabin marks.
- `stage.ts`: the 13 segments.

### `blender/salto.py`, the set

These are the changes to the bocadillo set:
- The weighing scale is gone.
- The deck has a wooden bench and a coat rack with spare suits.
- The snack table is now a sewing table: a sewing machine, bolts of cloth, spools, a pincushion and a dress form.
- The control cabin stands on the out-run. It is blue with white trims, a yellow door, a striped measuring wall, a window, an orange lamp, a table with a tape measure, and striped barriers.

### Render, checks and sound

- `render.py`: Cycles 4 spp + OIDN, JPEG q97.
- `safe.py`: the safe-zone check.
- `audio/mix_t.py`: the tarantella theme with these effects:
  - cloth flaps, inflating suits, stitches, the tape pulled out, the alarm buzz;
  - the washing-machine hum and splash;
  - cheers and bells.

## Final file

- `traje_reel_es.mp4` (v2, balloon hook): 27.9 MB, 934 frames (31.13 s), H.264 2-pass at 7100k, BT.709 tags, AAC; loudness −14.0 LUFS.
- `preview.jpg`: the frame at 1.6 s (the father's suit blown up into a balloon round Lars).
- Only frames 0-82 (the hook), the first voice line and the hook's sounds changed; frames 83-933 are the v1 render.

Known flaws (seen on stills and contact sheets; the reel was not watched in motion or listened to before delivery):
- On whip-pan frames, skis and raised arms cross the safe-zone margins for a few frames.
- In the names, dad and measuring shots, a raised arm sits 5-7 % from the side edge (the rule asks for 8 %).
- The father's vest shot and the cabin shots are well lit but flatter than the hill shots.
