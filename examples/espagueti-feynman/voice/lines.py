# "El espagueti" (why dry spaghetti almost never breaks in two: Feynman's kitchen puzzle, Audoly & Neukirch 2005, MIT 2018;
# Nico and his Italian grandmother are invented): one clip per line, Alvaro at a flat +12 %.
# PAUSE = silence after each clip (s): almost none. "Fáinman" is the spelling the voice needs to say "Feynman".
R = "+12%"
T = [
 "Si doblas un espagueti, casi nunca se parte en dos. Y eso desesperó a un premio Nobel.",       # 0 hook
 "Nico solo quiere que quepan en la olla: los dobla... ¡y tres trozos! Siempre.",                # 1
 "Espera... ¿y el Nobel?",                                                                       # 2
 "Verás: Fáinman pasó horas rompiendo espaguetis en una cocina... y se rindió.",                 # 3
 "La respuesta tardó años: al partirse, el espagueti da un latigazo... y se vuelve a romper.",   # 4
 "¿El truco? Retuércelo casi una vuelta y dóblalo despacio: se parte en dos.",                   # 5
 "Aunque la abuela de Nico, italiana, opina otra cosa.",                                         # 6
 "¿Y tú... los partes?",                                                                         # 7
]
LINES = [(t, R) for t in T]
PAUSE = [0.06, 0.04, 0.06, 0.04, 0.05, 0.05, 0.08, 0.0]
ESPERA = 2
assert len(PAUSE) == len(T)
