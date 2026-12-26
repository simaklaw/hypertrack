"""Фон ангара без корабля из макета: убираем корабль, панель и кнопки (зеркалом и подрисовкой)."""
from pathlib import Path
import numpy as np, cv2
ROOT = Path(__file__).resolve().parent.parent
src = cv2.imread(str(ROOT / 'art/source/hangar_ref.jpg'))[170:600].copy()
H, W = src.shape[:2]
MID = 378

def paste(dst, patch, x, y, feather):
    """вклеить кусок с мягкими краями"""
    h, w = patch.shape[:2]
    a = np.zeros((h, w), np.float32); a[feather:h-feather, feather:w-feather] = 1
    a = cv2.GaussianBlur(a, (0, 0), feather / 2)[..., None]
    roi = dst[y:y+h, x:x+w]
    dst[y:y+h, x:x+w] = (patch * a + roi * (1 - a)).astype(np.uint8)

left = src[:, :MID].copy()
mir = left[:, ::-1]
# правая сторона — зеркало левой (убирает панель характеристик и кнопки камеры)
out = src.copy()
a = np.zeros((H, W), np.float32); a[:318, 432:] = 1; a[:60, :560] = 0
a = cv2.GaussianBlur(a, (0, 0), 7)[..., None]
full = out.copy(); full[:, W - MID:] = mir
out = (full * a + out * (1 - a)).astype(np.uint8)
# середина стены: большая гермодверь из двух зеркальных половин
half = src[90:168, 118:228]          # только створки, без манипулятора
half = cv2.resize(half, (164, 184))
door = np.hstack([half, half[:, ::-1]])
paste(out, door, MID - 164, 96, 14)
# дальний край платформы: убираем сопла и рисуем кольцо заново
m = np.zeros((H, W), np.uint8)
cv2.fillPoly(m, [np.array([(232, 258), (330, 256), (480, 258), (556, 266), (548, 284), (430, 284), (370, 286), (284, 284), (232, 278)])], 255)
for x in (222, 2 * MID - 222):                    # остатки выхлопа у манипуляторов
    cv2.ellipse(m, (x, 220), (20, 17), 0, 0, 360, 255, -1)
    cv2.rectangle(m, (x + (12 if x < MID else -36), 246), (x + (36 if x < MID else -12), 266), 255, -1)
out = cv2.inpaint(out, m, 6, cv2.INPAINT_TELEA)
def arc(img, ax, ay, color, th, blur=0, a0=195, a1=345):
    lay = img.copy()
    cv2.ellipse(lay, (MID, 304), (ax, ay), 0, a0, a1, color, th, cv2.LINE_AA)
    if not blur:
        return lay
    glow = np.zeros_like(img); cv2.ellipse(glow, (MID, 304), (ax, ay), 0, a0, a1, color, th + 5, cv2.LINE_AA)
    return cv2.add(lay, cv2.GaussianBlur(glow, (0, 0), blur))
out = arc(out, 176, 42, (46, 40, 34), 9, a0=190, a1=350)
out = arc(out, 180, 45, (96, 86, 74), 1, a0=190, a1=350)
out = arc(out, 152, 35, (250, 226, 120), 3, blur=5, a0=200, a1=250)
out = arc(out, 152, 35, (250, 226, 120), 3, blur=5, a0=256, a1=284)
out = arc(out, 152, 35, (250, 226, 120), 3, blur=5, a0=290, a1=340)
# низ кадра (там был переключатель) уходит в тень
t = np.clip((np.arange(H) - 340) / 30.0, 0, 1)[:, None, None]
out = (out * (1 - t) + np.array([32, 17, 13]) * t).astype(np.uint8)[:380]
H = out.shape[0]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
# мягкий свет над платформой
g = np.exp(-(((xx - MID) / 150) ** 2 + ((yy - 190) / 120) ** 2))[..., None]
out = np.clip(out + g * np.array([38, 30, 12]), 0, 255).astype(np.uint8)
cv2.imwrite(str(ROOT / 'assets/art/hangar_bg.webp'), out, [cv2.IMWRITE_WEBP_QUALITY, 84])
