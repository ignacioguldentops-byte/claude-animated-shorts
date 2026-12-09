# "La guerra de los emús" (Australia, 1932; real story, invented gags): one clip per line, Alvaro at a flat +12 %.
# PAUSE = silence after each clip (s): almost none.
R = "+12%"
T = [
 "En 1932, Australia le declaró la guerra a unos pájaros... y perdió.",                              # 0 hook
 "Bill, granjero, planta su trigo. Y llegan veinte mil emús... a comérselo.",                         # 1
 "Así que Bill llama al ejército. Y llega el mayor Meredith... con dos ametralladoras.",              # 2
 "Dispara... y los emús se separan en mil grupitos.",                                                # 3
 "Pone la ametralladora en un camión... pero los emús corren más.",                                  # 4
 "Les espera en la charca, mil emús a tiro... y la ametralladora se atasca.",                        # 5
 "Espera... ¿cómo pierde un ejército contra unos pájaros?",                                          # 6
 "Verás: cada grupo tenía un emú vigía. Veía un soldado... y avisaba a todos.",                      # 7
 "Al final, el ejército se retira. Y el mayor dice: con un ejército de emús, ganaría cualquier guerra.",  # 8
 "Y hoy... el emú sigue en el escudo de Australia.",                                                 # 9
]
LINES = [(t, R) for t in T]
PAUSE = [0.1, 0.06, 0.04, 0.04, 0.04, 0.06, 0.08, 0.06, 0.08, 0.0]
ESPERA = 6
assert len(PAUSE) == len(T)
