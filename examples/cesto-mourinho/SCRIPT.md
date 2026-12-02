# El cesto (Chelsea-Bayern, April 2005)

`cesto_reel_es.mp4`: 51.4 s, 1080x1920, 30 fps, 29.6 MB, -14.0 LUFS (true peak -1.0 dBFS), BT.709 tagged. 20 shots, 1543 frames.

Hook (user rule 2026-11-30: name the absurd cause, keep the why for later): "A Mourinho casi lo mata un cesto de ropa
sucia."

Story type: the cochinillo model (user's verdict 2026-12-02: "Me encanta"): an everyday place (the kit man's laundry), a
named everyman (Stuart, the kit man), a famous football name, a humble object (a laundry basket), told with realistic 3D
sets and doodle characters.

Look: Blender (`bpy`) Cycles sets (`blender/lav.py` laundry, `vest.py` dressing room, `pas.py` corridor, `dentro.py`
inside the basket) with the doodle cards on top. The wheeled wicker basket is a real 3D prop (`kit.basket`) that the
staging moves through `props` (`bshow, bx, by, byaw, blid, broll, bz`); whoever is inside is a clipped "bust" card.

Narration: `voice/lines.py`. Staging: `src/z/story.ts` (20 shots, cameras) and `src/z/stage.ts`.

## Colour, sharpness and safe zone (user's order 2026-12-02)

The user's words about the uploaded reels: "se ven un poco borrosos, no tan coloridos; quiero mucho color; y se cortan
los bordes, se tienen que ver enteros en una pantalla". What was done here (our reading of it):

- Colour: every set has a saturated palette. Laundry: yellow paint, turquoise tiles, terracotta floor, coloured kit and
  socks. Dressing room: green floor, blue mat, golden wood, red massage table. Corridor: red floor, blue dado, yellow
  wall, one colour per door. Inspectors in burgundy and green suits, Mourinho with a plain red scarf.
- Sharpness: lens blur almost off (f/9 in `render.py`), no grain, a light unsharp mask and BT.709 tags in
  `assemble_y.py`. The renders are already near the edge of the gamut: a grade of saturation 1.14 clipped 10-17 % of the
  coloured pixels, so the encode only adds 1.06 (contrast 1.02).
- Safe zone: faces, the upper half of the bodies and the gag cards stay 8 % away from each side, 7 % from the top and
  12 % from the bottom. `SAFE = 1.12` in `story.ts` opens every camera; `blender/safe.py` projects every card of every
  frame and lists what leaves the zone; `blender/lay.py` draws a layout preview without Blender. What is still
  flagged is transient (shirts and socks flying in, the crown dropping) or soft (stink lines, dust), and a few figures
  with 1-7 % of margin; nothing leaves the frame.
- Portrait framing is narrow (15-19 degrees of half-angle): groups are staggered in depth or shot diagonally instead of
  lined up (`PARTY` in `stage.ts`, shot 12's camera).

## Shots

| frames | set | what happens |
| --- | --- | --- |
| 0-83 | lav | hook: the basket rattles, eyes inside, skull card |
| 84-137 | lav | Stuart, the kit man, at his folding table |
| 138-235 | lav | washes shirts, folds socks, nothing ever happens |
| 236-301 | vest | the dressing room, "2005" |
| 302-357 | vest | the cup; blue and red shirts collide |
| 358-413 | pas | the manager, low angle |
| 414-513 | pas | banned: no bench, no dressing room; the two inspectors |
| 514-629 | pas | he tiptoes to the door at midday |
| 630-703 | vest | hidden until the players arrive |
| 704-763 | vest | "Espera...": how does he get out? eyes at the porthole |
| 764-845 | vest | "Verás:" Stuart puts him in the basket |
| 846-907 | vest | the lid comes down, a gap to breathe |
| 908-987 | pas | the inspectors follow the basket down the corridor |
| 988-1031 | pas | Stuart shuts the lid |
| 1032-1145 | dentro | inside, among sweaty socks, out of air |
| 1146-1225 | lav | the basket is opened: half dead |
| 1226-1277 | vest | 4-2: the dressing room celebrates |
| 1278-1349 | lav | fourteen years of silence |
| 1350-1453 | pas | "soy especial": heroic low angle |
| 1454-1542 | pas | he leaves the dressing room with the laundry |

## Pipeline

`src/z` (story, staging, cast, gag cards `fx4.ts`) -> esbuild -> `blender/export.cjs [first last]` (per-frame JSON +
card PNGs via Playwright; `NODE_PATH=/opt/node22/lib/node_modules`; `rebuild.sh` does the type check, the bundle and the
whole export) -> `blender/{lav,vest,pas,dentro}.py` build the sets (.blend) -> `safe.py` and `lay.py` (safe zone) ->
`stills.sh <dir> <pct> <frames>` (test stills) -> `blender/render.py <set> <out> <frames> <pct> <spp>` (`queue1.sh` =
whole reel) -> `blender/assemble_y.py <mix.wav> <out.mp4> <bitrate>`. Audio: `audio/` (tarantella loop + SFX), voice
`voice/` (Alvaro +12 %).

Render cost on 4 CPU cores: 21-30 s per 1080x1920 frame at 6 samples (whole reel: about 11 h). Encoded with 2-pass x264 at
4420k, the highest rate that stays under 30 MB with margin. A container restart killed the render with 126 frames to go:
`render.py` skips the frames that exist, so `queue2.sh` only finished the rest (check the newest PNGs first).

Lessons:
- `render.py` reads each frame's JSON when it renders it: while a set is rendering, re-export only frames of other sets.
- `bk.save_png` caches textures by file name: a recoloured texture needs a new name or the old colour stays.
- 12 samples per pixel cost twice the time of 6 for a barely visible gain: sharpness comes from the lens and the encode.
- A striped two-colour scarf reads as a club scarf: plain colours for anything that could look like a real kit.
- Check the grade with numbers (share of coloured pixels with a channel at 0 or 255), not only by eye.

## Facts and caveats

- Chelsea-Bayern, Champions League quarter-final first leg, Stamford Bridge, 6 April 2005: Chelsea won 4-2 (6-5 on
  aggregate). José Mourinho was serving a two-match UEFA touchline ban (which also kept him out of the dressing room)
  after his remarks about referee Anders Frisk.
- Mourinho told the story himself on beIN Sports in January 2019 (fourteen years later): he went into the dressing room
  at midday for a 7 pm game to be there when the players arrived; to get him out, the kit man Stewart Bannister put him
  in the laundry basket with the lid a little open; UEFA people were following, so he shut it; "I couldn't breathe...
  when he opened the box I was dying".
- "Soy especial": at his Chelsea presentation in 2004 he said "I think I am a special one".
- Dramatization: the only source for the basket is Mourinho's own account. The socks, the faces and the timing of each
  gag are ours; the kit man is called "Stuart" in the narration (his name is written Stewart or Stuart depending on the
  source). No real likeness, crest or logo is drawn.

Sources:
- https://www.skysports.com/football/news/11095/11612678/jose-mourinho-explains-how-he-hid-in-laundry-basket-to-escape-ban-while-at-chelsea
- https://www.the42.ie/article.php?id=4450374
- https://www.uefa.com/uefachampionsleague/news/01a7-0e6cb4f26aca-da7212cdbb27-1000--mourinho-given-two-match-ban
- https://www.cmjornal.pt/desporto/detalhe/mourinho-diz-que-ia-morrendo-no-cesto-da-roupa
- https://bleacherreport.com/articles/2816716-jose-mourinho-discusses-hiding-in-laundry-basket-as-chelsea-manager-to-avoid-ban
