"""Корабль по макету (1000257323): модель строится кодом в Blender (bpy) и вшивается в index.html.
Запуск: python3 art/blender/ship.py
Координаты сразу игровые: x вправо, y вверх, z назад (нос смотрит в −z)."""
import bpy, bmesh, math, json, base64, random, struct, pathlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = pathlib.Path(__file__).resolve().parents[2]
OBJS = []   # (группа, материал, object). Группы: c — центр, m — пара (зеркалится), w — крыло (зеркалится и складывается)

RK = 1.0
def obj(group, mat, verts, faces, bevel=0.0, seg=1):
    me = bpy.data.meshes.new('m'); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('o', me); bpy.context.collection.objects.link(o)
    if bevel:
        md = o.modifiers.new('b', 'BEVEL'); md.width = bevel; md.segments = seg; md.limit_method = 'ANGLE'; md.angle_limit = math.radians(28)
    OBJS.append((group, mat, o)); return o

def prism(group, mat, pts, off, bevel=0.008, seg=1):
    """выдавливание плоского многоугольника pts на вектор off"""
    n = len(pts); off = Vector(off)
    v = [Vector(p) for p in pts] + [Vector(p) + off for p in pts]
    f = [list(range(n))[::-1], [i + n for i in range(n)]] + [[i, (i+1) % n, (i+1) % n + n, i + n] for i in range(n)]
    return obj(group, mat, v, f, bevel, seg)

def box(group, mat, c, s, bevel=0.008, ry=0.0):
    cx, cy, cz = c; sx, sy, sz = [a/2 for a in s]; ca, sa = math.cos(ry), math.sin(ry)
    pts = [(cx + x*ca + z*sa, cy - sy, cz - x*sa + z*ca) for x, z in ((-sx, -sz), (sx, -sz), (sx, sz), (-sx, sz))]
    return prism(group, mat, pts, (0, 2*sy, 0), bevel)

def strip(group, mat, pts, w, h=None):
    """брусок прямоугольного сечения вдоль ломаной (канты, неон)"""
    h = h or w; pts = [Vector(p) for p in pts]; v = []; f = []
    for i, p in enumerate(pts):
        d = (pts[min(i+1, len(pts)-1)] - pts[max(i-1, 0)]).normalized()
        ref = Vector((0, 1, 0)) if abs(d.y) < .9 else Vector((1, 0, 0))
        a = d.cross(ref).normalized(); b = a.cross(d).normalized()
        v += [p + a*w/2 + b*h/2, p - a*w/2 + b*h/2, p - a*w/2 - b*h/2, p + a*w/2 - b*h/2]
    for i in range(len(pts)-1):
        for k in range(4):
            f.append([i*4+k, i*4+(k+1) % 4, (i+1)*4+(k+1) % 4, (i+1)*4+k])
    f += [[0, 3, 2, 1], [(len(pts)-1)*4+k for k in range(4)]]
    return obj(group, mat, v, f, min(w, h)*.25)

def lathe(group, mat, prof, c, n=32, caps=(False, False)):
    """тело вращения вокруг оси z: prof — [(z, r)]"""
    cx, cy = c; v = []; f = []
    prof = [(z, r*RK) for z, r in prof]
    for z, r in prof:
        v += [Vector((cx + r*math.cos(2*math.pi*k/n), cy + r*math.sin(2*math.pi*k/n), z)) for k in range(n)]
    for i in range(len(prof)-1):
        for k in range(n):
            f.append([i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k])
    if caps[0]: f.append(list(range(n))[::-1])
    if caps[1]: f.append([(len(prof)-1)*n+k for k in range(n)])
    return obj(group, mat, v, f)

# ── фюзеляж: лофт по сечениям (z, полуширина, верх, низ) ──
SEC = [(-1.78, .015, .000, -.015), (-1.50, .085, .050, -.060), (-1.05, .160, .105, -.110), (-.55, .225, .160, -.145),
       (.05, .275, .200, -.165), (.55, .300, .215, -.170), (.90, .285, .175, -.170), (1.04, .255, .130, -.160)]
