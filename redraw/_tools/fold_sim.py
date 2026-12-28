"""Flat-fold simulator on top of guide_kit: a model is a stack of facets (bottom to top).

Every facet keeps its own frame, so creases that were folded and opened again stay on the paper and follow it
through later folds.  Model units: the square is 2 x 2, centred on (0, 0), y pointing down.
A program calls fold / bring / flip ... and then show() once per step; Sim.figs holds one drawing (D) per step.
"""
import math, re
from guide7 import Fit
from guide_kit import *

EPS = 1e-6
SQ = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
R2 = math.sqrt(2)
DI = [(0, -R2), (R2, 0), (0, R2), (-R2, 0)]
T22 = math.tan(math.radians(22.5))


def cross(a, b, p): return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
def dist(p, q): return math.hypot(p[0] - q[0], p[1] - q[1])
def bis(p, q):
    m = lerp(p, q, .5); return m, (m[0] - (q[1] - p[1]), m[1] + (q[0] - p[0]))


def area(p): return .5 * sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p)))


def cut(poly, a, b, s):
    """part of a polygon on the side s (+1 / -1) of the line ab"""
    L = dist(a, b); out = []
    for i in range(len(poly)):
        p, q = poly[i], poly[(i + 1) % len(poly)]
        u, v = s * cross(a, b, p) / L, s * cross(a, b, q) / L
        if u >= -EPS: out.append(p)
        if (u > EPS and v < -EPS) or (u < -EPS and v > EPS): out.append(lerp(p, q, u / (u - v)))
    return out if len(out) > 2 and abs(area(out)) > 1e-5 else []


def inside(poly, p):
    s = 1 if area(poly) > 0 else -1
    if all(s * cross(poly[i], poly[(i + 1) % len(poly)], p) >= -EPS for i in range(len(poly))): return True
    c = False
    for i in range(len(poly)):
        a, b = poly[i - 1], poly[i]
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]: c = not c
    return c


def hull(P):
    P = sorted(set((round(x, 5), round(y, 5)) for x, y in P))
    def half(Q):
        h = []
        for p in Q:
            while len(h) > 1 and cross(h[-2], h[-1], p) <= 1e-9: h.pop()
            h.append(p)
        return h[:-1]
    return half(P) + half(P[::-1])


class T:
    """isometry of the plane: (x, y) -> (a x + b y + e, c x + d y + f)"""
    def __init__(s, a=1, b=0, c=0, d=1, e=0, f=0): s.m = (a, b, c, d, e, f)
    def __call__(s, p): a, b, c, d, e, f = s.m; return (a * p[0] + b * p[1] + e, c * p[0] + d * p[1] + f)
    def then(s, t):
        o, x, y = t(s((0, 0))), t(s((1, 0))), t(s((0, 1)))
        return T(x[0] - o[0], y[0] - o[0], x[1] - o[1], y[1] - o[1], *o)
    def inv(s):
        a, b, c, d, e, f = s.m; k = a * d - b * c
        return T(d / k, -b / k, -c / k, a / k, (b * f - d * e) / k, (c * e - a * f) / k)


def mirror(a, b):
    o, x, y = refl((0, 0), a, b), refl((1, 0), a, b), refl((0, 1), a, b)
    return T(x[0] - o[0], y[0] - o[0], x[1] - o[1], y[1] - o[1], *o)


def turned(deg, c=(0, 0)):
    o, x, y = rot((0, 0), deg, c), rot((1, 0), deg, c), rot((0, 1), deg, c)
    return T(x[0] - o[0], y[0] - o[0], x[1] - o[1], y[1] - o[1], *o)


class Facet:
    __slots__ = ('p', 'side', 'fr', 't', 'f')
    def __init__(s, p, side, fr, t=None, f=None): s.p, s.side, s.fr, s.t, s.f = p, side, fr, t or T(), f
    def moved(s, t, swap=False):
        return Facet([t(q) for q in s.p], ('A' if s.side == 'B' else 'B') if swap else s.side, s.fr, s.t.then(t), s.f)


