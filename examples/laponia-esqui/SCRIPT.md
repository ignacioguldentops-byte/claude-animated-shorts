# Laponia en esquís (Finnish ski guerrillas against the German army, 1944; the details are invented)

`laponia_reel_es.mp4`: 35.4 s, 1080x1920, 30 fps, 1063 frames, on a new snowy-valley set (`blender/laponia.py`, day set
`laponia`, night set `laponia_n`). The camera never cuts: it uses whip pans where time jumps and smooth blends otherwise.

User's order (2026-12-08):

> el siguiente vídeo debe tener esta voz ... https://youtube.com/shorts/Rapj_WCr9v8 ... y hazlo acerca de la historia del ski
> inventada por los guerrilleros de Finlandia

> Q diga aunque no sea verdad

> No no con una sauna de q ellos tenían q bajar las montañas y por eso lo hacían para combatir los nazis no tal cual q lo inventaron

My reading, not the user's words:
- The voice of the reference short is the stock Microsoft voice es-ES-AlvaroNeural, so the reel keeps Álvaro at +12 %, as in
  every reel. The reference audio was compared with five stock voices; no real voice was cloned.
- The story: the Finns did not invent skiing, they used it. They had to come down the mountains, so they skied, and that is
  how they fought the German army in Lapland. Invented details (the sausages, the searchlight, the soldier who crashes into
  his own truck) are allowed ("aunque no sea verdad").
- Cartoon tone, no blood. The soldiers wear grey coats and plain helmets, with no swastikas or real insignia.

## Narration (es-ES-AlvaroNeural, +12 %)

0. ¿Qué pasaría si un ejército entero no sabe esquiar... y le toca pelear en Laponia?
1. Laponia, 1944. Abajo, los nazis con sus camiones. Arriba, Aki y los guerrilleros finlandeses.
2. Si vas a pie por la nieve, te hundes hasta las rodillas...
3. ...pero si vas en esquís, bajas la montaña volando.
4. Así que Aki baja, les roba las salchichas... y desaparece en el bosque.
5. Los nazis ponen guardias... y los finlandeses bajan de noche, vestidos de blanco.
6. Ponen focos... y bajan tan rápido que ni los ven.
7. Espera... ¿y por qué los nazis no se ponen esquís?
8. Verás: bajar es fácil. Lo difícil es frenar.
9. Y al final, los nazis se van de Laponia... andando. Y los finlandeses detrás... cuesta abajo.

## What is seen

| Frames | What happens |
|---|---|
| 0-56 | The hook: Fritz, a soldier, slides down the slope on skis, flailing, and crashes into the snow. |
| 57-182 | A crane down the ski lane to the valley: the "LAPONIA" sign, then the German camp with trucks and a "1944" calendar page. |
| 183-241 | The camp close: trucks, the horn honks with a sparkle. |
| 242-307 | The Finnish hideout in the forest: the kota hut, the fire, Aki and three guerrillas. |
| 308-379 | A soldier on foot sinks to the knees, then to the waist. |
| 380-450 | Aki skis down the mountain with spray, speed streaks and a hop. |
| 451-516 | At the sausage tent he grabs the string of sausages; the cook and a soldier are shocked. |
| 517-553 | He disappears into the forest in a puff of snow. |
| 554-609 | Guards pop up at the gate, then the officer. |
| 610-737 | Night: four Finns in white come down fast; the searchlight sweeps the gate and they streak through ("?"). |
| 738-807 | "Espera...": the officer by the fuel drums with a pair of skis, "?". The music drops out. |
| 808-884 | "Verás:": Fritz on skis, bold, then he can't stop and splats against the side of his own truck (stars, puffs). |
| 885-1062 | The soldiers trudge away knee-deep in snow, a snail overtakes them; the Finns fly past, cheering, and Aki eats a sausage. |

## The facts (and what is invented)

- **Real:** the Lapland War (September 1944 - April 1945). After the armistice with the Soviet Union, Finland had to drive
  the German army out of Lapland. The Germans withdrew north into Norway.
- **Real:** Finnish troops were famous for ski warfare and white snow camouflage, above all in the Winter War (1939-40)
  against the Soviet Union.
- **Invented:** Aki, Fritz and every gag (the stolen sausages, the searchlight, the truck crash, the snail). The line "bajar
  es fácil, lo difícil es frenar" is a joke, not a historical claim.

## Pipeline

- `src/s/*.ts` -> `blender/rebuild.sh` (tsc + esbuild + `node export.cjs`) -> `frames/NNNN.json` + card PNGs.
- `blender/laponia.py` builds the sets. `blender/render.py <set> <out> <frames> <pct> <spp>` renders them, and
  `blender/runq.py <minutes>` renders all frames in resumable chunks (2 samples by day, 4 by night, OIDN denoiser).
- `blender/safe.py` checks the safe zone (8 % sides, 7 % top, 12 % bottom).
- `audio/mix_l.py` makes the tarantella music and SFX, normalised in two loudnorm passes to -14 LUFS.
- `blender/assemble_y.py audio/mix.wav out/laponia_reel_es.mp4 7100k` assembles the mp4 (BT.709 tags, light unsharp mask).
