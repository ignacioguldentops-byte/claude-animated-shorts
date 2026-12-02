# El cochinillo (Clásico of 23 November 2002)

`cochinillo_reel_es.mp4` — 1080x1920, 30 fps, 50.0 s (1501 frames), 29.3 MB, -14 LUFS, voice `es-ES-AlvaroNeural` +12 %.
Still: `preview.jpg` (frame 900).

Hook (user rule 2026-11-30: name the absurd cause, keep the why for later): "Al Barça casi le cierran el Camp Nou por una
cabeza de cochinillo."

Story type asked by the user on 2026-12-01: a bar story like `examples/servilleta-messi/` (named everyman, humble object)
about Barça's "trapos sucios", with the picture quality of `examples/ufc-jaula/`.

Look: realistic lit 3D sets rendered with Blender (`bpy`) Cycles on CPU (6 spp + OpenImageDenoise, Khronos PBR Neutral)
with the doodle cards of the toon engine as alpha planes that cast real shadows. All textures are procedural.

## Shots (final frames, 30 fps, 1501 frames = 50.0 s)

| frames | set | what |
| --- | --- | --- |
| 0-99 | stadium | hook: crane down over the corner, padlock gag, crash zoom on the piglet's head |
| 100-179 | bar | Manolo behind his counter, the roast piglet on a tray next to him |
| 180-297 | bar | the bar packed for the Clásico; whip to the TV |
| 298-423 | stadium | Figo walks to the corner under the boos (kit, broken heart, money bag) |
| 424-487 | bar | the bar shouts at the TV (swearing balloons) |
| 488-595 | stadium | he places the ball; the first things fall |
| 596-711 | stadium | lighters, mobiles, billiard balls... and the bottle of whisky |
| 712-825 | stadium | the referee stops the match for a quarter of an hour |
| 826-923 | stadium | low over the littered grass to the piglet's head |
| 924-977 | bar | "Espera... ¿y el castigo?" Manolo sweats |
| 978-1081 | fede | "Verás:" the federation orders the stadium shut for two matches |
| 1082-1169 | fede | the club's appeals pile up on the desk |
| 1170-1255 | fede | it all ends in a 4,000 euro fine |
| 1256-1329 | stadium | the padlock opens: the stadium never shut |
| 1330-1405 | bar | who took a piglet to a match? the bar shrugs |
| 1406-1500 | bar | Manolo whistles next to a headless roast |

## Pipeline

`src/y` (story, staging, cast, gag cards `fx3.ts`) -> esbuild -> `blender/export.cjs` (per-frame JSON + card PNGs via
Playwright; `NODE_PATH=/opt/node22/lib/node_modules`) -> `blender/{bar,stadium,fede}.py` build the sets (.blend) ->
`blender/render.py <set> <out> <frames> <pct> <spp>` (`queue1.sh` = whole reel) -> `blender/assemble_y.py`.
Crowd cards: `src/y/cardtest.ts` + `blender/crowdcards.cjs`. Audio: `audio/mix_y.py` (tarantella loop + SFX), voice
`voice/` (Alvaro +12 %). `blender/anim.sh` renders every 10th frame at 25 % (a 10-minute animatic: do it before the
long render).

Render cost on 4 CPU cores: about 22 s per 1080x1920 frame in every set (whole reel: 8 h 50 min). Encoded with 2-pass
x264 at 4500k (`assemble_y.py`), the highest rate that stays under 30 MB with margin.

Lessons:
- Never rotate a tileable texture with PIL to make streaks: the rotation leaves black corners that show up as a dark
  star on every tile. Shear the rows with wrap-around instead (`grassdetail_png`).
- Structure above the floodlights (roof, upper tier) shades the pitch: set `visible_shadow = False` on it.
- Card PNGs are cached by key: delete `cards/k/*.png` and re-export when a drawing changes.
- A seat's backrest goes on the outer side of the tier (`rotation = t - pi/2`), or the fans sit behind blue blocks.
- Review an animatic before rendering: five framings had a character covering the camera.

## Narration

See `voice/lines.py`.

## Facts and caveats

- 23 November 2002, Camp Nou, FC Barcelona 0-0 Real Madrid. Luís Figo had left Barcelona for Real Madrid in July 2000
  for his release clause (10,000 million pesetas, about 60 million euros), then the dearest transfer ever.
- Each time he went to take a corner, objects were thrown at him: bottles (a whisky bottle among them), lighters, coins,
  mobile phones, billiard and golf balls and a suckling pig's head. Referee Luis Medina Cantalejo stopped the match for
  about a quarter of an hour (sources give 12 to 16 minutes) and sent the players to the dressing rooms.
- On 10 December 2002 the federation's Competition Committee ordered the Camp Nou closed for two matches plus a 4,000 euro
  fine. The Appeals Committee and the Spanish sports disciplinary committee (21 March 2003) upheld it; an ordinary court
  suspended the closure as an interim measure; the federation then changed its rules on closing grounds and the punishment
  was left at the 4,000 euro fine. The ground was never closed.
- The sources consulted do not identify who brought the pig's head; the reel only asks the question.
- Dramatization: Manolo, his bar, his regulars and his roast piglet are invented (the gag at the end is a joke, not a
  claim). The federation official and the club lawyer are generic doodles. No real likeness is drawn; Figo is a generic
  doodle in a plain white kit with the number 10.

Sources:
- https://es.uefa.com/news-media/news/025a-0ea9fee2964e-2ed886802491-1000--multa-de-4-000-euros/
- https://www.teinteresa.es/deportes/Luis_Figo-cochinillo-Camp_Nou-Barcelona-Real_Madrid_0_734928687.html
- https://onefootball.com/es/noticias/el-clasico-del-cochinillo-y-de-la-vergueenza-31500631
- https://espndeportes.espn.com/futbolespanol/noticias/campnoususp20021210.html
- https://www.libertaddigital.com/deportes/competicion-levanta-el-cierre-del-camp-nou-y-solo-multa-al-barcelona-con-4000-euros-1276257673/
- https://www.skysports.com/football/news/11828/10070994/el-clasico-moments-figos-pig-head
