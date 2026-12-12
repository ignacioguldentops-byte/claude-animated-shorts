# Standing instructions for this repository

The user makes viral vertical story reels with the skill in `SKILL.md`.

**Style (user's order 2026-11-30, overrides everything older):** the look of the user's reference short
(https://youtube.com/shorts/M-5gpEuGf0k): a realistic, detailed, well-lit 3D world (rich backgrounds, real materials,
light and shadow, moving cameras) with the simple doodle bean-head characters and gag cards on top. The painted-toon
Maradona-hair look is no longer enough ("están perdiendo calidad"). The reference build is `examples/ufc-jaula/`:
Blender (`bpy`) Cycles sets in `blender/`, doodle cards and staging in `src/u/` exported per frame; start from it.
Keep from the Maradona-hair reel: ~15-20 short shots, crash zooms, sparkles and gag cards, the
hook -> named everyman -> escalation -> "Espera..." -> "Verás:" -> ironic payoff formula, and its tarantella theme.

**Hook (user's order 2026-11-30):** the first line names an absurd cause and NOT the why: "X fue/existe por Y"
("El mejor penalti del mundo fue por una chocolatina", "La jaula de la UFC existe por una peli de Chuck Norris").
Never give cause and reason together (bad: "la Juventus viste así porque su camiseta se destiñó"); the why is revealed
along the reel, at "Verás:". Pick stories that are really striking (the Atlético "colchón" story was judged bad).

**Hook variant (user's order 2026-12-02, after the Mourinho basket reel, asking for "otro ... mismo deporte, misma calidad y
mismo todo"):** the reel must "empezar con algo tipo: si haces esto, te pasa esto". So the first line is a conditional:
"Si [absurd everyday action], [serious consequence]" ("Si te comes una empanada en el banquillo, te quedas sin trabajo").
(My reading, not the user's words: it still hides the why until "Verás:", as in the 2026-11-30 hook rule; I do not know
whether the user wants this form for every reel from now on or only for this one.)

**Story type (user's order 2026-12-01):** the UFC reel's picture quality was liked ("gusta la calidad") but its story was
judged bad. The user asked for the kind of story of the bar reel (`examples/servilleta-messi/`: an everyday place, a named
everyman, a famous football name, a humble object) told with the UFC quality, and suggested Barça's "trapos sucios".
`examples/cochinillo-figo/` (the 2002 Clásico pig's head, told from Manolo's bar) is the first one made this way.
The user's verdict on it (2026-12-02): "Me encanta" and asked for a new one - this is the model to repeat.
(My reading, not the user's words: the stories that worked - chocolate bar, napkin, hair - pair a big football name with
a silly everyday object.)

**Upload look (user's order 2026-12-02, about the reels once uploaded):** "cuando se suben se ven un poco borrosos, no tan
coloridos; quiero mucho color; y se cortan los bordes, se tienen que ver enteros en una pantalla". So: a lot of colour
(saturated sets, props and costumes - no grey/white/blue-only palettes), a sharp picture that survives re-encoding, and
nothing important near the edges.
(My reading, not the user's words: platforms crop/cover the edges, so faces, bodies' upper halves and gag cards stay inside a
safe zone - 8 % from each side, 7 % from the top, 12 % from the bottom - checked for every frame with
`examples/cesto-mourinho/blender/safe.py` and previewed with `lay.py`; lens blur almost off (f/9), a light unsharp mask and
BT.709 tags in the encode, as in `assemble_y.py`. The user has not said which platform or what exactly was cut.)

**Character drawing (user's feedback 2026-12-04, goat reel, on test stills):** "La barba larga esta muy mal hecha."
(My reading, not the user's words: details of the doodle characters are judged too - a beard must look drawn on purpose,
with shape and strands, and long hair must not close under the chin, where it reads as a beard. Fixed in
`examples/cabra-cubs/src/b/toon.ts`: `beardLong` and the "long" hair; start new reels from that file. I do not know
whether the user meant the old fan's beard or the fans' hair; the user has not yet said whether the fix is right.)

**Pace, hook, story and detail (user's feedback 2026-12-05, on the "dos oros" reel):** "estos son muy lentos, macho ... un poco
pesado de seguir" - the reels must be faster. The hook must hit at once and be about the prize itself ("algo como si gano
el oro, no sé qué pasa ... o cómo podría mejorar el oro si tal"). For that reel the user wanted only the pole vault ("se ve
mejor"), two men, and allowed an invented story ("te inventas la historia, da igual que sea inventada en este caso").
Detail "ha vuelto a bajar": "mucho más nivel de detalle, mayor calidad en los personajes, en las expresiones, en los fondos
... como el vídeo anterior del bar" (the cochinillo reel, `examples/cochinillo-figo/`).
(My reading, not the user's words: short lines with no gaps between them (the voice stays at +12 %), shots of 1-1.5 s,
35-40 s in all; realistic textured sets packed with props like the bar of the cochinillo reel, not plain coloured boxes;
characters framed closer so faces and expressions read. I do not know whether "invented" is allowed beyond that reel.)

**"Otro que funcione" (user's message 2026-12-09, after the bookshop reel `examples/libreria-mariko/`):** "Hazme otro q
funcione". The user did not say what failed.
(My reading, not the user's words: the bookshop reel ended on "nadie sabe por qué", so the viewer got no answer. I made
`examples/tostada-mantequilla/` shorter (31 s), about something everybody has lived, with a real and surprising answer
and one clear visual idea. I told the user this guess; the user has not confirmed it and has not yet judged the toast reel.)

**Video last (user's order 2026-12-09):** "por xierto esto quiero que siempre me des el último vídeo no le des un eyecto lo
último q me des quiero q sea el vídeo".
(My reading, not the user's words: every time I deliver a reel, the video file is the last thing in my reply - any text
goes first, then the mp4, and nothing after it. I do not know what "eyecto" means (perhaps "texto" or "proyecto"). I told
the user this reading; the user has not confirmed it.)

**Free topic after a market look (user's message 2026-12-09):** "Hazme uno de lo q quieras analiza el mercado y míralo".
(My reading, not the user's words: a reel on a topic of my choice, chosen after looking at what works for short videos now.
I made `examples/espagueti-feynman/`: 26 s, a hook the viewer can test at home, an ending that loops into the first shot
and a closing question to invite comments. The market figures I used come from tool vendors' blogs, so they are rough. The
user has not yet judged this reel.)

**"No está triunfando" (user's message 2026-12-10, after the spaghetti reel):** "Macho, este tipo no está triunfando ...
Necesitamos que este vídeo que subamos a millones de visitas. Dale, haz lo que sea en la cuenta, como si puedes, no sé, lo
que sea. Dale."
(My reading, not the user's words: the recent reels are not getting views and the next one must be a hit. The user did not
say which reels, which platform or how many views. I cannot act on the account: no connector for it exists in the session
(only Gmail, Calendar and Drive), and I do not know its name. What I measured that day, from the public Shorts pages of the
two channels of the user's reference shorts: "Un Minuto de Porqués" (invented parables with an impossible task or a deal:
"Lo condenaron a...", "Le ofrecieron un millón por...") had 22 of its last 48 shorts over a million views, the best 4.9 M;
on "Bookshelf" the hits were stories and riddles (5.6 M, 2.1 M, 1.8 M, 1 M) and the "why does this everyday thing happen"
shorts were its weakest (3 K to 41 K) - the family of my toast and spaghetti reels. Two channels only, and I have not seen
the user's own figures. So `examples/folio-millon/` is a deal parable in the bar of the cochinillo reel: "Si doblas este
folio diez veces, te doy un millón". I told the user this; the user has not yet judged that reel.)

**"Una cosa nueva": 2D dialogue sketch (user's order 2026-12-11):** after sending the short
https://youtube.com/shorts/kSFkuaSSfc0 and a screen recording of it ("analiza ... la parte de abajo del vídeo"), the user
wrote: "Estamos probando una cosa nueva ... un vídeo acerca de una temática que analices ... que está triunfando en canales
pequeños ... que tengan muchas visitas, pero que tengan pocos vídeos, y que la hagas con este nuevo estilo, y este nuevo
estilo de voz, y este nuevo todo". On the first test stills the user said: "no se parece mucho a lo que te pasé ... necesito
que analices dos frames concretos y repliques exactamente el estilo de animación. O sea, no que se parezca al personaje
porque tenga barba ... sino ... mismo grosor de la cabeza, mismo grosor de los brazos, mismo estilo de los brazos, todo
igual."
(My reading, not the user's words: the style of the reference's cartoon is to be matched in its construction, not its
character. Measured on two frames of the recording: black line of 4.5-5 % of the head width on head, body and limbs; arms
and legs are plain black lines without sleeves or drawn hands; body about 75 % as wide as the head; no ears or nose; solid
black eyes and mouth; thin brows; thin, softer lines in the background. "Nuevo estilo de voz" I took as acted character
dialogue with several voices instead of the narrator. `examples/mosca-aeropuerto/` is made this way: a 2D canvas engine
(`src/char.js`, `src/bg.js`, `src/show.js`), no Blender; start new sketches of this kind from it. The theme came from public
YouTube pages that day: "Weird Little Facts", 55 videos, 19 of 47 listed Shorts over a million views, all of the family "did
something absurd on purpose... and was right". I do not know whether this style replaces the 3D look for every reel or is a
test beside it; the user has not yet judged the finished reel, and I could not listen to the voices.)

**Second test of the 2D sketch: big head, no music, a character's story (user's feedback 2026-12-11, on the fly reel):**
"si te fijas no lleva música por detrás. Analiza la voz que tiene el vídeo que te pasé. Cópiala igual ... clónala igual ...
es menos fluida ... un hombre muy cabezón. Los nuestros son bastante poco cabezones ... Los ojos circulares negros. La boca
que se mueva, pero circular negra. La barbita ... como otro cambio de color [no puntos]. El pelo ... bien pegado a la
cabeza ... La ropa ... bien incrustada al cuerpo ... [los brazos] solo suben o bajan ... Quiero que se muevan de manera
realista ... salir en la unión de la cabeza y el cuerpo ... por el contorno ... el mismo grosor del cuerpo y de la cabeza
... las cejas ... muy finitas ... cambia de expresión, pero no por frame, sino que va cambiando a nivel real ... llora y le
sale azul de los ojos ... un objeto que sea bastante realista ... ya no debes estar buscando datos curiosos, debes hacerme
una historia buena ... una historia del personajillo este, pues su historia ... Igual que el vídeo."
(My reading, not the user's words: for sketches of this kind there is no music at all (voice and effects only); the story
is an invented, original one about the character, not a curious fact; the character is the big-headed rig of
`examples/cerdito-hucha/src/man.js` (pure black line of one weight, round black eyes, black mouth driven by the voice
track, tone stubble, hair cap with its line, arms with an elbow from the outline, every face value on an eased track),
with shaded "realistic" props on a flat room (`src/set.js`); start new sketches from that folder. The voice was NOT
cloned: it is a real actor's voice, I have no permission and no cloning tool here; I told the user and matched its measured
pitch (median 222 Hz, range 157-296 Hz) with `es-ES-AlvaroNeural` raised to median 216 Hz. This departs from the "+12 %
only" rule below for this style only. I cannot hear the result. The user judged this sketch the same day: see the next
note - the character was liked, the story and the matched voice were not.)

**Third test of the 2D sketch: a funny story with effects, the voice cloned (user's feedback 2026-12-11, on the piggy-bank
sketch):** "esa historia es una mierda, pues tipo la de la mano. La de la mano es como una historia graciosa en la que pasa
algo, en lo que luego la mano tiene como efectos especiales. El personaje está ya muy bien hecho, me encanta cómo se mueven
los brazos, cómo hace todo, pero la historia debe ser más interesante. Por ejemplo, una historia de uno que va mirando al
cielo y de repente le aparece un extraterrestre ... y la voz es una mierda, la voz no se parece en nada a la que te he
pasado. Usa cualquier página, cualquier CapCut, lo que necesites para clonar la misma voz. Tenemos permiso del autor del
vídeo, así que podemos clonar la voz." Asked about a paid cloning service: "No uso ninguna herramienta investígala tu con
cual puedo hacerlo si. Q sea de ojo no quiero pagar".
(My reading, not the user's words: the rig of `man.js` stays as it is; sketches of this kind tell a comic story in which
something happens and an object does something spectacular, not a sentimental one; the reference voice is cloned with a
free tool. `examples/regalo-ovni/` is made this way - a man, a visitor, a gift with a red button - and is the folder to
start the next sketch from: it has the visitor variant of the rig, the night set, the props, and the voice pipeline. The
clone is speech-to-speech conversion with Chatterbox's S3Gen (MIT, free, local, weights from Hugging Face; the user approved
adding `huggingface.co` and `us.aws.cdn.hf.co` to the environment "Nuevo reel"): stock-voice takes give words and timing,
`voice/clone/convert.py` puts the reference voice on them; the model's provenance watermark stays on; the reference clip and
the weights are not in the repository and must be fetched again in a new session. Measured speaker similarity with the
reference: 0.77 for the converted lines, against 0.32 for the piggy-bank voice and 0.76 between the two halves of the
reference itself - by the model's own encoder, and I cannot hear it. The permission is the user's statement; I have not seen
it, and it has to cover the person whose voice it is. The ElevenLabs key saved on the environment is rejected as invalid and
is not used. I do not know what "de ojo" means. The user judged this sketch the same day: see the next note.)

**Fourth test of the 2D sketch: film-like shots, another story, a closer voice (user's feedback 2026-12-11, on the alien
sketch):** "La voz todavía no me encanta. Prueba con otra historia. Y los fondos son más, es decir, si te fijas en los
planos, de repente ahí alumbra la cara ... está más grabado como una película en la que alumbra la cara, luego sube el plano
y alumbra una mano. Va cambiando los planos ... prueba a cambiar los planos, está con otra historia. Y otra voz, la voz
tampoco está muy clavada a la otra."
(My reading, not the user's words: framing changes on every beat - close-ups, inserts, over-the-shoulder, low angle, wide -
and light picks out one subject per shot (a face, then a hand as the shot moves up); backgrounds packed with colourful
detail. `examples/espejo-lunes/` (a man, his reflection, a swap to escape Mondays) is made this way and is the folder to
start the next sketch from: it adds `src/light.js` (a light map multiplied over each frame), a back view and a mirrored
variant of the rig, and a busy bathroom set. Voice: the conversion reference is now only the clean speech stretches of the
user's recording (the recording is a streamer's reaction clip of a dubbed cartoon, with laughter over it), no effect on any
character, a few lines moved to the reference's register with Praat PSOLA; similarity 0.81 against 0.77 before, by the
model's own encoder. The acting still comes from the stock voice; I cannot hear the result. The user judged the voice the
same day: see the next note.)

**The voice, again (user's message 2026-12-11, on the mirror sketch):** "La vo mo es igual!" (the voice is still not the
same).
(My reading, not the user's words: converting a stock voice copies the timbre but keeps the stock acting, and that is what
is heard as "not the same"; the encoder's similarity number (0.81) did not catch it. In `examples/espejo-lunes/` version 2
the lines are spoken directly in the reference voice by Chatterbox Multilingual zero-shot text-to-speech (MIT, local,
Spanish; weights from Hugging Face, not in the repository), so rhythm and intonation come from the reference too; several
takes per line, Whisper small checks that each says the script, the model's junk tails are cut, and a scream or a
one-syllable line (which the model fails on) keeps a converted take. Start the next sketch's voice from
`examples/espejo-lunes/voice/` (`clone/tts_clone.py`, `clone/select_takes.py`, `post_tts.py`). I cannot hear the result;
the user has not yet judged version 2. A longer clean sample of the same voice would probably help most.)

**Scheduling and the next sketch (user's message 2026-12-11, after the mirror sketch v2):** "Programa este oara Malana
Programar este que acabas de hacer para mañana en los 3 canales y haz otro nuevo. Dale, adelante."
(My reading, not the user's words: schedule the mirror reel for tomorrow on the user's three channels - I assume YouTube,
TikTok and Instagram; the user did not name them - and make a new sketch. I cannot schedule: the session has no connector
for those platforms (only Gmail, Calendar and Drive). I showed the Buffer and Metricool connectors and wrote ready-to-paste
titles, descriptions and hashtags in `examples/mando-pilas/PUBLICAR.md`. The new sketch is `examples/mando-pilas/` (a
golden remote that pauses, rewinds and fast-forwards; the battery dies), made like the mirror sketch v2 and the folder to
start the next one from: it adds the living-room set `src/salon.js`, the cat, the aged face and the beard in `man.js`,
and `voice/old.py` for an older voice. The user has not yet judged it.)

**Polish, cuts and colour (user's feedback 2026-12-12, on the remote sketch):** "Esta bien Oero no esta muy pulido las cosas
se cortan me falta mas color".
(My reading, not the user's words: the story was accepted; the picture needs more colour and finish, and nothing should be
sliced by the frame. In `examples/mando-pilas/` version 2: the light pass lifts the dark 42 % towards white and a grade
(saturation x1.3) goes over every frame; the man is framed whole, head to slippers, in every shot of him; each shot probes
its first and last camera and leaves out any small item (wall frames, clock, cat, bowl) it would show only in part; and
`qa.cjs` checks all frames for held props or the cat cut by the frame and heads outside the safe zone. Use both in the
next sketch. The beard was redrawn (tufts, curled tip, S-strands). The user has not yet judged version 2.)

Other standing rules: Spanish narration with the voice `es-ES-AlvaroNeural` at a flat +12 % ONLY (the Maradona-hair voice; user's order 2026-11-23, every reel; never slower), one catchy looping music theme as in the Maradona-hair reel, ~50 s,
1080x1920, under 30 MB, -14 LUFS, no captions/logos/real likenesses, characters never clip into props or each other,
reply to the user in Spanish.
Never blurry: light lens blur only, no grain, cards never upscaled, highest bitrate under 30 MB (user's order 2026-11-23).
