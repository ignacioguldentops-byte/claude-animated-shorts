# The dialogue. who, voice, rate, pitch, volume, text. Voices are Microsoft neural voices (edge-tts).
DIRA = ("es-ES-ElviraNeural", "+12%", "+14Hz", "+0%")
JOS = ("es-ES-AlvaroNeural", "-2%", "-14Hz", "+0%")
VIA = ("es-MX-JorgeNeural", "-12%", "-6Hz", "-10%")
PIL = ("es-AR-TomasNeural", "-12%", "-2Hz", "-10%")
LINES = [
    ("L1", "DIRA", DIRA, "¿¡Has dibujado una mosca en todos mis urinarios!?"),
    ("L2", "JOS", JOS, "En todos, jefa. Uno por uno."),
    ("L3", "DIRA", DIRA, "¡Te pedí baños limpios! ¡Mira este suelo!"),
    ("L4", "JOS", JOS, "Espera... y mira."),
    ("L5", "VIA", VIA, "Te tengo..."),
    ("L6", "DIRA", ("es-ES-ElviraNeural", "-4%", "+4Hz", "-25%"), "¿Qué... qué hace?"),
    ("L7", "JOS", JOS, "Verás: ningún hombre ve una mosca ahí... y no le apunta."),
    ("L8", "DIRA", DIRA, "¡Un ochenta por ciento menos de salpicaduras! ¡Quiero moscas en todo el aeropuerto!"),
    ("L9", "PIL", PIL, "Te tengo..."),
    ("L10", "JOS", JOS, "Lo de los baños pasó de verdad: Ámsterdam, años noventa. Lo del avión... todavía no."),
]
