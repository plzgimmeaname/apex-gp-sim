"""
One approximate car on LibreCorsa's generic rig (docs/PORTING-CARS.md, "Expected GLB rig"), modelled from code:

    APEX_CAR=<id> [APEX_TEAM=<2007 team>] blender -b --factory-startup -P scripts/cars/approx/approx_car.py -- <out.glb>

CAR (root, carrying the measurements in glTF extras) > BODY, WHEEL_LF/RF/LR/RR (hub pivots) > _RIM and _TYRE. Metres, +X to
the car's left, +Y up, +Z forward, the lowest tyre point at y = 0. Low-poly stand-ins, our own work, not anyone's model.
"""
import json
import math
import os
import struct
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import specs

CID = os.environ['APEX_CAR']
S = dict(specs.C[CID])
TEAM = os.environ.get('APEX_TEAM')
if TEAM:
    S['paint'], S['accent'] = specs.TEAMS_2007[TEAM]
LIV = os.environ.get('APEX_LIVERY')  # a livery of specs.L[car] (default: the car's first)
LV = None
if CID in specs.L:
    LV = next(r for r in specs.L[CID] if r['id'] == (LIV or specs.L[CID][0]['id']))
    S['paint'], S['accent'] = LV['paint'], LV['accent']
OUT = sys.argv[sys.argv.index('--') + 1]


def hexrgb(h):
    h = h.lstrip('#')
    return tuple(((int(h[i:i + 2], 16) / 255.0) ** 2.2) for i in (0, 2, 4))


MATS = {}
def mat(name, hexc, rough=0.5, metal=0.0):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    for ident, v in (('Base Color', (*hexrgb(hexc), 1.0)), ('Roughness', rough), ('Metallic', metal)):
        next(s for s in b.inputs if s.identifier == ident).default_value = v
    MATS[name] = m
    return m


class Mesh:
    """Triangles/quads in glTF space (x left, y up, z forward) grouped by material name"""
    def __init__(self): self.v, self.f, self.m = [], [], []
    def add(self, verts, faces, matname):
        o = len(self.v); self.v += [tuple(p) for p in verts]
        for f in faces: self.f.append(tuple(i + o for i in f)); self.m.append(matname)


def ring(hw, yb, yt, power, n=16, xc=0.0):
    """A superellipse cross-section: n points, x across, y up"""
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    c, s = np.cos(a), np.sin(a)
    x = hw * np.sign(c) * np.abs(c) ** (2 / power) + xc
    ym, hh = (yb + yt) / 2, (yt - yb) / 2
    y = ym + hh * np.sign(s) * np.abs(s) ** (2 / power)
    return np.column_stack([x, y])


def loft(m, secs, matname, n=32, power=2.6):
    """secs: (z, hw, ybottom, ytop[, xc]) from front to back; capped"""
    rings = []
    for sc in secs:
        z, hw, yb, yt = sc[:4]
        r = ring(max(hw, 0.01), yb, max(yt, yb + 0.02), power, n, sc[4] if len(sc) > 4 else 0.0)
        rings.append([(x, y, z) for x, y in r])
    verts = [p for r in rings for p in r]
    faces = []
    for k in range(len(secs) - 1):
        for i in range(n):
            j = (i + 1) % n
            faces.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
    for k, rev in ((0, True), (len(secs) - 1, False)):
        c = len(verts); verts.append((np.mean([p[0] for p in rings[k]]), np.mean([p[1] for p in rings[k]]), secs[k][0]))
        for i in range(n):
            j = (i + 1) % n
            faces.append((c, k * n + j, k * n + i) if rev else (c, k * n + i, k * n + j))
    m.add(verts, faces, matname)


def box(m, x0, x1, y0, y1, z0, z1, matname):
    v = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    m.add(v, f, matname)


def lathe(m, prof, matname, n=28):
    """prof: (radius, x) points about the X axis (the axle), centred on 0"""
    verts, faces = [], []
    for r, x in prof:
        for i in range(n):
            a = 2 * math.pi * i / n
            verts.append((x, r * math.cos(a), r * math.sin(a)))
    k = len(prof)
    for p in range(k - 1):
        for i in range(n):
            j = (i + 1) % n
            faces.append((p * n + i, p * n + j, (p + 1) * n + j, (p + 1) * n + i))
    m.add(verts, faces, matname)


