# El espejo (2D sketch, 19.5 s)

## What the user asked (2026-12-11, on the alien sketch `examples/regalo-ovni/`)

> "La voz todavía no me encanta. Prueba con otra historia. Y los fondos son más, es decir, si te fijas en los planos, de
> repente ahí alumbra la cara, de repente alumbra está más grabado como una película en la que alumbra la cara, luego sube
> el plano y alumbra una mano. Va cambiando los planos, pero bueno, prueba a cambiar los planos, está con otra historia. Y
> otra voz, la voz tampoco está muy clavada a la otra."

My reading (not the user's words): a new comic story; shots that change on every beat like a film (close-ups, inserts,
over-the-shoulder, low angle, wide), with light that picks out a face and then, as the shot moves up, a hand; richer
backgrounds; and a voice closer to the reference.

## Story

Paco brushes his teeth at night, worn out: "Uf... mañana es lunes." He blinks; his reflection does not, and grins: "¿Te lo
cambio?" Paco screams. The reflection: "Tu vida por la mía. Aquí dentro no hay lunes." - and behind the glass the bathroom
turns into a beach. "¿¡No hay lunes!?" "Ni jefe." A glowing hand comes out of the glass. "¡Trato hecho!" Handshake, flash, swirl:
they swap. The reflection, now outside: "¡Libre! ¡Por fin libre!" The night goes by in the window; at 6:00 the phone rings.
"¿Qué es ese ruido?" Paco, on the beach behind the glass, in sunglasses with a coconut: "El lunes." The reflection presses
against the glass: "Oye... ¿cambiamos otra vez?" "No." Paco pulls a blind down over the mirror. The alarm rings again; the
new Paco cries blue tears.

| shot | line / beat | framing and light |
|---|---|---|
| A | brushing, "Uf... mañana es lunes." | close-up, face in a warm pool of light, the rest dark |
| B | the blink | two-shot side on: man and mirror |
| C | "¿Te lo cambio?" | over his shoulder, into the mirror, push-in |
| D | the scream | medium shot, crash zoom, the bulbs flicker, the brush flies |
| E | "Tu vida por la mía." | close on the glass, palm on it, cyan glow |
| F | "Aquí dentro no hay lunes." | two-shot; the beach appears and its light falls across his face |
| G | "¿¡No hay lunes!?" | low tilted close-up, stars in his eyes |
| H | "Ni jefe." | starts on his lit face, moves up to the glowing hand coming out of the glass |
| I | "¡Trato hecho!" | insert of the handshake, flash |
| J | the swap | spinning swirl, they cross over |
| K | "¡Libre! ¡Por fin libre!" | wide of the whole bathroom |
| L | the night goes by | the window, night to sunrise |
| M | the alarm | insert of the phone |
| N | "¿Qué es ese ruido?" | close-up lit from below by the phone |
| O | "El lunes." | the beach behind the glass |
| P | "¿Cambiamos otra vez?" | from inside the mirror, him pressed against the glass |
| Q | "No." + the blind | the beach, the blind comes down |
| R | the alarm again | close-up, blue tears |

## Picture

`src/`: same engine and rig as the alien sketch (`man.js`, liked by the user), plus a back view of the head, the
reflection's mirrored hair parting, and longer fingers for inserts. `set.js`: a bathroom packed with colour (coral printed
wall, turquoise tiles with patterned ones, mustard/teal checker floor, window with curtains and a town, shelf with
bottles, striped towel, plant, pink vanity with marble top, basin, cup and brushes, rubber duck, golden mirror with three
bulbs, the world behind the glass and its beach, the phone). `light.js`: a light map (ambient colour + additive pools)
multiplied over each frame, so each shot lights only its subject; bulbs and the hand's glow are drawn after it.

## Voice

### Version 2 (2026-12-11): the voice is cloned with a text-to-speech model, not converted

The user, on version 1: "La vo mo es igual!" (the voice is still not the same). Version 1 converted stock takes, so the
timbre came from the reference but the rhythm and intonation came from the stock voice. Version 2 speaks the lines
directly in the reference voice with Chatterbox Multilingual (MIT, local, Spanish), zero-shot from the clean reference
clip, so the rhythm and intonation come from the reference too:
- `voice/clone/tts_clone.py`: several takes per line (`voice/tts_lines.json`, then `voice/tts_lines2.json` for lines
  that came out wrong; text, exaggeration, cfg weight);
- `voice/clone/select_takes.py`: Whisper small (Apache-2.0) transcribes every take; takes that do not say the line
  (character error rate over 0.12) are dropped; of the rest, the one closest to the reference voice is kept;
- `voice/post_tts.py` (picks in `voice/tts_final.json`): trims silence, cuts the junk the model adds after some lines
  (breath noise, or a second phrase such as "¿Qué es esto?" after R5; Whisper found no word of the script in those
  tails), levels the lines;
- two lines changed so the model says them well: "Uf... mañana es lunes." and "¡Trato hecho!" ("¡Trato!" came out as
  "¡Rato!"). "El lunes." came out doubled in every take; the first one is kept;
- the scream (P2) and the one-word "No." (P6) keep their version-1 takes: the model fails on them.
All twelve final lines are transcribed back correctly by Whisper.

Speaker similarity (cosine of the conversion model's own speaker encoder, not an independent judge): version-2 lines 0.775,
version-1 lines 0.81 - but version 1 was rejected by ear, so this number does not measure what the user hears; passing
the version-2 lines through the converter as well gave 0.77, no gain. Median pitch: reference 221 Hz, lines 176-241 Hz
(R4, a shout, 299 Hz). The lines are slower than the stock voice, so the reel is 22.3 s instead of 19.5 s.
Nobody has listened to the result in this session.

### Version 1

Stock takes (`es-ES-AlvaroNeural`, `voice/gen.py`) give words and timing; Chatterbox S3Gen
speech-to-speech (`voice/clone/convert.py`, MIT, local) puts the reference voice on them. Changes:
- the conversion reference is only the five clean speech stretches of the user's recording (`voice/clone/make_ref.py`),
  chosen with `segsim.py` - no laughter, no yell, no music;
- no effect on any character (both are the same man; the reference uses one voice);
- four lines moved toward the reference's register with Praat PSOLA (`voice/post.py`), only where two pitch trackers agreed.

| | similarity |
|---|---|
| stock takes before conversion | 0.42 |
| alien sketch, final lines | 0.77 |
| this sketch v1, converted lines | 0.79 |
| this sketch v1, final lines | 0.81 |
| the reference against itself (two halves, earlier test) | 0.76 |

## Sound

No music. `audio/mix_e.py`: brushing, dripping tap, room tone, glass shimmer, waves and gulls while the beach shows, the
swap swirl, dawn birds, vibrating phone and alarm beeps, sip, blind. `audio/loud.py`: -14.0 LUFS.

## Checks

Version 2: 670 frames rendered, 0 drawing errors; every 4th frame viewed on contact sheets with the safe-zone guide;
9 frames taken from the final mp4 viewed; mp4: h264 1080x1920, 30 fps, BT.709, 22.33 s, 28,856,806 bytes (video at
10.1 Mbit/s to stay under 30 MB), -14.0 LUFS, true peak -1.5 dBFS.
Version 1: 584 frames, 19.47 s, 28,648,107 bytes, -14.1 LUFS.
Not done: listening (voice likeness, lip-sync against sound, effect balance).
