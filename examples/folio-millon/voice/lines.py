# "El folio" (an invented deal: a million for folding a sheet of paper ten times; the doubling maths and the 2002
# record of twelve folds are real): one clip per line, Alvaro at a flat +12 %. PAUSE = silence after each clip (s).
R = "+12%"
T = [
 "Si doblas este folio diez veces, te doy un millón.",                                                                  # 0 hook (the deal)
 "Toni, el camarero, se ríe: una, dos, tres... y a la séptima, no puede.",                                              # 1
 "Espera... ¿por qué no puede?",                                                                                        # 2
 "Verás: cada doblez duplica el grosor. Siete dobleces: ciento veintiocho capas.",                                      # 3
 "¿Y si pudiera seguir? Con veintitrés, casi un kilómetro. Con treinta, llega al espacio. Y con cuarenta y dos... a la Luna.",  # 4
 "¿El récord? Doce. Lo logró una estudiante... con un kilómetro de papel higiénico.",                                   # 5
 "Toni volvió con el rollo. Pero el trato decía: este folio.",                                                          # 6
 "¿Y tú... a cuántas llegas?",                                                                                          # 7
]
LINES = [(t, R) for t in T]
PAUSE = [0.06, 0.04, 0.06, 0.04, 0.05, 0.05, 0.08, 0.0]
ESPERA = 2
assert len(PAUSE) == len(T)
