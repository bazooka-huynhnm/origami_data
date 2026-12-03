"""Tiny 3D helper to illustrate assembled 3D-origami (golden-venture) models.

Each assembled body is an ellipsoid of revolution covered by rows of triangular
units.  Units are drawn as stylised "cups" (rounded pocket with a slit), and the
last unit in a column (nothing inserted into it) shows its two pointed tips.
"""
import math
from core import *


# ------------------------------------------------------------------ vectors
def add(*vs): return [sum(c) for c in zip(*vs)]
def mul(v, s): return [c * s for c in v]
def dot(a, b): return sum(x * y for x, y in zip(a, b))
def cross(a, b): return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
def norm(v):
    l = math.sqrt(dot(v, v)) or 1
    return [c / l for c in v]


class Camera:
    """World: x right, y up, z toward viewer.  yaw spins around y, pitch tilts the top toward viewer."""

    def __init__(self, cx=400, cy=420, scale=250, yaw=0, pitch=0, roll=0):
        self.cx, self.cy, self.s = cx, cy, scale
        cy_, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
        cr, sr = math.cos(math.radians(roll)), math.sin(math.radians(roll))
        self.Ry = [[cy_, 0, sy], [0, 1, 0], [-sy, 0, cy_]]
        self.Rx = [[1, 0, 0], [0, cp, -sp], [0, sp, cp]]
        self.Rz = [[cr, -sr, 0], [sr, cr, 0], [0, 0, 1]]
        self.light = norm([-0.5, 0.7, 0.55])

    @staticmethod
    def _m(M, v): return [dot(M[0], v), dot(M[1], v), dot(M[2], v)]

    def rot(self, v): return self._m(self.Rz, self._m(self.Rx, self._m(self.Ry, v)))

    def proj(self, p):
        q = self.rot(p)
        return (self.cx + self.s * q[0], self.cy - self.s * q[1]), q[2]


# ------------------------------------------------------------------ unit shapes (a across, b toward tips)
BODY = [(-0.95, 0.95), (-1.0, 0.5), (-0.99, 0.0), (-0.9, -0.45), (-0.7, -0.78), (-0.4, -0.96), (0, -1.0),
        (0.4, -0.96), (0.7, -0.78), (0.9, -0.45), (0.99, 0.0), (1.0, 0.5), (0.95, 0.95), (0.55, 1.04),
        (0.18, 0.88), (0, 0.74), (-0.18, 0.88), (-0.55, 1.04)]
POCKET = [(-0.66, 1.0), (-0.67, 0.46), (-0.55, 0.1), (-0.3, -0.16), (0, -0.24), (0.3, -0.16), (0.55, 0.1),
          (0.67, 0.46), (0.66, 1.0), (0.2, 0.95), (0, 0.84), (-0.2, 0.95)]
RIM = [(-0.86, 0.1), (-0.8, -0.38), (-0.6, -0.68), (-0.33, -0.85), (0, -0.9), (0.33, -0.85), (0.6, -0.68),
       (0.8, -0.38), (0.86, 0.1)]
TIPL = 2.5
TIP = [(-0.95, 0.9), (-1.0, 0.5), (-0.99, 0.0), (-0.9, -0.45), (-0.7, -0.78), (-0.4, -0.96), (0, -1.0),
       (0.4, -0.96), (0.7, -0.78), (0.9, -0.45), (0.99, 0.0), (1.0, 0.5), (0.95, 0.9), (0.78, 1.7),
       (0.52, TIPL), (0.3, 1.6), (0.09, 0.85), (0, 0.6), (-0.09, 0.85), (-0.3, 1.6), (-0.52, TIPL), (-0.78, 1.7)]
