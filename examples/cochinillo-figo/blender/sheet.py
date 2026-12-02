import sys, glob
from PIL import Image
fs = sys.argv[2:]; out = sys.argv[1]
ims = [Image.open(f).convert("RGB") for f in fs]
w = 360; h = 640; cols = min(len(ims), 5); rows = (len(ims) + cols - 1) // cols
o = Image.new("RGB", (cols * w, rows * h))
for i, im in enumerate(ims): o.paste(im.resize((w, h)), ((i % cols) * w, (i // cols) * h))
o.save(out)
