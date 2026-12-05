# "La escoba" (invented story): one clip per clause, Alvaro at a flat +12 %. PAUSE = silence after each clip (s): short, the reel must be fast.
R = "+12%"
T = [
 "Si le robas la escoba a tu abuela, puedes ganar un oro olímpico... o dos.",         # 0 hook
 "Paco y Toni crecieron en un pueblo de tres calles.",                                # 1
 "De niños saltaban la tapia del huerto... con la escoba de la abuela.",              # 2
 "Veinte años después: final olímpica de salto con pértiga.",                         # 3
 "Seis metros. Los dos pasan.",                                                       # 4
 "Seis diez. Los dos fallan. Empate.",                                                # 5
 "El juez propone un desempate: saltar hasta que uno falle.",                         # 6
 "Pero Toni le pregunta: ¿y si nos lo quedamos los dos?",                             # 7
 "Espera... ¿eso se puede?",                                                          # 8
 "Verás: si los dos renuncian al desempate, el oro es para los dos.",                 # 9
 "Se dan la mano... y dos oros.",                                                     # 10
 "Y en el pueblo, la abuela solo preguntó una cosa: ¿quién me devuelve la escoba?",   # 11
]
LINES = [(t, R) for t in T]
PAUSE = [0.163, 0.12, 0.15, 0.12, 0.1, 0.15, 0.12, 0.25, 0.2, 0.15, 0.2, 0.0]
assert len(PAUSE) == len(T)