TIP_FACET_L = [(-0.95, 0.9), (-0.78, 1.7), (-0.52, TIPL), (-0.5, 0.5), (-0.62, -0.2), (-0.9, -0.45), (-0.99, 0.0), (-1.0, 0.5)]
TIP_FACET_R = [(0.95, 0.9), (0.78, 1.7), (0.52, TIPL), (0.5, 0.5), (0.62, -0.2), (0.9, -0.45), (0.99, 0.0), (1.0, 0.5)]
TIP_SLOT = [(-0.13, 1.0), (0, 0.2), (0.13, 1.0)]

PAL = {
    'white': '#F3EFE6',
    'black': '#2C3038',
    'red': '#CC3A31',
    'inner': '#6E655A',
}


def ucol(name, f):
    """Matte shaded colour of a unit for brightness factor f (~0.4 .. 1.1)."""
    if name == 'white':
        return shade(PAL['white'], min(0.66 + 0.34 * f, 1.03))
    if name == 'red':
        return shade(PAL['red'], min(0.5 + 0.52 * f, 1.06))
    if name == 'black':
        k = 0.72 + 0.5 * f
        return shade(PAL['black'], k) if k <= 1 else shade(PAL['black'], 1 + (k - 1) * 0.45)
    return shade(name, f)


class Ovoid:
    """Ellipsoid of revolution: half-length `a` along its axis, radius `b`.

    rows: list of theta (deg, 0 = start pole).  N units per row.
    exists(i, d) / colour(i, d): d = offset (in unit steps) from the reference azimuth `ref`.
    """

    def __init__(self, a, b, thetas, N, centre, axis, ref_dir, exists=None, colour=None,
                 closed=False, kw=1.06, kh=1.0, top_tips=True, inner=True, cap_start=False):
        self.a, self.b, self.th, self.N = a, b, [math.radians(t) for t in thetas], N
        self.c = centre
        z = norm(axis)
        x = norm(cross(ref_dir, z)) if abs(dot(norm(ref_dir), z)) < 0.99 else norm(cross([0, 1, 0], z))
        y = cross(z, x)
        self.X, self.Y, self.Z = x, y, z
        # reference azimuth = direction ref_dir expressed in local frame
        self.ref = math.atan2(dot(ref_dir, y), dot(ref_dir, x))
        self.exists = exists or (lambda i, d: True)
        self.colour = colour or (lambda i, d: 'white')
        self.closed, self.kw, self.kh, self.top_tips, self.inner = closed, kw, kh, top_tips, inner
        self.cap_start = cap_start

    def step(self): return 2 * math.pi / self.N

    def phi(self, i, j):
        return self.ref + self.step() * (j + 0.5 * (i % 2))

    def d(self, i, j):
        """signed offset of unit (i, j) from ref azimuth, in steps, in (-N/2, N/2]."""
        v = j + 0.5 * (i % 2)
        v = (v + self.N / 2) % self.N - self.N / 2
        return v

    def present(self, i, j):
        return 0 <= i < len(self.th) and self.exists(i, self.d(i, j))

    def _local(self, th, ph):
        a, b = self.a, self.b
        P = [b * math.sin(th) * math.cos(ph), b * math.sin(th) * math.sin(ph), -a * math.cos(th)]
        Dt = [b * math.cos(th) * math.cos(ph), b * math.cos(th) * math.sin(ph), a * math.sin(th)]
        Dp = [-math.sin(ph), math.cos(ph), 0]
        n = [math.sin(th) * math.cos(ph) / b, math.sin(th) * math.sin(ph) / b, -math.cos(th) / a]
        return P, Dt, Dp, n

    def _w(self, v):
        return add(self.c, mul(self.X, v[0]), mul(self.Y, v[1]), mul(self.Z, v[2]))

    def _wd(self, v):
        return add(mul(self.X, v[0]), mul(self.Y, v[1]), mul(self.Z, v[2]))

    def units(self, cam):
        """yield dicts for every present unit, with projected shapes."""
        out = []
        R = len(self.th)
        for i in range(R):
            th = self.th[i]
            dth = (self.th[min(i + 1, R - 1)] - self.th[max(i - 1, 0)]) / (2 if 0 < i < R - 1 else 1)
            for j in range(self.N):
                if not self.present(i, j):
                    continue
                ph = self.phi(i, j)
                P, Dt, Dp, n = self._local(th, ph)
                hw = self.b * math.sin(th) * math.pi / self.N * self.kw
                hh = math.sqrt(dot(Dt, Dt)) * dth * self.kh
                ea, eb, en = norm(self._wd(Dp)), norm(self._wd(Dt)), norm(self._wd(n))
                Pw = self._w(P)
                # tip unit if nothing is inserted from the next row
                covered = (self.present(i + 1, j) or self.present(i + 1, j - 1 + (i % 2)) or
                           self.present(i + 1, j + (i % 2)))
                tip = self.top_tips and not covered and not (self.closed and i == R - 1)
                nc = cam.rot(en)

                def P2(ab, lift=0.0, Pw=Pw, ea=ea, eb=eb, en=en, hw=hw, hh=hh):
                    q = add(Pw, mul(ea, ab[0] * hw), mul(eb, ab[1] * hh), mul(en, lift * hh))
                    return cam.proj(q)[0]

                out.append(dict(i=i, j=j, tip=tip, nz=nc[2], depth=cam.proj(Pw)[1],
                                lit=max(0.0, dot(nc, cam.light)), colour=self.colour(i, self.d(i, j)), P2=P2))
        return out

    def svg(self, cam, back=True):
        us = self.units(cam)
        backs = sorted([u for u in us if u['nz'] < 0], key=lambda u: u['depth'])
        fronts = sorted([u for u in us if u['nz'] >= 0], key=lambda u: (u['i'], u['depth']))
        s = ''
        if self.cap_start:
            th = self.th[0] - (self.th[1] - self.th[0]) * 0.35
            ring = [cam.proj(self._w(self._local(th, 2 * math.pi * k / 40)[0]))[0] for k in range(40)]
            nz = cam.rot(norm(self._wd([0, 0, -1])))
            if nz[2] > -0.2:
                s += poly(ring, ucol(self.colour(0, 0.5 * self.N - 1), 0.7 + 0.45 * max(0.0, dot(nz, cam.light))))
        if self.closed:
            th = self.th[-1] + (self.th[-1] - self.th[-2]) * 0.6
            ring = []
            for k in range(40):
                P, Dt, Dp, n = self._local(th, 2 * math.pi * k / 40)
                ring.append(cam.proj(self._w(P))[0])
            P, Dt, Dp, n = self._local(th, 0)
            cap_lit = max(0.0, dot(cam.rot(norm(self._wd([0, 0, 1]))), cam.light))
            if cam.rot(norm(self._wd([0, 0, 1])))[2] > -0.2:
                s += poly(ring, ucol(self.colour(len(self.th) - 1, 0.5 * self.N - 1), 0.35 + 0.3 * cap_lit))
        if back and not self.closed:
            g = ''.join(draw_unit(u, inner=True) for u in backs)
            s += f'<g filter="url(#shs)">{g}</g>'
        rows = {}
        for u in fronts:
            rows.setdefault(u['i'], []).append(u)
        for i in sorted(rows):
            s += '<g filter="url(#shs)">' + ''.join(draw_unit(u) for u in rows[i]) + '</g>'
        return s


