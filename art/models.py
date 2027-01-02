#!/usr/bin/env python3
"""GLB из assets/models → models/<имя>.js: геометрия + WebP-текстуры строками.
Так модели грузятся обычным <script> и с file:// (APK, тесты), без fetch и GLTFLoader.
Запуск из корня репозитория: python3 art/models.py"""
import json, struct, io, base64, os, math
import numpy as np
from PIL import Image

# имя: (размер базовой текстуры, поворот вокруг Y в градусах, свечение неона)
MODELS = {'wall': (1024, 0, 1), 'asteroid': (512, 0, 1), 'hurdle': (512, 0, 1), 'pylon': (512, 0, 1),
          'ring': (512, 0, 1), 'boss': (1024, 90, 1), 'station': (512, 0, 1), 'station_ring': (512, 0, 1),
          'station_disc': (512, 0, 1), 'tower': (512, 0, 1), 'crane': (512, 0, 1),
          'ring_arc': (512, 0, 1), 'cruiser': (512, 90, 1),
          # корабли магазина: нос по -z (вперёд по трассе)
          **{n: (1024, -90, 1) for n in ('ship', 'ship_silver', 'ship_white', 'ship_dark', 'ship_red', 'ship_fighter',
                                          'ship_pink', 'ship_purple', 'ship_blue', 'ship_cyan', 'car')},
          'ship_small': (1024, 180, 1),
          # модули
          'engine': (512, -90, 1), 'engine_fan': (512, 180, 1), 'spoiler': (512, 0, 1), 'fin': (512, -90, 1),
          'reactor': (512, 0, 1), 'reactor_core': (512, 90, 1), 'projector': (512, 180, 1), 'booster': (512, -90, 1),
          'cockpit_module': (512, 180, 1), 'cannon': (512, -90, 1), 'turret': (512, -90, 1), 'turret_small': (512, -90, 1)}
# все текстуры — в исходном разрешении 1024: на 512 модели выглядели мыльно
MODELS = {n: (1024, r, g) for n, (_, r, g) in MODELS.items()}
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
N = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}

def load(path):
    b = open(path, 'rb').read()
    n = struct.unpack_from('<I', b, 12)[0]
    j = json.loads(b[20:20 + n])
    return j, b[20 + n + 8:]

def acc(j, bin_, i):
    a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]
    dt = CT[a['componentType']]; k = N[a['type']]
    off = v.get('byteOffset', 0) + a.get('byteOffset', 0)
    stride = v.get('byteStride') or k * dt().itemsize
    raw = np.frombuffer(bin_, np.uint8, count=stride * (a['count'] - 1) + k * dt().itemsize, offset=off)
    idx = (np.arange(a['count'])[:, None] * stride + np.arange(k * dt().itemsize)).ravel()
    out = raw[idx].view(dt).reshape(a['count'], k).astype(np.float32 if dt != np.uint32 else np.uint32)
    if a.get('normalized'): out = out / np.iinfo(dt).max
    return out

