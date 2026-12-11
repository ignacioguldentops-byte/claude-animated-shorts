# The dialogue: Paco and the visitor. These stock voices are only the acted takes (words, timing, intonation); the voice
# heard in the reel is the reference voice, put on each take by voice conversion (clone/convert.py, then post.py).
# id, who, (voice, rate, pitch, volume), text.
V = "es-ES-AlvaroNeural"; A = "es-MX-JorgeNeural"
PF = {}   # no pitch shift: the voice conversion sets the voice; the takes only give words, timing and acting
LINES = [
    ("P1", "PACO", (V, "-4%", "+50Hz", "-5%"), "¿Habrá alguien ahí arriba?"),
    ("A1", "ALIEN", (A, "+0%", "-6Hz", "+0%"), "Sí."),
    ("P2", "PACO", (V, "+10%", "+90Hz", "+10%"), "¡Aaaaaah!"),
    ("A2", "ALIEN", (A, "+6%", "-6Hz", "+0%"), "Tranquilo, humano. Vengo en paz."),
    ("A3", "ALIEN", (A, "+6%", "-4Hz", "+0%"), "Te traigo un regalo."),
    ("A3b", "ALIEN", (A, "+4%", "-6Hz", "+0%"), "Cura todas las enfermedades."),
    ("P3", "PACO", (V, "+10%", "+70Hz", "+5%"), "¿¡Todas!? ¿Y cómo funciona?"),
    ("A4", "ALIEN", (A, "+6%", "-6Hz", "+0%"), "Muy fácil. Pero no toques el botón rojo."),
    ("P4", "PACO", (V, "+6%", "+66Hz", "+0%"), "¿Este?"),
    ("P5", "PACO", (V, "-6%", "+48Hz", "-8%"), "Uy."),
    ("P6", "PACO", (V, "-2%", "+50Hz", "-4%"), "Pues me lo quedo."),
    ("P7", "PACO", (V, "+10%", "+80Hz", "+10%"), "¡A Benidorm!"),
]
