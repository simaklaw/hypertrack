"""Дальний план полёта: станции и астероиды вырезаны из макетов, планета с кольцом и туманность рисуются кодом.
Запуск из корня: python3 art/sky_art.py && python3 art/embed.py"""
import numpy as np, cv2

R1 = cv2.imread('art/source/run_ref.jpg'); R2 = cv2.imread('art/source/run2_ref.jpg')
def save(name, rgba, q=86):
    cv2.imwrite(f'assets/art/{name}.webp', rgba, [cv2.IMWRITE_WEBP_QUALITY, q])

def cut(img, poly, name, grow=10, iters=8, core=33):
    """вырезка по грубому контуру + GrabCut по краям"""
    pts = np.array(poly, np.int32)
    x, y, w, h = cv2.boundingRect(pts); x0, y0 = max(0, x-24), max(0, y-24); x1, y1 = min(img.shape[1], x+w+24), min(img.shape[0], y+h+24)
    crop = img[y0:y1, x0:x1].copy(); p = pts - [x0, y0]
    m = np.zeros(crop.shape[:2], np.uint8); cv2.fillPoly(m, [p], 1)
    gc = np.full(m.shape, cv2.GC_BGD, np.uint8)
    gc[cv2.dilate(m, np.ones((grow, grow), np.uint8)) > 0] = cv2.GC_PR_BGD
    gc[m > 0] = cv2.GC_PR_FGD
    gc[cv2.erode(m, np.ones((core, core), np.uint8)) > 0] = cv2.GC_FGD
    cv2.grabCut(crop, gc, None, np.zeros((1, 65)), np.zeros((1, 65)), iters, cv2.GC_INIT_WITH_MASK)
    a = np.where((gc == cv2.GC_FGD) | (gc == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    a = cv2.GaussianBlur(a, (3, 3), 0)
    # края холста кадра растушёвываются, чтобы не было прямых срезов
    ys, xs = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(np.float32)
    if x0 == 0: a = (a*np.clip(xs/22, 0, 1)).astype(np.uint8)
    if x1 == img.shape[1]: a = (a*np.clip((a.shape[1]-1-xs)/22, 0, 1)).astype(np.uint8)
    out = np.dstack([crop, a])
    bx, by, bw, bh = cv2.boundingRect((a > 8).astype(np.uint8))
    save(name, out[by:by+bh, bx:bx+bw])
    cx, cy = x0+bx+bw/2, y0+by+bh/2
    print(name, 'центр', round(cx), round(cy), 'размер', bw, bh)

# станции
cut(R1, [(16,430),(60,412),(70,385),(98,392),(108,352),(122,330),(134,362),(146,395),(170,420),(186,440),(236,447),(238,462),(200,478),(196,520),(182,545),(170,505),(140,500),(122,540),(108,556),(100,505),(62,480),(30,452)], 'sky_station_a')
cut(R1, [(622,610),(648,585),(668,578),(676,545),(690,555),(700,530),(712,562),(735,575),(756,580),(756,668),(720,690),(668,682),(632,655)], 'sky_station_b')
cut(R2, [(0,352),(40,340),(52,300),(62,282),(68,218),(73,170),(79,260),(100,285),(104,340),(160,348),(228,375),(252,395),(248,420),(205,448),(160,455),(150,520),(130,540),(126,600),(110,610),(105,545),(75,540),(70,640),(58,640),(52,520),(20,505),(16,440),(0,425)], 'sky_station_c')
# астероиды
def blob(cx, cy, rx, ry, n=14):
    return [(int(cx+rx*np.cos(a)), int(cy+ry*np.sin(a))) for a in np.linspace(0, 2*np.pi, n, endpoint=False)]
cut(R1, blob(72,652,44,42), 'sky_rock_a', core=15)
cut(R1, blob(649,372,38,32), 'sky_rock_b', core=13)
cut(R1, blob(620,449,31,29), 'sky_rock_c', core=11)

# ── туманность: бесшовная панорама в тонах макета ──
rng = np.random.default_rng(5)
W, H = 2048, 1024
def vnoise(x, y, z, seed):
    r = np.random.default_rng(seed).random((64, 64, 64)).astype(np.float32)
    xi, yi, zi = np.floor(x).astype(int), np.floor(y).astype(int), np.floor(z).astype(int)
    xf, yf, zf = x-xi, y-yi, z-zi
    u, v, w = (t*t*(3-2*t) for t in (xf, yf, zf))
    g = lambda a, b, c: r[(xi+a) & 63, (yi+b) & 63, (zi+c) & 63]
    l = lambda a, b, t: a+(b-a)*t
    return l(l(l(g(0,0,0), g(1,0,0), u), l(g(0,1,0), g(1,1,0), u), v), l(l(g(0,0,1), g(1,0,1), u), l(g(0,1,1), g(1,1,1), u), v), w)
lon = (np.arange(W)/W*2*np.pi).astype(np.float32)[None, :].repeat(H, 0)
lat = ((.5-np.arange(H)/H)*np.pi).astype(np.float32)[:, None].repeat(W, 1)
P = np.stack([np.cos(lat)*np.cos(lon), np.sin(lat), np.cos(lat)*np.sin(lon)])
def fbm(p, f, oct, seed, gain=.55):
    s = 0; a = 1; n = 0
    for i in range(oct):
        s = s + a*vnoise(p[0]*f+17.3*i, p[1]*f+5.1, p[2]*f+9.7, seed+i); n += a; a *= gain; f *= 2.03
    return s/n
warp = np.stack([fbm(P, 2.2, 4, 10)-.5, fbm(P, 2.2, 4, 20)-.5, fbm(P, 2.2, 4, 30)-.5])
Q = P + warp*1.1
dens = fbm(Q, 2.6, 6, 40); hue = fbm(Q, 1.7, 4, 50); warm = fbm(Q, 3.4, 5, 60); dust = fbm(P+warp*1.6, 5.5, 6, 70)
sm = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
def col(c): return np.array(c[::-1], np.float32)[None, None, :]
img = np.ones((H, W, 3), np.float32)*col((17, 19, 36))
def mix(c, k): 
    global img; k = k[..., None]; img = img*(1-k) + col(c)*k
mix((34, 44, 78), sm(.36, .66, dens))
mix((66, 50, 100), sm(.48, .72, dens)*sm(.40, .62, hue))
mix((36, 74, 116), sm(.50, .74, dens)*sm(.56, .36, hue))
mix((138, 72, 92), sm(.55, .76, warm)*sm(.46, .68, dens))
mix((214, 140, 112), sm(.66, .82, warm)*sm(.54, .72, dens)*.8)
mix((14, 13, 26), sm(.50, .70, dust)*.75)
# звёзды
def stars(n, lo, hi, r):
    global img
    lay = np.zeros((H, W, 3), np.float32)
    ys = (np.arccos(1-2*rng.random(n))/np.pi*(H-1)).astype(int); xs = rng.integers(0, W, n)
    tint = np.array([[255,255,255], [255,220,190], [190,225,255], [255,200,230]], np.float32)[rng.integers(0, 4, n)]
    lay[ys, xs] = tint*(rng.uniform(lo, hi, n)**2.2)[:, None]
    if r: lay = cv2.GaussianBlur(lay, (0, 0), r)*(r*r*5)
    img = img + lay
stars(9000, .1, .85, 0); stars(700, .5, 1, .7); stars(70, .8, 1, 1.3)
save('sky_nebula', np.clip(img, 0, 255).astype(np.uint8), 82)

# ── планета с кольцом (серо-голубая, свет слева сверху) ──
S = 1100
ys, xs = np.mgrid[0:S, 0:S].astype(np.float32)
x = (xs - S/2)/(S*.255); y = (S/2 - ys)/(S*.255)          # радиус планеты = 1
tilt = np.radians(19)                                       # наклон кольца на экране
xr = x*np.cos(tilt) + y*np.sin(tilt); yr = -x*np.sin(tilt) + y*np.cos(tilt)
r2 = x*x + y*y; z = np.sqrt(np.clip(1-r2, 0, 1))
L = np.array([-.62, .52, .58]); L /= np.linalg.norm(L)
N3 = np.stack([x, y, z])
w2 = np.stack([fbm(N3, 2.5, 4, 80)-.5, fbm(N3, 2.5, 4, 90)-.5, fbm(N3, 2.5, 4, 95)-.5])
bands = fbm(np.stack([x*.35 + w2[0]*.5, yr*2.4 + w2[1]*.6, z*.35]), 2.6, 6, 100)
fine = fbm(N3 + w2*.7, 7, 6, 110)
def ramp(t, stops):
    t = np.clip(t, 0, 1); xs_ = [s[0] for s in stops]
    return np.stack([np.interp(t, xs_, [s[1][i] for s in stops]) for i in (2, 1, 0)], -1)
surf = ramp((bands-.5)*2.2+.5 + (fine-.5)*.9, [(0, (34, 46, 72)), (.4, (70, 92, 122)), (.65, (128, 146, 166)), (1, (196, 204, 214))])
diff = np.clip(N3[0]*L[0] + N3[1]*L[1] + z*L[2], 0, 1)
lit = .10 + 1.05*diff**.85
planet = surf*lit[..., None]
rim = np.clip(1-z, 0, 1)**2.6*np.clip(diff*1.6+.15, 0, 1)
planet = planet + rim[..., None]*np.array([255, 205, 150], np.float32)*.55
pa = np.clip((1-np.sqrt(r2))*S*.255, 0, 1)
# кольцо: плоский диск, сжатый по вертикали
flat = .27
rr = np.sqrt(xr**2 + (yr/flat)**2)
t = (rr-1.28)/(2.02-1.28)
prof = fbm(np.stack([rr*9, rr*0, rr*0]), 1.0, 5, 120, .7)
ra = ((t > 0) & (t < 1)) * np.clip(np.sin(np.clip(t, 0, 1)*np.pi)*2.2, 0, 1) * np.clip((prof-.30)*3.4, .12, .96)
ra = ra*np.where(np.abs(t-.62) < .025, .12, 1)
ring = ramp((prof-.5)*2+.5, [(0, (92, 88, 96)), (.5, (186, 174, 164)), (1, (250, 234, 212))])
# тень планеты на дальней части кольца — мягкая
sh = np.exp(-((yr - .34 - (xr-1.0)*.18)/.30)**2) * np.clip((xr-.2)*2.5, 0, 1) * (yr > 0)
ring = ring*(1 - .6*sh)[..., None]
front = (yr < 0)
def over(base, ba, top, ta):
    a = ta + ba*(1-ta)
    c = (top*ta[..., None] + base*(ba*(1-ta))[..., None])/np.clip(a, 1e-4, 1)[..., None]
    return c, a
c = np.zeros((S, S, 3), np.float32); a = np.zeros((S, S), np.float32)
c, a = over(c, a, ring, np.where(front, 0, ra).astype(np.float32))
c, a = over(c, a, planet, pa.astype(np.float32))
c, a = over(c, a, ring, np.where(front, ra, 0).astype(np.float32))
# мягкое свечение атмосферы
glow = np.clip(1-(np.sqrt(r2)-1)/.10, 0, 1)**2*(r2 > 1)*np.clip((x*L[0]+y*L[1])*1.2+.45, 0, 1)*.55
c, a = over(np.full((S, S, 3), (230, 190, 140), np.float32), glow.astype(np.float32), c, a)
out = np.dstack([np.clip(c, 0, 255), np.clip(a*255, 0, 255)]).astype(np.uint8)
bx, by, bw, bh = cv2.boundingRect((out[..., 3] > 4).astype(np.uint8))
save('sky_planet', out[by:by+bh, bx:bx+bw], 84)
print('planet', bw, bh)
