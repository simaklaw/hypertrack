"""Слои загрузочного экрана из художественного макета art/source/loading_ref.jpg (756x1344).
Всё, что должно меняться (шкала, проценты, подпись этапа), с картинки стирается и рисуется кодом.
Запуск из корня репозитория: python3 art/loading_art.py && python3 art/embed.py"""
import base64, io
import cv2
import numpy as np

src = cv2.imread('art/source/loading_ref.jpg')
assert src.shape[:2] == (1344, 756)
os_ = src.copy()

def erase(img, x0, y0, x1, y1, thr=14):
    """Стереть светлые детали (текст, искры) в прямоугольнике, сохранив тёмный фон."""
    roi = img[y0:y1, x0:x1]
    g = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY).astype(float)
    base = np.percentile(g, 30)
    m = np.zeros(img.shape[:2], np.uint8)
    m[y0:y1, x0:x1] = (g > base + thr).astype(np.uint8) * 255
    m = cv2.dilate(m, np.ones((5, 5), np.uint8))
    return cv2.inpaint(img, m, 5, cv2.INPAINT_TELEA)

art = src.copy()
for box in [(218, 1098, 538, 1132), (352, 1135, 405, 1162),      # подпись этапа и процент
            (182, 874, 220, 895), (537, 874, 575, 895),          # боковые проценты
            (520, 1030, 625, 1053), (520, 1085, 625, 1099)]:     # искры над и под шкалой
    art = erase(art, *box)

# пустой желоб шкалы: тиражируем незаполненный столбец вправо-налево
col = src[1056:1083, 628:636].mean(axis=1, keepdims=True)
art[1056:1083, 86:640] = col
# искры и свечение вокруг шкалы: фон по строкам из чистого участка
clean = src[1030:1101, 628:636].mean(axis=1, keepdims=True)
ramp = np.clip((np.arange(756) - 330) / 180, 0, 1) * np.clip((712 - np.arange(756)) / 70, 0, 1)
for y0, y1 in [(1030, 1056), (1083, 1101)]:
    w = ramp[None, :, None]
    art[y0:y1] = (art[y0:y1] * (1 - w) + clean[y0 - 1030:y1 - 1030] * w).astype(np.uint8)

# полностью заполненная шкала (для живого заполнения)
fill = cv2.resize(src[1057:1081, 84:560], (600, 24), interpolation=cv2.INTER_LANCZOS4)

# расширение сверху и снизу под вытянутые экраны (до 756x1680)
PAD = 168
dark = np.median(art[-40:], axis=(0, 1))
def extend(rows, toward_edge):
    """Продолжить крайние строки (линии сетки не обрываются) с плавным затемнением."""
    strip = np.repeat(np.median(rows, axis=0, keepdims=True), PAD, axis=0)
    k = np.linspace(0, 1, PAD)[:, None, None]
    if toward_edge == 'up':
        k = k[::-1]
    return (strip * (1 - k) + dark * k).astype(np.uint8)
full = np.vstack([extend(art[:3], 'up'), art, extend(art[-3:], 'down')])

def save(name, img, q):
    ok, buf = cv2.imencode('.webp', img, [cv2.IMWRITE_WEBP_QUALITY, q])
    assert ok
    open(f'assets/art/{name}.webp', 'wb').write(buf.tobytes())
    print(name, img.shape[1], 'x', img.shape[0], len(buf) // 1024, 'КБ')

save('loading_full', full, 93)
save('loading_fill', fill, 95)
