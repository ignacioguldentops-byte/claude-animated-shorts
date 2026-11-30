# "El colchón": one clip per clause, Alvaro at a flat +12 %. PAUSE = silence after each clip (s).
R = "+12%"
T = [
 "¿Por qué el Atlético de Madrid viste como un colchón?",                                   # 0 hook
 "Al principio, el Atlético jugaba de azul y blanco, igual que su hermano mayor, el Athletic de Bilbao.",  # 1
 "Hasta que en mil novecientos nueve, el Athletic manda a Inglaterra a Juan Elorduy a comprar camisetas nuevas.",  # 2
 "Tiene que traer las del Blackburn: azules y blancas.",                                     # 3
 "Entra en una tienda. No hay.",                                                             # 4
 "En otra. Tampoco.",                                                                        # 5
 "Espera. ¿Vuelve sin camisetas?",                                                           # 6
 "Verás: en Southampton solo encuentra las del Southampton. Rojas y blancas.",               # 7
 "Y compra cincuenta.",                                                                      # 8
 "Así que el Athletic se pasa al rojiblanco,",                                               # 9
 "y le manda unas cuantas a su hermano de Madrid.",                                          # 10
 "Pero en Madrid, esas rayas eran clavaditas a la tela de los colchones.",                   # 11
 "Y la gente empezó a llamarles colchoneros.",                                               # 12
 "¿Y el Athletic? Viste exactamente igual.",                                                 # 13
 "Pero a ellos nadie les llama colchoneros.",                                                # 14
]
LINES = [(t, R) for t in T]
PAUSE = [0.5, 0.35, 0.35, 0.4, 0.25, 0.45, 0.45, 0.25, 0.45, 0.12, 0.45, 0.3, 0.5, 0.3, 0.0]
assert len(PAUSE) == len(T)
