# "El bocadillo" (ski jumping; invented jumpers, the real ski-length rule): one clip per line, Alvaro at a flat +12 %.
# PAUSE = silence after each clip (s): almost none.
R = "+12%"
T = [
 "¿Por qué pasa esto? Se come un bocadillo justo antes de saltar... y vuela más que nadie.",   # 0 hook
 "Final de saltos de esquí. Erik, traje naranja. Timo, traje verde.",                        # 1
 "Si pesas menos, el aire te lleva más lejos.",                                              # 2
 "Así que Timo deja de comer... y vuela más.",                                                # 3
 "Si Timo vuela más, Erik tampoco come...",                                                   # 4
 "...y vuela más todavía.",                                                                   # 5
 "Y así, cada vez más flacos.",                                                               # 6
 "Espera... ¿y el bocadillo?",                                                                # 7
 "Verás: antes de saltar, te pesan. Si estás demasiado flaco, te cortan los esquís. Y con esquís cortos, no vuelas.",  # 8
 "Timo, en los huesos: ¡tijeretazo!... y aterriza enseguida.",                                # 9
 "Erik se come el bocadillo, pasa el peso con los esquís enteros... y gana. Comiendo.",       # 10
]
LINES = [(t, R) for t in T]
PAUSE = [0.12, 0.08, 0.06, 0.05, 0.05, 0.06, 0.08, 0.12, 0.1, 0.08, 0.0]
ESPERA = 7
assert len(PAUSE) == len(T)