def node_mat(n):
    if 'matrix' in n: return np.array(n['matrix']).reshape(4, 4).T
    x, y, z, w = n.get('rotation', [0, 0, 0, 1])
    R = np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
                  [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
    M = np.eye(4); M[:3, :3] = R * np.array(n.get('scale', [1, 1, 1])); M[:3, 3] = n.get('translation', [0, 0, 0])
    return M

def image(j, bin_, tex):
    t = j['textures'][tex['index']]
    src = t.get('extensions', {}).get('EXT_texture_webp', {}).get('source', t.get('source'))
    v = j['bufferViews'][j['images'][src]['bufferView']]
    o = v.get('byteOffset', 0)
    return Image.open(io.BytesIO(bin_[o:o + v['byteLength']]))

def uri(im, size, q):
    im = im.convert('RGB')
    if im.width > size: im = im.resize((size, size), Image.LANCZOS)
    f = io.BytesIO(); im.save(f, 'WEBP', quality=q, method=6)
    return 'data:image/webp;base64,' + base64.b64encode(f.getvalue()).decode()

def neon(im, sz=256):
    """карта свечения: только яркие насыщенные участки базовой текстуры (неон, лава, огни)"""
    h = np.asarray(im.convert('RGB').resize((sz, sz), Image.LANCZOS)).astype(np.float32) / 255
    v = h.max(2); s = (v - h.min(2)) / np.maximum(v, 1e-3)
    m = np.clip((s - .45) / .25, 0, 1) * np.clip((v - .45) / .3, 0, 1)
    return Image.fromarray((h * m[..., None] * 255).astype(np.uint8))

def b64(a): return base64.b64encode(a.tobytes()).decode()

total = 0
for name, (size, rot, glow) in MODELS.items():
    j, bin_ = load(f'assets/models/{name}.glb')
    P, Nr, U, I, base = [], [], [], [], 0
    def walk(i, M):
        global base
        n = j['nodes'][i]; M = M @ node_mat(n)
        if 'mesh' in n:
            for pr in j['meshes'][n['mesh']]['primitives']:
                a = pr['attributes']
                p = acc(j, bin_, a['POSITION']) @ M[:3, :3].T + M[:3, 3]
                nn = acc(j, bin_, a['NORMAL']) @ np.linalg.inv(M[:3, :3]) if 'NORMAL' in a else np.zeros_like(p)
                nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
                P.append(p); Nr.append(nn); U.append(acc(j, bin_, a['TEXCOORD_0']))
                ix = acc(j, bin_, pr['indices']).astype(np.uint32).ravel() if 'indices' in pr else np.arange(len(p), dtype=np.uint32)
                I.append(ix + base); base += len(p)
        for c in n.get('children', []): walk(c, M)
    base = 0
    for r in j['scenes'][j.get('scene', 0)]['nodes']: walk(r, np.eye(4))
    p = np.concatenate(P); n = np.concatenate(Nr); u = np.concatenate(U); ix = np.concatenate(I)
    if name == 'booster':  # над моделью висит «надпись» из мусорной геометрии: отрезаем по разрыву высоты
        tri = ix.reshape(-1, 3); cy = p[tri, 1].mean(1)
        lo, hi = p[:, 1].min(), p[:, 1].max()
        h, e = np.histogram(cy, bins=120, range=(lo, hi))
        gap = next(e[i] for i in range(60, 120) if h[i] <= 2)
        tri = tri[cy < gap]; used = np.unique(tri); remap = np.zeros(len(p), np.uint32); remap[used] = np.arange(len(used))
        p, n, u, ix = p[used], n[used], u[used], remap[tri].ravel()
        print('booster: отрезано выше', round(float(gap), 3), 'из', round(float(hi), 3))
    t = math.radians(rot); R = np.array([[math.cos(t), 0, math.sin(t)], [0, 1, 0], [-math.sin(t), 0, math.cos(t)]])
    p = p @ R.T; n = n @ R.T
    p -= (p.max(0) + p.min(0)) / 2
    m = j['materials'][0]; pbr = m.get('pbrMetallicRoughness', {})
    # UV в GLB квантованы: настоящие координаты восстанавливает KHR_texture_transform
    tr = pbr['baseColorTexture'].get('extensions', {}).get('KHR_texture_transform')
    if tr:
        assert not tr.get('rotation')
        u = u * np.array(tr.get('scale', [1, 1]), np.float32) + np.array(tr.get('offset', [0, 0]), np.float32)
    col = image(j, bin_, pbr['baseColorTexture'])
    if name == 'engine':  # брак текстуры Meshy: сопла залиты плоским жёлто-зелёным — перекрашиваем в голубую плазму
        h = np.asarray(col.convert('RGB')).astype(np.float32)
        g = (h[..., 1] > 60) & (h[..., 1] > h[..., 2] * 2) & (h[..., 1] > h[..., 0] * .95)
        h[g] = np.clip(h[g][:, 1:2] * np.array([.45, 1.35, 1.75], np.float32), 0, 255)
        col = Image.fromarray(h.astype(np.uint8))
    d = {'s': [round(float(x), 4) for x in p.max(0) - p.min(0)], 'p': b64(p.astype(np.float32)),
         'n': b64((n * 32767).astype(np.int16)), 'u': b64(u.astype(np.float32)),
         'i': b64(ix.astype(np.uint16 if len(p) < 65536 else np.uint32)), 'i32': int(len(p) >= 65536),
         'map': uri(col, size, 92)}
    if 'normalTexture' in m: d['nm'] = uri(image(j, bin_, m['normalTexture']), 1024, 90)
    if 'metallicRoughnessTexture' in pbr: d['mr'] = uri(image(j, bin_, pbr['metallicRoughnessTexture']), 512, 88)
    if glow: d['em'] = uri(neon(col, 512), 512, 88)
    s = '(window.MODELS=window.MODELS||{}).' + name + '=' + json.dumps(d, separators=(',', ':')) + ';\n'
    open(f'models/{name}.js', 'w').write(s); total += len(s)
    print(name, len(p), 'верш', len(ix) // 3, 'трис', len(s) // 1024, 'КБ', d['s'])
print('всего', total // 1024, 'КБ')
