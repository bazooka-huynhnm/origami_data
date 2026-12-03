"""Flat diagram toolkit: shapes are traced in the ORIGINAL image's pixel space, then
fitted into the 800x800 canvas and drawn in the house style (matte paper, navy symbols).

Layer ops (paper, creases, edges, decorations) are drawn in order under the paper
texture; symbol ops (fold lines, arrows, markers) are drawn on top.
"""
import math
from core import *

MARK = '#0F8B8D'        # reference circles / cut lines (teal, replaces the original red)
SYM_W = 2.8             # fold-line width in output px


def _bez(p0, c, p1, t):
    return ((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p1[0],
            (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p1[1])


def clip_band(poly_pts, y0, y1):
    """Clip polygon to y0 <= y <= y1 (Sutherland-Hodgman)."""
    def clip(pts, keep, inter):
        out = []
        for i in range(len(pts)):
            a, b = pts[i - 1], pts[i]
            ia, ib = keep(a), keep(b)
            if ib:
                if not ia:
                    out.append(inter(a, b))
                out.append(b)
            elif ia:
                out.append(inter(a, b))
        return out
    def iy(y):
        return lambda a, b: (a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]), y)
    p = clip(poly_pts, lambda q: q[1] >= y0, iy(y0))
    return clip(p, lambda q: q[1] <= y1, iy(y1)) if p else p


def mirror(pts, cx):
    return [(2 * cx - x, y) for x, y in pts]


