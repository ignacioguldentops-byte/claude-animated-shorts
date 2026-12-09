# "La tostada" (why toast lands butter side down: R. Matthews, 1995; Paco and his 3 m table are invented): one clip per
# line, Alvaro at a flat +12 %. PAUSE = silence after each clip (s): almost none.
R = "+12%"
T = [
 "Si se te cae la tostada... cae por la mantequilla. Y la culpa es de tu mesa.",                        # 0 hook
 "Paco lo sufre cada mañana: codazo... ¡y al suelo!",                                                   # 1
 "Boca abajo. Siempre.",                                                                     # 2
 "Él culpa a la mantequilla. A la mala suerte. Al gato.",                                               # 3
 "Espera... ¿y la mesa qué tiene que ver?",                                                             # 4
 "Verás: un físico inglés lo calculó.",                                                                 # 5
 "Al resbalar del borde, la tostada gira... pero desde tu mesa solo le da tiempo a media vuelta.",  # 6
 "Mil niños la tiraron veintiún mil veces: casi dos de cada tres, boca abajo.",              # 7
 "¿La solución? Una mesa de tres metros: ahí da la vuelta entera.",                                     # 8
 "Paco se la hizo. La tostada cayó perfecta... y Paco, encima.",                                        # 9
 "¿Y la tuya... cómo cae?",                                                                             # 10
]
LINES = [(t, R) for t in T]
PAUSE = [0.06, 0.04, 0.04, 0.04, 0.06, 0.04, 0.05, 0.05, 0.05, 0.08, 0.0]
ESPERA = 4
assert len(PAUSE) == len(T)
