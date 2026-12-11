# python3 sheet.py <dir> <out.jpg> <cols> <thumb width> [frames comma list]
import sys, glob, os
from PIL import Image, ImageDraw
d, out, cols, tw = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
fs = sorted(glob.glob(d + "/*.png") + glob.glob(d + "/*.jpg")) if len(sys.argv) < 6 else [glob.glob(f"{d}/{int(x):04d}.*")[0] for x in sys.argv[5].split(",")]
th = tw * 1920 // 1080; rows = (len(fs) + cols - 1) // cols
S = Image.new("RGB", (cols * tw, rows * th), "#000")
for i, f in enumerate(fs):
    im = Image.open(f).convert("RGB").resize((tw, th), Image.LANCZOS); dr = ImageDraw.Draw(im)
    # safe zone guide
    dr.rectangle([tw * 0.08, th * 0.07, tw * 0.92, th * 0.88], outline="#ff00ff")
    dr.rectangle([0, 0, 46, 14], fill="#000"); dr.text((2, 1), os.path.basename(f)[:4], fill="#fff")
    S.paste(im, ((i % cols) * tw, (i // cols) * th))
S.save(out, quality=88)