def ring(z, w, t, b):
    half = [(0, t), (w*.34, t*.97), (w*.72, t*.62), (w, t*.10), (w*.94, b*.45), (w*.55, b)]
    pts = half + [(0, b)] + [(-x, y) for x, y in half[:0:-1]]
    return [Vector((x, y, z)) for x, y in pts]
rings = [ring(*s) for s in SEC]; N = len(rings[0])
def loft(mat, segs):
    v = [p for r in rings for p in r]; f = []
    for i in range(len(rings)-1):
        for k in segs:
            f.append([i*N+k, i*N+(k+1) % N, (i+1)*N+(k+1) % N, (i+1)*N+k])
    o = obj('c', mat, v, f); return o
loft('paint', [0, N-1])                    # фиолетовый хребет
loft('hull', [1, 2, N-2, N-3])             # стальные борта
loft('dark', [3, 4, 5, 6, N-4])            # брюхо
obj('c', 'dark', rings[-1], [list(range(N))])
for s in (-1, 1):
    def edge(i, lift=.008, idx=(1,)):
        r = SEC[i]; p = rings[i][idx[0] if s > 0 else N-idx[0]]; return (p.x, p.y + lift, p.z)
    strip('c', 'trim', [edge(i) for i in range(1, 8)], .022, .016)
    strip('c', 'trim', [edge(i, 0, (3,)) for i in range(2, 8)], .030, .026)
    strip('c', 'neon', [edge(i, -.035, (3,)) for i in range(2, 5)], .016, .014)

# панельные швы на бортах и розовые полосы на носу
for s in (-1, 1):
    for i in (2, 3, 4, 5):
        r = SEC[i]; pts = rings[i]
        seq = [pts[k if s > 0 else (N-k) % N] for k in (1, 2, 3, 4)]
        strip('c', 'dark', [(p.x*1.012, p.y*1.012, p.z) for p in seq], .010, .010)
    strip('c', 'neon2', [(rings[i][2 if s > 0 else N-2].x*1.02, rings[i][2 if s > 0 else N-2].y + .006, rings[i][2].z) for i in (1, 2, 3)], .014, .012)

# ── кабина: вытянутый купол с позолоченной рамой ──
def dome(mat, zc, rz, rx, ry, y0, n=28, m=9):
    v = []; f = []
    for j in range(m):
        a = j/m*math.pi/2
        for k in range(n):
            t = 2*math.pi*k/n
            x = rx*math.cos(a)*math.cos(t); z = math.sin(t)*math.cos(a)
            v.append(Vector((x, y0 + ry*math.sin(a), zc + rz*z*(1.0 if z > 0 else 1.35))))
    top = len(v); v.append(Vector((0, y0 + ry, zc)))
    for j in range(m-1):
        for k in range(n):
            f.append([j*n+k, j*n+(k+1) % n, (j+1)*n+(k+1) % n, (j+1)*n+k])
    for k in range(n): f.append([(m-1)*n+k, (m-1)*n+(k+1) % n, top])
    obj('c', mat, v, f); return v, n
v, n = dome('glass', -.30, .44, .185, .265, .145)
base = [v[k] for k in range(n)]
strip('c', 'trim', [(p.x*1.04, p.y + .008, p.z) for p in base + base[:1]], .030, .024)
strip('c', 'trim', [(0, .145 + .268*math.sin(a), -.30 + .44*math.cos(a)) for a in (math.pi/2, 1.2, .85, .5, .1)], .020, .014)
for zz, hw, hh in ((-.12, .176, .248),):
    strip('c', 'trim', [(hw*math.cos(a), .145 + hh*math.sin(a), zz) for a in [math.pi*i/12 for i in range(13)]], .020, .016)
for zz, hw, hh in ((-.52, .158, .228), (-.82, .112, .152)):
    strip('c', 'ring', [(hw*math.cos(a), .143 + hh*math.sin(a), zz) for a in [math.pi*i/12 for i in range(13)]], .016, .012)
