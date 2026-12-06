# "La recta" v2 (user 2026-12-06: start with "¿Por qué pasa esto?", no wing talk, a story that is easy to follow).
# One clip per line, Alvaro at a flat +12 %. PAUSE = silence after each clip (s): almost none.
R = "+12%"
T = [
 "¿Por qué pasa esto? Los dos frenan en plena recta... y gana el que más frena.",     # 0 hook
 "Última vuelta. Leo, coche amarillo. Dani, coche morado.",                           # 1
 "Regla: si vas a menos de un segundo del de delante, te dejan usar un botón de velocidad extra.",  # 2
 "Leo lo aprieta, acelera...",                                                        # 3
 "...y adelanta.",                                                                    # 4
 "Ahora es Dani el que va detrás, a menos de un segundo...",                          # 5
 "...aprieta el botón, y adelanta otra vez.",                                         # 6
 "Y en la última recta... ¡los dos frenan!",                                          # 7
 "Espera... ¿frenar, en una carrera?",                                                # 8
 "Verás: el botón se reparte en esta raya. Si la pasas segundo, es tuyo hasta la meta. Por eso nadie quiere pasarla primero.",  # 9
 "Leo frena más. Dani pasa la raya primero...",                                       # 10
 "Leo pasa segundo, aprieta el botón... y gana. Frenando.",                           # 11
]
LINES = [(t, R) for t in T]
PAUSE = [0.12, 0.08, 0.06, 0.05, 0.05, 0.06, 0.06, 0.1, 0.12, 0.1, 0.06, 0.0]
assert len(PAUSE) == len(T)
