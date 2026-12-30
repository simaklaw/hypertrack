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

# ангар для живого меню: фон без корабля и надписей + корабль и название отдельными слоями.
# Координаты — в удвоенном кропе макета (1512x712); сами надписи подзаголовка рисует игра
hero = cv2.resize(src[204:560], None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
H, W = hero.shape[:2]
ship_poly = np.array([(893,483),(903,462),(975,423),(1012,398),(1045,382),(1085,370),(1120,362),(1143,335),(1150,282),(1166,274),
    (1181,290),(1184,328),(1216,345),(1258,343),(1298,292),(1347,287),(1338,308),(1314,338),(1336,348),(1350,368),(1340,390),
    (1372,412),(1420,436),(1450,428),(1478,430),(1446,478),(1424,492),(1398,478),(1335,466),(1282,458),(1270,474),(1222,482),
    (1182,492),(1132,482),(1085,490),(1062,508),(1040,512),(1028,496),(962,511),(915,503),(893,492)])
core = np.zeros((H, W), np.uint8); cv2.fillPoly(core, [ship_poly], 255)
gc = np.full((H, W), cv2.GC_BGD, np.uint8)
gc[cv2.dilate(core, np.ones((17, 17))) > 0] = cv2.GC_PR_BGD
gc[core > 0] = cv2.GC_PR_FGD
gc[cv2.erode(core, np.ones((15, 15))) > 0] = cv2.GC_FGD
cv2.setRNGSeed(1)
cv2.grabCut(hero, gc, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
ship = np.where((gc == cv2.GC_FGD) | (gc == cv2.GC_PR_FGD), 255, 0).astype(np.uint8) & cv2.dilate(core, np.ones((5, 5)))
ship = cv2.morphologyEx(ship, cv2.MORPH_CLOSE, np.ones((5, 5)))
x, y, w, h = cv2.boundingRect(ship)
soft = cv2.GaussianBlur(ship, (3, 3), 0)
save('menu_ship', np.dstack([hero, soft])[y:y+h, x:x+w], 94)
print('ship box (1x макета):', x/2, y/2, w/2, h/2)

# название: светлые буквы и фиолетовая тень под ними
box = (slice(150, 292), slice(52, 1056))
hsv = cv2.cvtColor(hero, cv2.COLOR_BGR2HSV)
letters = np.zeros((H, W), np.uint8)
light = (hsv[..., 2] > 170)
violet = (hsv[..., 0] > 130) & (hsv[..., 0] < 172) & (hsv[..., 1] > 110) & (hsv[..., 2] > 110)
letters[box] = ((light | violet)[box]) * 255
n, lab, st, _ = cv2.connectedComponentsWithStats(letters)
letters = np.where(np.isin(lab, [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 250]), 255, 0).astype(np.uint8)
x2, y2, w2, h2 = cv2.boundingRect(letters)
x2, y2, w2, h2 = x2 - 4, y2 - 4, w2 + 8, h2 + 8
save('menu_title', np.dstack([hero, cv2.GaussianBlur(cv2.dilate(letters, np.ones((3, 3))), (3, 3), 0)])[y2:y2+h2, x2:x2+w2], 94)
print('title box:', x2/2, y2/2, w2/2, h2/2)

# фон: убираем корабль, пламя двигателей и все надписи
text = cv2.dilate(letters, np.ones((21, 21)))
text[296:356, 58:620] = 255     # HYPERLANE // 2087
text[624:686, 58:778] = 255     # ВЫБЕРИТЕ РЕЖИМ ПОЛЁТА
hole = cv2.dilate(ship, np.ones((35, 35)))
flame = np.array([(1200,350),(1290,240),(1490,214),(1510,310),(1420,392),(1340,420),(1290,372)])
cv2.fillPoly(hole, [flame], 255)
hole[388:448, 868:975] = 255
# надписи и место корабля: мягкая заливка + звёзды в окне (без «лоскутов» чужих деталей)
bg = cv2.inpaint(hero, text, 9, cv2.INPAINT_TELEA)
m = cv2.GaussianBlur(text, (0, 0), 6)[..., None] / 255.0
bg = (bg * (1 - m) + cv2.GaussianBlur(bg, (0, 0), 9) * m).astype(np.uint8)
fill = cv2.inpaint(bg, hole, 15, cv2.INPAINT_NS)
fill = cv2.GaussianBlur(fill, (0, 0), 14).astype(float)
rng = np.random.default_rng(7)
for _ in range(30):                                  # звёзды в проёме окна
    px, py = int(rng.uniform(1000, 1480)), int(rng.uniform(230, 400))
    cv2.circle(fill, (px, py), int(rng.integers(1, 2)), (float(rng.uniform(110, 190)),) * 3, -1, cv2.LINE_AA)
fill += rng.normal(0, 2.2, fill.shape[:2])[..., None]
# подоконник и пол продолжаются под кораблём
for y, col, th in ((430, (112, 90, 68), 2), (440, (66, 50, 36), 7)):
    cv2.line(fill, (900, y + 22), (1480, y - 8), col, th, cv2.LINE_AA)
for x in (965, 1120, 1275):                          # огни на подоконнике, как слева
    y = int(452 - (x - 900) * 30 / 580)
    cv2.line(fill, (x, y + 8), (x + 46, y + 6), (80, 150, 235), 3, cv2.LINE_AA)
m = cv2.GaussianBlur(cv2.dilate(hole, np.ones((9, 9))), (0, 0), 7)[..., None] / 255.0
bg = np.clip(bg * (1 - m) + fill * m, 0, 255).astype(np.uint8)
hh = H
a = np.minimum(np.clip(np.arange(hh) / 72, 0, 1), np.clip((hh - 1 - np.arange(hh)) / 60, 0, 1))
alpha = np.repeat((a * 255)[:, None], W, axis=1).astype(np.uint8)
save('menu_bg', np.dstack([bg, alpha]), 88)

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
