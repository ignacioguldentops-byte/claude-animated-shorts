# El cerdito (2D sketch, second test of the "new style")

`cerdito_reel_es.mp4`: 24.1 s, 1080x1920, 30 fps, 724 frames, 29.24 MB (9400k video), -14.0 LUFS, peak -1.5 dBFS in the
mix (-2.2 dBFS measured in the mp4), BT.709. No music. `preview.jpg`: eight frames taken from the mp4.

## The request (user, 2026-12-11, after the fly reel `examples/mosca-aeropuerto/`)

"Pues si te fijas no lleva música por detrás. Analiza la voz que tiene el vídeo que te pasé. Cópiala igual. Es decir, tienes
aplicaciones de clonación ... así que clónala igual. ... lo que noto es que es menos fluida. ... era un hombre muy cabezón.
Los nuestros son bastante poco cabezones. Con bastante más color ... quiero que tenga cabeza grande. Los ojos circulares
negros. La boca que se mueva, pero circular negra. La barbita, que sea como un contorno simplemente, no como puntos que le
salen, como otro cambio de color. El pelo ... bien pegado a la cabeza, rodeando. La ropa ... bien incrustada al cuerpo. Las
manos ... solo suben o bajan ... Quiero que se muevan de manera realista, como si se ponen brazos de verdad. ... el
contorno debería ser más negro y los brazos salir en la unión de la cabeza y el cuerpo ... por el contorno. ... el mismo
contorno del brazo tiene que ser el mismo grosor del cuerpo y de la cabeza. Luego también que tenga el contorno el pelo.
... las cejas, que no estén encima, que estén como por los ojos ... muy finitas y simplemente se vayan moviendo ... este
cambia de expresión, pero no por frame, sino que va cambiando a nivel real. Es decir, está sorprendido, hace la boca más
pequeña, llora y le sale azul de los ojos, las cejas se le arquean ... a nivel de fondo no está mal tampoco ... me gustaría
... quizá más detalle. ... Analiza bien el contorno y luego tengo un objeto que sea bastante realista, es decir, la mano,
por ejemplo, en este caso es muy realista ... Hazla de otra cosa ... ya no debes estar buscando datos curiosos, debes
hacerme una historia buena acerca de algo que le puede interesar a la gente ... una historia del personajillo este, pues su
historia, ¿sabes? Igual que el vídeo."

## What I did with each point (my reading; the user has not yet judged the result)

| The user's point | In this sketch |
| --- | --- |
| No music | Voice and effects only (`audio/mix_c.py`); a very quiet room tone so the silences are not dead. |
| Copy the voice, clone it | **Not cloned.** The reference voice is a real actor's and I have no permission to copy it, and this session has no cloning tool. I measured it instead and matched it with a stock synthetic voice: see "The voice". |
| Less fluid than theirs | Every pose and face value is a number on an eased track, drawn on ones (30 fps): nothing snaps from one drawing to the next, apart from the cuts. |
| A very big head | Head 244 units wide on a body 150 wide; the head is about half of the figure seen above the table. |
| Round black eyes, a black mouth that moves | Solid black discs; the mouth is one black shape whose width, opening and roundness follow the vowels of each word and the loudness of the real voice track. |
| Stubble as a tone, not dots | A darker skin tone on the lower face with one clean edge. |
| Hair hugging the head, with its line | A short cap with sideburns, clipped to the head, with its own black line. |
| Clothes set into the body | The shirt (print, collar, buttons) is drawn inside the body shape, under the body's line. |
| Arms like real arms, from the outline where head and body meet | Two-bone arms with an elbow (inverse kinematics), drawn as one black line from the body's outline just under the head; they reach, point, count, stroke, swing and hold things. |
| One line weight, blacker | Pure black, 12.5 units (5.1 % of the head width) on head, body and arms. |
| Thin brows by the eyes that animate; expressions that change live | Thin brows just above the eyes with height, tilt and curve as tracks; surprise makes the eyes grow and the mouth shrink; crying is blue running from the eyes. |
| A bit more background detail | A room: patterned wall, window with a city, curtains, calendar with crossed days, shelf with a globe, books and a toy plane, world map with a route, packed suitcase. Thin soft lines, as in the reference. |
| One quite realistic object | The ceramic piggy bank (glaze, highlights, shadow), the hammer, the note and the magnet are shaded; everything else is flat. |
| A story of the little man, not a curious fact | An invented, original story (below). Own character: the reference's man (glasses, check shirt, tie) is not reproduced. |