# спинной обтекатель за кабиной
prism('c', 'paint', [(-.115, .17, .08), (.115, .17, .08), (.085, .20, .98), (-.085, .20, .98)], (0, .085, 0), .03, 2)
prism('c', 'hull', [(-.06, .25, .16), (.06, .25, .16), (.05, .25, .80), (-.05, .25, .80)], (0, .035, 0), .012)
# золотой «воротник» перед кормой
for s in (-1, 1):
    strip('c', 'trim', [(0, .322, .66), (s*.10, .292, .56), (s*.17, .245, .34), (s*.205, .21, .12)], .045, .030)
    strip('c', 'trim', [(s*.085, .29, .80), (s*.15, .235, .98), (s*.26, .135, 1.055)], .050, .034)

# ── кормовой блок: шестигранник в золотой раме, центральный фонарь и жалюзи ──
HX = [(-.16, .150), (.16, .150), (.285, .045), (.205, -.170), (.105, -.215), (-.105, -.215), (-.205, -.170), (-.285, .045)]
prism('c', 'hull', [(x, y, 1.00) for x, y in HX], (0, 0, .11), .018, 2)
strip('c', 'trim', [(x, y, 1.112) for x, y in HX + HX[:1]], .036, .034)
prism('c', 'ring', [(x, y, 1.11) for x, y in [(-.095, .095), (.095, .095), (.065, -.185), (-.065, -.185)]], (0, 0, .035), .012)
prism('c', 'neon', [(x, y, 1.145) for x, y in [(-.050, .050), (.050, .050), (.025, -.135), (-.025, -.135)]], (0, 0, .014), .006)
strip('c', 'hull', [(x, y, 1.155) for x, y in [(-.082, .082), (.082, .082), (.052, -.170), (-.052, -.170), (-.082, .082)]], .022, .018)
for s in (-1, 1):
    prism('c', 'dark', [(s*x, y, 1.11) for x, y in [(.115, .050), (.225, .035), (.175, -.145), (.095, -.160)]], (0, 0, .018), .004)
    for i in range(5):
        y = .018 - i*.035; x1 = .208 - i*.010
        box('c', 'neon', (s*(x1 + .118)/2, y, 1.133), (x1 - .120, .014, .012), .003)

# ── мотогондолы (пара) ──
X, Y = .485, -.005
RK = 1.10          # радиальный масштаб гондол
lathe('m', 'dark', [(-.34, .085), (-.20, .060)], (X, Y), caps=(False, True))
# прямоугольный воздухозаборник перед гондолой: короб, тёмное окно, рама и жалюзи
def rect(z, w, h): return [(X - w, Y - h*.8, z), (X + w, Y - h*.8, z), (X + w, Y + h, z), (X - w, Y + h, z)]
prism('m', 'hull', rect(-.46, .125, .112), (0, 0, .30), .028, 2)
prism('m', 'dark', rect(-.475, .090, .080), (0, 0, .02), .006)
strip('m', 'trim', rect(-.468, .112, .100) + rect(-.468, .112, .100)[:1], .024, .024)
for j in range(3):
    strip('m', 'ring', [(X - .085, Y - .035 + j*.040, -.48), (X + .085, Y - .035 + j*.040, -.48)], .010)
box('m', 'neon', (X + .128, Y + .01, -.31), (.008, .030, .17), .002)
lathe('m', 'hull', [(-.31, .118), (-.12, .142), (.20, .155), (.62, .158), (.74, .150), (.78, .136)], (X, Y))
lathe('m', 'trim', [(.20, .158), (.215, .166), (.265, .166), (.28, .158)], (X, Y))
# ребристый венец сопла
z = .76; prof = [(z, .135)]
for i in range(4):
    prof += [(z + .012, .176), (z + .062, .178), (z + .074, .148), (z + .090, .148)]; z += .090
lathe('m', 'ring', prof, (X, Y), 36)
lathe('m', 'trim', [(1.12, .150), (1.14, .190), (1.20, .186), (1.22, .160)], (X, Y), 36)
lathe('m', 'ring', [(1.22, .160), (1.30, .148), (1.30, .122), (1.18, .100)], (X, Y), 36)
lathe('m', 'glow', [(1.232, .072), (1.245, .001)], (X, Y), 36)
lathe('m', 'amber', [(1.215, .122), (1.232, .072)], (X, Y), 36)
for k in range(14):      # лопатки внутри сопла
    a = 2*math.pi*k/14
    strip('m', 'ring', [(X + .112*math.cos(a), Y + .112*math.sin(a), 1.26), (X + .070*math.cos(a), Y + .070*math.sin(a), 1.25)], .012)
