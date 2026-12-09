# El espagueti (why dry spaghetti almost never breaks in two; the physics is real, Nico and his grandmother are invented)

`espagueti_reel_es.mp4`: 26.0 s, 1080x1920, 30 fps, 781 frames, 28.0 MB, -14.0 LUFS. One new set file
(`blender/spag.py`, set `spag`) holds three places: an Italian grandmother's kitchen, the physicist's kitchen at night
and a lab with a machine that twists and bends a spaghetti. The spaghetti is a real 3D object: 28 short links that
`render.py` places on every frame, so it bends, snaps and whips in the set's own light.

User's request (2026-12-09), after the toast reel (`examples/tostada-mantequilla/`):

> Hazme uno de lo q quieras analiza el mercado y míralo por xierto esto quiero que siempre me des el último vídeo no le
> des un eyecto lo último q me des quiero q sea el vídeo

My reading, not the user's words:
- A new reel on a topic of my choice, chosen after looking at what works for short videos now.
- A standing order about delivery: the video must be the last thing I hand over (text first, then the file, nothing
  after it). I do not know what "eyecto" means (perhaps "texto" or "proyecto").

## What I looked at ("analiza el mercado")

Web searches on 2026-12-09. The figures come from tool vendors' blogs (Metricool, vidIQ, Toptal), not from the
platforms, so they are rough:
- The average time a viewer stays on a Short is said to have fallen to about 16 s, and about half of the viral ones
  last 20 to 40 s.
- The hook has to land in the first one or two seconds; something should change on screen every two or three seconds.
- Rewatches (loops) and comments are said to help.

What I did with it (my choices):
- 26 s, the shortest reel so far.
- The hook is a challenge the viewer can test at home with one spaghetti.
- The last shot is Nico starting to bend a new spaghetti, which is the first shot's action, so the reel loops.
- It ends on a question that divides people (do you break your spaghetti?), to invite comments.
- The topic is the same family as the toast reel (an everyday thing with a real, surprising answer). The user has not
  judged the toast reel, so I do not know whether that family is the right one.

## Narration (es-ES-AlvaroNeural, +12 %)

0. Si doblas un espagueti, casi nunca se parte en dos. Y eso desesperó a un premio Nobel.
1. Nico solo quiere que quepan en la olla: los dobla... ¡y tres trozos! Siempre.
2. Espera... ¿y el Nobel?
3. Verás: Feynman pasó horas rompiendo espaguetis en una cocina... y se rindió.
4. La respuesta tardó años: al partirse, el espagueti da un latigazo... y se vuelve a romper.
5. ¿El truco? Retuércelo casi una vuelta y dóblalo despacio: se parte en dos.
6. Aunque la abuela de Nico, italiana, opina otra cosa.
7. ¿Y tú... los partes?

(`voice/lines.py` writes "Fáinman" so that the Spanish voice says the name right.)

## What is seen

| Frames | What happens |
|---|---|
| 0-79 | The hook: Nico, tongue out, bends a spaghetti over the kitchen table. At frame 40 it snaps: two stubs stay in his fists and the middle piece flies onto the table. A crossed-out "2" pops on his chest. |
| 80-130 | Whip pan to the physicist's kitchen at night: broken spaghetti all over the table and the floor, and he pulls his hair. A "NOBEL" medal pops up. |
| 131-185 | Nico ("HOLA, SOY NICO") pushes down the spaghetti that stick out of the red pot; they spring back. |
| 186-231 | At the table he bends one: crack, and the tags 1, 2, 3 pop on the three pieces. |
| 232-244 | "Siempre": looking down at the table covered in pieces, with a tally card. |
| 245-281 | "Espera...": crash zoom on Nico, a "?" and a thought bubble with the medal. The music drops out. |
| 282-322 | "Verás:": the physicist, cheerful, snaps one at his table; a clock appears. |
| 323-374 | Hours go by: he snaps one every nine frames, the clock spins, the heaps grow and the camera pulls back over a floor covered in pieces. |
| 375-394 | He gives up: dazed, stars over his head, a white flag. |
| 395-433 | He sleeps on his feet among the heaps; the pages of a calendar tear off and stop at "2005". |
| 434-527 | Cut with a crash zoom to the slow replay ("CÁMARA LENTA") in front of a blue backdrop: two fists bend the spaghetti; first crack; a red spark and a yellow arrow ride the bend that runs along the right piece towards the fist ("¡LATIGAZO!"); second crack; the camera pulls back on the three pieces, tagged 1, 2, 3. |
| 528-545 | Cut to the lab: two students behind their machine, and a light bulb. |
| 546-638 | Close on the machine: the crank turns almost a full turn (a yellow arc card), then the pink clamp slides in and the spaghetti bows down. At frame 614 it snaps in exactly two: a green "2" with a tick, confetti, the students cheer. |
| 639-694 | Nico, proud, holds his two halves. His grandmother slides in behind him; an Italian flag pops over her; Nico starts to sweat. |
| 695-724 | Crash zoom on the grandmother: a wooden spoon in her raised hand and a red anger mark. |
| 725-780 | Nico in front of the table with a "?" for the viewer, the grandmother and her spoon behind. From frame 759 he starts to bend a new spaghetti, as in the first shot. |

