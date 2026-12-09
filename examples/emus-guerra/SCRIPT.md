# La guerra de los emús (Australia, 1932: the army against the emus; the story is real, the gags are invented)

`emus_reel_es.mp4`: 36.4 s, 1080x1920, 30 fps, 1093 frames, 29.1 MB, -14.0 LUFS. The whole reel uses one new set, a wheat farm in Western
Australia (`blender/emus.py`, set `emus`). The camera never cuts: it uses whip pans where time or place jumps and
smooth blends otherwise.

User's request (2026-12-08):

> Voy haciendo otro acerca de otra temática, pero yo sé, tío, más curiosas, más tal, no sé. Veo que eso es tiempo con
> engagement, la verdad. Tiempo con engagement, no sé, busca otro.

My reading, not the user's words:
- The user wants a more curious topic, one that holds people's attention, and left the choice to me. I picked the Emu War
  because it is a real story that is famous online.
- The hook follows the house rule: the cause comes first and the why is hidden until "Verás:".
- Cartoon tone: no blood, and no emu is ever hit. Bullets miss and kick up dust.
- No real people are shown. The major is a doodle character with a generic slouch hat and no badges, and the shield is
  generic, not the real Australian coat of arms.

## Narration (es-ES-AlvaroNeural, +12 %)

0. En 1932, Australia le declaró la guerra a unos pájaros... y perdió.
1. Bill, granjero, planta su trigo. Y llegan veinte mil emús... a comérselo.
2. Así que Bill llama al ejército. Y llega el mayor Meredith... con dos ametralladoras.
3. Dispara... y los emús se separan en mil grupitos.
4. Pone la ametralladora en un camión... pero los emús corren más.
5. Les espera en la charca, mil emús a tiro... y la ametralladora se atasca.
6. Espera... ¿cómo pierde un ejército contra unos pájaros?
7. Verás: cada grupo tenía un emú vigía. Veía un soldado... y avisaba a todos.
8. Al final, el ejército se retira. Y el mayor dice: con un ejército de emús, ganaría cualquier guerra.
9. Y hoy... el emú sigue en el escudo de Australia.

## What is seen

| Frames | What happens |
|---|---|
| 0-115 | The hook: the major, two gunners and a machine gun on the farm track. A "NOVIEMBRE 1932" calendar pops up, and the gun fires ("¡RA-TA-TA!"). The camera pans to the emus, who carry on pecking, unharmed and smug. |
| 116-132 | "...y perdió": the major sits dazed in the dust waving a white flag. An emu stands behind him wearing his hat. |
| 133-191 | A crane down to Bill, the farmer, in front of his golden wheat; sparkles. |
| 192-231 | The herd pours over the wheat towards the camera, with a "20.000" card and red dust. |
| 232-249 | The emus peck all around Bill, who is shocked and sweating; dust puffs, and the wheat is eaten. |
| 250-297 | On the farmhouse veranda, Bill shouts into the wall telephone while an emu peeks in. |
| 298-364 | The army truck arrives in a cloud of dust. The major gets out with sparkles, and the gunners hold up two machine guns. |
| 365-400 | "Dispara...": the gun fires at a group of emus in the field; the emus are shocked ("!"). |
| 401-435 | Seen from above, the group bursts apart in all directions. |
| 436-517 | Tracking shot of the truck with the gun on the tray. Emus run beside it, then overtake it, with speed streaks; one looks back smugly. |
| 518-583 | Behind the haystack, the major rubs his hands while about 20 emus drink at the dam; a "1.000" card pops up. |
| 584-624 | Close on the gun: it fires, clicks, and jams (spring, smoke, stars, "!"). The emus run off. |
| 625-706 | "Espera...": a crash zoom on the major, confused among strolling emus ("?"). An emu copies him and steals his hat. The music drops out. |
| 707-767 | "Verás:": low angle on the lookout emu (black crest, darker body) in a trampled clearing; the group pecks behind it; sparkles. |
| 768-829 | A soldier creeps through the wheat with only his hat and eyes showing. The lookout spots him and gives the alarm (beak open, wings flapping, "!"), and the whole group runs. |
| 831-893 | The truck drives away with the sad soldiers, and the emus wave goodbye from the fence. |
| 894-985 | The major on the tailgate dreams of an army of emus in slouch hats, then salutes. |
| 986-1092 | At the farm gate the lookout wears a medal under a shield with an emu, with confetti. Bill is sad, and another emu goes on eating. |

## The facts (and what is invented)

- **Real:**
  - In November-December 1932, the Australian army was sent against the emus eating the wheat in Western Australia.
    About 20,000 emus had moved into the farming area around Campion after the breeding season.
  - Major G. P. W. Meredith of the Royal Australian Artillery led the operation. He had two soldiers (Sergeant S.
    McMurray and Gunner J. O'Halloran), two Lewis machine guns and 10,000 rounds.
  - At the first try (2 November) the emus split into small groups and ran out of range.
  - At a dam, about a thousand emus came within range, and the gun jammed.
  - A gun was mounted on a truck, but the truck could not keep up on the rough ground.
  - Observers wrote that each mob seemed to have a leader, a tall bird that kept watch while the others ate and warned them.
  - Meredith is quoted as saying that with a division of soldiers able to take bullets like the emus, he could face any
    army in the world.
  - The army withdrew, came back, and withdrew for good on 10 December 1932. The emu is one of the two supporters on
    Australia's coat of arms.
- **Invented:**
  - Bill.
  - The phone call.
  - The white flag.
  - The stolen hat, the dream and the medal.
  - The emus overtaking the truck right alongside it.
  - The quote is shortened to "con un ejército de emús, ganaría cualquier guerra".

Sources:
- https://en.wikipedia.org/wiki/Emu_War
- https://www.britannica.com/topic/Emu-War
- https://www.historyhit.com/the-great-emu-war/
- https://www.scientificamerican.com/blog/running-ponies/the-great-emu-war-in-which-some-large-flightless-birds-unwittingly-foiled-the-australian-army/

## Pipeline

- `src/s/*.ts` -> `blender/rebuild.sh` (tsc + esbuild + `node export.cjs`) -> `frames/NNNN.json` and card PNGs.
- `src/s/fxe.ts` draws the emu card (side view; run / walk / stand / peck / alarm / hop / sit, with expressions, the
  lookout's crest, a hat and a medal). `src/s/fxm.ts` draws the gags (gun, phone, flag, calendar, dream, shield, dust,
  tracers). `src/s/stage.ts` places everything. The truck is a 3D object driven per frame (`tk*` props), and the eaten
  wheat is a toggle (prop `eaten` hides the `wheat_eat` scatter).
- `blender/emus.py` builds the set:
  - golden wheat (about 140,000 clumps) and red dirt;
  - the farmhouse with its veranda, the water tank, the windmill, the shed, fences and the gate;
  - the dam, the haystack, gum trees, saltbush and termite mounds;
  - the army truck;
  - two trampled clearings (the lookout's and the hide behind the haystack).
- `blender/render.py`, `blender/runq.py` (2 samples, OIDN denoiser), `blender/safe.py` (safe zone: 8 % sides, 7 % top,
  12 % bottom) and `blender/assemble_y.py audio/mix.wav out/emus_reel_es.mp4 6250k`.
- `audio/mix_e.py`: the tarantella theme and the SFX (gun bursts, jam clank, phone bell, truck engine, emu honks and
  booming, a sad trombone), normalised in two loudnorm passes to -14 LUFS.