wb, kind = S['wb'], S['kind']
zf = 0.46 * wb if kind != 'open' else 0.42 * wb  # front axle z; the rear axle sits wb behind it
zr = zf - wb
rF, rR, hF, hR = S['rf'], S['rr'], S['hf'], S['hr']
xF, xR = S['tf'] / 2, S['tr'] / 2
L, W, H = S['L'], S['W'], S['H']
zfront = zf + (L - wb) * 0.42
zrear = zfront - L
body = Mesh()
PAINT, ACC, GLASS, CARB = 'EXT_PAINT_PRIMARY', 'EXT_PAINT_SECONDARY', 'EXT_glass', 'EXT_carbon'
mat(PAINT, S['paint'], 0.35, 0.0); mat(ACC, S['accent'], 0.4); mat(GLASS, '#1a2630', 0.08)
mat(CARB, '#101012', 0.5); mat('EXT_RIM', '#9aa0a8', 0.3, 0.8); mat('EXT_TYRE', '#161616', 0.9); mat('INT_cockpit', '#15161a', 0.8)
mat('EXT_clearled_security', '#f4f4f0', 0.2)

if kind == 'open':
    hw = 0.30
    loft(body, [(zfront - .05, .05, .12, .22), (zfront - .9, .16, .1, .34), (zf - .2, .24, .08, .48), (zf - .9, .30, .08, .6), (zr + .6, .26, .1, .58),
                (zr - .3, .12, .12, .38), (zrear + .1, .05, .16, .3)], PAINT, power=2.4)
    loft(body, [(zf - 1.0, .45, .1, .30), (zf - 1.6, .5, .1, .44), (zr + 1.0, .46, .1, .36), (zr + .2, .3, .12, .24)], PAINT, power=2.4)  # sidepods
    loft(body, [(zf - 1.7, .09, .55, .96 * H / .96), (zf - 2.2, .1, .5, .92), (zr + .6, .05, .3, .52)], ACC, power=2.2)  # airbox
    box(body, -(W / 2 - .12), W / 2 - .12, .08, .14, zfront - .25, zfront + .05, ACC)  # front wing
    box(body, -(W / 2 - .1), W / 2 - .1, .86, .92, zrear + .2, zrear + .6, ACC)  # rear wing
    for sg in (-1, 1):
        box(body, sg * (W / 2 - .1) - .02, sg * (W / 2 - .1) + .02, .05, .95, zrear + .2, zrear + .6, CARB)
        box(body, sg * (W / 2 - .12) - .02, sg * (W / 2 - .12) + .02, .05, .3, zfront - .25, zfront + .05, CARB)
    box(body, -.08, .08, .0, .86, zrear + .3, zrear + .5, CARB)
    eye = (0.74, zf - 1.15)
elif kind == 'proto':
    d = H * .62
    loft(body, [(zfront, .5, .12, .3), (zfront - .5, W * .46, .1, d * .8), (zf, W * .5 - .02, .1, d), (zf - 1.0, W * .5 - .03, .1, d * 1.02),
                (zr, W * .5 - .02, .1, d), (zrear + .5, W * .44, .12, d * .95), (zrear, W * .3, .2, d * .85)], PAINT, power=3.0)
    loft(body, [(zf - .9, .32, d - .05, H * .86), (zf - 1.5, .4, d - .05, H), (zr + .6, .36, d - .05, H * .92), (zr, .2, d - .05, d + .1)], GLASS, power=2.4)
    loft(body, [(zr + .5, .02, d, H * 1.05), (zrear + .2, .02, d, H * 1.1)], ACC)
    box(body, -(W / 2 - .15), W / 2 - .15, H * 1.02, H * 1.08, zrear + .05, zrear + .55, ACC)  # rear wing
    for sg in (-1, 1): box(body, sg * W * .25 - .02, sg * W * .25 + .02, d * .9, H * 1.05, zrear + .2, zrear + .3, CARB)
    box(body, -(W / 2 - .05), W / 2 - .05, .1, .15, zfront - .2, zfront + .05, CARB)  # splitter
    eye = (H * .72, zf - 1.1)
