"""Небо и дальний план сектора «Океан» (день, закат, ночь) из макетов: убираются элементы интерфейса.
Запуск из корня: python3 art/ocean_art.py && python3 art/embed.py"""
import numpy as np, cv2

# имя: (строка горизонта, прямоугольники интерфейса x0,y0,x1,y1)
SKY = {
 'day':    (505, [(16,30,250,192),(258,26,498,158),(580,28,740,104),(582,108,756,212),(400,214,756,264)]),
 'sunset': (458, [(16,30,210,192),(222,28,532,104),(584,30,738,106),(570,122,740,224),(428,232,736,280)]),
 'night':  (474, [(16,30,224,240),(256,28,500,224),(566,28,740,112),(578,128,740,222),(394,230,736,284)]),
}
for name,(yh,rects) in SKY.items():
    im = cv2.imread(f'art/source/ocean_{name}_ref.jpg')[:yh+34]
    m = np.zeros(im.shape[:2], np.uint8)
    for x0,y0,x1,y1 in rects: cv2.rectangle(m, (x0,y0), (x1,y1), 255, -1)
    out = cv2.inpaint(im, m, 9, cv2.INPAINT_NS)
    # заплатки смягчаются, чтобы не было лучей от заливки
    soft = cv2.GaussianBlur(out, (0,0), 9)
    k = (cv2.GaussianBlur(cv2.dilate(m, np.ones((9,9),np.uint8)), (0,0), 6)/255.)[...,None]
    grain = np.random.default_rng(7).normal(0, 2.0, out.shape[:2])[...,None]
    out = np.clip(out*(1-k) + (soft+grain)*k, 0, 255).astype(np.uint8)
    cv2.imwrite(f'assets/art/ocean_{name}.webp', cv2.resize(out, (1024,768), interpolation=cv2.INTER_CUBIC), [cv2.IMWRITE_WEBP_QUALITY, 84])
    hor = im[yh-14:yh-4].reshape(-1,3).mean(0)[::-1]; top = im[0:12,260:560].reshape(-1,3).mean(0)[::-1]
    print(name, 'горизонт %d/%d' % (yh, im.shape[0]), 'цвет горизонта #%02x%02x%02x' % tuple(hor.astype(int)), 'зенит #%02x%02x%02x' % tuple(top.astype(int)))
