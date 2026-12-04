# Dos oros (Tokyo 2020 high jump, 2021 + Budapest 2023 pole vault)

`dos_oros_reel_es.mp4`: 48.3 s, 1080x1920, 30 fps, 25 shots, 1450 frames, 29.05 MB (video 4610 kb/s, 2-pass x264, BT.709),
-14.0 LUFS, peak -1.3 dBFS. `preview.jpg` is a frame of the hook taken from the encode. Checked on frames extracted from the
encode; not watched in motion and not listened to.

User's order (2026-12-04, dictated, words garbled by the dictation): "Hazme uno de las o mimadas de vuando dos trapecistas
ganaron el oro los q saltan con un apertura O sea, junta. Lo importante, las historias tienen que ser de verdad, pero lo
importante, te puedes inventar una cosilla para qué tal. Junta la historia de los que saltan como dados la vuelta, que los
dos ganan el oro, con los que saltan con una pértiga, que me parece más visual."
My reading, not the user's words: a reel about the Olympics that joins two true stories of a shared gold - the two high
jumpers of Tokyo ("los que saltan como dados la vuelta": the Fosbury flop) and the two pole vaulters who did the same two
years later - with the pole vault shown in full because the user finds it "más visual". The stories must be true; small
invented gags are allowed ("te puedes inventar una cosilla").

Hook (conditional form of the order of 2026-12-02): "Si le haces una pregunta al juez, puedes ganar un oro olímpico."
An everyday action and a serious consequence; the why (the rule: if both decline the jump-off, both win) is told at
"Verás:".

Story type: the cochinillo model as far as it fits a sports story: a famous sports name (the Olympic high jump final), an
everyday humble thing (a question to the official), a named everyman is replaced by the two named athletes. Narration
uses the athletes' real names; their drawings are our own doodles (no likeness).

Look: one Blender (`bpy`) Cycles set (`blender/pista.py`): an athletics stadium in golden evening light, in three zones
far apart: the high jump (red tartan apron, yellow standards, blue mat), the pole vault (runway, box, tall standards, big
mat with wings, a pole rack) and the victory podium (a backdrop of rainbow waves, flowers); behind every zone a stand with
a mosaic of bright seats, about 1450 fans, bunting, flags and a roof with floodlights. Doodle cards on top: the crossbars
are cards between the standards (so they can fall); each pole vault is one card in the runway plane that holds the bent pole and an
articulated vaulter (`fxVaultScene` in `src/t/fx8.ts`).

Narration: `voice/lines.py` (12 lines, Alvaro +12 %, 48.3 s); `voice/words.py` gives the frame of every word (the beats
`W` of `src/t/story.ts`). Staging: `src/t/story.ts` (25 shots, cameras, the vault kinematics) and `src/t/stage.ts` (the
flop and the vault helpers, the bar, medals, all gags); cast in `src/t/cast.ts`; new cards in `src/t/fx7.ts`.

## Shots