## The story (invented by me)

Paco has fed a piggy bank for twenty years to go round the world. Today he breaks it. Inside there is a note from his wife.

| # | Frames | Line (one voice, Paco) |
| --- | --- | --- |
| L1 | 6-48 | Cerdito... hoy te rompo. |
| L2 | 57-122 | Veinte años metiéndote una moneda cada día. |
| L3 | 130-237 | Sin vacaciones. Sin caprichos. Sin pizza los viernes. |
| L4 | 246-322 | ¡Y hoy, por fin, me voy a dar la vuelta al mundo! |
| L5 | 341-381 | Perdóname, amigo. |
| - | 381-434 | (wind-up, hammer, the pig bursts: no coins, a folded note and a magnet) |
| L6 | 434-452 | ¿Una nota? |
| L7 | 474-621 | (reads) Cariño: cogí lo del cerdito. Ya he dado yo la vuelta al mundo. Te traje un imán. |
| L8 | 661-684 | (holding the magnet, crying, then a forced smile) Es bonito. |

Eleven shots: hammer up; coins; three jump-cut close-ups counting on the fingers; arms up and a whip pan to the map and the
suitcase; goodbye to the pig; the smash (insert); the note; the note read in the hands; the face while it sinks in; the
last line of the note; the magnet (insert); the end.

## The voice

Measured on the reference's dialogue (10.5 s of the user's screen recording, autocorrelation pitch tracker): median pitch
222 Hz, 10-90 % range 157-296 Hz, about 2.8 words per second. I tried 22 male Spanish stock voices; `es-ES-AlvaroNeural`
had the widest pitch movement and the second closest long-term spectrum. The service's pitch control tops out near +50 %,
so the lines are generated at +44..+66 Hz (`voice/lines.py`) and then raised x1.37 with a formant-preserving shift
(`voice/gen.py`). Result over all lines: median 216 Hz, 10-90 % range 151-302 Hz. **I cannot listen**: the match is by
these numbers only; whether it sounds natural or like the reference, I do not know. This breaks the standing rule "Álvaro
at a flat +12 % only" on purpose, because the user asked for the reference's voice for this style.

## How it is made

`voice/gen.py` (lines) -> `voice/timeline.py` (`src/timeline.json`, `audio/voice.wav`; inner silences over 0.42 s cut to
0.32 s) -> `voice/env.py` (`src/env.json`) -> esbuild bundle of `src/main.js` -> `render.cjs` (headless Chromium, one PNG
per frame) -> `audio/mix_c.py` -> `ffmpeg -af volume=6.9dB,alimiter=limit=0.76:attack=3:release=60:level=disabled`
-> `assemble_f.py mix_final.wav out.mp4 9400k` (x264 two-pass, BT.709).
`src/man.js` is the character, `src/set.js` the room and props, `src/show.js` the staging.

## Checks

Done: 724 frames rendered, all 1080x1920; the whole reel looked at on contact sheets (one frame in five) with the safe-zone
guide, and 27 + 18 frames taken from the mp4; ffprobe (h264, 30 fps, 724 frames, BT.709, 24.13 s, 29.24 MB); loudness of
the mp4 -14.0 LUFS. The word marks were compared with the sound: after a pause they start 0.11-0.23 s early, so each mark
is moved to the first sound and the mouth only opens when the voice track is loud.

Not done / known weak points: nothing was heard (voice, effects, lip sync by ear); no captions, so the note's text is the
only writing; in the close-ups the head reaches the edge of the 8 % side margin; the hammer leaves the frame when Paco
points to the map; the story is invented, as in the reference's sketches.
