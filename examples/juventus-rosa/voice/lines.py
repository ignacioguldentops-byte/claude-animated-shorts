# "La camiseta rosa": one clip per clause, Alvaro at a flat +12 %. PAUSE = silence after each clip (s).
R = "+12%"
T = [
 "La Juventus viste de blanco y negro porque su camiseta rosa destiñó.",                     # 0 hook
 "Turín, mil novecientos tres. La Juventus es un equipo de estudiantes que juega de rosa.",  # 1
 "Pero cada vez que lavan las camisetas, pierden color.",                                    # 2
 "Y las lavan.",                                                                             # 3
 "Y las lavan.",                                                                             # 4
 "Hasta que el rosa ya casi no se ve.",                                                      # 5
 "Así que le piden ayuda a Savage, un jugador inglés del equipo,",                           # 6
 "que escribe a un amigo de Nottingham: mándanos camisetas nuevas.",                         # 7
 "Semanas después, llega la caja.",                                                          # 8
 "Espera. ¿No eran rosas?",                                                                  # 9
 "Verás: el amigo era hincha del Notts County,",                                             # 10
 "y les mandó las de su equipo: rayas blancas y negras.",                                    # 11
 "A los italianos les gustaron tanto, que nunca las devolvieron.",                           # 12
 "Y con ellas, la Juventus ganó más ligas que nadie en Italia.",                             # 13
 "Por eso, cuando estrenó su estadio en dos mil once, invitó al Notts County a jugar el primer partido.",  # 14
 "¿Y la camiseta rosa? La Juventus la sigue sacando de vez en cuando.",                      # 15
 "Pero ahora no destiñe.",                                                                   # 16
]
LINES = [(t, R) for t in T]
PAUSE = [0.5, 0.35, 0.3, 0.2, 0.3, 0.45, 0.12, 0.45, 0.45, 0.45, 0.12, 0.45, 0.35, 0.4, 0.5, 0.3, 0.0]
assert len(PAUSE) == len(T)