# накладки и огни сверху гондолы
prism('m', 'paint', [(X - .085, .12, -.05), (X + .085, .12, -.05), (X + .095, .12, .62), (X - .095, .12, .62)], (0, .062, 0), .022, 2)
box('m', 'trim', (X, .192, .50), (.11, .022, .17), .006)
box('m', 'amber', (X, .206, .52), (.070, .014, .095), .003)
box('m', 'ring', (X, .188, .23), (.105, .018, .14), .005)
box('m', 'neon', (X, .200, .23), (.065, .012, .085), .003)
strip('m', 'trim', [(X - .095, .178, -.06), (X - .105, .178, .63)], .016)
strip('m', 'trim', [(X + .095, .178, -.06), (X + .105, .178, .63)], .016)
strip('m', 'neon', [(X + .158, .0, .34), (X + .160, .0, .66)], .012, .028)
prism('m', 'hull', [(.26, -.02, -.20), (.36, -.02, -.28), (.36, -.02, .80), (.26, -.02, .86)], (0, .06, 0), .015)   # перемычка к корпусу

# ── крыло (для +x; в игре зеркалится и складывается) ──
W = [(.56, -.02, -.50), (.80, -.02, -.06), (1.06, -.015, .44), (1.09, -.015, .80), (.90, -.02, .78), (.56, -.02, .74)]
prism('w', 'hull', W, (0, .055, 0), .016, 2)
prism('w', 'paint', [(.62, .034, -.24), (.99, .034, .42), (1.01, .034, .66), (.62, .034, .56)], (0, .016, 0), .008)
prism('w', 'hull', [(.66, .050, .02), (.88, .050, .40), (.88, .050, .50), (.66, .050, .44)], (0, .012, 0), .006)
strip('w', 'trim', [(.565, .012, -.50), (.805, .012, -.06), (1.065, .015, .44)], .040, .046)
strip('w', 'neon', [(.66, .058, -.19), (.93, .058, .29)], .030, .014)
strip('w', 'trim', [(.58, .010, .752), (.90, .010, .792), (1.07, .013, .808)], .030, .040)
box('w', 'neon2', (.775, .012, .786), (.27, .026, .022), .006, -.12)
box('w', 'ring', (.775, .012, .776), (.31, .046, .020), .006, -.12)
for x, z in ((.70, .66), (.84, .68)):
    box('w', 'dark', (x, .037, z), (.095, .010, .045), .002)
for x0, z0, x1, z1 in ((.60, .08, .93, .42), (.60, .36, .99, .60), (.78, -.02, .78, .74)):
    strip('w', 'dark', [(x0, .052, z0), (x1, .052, z1)], .009, .008)
# концевой киль
F = [(1.075, -.070, .46), (1.085, .225, .70), (1.095, .235, .84), (1.095, .010, .86), (1.085, -.085, .74)]
prism('w', 'paint', F, (.038, 0, 0), .010)
strip('w', 'neon2', [(1.094, -.055, .455), (1.104, .230, .695), (1.114, .245, .835)], .024, .024)
strip('w', 'trim', [(1.104, -.080, .50), (1.110, -.092, .74), (1.116, .000, .86)], .022, .022)

# ── скошенные хвостовые кили (пара) ──
FIN = [(.175, .150, .16), (.375, .475, .66), (.400, .490, .84), (.300, .190, 1.02)]
prism('m', 'hull', FIN, (.045, -.020, 0), .012, 2)
inner = [(x - .006, y + .001, z) for x, y, z in [(.205, .190, .34), (.350, .430, .70), (.362, .436, .80), (.285, .215, .90)]]
prism('m', 'paint', inner, (-.008, .004, 0), .002)
strip('m', 'neon2', [(.182, .175, .185), (.375, .486, .665), (.397, .500, .815)], .030, .026)
strip('m', 'trim', [(.190, .150, .20), (.270, .165, .66), (.315, .195, 1.01)], .034, .034)
strip('m', 'trim', [(.403, .470, .845), (.305, .190, 1.025)], .020, .020)

