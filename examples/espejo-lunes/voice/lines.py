# The dialogue: Paco and his reflection (the same man, so the same voice). The stock voice gives words, timing and acting;
# the voice conversion (clone/convert.py) puts the reference voice on every line. id, who, (voice, rate, pitch, volume), text.
V = "es-ES-AlvaroNeural"
PF = {}   # no pitch shift here
LINES = [
    ("P1", "PACO", (V, "+0%", "+40Hz", "-5%"), "Uf. Mañana, lunes."),
    ("R1", "REFL", (V, "+8%", "+60Hz", "+0%"), "¿Te lo cambio?"),
    ("P2", "PACO", (V, "+10%", "+90Hz", "+10%"), "¡Aaaaaah!"),
    ("R2", "REFL", (V, "+12%", "+56Hz", "+0%"), "Tu vida por la mía. Aquí dentro no hay lunes."),
    ("P3", "PACO", (V, "+10%", "+70Hz", "+5%"), "¿¡No hay lunes!?"),
    ("R3", "REFL", (V, "+6%", "+52Hz", "+0%"), "Ni jefe."),
    ("P4", "PACO", (V, "+10%", "+80Hz", "+10%"), "¡Trato!"),
    ("R4", "REFL", (V, "+10%", "+84Hz", "+10%"), "¡Libre! ¡Por fin libre!"),
    ("R5", "REFL", (V, "+8%", "+60Hz", "+0%"), "¿Qué es ese ruido?"),
    ("P5", "PACO", (V, "+2%", "+44Hz", "+0%"), "El lunes."),
    ("R6", "REFL", (V, "+10%", "+66Hz", "+0%"), "Oye... ¿cambiamos otra vez?"),
    ("P6", "PACO", (V, "+0%", "+40Hz", "+0%"), "No."),
]
