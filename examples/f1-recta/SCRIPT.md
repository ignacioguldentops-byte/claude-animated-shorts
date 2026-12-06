# La recta (an invented F1 duel; the DRS rule is real)

`f1_reel_es.mp4`: 31.5 s, 1080x1920, 30 fps, 944 frames in one continuous camera move with no cuts.
Numbers of the final encode: see the end of this file.

User's order (2026-12-06, dictated, after the regata reel): "Hazme uno exactamente como este que has hecho, mismo formato,
mismo todo, pero bueno, que no sea de barcos, que sea de coches de carreras de Fórmula 1."

My reading, not the user's words: the regata's format kept as it was.
- One set (a circuit) and one camera that never cuts. It flies round the two cars, with whip pans only where race time
  jumps (hook to race).
- The narration is a chain of "si pasa esto, hacen esto" lines. The voice stays at +12 %, with pauses of 0.14 s
  (0.3 s before "Espera...").
- "Verás:" freezes the race (bullet time). The camera flies to the detection line, down the DRS zone to the finish and back.

## Narration (es-ES-AlvaroNeural, +12 %)

1. Si frenas en plena recta, puedes ganar una carrera de Fórmula 1.
2. Última vuelta. Leo, coche amarillo. Dani, coche morado.
3. Si vas a menos de un segundo del de delante, abres el alerón.
4. Si abres el alerón, vuelas.
5. Si vuelas, adelantas.
6. Si te adelantan, el alerón lo abre el otro.
7. Si lo abre el otro, te vuelve a adelantar.
8. Y en la última recta... ¡los dos frenan!
9. Espera... ¿frenar, en una carrera?
10. Verás: si pasas esa raya justo detrás, abres el alerón hasta la meta. Y ninguno quería pasarla delante.
11. Leo frena más. Dani pasa la raya primero...
12. Leo abre el alerón... y gana. Frenando.

The hook is a flash-forward: both cars braking hard in mid-straight, then Leo snatching the win at the line.

## The facts

- **DRS** (drag reduction system) is a flap in the rear wing. When it opens, drag falls and the car goes faster on the
  straight.
  - A driver may open it only in the designated zones, and only if they were less than one second behind the car ahead
    at the detection point before the zone (FIA Formula 1 Sporting Regulations).
  - The detection point is a line on the track. Whoever crosses it second, within a second, gets the flap; the leader
    does not.
- **Jeddah, Saudi Arabian GP 2022:** Verstappen and Leclerc fought over the last laps. On the run to the last detection
  point, both lifted and braked so as not to cross it first, and Verstappen locked a wheel doing it. Verstappen won by
  getting DRS without losing momentum on lap 47 of 50.
  - For 2023 the FIA moved that detection point to after the last corner, to end the cat-and-mouse game.
- **Simplifications:**
  - The reel puts the detection line on the last straight with the finish in the DRS zone right after it.
  - The race is a two-car duel on an invented circuit.
- **Invented:** the drivers, the names, the cars, the teams and the circuit.

Sources: The Race, "Verstappen/Leclerc 'smart tricks' contained DRS lesson for F1"; Autosport, "How Verstappen learned to
combat Leclerc's detection zone tactics in Saudi thriller"; Motorsport Week, "FIA intervenes to end DRS cat-and-mouse
games at Jeddah" (2023-03-15).

## Pipeline

- `src/r`, TypeScript:
  - `race.ts`: the paperclip track and the two cars, integrated from speed and lateral-offset programmes.
    - The programmes were solved in `tools/solve_race.py`, with `tools/race.py` as the Python twin, so that each beat
      lands on its word: the passes, the braking, Dani over the line at "pasa" and Leo's win at "gana".
    - It also gives the per-car rig values: steering, pitch, DRS flap, brake light.
  - `story.ts`: the timeline and race time (the flash-forward, the freeze).
    - The camera keys, plus a framing guard (`frameFix`) that pans the camera or pulls it back so the drivers stay in the
      safe zone.
    - A clamp that keeps a low camera inside the debris fences.
  - `stage.ts`: the drivers (helmeted busts in the cockpits), the pit-wall crews, the marshal and the gag cards.
    - `fitCards` slides or shrinks any gag card that would leave the safe zone.
  - `cast.ts`, `fxf.ts` (stopwatch, DRS flap, wings, pause/play, the glowing line, the DRS-zone chevrons, overtaking
    arrows, pointing gloves, chequered flag), plus the racing helmet in `toon.ts`.
- `blender/circuito*.py`: the Cycles set. It has:
  - a circuit with two straights joined by a U-turn, kerbs, walls, debris fences and run-off;
  - the DRS detection line with its board and an overhead banner, and the finish gantry;
  - a pit building and pit wall, four grandstands with about 19,000 fans, and a colourful hill town;
  - two rigged F1 cars, the yellow "8" and the purple "5". The rig covers wheel spin, steering, the DRS flap and the rain
    light.
- `render.py` poses the cars per frame. The full render is written as JPEG q97 because the disk was nearly full;
  the frames are re-encoded by x264 anyway.
- Checks:
  - `safe.py`: the safe zone.
  - `tools/camclear.py`: the camera never inside or grazing a car.
  - The car-to-car overlap check: the closest the cars come is 3.0 m between centres.
- `audio/mix_t.py`: the tarantella theme. Under it:
  - engines driven by each car's speed and distance to the camera, with doppler;
  - gear shifts, tyre screeches at the braking, the crowd, DRS flap whooshes;
  - the pause thud and the play sweep, the stopwatch ticks and the finish cheer.

## Final numbers

- `f1_reel_es.mp4`: 31.5 s, 1080x1920, 30 fps, 944 frames, 29.2 MB.
- Encode: 2-pass x264 at 7300 kb/s, BT.709, light unsharp mask, +6 % saturation.
- Loudness -14.0 LUFS. True peak -1.5 dBFS in the mix, -1.3 dBFS after the AAC encode.
- Render: Cycles 6 spp + OIDN, about 16-20 s per full-resolution frame, written as JPEG q97.
- `preview.jpg` is a frame of the hook taken from the encode.
- Checked on contact sheets of the rendered frames and of the encode. Not watched in motion and not listened to.
