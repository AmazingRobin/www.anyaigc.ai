"""Cut the four portrait hero cards (480x640) of the English Kling Image 4.0 page.

Run: python scripts/kling_image_v4_hero_en.py   (Pillow needed; same result every run)
Sources are the converted English official examples in assets/models/kling-image-v4/.
"""
from pathlib import Path
from PIL import Image

D = Path(__file__).resolve().parent.parent / "assets" / "models" / "kling-image-v4"
CARDS = [("en-poster.webp", 0.0), ("en-realism.webp", 0.0), ("en-book-1.webp", 0.0), ("en-ecom-long.webp", 0.0)]


def card(name, top):
    im = Image.open(D / name).convert("RGB")
    h = round(im.width * 4 / 3)
    y = round((im.height - h) * top) if im.height > h else 0
    box = (0, y, im.width, y + min(h, im.height))
    return im.crop(box).resize((480, 640), Image.LANCZOS)


for n, (name, top) in enumerate(CARDS, 1):
    out = D / f"en-hero-{n}.webp"
    card(name, top).save(out, "WEBP", quality=80, method=6)
    print(out.name, out.stat().st_size)