def draw_unit(u, inner=False):
    P2 = u['P2']
    name = u['colour']
    f = 0.42 + 0.62 * u['lit'] + 0.12 * max(0, u['nz'])
    if inner:
        f = 0.34 + 0.2 * u['lit']
    base = ucol(name, min(f, 1.08))
    edge = ucol(name, f * 0.3) if name != 'black' else '#0D0E12'
    deep = ucol(name, f * 0.42) if name != 'black' else '#111317'
    hi = mix(base, '#FFFFFF', 0.28 if name != 'white' else 0.5)
    s = ''
    if u['tip']:
        s += poly([P2(p) for p in TIP], base, edge, 0.9)
        s += poly([P2(p) for p in TIP_FACET_L], ucol(name, min(f * 1.1, 1.12)))
        s += poly([P2(p) for p in TIP_FACET_R], ucol(name, f * 0.86))
        s += poly([P2(p) for p in TIP_SLOT], deep)
        s += line(P2((-0.5, 0.5)), P2((-0.52, TIPL - 0.1)), edge, 0.8, 'opacity="0.7"')
        s += line(P2((0.5, 0.5)), P2((0.52, TIPL - 0.1)), edge, 0.8, 'opacity="0.7"')
    else:
        s += poly([P2(p) for p in BODY], base, edge, 0.9)
        s += poly([P2(p) for p in POCKET], deep)
        s += line(P2((0, 0.8)), P2((0, -0.2)), edge, 1.0)
    if not inner:
        d = 'M' + ' L'.join('%.1f,%.1f' % P2(p) for p in RIM)
        s += path(d, 'none', hi, 1.5, 'opacity="0.85"')
    return s


