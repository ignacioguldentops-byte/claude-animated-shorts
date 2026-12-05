# La escoba (an invented pole vault story; the rule is real)

`escoba_reel_es.mp4`: 33.5 s, 1080x1920, 30 fps, 31 shots, 1005 frames, 28.20 MB (2-pass x264 at 6600 kb/s, BT.709, light
unsharp mask, +6 % saturation), -14.0 LUFS, peak -1.3 dBFS. `preview.jpg` is a frame of the hook taken from the encode.
Checked on frames extracted from the encode; not watched in motion and not listened to.

User's order (2026-12-05, dictated; "pérdida" = "pértiga"): the reels are too slow ("muy lentos, macho ... pesado de seguir");
the hook must come at once and be about the gold ("si gano el oro, no sé qué pasa ... cómo podría mejorar el oro si tal");
only the pole vault, two men, an invented story is fine ("te inventas la historia, da igual que sea inventada en este caso");
much more detail in characters, expressions and backgrounds, like the bar of the cochinillo reel.

My reading, not the user's words: 31 shots of about one second (1005 frames, 33.5 s), lines with no gaps (the voice stays
at +12 %; only the pauses inside the lines were shortened, `voice/tighten.py`), the hook is the gold itself (first version: "¿Hay algo mejor que
ganar un oro olímpico? Sí: ganarlo con tu mejor amigo."), characters framed closer, two dense sets.

Story (invented): Paco and Toni grew up in a village of three streets; as boys they vaulted the orchard wall with the
grandmother's broom. Twenty years later they tie in an Olympic pole vault final (both clear 6,00, both fail 6,10); the judge
proposes a jump-off; Toni asks "¿y si nos lo quedamos los dos?"; "Espera..."; "Verás:" if both decline the jump-off, the
gold is for both. They shake hands: two golds. Back in the village, the grandmother asks who gives her broom back; they
hand it back bent like a vaulting pole.

The rule is real (World Athletics competition rules on ties for first place in the vertical jumps: a jump-off unless the
athletes concerned decide not to jump further, then they share the place; it happened in Tokyo 2021, high jump, and in
Budapest 2023, women's pole vault). The athletes, their village, the heights and the grandmother are invented; 6,00 / 6,10
are round numbers for the doodle bar (drawn at 4,90 m in the set).

## The hook (user's feedback 2026-12-05 on the first encode)

"Está perfecto, salvo ... ¿Hay algo mejor que ganar un olímpico? No. El gancho tiene que ser aún mayor, en plan, que incite
muchísimo a ver el vídeo." New first line, in the conditional form of the order of 2026-12-02 ("si haces esto, te pasa
esto"), about the gold, an absurd everyday action, the why hidden until "Verás:" and a twist at the end:
"Si le robas la escoba a tu abuela, puedes ganar un oro olímpico... o dos." It takes the old line's time (the pause after
it is 0.04 s shorter), so every later frame and sound stays where it was. The four hook shots were staged again: Paco
alone on the top step, the broom pops into his hand ("escoba"); close, he looks over his shoulder, sweating ("abuela");
the gold pops ("oro"); Toni leaps in beside him with a second gold ("o dos"). Frames 0-120 rendered again; the hook's
sound effects moved onto the new words.

## Pipeline

`src/e` (TypeScript: `story.ts` timeline, cameras, the vault and the boy's broom vault; `stage.ts` the 31 shots; `cast.ts`;
`fx9.ts` new gag cards) -> esbuild -> `blender/export.cjs` -> `blender/noche.py` (night stadium) and `blender/pueblo.py`
(village) -> `render.py <set> <out> <frames> <pct> <spp>` -> `runq.py` -> `assemble_y.py`.
Audio: `audio/mix_t.py` (the tarantella loop + SFX), two-pass `loudnorm` to -14 LUFS. Voice: `voice/` (Alvaro +12 %).

## Shots (frames)

| frames | set | what happens |
| --- | --- | --- |
| 0-120 | noche | hook: Paco alone on the top step with a gold medal; then Toni lands beside him, two golds, confetti |
| 121-279 | pueblo | the village of three streets ("3" sign), the boys run to the orchard wall, the boy vaults it with the broom and his head pops up laughing; the broom hangs on its hook |
| 280-394 | noche | "+20" over the empty pole vault pit; Paco and Toni close up; "6,00": both clear it |
| 395-489 | noche | "6,10": both fail (the bar falls, red crosses), "=" between them, dizzy |
| 490-654 | noche | the judge proposes a jump-off (a bubble: vaults to "∞"); Toni raises a hand: two golds and "?" |
| 655-697 | noche | "Espera...": the judge frozen, sweating, question marks, no music |
| 698-770 | noche | "Verás:" the rulebook opens: the jump-off crossed out, two golds |
| 771-854 | noche | two medals pop over them; handshake; rainbow podium with both medals |
| 855-944 | pueblo | the neighbours cheer in the patio; the grandmother, stern, steam, "?" |
| 945-1004 | pueblo | Toni hands back the broom, bent like a pole; the grandmother takes it and smiles |

## Delivery

Render: 1005 frames at 1080x1920, 6 spp + denoise, CPU, about 25 s (stadium) to 33 s (village) a frame, four tracked
batches of about 95 minutes. Fixed after the first render: the boy hidden behind the wall on landing (frames 225-244,
re-rendered with his head over the coping) and the returned broom covering Paco's face (frames 955-1004, now held at
chest height).