# ── треугольные канарды на носу ──
prism('m', 'paint', [(.10, -.03, -1.30), (.34, -.03, -.98), (.34, -.03, -.90), (.14, -.03, -.92)], (0, .022, 0), .006)
strip('m', 'neon2', [(.10, -.018, -1.30), (.34, -.018, -.98)], .016)

# ── сборка: треугольники, нормали, запечённая окклюзия ──
dg = bpy.context.evaluated_depsgraph_get()
meshes = []
for group, mat, o in OBJS:
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
    me.set_sharp_from_angle(angle=math.radians(38))
    for p in me.polygons: p.use_smooth = True
    me.calc_loop_triangles()
    normals = [Vector(cn.vector) for cn in me.corner_normals]
    meshes.append((group, mat, me, normals))

allv = []; allf = []
for group, mat, me, _ in meshes:
    for sx in ((1,) if group == 'c' else (1, -1)):
        base_i = len(allv)
        allv += [Vector((v.co.x*sx, v.co.y, v.co.z)) for v in me.vertices]
        allf += [[base_i + i for i in t.vertices] for t in me.loop_triangles]
bvh = BVHTree.FromPolygons(allv, allf)
random.seed(7)
DIRS = []
while len(DIRS) < 40:
    d = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1)))
    if .05 < d.length <= 1: DIRS.append(d.normalized())
AOC = {}
def ao(p, n):
    key = (round(p.x, 3), round(p.y, 3), round(p.z, 3), round(n.x, 1), round(n.y, 1), round(n.z, 1))
    if key not in AOC:
        hit = tot = 0.0
        o = p + n*.006
        for d in DIRS:
            c = d.dot(n)
            if c < 0: d = -d; c = -c
            tot += c
            loc, _, _, dist = bvh.ray_cast(o, d, .42)
            if loc is not None: hit += c*(1 - dist/.42*.6)
        sky = .80 + .20*max(0.0, min(1.0, (n.y + .6)/1.4))
        AOC[key] = max(.30, (1 - 1.05*hit/tot))*sky
    return AOC[key]

batches = {}
for group, mat, me, normals in meshes:
    b = batches.setdefault((group, mat), {'map': {}, 'p': [], 'n': [], 'a': [], 'i': []})
    for t in me.loop_triangles:
        for li, vi in zip(t.loops, t.vertices):
            p = me.vertices[vi].co; n = normals[li]
            key = (tuple(int(round(c*8000)) for c in p), tuple(int(round(c*127)) for c in n))
            if key not in b['map']:
                b['map'][key] = len(b['p']); b['p'].append(key[0]); b['n'].append(key[1]); b['a'].append(int(round(255*ao(p, n))))
            b['i'].append(b['map'][key])

blob = bytearray(); head = []
def put(data):
    if len(blob) % 2: blob.append(0)
    off = len(blob); blob.extend(data); return off
tris = 0
for (group, mat), b in sorted(batches.items()):
    nv, ni = len(b['p']), len(b['i']); assert nv < 65536
    head.append([group, mat, nv, ni,
                 put(struct.pack('<%dh' % (nv*3), *[c for p in b['p'] for c in p])),
                 put(struct.pack('<%db' % (nv*3), *[c for p in b['n'] for c in p])),
                 put(bytes(b['a'])),
                 put(struct.pack('<%dH' % ni, *b['i']))])
    tris += ni//3*(1 if group == 'c' else 2)
js = '/*ship:begin*/const SHIP_MESH={h:%s,d:"%s"};/*ship:end*/' % (json.dumps(head, separators=(',', ':')), base64.b64encode(bytes(blob)).decode())
p = ROOT/'index.html'; s = p.read_text()
a, z_ = s.index('/*ship:begin*/'), s.index('/*ship:end*/') + len('/*ship:end*/')
p.write_text(s[:a] + js + s[z_:])
print('batches', len(head), 'triangles', tris, 'data KB', len(js)//1024)