class Sim:
    def __init__(s, A, B, up='B', shape=SQ, size=520):
        s.A, s.B, s.size, s.n, s.cr, s.figs, s.hist = A, B, size, 0, {}, [], []
        s.st = []; s.pend = []; s.gh = []; s.add(shape, up)

    # ---- paper
    def add(s, p, side, f=None, z=None):
        s.n += 1; s.cr[s.n] = []; F = Facet(list(p), side, s.n, f=f); s.st.insert(len(s.st) if z is None else z, F); return s

    def set(s, items):
        """replace the whole stack: (polygon, side[, shade]) from bottom to top"""
        s.hist.append(list(s.st)); s.st = []
        for it in items: s.add(*it)
        return s

    def crease(s, a, b, z=None):
        """mark an existing crease on the visible layers (or on facet z)"""
        for F in (s.st if z is None else [s.st[z]]): i = F.t.inv(); s.cr[F.fr].append((i(a), i(b)))
        return s

    def pick(s, a, b, sg, layers, at):
        mv = [i for i, F in enumerate(s.st) if cut(F.p, a, b, sg)]
        if layers == 'all': return mv
        if layers == 'last': return [i for i in mv if i >= len(s.st) - s.last]
        if isinstance(layers, (list, tuple)): return [i for i in mv if i in [k % len(s.st) for k in layers]]
        at = [i for i in mv if inside(cut(s.st[i].p, a, b, sg), at)]
        return at[-layers:]

    def fold(s, a, b, mv, layers='all', behind=False, at=None, z=None, arrow=1, ghost=True, tip=None, rec=True):
        """fold along the line ab the part on the side of mv.  layers: 'all', the n top ones under the point at, or z indices"""
        sg = 1 if cross(a, b, mv) > 0 else -1
        ids = s.pick(a, b, sg, layers, at or mv); t = mirror(a, b)
        if rec: s.hist.append(list(s.st))
        keep, move, k = [], [], None
        for i, F in enumerate(s.st):
            if i not in ids: keep.append(F); continue
            m, r = cut(F.p, a, b, sg), cut(F.p, a, b, -sg)
            if r:
                keep.append(Facet(r, F.side, F.fr, F.t, F.f))
                on = [q for q in m if abs(cross(a, b, q)) / dist(a, b) < 1e-5]
                if len(on) > 1: iv = F.t.inv(); s.cr[F.fr].append((iv(on[0]), iv(on[-1])))
            move.append(Facet(m, F.side, F.fr, F.t, F.f))
        old = [q for F in move for q in F.p]; new = [F.moved(t, True) for F in reversed(move)]
        s.last = len(new)
        if z is not None: s.st = keep[:z] + new + keep[z:]
        else: s.st = new + keep if behind else keep + new
        if ghost and old: s.gh.append(hull(old))
        if arrow and old:
            p = tip or max(old, key=lambda q: abs(cross(a, b, q))); s.arrow(p, t(p), arrow, behind)
        return s

    def bring(s, p, q, **k):
        """fold so that point p lands on q"""
        a, b = bis(p, q); k.setdefault('at', p); return s.fold(a, b, p, **k)

    def ang(s, v, p, q, **k):
        """fold through v so that the edge vp lands on the ray vq"""
        L, M = dist(v, p), dist(v, q); r = (v[0] + (q[0] - v[0]) * L / M, v[1] + (q[1] - v[1]) * L / M)
        k.setdefault('at', lerp(lerp(v, p, .5), r, .05)); a, b = v, lerp(p, r, .5); return s.fold(a, b, p, **k)

    def undo(s, k=1):
        for _ in range(k): s.st = s.hist.pop()
        return s

    def move(s, t):
        s.st = [F.moved(t) for F in s.st]; return s

    def flip(s, axis='v', sym=True):
        s.hist.append(list(s.st)); t = mirror((0, 0), (0, 1) if axis == 'v' else (1, 0)); s.st = [F.moved(t, True) for F in reversed(s.st)]
        if sym: s.pend.append(lambda d, u, bb: d.TURN(min(715, bb[2] + 45), max(75, bb[1] - 25) if bb[1] > 130 else 85))
        return s

    def rot(s, deg, sym=True):
        s.hist.append(list(s.st)); s.move(turned(deg))
        if sym: s.pend.append(lambda d, u, bb: d.ROT(min(705, bb[2] + 40), max(80, bb[1] - 15) if bb[1] > 130 else 85))
        return s

    def center(s):
        P = [q for F in s.st for q in F.p]; x = (min(q[0] for q in P) + max(q[0] for q in P)) / 2; y = (min(q[1] for q in P) + max(q[1] for q in P)) / 2
        return s.move(T(e=-x, f=-y))

    # ---- symbols (model units)
    def arrow(s, p, q, bulge=1, behind=False, both=False):
        def go(d, u, bb):
            P, Q = u(p), u(q); L = dist(P, Q)
            if L < 24: return
            nx, ny = -(Q[1] - P[1]) / L, (Q[0] - P[0]) / L; k = bulge * max(.30 * L, 34); i = min(.10, 22 / L)
            P2, Q2 = lerp(P, Q, i * .6), lerp(P, Q, 1 - i); m = lerp(P, Q, .5); c = (m[0] + nx * k, m[1] + ny * k)
            d.t.append(arrow(P2, c, Q2, kind='mountain' if behind else 'valley', **({'heads': ('start', 'end')} if both else {})))
        s.pend.append(go); return s

    def mark(s, a, b, mt=False): s.pend.append(lambda d, u, bb: (d.M if mt else d.V)(u(a), u(b))); return s
    def ghost(s, *ps): s.gh.append(list(ps)); return s

    # ---- picture of the current state
    def show(s, extra=None, size=None, under=None):
        d = D(s.A, s.B); P = [q for F in s.st for q in F.p] + [q for g in s.gh for q in g]
        x0, x1 = min(p[0] for p in P), max(p[0] for p in P); y0, y1 = min(p[1] for p in P), max(p[1] for p in P)
        L = max(x1 - x0, y1 - y0); px = size or min(620, s.size * (L / 2) ** .4); k = px / L
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; u = lambda p: (400 + (p[0] - cx) * k, 400 + (p[1] - cy) * k); s.u = u
        for g in s.gh: d.G([u(p) for p in g])
        if under: under(d, u)
        N = len(s.st)
        for i, F in enumerate(s.st):
            top = N - 1 - i; f = F.f if F.f is not None else (1.02 - .035 * min(3, top) + .03 * F.t.m[0] - .015 * F.t.m[1])
            d.L([u(p) for p in F.p], F.side, f)
            pc = [(F.p, f)]; seg = []; seen = set()
            for a, b in s.cr[F.fr]:
                a, b = F.t(a), F.t(b)
                if dist(a, b) < 1e-3: continue
                nx, ny = b[1] - a[1], a[0] - b[0]; l = math.hypot(nx, ny); nx, ny = nx / l, ny / l
                if nx < -1e-6 or (abs(nx) < 1e-6 and ny < 0): nx, ny = -nx, -ny
                key = (round(nx, 2), round(ny, 2), round(nx * a[0] + ny * a[1], 2)); 
                c = s.clipseg(a, b, F.p)
                if not c: continue
                full = all(any(abs(cross(F.p[j - 1], F.p[j], e)) / dist(F.p[j - 1], F.p[j]) < 2e-3 for j in range(len(F.p))) for e in c)
                seg.append(c)
                if full and key not in seen and len(seen) < 5:
                    seen.add(key); g = .024 * (nx + .7 * ny); new = []
                    for q, ff in pc:
                        for sg in (1, -1):
                            r = cut(q, a, b, sg)
                            if r: m = [sum(v[j] for v in r) / len(r) for j in (0, 1)]; w = (m[0] - a[0]) * nx + (m[1] - a[1]) * ny; new.append((r, ff - g if w > 0 else ff + g))
                    pc = new
            if len(pc) > 1:
                for q, ff in pc: d.F([u(p) for p in q], F.side, ff)
                d.o.append(poly([u(p) for p in F.p], 'none', shade(d.c(F.side, f), .62), 1.7))
            for a, b in seg: d.K(u(a), u(b), F.side)
        Q = [u(p) for p in P]; bb = (min(p[0] for p in Q), min(p[1] for p in Q), max(p[0] for p in Q), max(p[1] for p in Q))
        for g in s.pend: g(d, u, bb)
        if extra: extra(d, u)
        s.gh, s.pend = [], []; s.figs.append(d); return s

    def clipseg(s, a, b, P):
        """part of a segment inside a convex polygon, None when it only runs along the edge"""
        o = 1 if area(P) > 0 else -1; t0, t1 = 0., 1.
        for i in range(len(P)):
            p, q = P[i - 1], P[i]; l = dist(p, q)
            if l < 1e-6: continue
            u, v = o * cross(p, q, a) / l, o * cross(p, q, b) / l
            if u < 4e-3 and v < 4e-3: return None
            if u < 0: t0 = max(t0, u / (u - v))
            elif v < 0: t1 = min(t1, u / (u - v))
        return (lerp(a, b, t0), lerp(a, b, t1)) if (t1 - t0) * dist(a, b) > .01 else None

    def free(s, d):
        """a step drawn by hand"""
        s.gh, s.pend = [], []; s.figs.append(d); return s


