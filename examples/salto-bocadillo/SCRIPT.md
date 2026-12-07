# El bocadillo (an invented ski-jumping duel; the weight rule is real)

`salto_reel_es.mp4`: 33.0 s, 1080x1920, 30 fps, 990 frames, in one continuous camera move. It has whip pans only where time jumps.
Numbers of the final encode: see the end of this file.

User's order (2026-12-07, after the F1 reel): "Hazme otro Em este caso de esquiadores q hacen los saltos esos gigantes".

My reading, not the user's words:
- Ski jumping on a large hill.
- The same format as the regata and F1 reels:
  - one set and a camera that never cuts;
  - "si pasa esto, hacen esto" chains with no gaps;
  - the opening "¿Por qué pasa esto?";
  - a story that is easy to follow.

## Narration (es-ES-AlvaroNeural, +12 %)

1. ¿Por qué pasa esto? Se come un bocadillo justo antes de saltar... y vuela más que nadie.
2. Final de saltos de esquí. Erik, traje naranja. Timo, traje verde.
3. Si pesas menos, el aire te lleva más lejos.
4. Así que Timo deja de comer... y vuela más.
5. Si Timo vuela más, Erik tampoco come...
6. ...y vuela más todavía.
7. Y así, cada vez más flacos.
8. Espera... ¿y el bocadillo?
9. Verás: antes de saltar, te pesan. Si estás demasiado flaco, te cortan los esquís. Y con esquís cortos, no vuelas.
10. Timo, en los huesos: ¡tijeretazo!... y aterriza enseguida.
11. Erik se come el bocadillo, pasa el peso con los esquís enteros... y gana. Comiendo.

The hook is a flash-forward. Erik, very thin, munches a baguette on the start bar, fills out, pushes off and flies to 141 m.
The reel ends on the same jump.

## What is seen

| Frames | What happens |
|---|---|
| 0-123 | The hook: Erik on the bar with the sandwich, the jump, 141 m. |
| 124-233 | Both jumpers on the start deck, with sparkles at their names. |
| 234-305 | Timo's first jump: wind swirls under him ("el aire te lleva"), 120 m. |
| 306-344 | At the snack table, Timo refuses the cook's sandwich and gets thinner. |
| 345-395 | Timo's second jump, from mid-flight: 130 m. |
| 396-426 | Erik refuses the sandwich and gets thinner. |
| 427-456 | Erik's jump, from mid-flight: 135 m. |
| 457-505 | Both on the out-run, thinner at every beat (puffs, then bones over their heads). |
| 506-551 | "Espera...": the sandwich alone on its plate, with a "?". |
| 552-782 | "Verás:" Timo on the weigh-in scale. |
| 783-827 | Timo's short jump: lands at once, falls on his face, stars, 88 m. |
| 828-904 | Erik eats the sandwich, fills out, walks onto the scale. The needle goes to green, with a tick. His full-length skis sparkle. |
| 905-989 | Erik's winning jump past the hill-size line: 141 m, a "1" rosette and confetti. He munches the sandwich on the out-run. |

Details of "Verás:" (552-782):
- The needle swings into the red, with the alarm.
- Scissors hover over a dashed cut line on his skis.
- A "no flight" pictogram: a short drooping arc with a red cross.
- A close-up of his bony face.
- At "¡tijeretazo!" the skis are cut short and the piece flies off.

## The facts

- **The rule.** Since 2004 the FIS ties the maximum ski length to the jumper's body mass index.
  - The weight is taken at the hill, in the jumping suit (boots too at first).
  - A jumper under the limit must use shorter skis. Shorter skis mean less lifting area, so a shorter flight.
  - The limit was BMI 18.5 at first; it was 21 with the suit by 2018-19 (in the reel: "demasiado flaco").
- **Why.** Before the rule, lighter jumpers flew further, and many dieted hard.
  - Underweight jumpers fell from 22.8 % of the field at the 2002 Olympics to 8.7 % in 2004/05.
- **Real cases.** Jumpers have been disqualified at the weigh-in.
  - Alexandria Loutitt, for example, was 300 g too light at a World Cup event.
  - Jumpers do eat and drink before the weigh-in to make the limit.
- **Invented:** the two jumpers, their names and their duel, the distances, the cook, the snack table, the scale on the start deck and the hill.
  - Also invented: eating a sandwich right before the jump to pass the weigh-in.
- **Simplifications:**
  - "Te cortan los esquís" stands for "you must jump on shorter skis". Nobody cuts them with scissors; the rule sets the length allowed.
  - In the reel the cut happens at the scale.
  - The weigh-in is shown just before the jump.

