# "El traje de su padre" (ski jumping; invented jumpers, the real suit-size rule): one clip per line, Alvaro at a flat +12 %.
# PAUSE = silence after each clip (s): almost none.
R = "+12%"
T = [
 "¿Qué pasaría si un saltador salta con el traje de su padre?",                              # 0 hook
 "Mundial de saltos. Lars, traje rojo. Bruno, traje amarillo.",                              # 1
 "Si el traje te queda grande, hace de ala...",                                              # 2
 "...y con alas, vuelas más.",                                                                # 3
 "Así que Bruno se lo agranda... y vuela más.",                                               # 4
 "Si Bruno vuela más, Lars se pone el traje de su padre...",                                  # 5
 "...y vuela más todavía.",                                                                   # 6
 "Y así, trajes cada vez más grandes.",                                                       # 7
 "Espera... ¿y por qué no lo hace todo el mundo?",                                            # 8
 "Verás: al bajar, te miden el traje. Si te sobra un dedo de tela... descalificado.",         # 9
 "Lars vuela como nunca... y al medirle: ¡fuera!",                                            # 10
 "Y gana Bruno... porque su abuela le lavó el traje con agua caliente. Y encogió.",           # 11
]
LINES = [(t, R) for t in T]
PAUSE = [0.12, 0.08, 0.02, 0.06, 0.05, 0.02, 0.06, 0.08, 0.1, 0.1, 0.08, 0.0]
ESPERA = 8
assert len(PAUSE) == len(T)