class Fig:
    def __init__(self, front, back=IVORY):
        self.front, self.back = front, back
        self.ops = []
        self.rot = 0.0          # degrees, used for redrawn photos (slight tilt)
        self.ground = False     # soft ground shadow under finished models

    # ------------------------------------------------------------ layer ops
    def paper(self, pts, side='f', k=1.0, sh=False, col=None, edge=True, ecol=None, ew=None):
        self.ops.append(('paper', dict(pts=pts, side=side, k=k, sh=sh, col=col, edge=edge, ecol=ecol, ew=ew)))

    def pm(self, pts, cx, **kw):
        """paper + its mirror image about x=cx"""
        self.paper(pts, **kw); self.paper(mirror(pts, cx), **kw)

    def crease(self, *pts):
        self.ops.append(('crease', dict(pts=list(pts))))

    def edge(self, *pts, w=1.6):
        self.ops.append(('edge', dict(pts=list(pts), w=w)))

    def gap(self, *pts, w=2.6):
        """dark slit where two flaps meet"""
        self.ops.append(('gap', dict(pts=list(pts), w=w)))

    def ghost(self, pts):
        """previous position of a flap (outline only)"""
        self.ops.append(('ghost', dict(pts=pts)))

    def dotline(self, a, b):
        """folded edge of the stack (thin dotted, as in the cutting template)"""
        self.ops.append(('dotline', dict(pts=[a, b])))

    def band(self, pts, col):
        self.ops.append(('band', dict(pts=pts, col=col)))

    def stroke(self, a, b, w, col='#24252B'):
        self.ops.append(('stroke', dict(pts=[a, b], w=w, col=col)))

    def eye(self, p, r, look=(-0.25, -0.2)):
        self.ops.append(('eye', dict(pts=[p], r=r, look=look)))

    def spot(self, p, r, col='#24252B'):
        self.ops.append(('spot', dict(pts=[p], r=r, col=col)))

    def epath(self, polys, fill, stroke='#2A2620', w=1.8):
        """several polygons filled even-odd (regions with holes)"""
        self.ops.append(('epath', dict(pts=[q for pl in polys for q in pl], polys=polys, fill=fill, stroke=stroke, w=w)))

    def polyl(self, lines, col, w):
        """open polylines drawn as strokes (width in source px)"""
        self.ops.append(('polyl', dict(pts=[q for pl in lines for q in pl], lines=lines, col=col, w=w)))

    def inkpath(self, polys, col=None):
        """traced ink strokes (cut lines drawn on the template)"""
        self.ops.append(('inkpath', dict(pts=[q for pl in polys for q in pl], polys=polys, col=col)))

    def spline(self, *pts, heads=('end',)):
        """free-form arrow through the given points (Catmull-Rom), e.g. loops"""
        self.ops.append(('spline', dict(pts=list(pts), heads=heads)))

    def dcut(self, *pts):
        """dashed cut path (teal)"""
        self.ops.append(('dcut', dict(pts=list(pts))))

    # ------------------------------------------------------------ symbol ops
    def valley(self, a, b): self.ops.append(('valley', dict(pts=[a, b])))
    def mountain(self, a, b): self.ops.append(('mountain', dict(pts=[a, b])))

    def arrow(self, a, mid, b, kind='valley', heads=('end',)):
        self.ops.append(('arrow', dict(pts=[a, mid, b], kind=kind, heads=heads)))

    def carrow(self, a, c1, c2, b, kind='valley'):
        """cubic arrow for loops that go around an edge"""
        self.ops.append(('carrow', dict(pts=[a, c1, c2, b], kind=kind)))

    def fu(self, a, mid, b):
        """fold-and-unfold: two parallel curves, going and coming back (as in the original)."""
        self.ops.append(('fu', dict(pts=[a, mid, b])))

    def behind(self, a, mid, b):
        self.arrow(a, mid, b, kind='mountain')

    def ring(self, p): self.ops.append(('ring', dict(pts=[p])))
    def tick(self, a, b): self.ops.append(('tick', dict(pts=[a, b])))
    def brace(self, a, mid, b): self.ops.append(('brace', dict(pts=[a, mid, b])))
    def nxt(self, p, ang, size=1.0): self.ops.append(('nxt', dict(pts=[p], ang=ang, size=size)))
    def push(self, p, ang, size=1.3): self.ops.append(('nxt', dict(pts=[p], ang=ang, size=size, push=True)))
    def turn(self, p, size=1.0): self.ops.append(('turn', dict(pts=[p], size=size)))
    def pleat(self, *pts): self.ops.append(('pleat', dict(pts=list(pts))))
    def cut(self, a, b, dashed=False): self.ops.append(('cut', dict(pts=[a, b], dashed=dashed)))
    def scissors(self, p, ang=90, size=1.0): self.ops.append(('scissors', dict(pts=[p], ang=ang, size=size)))
    def brush(self, p): self.ops.append(('brush', dict(pts=[p])))
    def legend(self, p): self.ops.append(('legend', dict(pts=[p])))
    def spin(self, a, mid, b): self.ops.append(('spin', dict(pts=[a, mid, b])))

    # ------------------------------------------------------------ rendering
    def bbox(self):
        xs, ys = [], []
        for _, d in self.ops:
            for x, y in d['pts']:
                xs.append(x); ys.append(y)
        return min(xs), min(ys), max(xs), max(ys)

    def fit(self, box=(52, 118, 748, 768), pad=10):
        x0, y0, x1, y1 = self.bbox()
        bx0, by0, bx1, by1 = box
        s = min((bx1 - bx0 - 2 * pad) / (x1 - x0), (by1 - by0 - 2 * pad) / (y1 - y0))
        s = min(s, 2.4)
        tx = (bx0 + bx1) / 2 - s * (x0 + x1) / 2
        ty = (by0 + by1) / 2 - s * (y0 + y1) / 2
        return s, tx, ty

    def svg(self, T=None, overlay=False):
        s, tx, ty = T or self.fit()
        ca, sa = math.cos(math.radians(self.rot)), math.sin(math.radians(self.rot))
        def P(p):
            x, y = s * p[0] + tx, s * p[1] + ty
            if self.rot and T is None:
                x, y = x - 400, y - 443
                x, y = 400 + x * ca - y * sa, 443 + x * sa + y * ca
            return (x, y)
        layer, sym = '', ''
        for kind, d in self.ops:
            pts = [P(p) for p in d['pts']]
            if overlay:
                if kind in ('paper', 'band', 'ghost'):
                    layer += poly(pts, 'none', '#FF00AA', 2)
                elif kind in ('crease', 'edge', 'gap'):
                    layer += path('M' + ' L'.join('%.1f,%.1f' % q for q in pts), 'none', '#00AA44', 1.5)
                elif kind in ('valley', 'mountain'):
                    sym += line(pts[0], pts[1], '#0060FF', 2.5)
                elif kind == 'carrow':
                    a, c1, c2, b = pts
                    sym += path(f'M{a[0]:.1f},{a[1]:.1f} C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {b[0]:.1f},{b[1]:.1f}', 'none', '#0060FF', 2.5)
                elif kind in ('arrow', 'fu', 'spin'):
                    a, m, b = pts; c = (2 * m[0] - (a[0] + b[0]) / 2, 2 * m[1] - (a[1] + b[1]) / 2)
                    sym += path(f'M{a[0]:.1f},{a[1]:.1f} Q{c[0]:.1f},{c[1]:.1f} {b[0]:.1f},{b[1]:.1f}', 'none', '#0060FF', 2.5)
                    sym += f'<circle cx="{b[0]:.1f}" cy="{b[1]:.1f}" r="5" fill="#0060FF"/>'
                else:
                    sym += f'<circle cx="{pts[0][0]:.1f}" cy="{pts[0][1]:.1f}" r="8" fill="none" stroke="#0060FF" stroke-width="2"/>'
                continue
            if kind == 'paper':
                base = d['col'] or (self.front if d['side'] == 'f' else self.back)
                fill = shade(base, d['k'])
                ed = '#6E6A62' if base == self.back or base == IVORY else mix(shade(base, 0.4), '#1E1E1E', 0.45)
                ed = d.get('ecol') or ed
                extra = 'filter="url(#sh)"' if d['sh'] else ''
                layer += poly(pts, fill, ed if d['edge'] else None, d.get('ew') or 1.9, extra)
            elif kind == 'band':
                layer += poly(pts, d['col'])
            elif kind == 'ghost':
                # as in the originals: the flap's previous place is a dashed outline only, no fill
                # (drawn with the symbols so the paper texture does not grey it)
                sym += poly(pts, 'none', '#6E6B66', 2.2, 'stroke-dasharray="7 6" stroke-linecap="round"')
            elif kind == 'dotline':
                sym += line(pts[0], pts[1], INK, 2.8, 'stroke-dasharray="3 5"')
            elif kind == 'crease':
                layer += path('M' + ' L'.join('%.1f,%.1f' % q for q in pts), 'none', '#000000', 1.2, 'opacity="0.22"')
            elif kind == 'edge':
                layer += path('M' + ' L'.join('%.1f,%.1f' % q for q in pts), 'none', '#2A2620', d['w'], 'opacity="0.7"')
            elif kind == 'gap':
                layer += path('M' + ' L'.join('%.1f,%.1f' % q for q in pts), 'none', '#1F1B16', d['w'])
            elif kind == 'stroke':
                layer += line(pts[0], pts[1], d['col'], d['w'] * s)
            elif kind == 'spot':
                layer += f'<circle cx="{pts[0][0]:.1f}" cy="{pts[0][1]:.1f}" r="{d["r"] * s:.1f}" fill="{d["col"]}"/>'
            elif kind == 'eye':
                (x, y), r = pts[0], d['r'] * s
                lx, ly = d['look']
                layer += (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#FFFDF7" stroke="#24252B" stroke-width="{max(1.2, r * 0.12):.1f}"/>'
                          f'<circle cx="{x + lx * r:.1f}" cy="{y + ly * r:.1f}" r="{r * 0.62:.1f}" fill="#202128"/>'
                          f'<circle cx="{x + lx * r - r * 0.2:.1f}" cy="{y + ly * r - r * 0.25:.1f}" r="{r * 0.16:.1f}" fill="#FFFFFF"/>')
            elif kind == 'valley':
                sym += (line(pts[0], pts[1], HALO, SYM_W + 3, 'stroke-dasharray="10 6" stroke-linecap="butt" opacity="0.8"') +
                        line(pts[0], pts[1], INK, SYM_W, 'stroke-dasharray="10 6" stroke-linecap="butt"'))
            elif kind == 'mountain':   # the originals draw these with the same dotted line -> kept as in the original
                sym += (line(pts[0], pts[1], HALO, SYM_W + 3, 'stroke-dasharray="10 6" stroke-linecap="butt" opacity="0.8"') +
                        line(pts[0], pts[1], INK, SYM_W, 'stroke-dasharray="10 6" stroke-linecap="butt"'))
            elif kind == 'arrow':
                a, m, b = pts
                c = (2 * m[0] - (a[0] + b[0]) / 2, 2 * m[1] - (a[1] + b[1]) / 2)
                sym += small_arrow(a, c, b, d['kind'], d['heads'])
            elif kind == 'carrow':
                a, c1, c2, b = pts
                dd = f'M{a[0]:.1f},{a[1]:.1f} C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {b[0]:.1f},{b[1]:.1f}'
                sym += path(dd, 'none', HALO, 8, 'opacity="0.85"') + path(dd, 'none', INK, 3.2)
                sym += head(b, math.atan2(b[1] - c2[1], b[0] - c2[0]), d['kind'])
            elif kind == 'fu':
                a, m, b = pts
                c = (2 * m[0] - (a[0] + b[0]) / 2, 2 * m[1] - (a[1] + b[1]) / 2)
                # offset the return curve slightly toward the control side
                nx, ny = c[0] - (a[0] + b[0]) / 2, c[1] - (a[1] + b[1]) / 2
                L = math.hypot(nx, ny) or 1
                o = (nx / L * 9, ny / L * 9)
                a2, c2, b2 = [(q[0] + o[0], q[1] + o[1]) for q in (a, c, b)]
                sym += small_arrow(a, c, b, 'valley', ('end',))
                sym += small_arrow(b2, c2, a2, 'valley', ('end',), shorten=0.08)
            elif kind == 'spin':
                a, m, b = pts
                c = (2 * m[0] - (a[0] + b[0]) / 2, 2 * m[1] - (a[1] + b[1]) / 2)
                sym += small_arrow(a, c, b, 'mountain', ('end',), dashed=True)
            elif kind == 'tick':
                sym += line(pts[0], pts[1], INK, 2.2)
            elif kind == 'brace':
                a, m, b = pts
                c = (2 * m[0] - (a[0] + b[0]) / 2, 2 * m[1] - (a[1] + b[1]) / 2)
                sym += path(f'M{a[0]:.1f},{a[1]:.1f} Q{c[0]:.1f},{c[1]:.1f} {b[0]:.1f},{b[1]:.1f}', 'none', MARK, 2.6)
            elif kind == 'ring':
                x, y = pts[0]
                sym += (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="10" fill="none" stroke="{HALO}" stroke-width="6" opacity="0.8"/>'
                        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="10" fill="none" stroke="{MARK}" stroke-width="2.8"/>')
            elif kind == 'nxt':
                sym += block_arrow(pts[0], d['ang'], d['size'], d.get('push', False))
            elif kind == 'turn':
                sym += turn_over(pts[0][0], pts[0][1], 20 * d['size'])
            elif kind == 'pleat':
                dd = 'M' + ' L'.join('%.1f,%.1f' % q for q in pts)
                sym += path(dd, 'none', HALO, 8, 'opacity="0.85"') + path(dd, 'none', INK, 3.4)
                a, b = pts[-2], pts[-1]
                sym += head(b, math.atan2(b[1] - a[1], b[0] - a[0]))
            elif kind == 'cut' and d.get('dashed'):     # cut line printed as a grey dashed line
                sym += line(pts[0], pts[1], '#55524C', 2.4, 'stroke-dasharray="9 7" stroke-linecap="round"')
            elif kind == 'cut':
                sym += line(pts[0], pts[1], HALO, 7, 'opacity="0.85"') + line(pts[0], pts[1], MARK, 3.2)
            elif kind == 'scissors':
                sym += scissors(pts[0], d['ang'], d.get('size', 1.0))
            elif kind == 'brush':
                sym += brush(pts[0])
            elif kind == 'spline':
                dd = catmull(pts)
                sym += path(dd, 'none', HALO, 8, 'opacity="0.85"') + path(dd, 'none', INK, 3.2)
                if 'end' in d['heads']:
                    a, b = pts[-2], pts[-1]
                    sym += head(b, math.atan2(b[1] - a[1], b[0] - a[0]))
                if 'start' in d['heads']:
                    a, b = pts[1], pts[0]
                    sym += head(b, math.atan2(b[1] - a[1], b[0] - a[0]))
            elif kind == 'dcut':
                dd = 'M' + ' L'.join('%.1f,%.1f' % q for q in pts)
                sym += path(dd, 'none', HALO, 6.5, 'opacity="0.85"') + path(dd, 'none', MARK, 3, 'stroke-dasharray="9 6"')
            elif kind == 'polyl':
                dd = ' '.join('M' + ' L'.join('%.1f,%.1f' % P(q) for q in pl) for pl in d['lines'])
                layer += path(dd, 'none', d['col'], max(1.2, d['w'] * s))
            elif kind == 'epath':
                dd = ' '.join('M' + ' L'.join('%.1f,%.1f' % P(q) for q in pl) + ' Z' for pl in d['polys'])
                layer += path(dd, d['fill'], d['stroke'], d['w'], 'fill-rule="evenodd"')
            elif kind == 'inkpath':
                dd = ' '.join('M' + ' L'.join('%.1f,%.1f' % P(q) for q in pl) + ' Z' for pl in d['polys'])
                sym += path(dd, d.get('col') or INK, None, 0, 'fill-rule="evenodd"')
            elif kind == 'legend':
                sym += legend(pts[0], self.front)
        gr = ''
        if self.ground and not overlay:
            x0, y0, x1, y1 = self.bbox()
            (gx0, gy0), (gx1, gy1) = P((x0, y1)), P((x1, y1))
            gr = ground((gx0 + gx1) / 2, max(gy0, gy1) + 6, abs(gx1 - gx0) * 0.42, 18, 0.2)
        return f'{gr}<g filter="url(#tex)">{layer}</g>{sym}'


# ---------------------------------------------------------------- symbol drawings (output px)
def head(tip, ang, kind='valley', size=15):
    bx, by = tip[0] - math.cos(ang) * size, tip[1] - math.sin(ang) * size
    nx, ny = -math.sin(ang), math.cos(ang)
    a = (bx + nx * size * 0.5, by + ny * size * 0.5)
    b = (bx - nx * size * 0.5, by - ny * size * 0.5)
    if True:   # solid head for every fold arrow, as in the originals
        m = (bx + math.cos(ang) * 4, by + math.sin(ang) * 4)
        return poly([tip, a, m, b], HALO, HALO, 4) + poly([tip, a, m, b], INK, INK, 1)
    return poly([tip, a, (bx, by)], HALO, HALO, 5) + poly([tip, a, (bx, by)], BG, INK, 2.4)


def catmull(p):
    """smooth path through points p (Catmull-Rom -> cubic Bezier)"""
    s = f'M{p[0][0]:.1f},{p[0][1]:.1f}'
    for i in range(len(p) - 1):
        a, b, c, e = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]
        c1 = (b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6)
        c2 = (c[0] - (e[0] - b[0]) / 6, c[1] - (e[1] - b[1]) / 6)
        s += f' C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {c[0]:.1f},{c[1]:.1f}'
    return s


