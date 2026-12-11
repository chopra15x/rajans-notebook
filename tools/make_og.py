"""Draw og.png (1200x630): the picture shown when the site link is shared."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageChops
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER, INK, MUTED = (247, 244, 236), (31, 29, 26), (122, 116, 106)
F = "/System/Library/Fonts/Menlo.ttc"
big, mid = ImageFont.truetype(F, 56, index=1), ImageFont.truetype(F, 26, index=0)
im = Image.new("RGB", (1200, 630), PAPER); d = ImageDraw.Draw(im)
d.rectangle([28, 28, 1171, 601], outline=INK, width=2)
d.text((72, 74), "Rajan's notebook", font=big, fill=INK)
d.text((72, 152), "quantum computing & post-quantum crypto,", font=mid, fill=MUTED)
d.text((72, 188), "explained from scratch — with pictures", font=mid, fill=MUTED)
d.line([72, 246, 1128, 246], fill=INK, width=2)
slugs = ["grover", "shor", "fourier", "pqc-lattices"]
w, h, gap, x0, y0 = 246, 246 // 2 * 2 // 2 * 1, 24, 72, 290
h = 246 // 2 + 60
for i, s in enumerate(slugs):
    c = Image.open(os.path.join(ROOT, "notes", s, "cover.png")).convert("RGB").resize((w, w // 2))
    tile = Image.new("RGB", (w, w // 2), PAPER)
    tile = ImageChops.multiply(tile, c)                    # white -> paper
    x = x0 + i * (w + gap)
    im.paste(tile, (x, y0))
    d.rectangle([x, y0, x + w - 1, y0 + w // 2 - 1], outline=INK, width=1)
labels = ["Grover", "Shor", "Fourier", "Lattices · LWE"]
small = ImageFont.truetype(F, 20, index=0)
for i, t in enumerate(labels):
    d.text((x0 + i * (w + gap), y0 + w // 2 + 12), t, font=small, fill=INK)
d.text((72, 540), "chopra15x.github.io/rajans-notebook", font=small, fill=MUTED)
im.save(os.path.join(ROOT, "og.png"), optimize=True)
print("og.png written")
