# "Dos oros": one clip per clause, Alvaro at a flat +12 %. PAUSE = silence after each clip (s).
# "Keiti" is how the Spanish voice gets closest to the English "Katie".
R = "+12%"
T = [
 "Si le haces una pregunta al juez, puedes ganar un oro olímpico.",                                   # 0 hook
 "Tokio, final de salto de altura. Barshim, catarí, y Tamberi, italiano: rivales... y amigos.",       # 1
 "Los dos saltan dos treinta y siete... y los dos fallan la siguiente.",                              # 2
 "Empate. El juez propone un desempate.",                                                             # 3
 "Pero Barshim pregunta: ¿puede haber dos oros?",                                                     # 4
 "Espera... ¿y eso se puede?",                                                                        # 5
 "Verás: la norma dice que, si los dos renuncian al desempate, los dos ganan.",                       # 6
 "Y Tamberi, que se perdió los Juegos anteriores por una lesión y guardó la escayola, salta otra vez... a los brazos de su amigo.",  # 7
 "Dos años después, en un Mundial: salto con pértiga. Keiti y Nina vuelan a casi cinco metros... y empatan.",  # 8
 "Las dos se acuerdan de Tokio... y piden lo mismo.",                                                 # 9
 "Otra vez, dos oros.",                                                                               # 10
 "Y así, la pregunta más corta del deporte... ya vale cuatro medallas de oro.",                       # 11
]
LINES = [(t, R) for t in T]
PAUSE = [0.45, 0.3, 0.4, 0.3, 0.5, 0.4, 0.4, 0.45, 0.4, 0.35, 0.45, 0.0]
assert len(PAUSE) == len(T)