def small_arrow(p0, c, p1, kind='valley', heads=('end',), shorten=0.0, dashed=False):
    t0 = shorten
    a = _bez(p0, c, p1, t0)
    d = f'M{a[0]:.1f},{a[1]:.1f} Q{c[0]:.1f},{c[1]:.1f} {p1[0]:.1f},{p1[1]:.1f}'
    ex = 'stroke-dasharray="9 6"' if dashed else ''
    s = path(d, 'none', HALO, 8, 'opacity="0.85"') + path(d, 'none', INK, 3.2, ex)
    if 'end' in heads:
        s += head(p1, math.atan2(p1[1] - c[1], p1[0] - c[0]), kind)
    if 'start' in heads:
        s += head(p0, math.atan2(p0[1] - c[1], p0[0] - c[0]), kind)
    return s


def block_arrow(p, ang, size=1.0, push=False):
    """hollow block arrow: 'result / next' (or 'push here' when push=True)"""
    L, sw, hw = 40 * size, 9 * size, 17 * size
    pts_ = [(-L / 2, -sw), (L / 2 - hw, -sw), (L / 2 - hw, -hw), (L / 2, 0), (L / 2 - hw, hw), (L / 2 - hw, sw), (-L / 2, sw)]
    a = math.radians(ang)
    q = [(p[0] + x * math.cos(a) - y * math.sin(a), p[1] + x * math.sin(a) + y * math.cos(a)) for x, y in pts_]
    fill = '#FFFFFF' if not push else '#FCE9C8'
    return poly(q, HALO, HALO, 6) + poly(q, fill, INK, 2.6)


