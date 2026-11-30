# La jaula (UFC 1, 1993) — work in progress

Hook (user rule 2026-11-30: name the absurd cause, keep the why for later): "La jaula de la UFC existe por una peli de Chuck Norris."
Khronos PBR Neutral) with the doodle cards of the toon engine composited as alpha planes (cast real shadows).

Pipeline: `src/u` (story, staging, cards) -> esbuild -> `blender/export.cjs` (per-frame JSON + card PNGs via Playwright)
-> `blender/{arena,office,warehouse}.py` build the sets (.blend) -> `blender/render.py <set> <out> <frames> <pct> <spp>`
-> `blender/assemble_u.py`. Audio: `audio/mix_u.py` (tarantella loop), voice `voice/` (Alvaro +12 %).

Narration: see `voice/lines.py`.

Sources:
- https://www.espn.com/mma/story/_/id/8515933/changing-shape-fighting
- https://www.sherdog.com/news/articles/2/Let-There-Be-Fight-59271
- https://www.mixedmartialarts.com/news/who-invented-the-octagon
- https://en.wikipedia.org/wiki/UFC_1
- https://www.ufc.com/news/curiosidades-del-octagono-la-genesis-de-un-concepto-revolucionario
