# La empanada (Sutton United - Arsenal, February 2017)

`empanada_reel_es.mp4`: 48.6 s, 1080x1920, 30 fps, 21 shots, 1459 frames, 29.6 MB (video 4660 kb/s, 2-pass x264, BT.709),
-14.0 LUFS, true peak -1.0 dBFS. `preview.jpg` is a frame of the hook taken from the encode.

Hook (user's order 2026-12-02: "que empiece con algo tipo: si haces esto, te pasa esto"): "Si te comes una empanada en
el banquillo, te quedas sin trabajo." A conditional, an everyday action and a serious consequence; the why (a bet) stays
hidden until "Verás:".

Story type: the cochinillo model: an everyday place (a non-league dugout and the clubhouse bar), a named everyman
(Wayne, the reserve goalkeeper who hoovers the dugouts), a famous football name (Arsenal), a humble object (a pie).

Look: Blender (`bpy`) Cycles sets (`blender/campo.py` the ground at night with the dugout, `bar.py` the clubhouse bar,
`despacho.py` the hearing room) with the doodle cards on top. The half-eaten pie of shot 12 is a real 3D prop (`pie()`
in `campo.py`, moved through `props`: `pshow, px, py, pz, pyaw, ps`).

Narration: `voice/lines.py` (13 lines). Staging: `src/e/story.ts` (21 shots, cameras) and `src/e/stage.ts`; new gag
cards in `src/e/fx5.ts`.

## Colour, sharpness and safe zone (user's order 2026-12-02)

- Colour: amber and chocolate club (seats, dugout frame, terrace wall, fans), red track, blue fascia and boards, a
  dusk sky that goes from navy to magenta; green keeper top, red visitors. Bar: teal walls, amber panels, red and gold
  carpet, bunting. Hearing room: emerald wallpaper, magenta carpet, red table cloth, royal blue chairs.
- Sharpness: f/9, no grain, light unsharp mask and BT.709 tags in `assemble_y.py` (grade: saturation 1.06, contrast
  1.02; more clips the colours).
- Safe zone: 8 % from each side, 7 % from the top, 12 % from the bottom, checked on every third frame with `safe.py`
  and previewed with `lay.py`. Still flagged and accepted: impact stars that last one to four frames and five figures
  with 4-8 % of side margin; nothing leaves the frame.

## Shots

| frames | set | what happens |
| --- | --- | --- |
| 0-97 | campo | hook: Wayne on the bench bites the pie; a box with his things drops ("sin trabajo") |
| 98-195 | campo | Wayne: glove, amber shirt, "5ª" rosette |
| 196-227 | campo | the scale: "+100 kg" |
| 228-285 | campo | he hoovers in front of the dugout |
| 286-321 | campo | he never plays: cobweb and "zzz" |
| 322-391 | bar | the clubhouse bar, "2017" |
| 392-453 | campo | the visitors walk out in front of the far stand; a cup |
| 454-503 | bar | half the world watches: the bar's TV, a globe |
| 504-571 | campo | "82'", the three substitutions crossed out |
| 572-679 | campo | the pie comes out; he eats it; a camera viewfinder ("en directo") |
| 680-751 | bar | the next day he leaves in tears |
| 752-805 | campo | "Espera...": the half-eaten pie on the seat, "?" |
| 806-855 | bar | "Verás:" the bookmaker, coins |
| 856-943 | bar | the "8-1" slip: pie + TV |
| 944-981 | bar | "Y Wayne lo sabía": phone in hand |
| 982-1049 | despacho | the panel of three; the slip crossed out |
| 1050-1117 | despacho | gavel: "375 £", two months crossed out, no football |
| 1118-1165 | campo | 0-2: the visitors celebrate |
| 1166-1227 | bar | the bookmaker with a halo |
| 1228-1311 | campo | his chip on the three home shirts |
| 1312-1458 | campo | Wayne walks away along the touchline, munching |

## Pipeline

`src/e` -> esbuild -> `blender/export.cjs [first last]` (per-frame JSON + card PNGs via Playwright;
`NODE_PATH=/opt/node22/lib/node_modules`; `rebuild.sh` = type check, bundle and whole export) ->
`blender/{campo,bar,despacho}.py` build the sets -> `safe.py`, `lay.py` -> `stills.sh <dir> <pct> <frames>` ->
`render.py <set> <out> <frames> <pct> <spp>` (`queue1.sh` = whole reel, `queue2.sh` = finish an interrupted one) ->
`assemble_y.py <mix.wav> <out.mp4> <bitrate>`. Audio: `audio/mix_e.py` (the tarantella loop + SFX, then two-pass
`loudnorm` to -14 LUFS). Voice: `voice/` (Alvaro +12 %).

`campo.py` imports `stadium.py` of `examples/cochinillo-figo/blender` (grass, nets, lights) and recolours that reel's
crowd cards.

Lessons:
- A set builder must only touch its own textures. `bar.py` first deleted every `emp_*.png` in the shared texture folder
  to refresh its own, which turned the other two sets magenta in the next render. Each set now has its own folder
  (`tex/campo`, `tex/bar`, `tex/desp`).
- The card PNGs are cached by key: after changing how a card is drawn, delete `cards/k/*.png` before exporting, or the
  old drawing stays (the vacuum cleaner stayed red for two exports).
- A "hud" card in front of the camera must be nearer than the scenery: at 3.2 m the box of the hook was behind the
  dugout roof.
- An object held "at the mouth" is drawn behind the head: use an arm that ends beside the cheek (`EAT` in `stage.ts`).
- A boolean cut on a joined mesh (pie + rim + slits) deleted the pie; cut the closed body alone, then join.
- Portrait framing fits three seated people only if they are 0.74 m apart (`CHAIRS` in `despacho.py`).
- The container is reclaimed a few minutes after a turn ends with nothing tracked running: a detached (`setsid nohup`)
  render died twice (at 246 and at 802 frames). Run `render.py` as the tracked background command itself, in chunks that
  finish within the two-hour limit (about 200 frames); `render.py` skips the frames that exist, so nothing is lost.
- Check that a work folder name is free before copying into it: the first copy of this reel's sources went into `src/w`
  and `voice_w`, which belonged to the Pickles reel (restored from `examples/pickles-1966`; its intermediate
  `voice.wav` was lost, the final mix and video were not touched).

## Facts and caveats

- FA Cup fifth round, Gander Green Lane, 20 February 2017: Sutton United (National League, the fifth tier) 0-2 Arsenal.
- Wayne Shaw, 45, Sutton's reserve goalkeeper (and goalkeeping coach), reported at around 20 stone or more (over
  100 kg), was photographed hoovering the dugouts before the game. Around minute 82-83, with Sutton's three
  substitutions made, he ate a pie on the bench in front of the TV cameras (he called it a pasty).
