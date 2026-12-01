# La jaula (UFC 1, 1993)

`jaula_reel_es.mp4` — 1080x1920, 30 fps, 52.3 s (1568 frames), under 30 MB, -14 LUFS, voice `es-ES-AlvaroNeural` +12 %.

Hook (user rule 2026-11-30: name the absurd cause, keep the why for later): "La jaula de la UFC existe por una peli de Chuck Norris."

Look (user's order 2026-11-30, reference https://youtube.com/shorts/M-5gpEuGf0k): realistic lit 3D sets rendered with
Blender (`bpy`) Cycles on CPU (6 spp + OpenImageDenoise, Khronos PBR Neutral) with the doodle cards of the toon engine
composited as alpha planes (cast real shadows). All textures are procedural (no texture sites reachable).

## Shots (final frames)

| frames | set | what |
| --- | --- | --- |
| 0-99 | arena | hook: the cage in the full arena |
| 100-413 | office | Art Davie and Rorion Gracie at the meeting table |
| 414-599 | arena | boxing ring: a fighter flies through the ropes onto the crowd |
| 600-717 | arena | the moat with crocodiles around the ring |
| 718-773 | office | whiteboard |
| 774-939 | arena | electric fence with barbed wire; death cage coming down from the roof |
| 940-993 | office | "Espera... ¿y qué hicieron?" |
| 994-1267 | warehouse | "Verás:" Jason Cusson, the TV with the film, the eight-sided cage being built |
| 1268-1567 | arena | the Octagon on opening night; payoff with the crocodile eating popcorn in the stands |

## Pipeline

`src/u` (story, staging, cards) -> esbuild -> `blender/export.cjs` (per-frame JSON + card PNGs via Playwright)
-> `blender/{arena,office,warehouse}.py` build the sets (.blend) -> `blender/render.py <set> <out> <frames> <pct> <spp>`
-> `blender/assemble_u.py` (2-pass x264). Audio: `audio/mix_u.py` (tarantella loop), voice `voice/` (Alvaro +12 %).

Sets: `arena.py` is the second version (upper bowl, LED ribbon, suites, lit roof); `warehouse.py` is the second version
(windows, pallet racks, drums, ladder, electrical panel, a real TV cart with a VCR).

Render cost on 4 CPU cores: about 21 s per frame for the warehouse and office, about 35 s for the arena; two Blender
processes at once only split the CPU. The whole reel is about 12 h of render.

Lessons:
- The session's disk allowance is about 39 GB. A full disk truncates PNGs without an error: open every frame with PIL
  (`Image.open(f).load()`) before assembling, and delete stale `/tmp/remotion-webpack-bundle-*` folders first.
- `render.py` skips frames whose PNG already exists, so a crashed range can simply be relaunched.
- A card must not be coplanar with a surface (the TV screen card sits 12 mm in front of the glass).
- Card PNGs are cached by key: change the key when a drawing changes.

## Narration

See `voice/lines.py`.

## Facts and caveats

- UFC 1 took place on 12 November 1993 at the McNichols Sports Arena, Denver.
- Art Davie (advertising man) and Rorion Gracie created the event; the moat with alligators/crocodiles, the electrified
  fence and other ideas were discussed and discarded before the eight-sided fenced cage was chosen.
- Who designed the Octagon is disputed: the reel follows the version that credits the art director Jason Cusson; other
  accounts credit Greg Harrison or the film director John Milius, and *The Octagon* (1980, Chuck Norris) is cited as the
  inspiration for the name and shape.
- "El octágono" in the narration is the literal translation of the film's title; its Spanish release title was not
  checked.

Sources:
- https://www.espn.com/mma/story/_/id/8515933/changing-shape-fighting
- https://www.sherdog.com/news/articles/2/Let-There-Be-Fight-59271
- https://www.mixedmartialarts.com/news/who-invented-the-octagon
- https://en.wikipedia.org/wiki/UFC_1
- https://www.ufc.com/news/curiosidades-del-octagono-la-genesis-de-un-concepto-revolucionario
