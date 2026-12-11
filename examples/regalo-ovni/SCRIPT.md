# El regalo (2D sketch, third test of the "new style": a funny story with effects, and the cloned voice)

`regalo_reel_es.mp4`: 21.3 s, 1080x1920, 30 fps, 640 frames, 29.6 MB (10800k video), -14.1 LUFS and true peak -1.3 dBFS
measured in the mp4, BT.709. No music. `preview.jpg`: eight frames taken from the mp4.

## The request (user, 2026-12-11, after the piggy-bank sketch `examples/cerdito-hucha/`)

"Se pone una historia un poco más guay, ¿sabes? Es decir, esa historia es una mierda, pues tipo la de la mano. La de la
mano es como una historia graciosa en la que pasa algo, en lo que luego la mano tiene como efectos especiales. El personaje
está ya muy bien hecho, me encanta cómo se mueven los brazos, cómo hace todo, pero la historia debe ser más interesante.
Por ejemplo, una historia de uno que va mirando al cielo y de repente le aparece un extraterrestre y yo qué sé, algo así.
Pero luego, y la voz es una mierda, la voz no se parece en nada a la que te he pasado. Usa cualquier página, cualquier
CapCut, lo que necesites para clonar la misma voz. Tenemos permiso del autor del vídeo, así que podemos clonar la voz."

And, when I asked about the paid cloning service whose key did not work: "No uso ninguna herramienta investígala tu con
cual puedo hacerlo si. Q sea de ojo no quiero pagar".

