"""
Backgrounds and environments for the approximate circuits that stand in for Formula 1 venues, called by approx_circuit.py
after the road, kerbs, run-off, grass and barriers are built.

What a venue gets (all procedural, our own geometry; nothing here is traced from a photo, a map or anyone's model):

- a terrain heightfield that follows the road out past the barrier, then rolls away into hills and a ring of mountains
  (snow caps, mesas, dunes: per venue), coloured in bands by height, slope and distance from the road;
- the sea, where the venue has one (Monaco's harbour, the Jeddah Corniche);
- buildings, trees, rocks and a few landmarks, scattered by zone and kept clear of the road;
- race furniture: grandstands on both sides of the start straight, a pit building, corner stands, a start gantry and
  plain colour advertising boards (no logos, names or sponsors).

Every mesh here is named by what it is and none starts with a surface name (Road, Kerb, Runoff, Gravel, Grass, Wall or
PitLane), so build_blender_track.py treats all of it as scenery: drawn, never driven on.
"""
import math

import bpy
import numpy as np


def lin(h):
    h = h.lstrip('#')
    return tuple(((int(h[i:i + 2], 16) / 255.0) ** 2.2) for i in (0, 2, 4))


def smoothstep(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


class Noise:
    """Value noise on a 256 x 256 lattice, 0..1"""
    def __init__(self, seed):
        self.lat = np.random.default_rng(seed).random((256, 256))

    def n(self, x, y, scale):
        u, v = np.asarray(x) / scale, np.asarray(y) / scale
        iu, iv = np.floor(u).astype(int), np.floor(v).astype(int)
        fu, fv = smoothstep(u - iu), smoothstep(v - iv)
        a, b = self.lat[iu & 255, iv & 255], self.lat[(iu + 1) & 255, iv & 255]
        c, d = self.lat[iu & 255, (iv + 1) & 255], self.lat[(iu + 1) & 255, (iv + 1) & 255]
        return (a * (1 - fu) + b * fu) * (1 - fv) + (c * (1 - fu) + d * fu) * fv

    def fbm(self, x, y, scale, octaves=4):
        tot, amp, norm = 0.0, 1.0, 0.0
        for k in range(octaves):
            tot = tot + amp * self.n(x + 17.3 * k, y - 9.1 * k, scale / (2 ** k))
            norm += amp
            amp *= 0.5
        return tot / norm


class Soup:
    """Triangles and quads (Blender space: x, y, z up, counter-clockwise outward) merged by material name"""
    def __init__(self):
        self.v = {}
        self.f = {}

    def add(self, mat, verts, faces):
        vs = self.v.setdefault(mat, [])
        fs = self.f.setdefault(mat, [])
        o = len(vs)
        vs.extend(tuple(map(float, p)) for p in verts)
        fs.extend(tuple(i + o for i in f) for f in faces)

    def box(self, mat, cx, cy, z0, w, d, h, yaw=0.0, roof=None, roof_h=0.0, roof_mat=None):
        """A box w (along the heading) by d (across) by h tall, its bottom open; roof: None (flat), 'gable' or 'hip'"""
        c, s = math.cos(yaw), math.sin(yaw)
        hw, hd = w / 2, d / 2
        pts = [(-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd)]
        v = [(cx + c * x - s * y, cy + s * x + c * y, z) for z in (z0, z0 + h) for x, y in pts]
        self.add(mat, v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)] + ([(4, 5, 6, 7)] if not roof else []))
        if roof:
            rm = roof_mat or mat
            zt = z0 + h
            if roof == 'hip':
                apex = (cx, cy, zt + roof_h)
                v2 = v[4:] + [apex]
                self.add(rm, v2, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)])
            else:  # gable: the ridge runs along the heading
                r0 = (cx + c * -hw - s * 0, cy + s * -hw + c * 0, zt + roof_h)
                r1 = (cx + c * hw, cy + s * hw, zt + roof_h)
                v2 = v[4:] + [r0, r1]
                self.add(rm, v2, [(0, 1, 5, 4), (2, 3, 4, 5), (3, 0, 4), (1, 2, 5)])

    def prism(self, mat, cx, cy, z0, r, h, n=8, top=True, r_top=None):
        rt = r if r_top is None else r_top
        a = np.linspace(0, 2 * np.pi, n, endpoint=False)
        v = [(cx + r * math.cos(t), cy + r * math.sin(t), z0) for t in a] + \
            [(cx + rt * math.cos(t), cy + rt * math.sin(t), z0 + h) for t in a]
        f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        if top:
            f.append(tuple(range(n, 2 * n)))
        self.add(mat, v, f)

    def cone(self, mat, cx, cy, z0, r, h, n=6):
        a = np.linspace(0, 2 * np.pi, n, endpoint=False)
        v = [(cx + r * math.cos(t), cy + r * math.sin(t), z0) for t in a] + [(cx, cy, z0 + h)]
        self.add(mat, v, [(i, (i + 1) % n, n) for i in range(n)])

    def ellipsoid(self, mat, cx, cy, cz, rx, ry, rz, nu=10, nv=6, lower=True):
        verts, faces = [], []
        v0 = 0 if lower else nv // 2
        for j in range(v0, nv + 1):
            phi = -math.pi / 2 + math.pi * j / nv
            for i in range(nu):
                th = 2 * math.pi * i / nu
                verts.append((cx + rx * math.cos(phi) * math.cos(th), cy + ry * math.cos(phi) * math.sin(th), cz + rz * math.sin(phi)))
        rows = nv - v0 + 1
        for j in range(rows - 1):
            for i in range(nu):
                i2 = (i + 1) % nu
                faces.append((j * nu + i, j * nu + i2, (j + 1) * nu + i2, (j + 1) * nu + i))
        self.add(mat, verts, faces)

    def quad(self, mat, pts):
        self.add(mat, pts, [(0, 1, 2, 3)])

    def count(self):
        return sum(len(f) for f in self.f.values())


