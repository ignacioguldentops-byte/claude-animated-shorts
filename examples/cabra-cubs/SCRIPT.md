# La cabra (Chicago Cubs, World Series 1945 - 2016)

`cabra_reel_es.mp4`: 50.3 s, 1080x1920, 30 fps, 22 shots, 1510 frames, 29.25 MB (video 4450 kb/s, 2-pass x264, BT.709),
-14.1 LUFS, true peak -1.1 dBTP. `preview.jpg` is a frame of the hook taken from the encode. Checked on frames
extracted from the encode; not watched in motion and not listened to.

User's order (2026-12-03): "Haz uno nuevo de otra cosa". My reading, not the user's words: another sport and another
story, same quality and same formula. I kept the conditional hook of the order of 2026-12-02 ("si haces esto, te pasa
esto") because the user has not said whether it is for every reel.

Hook: "Si echas a una cabra de tu estadio, te caen setenta y un años de mala suerte." An absurd action and a serious
consequence; the why (a tavern keeper's curse) stays hidden until "Verás:".

Story type: the cochinillo model: an everyday place (a neighbourhood tavern), a named everyman (Billy, the tavern
keeper), a famous sports name (the Chicago Cubs, "los Cabs" for the Spanish voice), a humble object (a goat, Murphy).

Look: Blender (`bpy`) Cycles sets (`blender/estadio.py`: three zones in one file, the street and gate of the
ballpark, the box seats and the field; `blender/taberna.py`: Billy's tavern in 1945) with the doodle cards on top.
Murphy is a drawn card (`fxGoat` in `src/b/fx6.ts`: walk cycle, chewing, eyes, ticket, blanket, crown, sunglasses).

Narration: `voice/lines.py` (12 lines, Alvaro +12 %); `voice/words.py` estimates the frame of every word from the
pauses in the audio (the beats `W` of `src/b/story.ts`). Staging: `src/b/story.ts` (22 shots, cameras) and
`src/b/stage.ts`; cast in `src/b/cast.ts`.

## Shots

| frames | set / zone | what happens |
| --- | --- | --- |
| 0-57 | estadio / gate | hook: the usher points, the goat with a ticket in her mouth is thrown out |
| 58-117 | estadio / field | a storm cloud and "71 AÑOS" fall on three players |
| 118-195 | taberna | "1945": Billy behind the bar, two regulars |
| 196-281 | taberna | Billy; Murphy walks in, bleats |
| 282-369 | estadio / field | the team, a cup, "2 : 1", the crowd cheers |
| 370-471 | estadio / gate | two tickets: one stays over Billy, the other flies to the goat's mouth |
| 472-540 | estadio / seats | Billy and the goat in the front row; green stink lines; the usher arrives |
| 541-580 | estadio / gate | "?" over Billy |
| 581-616 | estadio / gate | close on the goat: stink, flies |
| 617-686 | estadio / gate | "Espera...": the goat chews and stares, no music |
| 687-787 | estadio / gate | "Verás:" Billy furious, the curse: cloud and lightning |
| 788-835 | estadio / field | a crossed-out cup over the players |
| 836-889 | estadio / field | "3 : 4": they cry |
| 890-975 | taberna | the telegram; Billy and the goat laugh |
| 976-1085 | estadio / field | a club man parades two goats with garlands; players pray |
| 1086-1111 | estadio / field | "Nada": a cup with a cobweb, a tumbleweed |
| 1112-1193 | estadio / seats | "2016"; the fan who waited: white beard, cobweb, "71 AÑOS" |
| 1194-1227 | estadio / field | champions: trophy, confetti |
| 1228-1304 | taberna | the tavern today, full |
| 1305-1349 | taberna | the goat appears on the hanging sign |
| 1350-1415 | estadio / gate | the goat alone at the gate, a tear |
| 1416-1509 | estadio / field | the goat on a podium, crown and sunglasses, players take her picture |

## Colour, sharpness and safe zone (user's order 2026-12-02)

- Colour: red brick, cream stone and green ironwork at the gate; blue sky, green scoreboard and bunting on the field;
  emerald walls, red/cream checkered floor, bunting and coloured bottles in the tavern; green, royal blue and red
  costumes; Murphy wears a royal blue blanket with red dots.
- Sharpness: f/9, 6 spp + denoise, no grain; in the encode a light unsharp mask, +6 % saturation and BT.709 tags
  (`blender/assemble_y.py`).
- Safe zone (my reading of "se cortan los bordes": 8 % sides, 7 % top, 12 % bottom): `blender/safe.py` projects the
  drawn area of every card of every frame (figures: head, torso and arms). What it still reports is on purpose: the
  cloud that drops from above (shot 2), the usher and the tumbleweed that walk in from off screen (shots 7, 16), Billy
  left behind by the crash zoom on the goat (shot 6), the neighbours of the old fan during the crash zoom (shot 17), a
  background player at the start of the pan (shot 15), six-frame impact flashes, and four figures 0.3-0.6 % inside the
  margin. A figure with its arms on its hips is about 1.0 m wide: three people need the camera about 5 m away.

## The beard (user's feedback, 2026-12-04, while the frames were rendering)

"La barba larga esta muy mal hecha." Two things looked like a bad long beard in the test stills: the old fan's white
beard (a white blur on the lower face) and the "long" hair of the 2016 fans, a blob that closed under the chin and read
as a black beard. Both are redrawn in `src/b/toon.ts`: `beardLong` is a pointed beard from the cheeks to the chest with
a tufted edge and strands (plus a white moustache; the glasses were removed because they covered the mouth), and long
hair is now a mane with two locks beside the face and nothing under the chin. `src/b/figtest.ts` +
`blender/figtest.cjs` draw a sheet of those figures. (I do not know which of the two the user meant; both were fixed.)

## Pipeline

`src/b` -> esbuild -> `blender/export.cjs [first last]` (per-frame JSON + card PNGs via Playwright;
`NODE_PATH=/opt/node22/lib/node_modules`; `rebuild.sh` = type check, bundle and whole export) ->
`blender/{estadio,taberna}.py` build the sets -> `safe.py`, `lay.py` -> `render.py <set> <out> <frames> <pct> <spp>`
(test stills at 50 %) -> `runq.py <minutes>` (the whole reel, shot by shot, in pieces of 40 frames, stopping cleanly
when its time budget is spent; it skips the frames that exist) -> `assemble_y.py <mix.wav> <out.mp4> <bitrate>`.
Audio: `audio/mix_b.py` (the tarantella loop + SFX: bleats, thunder, steps; then two-pass `loudnorm` to -14 LUFS).
Voice: `voice/` (Alvaro +12 %).

Render: 1510 frames at 1080x1920, 6 spp, CPU: 14-24 s a frame in the ballpark, 30 s in the tavern; six tracked
batches of about 100 minutes.

Lessons:
- The 2 h limit of a tracked command counts the piece in progress too: a budget of 100 minutes plus a 20-minute piece
  ended at 119.6 minutes. Use 95-97.
- `safe.py` reports the worst value of a range: a crash zoom through neighbours shows as -27 % although the wide
  framing is fine. A sixth argument prints the value frame by frame.
- Card PNGs are cached by key (the character's options), not by how they are drawn: after changing a drawing in
  `toon.ts`, delete the PNGs of the cards that use it (here: the cards whose key has `k:long` or `beard`) and export
  those frames again. Doing it for one shot while another shot renders is safe.
- Long hair drawn as one blob behind the head closes under the chin and reads as a beard.
- A podium narrower than the animal on it looks like a mistake: the goat's hooves hung over the sides.

## Facts and caveats

- 6 October 1945, Wrigley Field, Game 4 of the World Series, Chicago Cubs - Detroit Tigers; the Cubs led the series
  2-1. William "Billy Goat" Sianis, a Greek immigrant who owned the Billy Goat Tavern, came with his goat Murphy and
  two tickets. They were turned away or asked to leave; the reason usually given is the goat's smell. Accounts differ
  on whether they got in at all (shot 7 shows them seated: one version).
- The curse: the wording varies with the source ("Them Cubs, they ain't gonna win no more" is the best known); the
  narration says "dicen que". The Cubs lost Game 4 and the series (3-4).
- The telegram to the owner, P. K. Wrigley, "Who stinks now?", comes from the family's account.
- The Cubs did not play another World Series until 2016, which they won (2 November 2016): 71 years. Their previous
  title was in 1908 (108 years).
- The club let Sianis's nephew walk a goat on the field several times (1984, 1994, 1998 among them).
- The Billy Goat Tavern is still open in Chicago and has a goat on its sign.
- Dramatization: every gag (cloud, the fan with the beard, the podium, the crown), the usher, the two goats with
  garlands and the players are ours. The 2016 title was won away from home; shot 18 shows a generic field. "Más famosa
  que los jugadores" is a figure of speech. No real likeness, crest, logo or kit design is drawn.

Sources:
- https://en.wikipedia.org/wiki/Curse_of_the_Billy_Goat
- https://sabr.org/research/article/the-curse-of-the-billy-goat/
- https://www.britannica.com/biography/Billy-Sianis
- https://www.baseball-reference.com/bullpen/Curse_of_the_Billy_Goat
- https://www.mlb.com/cut4/cubs-fans-craziest-attempts-to-reverse-the-billy-goat-curse-c207407434
- https://www.si.com/mlb/cubs/onsi/news/on-this-day-chicago-cubs-history-curse-of-the-billy-goat-born
- https://www.legacy.com/news/william-sianis-and-the-curse-of-the-billy-goat