# ------------------------------------------------------------------ 2D helpers
def blade(base, tip, wb, col, f=1.0, split=True, notch=False):
    """A unit seen side-on: long pointed triangle with a centre crease (two facets)."""
    dx, dy = tip[0] - base[0], tip[1] - base[1]
    L = math.hypot(dx, dy); ux, uy = dx / L, dy / L; nx, ny = -uy, ux
    l = (base[0] + nx * wb, base[1] + ny * wb)
    r = (base[0] - nx * wb, base[1] - ny * wb)
    m = (base[0] - ux * wb * 0.25, base[1] - uy * wb * 0.25)
    edge = {'black': '#0E1014', 'white': '#9A9182'}.get(col, ucol(col, 0.3 * f))
    s = poly([l, tip, r, m], ucol(col, f * 0.66), edge, 1.2)
    if split:
        s += poly([l, tip, m], ucol(col, min(f * 1.06, 1.1)))
        s += line(m, tip, edge, 0.9, 'opacity="0.8"')
    if notch:   # the two points of a unit splaying slightly
        k = (base[0] + ux * L * 0.55, base[1] + uy * L * 0.55)
        s += line(k, tip, ucol(col, 0.35 * f) if col != 'black' else '#0B0C10', 1.3)
    return s


def petal(c, ang, r0, r1, hw, col, f=1.0, tips=True):
    """Unit seen from above in a flat ring: pointing outward, two tips."""
    ux, uy = math.cos(ang), math.sin(ang); nx, ny = -uy, ux
    def P(u, v):
        r = r0 + v * (r1 - r0)
        return (c[0] + ux * r + nx * u * hw, c[1] + uy * r + ny * u * hw)
    if tips:
        outl = [(-1, 0), (-0.98, 0.45), (-0.82, 0.78), (-0.48, 1.0), (-0.16, 0.6), (0, 0.5), (0.16, 0.6),
                (0.48, 1.0), (0.82, 0.78), (0.98, 0.45), (1, 0)]
    else:
        outl = [(-1, 0), (-0.98, 0.6), (-0.7, 1.0), (0, 0.9), (0.7, 1.0), (0.98, 0.6), (1, 0)]
    edge = {'black': '#111317', 'white': '#9A9182'}.get(col, ucol(col, 0.3 * f))
    s = poly([P(*p) for p in outl], ucol(col, f * 0.9), edge, 1.0)
    s += poly([P(-1, 0), P(-0.98, 0.45), P(-0.82, 0.78), P(-0.48, 1.0) if tips else P(-0.7, 1.0), P(-0.45, 0.05)],
              ucol(col, min(f * 1.13, 1.15)))
    s += poly([P(0.45, 0.05), P(0.48, 1.0) if tips else P(0.7, 1.0), P(0.82, 0.78), P(0.98, 0.45), P(1, 0)],
              ucol(col, f * 0.85))
    if tips:
        s += poly([P(-0.1, 0.62), P(0, 0.12), P(0.1, 0.62)], ucol(col, 0.45 * f) if col != 'black' else '#0D0F12')
    return s


