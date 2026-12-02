# "El cochinillo": one clip per clause, Alvaro at a flat +12 %. PAUSE = silence after each clip (s).
R = "+12%"
T = [
 "Al Barça casi le cierran el Camp Nou por una cabeza de cochinillo.",                          # 0 hook
 "Manolo tiene un bar junto al estadio. Y esta noche de noviembre de dos mil dos no cabe un alfiler: hay Clásico.",         # 1
 "Vuelve Luis Figo, el ídolo que se fue al Real Madrid por el fichaje más caro del mundo.",     # 2
 "En el bar le llaman de todo. Y en el campo, cada vez que va a sacar un córner, le llueve de todo:",                                     # 3
 "mecheros, móviles, bolas de billar... y una botella de whisky.",                              # 4
 "El árbitro para el partido un cuarto de hora, y manda a todos al vestuario.",                                               # 5
 "Y sobre el césped aparece... una cabeza de cochinillo.",                                         # 6
 "Espera... ¿y el castigo?",                                                                    # 7
 "Verás: la Federación ordena cerrar el Camp Nou dos partidos.",                                # 8
 "Pero el club recurre, recurre, y vuelve a recurrir,",                                         # 9
 "y todo se queda en una multa de cuatro mil euros. El estadio no cerró ni un solo día.",                                           # 10
 "¿Y quién llevó un cochinillo a un partido de fútbol?",                                        # 11
 "Manolo dice que él no sabe nada.",                                                            # 12
]
LINES = [(t, R) for t in T]
PAUSE = [0.5, 0.3, 0.35, 0.2, 0.55, 0.35, 0.7, 0.45, 0.4, 0.15, 0.6, 0.6, 0.0]
assert len(PAUSE) == len(T)