def scissors(p, ang, size=1.0):
    x, y = p
    g = (f'<g transform="translate({x:.1f} {y:.1f}) rotate({ang}) scale({size})">'
         f'<circle cx="-14" cy="-7" r="7" fill="{BG}" stroke="{INK}" stroke-width="2.6"/>'
         f'<circle cx="-14" cy="7" r="7" fill="{BG}" stroke="{INK}" stroke-width="2.6"/>'
         f'<path d="M-8,-4 L16,6 M-8,4 L16,-6" stroke="{INK}" stroke-width="3" stroke-linecap="round"/></g>')
    return g


def brush(p):
    x, y = p
    return (f'<g transform="translate({x:.1f} {y:.1f}) rotate(-35)">'
            f'<rect x="-7" y="-46" width="14" height="40" rx="7" fill="{MARK}"/>'
            f'<rect x="-6" y="-8" width="12" height="9" fill="#C9CED6"/>'
            f'<path d="M-8,1 C-10,14 -4,24 6,30 C4,22 9,12 8,1 Z" fill="#202128"/></g>')


def legend(p, col):
    x, y = p
    return (f'<g><rect x="{x - 110:.1f}" y="{y - 13:.1f}" width="24" height="24" rx="3" fill="{IVORY}" stroke="{INK}" stroke-width="1.8"/>'
            f'<rect x="{x - 80:.1f}" y="{y - 13:.1f}" width="24" height="24" rx="3" fill="{col}" stroke="{INK}" stroke-width="1.8"/>'
            f'<text x="{x - 46:.1f}" y="{y + 7:.1f}" font-family="Helvetica, Arial, sans-serif" font-size="21" fill="{INK}">(210×210 mm)</text></g>')


def overlay_svg(fig, png_path, w, h):
    """SVG of the original image with the traced geometry on top (self-check)."""
    import base64
    b64 = base64.b64encode(open(png_path, 'rb').read()).decode()
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}">'
            f'<image width="{w}" height="{h}" href="data:image/png;base64,{b64}" opacity="0.55"/>'
            f'{fig.svg((1, 0, 0), overlay=True)}</svg>')
