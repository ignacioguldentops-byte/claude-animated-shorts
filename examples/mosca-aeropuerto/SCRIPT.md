# La mosca del aeropuerto (2D dialogue sketch, the "new style" test)

`mosca_reel_es.mp4`: 30.2 s, 1080x1920, 30 fps, 907 frames, 29.17 MB (7600k video), -14.1 LUFS, true peak -1.5 dBFS, BT.709.
`preview.jpg`: eight frames taken from the mp4.

## The request (user, 2026-12-11)

"Estamos probando una cosa nueva. Entonces quiero que me hagas un vídeo acerca de una temática que analices, es decir, que
no te metas en YouTube y que veas una temática que está triunfando en canales pequeños que acaban de subir vídeos, pero que
tengan muchos vídeos, o sea, que tengan muchas visitas, pero que tengan pocos vídeos, y que la hagas con este nuevo estilo,
y este nuevo estilo de voz, y este nuevo todo".

While it was being made, on test stills: "no se parece mucho a lo que te pasé ... necesito que analices dos frames concretos
y repliques exactamente el estilo de animación. O sea, no que se parezca al personaje porque tenga barba, es decir, sino que
se parezca en el sentido de mismo grosor de la cabeza, mismo grosor de los brazos, mismo estilo de los brazos, todo igual."

