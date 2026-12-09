# "El fenómeno Mariko Aoki" (Japan, 1985; real story, invented gags): one clip per line, Alvaro at a flat +12 %.
# PAUSE = silence after each clip (s): almost none.
R = "+12%"
T = [
 "Si entras en una librería... te entran ganas de ir al baño.",                                         # 0 hook
 "Japón, 1985. Mariko, veintinueve años, entra a mirar libros... y tiene que salir corriendo.",         # 1
 "Le pasa siempre. Así que escribe una carta a una revista.",                                          # 2
 "La revista la publica de broma... y le llueven cartas: ¡a mí también!",                              # 3
 "Le dedican catorce páginas. Y al misterio le ponen su nombre: el fenómeno Mariko Aoki.",             # 4
 "Espera... ¿por qué en una librería?",                                                                # 5
 "Verás: unos dicen que es el olor de la tinta. Lo probaron en la tele... y nada.",                    # 6
 "Otros, que es agacharse a mirar los libros de abajo.",                                               # 7
 "Cuarenta años después, nadie sabe por qué.",                                                         # 8
 "Así que, por si acaso... elige una librería con baño. ¿Y a ti... te pasa?",                          # 9
]
LINES = [(t, R) for t in T]
PAUSE = [0.08, 0.06, 0.04, 0.04, 0.06, 0.08, 0.05, 0.05, 0.06, 0.0]
ESPERA = 5
assert len(PAUSE) == len(T)
