# La escoba (an invented pole vault story; the rule is real)

(Numbers of the final encode are filled in at delivery.)

User's order (2026-12-05, dictated; "pérdida" = "pértiga"): the reels are too slow ("muy lentos, macho ... pesado de seguir");
the hook must come at once and be about the gold ("si gano el oro, no sé qué pasa ... cómo podría mejorar el oro si tal");
only the pole vault, two men, an invented story is fine ("te inventas la historia, da igual que sea inventada en este caso");
much more detail in characters, expressions and backgrounds, like the bar of the cochinillo reel.

My reading, not the user's words: 31 shots of about one second (1005 frames, 33.5 s), lines with no gaps (the voice stays
at +12 %; only the pauses inside the lines were shortened, `voice/tighten.py`), the hook is the gold itself ("¿Hay algo mejor que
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

## Pipeline

`src/e` (TypeScript: `story.ts` timeline, cameras, the vault and the boy's broom vault; `stage.ts` the 31 shots; `cast.ts`;
`fx9.ts` new gag cards) -> esbuild -> `blender/export.cjs` -> `blender/noche.py` (night stadium) and `blender/pueblo.py`
(village) -> `render.py <set> <out> <frames> <pct> <spp>` -> `runq.py` -> `assemble_y.py`.
Audio: `audio/mix_t.py` (the tarantella loop + SFX), two-pass `loudnorm` to -14 LUFS. Voice: `voice/` (Alvaro +12 %).