else:  # gt, coupe, wedge, classic
    deck = S['deck'] * H
    nose = {'wedge': .55, 'gt': .7}.get(kind, .8)
    c0, c1 = S['c0'], S['c1']
    # the lower body: front to back, nose lower for wedges and GTs
    secs = [(zfront, W * .30, .16, .18 + deck * .25), (zfront - .12, W * .46, .12, deck * nose), (zfront - .55, W * .5, .1, deck * (nose + .12)),
            (zfront - L * .3, W * .5, .1, deck), (zfront - L * .75, W * .5, .1, deck * 1.02), (zrear + .25, W * .47, .12, deck * 1.0),
            (zrear, W * .36, .16, deck * .9)]
    loft(body, secs, PAINT, power=3.2)
    za, zb = zfront - L * c0, zfront - L * c1
    loft(body, [(za, W * .34, deck - .06, deck + .04), (za - .5, W * .38, deck - .06, H * .98), (zb + .4, W * .36, deck - .06, H * .98), (zb, W * .38, deck - .06, deck + (H - deck) * .3)],
         GLASS, power=2.6)
    loft(body, [(za - .3, W * .39, H * .93, H), (zb + .35, W * .37, H * .93, H)], PAINT, power=3.0)  # roof
    if kind == 'gt':
        box(body, -(W / 2 - .08), W / 2 - .08, H * .98, H * 1.03, zrear + .05, zrear + .5, ACC)
        for sg in (-1, 1): box(body, sg * W * .3 - .02, sg * W * .3 + .02, deck * .9, H * 1.0, zrear + .2, zrear + .3, CARB)
        box(body, -(W / 2 - .05), W / 2 - .05, .08, .14, zfront - .15, zfront + .02, CARB)
    for sg in (-1, 1):  # head and tail lights
        box(body, sg * W * .3 - .12, sg * W * .3 + .12, deck * .6, deck * .72, zfront - .06, zfront - .01, 'EXT_clearled_security')
    eye = (H * .78, za - .55)

