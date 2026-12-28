"""Картина «корабль на трассе» для экрана итогов из макета, с мягкими краями."""
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent
im = Image.open(ROOT / 'art/source/results_ref.jpg').convert('RGBA').crop((0, 297, 756, 423))
w, h = im.size
a = Image.new('L', (w, h), 255)
px = a.load()
for y in range(h):
    k = min(1.0, y / 26, (h - 1 - y) / 16)
    for x in range(w):
        px[x, y] = int(255 * k)
im.putalpha(a)
im.save(ROOT / 'assets/art/results_hero.webp', quality=86)