| frames | zone | what happens |
| --- | --- | --- |
| 0-49 | altura | hook: the maroon jumper raises a finger, "?"; crash zoom on the official |
| 50-99 | altura | a gold medal pops over the jumper, who cheers |
| 100-179 | altura | "2021"; another jumper does a flop over the bar, the crowd cheers |
| 180-225 | altura | Barshim (maroon) waves |
| 226-271 | altura | Tamberi (azure) cheers |
| 272-319 | altura | rivals (a lightning bolt between them)... and friends (a heart) |
| 320-371 | altura | both clear the bar with a flop; "2,37" |
| 372-419 | altura | Barshim knocks the bar off; two red crosses |
| 420-457 | altura | both sweating; "=" |
| 458-508 | altura | the official proposes a jump-off (bubble: a jump and "?") |
| 509-585 | altura | Barshim asks: bubble with two gold medals and "?" |
| 586-637 | altura | "Espera...": the official frozen, question marks, no music |
| 638-768 | altura | "Verás:" the rulebook opens: the jump-off crossed out, then two golds; both cheer |
| 769-854 | altura | "2016" crossed out: Tamberi with a cast and a crutch, tears |
| 855-884 | altura | he holds up the cast, decorated with doodles |
| 885-961 | altura | he runs and leaps into Barshim's arms; confetti; two gold medals |
| 962-1018 | pertiga | "2023"; Katie (navy) and Nina (green) with their poles, an official |
| 1019-1073 | pertiga | Katie's vault, from the side: run with the pole, plant, the pole bends, she rocks back with her knees tucked, extends upside down, turns, clears the bar hips first and falls on her back on the mat, legs up; the pole falls back |
| 1074-1091 | pertiga | Katie and Nina wave |
| 1092-1133 | pertiga | Nina's vault; "4,90" |
| 1134-1163 | pertiga | both sitting on the mat, astonished; "=" |
| 1164-1240 | pertiga | a shared thought: the two high jumpers hugging, two golds; a thumbs up |
| 1241-1293 | podio | both on the top step, two gold medals, confetti |
| 1294-1364 | podio | a golden "?" on the top step; it shrinks at "corta" |
| 1365-1449 | podio | the four athletes on the top step, four medals, "x4" |

## Colour, sharpness and safe zone (user's order 2026-12-02)

- Colour: red-orange tartan, a blue mat with red and yellow bands, yellow standards, a stand of rainbow seats, bunting,
  flags in six colours, a golden-hour sky with pink clouds, a rainbow backdrop at the podium; kits in maroon, azure,
  navy/red and green/gold.
- Sharpness: f/9, 6 spp + denoise, no grain; light unsharp mask, +6 % saturation and BT.709 tags in the encode.
- Safe zone: `blender/safe.py`; what it still reports is on purpose: runners entering from off screen at the start of
  the flops (shots 3, 7, 8), Tamberi running in (shot 16), the poles (long props that leave the frame), a crash zoom
  past Barshim (shot 1), short impact flashes, and a few figures 1-3 % inside the 8 % margin.

## Pipeline

`src/t` -> esbuild -> `blender/export.cjs` (per-frame JSON + card PNGs via Playwright; `rebuild.sh` = type check, bundle,
whole export) -> `blender/pista.py` builds the set (`pista_looks.sh` for look tests) -> `safe.py`, `lay.py` ->
`render.py pista <out> <frames> <pct> <spp>` -> `runq.py <minutes>` -> `assemble_y.py <mix.wav> <out.mp4> <bitrate>`.
Audio: `audio/mix_t.py` (the tarantella loop + SFX: run steps, springy take-offs, thuds on the mats, the bar's clatter,
crowd, coins for the medals; then two-pass `loudnorm` to -14 LUFS). Voice: `voice/` (Alvaro +12 %).