# the livery: face colours by position on the body, then a race-number plate on each side
if LV:
    TRI = 'EXT_PAINT_ACCENT'
    mat(TRI, LV['third'], 0.4); mat('EXT_PLATE', '#f4f4f0', 0.5); mat('EXT_DIGIT', '#101012', 0.6)
    pats = LV['pat'].split('+')
    V = np.array(body.v)
    cen = np.array([0.0, H * 0.4, (zfront + zrear) / 2])
    for k, (f, mn) in enumerate(zip(body.f, body.m)):
        if mn != PAINT: continue
        q = V[list(f)]
        c = q.mean(0)
        nrm = np.cross(q[1] - q[0], q[2] - q[0])
        nrm = nrm / (np.linalg.norm(nrm) + 1e-9)
        if np.dot(nrm, c - cen) < 0: nrm = -nrm
        x, y, z = c
        inside = zrear + 0.2 < z < zfront - 0.1
        new = mn
        if 'stripe' in pats and inside and nrm[1] > 0.3:
            if abs(x) < W * 0.075: new = ACC
            elif abs(x) < W * 0.14: new = TRI
        if 'side' in pats and inside and abs(nrm[0]) > 0.7 and H * 0.3 < y < H * 0.46: new = ACC
        if 'duo' in pats and y < H * 0.34 and abs(nrm[1]) < 0.8 and inside: new = ACC
        if 'nose' in pats and z > zfront - 0.17 * L and mn == PAINT: new = ACC
        if 'roof' in pats and nrm[1] > 0.55 and y > H * 0.9: new = ACC
        body.m[k] = new
    # where the flank is, for the plates: the widest the body gets near a height and a place along it
    if kind == 'open':
        zc, yc, pr = zf - 1.35, 0.2, 0.16
    elif kind == 'proto':
        zc, yc, pr = zf - 1.35, d * 0.5, 0.2
    else:
        zc, yc, pr = (za + zb) / 2 + 0.2, S['deck'] * H * 0.5, 0.23
    near = V[(np.abs(V[:, 2] - zc) < 1.3) & (np.abs(V[:, 1] - yc) < 0.2)]
    xs = float(np.abs(near[:, 0]).max()) if len(near) else W * 0.45
    SEG = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg'}
    num = str(LV['num'])
    dh, dw, st = pr * 1.15, pr * 0.62, pr * 0.16
    total = len(num) * dw + (len(num) - 1) * st
    for side in (1, -1):  # +1: the car's left (x > 0)
        xo = side * (xs + 0.004)
        # the plate: a disc about the X axis
        a = np.linspace(0, 2 * np.pi, 20, endpoint=False)
        ring_pts = [(xo + side * 0.012 * j, yc + pr * np.sin(t), zc + pr * np.cos(t)) for j in (0, 1) for t in a]
        faces = [(i, (i + 1) % 20, 20 + (i + 1) % 20, 20 + i) for i in range(20)] + [tuple(range(20, 40))]
        body.add(ring_pts, faces, 'EXT_PLATE')
        sgn = -1 if side > 0 else 1  # reading left to right runs toward -z on the left side
        for di, ch in enumerate(num):
            u0 = di * (dw + st) - total / 2
            def seg(u, v, du, dv):
                za_, zb_ = zc + sgn * (u0 + u), zc + sgn * (u0 + u + du)
                box(body, min(xo + side * 0.012, xo + side * 0.02), max(xo + side * 0.012, xo + side * 0.02), yc - dh / 2 + v, yc - dh / 2 + v + dv,
                    min(za_, zb_), max(za_, zb_), 'EXT_DIGIT')
            for g_ in SEG[ch]:
                if g_ == 'a': seg(0, dh - st, dw, st)
                elif g_ == 'd': seg(0, 0, dw, st)
                elif g_ == 'g': seg(0, dh / 2 - st / 2, dw, st)
                elif g_ == 'f': seg(0, dh / 2, st, dh / 2)
                elif g_ == 'b': seg(dw - st, dh / 2, st, dh / 2)
                elif g_ == 'e': seg(0, 0, st, dh / 2)
                elif g_ == 'c': seg(dw - st, 0, st, dh / 2)

# the wheels: a lathe about the axle, rim and tyre apart
def wheel_meshes(r, hw):
    rim, tyre = Mesh(), Mesh()
    lathe(tyre, [(r * .66, -hw), (r * .9, -hw * .95), (r * .985, -hw * .6), (r, -hw * .2), (r, hw * .2), (r * .985, hw * .6), (r * .9, hw * .95), (r * .66, hw)], 'EXT_TYRE')
    lathe(rim, [(0.001, -hw * .55), (r * .62, -hw * .55), (r * .66, -hw * .9), (r * .66, hw * .9), (r * .62, hw * .55), (0.001, hw * .55)], 'EXT_RIM')
    lathe(rim, [(r * .3, hw * .56), (r * .3, hw * .66), (r * .08, hw * .66), (0.001, hw * .66)], 'EXT_RIM', n=10)
    return rim, tyre

WH = {'LF': (xF, rF, hF, zf), 'RF': (-xF, rF, hF, zf), 'LR': (xR, rR, hR, zr), 'RR': (-xR, rR, hR, zr)}


def to_blender(p):  # glTF (x left, y up, z forward) -> Blender (x, y, z) with forward -Y
    return (p[0], -p[2], p[1])


def build(me, name, parent=None):
    bm = bpy.data.meshes.new(name)
    names = sorted(set(me.m))
    for nm in names: bm.materials.append(MATS[nm])
    bm.from_pydata([to_blender(p) for p in me.v], [], [tuple(reversed(f)) if False else f for f in me.f])
    bm.update()
    for pol, nm in zip(bm.polygons, me.m): pol.material_index = names.index(nm)
    # faces outward: flip those whose normal points to the mesh centre
    bm.validate()
    ob = bpy.data.objects.new(name, bm)
    bpy.context.scene.collection.objects.link(ob)
    if parent: ob.parent = parent
    return ob


