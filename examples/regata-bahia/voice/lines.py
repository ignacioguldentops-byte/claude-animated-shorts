# "La regata" (match race; invented crews, real rules): one clip per line, Alvaro at a flat +12 %. PAUSE = silence after each clip (s): almost none.
R = "+12%"
T = [
 "Si el viento te da por la izquierda, puedes perder una regata que vas ganando.",   # 0 hook
 "Regata a dos. Bruno, barco amarillo. Lola, barco azul.",                           # 1
 "Antes de salir, se persiguen en círculos.",                                         # 2
 "Si suena la bocina, salen.",                                                        # 3
 "Si Bruno va delante, le tapa el viento a Lola.",                                    # 4
 "Si le tapan el viento, ella vira.",                                                 # 5
 "Si ella vira, él vira.",                                                            # 6
 "Si ella vuelve, él vuelve.",                                                        # 7
 "Y en un cruce... ¡casi chocan!",                                                    # 8
 "Bandera amarilla: Bruno, una vuelta entera.",                                       # 9
 "Espera... ¿por qué él, si iba ganando?",                                            # 10
 "Verás: si el viento te da por la derecha, tienes preferencia. Y Lola lo tenía por la derecha.",  # 11
 "Bruno da la vuelta... y Lola gana. Por el lado del viento.",                        # 12
]
LINES = [(t, R) for t in T]
PAUSE = [0.12, 0.08, 0.06, 0.05, 0.06, 0.05, 0.05, 0.08, 0.08, 0.1, 0.12, 0.1, 0.0]
assert len(PAUSE) == len(T)
