# La recta (an invented F1 duel; the DRS rule is real)

`f1_reel_es.mp4` (v2): 34.8 s, 1080x1920, 30 fps, 1044 frames in one continuous camera move with no cuts.
Numbers of the final encode: see the end of this file.

User's order (2026-12-06, dictated, after the regata reel): "Hazme uno exactamente como este que has hecho, mismo formato,
mismo todo, pero bueno, que no sea de barcos, que sea de coches de carreras de Fórmula 1."

My reading, not the user's words: the regata's format kept as it was.
- One set (a circuit) and one camera that never cuts. It flies round the two cars, with whip pans only where race time
  jumps (hook to race).
- The narration is a chain of short lines. The voice stays at +12 %, with pauses of 0.14 s (0.3 s before "Espera...").
- "Verás:" freezes the race (bullet time). The camera flies to the detection line, down the straight to the finish and back.

## v2 (user's feedback 2026-12-06 on the first cut)

"Enpieza el vídeo con porq oasa esto Me gusta, está perfecto, pero necesito que quites cosas de lo de que abre el alerón,
cierra el alerón y tal. Eso me parece que no se entiende nada ... los dibujos del cuando dices que cierra y abre, como los
triangulitos amarillos ... queda un poco regular ... Y la historia no se entiende nada. Está fenomenal, me mola mucho el
cómo se mueve la cámara y tal, pero la historia que se entienda mejor."

What changed:
- The reel opens with "¿Por qué pasa esto?" over the two cars braking.
- No more "alerón" in the narration. DRS is told as what the driver does: a button that gives extra speed, allowed when
  you are less than one second behind. (The real DRS is activated with a button on the steering wheel.)
- Gone: the DRS cards (rear wing with the yellow flap), the flapping wings and the green chevrons down the DRS zone.
  The flap on the 3D cars still opens, as on a real car.
- New gags: a big red speed button with a lightning bolt that a white glove presses, yellow bolts trailing the car that
  pressed it, and "1" / "2" badges over whoever crosses the line first and second.
- The camera, the set and the race are the first cut's. The new narration is longer in places, so `src/r/warp.ts`
  plays the old staging through a smooth time warp that puts each beat on its new word.
  - New: the line crossing is seen from ahead of both cars, looking back at the line, with the 1 and the 2.

My reading, not the user's words: I took "los triangulitos amarillos" to be the DRS cards and the wings (and removed the
green chevrons too, to be safe). I do not know whether the user also meant the "DRS DETECCIÓN" board in the set, which stays.

## Narration (es-ES-AlvaroNeural, +12 %)

1. ¿Por qué pasa esto? Los dos frenan en plena recta... y gana el que más frena.
2. Última vuelta. Leo, coche amarillo. Dani, coche morado.
3. Regla: si vas a menos de un segundo del de delante, te dejan usar un botón de velocidad extra.
4. Leo lo aprieta, acelera...
5. ...y adelanta.
6. Ahora es Dani el que va detrás, a menos de un segundo...
7. ...aprieta el botón, y adelanta otra vez.
8. Y en la última recta... ¡los dos frenan!
9. Espera... ¿frenar, en una carrera?
10. Verás: el botón se reparte en esta raya. Si la pasas segundo, es tuyo hasta la meta. Por eso nadie quiere pasarla primero.
11. Leo frena más. Dani pasa la raya primero...
12. Leo pasa segundo, aprieta el botón... y gana. Frenando.

The hook is a flash-forward: both cars braking hard in mid-straight, then Leo snatching the win at the line.

First cut's narration (replaced): "Si frenas en plena recta, puedes ganar una carrera de Fórmula 1." ... "Si vas a menos de
un segundo del de delante, abres el alerón. Si abres el alerón, vuelas. Si vuelas, adelantas." ... (see `voice/lines_v1.py`
in the working folder; not kept in the repo).

## The facts

- **DRS** (drag reduction system) is a flap in the rear wing. When it opens, drag falls and the car goes faster on the
  straight. The driver opens it with a button on the steering wheel.
  - A driver may open it only in the designated zones, and only if they were less than one second behind the car ahead
    at the detection point before the zone (FIA Formula 1 Sporting Regulations).
  - The detection point is a line on the track. Whoever crosses it second, within a second, gets the flap; the leader
    does not.
- **Jeddah, Saudi Arabian GP 2022:** Verstappen and Leclerc fought over the last laps. On the run to the last detection
  point, both lifted and braked so as not to cross it first, and Verstappen locked a wheel doing it. Verstappen won by
  getting DRS without losing momentum on lap 47 of 50.
  - For 2023 the FIA moved that detection point to after the last corner, to end the cat-and-mouse game.
- **Simplifications:**
  - "Te dan velocidad extra" for the DRS flap; "el botón se reparte en esta raya" for the detection point.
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
      lands on its word in the first cut.
    - It also gives the per-car rig values: steering, pitch, DRS flap, brake light.
  - `warp.ts` (v2): the time warp from the reel's frames to the first cut's frames (monotone cubic through anchors), and
    the new word frames (`N`) the v2 gags are timed on.
  - `story.ts`: the timeline and race time (the flash-forward, the freeze), in the first cut's frames.
    - The camera keys, plus a framing guard (`frameFix`) that pans the camera or pulls it back so the drivers stay in the
      safe zone.
    - A clamp that keeps a low camera inside the debris fences.
  - `stage.ts`: the drivers (helmeted busts in the cockpits), the pit-wall crews, the marshal and the gag cards.
    - `fitCards` slides or shrinks any gag card that would leave the safe zone.
  - `cast.ts`, `fxf.ts` (stopwatch, speed button with the glove, lightning bolt, position badges, pause/play, the
    glowing line, overtaking arrows, pointing gloves, chequered flag), plus the racing helmet in `toon.ts`.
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
- `audio/mix_t.py`: the tarantella theme. Under it:
  - engines driven by each car's speed (scaled by the warp's rate) and distance to the camera, with doppler;
  - gear shifts, tyre screeches at the braking, the crowd, flap whooshes;
  - the button's click and zap, the badge dings, the pause thud and the play sweep, the stopwatch ticks and the finish
    cheer.
  - The cue frames are the first cut's, mapped through the warp stored in each exported frame.

## Final numbers (v2)

- `f1_reel_es.mp4`: 34.8 s, 1080x1920, 30 fps, 1044 frames, 28.9 MB.
- Encode: 2-pass x264 at 6500 kb/s, BT.709, light unsharp mask, +6 % saturation.
- Loudness -14.0 LUFS. True peak -1.5 dBFS in the mix, -1.3 dBFS after the AAC encode.
- Render: Cycles 6 spp + OIDN, about 16-20 s per full-resolution frame, written as JPEG q97.
- `preview.jpg` is a frame of the hook ("¿Por qué pasa esto?") taken from the encode.
- Checked with `safe.py`, `tools/camclear.py` and contact sheets of the test renders, the full render and the encode.
  Not watched in motion and not listened to.
- Known flaw: to fit the longer lines, the cars run at about 60 % speed during the rule ("Regla: ...") and the line
  crossing plays in slow motion (about 30 %).
