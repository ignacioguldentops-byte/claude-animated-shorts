# La regata (an invented match race; the rules are real)

`regata_reel_es.mp4`: 32.2 s, 1080x1920, 30 fps, 966 frames in one continuous camera move with no cuts, 28.51 MB
(2-pass x264 at 6900 kb/s, BT.709, light unsharp mask, +6 % saturation), -14.0 LUFS, peak -1.5 dBFS. Cycles 6 spp + OIDN,
about 23 s per frame. `preview.jpg` is a frame of the hook taken from the encode. Checked on contact sheets of the
rendered frames; not watched in motion and not listened to.

User's order (2026-12-05, dictated): "uno que sea de deporte, de barcos, que casi no haya espacio, tiene que ser mucho más
rápido. Si pasa esto, hacen esto, si pasa esto, hacen esto. Y la cámara tiene que estar constantemente ... dentro casi de
la misma escena todo el rato ... de una pelea que hay entre dos barcos ... van para un lado, va para otro ... que la cámara
se vaya moviendo constantemente, manteniendo el nivel de detalle."

My reading, not the user's words:
- One continuous scene. A single set (a bay) and one camera that never cuts. It flies between the boats, the umpires' RIB
  and the committee boat, with whip pans only where race time jumps (hook to race, into and out of the replay).
- No gaps in the narration. The voice stays at +12 % and the pauses are 0.14 s (0.3 s before "Espera...").
- The narration is a chain of "si pasa esto, hacen esto" lines.
- 32.2 s, 966 frames.

## Narration (es-ES-AlvaroNeural, +12 %)

1. Si el viento te da por la izquierda, puedes perder una regata que vas ganando.
2. Regata a dos. Bruno, barco amarillo. Lola, barco azul.
3. Antes de salir, se persiguen en círculos.
4. Si suena la bocina, salen.
5. Si Bruno va delante, le tapa el viento a Lola.
6. Si le tapan el viento, ella vira.
7. Si ella vira, él vira.
8. Si ella vuelve, él vuelve.
9. Y en un cruce... ¡casi chocan!
10. Bandera amarilla: Bruno, una vuelta entera.
11. Espera... ¿por qué él, si iba ganando?
12. Verás: si el viento te da por la derecha, tienes preferencia. Y Lola lo tenía por la derecha.
13. Bruno da la vuelta... y Lola gana. Por el lado del viento.

The hook is a flash-forward: Bruno winning, the wind on his left. "Verás:" rewinds to the crossing and replays it slowly
with signs: Lola's priority diamond, Bruno's yield triangle, and a tick.

## The facts

- **Match racing** is two boats racing each other, with umpires on the water in RIBs who penalize at once
  (World Sailing Racing Rules of Sailing, Appendix C).
  - The pre-start circling ("dial-up") is real.
  - So is covering: the leader tacks whenever the trailing boat tacks.
- **Rule 10:** when boats are on opposite tacks, a port-tack boat (wind over her left side) keeps clear of a
  starboard-tack boat (wind over her right side). This is the "preferencia" of the reel.
- **Penalty flags:** the umpires signal a penalty with a flag in the colour of the penalized boat. In the reel Bruno's boat
  is yellow, so the flag is yellow.
- **Simplification:** a real match-racing penalty is a turn that includes a tack and a gybe; the narration says
  "una vuelta entera".
- **Invented:** the crews, the names, the bay and the race.

Sources: racingrulesofsailing.org (RRS 2025-2028, rule 10 and Appendix C); the World Sailing match-racing umpire manual
and call book.

## Pipeline

- `src/r`, TypeScript:
  - `race.ts`: the two tracks, integrated from turns and speeds, plus the rig (boom, jib, heel) from the angle to the wind.
  - `story.ts`: the timeline and race time (the flash-forward, rewind, slow replay and fast-forward).
    - The camera keys, plus a framing guard (`frameFix`) that pans the camera or pulls it back so the beat's subjects stay
      in the safe zone.
    - Lola's separation offset (`boff.ts`, from `tools/sep.py`), which keeps the hulls at least 0.2 m apart.
  - `stage.ts`: the crews, umpires, officer and gag cards.
  - `cast.ts`, `fxr.ts`.
- `blender/bahia*.py`: the Cycles set. It has:
  - a bay with a colourful town, lighthouse headland and harbour;
  - two rigged 8 m keelboats ("7" yellow, "3" blue);
  - the umpires' RIB, the committee yacht, the marks and the finish boat.
- `render.py` poses the boats per frame (location, heel, yaw, boom, jib, sail variant, wake).
- Checks:
  - `safe.py`: the safe zone.
  - `tools/camclear.py`: the camera never inside a hull.
  - `tools/overlap.py`: hull clearance.
- `audio/mix_t.py`: the tarantella theme. Under it: sea, gulls, wind gusts, sails flapping at the tacks, the start horn,
  the near-crash, the whistle, the rewind and fast-forward sweeps, and the finish horn.
