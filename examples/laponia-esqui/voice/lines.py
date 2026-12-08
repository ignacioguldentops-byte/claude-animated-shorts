# "Laponia" (Finnish ski guerrillas vs a grey army that can't ski; invented, cartoon): one clip per line, Alvaro at a flat +12 %.
# PAUSE = silence after each clip (s): almost none.
R = "+12%"
T = [
 "¿Qué pasaría si un ejército entero no sabe esquiar... y le toca pelear en Laponia?",          # 0 hook
 "Laponia, 1944. Abajo, los nazis con sus camiones. Arriba, Aki y los guerrilleros finlandeses.",  # 1
 "Si vas a pie por la nieve, te hundes hasta las rodillas...",                                  # 2
 "...pero si vas en esquís, bajas la montaña volando.",                                          # 3
 "Así que Aki baja, les roba las salchichas... y desaparece en el bosque.",                     # 4
 "Los nazis ponen guardias... y los finlandeses bajan de noche, vestidos de blanco.",           # 5
 "Ponen focos... y bajan tan rápido que ni los ven.",                                            # 6
 "Espera... ¿y por qué los nazis no se ponen esquís?",                                           # 7
 "Verás: bajar es fácil. Lo difícil es frenar.",                                                 # 8
 "Y al final, los nazis se van de Laponia... andando. Y los finlandeses detrás... cuesta abajo.", # 9
]
LINES = [(t, R) for t in T]
PAUSE = [0.1, 0.06, 0.02, 0.06, 0.06, 0.04, 0.08, 0.08, 0.1, 0.0]
ESPERA = 7
assert len(PAUSE) == len(T)
