# "La cabra": one clip per clause, Alvaro at a flat +12 %. PAUSE = silence after each clip (s).
# "Cabs" is how the Spanish voice gets closest to the English "Cubs".
R = "+12%"
T = [
 "Si echas a una cabra de tu estadio, te caen setenta y un años de mala suerte.",                    # 0 hook
 "Chicago, año cuarenta y cinco. Billy tiene una taberna, y una cabra: Murphy.", # 1
 "Los Cabs juegan la gran final del béisbol... y van ganando.",                                      # 2
 "Billy compra dos entradas: una para él, y otra para la cabra.",                                    # 3
 "Pero los echan del estadio. ¿El motivo? La cabra apesta.",                                         # 4
 "Espera... ¿y por eso tanta mala suerte?",                                                          # 5
 "Verás: dicen que Billy, furioso, soltó una maldición: los Cabs no volverán a ganar.",              # 6
 "Y pierden la final. Billy le manda un telegrama al dueño: ¿quién apesta ahora?",                   # 7
 "El club lo prueba todo: hasta pasea cabras por el césped. Nada.", # 8
 "Hasta dos mil dieciséis: setenta y un años después, campeones.",                                   # 9
 "¿Y la taberna de Billy? Sigue abierta... con una cabra en el cartel.",                             # 10
 "Y así, la cabra que no vio el partido... acabó más famosa que los jugadores.", # 11
]
LINES = [(t, R) for t in T]
PAUSE = [0.45, 0.3, 0.35, 0.35, 0.45, 0.4, 0.35, 0.4, 0.35, 0.4, 0.35, 0.0]
assert len(PAUSE) == len(T)