def tr(A, B, items, K=(), E=(), V=(), M=(), AR=(), G=(), size=560, extra=None, box=None):
    """opened-out 3D step: facets traced as (points or 'M..' path, side, shade) in photo units, fitted to the page"""
    P = [q for it in items if not isinstance(it[0], str) for q in it[0]] + [q for g in G for q in g] + list(box or [])
    for it in items:
        if isinstance(it[0], str): P += [(float(x), float(y)) for x, y in re.findall(r'(-?[\d.]+),(-?[\d.]+)', it[0])]
    u = Fit(min(p[0] for p in P), min(p[1] for p in P), max(p[0] for p in P), max(p[1] for p in P), size); d = D(A, B)
    for g in G: d.G(u(*g))
    for it in items:
        sh = len(it) < 4 or it[3]
        if isinstance(it[0], str): d.P(u.d(it[0]), it[1], it[2], sh, sh)
        elif sh: d.L(u(*it[0]), it[1], it[2])
        else: d.F(u(*it[0]), it[1], it[2])
    for k in K: d.K(u.one(*k[0]), u.one(*k[1]), k[2] if len(k) > 2 else 'A')
    for k in E: d.E(u.one(*k[0]), u.one(*k[1]), k[2] if len(k) > 2 else 'A', k[3] if len(k) > 3 else 2.4)
    for k in V: d.V(u.one(*k[0]), u.one(*k[1]))
    for k in M: d.M(u.one(*k[0]), u.one(*k[1]))
    for k in AR: d.AR(u.one(*k[0]), u.one(*k[1]), u.one(*k[2]), *(k[3:]))
    if extra: extra(d, u)
    return d


def start(A, B, shape=SQ, **k):
    s = Sim(A, B, 'A', shape, **k); s.show(); s.st[0].side = 'B'; return s.show()


def program(f):
    """turn a program returning a Sim into the usual fn(step) -> drawing"""
    box = []
    def fn(n):
        if not box: box.append(f())
        return box[0].figs[n - 1]
    fn.count = lambda: (fn(1), len(box[0].figs))[1]
    return fn


# ---- creasing sequences shared by many models
def half(s, p, q, bulge=1): s.bring(p, q, arrow=bulge).show().undo().show(); return s