## The facts (and what is invented)

- **Real:**
  - A dry spaghetti bent from its two ends almost always breaks into three or more pieces.
  - Richard Feynman (Nobel Prize in Physics, 1965, for other work) and Danny Hillis spent "a couple of hours" breaking
    spaghetti in a kitchen and ended with "no real good theory". This is Hillis's account in Christopher Sykes's book
    *No Ordinary Genius*.
  - Basile Audoly and Sébastien Neukirch explained it in 2005 (*Physical Review Letters* 95, 095505, "Fragmentation of
    Rods by Cascading Cracks: Why Spaghetti Does Not Break in Half"): after the first break, a bending wave runs along
    each piece and raises the curvature further on, so the piece breaks again. They won the Ig Nobel Prize for Physics
    in 2006.
  - Ronald Heisser and Vishal Patil (with Norbert Stoop, Emmanuel Villermaux and Jörn Dunkel) showed in 2018
    (*PNAS* 115(35), "Controlling fracture cascades through twisting and quenching") that a spaghetti twisted past a
    critical angle and then bent breaks in two. Heisser built a device with a clamp that turns and a clamp that slides.
- **Simplified or not confirmed:**
  - "Casi nunca": it can break in two now and then.
  - "Casi una vuelta": news reports give about 270 degrees for their spaghetti; I did not find the figure in the
    paper itself. The crank in the reel turns 0.9 of a turn.
  - "Tardó años": I did not check the year of the kitchen afternoon, so the calendar only shows the year of the
    answer, 2005.
  - The slow replay draws the wave as one bump that runs towards the fist. The real wave is more complex.
- **Invented:** Nico, his Italian grandmother and her opinion, the look of the physicist and of the two students
  (generic doodles, not likenesses), the physicist's kitchen and his white flag.

## Sources

- https://sciencenews.org/article/thats-way-spaghetti-crumbles
- https://news.mit.edu/2018/mit-mathematicians-solve-age-old-spaghetti-mystery-0813
- https://pmc.ncbi.nlm.nih.gov/articles/PMC6126751
- https://physicsworld.com/a/the-physics-of-pasta/
- https://plus.maths.org/content/spaghetti-breakthrough
- https://www.npr.org/2018/08/16/639149643/researchers-figure-out-how-to-break-spaghetti-into-only-2-pieces
- https://www.openculture.com/2018/09/mit-students-solve-spaghetti-breaking-mystery-stumped-richard-feynman.html
- https://www.lanacion.com.ar/lifestyle/en-las-redes/la-ciencia-de-la-pasta-por-que-los-cientificos-llevan-un-siglo-obsesionados-con-los-espaguetis-nid13042025/
- Market: https://metricool.com/es/tendencias-youtube/ , https://vidiq.com/blog/post/youtube-shorts-algorithm/ ,
  https://www.toptal.com/creator/post/youtube-shorts-length

## How it is made

The scripts keep the paths of the working folder (`/home/user/spag`); change them to run elsewhere.

1. Voice: `voice/gen.py` (lines in `voice/lines.py`), then `voice/timing.py` writes `src/s/timing.ts` (781 frames).
2. Set: `blender/spag.py` builds `sets/spag.blend`. It imports `tosta.py`, `bk.py`, `ci.py` and `circuito_parts.py`
   (here), `libro.py` (in `examples/libreria-mariko/blender/`) and, through `ci.py`, `circuito_tex.py` and
   `circuito_car.py` (in `examples/f1-recta/blender/`).
3. Staging: `blender/rebuild.sh` type-checks and bundles `src/s/` and exports one JSON per frame plus the cards.
   - `src/s/story.ts`: the camera of the 16 shots.
   - `src/s/stage.ts`: the figures, the gag cards and the spaghetti. `bendSnap` bends the 28 links in a U between two
     fists and breaks them in three; the slow replay lets a release front with a curvature bump run along each piece;
     `machine` bows the rod between the crank and the sliding clamp and breaks it in two.
   - `src/s/toon.ts`: an arm drawn to a hand point now keeps its elbow outwards, without a big loop, when the figure
     faces the camera.
   - Card images are cached by key. After a change in how a figure is drawn, empty `cards/k/` before `rebuild.sh`:
     otherwise old drawings stay (this happened here with the arms).
4. Checks: `blender/safe.py 2` (safe zone), test frames with `render.py spag <dir> "<frames>" 30 2`, sheets with `cs.py`.
5. Render: `blender/runq.py 115` (resumable), about 11.5 s per frame.
6. Audio: `audio/mix_k.py`, then loudnorm to -14 LUFS.
7. Video: `blender/assemble_y.py audio/mix.wav out/espagueti_reel_es.mp4 <bitrate>`.
