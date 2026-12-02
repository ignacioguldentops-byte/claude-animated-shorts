# "El cesto": one clip per clause, Alvaro at a flat +12 %. PAUSE = silence after each clip (s).
R = "+12%"
T = [
 "A Mourinho casi lo mata un cesto de ropa sucia.",                                                        # 0 hook
 "Stuart es el utillero del Chelsea: lava camisetas, dobla calcetines, y nunca le pasa nada.",            # 1
 "Hasta abril de dos mil cinco. Cuartos de la Champions contra el Bayern,",                               # 2
 "y su entrenador, José Mourinho, está sancionado: no puede pisar ni el banquillo ni el vestuario.",      # 3
 "Pero Mourinho se cuela en el vestuario a mediodía, siete horas antes del partido,",                     # 4
 "y se queda escondido hasta que llegan los jugadores.",                                                  # 5
 "Espera... ¿y cómo sale de ahí?",                                                                        # 6
 "Verás: Stuart lo mete en el cesto de la ropa sucia, con la tapa un poco abierta para que respire.",     # 7
 "Pero por el pasillo les siguen los inspectores de la UEFA... y Stuart cierra la tapa.",                 # 8
 "Dentro, entre calcetines sudados, Mourinho se queda sin aire.",                                         # 9
 "Cuando por fin abren el cesto, sale medio muerto.",                                                     # 10
 "El Chelsea ganó cuatro a dos.",                                                                         # 11
 "Mourinho tardó catorce años en confesarlo.",                                                            # 12
 "Y así, el entrenador que se presentó diciendo «soy especial»... salió del vestuario con la colada.",   # 13
]
LINES = [(t, R) for t in T]
PAUSE = [0.45, 0.3, 0.1, 0.3, 0.1, 0.45, 0.4, 0.3, 0.45, 0.4, 0.4, 0.35, 0.4, 0.0]
assert len(PAUSE) == len(T)
