# "La recta" (Formula 1, invented drivers, the real DRS rule): one clip per line, Alvaro at a flat +12 %. PAUSE = silence after each clip (s): almost none.
R = "+12%"
T = [
 "Si frenas en plena recta, puedes ganar una carrera de Fórmula 1.",                 # 0 hook
 "Última vuelta. Leo, coche amarillo. Dani, coche morado.",                           # 1
 "Si vas a menos de un segundo del de delante, abres el alerón.",                    # 2
 "Si abres el alerón, vuelas.",                                                      # 3
 "Si vuelas, adelantas.",                                                            # 4
 "Si te adelantan, el alerón lo abre el otro.",                                      # 5
 "Si lo abre el otro, te vuelve a adelantar.",                                       # 6
 "Y en la última recta... ¡los dos frenan!",                                   # 7
 "Espera... ¿frenar, en una carrera?",                                               # 8
 "Verás: si pasas esa raya justo detrás, abres el alerón hasta la meta. Y ninguno quería pasarla delante.",  # 9
 "Leo frena más. Dani pasa la raya primero...",                                      # 10
 "Leo abre el alerón... y gana. Frenando.",                                          # 11
]
LINES = [(t, R) for t in T]
PAUSE = [0.12, 0.08, 0.06, 0.05, 0.05, 0.06, 0.06, 0.1, 0.12, 0.1, 0.06, 0.0]
assert len(PAUSE) == len(T)
