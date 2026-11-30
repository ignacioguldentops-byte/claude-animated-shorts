# "La jaula": one clip per clause, Alvaro at a flat +12 %. PAUSE = silence after each clip (s).
R = "+12%"
T = [
 "¿Por qué la jaula de la UFC no tiene cocodrilos?",                                                   # 0 hook
 "En mil novecientos noventa y tres, Art Davie, un publicista, quiere montar el torneo de lucha más bestia del mundo.",  # 1
 "Con Rorion Gracie, maestro de jiu-jitsu, se sienta a decidir dónde van a pelear.",                   # 2
 "¿Un ring de boxeo? No: un luchador podría salir volando entre las cuerdas y caer encima del público.", # 3
 "Primera idea: un foso alrededor. Con cocodrilos.",                                                   # 4
 "¿Demasiado? Vale: una valla electrificada, con alambre de espino.",                                  # 5
 "O una jaula de la muerte, bajando desde el techo.",                                                  # 6
 "Espera... ¿y qué hicieron?",                                                                        # 7
 "Verás: el director de arte, Jason Cusson, se inspira en una peli de Chuck Norris,",                  # 8
 "y construye en un almacén una jaula de ocho lados, con tela metálica.",                              # 9
 "El doce de noviembre se estrena en Denver.",                                                         # 10
 "Y la jaula de la UFC, que parece lo más salvaje del deporte,",                                       # 11
 "era, en realidad, la idea más tranquila de la reunión.",                                             # 12
]
LINES = [(t, R) for t in T]
PAUSE = [0.5, 0.3, 0.35, 0.4, 0.4, 0.35, 0.5, 0.45, 0.12, 0.4, 0.5, 0.15, 0.0]
assert len(PAUSE) == len(T)
