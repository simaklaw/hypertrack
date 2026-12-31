"""Мокрое покрытие трассы: R — лужи (влажность), G/B — нормаль мелкого рельефа. Бесшовный тайл 1024×1024.
python3 art/road_art.py && python3 art/embed.py"""
import numpy as np
from PIL import Image
N = 1024
rng = np.random.default_rng(7)

def noise(lo, hi, stretch=1.0):
    fy = np.fft.fftfreq(N)[:, None] * N * stretch
    fx = np.fft.fftfreq(N)[None, :] * N
    r = np.hypot(fx, fy)
    band = np.exp(-((r / hi) ** 2)) * (1 - np.exp(-((r / lo) ** 2)))
    a = np.fft.ifft2(np.fft.fft2(rng.standard_normal((N, N))) * band).real
    return (a - a.mean()) / a.std()

# лужи: крупные пятна, вытянутые вдоль дороги, с рваными краями
pud = noise(2, 7, 2.0) + .45 * noise(8, 30) + .18 * noise(30, 120)
pud = np.clip((pud - pud.min()) / (pud.max() - pud.min()), 0, 1)
lo, hi = np.quantile(pud, .28), np.quantile(pud, .86)
wet = np.clip((pud - lo) / (hi - lo), 0, 1)
# рельеф: зерно покрытия + мелкая рябь; в лужах вода разглаживает зерно
h = 1.0 * noise(60, 260) + .55 * noise(14, 60) + .35 * noise(3, 10)
dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .5
dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .5
k = (1 - .75 * wet) * 1.15
nx, ny = np.clip(-dx * k, -1, 1), np.clip(-dy * k, -1, 1)
rgb = np.stack([wet, nx * .5 + .5, ny * .5 + .5], -1)
Image.fromarray((rgb * 255 + .5).astype(np.uint8)).save('assets/art/road_wet.webp', quality=92, method=6)