The pole vault (user's feedback 2026-12-04, on frames of the first render: "la calidad de la pértiga, del movimiento de la
pértiga se ve pésimo"): the first version moved a stiff standing figure as a billboard (only rotated) beside a thin pole
card that hardly bent; it read as a doll stuck on a stick. Redone: `figure()` in `toon.ts` takes free legs (`legA`: thigh and
knee angles) and hands at given points (`handL`/`handR`); `figPts()` gives its joints. `fxVaultScene` draws the pole as a
curve whose bulge keeps its length (parabola arc) and maps the figure onto the runway plane by its hip and body angle.
`vault()` in `story.ts` is keyframed (Catmull-Rom) on the real phases: run carrying the pole, plant, take-off, rock back with
the knees tucked as the pole bends most, extension upside down as the pole straightens, the turn (the face changes side),
clearance hips first with the legs folding down the far side, release (the pole falls back), fall onto the back. The camera
sees it from the side and a little ahead (about 50 degrees off the runway), follows the smoothed vaulter and stops before
the near upright. `blender/vaultpeek.cjs` draws the vault cards of some frames on one sheet without Blender. The doodle's
reach (big head, short arms and legs) puts the hands about 1.6 m high at take-off, so the pole is planted at about 22 degrees
instead of the real 30.

Lessons:
- `lay.py` pasted rolled figures about their centre and turned them the wrong way; `render.py` pivots a figure about its
  sole and turns it counter-clockwise for a positive roll. Fixed: the preview now matches the render.
- A figure placed by its hands: sole = hands - (height of the hands on the card) x (the card's rolled "up" vector, which
  depends on the billboard's yaw towards the camera). The vaulter hangs from the pole that way.
- Doodle figures over a crowd of doodles get lost in wide shots: the flops are framed close to the bar, looking up.
- Bare-armed athletes need skin-coloured arms (`c.bare` now draws arms like the bare legs, in `toon.ts`).

## Facts and caveats

- Tokyo Olympics (held in 2021), men's high jump final, 1 August 2021: Mutaz Essa Barshim (Qatar) and Gianmarco Tamberi
  (Italy) both cleared 2.37 m and both failed three times at 2.39 m. Offered a jump-off, Barshim asked the official
  whether they could have two golds ("Can we have two golds?"; the exact wording varies by outlet); the official said it
  was possible if both agreed; they shook hands, Tamberi jumped into Barshim's arms. They are long-time friends.
- The rule: a tie for first place is decided by a jump-off unless the athletes concerned decide not to continue; then
  they share the place.
- Tamberi injured his ankle weeks before Rio 2016 and missed those Games; he kept the cast, wrote "Road to Tokyo 2020" on
  it and brought it to the Tokyo final. (Our cast has doodles, no writing.)
- Budapest, 23 August 2023, World Athletics Championships, women's pole vault: Katie Moon (USA) and Nina Kennedy
  (Australia) both cleared 4.90 m and failed at 4.95 m; they agreed to share the gold instead of a jump-off. Reports say
  they had the Tokyo high jump in mind; who proposed it first is not established (the narration says "piden lo mismo").
  It was the first shared gold in the history of the World Championships.
- "Keiti" in `voice/lines.py` is the phonetic spelling of Katie for the Spanish voice.
- "Cuatro medallas de oro": two in Tokyo, two in Budapest. "La pregunta más corta del deporte" is a figure of speech.
- Dramatization: every gag (lightning, heart, rulebook pages, bubbles, thumbs up, golden "?", "x4"), the green jumper of
  shot 3, the officials, the doodles on the cast and the order of the jumps are ours. The failed jump of shot 8 shows one
  attempt for six. The podium is generic (the high jumpers shared the top step in Tokyo; the vaulters in Budapest). No
  real likeness, flag, crest, logo or kit design is drawn.

Sources:
- https://www.cbc.ca/1.6126182
- https://www.skysports.com/olympics/news/15234/12370191/tokyo-2020-olympic-gold-shared-by-high-jumpers-mutaz-essa-barshim-and-gianmarco-tamberi
- https://www.aljazeera.com/news/2021/8/1/qatars-barshim-italys-tamberi-share-olympic-high-jump-gold
- https://worldathletics.org/news/report/tokyo-olympic-games-men-high-jump-report
- https://opb.org/article/2021/08/01/settled-high-jump-friends-elect-double-gold-over-jump-off
- https://www.nbcsports.com/olympics/news/katie-moon-pole-vault-track-and-field-world-championships
- https://olympics.com/en/news/world-athletics-championships-2023-katie-moon-nina-kennedy-share-pole-vault-gold
- https://worldathletics.org/competitions/world-athletics-championships/budapest23/news/report/wch-budapest-23-report-women-pole-vault
- https://en.wikipedia.org/wiki/2023_World_Athletics_Championships_%E2%80%93_Women%27s_pole_vault
- https://www.cbsnews.com/amp/news/katie-moon-nina-kennedy-share-gold-medal-pole-vault-usa-australia-world-championship

## Delivery

Render: 1450 frames at 1080x1920, 6 spp, CPU, about 22 s a frame; six tracked batches of about 97 minutes. The two pole
vaults (frames 1019-1073 and 1092-1133) were rendered again after the user's feedback on the first version.