Sources:
- SBS / Yahoo, "Olympics - Rule change ends weighty dilemma for athletes":
  https://www.sbs.com.au/news/article/olympics-rule-change-ends-weighty-dilemma-for-athletes/pce3mjvxk
- Sports Illustrated, "Skinny ski jumpers" (2010-02-17):
  https://www.si.com/more-sports/2010/02/17/skinny-skijumpers
- Sports Business Daily, "Ski jumping" (2018-02-20):
  https://www.sportsbusinessdaily.com/Global/Issues/2018/02/20/Olympics/Ski-Jumping.aspx
- University of Jyväskylä, "Is it still important to be light in ski jumping?".
- Cosmos, "Ski jumping, weight and the Winter Olympics disqualifications":
  https://cosmosmagazine.com/science/physics/ski-jumping-weight-winter-olympics-disqualifications
- NBC Sports On Her Turf, "Ski jumping and eating disorders":
  https://www.nbcsports.com/on-her-turf/news/ski-jumping-eating-disorders

## Pipeline

### `src/s`, TypeScript

- `story.ts`:
  - the hill profile, the in-run and the landing slope;
  - the five jumps, built from the hill's profile;
  - the thinness of each jumper over time;
  - the camera segments, with smooth blends and whip pans.
- `hill.ts` is generated by `blender/gen_hill_ts.py` from the set build's JSON (profile, 2 m ground grid, tree positions). It is not kept in the repo.
- `stage.ts`: the cards and the set controls (the scale's needle, the crowd). `fitCards` keeps the gag cards in the safe zone.
- `fxs.ts`:
  - The jumper card: a side-view doodle figure and its skis on one card, in the jump's vertical plane (a "wall" card), so the boots stay on the skis from any side camera.
    - Poses: on the bar, tuck, take-off, flight (V), telemark, glide, crash.
  - The gags: sandwich, distance board, wind, scissors, upright skis with a cut line, the "no flight" pictogram, tick, alarm, bone.
- `toon.ts` (from `examples/cabra-cubs`) gains:
  - a ski helmet with goggles pushed up;
  - a thinness factor (`thin`) and a leg-width factor (`legK`) for the suits;
  - the baguette held in the hand (`boca`, `boca1`, `boca2`).

### `blender/`, the Cycles set (`salto.py`, `hill.py`)

- The hill:
  - a 35° in-run with ice tracks, low side boards with ads, an orange girder, stairs and red columns;
  - the take-off table;
  - a landing hill (K 120, HS 137) with distance lines, number boards, nets and ad boards.
- The start deck: the bar, a red hut, the weigh-in scale with a big dial (the needle is a separate object posed per frame), the snack table and flags.
- Around the hill:
  - the judges' tower;
  - the stands with about 9,400 fans and an arch;
  - a forest of about 20,000 snowy spruces;
  - a village of painted chalets in the valley.
- The set build also writes the ground grid and the trees for the camera checks.

### Render, checks and sound

- `render.py` poses the needle and hides the set's 3D skis (unused: the skis are drawn on the jumper cards).
  - Full render: Cycles 4 spp + OIDN, about 23 s a frame, written as JPEG q97.
- Checks:
  - `safe.py` (safe zone);
  - the cameras against the ground grid and the tree positions;
  - contact sheets.
- `audio/mix_t.py`: the tarantella theme with these effects:
  - mountain wind, crowd;
  - bites, in-run hiss, take-off whooshes, landing thuds and cheers;
  - deflating and inflating;
  - the needle's clicks, the alarm buzz, scissor snips and the big snip, the crash, the stars;
  - the tick bell, the final cheer.

## Final numbers

- `salto_reel_es.mp4`: 33.0 s, 1080x1920, 30 fps, 990 frames, 28.7 MB.
- Encode: 2-pass x264 at 6800 kb/s, BT.709, light unsharp mask, +6 % saturation.
- Loudness -14.0 LUFS. True peak -1.5 dBFS in the mix, -1.2 dBFS after the AAC encode.
- Render: Cycles 4 spp + OIDN, about 23 s per full-resolution frame, written as JPEG q97.
- `preview.jpg` is a frame of the hook taken from the encode.
- Checked with `safe.py`, the camera/tree check and contact sheets of the test renders, the full render and the encode.
  Not watched in motion and not listened to.
- Known flaws:
  - The skis on the jumper cards cross the frame edges in places.
  - Faces leave the safe zone for a few frames during the whip pans and Erik's walk to the scale.
  - The upright skis at the scale go partly out of frame in the close-up on Timo.
