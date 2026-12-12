# El mando (2D sketch, 25 s)

## What the user asked (2026-12-11, after the mirror sketch v2 `examples/espejo-lunes/`)

> "Programa este oara Malana Programar este que acabas de hacer para mañana en los 3 canales y haz otro nuevo. Dale,
> adelante."

My reading (not the user's words): schedule the mirror reel for tomorrow on the user's three channels, and make a new
sketch of the same kind. I cannot schedule it: the session has no connector for YouTube, TikTok or Instagram (only Gmail,
Calendar and Drive). I suggested the Buffer and Metricool connectors and wrote the texts for the three platforms in
`PUBLICAR.md`. This reel is the "otro nuevo".

## Story

Paco, on the sofa at night, digs a golden remote out of the cushions: "¿Y este mando? Este no es mío." He presses pause and
the room stops: the cat hangs frozen in mid-leap. "¿Pero qué...? ¡El gato!" He spills his coffee, presses rewind, and the
coffee flies back into the mug. "¡Hala! ¡Qué pasada!" The phone buzzes: the boss, "7:00". "¿Mañana a las siete? Ni de
broma." "Avance rápido... ¡hasta el viernes!" Time races: day and night through the window, the plant grows, cobwebs, his
hair goes white and a long beard grows. "Uy... creo que me he pasado." "¡Atrás! ¡Atrás! ¡Atrás!" - the battery light blinks
red and the remote dies. "No, no, no, no, no." Unpaused, the cat finishes its leap, onto his head. "¿Alguien tiene pilas?"
Meow.

| shot | line / beat | framing and light |
|---|---|---|
| A | the remote in the cushions | insert, hand digging, the remote glows gold |
| B | "¿Y este mando? Este no es mío." | medium close-up, lamp on his face |
| C | the pause | insert of the thumb on pause, rings |
| D | the cat frozen | wide, the room stopped, cold light |
| E | "¿Pero qué...? ¡El gato!" + the spill | medium shot, the coffee arcs onto his lap |
| F | the rewind | wide, VHS lines, the coffee flies back up |
| G | "¡Hala! ¡Qué pasada!" | close-up, stars in his eyes |
| H | the phone buzz | insert of the phone, the boss, "7:00" |
| I | "¿Mañana a las siete? Ni de broma." | close-up lit by the phone |
| J | "Avance rápido... ¡hasta el viernes!" | starts on his face, ends on face, raised hand and remote |
| K | fast forward | wide time-lapse: window day/night, plant, cobweb, ageing, beard |
| L | "Uy... creo que me he pasado." | old Paco, medium close-up |
| M0 | "¡Atrás! ¡Atrás!" | old Paco hammering the button, red battery light on his face |
| M | "...¡Atrás!" + the remote dies | insert of the remote, LED blinks, power-down |
| N | "No, no, no, no, no." | close-up, sweat |
| O | the cat drops | medium shot, the cat lands on his head |
| P | "¿Alguien tiene pilas?" | medium shot, cat on his head, final meow |

## Picture

Same engine and rig as the mirror sketch (`man.js`, liked by the user), with two additions in `man.js`: `old` (forehead
lines and crow's feet) and `beard` (a pointed beard that starts under the cheekbones and leaves the mouth free, with
strands and a moustache). `salon.js`: a living room packed with colour (teal patterned wall, raspberry panels, window that
goes from day to night, frames, clock, shelf, plant that grows, floor lamp, rug, pink sofa with striped cushion, coffee
table with popcorn), the golden remote with pause/rewind/fast-forward and a battery LED, the mug and the coffee ribbon, the
orange doodle cat, the phone. `light.js` as in the mirror sketch: one light map per shot.

## Voice

As in mirror sketch v2: the lines are spoken in the reference voice by Chatterbox Multilingual zero-shot text-to-speech
(`voice/clone/tts_clone.py`), several takes per line, Whisper small checks that each take says the script
(`voice/clone/select_takes.py`, logs `takes.log`, `takes2.log`). P3 and P7 were made again (`tts_lines2.json`) because
the first picks said "¿Qué es pasada?" and "¡Hola atrás!". The model's junk tails are cut (`END` in `post_tts.py`). Old
Paco's lines (P6-P9) are aged with `old.py` (pitch x0.88, 5.5 Hz vibrato and tremolo). `timeline.py` places lines and
beats; `env.py` writes the mouth envelope. Speaker similarity with the reference: see the end of this file. I cannot
hear the result.

## Sound

No music (2D-sketch rule). `audio/mix_e.py`: the TV murmuring and the clock ticking, both silent while the room is paused;
click and down-sweep on pause, a small meow; whoosh and splash on the spill, tape chirp and the splash reversed on rewind;
phone buzz; rising squeal and fast ticks on fast forward; clicks, low-battery beeps and a power-down; meow, thud and boing
when the cat lands; a last meow. `audio/loud.py` sets -14 LUFS.

## Checks

- 1080x1920, 24.97 s, H.264 9000k + AAC 192k, 28.4 MB, -14.0 LUFS integrated, true peak -1.4 dBFS.
- Contact sheets of the whole render and of the encoded mp4 looked at; the safe zone (8 % sides, 7 % top, 12 % bottom)
  drawn on test frames; shot J was widened so face and hand stay inside it.
- Not checked: how it sounds (I cannot hear), and the cat's ear at the right edge in shots B/E, which peeks out of the safe
  zone (background gag, not cut by the frame).

## Build

```bash
export NODE_PATH=/opt/node22/lib/node_modules && ./node_modules/.bin/esbuild src/main.js --bundle --format=iife --outfile=out/main.js
node render_pipe.cjs out/main.js /dev/shm/inter.mkv
(cd audio && python3 mix_e.py && python3 loud.py mix_raw.wav mix_final.wav)
python3 assemble_v.py /dev/shm/inter.mkv audio/mix_final.wav mando_reel_es.mp4 9000k
```

The voice weights (Chatterbox Multilingual, Whisper small) and the reference clip are not in the repository.

## Voice similarity

Measured with `measure2.py` (the conversion model's own speaker encoder), all nine lines joined, against the reference:
0.76 with the raw clip and 0.71 with its clean speech; pitch 10th/50th/90th percentile 210/280/352 Hz. Lower than the
mirror lines, probably because four lines are aged on purpose and several are shouted. A number, not a listening test.

## Version 2 (2026-12-12): more colour, nothing cut by the frame, more polish

The user, on version 1: "Esta bien Oero no esta muy pulido las cosas se cortan me falta mas color" (it's fine, but not very
polished, things get cut, I need more colour).

My reading (not the user's words) and what changed:
- **Colour.** The light pass no longer lets the dark go muddy: the ambient is lifted 42 % towards white (`light.js`,
  `LIFT`), and every finished frame gets a grade (saturation x1.3, contrast x1.05, brightness x1.03, `grade()`).
- **Nothing cut.** Every shot of the man is framed from the top of his head to his feet, head in the upper third
  (before, the frame cut him at the shins and sliced props). Small things are whole or absent: before each shot is drawn,
  its first and last camera are probed, and a wall frame, the clock, the shelf, the popcorn bowl, the magazines or the cat
  that one of them would cut in part is left out of that shot (`DECOR` in `salon.js`, `whole()` in `show.js`). The wall
  was re-hung so two frames sit whole above the sofa; the window moved left with narrower curtains so the medium shots
  never show a sliver of it. `qa.cjs` draws all 749 frames and lists any held prop or cat cut by the frame and any head
  outside the safe zone: none in this version.
- **Polish.** The frozen cat now hangs right above his head in every shot of the pause (before it was off-screen or cut
  in half), so the landing on his head is set up; the beard was redrawn (it narrows in tufts to a curled tip, strands in
  S-curves of different lengths, soft shading; before it read as a striped bib); mint slippers with pom-poms on his feet;
  the mug hand closer to the body.
- Unchanged: story, voice, sound, timing.

Checks: 1080x1920, 24.97 s, 28.3 MB, -14.0 LUFS; `qa.cjs` 0 issues; contact sheets of the render and of the encoded mp4
looked at. Not checked: the sound (I cannot hear it).
