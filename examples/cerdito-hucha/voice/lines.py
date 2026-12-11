# The monologue. One voice: es-ES-AlvaroNeural raised to the register measured on the user's reference (median about
# 222 Hz, 10-90 % range 157-296 Hz): the service's pitch control tops out near +50 %, the rest (x1.37) is done in gen.py
# with a formant-preserving pitch shift. id, who, (voice, rate, pitch, volume), text.
V = "es-ES-AlvaroNeural"
LINES = [
    ("L1", "PACO", (V, "+2%", "+60Hz", "+0%"), "Cerdito... hoy te rompo."),
    ("L2", "PACO", (V, "+6%", "+58Hz", "+0%"), "Veinte años metiéndote una moneda cada día."),
    ("L3", "PACO", (V, "+4%", "+54Hz", "+0%"), "Sin vacaciones. Sin caprichos. Sin pizza los viernes."),
    ("L4", "PACO", (V, "+12%", "+66Hz", "+0%"), "¡Y hoy, por fin, me voy a dar la vuelta al mundo!"),
    ("L5", "PACO", (V, "-8%", "+50Hz", "-8%"), "Perdóname, amigo."),
    ("L6", "PACO", (V, "+0%", "+66Hz", "+0%"), "¿Una nota?"),
    ("L7", "PACO", (V, "+0%", "+50Hz", "-5%"), "Cariño: cogí lo del cerdito. Ya he dado yo la vuelta al mundo. Te traje un imán."),
    ("L8", "PACO", (V, "-14%", "+44Hz", "-10%"), "Es bonito."),
]
