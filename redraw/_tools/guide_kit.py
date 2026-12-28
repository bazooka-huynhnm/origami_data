"""Drawing kit for the origami.guide "Traditional" set (guide5.py): white page, paper only.

Conventions used in every figure
  * the paper is shown in the state it has at the END of the step, like the source photos
  * grey dotted outline + curved arrow = where the moved part was, and how it travelled
  * dashed = valley fold, dash-dot = mountain fold, thin dark line = opened crease
"""
import math
from core import *


def rot(p, a, c=(0, 0)):
    a = math.radians(a); x, y = p[0] - c[0], p[1] - c[1]
    return (c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a))


def refl(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)
    return (2 * (a[0] + t * dx) - p[0], 2 * (a[1] + t * dy) - p[1])


def lerp(p, q, t): return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)


def xf(cx, cy, s, sy=None):
    """unit coordinates -> page"""
    sy = s if sy is None else sy
    return lambda *ps: [(cx + x * s, cy + y * sy) for x, y in ps]


class D:
    def __init__(s, A, B):
        s.A, s.B, s.o, s.t, s.g = A, B, [], [], []

    def c(s, side, f=1.0): return shade({'A': s.A, 'B': s.B}.get(side, side), f)

    # ---- paper
    def L(s, p, side, f=1.0, sh=True):
        c = s.c(side, f)
        s.o.append(poly(p, c, shade(c, .62), 1.7, 'filter="url(#sh)"' if sh else '')); return s

    def F(s, p, side, f=1.0):
        c = s.c(side, f); s.o.append(poly(p, c, c, .7)); return s

    def P(s, d, side, f=1.0, sh=True, stroke=True):
        c = s.c(side, f)
        s.o.append(path(d, c, shade(c, .62) if stroke else c, 1.7 if stroke else .6, 'filter="url(#sh)"' if sh else '')); return s

    def K(s, p, q, side='A', w=1.7):            # opened crease
        s.o.append(line(p, q, shade(s.c(side), .66), w, 'opacity="0.7"')); return s

    def E(s, p, q, side='A', w=2.4):            # slit / hard edge
        s.o.append(line(p, q, shade(s.c(side), .4), w)); return s

    # ---- symbols
    def V(s, p, q): s.t.append(valley(p, q)); return s
    def M(s, p, q): s.t.append(mountain(p, q)); return s
    def AR(s, p, c, q, kind='valley'): s.t.append(arrow(p, c, q, kind=kind)); return s
    def G(s, p): s.g.append(poly(p, 'none', '#A9A9AE', 2.2, 'stroke-dasharray="2 7" stroke-linecap="round"')); return s
    def TURN(s, x=690, y=690): s.t.append(turn_over(x, y, 26)); return s

    def ROT(s, x=690, y=110, r=30):
        for a in (0, 180):
            p0, p1 = rot((x + r, y), a + 20, (x, y)), rot((x + r, y), a + 140, (x, y))
            cc = rot((x + r * 1.9, y), a + 80, (x, y)); s.t.append(arrow(p0, cc, p1))
        return s

    def THEN(s, x=400, y=400):                   # first state -> second state inside one step
        s.t.append(poly([(x - 20, y - 6), (x + 4, y - 6), (x + 4, y - 17), (x + 24, y), (x + 4, y + 17), (x + 4, y + 6), (x - 20, y + 6)], '#8C8F99'))
        return s

    def TWEEZ(s, tip, ang, n=230, behind=False):
        q = lambda u, v: rot((tip[0] + u * n, tip[1] + v * n), ang, tip)
        out = ''
        for col, w in (('#7D7468', 11), ('#CFC5B6', 7.5)):
            for sg in (-1, 1):
                a = [q(0, 0), q(.12, sg * .022), q(.42, sg * .022), q(.56, sg * .12), q(1, sg * .15)]
                out += path('M' + ' L'.join('%.1f,%.1f' % p for p in a), 'none', col, w)
        (s.o if behind else s.t).append(out); return s

    def STICK(s, tip, ang, n=260):
        q = lambda u, v: rot((tip[0] + u, tip[1] + v), ang, tip)
        s.t.append(poly([q(0, -4), q(n, -9), q(n, 9), q(0, 4)], '#3A3D47', '#22242B', 1.5) +
                   line(q(6, -1), q(n - 6, -3), '#6B6F7C', 2)); return s

    def svg(s):
        return ''.join(s.g) + '<g filter="url(#tex)">' + ''.join(s.o) + '</g>' + ''.join(s.t)

    # ---- flowers
    def _f(s, a):
        return .95 + .085 * math.cos(math.radians(a + 125))

    def petal(s, c, a, R, kind, side='A', half=22.5, back=None, sq=1.0):
        """one petal pointing at angle a.  p open pointed, r rounded, q shaped leaf, s folded edge-on"""
        def q(u, v):
            x, y = rot((u * R, v * R), a); return (c[0] + x, c[1] + y * sq)
        pt = lambda *uv: '%.1f,%.1f' % q(*uv)
        n = .58; w = n * math.tan(math.radians(half)); fl, fd = s._f(a - 90), s._f(a + 90)
        if kind == 'p':
            s.L([c, q(n, -w), q(1, 0), q(n, w)], side, fl)
            s.F([c, q(1, 0), q(n, w)], side, fd * .93); s.K(c, q(1, 0), side, 2.2)
        elif kind == 's':
            e = lambda k: f'M{pt(0,0)} Q{pt(.5,-.13*k)} {pt(1,-.012*k)} L{pt(1,.012*k)} Q{pt(.5,.13*k)} {pt(0,0)} Z'
            s.P(e(1.6), side, fl); s.P(f'M{pt(0,0)} Q{pt(.5,.02)} {pt(1,.01)} Q{pt(.5,.13*1.55)} {pt(0,0)} Z', side, fd * .9, False, False)
            s.E(q(.02, 0), q(.985, 0), side, 2.8)
        else:
            if kind == 'r':
                h = lambda k: f'M{pt(0,0)} L{pt(.52,-.213*k)} C{pt(.68,-.31*k)} {pt(.93,-.31*k)} {pt(.985,-.12*k)} L{pt(1,0)}'
                g = lambda k: f'M{pt(0,0)} L{pt(.52,.213*k)} C{pt(.68,.31*k)} {pt(.93,.31*k)} {pt(.985,.12*k)} L{pt(1,0)} Z'
                full = f'{h(1)} L{pt(.985,.12)} C{pt(.93,.31)} {pt(.68,.31)} {pt(.52,.213)} Z'; m = .64
            else:
                h = lambda k: f'M{pt(0,0)} L{pt(.45,-.184*k)} C{pt(.56,-.26*k)} {pt(.7,-.25*k)} {pt(.8,-.16*k)} L{pt(1.02,0)}'
                g = lambda k: f'M{pt(0,0)} L{pt(.45,.184*k)} C{pt(.56,.26*k)} {pt(.7,.25*k)} {pt(.8,.16*k)} L{pt(1.02,0)} Z'
                full = f'{h(1)} L{pt(.8,.16)} C{pt(.7,.25)} {pt(.56,.26)} {pt(.45,.184)} Z'; m = .6
            s.P(full, side, fl)
            s.P(g(.985), side, fd * .94, False, False)
            e_ = .16 if kind == 'r' else .1
            s.F([q(.12, 0), q(m, -.075), q(m + .06, 0)], side, fl * .88)          # hollow of the cup
            s.F([q(m, -.075), q(.84, -e_), q(.93, -.02), q(m + .06, 0)], side, min(1.1, fl * 1.05))
            s.F([q(m + .06, 0), q(.93, -.02), q(.82, e_), q(m, .075)], side, fd * 1.02)
            s.K(q(.05, 0), q(m + .06, 0), side, 2.2); s.K(q(m, -.075), q(.84, -e_), side, 1.1)
            if back:                                                           # rear side folded over the petal
                if kind == 'r':
                    b = f'M{pt(0,0)} L{pt(.5,-.15)} C{pt(.62,-.25)} {pt(.8,-.25)} {pt(.86,-.12)} L{pt(.98,.05)} C{pt(.9,.22)} {pt(.7,.25)} {pt(.5,.18)} Z'
                    s.P(b, back, fl)
                    s.F([q(.02, 0), q(.6, .03), q(.98, .05), q(.88, .19), q(.7, .225), q(.5, .165)], back, fd * .88)
                    s.F([q(.6, .03), q(.76, -.12), q(.97, .05)], back, min(1.12, fl * 1.08))
                    s.K(q(.03, 0), q(.97, .05), back, 2); s.K(q(.6, .03), q(.74, .2), back, 1.3)
                else:
                    b = f'M{pt(0,0)} C{pt(.25,-.14)} {pt(.6,-.13)} {pt(1,0)} C{pt(.7,.13)} {pt(.4,.13)} {pt(0,0)} Z'
                    s.P(b, back, fl)
                    s.P(f'M{pt(0,0)} C{pt(.3,.0)} {pt(.6,-.03)} {pt(1,0)} C{pt(.7,.13)} {pt(.4,.13)} {pt(0,0)} Z', back, fd * .8, False, False)
                    s.K(q(.02, 0), q(.96, 0), back, 2)
        return s

    def hub(s, c, side='A', r=5):
        s.o.append(f'<circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="{r}" fill="{s.c(side, .5)}"/>'); return s

    def stem(s, c, a, n, w=11, side='B', lines=2):
        q = lambda u, v: rot((c[0] + u, c[1] + v), a, c)
        s.L([q(0, -w), q(n * .5, -w), q(n, -1), q(n, 2), q(n * .5, w), q(0, w)], side)
        s.F([q(0, 0), q(n * .97, 0), q(n * .5, w - 1), q(0, w - 1)], side, .74)
        for k in range(lines): s.K(q(0, -w * .5 + k * w * .5), q(n * .95, 0), side, 1.6)
        return s
