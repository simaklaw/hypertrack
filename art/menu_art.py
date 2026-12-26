"""Картинки главного меню из макета art/source/menu_ref.jpg (756x1344): фон-ангар и значки режимов.
Запуск из корня репозитория: python3 art/menu_art.py && python3 art/embed.py"""
import cv2
import numpy as np

src = cv2.imread('art/source/menu_ref.jpg')
assert src.shape[:2] == (1344, 756)

def save(name, img, q=92):
    ok, buf = cv2.imencode('.webp', img, [cv2.IMWRITE_WEBP_QUALITY, q])
    assert ok
    open(f'assets/art/{name}.webp', 'wb').write(buf.tobytes())
    print(name, img.shape[1], 'x', img.shape[0], len(buf) // 1024, 'КБ')

# ангар с кораблём и названием, края растворяются в фоне меню
hero = src[204:560].copy()
h = hero.shape[0]
a = np.minimum(np.clip(np.arange(h) / 36, 0, 1), np.clip((h - 1 - np.arange(h)) / 30, 0, 1))
alpha = np.repeat((a * 255)[:, None], 756, axis=1).astype(np.uint8)
save('menu_hero', np.dstack([hero, alpha]))

# значки режимов: прозрачность по отличию от фона карточки
for name, (x0, y0, x1, y1) in {'ic_zen': (262, 603, 348, 674), 'ic_calm': (626, 606, 708, 680),
                               'ic_norm': (268, 774, 342, 848), 'ic_wild': (620, 788, 700, 862)}.items():
    roi = src[y0:y1, x0:x1].astype(float)
    ring = np.concatenate([roi[0], roi[-1], roi[:, 0], roi[:, -1]])
    bg = np.median(ring, axis=0)
    diff = np.abs(roi - bg).max(axis=2)
    al = np.clip((diff - 14) / 60, 0, 1)
    edge = 6
    yy, xx = np.mgrid[0:roi.shape[0], 0:roi.shape[1]]
    al *= np.clip(np.minimum.reduce([xx, yy, roi.shape[1] - 1 - xx, roi.shape[0] - 1 - yy]) / edge, 0, 1)
    col = np.clip((roi - bg * (1 - al[..., None])) / np.maximum(al[..., None], .05), 0, 255)
    save(name, np.dstack([col, al * 255]).astype(np.uint8))
