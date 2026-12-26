"""Фон загрузочного экрана: трасса, кольцевой портал, астероиды, туманность.
Запуск из корня репозитория:  pip install bpy numpy pillow && python3 art/blender/loading_bg.py
Результат: assets/art/loading_bg.webp
"""
import math, random, os, tempfile
import bpy, bmesh
import numpy as np
from mathutils import Vector, noise
from PIL import Image, ImageFilter

W, H = 756, 860          # координаты совпадают с референсом 756x1344 (верхняя часть)
SCALE = float(os.environ.get('SCALE', '1.0'))
SAMPLES = int(os.environ.get('SAMPLES', '48'))
F = 900.0                # фокусное расстояние в пикселях
random.seed(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def P(px, py, d):
    """Точка, которая проецируется в пиксель (px,py) на глубине d."""
    return Vector(((px - W / 2) * d / F, d, -(py - H / 2) * d / F))

def mat(name, color, rough=0.5, metal=0.6, emit=None, power=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True   # в Blender 6 узлы включены всегда
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1)
        b.inputs['Emission Strength'].default_value = power
    return m

DECK = mat('deck', (0.016, 0.022, 0.042), 0.62, 0.35)
DECK.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.12
PLATE = mat('plate', (0.07, 0.085, 0.13), 0.7, 0.3)
SIDE = mat('side', (0.09, 0.10, 0.14), 0.45, 0.85)
HULL = mat('hull', (0.20, 0.22, 0.30), 0.4, 0.8)
ROCK = mat('rock', (0.11, 0.095, 0.095), 0.95, 0.0)
CYAN = mat('cyan', (0, 0, 0), emit=(0.05, 0.75, 1.0), power=5)
MAG = mat('mag', (0, 0, 0), emit=(0.55, 0.12, 1.0), power=5)
WARM = mat('warm', (0, 0, 0), emit=(1.0, 0.35, 0.25), power=4)

def obj(name, verts, faces, m):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    o = bpy.data.objects.new(name, me)
    me.materials.append(m)
    sc.collection.objects.link(o)
    return o

# ---------- трасса: центр (px,py), глубина, полуширина в пикселях ----------
CTRL = [(-330, 830, 8.5, 300), (-60, 625, 11, 215), (170, 468, 16, 130),
        (330, 362, 23, 76), (455, 292, 32, 45), (550, 250, 44, 26),
        (640, 232, 60, 15), (740, 232, 80, 8)]

def catmull(t):
    n = len(CTRL) - 1
    i = min(int(t * n), n - 1)
    u = t * n - i
    p = [np.array(CTRL[max(0, min(n, i + k))], float) for k in (-1, 0, 1, 2)]
    return 0.5 * ((2 * p[1]) + (-p[0] + p[2]) * u + (2 * p[0] - 5 * p[1] + 4 * p[2] - p[3]) * u * u
                  + (-p[0] + 3 * p[1] - 3 * p[2] + p[3]) * u ** 3)

def edge(t, off, lift=0.0, drop=0.0):
    a, b = catmull(max(0, t - 0.004)), catmull(min(1, t + 0.004))
    c = catmull(t)
    tx, ty = b[0] - a[0], b[1] - a[1]
    l = math.hypot(tx, ty) or 1
    nx, ny = -ty / l, tx / l                      # вправо-вниз от направления
    return P(c[0] + nx * c[3] * off, c[1] + ny * c[3] * off - lift * c[3] + drop * c[3], c[2] * (1 - 0.004 * lift * 10))

def ribbon(o0, o1, m, t0=0.0, t1=1.0, lift=0.0, drop0=0.0, drop1=0.0, n=160):
    v, f = [], []
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n
        v += [edge(t, o0, lift, drop0), edge(t, o1, lift, drop1)]
    for i in range(n):
        a = i * 2
        f.append((a, a + 1, a + 3, a + 2))
    obj('rib', v, f, m)

ribbon(-1.0, 1.0, DECK)
ribbon(1.0, 1.0, SIDE, drop0=0.0, drop1=0.30)        # борт
ribbon(1.0, 1.0, HULL, drop0=0.30, drop1=0.40)
ribbon(-1.0, -1.0, SIDE, drop0=-0.08, drop1=0.20)
# неоновые линии
for off, w, m in [(-0.93, .035, CYAN), (-0.52, .012, MAG), (-0.08, .045, CYAN), (0.30, .030, MAG),
                  (0.72, .014, CYAN), (0.93, .045, CYAN)]:
    ribbon(off - w / 2, off + w / 2, m, lift=0.012)
ribbon(1.0, 1.0, CYAN, drop0=0.13, drop1=0.16)
ribbon(1.02, 1.09, PLATE, lift=0.05)
# стыки плит и модули на бортах
t = 0.02
k = 0
while t < 0.93:
    ribbon(-1.0, 1.0, PLATE, t, t + 0.0022, lift=0.008, n=2)
    for off in (1.07, -1.07):
        ribbon(off - .07, off + .07, PLATE, t, t + 0.016, lift=0.09, n=3)
        ribbon(off + .07, off + .07, SIDE, t, t + 0.016, drop0=-0.09, drop1=0.26, n=3)
    if k % 2 == 0:
        ribbon(1.15, 1.15, WARM if k % 4 == 0 else MAG, t + .004, t + .012, drop0=0.02, drop1=0.07, n=2)
    for _ in range(3):                             # короткие штрихи на плитах
        off = random.uniform(-.8, .8)
        ribbon(off, off + .02, random.choice([CYAN, MAG, PLATE, PLATE]), t + .008, t + .022, lift=0.012, n=2)
    t += 0.042
    k += 1

# ---------- портал ----------
def box(center, size, rot, m, bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    me = bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free()
    me.materials.append(m)
    o = bpy.data.objects.new('b', me); sc.collection.objects.link(o)
    o.location = center; o.rotation_euler = rot
    if bevel:
        mod = o.modifiers.new('bv', 'BEVEL'); mod.width = bevel; mod.segments = 2
    return o

def ring(cx, cy, d, rx, ry, yaw):
    c = P(cx, cy, d)
    sx, sy = rx * d / F, ry * d / F
    def at(a, k=1.0, back=0.0):
        x, z = math.cos(a) * sx * k, math.sin(a) * sy * k
        return c + Vector((x * math.cos(yaw), x * math.sin(yaw) + back, z))
    N = 56
    for i in range(N):
        a = 2 * math.pi * i / N
        for k, back, th, m in [(1.0, 0, 1.0, HULL), (0.90, -.2, .45, SIDE), (1.09, .5, .35, SIDE)]:
            p0, p1 = at(a, k, back), at(a + 2 * math.pi / N, k, back)
            dv = p1 - p0
            rot = dv.to_track_quat('X', 'Z').to_euler()
            box((p0 + p1) / 2, (dv.length * .93, sy * .085 * th, sy * .085 * th), rot, m, sy * .006)
        if i % 2 == 0:
            p0, p1 = at(a, .955, -1.0), at(a + .075, .955, -1.0)
            dv = p1 - p0
            box((p0 + p1) / 2, (dv.length, .25, sy * .016), dv.to_track_quat('X', 'Z').to_euler(), CYAN)
    for i in range(9):                               # выносные блоки
        a = 2 * math.pi * i / 9 + .35
        p = at(a, 1.15, 0)
        rad = (p - c).normalized()
        rot = rad.to_track_quat('X', 'Y').to_euler()
        box(p, (sy * .16, sy * .12, sy * .12), rot, HULL, sy * .012)
        box(at(a, 1.27), (sy * .10, sy * .016, sy * .016), rot, SIDE)
        box(at(a, 1.33), (sy * .02, sy * .03, sy * .03), rot, WARM if i % 3 == 0 else CYAN)

ring(562, 254, 52, 122, 150, math.radians(28))

# ---------- астероиды ----------
def rock(px, py, d, r, seed):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1)
    off = Vector((seed * 3.1, seed * 1.7, seed * 5.3))
    for v in bm.verts:
        n = v.co.normalized()
        cell = noise.voronoi(n * 1.7 + off)[0]
        k = 1 + .40 * noise.fractal(n * 1.4 + off, 1.0, 2.0, 5) - .18 * max(0, .45 - cell[0]) + .14 * (cell[1] - cell[0])
        v.co = n * max(.55, k)
    me = bpy.data.meshes.new('r'); bm.to_mesh(me); bm.free()
    me.materials.append(ROCK)
    o = bpy.data.objects.new('r', me); sc.collection.objects.link(o)
    o.location = P(px, py, d)
    s = r * d / F
    o.scale = (s, s * .9, s * .78)
    o.rotation_euler = (seed * .9, seed * .4, seed * 1.3)

for i, (px, py, d, r) in enumerate([
        (118, 58, 22, 46), (48, 292, 18, 52), (252, 98, 40, 18), (58, 150, 55, 13), (655, 450, 17, 62),
        (728, 388, 28, 30), (706, 135, 40, 24), (375, 62, 70, 9), (195, 190, 80, 7), (502, 424, 45, 10),
        (690, 315, 60, 9), (38, 470, 60, 8), (310, 150, 90, 6), (600, 545, 40, 12), (728, 40, 50, 14)]):
    rock(px, py, d, r, i + 1)

# ---------- камера, свет ----------
cam = bpy.data.cameras.new('c')
cam.sensor_width = 36
cam.sensor_fit = 'VERTICAL' if H > W else 'HORIZONTAL'
cam.sensor_height = 36
cam.lens = F * 36 / H
co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co)
co.rotation_euler = (math.radians(90), 0, 0)
sc.camera = co