- Sun Bets, the bookmaker that sponsored Sutton's shirt for that game, had offered 8/1 on him eating a pie on camera.
  Shaw said afterwards that he knew about the bet ("a bit of banter") and that he had not bet himself.
- He resigned the next day; the club's manager said he was in tears.
- In September 2017 the FA fined him £375 and banned him for two months (plus £500 of costs) for intentionally
  influencing a betting market; he had denied the charge.
- In April 2018 the Gambling Commission fined the operator behind Sun Bets £84,000, partly for offering that market.
- Dramatization: the scale, the cobweb, the box, the bookmaker character (purple cap, halo) and every gag are ours. The
  narration says "empanada" for the pie and "al día siguiente, deja el club llorando" (he resigned; "te quedas sin
  trabajo" in the hook is that resignation, not a dismissal). "Medio mundo" is a figure of speech. No real likeness,
  crest, sponsor logo or kit design is drawn; the sponsor is a plain betting chip.

Sources:
- https://skysports.com/football/news/11095/11022972/wayne-shaw-banned-from-football-over-pie-gate-incident-in-fa-cup-clash-against-arsenal
- https://www.the42.ie/article.php?id=3585469
- https://global.espn.com/football/story/_/id/37532163/pie-eating-ex-sutton-goalkeeper-wayne-shaw-banned-betting-offences
- https://www.irishtimes.com/sport/soccer/english-soccer/wayne-shaw-resigns-from-sutton-united-following-pie-incident-1.2983419
- https://www.si.com/soccer/2018/04/13/betting-company-fined-ps84000-over-infamous-wayne-shaw-piegate-incident
- https://www.racingpost.com/news/firm-behind-piegate-stunt-are-punished-by-gambling-commission-aDhqy8D3xXxD/
- https://en.wikipedia.org/wiki/Wayne_Shaw_(footballer)
- https://espndeportes.espn.com/futbol/inglaterra/nota/_/id/3520974/portero-que-comio-un-pastel-en-inglaterra-suspendido-dos-meses