My reading (mine, not the user's words): "que no te metas" is a dictation slip for "que te metas en YouTube"; the topic must
be one that works on small channels with few videos and many views; "nuevo estilo" is the flat 2D cartoon of the bottom
half of the reference short (https://youtube.com/shorts/kSFkuaSSfc0, seen through the user's screen recording); "nuevo
estilo de voz" is acted character dialogue instead of a narrator. I kept: no captions, no real likenesses, a lot of colour,
the safe zone, -14 LUFS, under 30 MB, and the hook -> "Espera..." -> "Verás:" -> payoff order.

## What was measured

**The theme** (public YouTube search and channel Shorts pages, 2026-12-11; 30 Spanish queries, filters "this month" and
"this month, by views"; 484 hits, 73 channels looked up; view counts are rounded as YouTube shows them; channel creation
dates were not visible; the user's own figures were not seen):

- "Weird Little Facts": 60.1 K subscribers, 55 videos; of 47 listed Shorts, 36 had 100 K or more and 19 had a million or
  more (13 M "Hizo 82 AGUJEROS en una tabla… y ganó la batalla", 12 M "Soldó PAREDES dentro de su cisterna… y se rieron de
  él", 8.7 M "Hizo su puente 15 CM más CORTO… a propósito"); a one-day-old short had 467 K. The family: somebody does
  something absurd to his own work on purpose, is laughed at, and was right.
- Two tiny channels whose best short is of the same family: "Qué Curioso" (440 subscribers, 23 videos, best 230 K, median
  6.5 K) and "Mind_Motion" (505 subscribers, 29 videos, best 136 K, median 3 K).
- Animated dialogue jokes also work on a small channel: "Nobel el Admin" (5.9 K subscribers, 15 videos, four over 500 K).

**The drawing style** (two frames of the user's recording, a medium shot and a full shot): the black line is 4.5-5 % of the
head width on the head, the body and the limbs alike (my first version had 2.7 %); arms and legs are plain black lines
with no sleeve and no drawn hand; the body is about 75 % as wide as the head; no ears, no nose; eyes are solid black ovals,
the mouth a flat black shape, brows thin; a darker tone on the lower face; the background has thin, softer lines.
`src/char.js` and `src/bg.js` follow these numbers. The characters themselves are my own designs.

## The script (voices: Microsoft neural voices through edge-tts; see `voice/lines.py`)

| | who | line |
|---|---|---|
| L1 | Directora | ¿¡Has dibujado una mosca en todos mis urinarios!? |
| L2 | Jos | En todos, jefa. Uno por uno. |
| L3 | Directora | ¡Te pedí baños limpios! ¡Mira este suelo! |
| L4 | Jos | Espera... y mira. |
| L5 | Viajero | Te tengo... |
| L6 | Directora (whisper) | ¿Qué... qué hace? |
| L7 | Jos | Verás: ningún hombre ve una mosca ahí... y no le apunta. |
| L8 | Directora | ¡Un ochenta por ciento menos de salpicaduras! ¡Quiero moscas en todo el aeropuerto! |
| L9 | Piloto | Te tengo... |
| L10 | Jos | Lo de los baños pasó de verdad: Ámsterdam, años noventa. Lo del avión... todavía no. |

Suggested upload title: "Dibujó una MOSCA en todos los urinarios del aeropuerto… y se rieron de él".

## Real, simplified, invented

- Real (read in two web-search summaries, not on the pages themselves): in the early 1990s Amsterdam's Schiphol airport
  put the image of a fly near the drain of its urinals; Aad Kieboom, who managed the terminal works, credits the idea to
  Jos van Bedaf, head of the cleaning department; Kieboom reported up to 80 % less spillage and about 8 % lower
  toilet-cleaning cost; the story became famous with the book "Nudge" (2008).
- Not checked: the 80 % comes from the airport's own people; I found no independent measurement. One source credits the
  sanitary-ware maker with the design in 1992.
- Simplified: "dibujado" (the fly is etched in the porcelain).
- Invented: the dialogue, the angry woman director, the traveller, the order "moscas en todo el aeropuerto" and the plane
  landing on a giant fly (the last line says the plane part did not happen).
- Sources the searches returned: https://www.npr.org/2009/12/19/121310977/theres-a-fly-in-my-urinal ,
  https://thedecisionlab.com/es/intervention/how-a-picture-of-a-fly-reduced-washroom-cleaning-costs-by-8 ,
  https://www.wikipedia.org/wiki/Nudge_theory , https://nowiknow.com/?p=602 ,
  https://gipe.ac.in/the-housefly-etched-in-the-urinals-of-amsterdam/

## How it is made (no Blender: a 2D canvas drawn frame by frame)

- `src/eng.js` drawing helpers, camera and pose keys; `src/char.js` characters; `src/bg.js` the men's room (two walls),
  the runway and the cockpit; `src/cast.js` the cast; `src/show.js` the 19 shots on the 907-frame timeline, with the mouth
  shapes taken from the word times (held on twos) and blinks; `src/timeline.json` comes from `voice/timeline.py`.
- Build and render (esbuild and Playwright's Chromium are needed):
  `esbuild src/main.js --bundle --format=iife --outfile=out/main.js` then `node render.cjs out/main.js out/full`
  (one PNG per frame; 907 frames took 42 s). `sheet.py` makes contact sheets with the safe-zone guide.
- Voices: `voice/gen.py` (one mp3 and its word times per line), `voice/timeline.py` (gaps over 0.42 s cut to 0.32 s,
  the dialogue track and the timeline). Sound: `audio/mix_f.py` (a light pizzicato bed written for this sketch, effects,
  music ducked under the voices), then `loudnorm` to -14 LUFS. Video: `assemble_f.py` (x264 two-pass, BT.709).

## Checks done and not done

- All 907 frames were rendered and are 1080x1920; the whole reel was reviewed on contact sheets (one frame in eight) with
  the safe-zone guide, and sixteen frames taken from the mp4 were looked at.
- The mouth marks were compared with the sound energy of each line: the best offset varied from -0.07 s to +0.15 s between
  lines; a single shift of 0.06 s is applied, so the lip sync is approximate.
- Not done: I cannot listen. The voices, the music and the effects were only measured (levels, timings), not heard.
- No automatic safe-zone check exists for this engine yet; it was done by eye on the sheets. In the pan over the row of men
  and in the traveller's close-up the hair or a face at the side of the row leaves the zone.
