"""Rebuild the macOS icons from assets/logo/jarvis_icon.png (the arc-reactor emblem):
assets/logo/jarvis_app_icon.png, JARVIS.app/Contents/Resources/JARVIS.icns and the menu bar
icon assets/logo/jarvis_menubar.png.   Run:  python tools/make_app_icon.py   (needs Pillow, numpy)
"""
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
from pathlib import Path
root = str(Path(__file__).resolve().parent.parent)
im = Image.open(f"{root}/assets/logo/jarvis_icon.png").convert("RGBA")
crop = im.crop((55, 140, 615, 700))                      # square around the emblem
# menu bar version: the emblem cut out along its outline (drops the smoke and lightning)
poly = [(28, 118), (95, 72), (465, 72), (535, 118), (528, 205), (300, 525), (262, 525), (32, 205)]
sil = Image.new("L", crop.size); ImageDraw.Draw(sil).polygon(poly, fill=255)
sil = sil.filter(ImageFilter.GaussianBlur(2))
em = crop.copy(); em.putalpha(Image.fromarray(np.minimum(np.asarray(crop.getchannel("A")), np.asarray(sil))))
menu = em.crop((20, 64, 544, 532))
side = max(menu.size); sq = Image.new("RGBA", (side, side)); sq.paste(menu, ((side - menu.width) // 2, (side - menu.height) // 2))
sq.resize((88, 88), Image.LANCZOS).save(f"{root}/assets/logo/jarvis_menubar.png")
# app icon: emblem with its smoke on the Soulection grey tile
S = 1024
tile = Image.new("RGBA", (S, S))
mask = Image.new("L", (S, S)); ImageDraw.Draw(mask).rounded_rectangle((100, 100, 924, 924), 185, fill=255)
grad = Image.linear_gradient("L").resize((S, S)).point(lambda v: 42 - v * 16 // 255)
bgc = Image.merge("RGBA", (grad, grad, grad, mask))
tile.alpha_composite(bgc)
emb = crop.resize((760, 760), Image.LANCZOS)
layer = Image.new("RGBA", (S, S)); layer.paste(emb, (132, 140))
layer.putalpha(Image.fromarray(np.minimum(np.asarray(layer.getchannel("A")), np.asarray(mask))))
tile.alpha_composite(layer)
tile.save(f"{root}/assets/logo/jarvis_app_icon.png")
tile.save(f"{root}/JARVIS.app/Contents/Resources/JARVIS.icns", format="ICNS")
print("Icons written")
