# "Panenka": one clip per clause, Alvaro at a flat +12 % (the Maradona-hair voice). PAUSE = silence after each clip (s).
R = "+12%"
T = [
 "El penalti más famoso de la historia nació por culpa de una chocolatina.",              # 0 hook
 "Antonín juega en un equipo modesto de Praga,",                                           # 1
 "y cada día, después de entrenar, tira penaltis contra su portero.",                      # 2
 "Por cada uno se apuestan una cerveza o una chocolatina.",                                # 3
 "Pero el portero los para casi todos.",                                                   # 4
 "Y Antonín paga.",                                                                        # 5
 "Y paga.",                                                                                # 6
 "Y paga.",                                                                                # 7
 "Por las noches solo piensa en cómo ganarle.",                               # 8
 "Hasta que se da cuenta: el portero siempre se tira antes de tiempo.",                    # 9
 "Así que un día, en vez de chutar fuerte, la pica suave por el centro.",                  # 10
 "Y las chocolatinas cambian de bando.",                                                   # 11
 "En mil novecientos setenta y seis, su país juega la final de la Eurocopa contra Alemania.",  # 12
 "Se decide a penaltis, y el último lo tira él.",                                          # 13
 "Si falla, en su país comunista podrían mandarle a una mina.",       # 14
 "Espera. ¿El penalti de las chocolatinas?",                                        # 15
 "Verás: el portero alemán se lanza a un lado,",                                           # 16
 "y la pelota entra flotando por el centro.",                                              # 17
 "¡Campeones de Europa!",                                                                  # 18
 "Hoy ese penalti lleva su nombre: Panenka.",                                              # 19
 "¿Y el portero alemán? Dicen que puso su foto en una diana.",                   # 20
]
LINES = [(t, R) for t in T]
PAUSE = [0.5, 0.12, 0.35, 0.35, 0.3, 0.18, 0.18, 0.4, 0.3, 0.3, 0.35, 0.45, 0.3, 0.35, 0.45, 0.45, 0.12, 0.3, 0.45, 0.45, 0.0]
assert len(PAUSE) == len(T)