def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e)
    e.location = to_blender(loc)
    if parent: e.parent = parent
    return e

bpy.ops.wm.read_factory_settings(use_empty=True)
for k in list(MATS): MATS.pop(k)
_extra = {}
if LV:
    _extra = {'EXT_PAINT_ACCENT': (LV['third'], .4, 0), 'EXT_PLATE': ('#f4f4f0', .5, 0), 'EXT_DIGIT': ('#101012', .6, 0)}
for nm, (hexc, ro, me) in {**_extra, PAINT: (S['paint'], .35, 0), ACC: (S['accent'], .4, 0), GLASS: ('#1a2630', .08, 0), CARB: ('#101012', .5, 0), 'EXT_RIM': ('#9aa0a8', .3, .8),
                           'EXT_TYRE': ('#161616', .9, 0), 'INT_cockpit': ('#15161a', .8, 0), 'EXT_clearled_security': ('#f4f4f0', .2, 0)}.items():
    mat(nm, hexc, ro, me)
car = empty('CAR')
bo = build(body, 'BODY', car)
for k, (x, r, hw, z) in WH.items():
    piv = empty('WHEEL_' + k, (x, r, z), car)
    rim, tyre = wheel_meshes(r, hw)
    build(rim, f'WHEEL_{k}_RIM', piv); build(tyre, f'WHEEL_{k}_TYRE', piv)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_yup=True, export_apply=True)

# add the measurements to CAR's extras
b = open(OUT, 'rb').read()
jl = struct.unpack('<I', b[12:16])[0]
j = json.loads(b[20:20 + jl])
rest = b[20 + jl:]
H_ = H
ey, ez = eye
ex = {
    'wheelCentres': {'WHEEL_' + k: [round(x, 4), round(r, 4), round(z, 4)] for k, (x, r, hw, z) in WH.items()},
    'tyreRadius': {k: r for k, (x, r, hw, z) in WH.items()},
    'tyreHalfWidth': {k: hw for k, (x, r, hw, z) in WH.items()},
    'wheelbaseM': wb,
    'cameras': {
        'cockpit': {'pos': [0, round(ey, 3), round(ez, 3)], 'pitchDeg': -5, 'fov': 55},
        'tcam': {'pos': [0.08, round(ey + .4, 3), round(ez - .44, 3)], 'pitchDeg': -12, 'fov': 55},
        'dash': {'pos': [0, round(ey, 3), round(ez + .31, 3)], 'pitchDeg': 0, 'fov': 55},
        'bumper': {'pos': [0, round(H_ * .5, 3), round(zfront + .05, 3)], 'pitchDeg': 0, 'fov': 55},
        'nearChase': {'pos': [0, round(H_ + .9, 3), round(zrear - 3.3, 3)], 'pitchDeg': -5, 'fov': 55},
        'farChase': {'pos': [0, round(H_ + 1.6, 3), round(zrear - 4.6, 3)], 'pitchDeg': -5, 'fov': 55},
    },
    'helmet': {'pos': [0, round(ey + .01, 3), round(ez - .05, 3)]},
    'liveryMask': False,
    'source': {'title': S['id'] + ' (approximate model' + (', ' + LV['name'] + ' livery' if LV else '') + ')', 'author': 'Apex GP Sim', 'url': 'https://github.com/plzgimmeaname/apex-gp-sim',
               'license': 'AGPL-3.0-or-later', 'changes': 'Low-poly stand-in generated by scripts/cars/approx/approx_car.py from the car\'s wheelbase, track and tyre sizes.'},
}
for n in j['nodes']:
    if n['name'] == 'CAR':
        n['extras'] = ex
js = json.dumps(j, separators=(',', ':')).encode()
js += b' ' * ((4 - len(js) % 4) % 4)
out = b[:12] + struct.pack('<I', len(js)) + b'JSON' + js + rest
out = out[:8] + struct.pack('<I', len(out)) + out[12:]
open(OUT, 'wb').write(out)
print('car', CID, TEAM or '', 'ok', len(out))