def rosette(c, rows, col, light=-2.2, squash=1.0):
    """rows: list of (N, r0, r1, offset_steps, tips).  Inner rows first (outer rows cover inner tips)."""
    s = ''
    for k, (N, r0, r1, off, tips) in enumerate(rows):
        g = ''
        for j in range(N):
            ang = 2 * math.pi * (j + off) / N
            f = 0.82 + 0.2 * math.cos(ang - light)
            hw = r0 * math.pi / N * 1.05 if r0 > 0 else 10
            cc = col(k, j) if callable(col) else col
            g += petal(c, ang, r0, r1, max(hw, 9), cc, f, tips)
        s += f'<g filter="url(#shs)">{g}</g>'
    if squash != 1.0:
        s = f'<g transform="translate({c[0]} {c[1]}) scale(1 {squash}) translate({-c[0]} {-c[1]})">{s}</g>'
    return s


# ------------------------------------------------------------------ v2: denser rosettes and feather-like units
def petal2(c, ang, r0, r1, hw, col, f=1.0, shape='spike'):
    ux, uy = math.cos(ang), math.sin(ang); nx, ny = -uy, ux
    def P(u, v):
        r = r0 + v * (r1 - r0)
        return (c[0] + ux * r + nx * u * hw, c[1] + uy * r + ny * u * hw)
    if shape == 'blunt':
        outl = [(-1, 0), (-1.0, 0.55), (-0.9, 0.84), (-0.6, 0.99), (-0.15, 0.94), (0, 0.87), (0.15, 0.94),
                (0.6, 0.99), (0.9, 0.84), (1.0, 0.55), (1, 0)]
        tipl, tipr = (-0.6, 0.99), (0.6, 0.99)
    else:
        outl = [(-1, 0), (-0.9, 0.45), (-0.55, 0.8), (-0.12, 1.0), (0, 0.94), (0.12, 1.0), (0.55, 0.8), (0.9, 0.45), (1, 0)]
        tipl, tipr = (-0.12, 1.0), (0.12, 1.0)
    dark = col == 'black'
    if col == 'white':
        edge = '#8A85A0'
        main, lite = mix(shade(PAL['white'], 0.8 + 0.15 * f), '#C4BFDF', 0.3), shade(PAL['white'], 0.97 + 0.05 * f)
    else:
        edge = '#0E1014' if dark else ucol(col, 0.3)
        main, lite = ucol(col, f * 0.9), ucol(col, min(f * 1.1, 1.15))
    s = poly([P(*p) for p in outl], main, edge, 1.2)
    s += poly([P(*p) for p in outl if p[0] <= 0] + [P(0, 0.05)], lite)
    if col == 'white':
        s += poly([P(-1, 0), P(-1, 0.3), P(0, 0.42), P(1, 0.3), P(1, 0)], '#7E7896', None, 0, 'opacity="0.18"')
    s += line(P(0, 0.06), P(0, 0.86), edge, 0.9, 'opacity="0.75"')
    s += line(P(-0.45, 0.1), P(*tipl), edge, 0.7, 'opacity="0.45"')
    s += line(P(0.45, 0.1), P(*tipr), edge, 0.7, 'opacity="0.45"')
    return s


def rosette2(c, units, col, disk=None, disk_col=None, shape='spike', light=-2.2, hole=None):
    """units: list of rows; each row = list of (angle, r0, r1, hw).  Inner rows first."""
    s = ''
    if disk:
        s += f'<circle cx="{c[0]}" cy="{c[1]}" r="{disk}" fill="{disk_col}"/>'
    for row in units:
        g = ''
        for ang, r0, r1, hw in row:
            f = 0.84 + 0.2 * math.cos(ang - light)
            g += petal2(c, ang, r0, r1, hw, col, f, shape)
        s += f'<g filter="url(#shs)">{g}</g>'
    if hole:
        s += f'<circle cx="{c[0]}" cy="{c[1]}" r="{hole}" fill="#1E1A16"/>'
    return s


