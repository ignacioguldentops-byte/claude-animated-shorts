# "La empanada": one clip per clause, Alvaro at a flat +12 %. PAUSE = silence after each clip (s).
R = "+12%"
T = [
 "Si te comes una empanada en el banquillo, te quedas sin trabajo.",                                                              # 0 hook
 "Wayne es el portero suplente del Sutton, un equipo de quinta: pesa más de cien kilos, pasa la aspiradora por los banquillos, y nunca juega.",  # 1
 "Hasta febrero de dos mil diecisiete. La Copa inglesa les trae al Arsenal,",                                                     # 2
 "y medio mundo lo ve por la tele.",                                                                                              # 3
 "Minuto ochenta y dos. Ya no quedan cambios, Wayne saca una empanada... y se la come en directo.",                               # 4
 "Al día siguiente, deja el club llorando.",                                                                                      # 5
 "Espera... ¿por una empanada?",                                                                                                  # 6
 "Verás: una casa de apuestas pagaba ocho a uno a que Wayne se comía una empanada por la tele.",                                  # 7
 "Y Wayne lo sabía.",                                                                                                             # 8
 "La federación dijo que había manipulado una apuesta: multa, y dos meses sin fútbol.",                                           # 9
 "El Arsenal ganó dos a cero.",                                                                                                   # 10
 "¿Y la casa de apuestas? Era la que patrocinaba la camiseta del Sutton esa noche.",                                              # 11
 "Y así, el portero que nunca jugaba... perdió el puesto por merendar.",                                                          # 12
]
LINES = [(t, R) for t in T]
PAUSE = [0.45, 0.3, 0.1, 0.35, 0.4, 0.45, 0.4, 0.3, 0.45, 0.4, 0.35, 0.4, 0.0]
assert len(PAUSE) == len(T)