def sun(direction, color, power):
    l = bpy.data.lights.new('s', 'SUN'); l.energy = power; l.color = color; l.angle = .1
    o = bpy.data.objects.new('s', l); sc.collection.objects.link(o)
    o.rotation_euler = Vector(direction).to_track_quat('Z', 'Y').to_euler()

sun((.55, .35, .65), (1.0, .55, .50), 3.2)       # от звезды за кольцом
sun((-.7, -.4, .7), (.35, .55, 1.0), 2.2)
sun((.1, -1, .1), (.45, .40, .75), 0.7)
wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True
bg = wd.node_tree.nodes['Background']
bg.inputs[0].default_value = (.05, .06, .13, 1); bg.inputs[1].default_value = 1.0

sc.render.engine = 'CYCLES'
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
sc.render.film_transparent = True
sc.render.resolution_x, sc.render.resolution_y = int(W * SCALE), int(H * SCALE)
sc.view_settings.view_transform = 'Standard'
tmp = os.path.join(tempfile.mkdtemp(), 'fg.png')
sc.render.filepath = tmp
bpy.ops.render.render(write_still=True)

# ---------- небо и свечение ----------
rw, rh = int(W * SCALE), int(H * SCALE)
rng = np.random.default_rng(3)

def vnoise(sw, sh):
    a = Image.fromarray((rng.random((sh, sw)) * 255).astype(np.uint8))
    return np.asarray(a.resize((rw, rh), Image.BICUBIC), float) / 255