My reading (not the user's words): keep the character rig exactly as it is; a comic story in which something happens and
an object does something spectacular; the user's own example (a man looking at the sky, an alien appears) taken as the
premise; the reference voice cloned with a free tool, no paid account. "de ojo" I do not understand; I took the message as
"find the tool yourself, I do not want to pay".

## The story (invented by me, on the user's premise)

Paco looks at the stars and asks whether anybody is up there. Somebody answers, next to him. The visitor brings a gift
that cures every illness, and explains it with his eyes closed: do not touch the red button.

| # | Frames | Who | Line |
| --- | --- | --- | --- |
| P1 | 15-54 | Paco | ¿Habrá alguien ahí arriba? |
| A1 | 62-73 | Visitor | Sí. |
| - | 73-91 | | (Paco's eyes slide to the side; he turns) |
| P2 | 91-118 | Paco | ¡Aaaaaah! |
| A2 | 124-194 | Visitor | Tranquilo, humano. Vengo en paz. |
| A3 | 199-232 | Visitor | Te traigo un regalo. (the gift pops up and hovers) |
| A3b | 238-286 | Visitor | Cura todas las enfermedades. (it projects a hologram above them) |
| P3 | 290-336 | Paco | ¿¡Todas!? ¿Y cómo funciona? |
| A4 | 340-406 | Visitor | Muy fácil. Pero no toques el botón roj- (cut off) |
| P4 | 405-417 | Paco | ¿Este? (click) |
| - | 417-471 | | (the gift charges red, a bolt hits the visitor, he is a heap of ash with two antennae; the gift falls) |
| P5 | 474-484 | Paco | Uy. |
| - | 484-519 | | (he hides his hands, looks up: the saucer is empty, lights on) |
| P6 | 519-543 | Paco | Pues me lo quedo. |
| - | 543-557 | | (the beam takes him up) |
| P7 | 557-573 | Paco | ¡A Benidorm! (in the dome, with sunglasses) |
| - | 573-639 | | (the saucer zips away; on the hill, one antenna gives up) |

Sixteen shots, 21 s. Own characters and story; the reference's man and its monkey's paw are not reproduced.

## The picture

Same engine and rig as the piggy-bank sketch (`src/eng.js`, `src/man.js`): big head, one pure black line, round black eyes,
black mouth driven by the voice, line arms with an elbow, every face value on an eased track. New in `man.js`: the visitor
(`ZORG`: same construction, mint skin, two antennae, magenta suit). `src/set.js`: a night hill in three parallax layers
(sky with moon, stars and a shooting star; mountains, a town with lights and pines; the hill with grass and flowers) and
the shaded "real" props: the saucer (metal hull, glass dome, running lights, beam), the gift (metal ball, glowing band, red
button, hologram), the electric bolt, the ash. `src/show.js`: every shot is keyed to the line, word and beat frames of
`src/timeline.json`, so a re-timed voice keeps the staging.

Build and render (the frames go straight into a near-lossless intermediate video: the disk of the session was nearly full):

```bash
./node_modules/.bin/esbuild src/main.js --bundle --format=iife --outfile=out/main.js
```

```bash
node render_pipe.cjs out/main.js out/inter.mkv
```

```bash
python3 assemble_v.py out/inter.mkv audio/mix_final.wav out/regalo_reel_es.mp4 10800k
```

`render.cjs <bundle> <dir> "a-b"` still writes single PNG frames for tests; `sheet.py` makes contact sheets with the
safe-zone guide.

## The voice: cloned from the reference clip, free and local

The user states: "Tenemos permiso del autor del vídeo, así que podemos clonar la voz." I went ahead on that statement. I
have not seen the permission; it has to cover the person whose voice it is, who may not be the author of the video.

* Tool: speech-to-speech voice conversion with the S3Gen model of Chatterbox (Resemble AI, MIT licence, weights from
  `huggingface.co/ResembleAI/chatterbox`, 1.06 GB, run on CPU, no account, no payment). The paid service tried first was
  not used: its key was rejected, and the user does not want to pay.
* How: each line is first spoken by a stock voice (`voice/gen.py`, edge-tts: `es-ES-AlvaroNeural` for Paco,
  `es-MX-JorgeNeural` for the visitor) - that take gives the words, the timing and the intonation. `voice/clone/convert.py`
  then replaces the voice with the one of the reference clip (the first 9.3 s of the user's screen recording, the spoken
  part). `voice/post.py` mutes the pauses (the reference has a steady background that the model copies into silences),
  stretches the scream, lowers the visitor's lines by 5 % with a short echo so the two characters differ, and levels the
  lines. `voice/fin/` holds the result.
* The model's own provenance watermark (Resemble "Perth", inaudible) is applied to every converted line; I left it on.
* The reference clip and the model weights are not in the repository.

What I measured (`voice/clone/measure2.py`; cosine similarity of the speaker vector, 1 = same voice; the encoder is the one
inside the conversion model, so this is not an independent judge):

| Audio | Similarity with the reference | Pitch, 10th / median / 90th percentile |
| --- | --- | --- |
| The reference, one half against the other | 0.76 | 196 / 226 / 294 Hz |
| Voice of the piggy-bank sketch (stock voice raised in pitch) | 0.32 | 175 / 240 / 308 Hz |
| The stock takes of this sketch, before conversion | 0.43 | 96 / 133 / 222 Hz |
| The twelve converted lines as used in the reel, joined | 0.77 | 154 / 213 / 289 Hz |

Single lines score lower than the joined set (0.45 to 0.58 for the five I measured: the lines are short). **I cannot
listen**, so whether it sounds like the reference to a person, and whether the conversion left artefacts, is not checked.

## Sound

`audio/mix_o.py`: the voice, synthesized effects (pop and sparkle of the gift, hologram, button click, charge-up, the zap,
the poof, saucer hum, beam, zip, the antenna) and quiet crickets. No music. `audio/loud.py` sets the level with a
look-ahead limiter on the 4x oversampled signal: -14.0 LUFS, true peak -1.6 dBFS in the mix.

## Checks

Done: the intermediate has 640 frames of 1080x1920 (ffprobe), no drawing errors in the render log; the whole reel looked at
on contact sheets, one frame in four, with the safe-zone guide, and corrected (arms crossing the face, the button insert,
the hologram, the saucer cut by the frame in the visitor's close-up, the scream drifting out of the safe zone); 18 frames
taken from the final mp4 looked at; ffprobe and loudness of the mp4 as given at the top.

Not done: nothing was heard (voice likeness, lip-sync against the sound, the balance of the effects); the frames between
the sampled ones were not looked at after the last three corrections (saucer position in the close-up, one arm, the
scream), only the 18 from the mp4; no automatic per-frame safe-zone test. Known: in the two-shots the saucer in the
background and, in the scream, Paco's raised hand reach past the safe zone; the faces stay inside.