def ring_row(n, r0, r1, hw, off=0.0, pairs=False, spread=0.09, jit=0.0, seed=1, cluster=2):
    import random
    rnd = random.Random(seed)
    row = []
    if pairs:
        for p in range(n):
            a = 2 * math.pi * (p + off) / n
            for d in ([-spread, spread] if cluster == 2 else [-spread, 0, spread]):
                j = 1 + rnd.uniform(-jit, jit)
                row.append((a + d, r0, r0 + (r1 - r0) * j, hw))
    else:
        for k in range(n):
            j = 1 + rnd.uniform(-jit, jit)
            row.append((2 * math.pi * (k + off) / n + rnd.uniform(-jit, jit) * 0.15, r0, r0 + (r1 - r0) * j, hw))
    return row


FEATHER = [(0, -1.15), (-0.55, -1.05), (-0.9, -0.7), (-1.0, 0.0), (-0.92, 0.9), (-0.65, 1.7), (-0.3, 2.5), (-0.06, 1.95),
           (0.06, 1.95), (0.3, 2.5), (0.65, 1.7), (0.92, 0.9), (1.0, 0.0), (0.9, -0.7), (0.55, -1.05)]
FEATHER_L = [(0, -1.15), (-0.55, -1.05), (-0.9, -0.7), (-1.0, 0.0), (-0.92, 0.9), (-0.65, 1.7), (-0.3, 2.5), (-0.22, 0.4)]
FEATHER_P = [(-0.62, -0.92), (-0.25, -0.45), (0, -0.3), (0.25, -0.45), (0.62, -0.92), (0, -1.1)]


def draw_feather(u):
    P2 = u['P2']
    name = u['colour']
    f = 0.5 + 0.55 * u['lit'] + 0.12 * max(0, u['nz'])
    base = ucol(name, min(f, 1.06))
    if name == 'white':
        base = mix(shade(PAL['white'], 0.6 + 0.3 * f), '#B9B4D6', 0.25)
    edge = '#0D0E12' if name == 'black' else '#6F6A80'
    s = poly([P2(p) for p in FEATHER], base, edge, 1.1)
    s += poly([P2(p) for p in FEATHER_L], ucol(name, min(f * 1.12, 1.12)))
    s += poly([P2(p) for p in FEATHER_P], '#101216' if name == 'black' else mix(ucol(name, f * 0.55), '#7A7690', 0.3))
    s += line(P2((0, 1.95)), P2((0, -0.6)), edge, 0.9, 'opacity="0.8"')
    s += line(P2((-0.32, 2.45)), P2((-0.3, 0.3)), edge, 0.7, 'opacity="0.5"')
    s += line(P2((0.32, 2.45)), P2((0.3, 0.3)), edge, 0.7, 'opacity="0.5"')
    hi = mix(base, '#FFFFFF', 0.35 if name != 'white' else 0.6)
    s += path('M' + ' L'.join('%.1f,%.1f' % P2(p) for p in [(-0.95, -0.6), (-0.98, 0.3), (-0.85, 1.15)]), 'none', hi, 1.4, 'opacity="0.8"')
    return s


def feather_svg(ov, cam):
    us = [u for u in ov.units(cam) if u['nz'] > -0.05]
    rows = {}
    for u in sorted(us, key=lambda u: (u['i'], u['depth'])):
        rows.setdefault(u['i'], []).append(u)
    s = ''
    for i in sorted(rows):
        s += '<g filter="url(#shs)">' + ''.join(draw_feather(u) for u in rows[i]) + '</g>'
    return s