class Venue:
    def __init__(self, cid, env, g):
        """g: the circuit's own arrays and helpers (approx_circuit.py)"""
        self.cid, self.env, self.g = cid, env, g
        self.rng = np.random.default_rng(sum(map(ord, cid)) * 7 + 3)
        self.noise = Noise(sum(map(ord, cid)) + 11)
        self.soup = Soup()
        self.keepout = []  # (x, y, r): furniture the scatter must leave clear
        self.mats = {}
        P = g['P']
        self.lo, self.hi = P.min(0), P.max(0)
        self.ctr = (self.lo + self.hi) / 2
        self.hx = float(np.max(self.hi - self.lo)) / 2
        step = max(1, int(round(8.0 / g['DS'])))
        self.sub = np.arange(0, g['N'], step)
        self.SP, self.SZ = P[self.sub], g['ZC'][self.sub]
        self.zmean = float(g['ZC'].mean())
        self.sea = env.get('sea')
        if self.sea:
            a = math.radians(self.sea['angle'])
            self.sdir = np.array([math.cos(a), math.sin(a)])
            proj = (P - self.ctr) @ self.sdir
            k = int(np.argmax(proj))
            self.s0 = float(proj[k]) + self.sea.get('margin', 40.0)
            # the water sits below the road wherever the road runs along the shore, and below all land inland
            near_shore = proj > proj[k] - 250.0
            self.zsea = float(g['ZC'][near_shore].min()) - self.sea.get('drop', 3.0)
        # the barrier's outer face on each side, per sample
        self.wall = {sg: g['sides'][sg][2] + 0.3 for sg in (-1, 1)}

    # ---- materials
    def mat(self, name, hexc, rough=0.9, metal=0.0, emit=None, night=None):
        if name in self.mats:
            return name
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = next(nd for nd in m.node_tree.nodes if nd.type == 'BSDF_PRINCIPLED')
        rgb = lin(hexc)
        vals = [('Base Color', (*rgb, 1.0)), ('Roughness', rough), ('Metallic', metal)]
        if emit:
            vals += [('Emission Color', (*lin(emit), 1.0)), ('Emission Strength', 1.0)]
        for ident, v in vals:
            next(s for s in b.inputs if s.identifier == ident).default_value = v
        m.diffuse_color = (*rgb, 1.0)
        if night is not None:
            m['nightEmissive'] = {'day': 0.0, 'night': float(night)}
        self.mats[name] = m
        return name

    # ---- the field: distance to the road, the road's height there, the side's barrier
    def field(self, pts):
        g = self.g
        pts = np.asarray(pts, float)
        n = len(pts)
        d = np.empty(n); zs = np.empty(n); idx = np.empty(n, int)
        for a in range(0, n, 3000):
            q = pts[a:a + 3000]
            D = np.hypot(q[:, None, 0] - self.SP[None, :, 0], q[:, None, 1] - self.SP[None, :, 1])
            j = D.argmin(1)
            dm = D[np.arange(len(q)), j]
            w = np.exp(-(D - dm[:, None]) / 5.0)
            zs[a:a + 3000] = (w * self.SZ[None, :]).sum(1) / w.sum(1)
            d[a:a + 3000] = dm
            idx[a:a + 3000] = self.sub[j]
        rel = pts - g['P'][idx]
        sg = np.where((rel * g['RGT'][idx]).sum(1) >= 0, 1, -1)
        wo = np.where(sg > 0, self.wall[1][idx], self.wall[-1][idx])
        return d, zs, idx, sg, wo

    def far(self, pts):
        """The land away from the road: base level, rolling hills, a ramp inland, the mountain ring"""
        e = self.env
        x, y = pts[:, 0], pts[:, 1]
        rr = np.hypot(x - self.ctr[0], y - self.ctr[1])
        h = np.full(len(pts), self.zmean - 2.0)
        fb = self.noise.fbm(x, y, e.get('hill_scale', 380.0))
        grow = smoothstep((rr - self.hx * 0.5) / 700.0)
        h += e.get('hills', 30.0) * (fb - 0.5) * 2.0 * (0.35 + 0.65 * grow)
        if e.get('ramp'):
            ang, grad, u0, umax = e['ramp']
            dv = np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang))])
            u = (pts - self.ctr) @ dv - self.hx * 0.6
            h += grad * np.clip(u - u0, 0.0, umax)
        mt = e.get('mountains')
        if mt:
            r0 = self.hx + mt.get('r0', 1500.0)
            t = smoothstep((rr - r0) / mt.get('width', 1500.0))
            rid = self.noise.fbm(x + 500, y - 300, mt.get('scale', 900.0), 5)
            if mt.get('mesa'):
                rid = np.clip((rid - 0.45) * mt['mesa'], 0.0, 1.0)
                rid = rid * (0.7 + 0.5 * self.noise.fbm(x, y, 260.0, 3))
            else:
                rid = (1.0 - np.abs(2 * rid - 1.0)) ** 1.3 * 0.9 + 0.25 * rid
            h += mt['amp'] * t * rid + mt.get('base', 0.0) * t
        return h

    def height(self, pts, fld=None):
        e = self.env
        d, zs, idx, sg, wo = fld if fld is not None else self.field(pts)
        loc = zs - 0.7 - np.where(d > wo, 0.05 * (d - wo), 0.0)
        t = smoothstep((d - wo - e.get('near_flat', 25.0)) / e.get('blend', 220.0))
        h = loc * (1 - t) + self.far(pts) * t
        if e.get('lump'):  # small undulation near the road too, away from the barrier
            lump = (self.noise.fbm(pts[:, 0], pts[:, 1], 60.0, 3) - 0.5) * e['lump']
            h = h + lump * smoothstep((d - wo - 6.0) / 30.0)
        if self.sea:
            s = (pts - self.ctr) @ self.sdir
            # land stays above the water, but never rises over the road itself
            h = h + (np.maximum(h, self.zsea + 4.0) - h) * smoothstep((d - wo - 20.0) / 30.0)
            m = smoothstep((s - self.s0) / 28.0)
            h = h * (1 - m) + (self.zsea - 3.0 - 0.02 * np.maximum(s - self.s0 - 28.0, 0.0)) * m
        return h

    # ---- terrain
    def terrain(self):
        e = self.env
        g = self.g
        c_in = max(float(e.get('cell', 12.0)), (2 * self.hx + 500.0) / 175.0)
        reach = self.hx + e.get('terrain_reach', 5200.0)

        def axis(lo, hi):
            a = np.arange(lo - 250.0, hi + 250.0 + c_in, c_in)
            lo_e, hi_e, cur, stp = [a[0]], [a[-1]], c_in, c_in
            while lo_e[-1] > self.ctr[0] - reach and len(lo_e) < 60:
                stp *= 1.2
                lo_e.append(lo_e[-1] - stp)
            stp = c_in
            while hi_e[-1] < self.ctr[0] + reach and len(hi_e) < 60:
                stp *= 1.2
                hi_e.append(hi_e[-1] + stp)
            return np.concatenate([np.array(lo_e[:0:-1]), a, np.array(hi_e[1:])])

        xs = axis(self.lo[0], self.hi[0])
        ys = axis(self.lo[1], self.hi[1])
        X, Y = np.meshgrid(xs, ys, indexing='ij')
        pts = np.column_stack([X.ravel(), Y.ravel()])
        fld = self.field(pts)
        H = self.height(pts, fld).reshape(X.shape)
        D = fld[0].reshape(X.shape)
        self.Hgrid = (xs, ys, H)
        nx, ny = X.shape
        verts = np.column_stack([pts, H.ravel()])
        base = self.zmean
        bands = e['bands']
        cliff = e.get('cliff')
        near = e.get('near')
        patch = e.get('patch')
        faces_by_mat = {}
        for i in range(nx - 1):
            for k in range(ny - 1):
                a, b, c2, d2 = i * ny + k, (i + 1) * ny + k, (i + 1) * ny + k + 1, i * ny + k + 1
                hh = (H[i, k] + H[i + 1, k] + H[i + 1, k + 1] + H[i, k + 1]) / 4
                dd = (D[i, k] + D[i + 1, k] + D[i + 1, k + 1] + D[i, k + 1]) / 4
                sl = max(abs(H[i + 1, k] - H[i, k]) / (xs[i + 1] - xs[i]), abs(H[i, k + 1] - H[i, k]) / (ys[k + 1] - ys[k]))
                if self.sea and hh < self.zsea + 0.6:
                    nm = e['seabed']
                elif near and dd < near[0]:
                    nm = near[1]
                elif cliff and sl > cliff[0]:
                    nm = cliff[1]
                else:
                    rel = hh - base
                    nm = bands[-1][1]
                    for hmax, mn in bands:
                        if rel <= hmax:
                            nm = mn
                            break
                    if patch and sl < 0.25 and dd > patch[3]:
                        if self.noise.fbm((xs[i] + xs[i + 1]) / 2, (ys[k] + ys[k + 1]) / 2, patch[0], 2) > patch[1]:
                            nm = patch[2]
                faces_by_mat.setdefault(nm, []).append((a, b, c2, d2))
        self.terrain_faces = sum(len(v) for v in faces_by_mat.values())
        for nm, fs in faces_by_mat.items():
            self._smooth_mesh('Terrain_' + nm, verts, fs, nm)

    def _smooth_mesh(self, name, verts, faces, matname):
        used = sorted({i for f in faces for i in f})
        remap = {o: n for n, o in enumerate(used)}
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(verts[i]) for i in used], [], [tuple(remap[i] for i in f) for f in faces])
        me.materials.append(bpy.data.materials[matname])
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        me.update()
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)

    def water(self):
        if not self.sea:
            return
        m = self.mat('SeaWater', self.env['sea']['color'], 0.12, 0.0)
        R = self.hx + self.env.get('terrain_reach', 5200.0) + 800.0
        n = np.array([-self.sdir[1], self.sdir[0]])
        a = self.ctr + self.sdir * self.s0
        pts = [a - n * R, a + n * R, a + n * R + self.sdir * R, a - n * R + self.sdir * R]
        self.soup.quad(m, [(p[0], p[1], self.zsea) for p in pts])
        # a quay wall where the land meets the water, on the road's side
        q = self.mat('QuayStone', '#8d8d86', 0.9)
        a0 = self.ctr + self.sdir * (self.s0 + 20.0)
        pts = [a0 - n * R * 0.6, a0 + n * R * 0.6]
        self.soup.box(q, a0[0], a0[1], self.zsea - 1.0, 4.0, R * 1.2, 2.2, yaw=math.atan2(n[1], n[0]) - math.pi / 2)

    # ---- scatter
    def lattice(self, sp, dmax):
        lo, hi = self.lo - dmax, self.hi + dmax
        xs = np.arange(lo[0], hi[0], sp)
        ys = np.arange(lo[1], hi[1], sp)
        X, Y = np.meshgrid(xs, ys, indexing='ij')
        j = self.rng.uniform(-0.38, 0.38, (2,) + X.shape) * sp
        return np.column_stack([(X + j[0]).ravel(), (Y + j[1]).ravel()])

    def place(self, z, extra_r=0.0):
        """Positions for a zone: (x, y, ground height, nearest sample, distance, side) after every filter"""
        g = self.g
        sp = z['sp']
        pts = self.lattice(sp, z['dmax'] + 10)
        # a cheap first cut: the grid of the zone's reach round the circuit's bounding box
        pts = pts[self.rng.random(len(pts)) < z.get('p', 1.0)]
        if z.get('region'):
            pts = pts[z['region'](pts)]
        if z.get('mask'):
            sc, thr = z['mask']
            pts = pts[self.noise.fbm(pts[:, 0], pts[:, 1], sc, 3) > thr]
        if not len(pts):
            return None
        fld = self.field(pts)
        d, zs, idx, sg, wo = fld
        ok = (d - wo >= z['dmin']) & (d - wo <= z['dmax'])
        pts, fld = pts[ok], tuple(a[ok] for a in fld)
        if not len(pts):
            return None
        h = self.height(pts, fld)
        d, zs, idx, sg, wo = fld
        keep = np.ones(len(pts), bool)
        if self.sea:
            keep &= h > self.zsea + z.get('shore', 2.0)
        if z.get('hmin') is not None:
            keep &= h - self.zmean >= z['hmin']
        if z.get('hmax') is not None:
            keep &= h - self.zmean <= z['hmax']
        for kx, ky, kr in self.keepout:
            keep &= np.hypot(pts[:, 0] - kx, pts[:, 1] - ky) > kr + extra_r
        # not on a steep slope: compare with two points 6 m away
        if z.get('slope', 0.5) is not None:
            hx_ = self.height(pts + np.array([6.0, 0.0]))
            hy_ = self.height(pts + np.array([0.0, 6.0]))
            keep &= np.maximum(np.abs(hx_ - h), np.abs(hy_ - h)) / 6.0 < z.get('slope', 0.5)
        sel = np.where(keep)[0]
        cap = z.get('cap')
        if cap and len(sel) > cap:
            sel = self.rng.choice(sel, cap, replace=False)
        if not len(sel):
            return None
        return pts[sel], h[sel], idx[sel], d[sel] - wo[sel], sg[sel]

    def zone_buildings(self, z):
        r = self.place(z, extra_r=z.get('clear', 0.0))
        if r is None:
            return 0
        pts, h, idx, dd, sg = r
        g = self.g
        n = len(pts)
        rng = self.rng
        pal = z['pal']
        w0, w1 = z['w']
        e0, e1 = z['dep']
        h0, h1 = z['h']
        count = 0
        inland = (pts - self.ctr) @ self.sdir if self.sea else np.zeros(n)
        for k in range(n):
            w = rng.uniform(w0, w1)
            dp = rng.uniform(e0, e1)
            hr = rng.uniform(0, 1) ** z.get('hpow', 1.0)
            ht = h0 + (h1 - h0) * hr
            if z.get('hgrad'):
                ht *= 1.0 + z['hgrad'] * min(dd[k] / 300.0, 1.5)
            if z.get('hinland') and self.sea:
                ht *= 1.0 + z['hinland'] * np.clip((self.s0 - inland[k]) / 600.0, 0, 1)
            reach = 0.5 * math.hypot(w, dp)
            if dd[k] - reach < z['dmin'] * 0.6:
                continue
            ang = math.atan2(g['T'][idx[k], 1], g['T'][idx[k], 0]) if z.get('align', True) else rng.uniform(0, 6.28)
            ang += rng.choice([0.0, math.pi / 2]) * (0 if z.get('straight', False) else 1) + rng.normal(0, z.get('yaw', 0.05))
            m = pal[rng.integers(len(pal))]
            roof = z.get('roof', 'flat')
            if roof == 'mixed':
                roof = rng.choice(['flat', 'hip', 'gable'])
            rh = rng.uniform(1.5, 3.5) if roof in ('hip', 'gable') else 0.0
            self.soup.box(m, pts[k, 0], pts[k, 1], h[k] - 2.0, w, dp, ht + 2.0, ang, roof if roof != 'flat' else None, rh,
                          z.get('roof_mat'))
            if roof == 'flat' and z.get('parapet') and ht > 8:
                self.soup.box(z['parapet'], pts[k, 0], pts[k, 1], h[k] + ht, w * 0.55, dp * 0.55, rng.uniform(1.2, 3.0), ang)
            count += 1
        return count

    def zone_trees(self, z):
        r = self.place(z)
        if r is None:
            return 0
        pts, h, idx, dd, sg = r
        rng = self.rng
        st = z['style']
        sizes = z.get('size', (6.0, 14.0))
        for k in range(len(pts)):
            s = rng.uniform(*sizes)
            x, y, zz = pts[k, 0], pts[k, 1], h[k] - 0.3
            if st == 'pine':
                m = z['mat'][rng.integers(len(z['mat']))]
                self.soup.prism(z['trunk'], x, y, zz, 0.25 * s / 8 + 0.1, s * 0.25, 4, top=False)
                for q in range(3):
                    self.soup.cone(m, x, y, zz + s * (0.12 + 0.24 * q), s * (0.38 - 0.08 * q), s * 0.42, 6)
            elif st == 'broad':
                m = z['mat'][rng.integers(len(z['mat']))]
                self.soup.prism(z['trunk'], x, y, zz, 0.22 * s / 8 + 0.1, s * 0.4, 4, top=False)
                self.soup.ellipsoid(m, x, y, zz + s * 0.62, s * 0.36, s * 0.36, s * 0.34, 7, 4)
            elif st == 'palm':
                m = z['mat'][0]
                lean = rng.normal(0, 0.12)
                self.soup.prism(z['trunk'], x, y, zz, 0.2, s, 5, top=False, r_top=0.14)
                for q in range(6):
                    a = q * math.pi / 3 + rng.uniform(0, 1)
                    tip = (x + math.cos(a) * s * 0.34, y + math.sin(a) * s * 0.34, zz + s * 0.98)
                    bse = (x, y, zz + s * 1.04)
                    nrm = (-math.sin(a) * 0.5, math.cos(a) * 0.5)
                    self.soup.add(m, [bse, (tip[0] + nrm[0], tip[1] + nrm[1], tip[2]), (tip[0] - nrm[0], tip[1] - nrm[1], tip[2])], [(0, 1, 2), (0, 2, 1)])
            elif st == 'shrub':
                m = z['mat'][rng.integers(len(z['mat']))]
                self.soup.ellipsoid(m, x, y, zz + s * 0.2, s * 0.5, s * 0.5, s * 0.34, 6, 3)
            elif st == 'rock':
                m = z['mat'][rng.integers(len(z['mat']))]
                self.soup.ellipsoid(m, x, y, zz + s * 0.15, s * rng.uniform(0.5, 1.2), s * rng.uniform(0.5, 1.0), s * rng.uniform(0.4, 0.9), 6, 3)
            elif st == 'cypress':
                m = z['mat'][0]
                self.soup.cone(m, x, y, zz, s * 0.16, s, 5)
        return len(pts)

    # ---- race furniture
    def furniture(self):
        g = self.g
        P, T, RGT, ZC, N = g['P'], g['T'], g['RGT'], g['ZC'], g['N']
        e = self.env
        s0 = g['START_I']
        st_a = self.mat('StandSteel', '#6b7078', 0.6, 0.4)
        seats = [self.mat('SeatA', e.get('seat_a', '#2f4f9c'), 0.8), self.mat('SeatB', e.get('seat_b', '#c2352b'), 0.8),
                 self.mat('SeatC', e.get('seat_c', '#e8e8e4'), 0.8)]
        roof_m = self.mat('StandRoof', '#dcdde0', 0.5, 0.2)
        board_cols = [self.mat(f'Board{i}', c, 0.6) for i, c in enumerate(e.get('board_cols', ['#d8232a', '#f2f2f2', '#1c4bb8', '#f6c800', '#111418', '#00a19a']))]
        pit_m = self.mat('PitBuilding', '#c9ccd1', 0.5, 0.2)
        glass = self.mat('PitGlass', '#27323d', 0.1, 0.5)

        def stand(a, b, sg, off, tiers=3, depth=3.6, tier_h=2.4, canopy=True, step=6):
            for k in range(a, b, step):
                k %= N
                yaw = math.atan2(T[k, 1], T[k, 0])
                g0 = ZC[k] - 0.9
                for t in range(tiers):
                    o = off + t * depth + depth / 2
                    p = P[k] + RGT[k] * sg * o
                    self.soup.box(seats[(k // step + t) % 3], p[0], p[1], g0, step * 1.02, depth, (t + 1) * tier_h, yaw)
                if canopy:
                    o = off + tiers * depth / 2
                    p = P[k] + RGT[k] * sg * o
                    self.soup.box(roof_m, p[0], p[1], g0 + tiers * tier_h + 3.2, step * 1.02, tiers * depth + 1.0, 0.35, yaw)
                    for q in (-1, 1):
                        pp = P[k] + RGT[k] * sg * (off + tiers * depth / 2 + q * tiers * depth / 2.1)
                        if (k // step) % 3 == 0:
                            self.soup.box(st_a, pp[0], pp[1], g0, 0.4, 0.4, tiers * tier_h + 3.4, yaw)
            mid = ((a + b) // 2) % N
            p = P[mid] + RGT[mid] * sg * (off + tiers * depth / 2)
            self.keepout.append((p[0], p[1], max((b - a) * 0.5 * g['DS'], tiers * depth) + 6.0))

        gap = g['GAP']
        for sg in (1, -1):
            wall = g['sides'][sg][2]
            span = range(s0 - 70, s0 + 120, 1)
            off = float(np.max([wall[i % N] for i in span])) + 5.0
            if sg < 0 and g['HAS_PIT']:
                continue  # the pit building stands there
            if min(gap[i % N] for i in span) / 2 > off + 14:
                stand(s0 - 70, s0 + 110, sg, off)
        # a pit building on the left of the straight, behind the pit lane
        if g['HAS_PIT']:
            a, b = g['PIT'][1], g['PIT'][2]
            wall = g['sides'][-1][2]
            off = float(np.max([wall[i % N] for i in range(a, b)])) + 2.0
            for k in range(a, b, 8):
                yaw = math.atan2(T[k, 1], T[k, 0])
                p = P[k] - RGT[k] * (off + 6.0)
                z0 = ZC[k] - 0.9
                self.soup.box(pit_m, p[0], p[1], z0, 8.2, 11.0, 7.0, yaw)
                self.soup.box(glass, p[0] + RGT[k, 0] * 5.6, p[1] + RGT[k, 1] * 5.6, z0 + 3.0, 8.2, 0.15, 2.6, yaw)
                q = P[k] - RGT[k] * (off + 6.0)
                self.soup.box(roof_m, q[0], q[1], z0 + 7.0, 8.2, 12.0, 0.4, yaw)
            mid = (a + b) // 2 % N
            p = P[mid] - RGT[mid] * (off + 6.0)
            self.keepout.append((p[0], p[1], (b - a) * 0.5 * g['DS'] + 14.0))
            # a timing tower at its start-line end
            k = s0 % N
            yaw = math.atan2(T[k, 1], T[k, 0])
            p = P[k] - RGT[k] * (off + 6.0)
            self.soup.box(pit_m, p[0], p[1], ZC[k] - 0.9, 14.0, 12.0, 20.0, yaw)
            self.soup.box(glass, p[0], p[1], ZC[k] + 12.0, 14.2, 12.2, 3.4, yaw)
            self.soup.box(roof_m, p[0], p[1], ZC[k] + 19.0, 15.0, 13.0, 0.5, yaw)
        # the start gantry: two legs behind the barriers, a truss across
        k = s0 % N
        yaw = math.atan2(T[k, 1], T[k, 0])
        for sg in (-1, 1):
            o = float(g['sides'][sg][2][k]) + 0.8
            p = P[k] + RGT[k] * sg * o
            self.soup.box(st_a, p[0], p[1], ZC[k] - 0.8, 0.9, 0.9, 8.4, yaw)
        top = ZC[k] + 7.0
        oL, oR = float(g['sides'][-1][2][k]) + 0.8, float(g['sides'][1][2][k]) + 0.8
        c = P[k] + RGT[k] * (oR - oL) / 2
        self.soup.box(st_a, c[0], c[1], top, 1.6, oL + oR + 0.9, 1.4, yaw)
        self.soup.box(self.mat('GantryLights', '#c9ccd1', 0.4, 0.3, emit='#ff2a2a', night=2.0), c[0], c[1], top - 0.5, 1.0, 5.0, 0.5, yaw)
        self.keepout.append((P[k, 0], P[k, 1], max(oL, oR) + 8.0))
        # corner stands on the outside of the sharpest corners
        if not g['CI']['street']:
            Kw = g['K_WIDE']
            order = np.argsort(-np.abs(Kw))
            chosen = []
            for i in order:
                if len(chosen) >= 4 or abs(Kw[i]) < 1 / 160:
                    break
                if all(min(abs(i - j), N - abs(i - j)) > 500 for j in chosen) and min(abs(i - s0), N - abs(i - s0)) > 500:
                    chosen.append(int(i))
            for i in chosen:
                sg = 1 if Kw[i] > 0 else -1  # a left turn: the outside is the right
                off = float(g['sides'][sg][2][i]) + 6.0
                if gap[i] / 2 > off + 16:
                    stand(i - 45, i + 45, sg, off, tiers=2, canopy=False)
        # plain colour boards behind the barrier on the straights
        K = g['K']
        straight = np.abs(K) < 1 / 700
        for sg in (-1, 1):
            wall = g['sides'][sg][2]
            run = 0
            for i in range(0, N, 12):
                if not straight[i] or (sg < 0 and g['HAS_PIT'] and g['PIT'][0] - 25 < i < g['PIT'][3] + 25):
                    continue
                if any(math.hypot(P[i, 0] - kx, P[i, 1] - ky) < kr for kx, ky, kr in self.keepout):
                    continue
                yaw = math.atan2(T[i, 1], T[i, 0])
                p = P[i] + RGT[i] * sg * (wall[i] + 0.7)
                self.soup.box(board_cols[(i // 12 + (sg > 0)) % len(board_cols)], p[0], p[1], ZC[i] + 0.2, 11.6, 0.12, 1.9, yaw)
                if (i // 12) % 4 == 0:
                    self.soup.box(st_a, p[0], p[1], ZC[i] - 0.6, 0.18, 0.18, 1.2, yaw)

    def build_zones(self):
        cnt = {}
        for z in self.env.get('zones', []):
            kind = z['kind']
            n = self.zone_buildings(z) if kind == 'buildings' else self.zone_trees(z)
            cnt[z.get('name', kind)] = n
        return cnt

    def flush(self):
        """One mesh per material for everything in the soup"""
        for mn, vs in self.soup.v.items():
            if not self.soup.f[mn]:
                continue
            me = bpy.data.meshes.new('Scenery_' + mn)
            me.from_pydata(vs, [], self.soup.f[mn])
            me.materials.append(bpy.data.materials[mn])
            me.update()
            me.validate()
            ob = bpy.data.objects.new('Scenery_' + mn, me)
            bpy.context.scene.collection.objects.link(ob)


def build(cid, env, g):
    v = Venue(cid, env, g)
    for name, hexc, rough in env['materials']:
        v.mat(name, hexc, rough)
    for name, spec in env.get('emissive', {}).items():
        v.mat(name, spec[0], 0.6, emit=spec[1], night=spec[2])
    v.furniture()
    cnt = v.build_zones()
    if env.get('landmarks'):
        env['landmarks'](v)
    v.terrain()
    v.water()
    v.flush()
    return v, cnt