def fbm():
    s = sum(vnoise(4 * 2 ** i, 5 * 2 ** i) * .5 ** i for i in range(6))
    return (s - s.min()) / (s.max() - s.min())

yy, xx = np.mgrid[0:rh, 0:rw] / SCALE

def blob(cx, cy, rx, ry, ang=0.0):
    c, s = math.cos(ang), math.sin(ang)
    u, v = (xx - cx) * c + (yy - cy) * s, -(xx - cx) * s + (yy - cy) * c
    return np.exp(-((u / rx) ** 2 + (v / ry) ** 2))

sky = np.zeros((rh, rw, 3)) + np.array([19, 24, 42])
n1, n2, n3 = fbm(), fbm(), fbm()

def add(col, m):
    global sky
    sky = sky + np.array(col)[None, None, :] * m[..., None]

add((70, 50, 110), blob(520, 250, 300, 190, -.5) * np.clip(n1 * 1.9 - .35, 0, 1))
add((120, 60, 120), blob(580, 250, 170, 100, -.5) * np.clip(n2 * 2.0 - .5, 0, 1))
add((35, 70, 120), blob(330, 130, 240, 140, .3) * np.clip(n3 * 1.8 - .4, 0, 1))
add((-14, -16, -24), blob(600, 330, 210, 60, -.6) * np.clip(n3 * 2.4 - 1.0, 0, 1))
add((255, 150, 150), blob(560, 236, 62, 46) * .75)
add((255, 225, 215), blob(560, 236, 20, 16))
for count, rad, lo, hi in [(2600, 0, 40, 130), (420, 1, 90, 210), (38, 2, 170, 255)]:
    for _ in range(count):
        x, y, b = rng.integers(3, rw - 3), rng.integers(3, rh - 3), rng.integers(lo, hi)
        tint = np.array([[1, 1, 1], [.75, .88, 1], [1, .84, .9]][rng.integers(3)])
        r = int(rad > 1)
        sky[y - r:y + r + 1, x - r:x + r + 1] += b * tint * (.55 if r else 1)

fg = np.asarray(Image.open(tmp).convert('RGBA'), float)
al = fg[..., 3:] / 255
img = fg[..., :3] * al + np.clip(sky, 0, 255) * (1 - al)
# дальняя дымка у звезды
haze = (blob(575, 238, 95, 75) * .55)[..., None]
img = img * (1 - haze) + np.array([255, 175, 185]) * haze
# свечение неона
mx, mn = img.max(axis=2), img.min(axis=2)
mask = np.clip((mx - 150) / 90, 0, 1) * np.clip((mx - mn - 40) / 90, 0, 1)
glow = Image.fromarray((img * mask[..., None]).astype(np.uint8))
for r, k in [(4, .9), (14, .8), (38, .5)]:
    g = np.asarray(glow.filter(ImageFilter.GaussianBlur(r * SCALE)), float) * k
    img = 255 - (255 - img) * (255 - np.clip(g * 1.4, 0, 255)) / 255
# плавный уход в цвет нижней части экрана
img = img * .82                               # общий тон как на референсе
base = np.array([15, 20, 37], float)
fade = np.clip((yy - 560) / 260, 0, 1)[..., None]
img = img * (1 - fade) + base * fade

os.makedirs('assets/art', exist_ok=True)
Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save('assets/art/loading_bg.webp', quality=86, method=6)
print('ok: assets/art/loading_bg.webp')
