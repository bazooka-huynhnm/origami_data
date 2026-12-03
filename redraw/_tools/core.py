"""Shared drawing helpers: palette, SVG defs (paper texture, shadows), symbols, step badge."""
import math

W = 800
BG = "#FBF7EF"          # cream background
IVORY = "#F5F1E8"       # back (white) side of the paper
INK = "#1E2433"         # line / arrow ink
HALO = "#FFFDF8"        # light halo under symbols so they read on dark paper

# ---------------------------------------------------------------- colour utils

def _rgb(h):
    h = h.lstrip('#')
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]


def _hex(c):
    return '#%02X%02X%02X' % tuple(max(0, min(255, int(round(v)))) for v in c)


def shade(h, f):
    """f<1 darkens (multiply), f>1 lightens toward white."""
    c = _rgb(h)
    if f <= 1:
        return _hex([v * f for v in c])
    t = f - 1
    return _hex([v + (255 - v) * t for v in c])


def mix(a, b, t):
    ca, cb = _rgb(a), _rgb(b)
    return _hex([x + (y - x) * t for x, y in zip(ca, cb)])


# ---------------------------------------------------------------- svg helpers

def pts(points):
    return ' '.join('%.1f,%.1f' % (x, y) for x, y in points)


def poly(points, fill, stroke=None, sw=1.2, extra=''):
    s = f'<polygon points="{pts(points)}" fill="{fill}"'
    if stroke:
        s += f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"'
    return s + f' {extra}/>'


def path(d, fill='none', stroke=None, sw=1.2, extra=''):
    s = f'<path d="{d}" fill="{fill}"'
    if stroke:
        s += f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"'
    return s + f' {extra}/>'


def line(p, q, stroke, sw=1.2, extra=''):
    cap = '' if 'stroke-linecap' in extra else 'stroke-linecap="round" '
    return (f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" '
            f'stroke="{stroke}" stroke-width="{sw}" {cap}{extra}/>')


DEFS = f'''
<defs>
  <!-- paper fibre: feTurbulence + feColorMatrix, ~10-20% -->
  <filter id="tex" filterUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{W}" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves="3" seed="11" result="n"/>
    <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0.32 0 0 0 -0.15" result="dk"/>
    <feColorMatrix in="n" type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  -0.5 0 0 0 0.27" result="lt"/>
    <feTurbulence type="fractalNoise" baseFrequency="0.05 0.9" numOctaves="2" seed="4" result="f"/>
    <feColorMatrix in="f" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0.3 0 0 0 -0.13" result="fib"/>
    <feMerge result="grain"><feMergeNode in="dk"/><feMergeNode in="lt"/><feMergeNode in="fib"/></feMerge>
    <feComposite in="grain" in2="SourceAlpha" operator="in" result="g2"/>
    <feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="g2"/></feMerge>
  </filter>
  <!-- soft shadow where paper layers overlap -->
  <filter id="sh" x="-20%" y="-20%" width="140%" height="140%" color-interpolation-filters="sRGB">
    <feDropShadow dx="1.2" dy="2.2" stdDeviation="2.6" flood-color="#3A2A18" flood-opacity="0.22"/>
  </filter>
  <filter id="shs" x="-20%" y="-20%" width="140%" height="140%" color-interpolation-filters="sRGB">
    <feDropShadow dx="0.6" dy="1.4" stdDeviation="2" flood-color="#2A1E10" flood-opacity="0.18"/>
  </filter>
  <filter id="blur8" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="9"/></filter>
</defs>'''


def svg_doc(body, step, accent, plain=False):
    if plain:   # white page, the model only: no cream ground, no step badge, no ground shadow
        import re
        body = re.sub(r'<ellipse [^>]*filter="url\(#blur8\)"/>', '', body.replace(BG, '#FFFFFF'))
        body = re.sub(r'<rect [^>]*fill="#ECE8DE"[^>]*/>', '', body)     # photo card behind redrawn photos
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {W}" width="{W}" height="{W}">'
                f'{DEFS}<rect width="{W}" height="{W}" fill="#FFFFFF"/>{body}</svg>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {W}" width="{W}" height="{W}">'
            f'{DEFS}<rect width="{W}" height="{W}" fill="{BG}"/>'
            f'{body}{badge(step, accent)}</svg>')


def badge(n, accent):
    # step number kept (content of the original), restyled as a tag in the corner
    return (f'<g><rect x="34" y="34" width="92" height="66" rx="18" fill="{INK}"/>'
            f'<rect x="34" y="88" width="92" height="12" rx="6" fill="{accent}"/>'
            f'<rect x="34" y="82" width="92" height="12" fill="{INK}"/>'
            f'<text x="80" y="80" text-anchor="middle" font-family="Helvetica, Arial, sans-serif" '
            f'font-weight="700" font-size="40" fill="{BG}">{n}</text></g>')


def ground(cx, cy, rx, ry, op=0.22):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="#4A3B28" opacity="{op}" filter="url(#blur8)"/>'


# ---------------------------------------------------------------- symbols

def valley(p, q, extend=0):
    """Valley fold: dashed line (— — —)."""
    if extend:
        dx, dy = q[0] - p[0], q[1] - p[1]
        L = math.hypot(dx, dy)
        ux, uy = dx / L, dy / L
        p = (p[0] - ux * extend, p[1] - uy * extend)
        q = (q[0] + ux * extend, q[1] + uy * extend)
    return (line(p, q, HALO, 8.5, 'stroke-dasharray="17 9" stroke-linecap="butt" opacity="0.8"') +
            line(p, q, INK, 4.2, 'stroke-dasharray="17 9" stroke-linecap="butt"'))


def mountain(p, q):
    """Mountain fold: dash-dot (— · — ·)."""
    return (line(p, q, HALO, 8.5, 'stroke-dasharray="18 6 3 6" stroke-linecap="butt" opacity="0.8"') +
            line(p, q, INK, 4.2, 'stroke-dasharray="18 6 3 6" stroke-linecap="butt"'))


def crease(p, q, col):
    """Existing crease (folded then unfolded): thin, slightly dark line."""
    return line(p, q, col, 1.6, 'opacity="0.75"')


def _head(tip, ang, kind='valley', size=21):
    """Arrowhead at tip pointing along angle ang (radians)."""
    bx, by = tip[0] - math.cos(ang) * size, tip[1] - math.sin(ang) * size
    nx, ny = -math.sin(ang), math.cos(ang)
    a = (bx + nx * size * 0.5, by + ny * size * 0.5)
    b = (bx - nx * size * 0.5, by - ny * size * 0.5)
    if kind == 'valley':   # filled, symmetric head = fold in front
        return (poly([tip, a, (bx + math.cos(ang) * 5, by + math.sin(ang) * 5), b], HALO, HALO, 5) +
                poly([tip, a, (bx + math.cos(ang) * 5, by + math.sin(ang) * 5), b], INK, INK, 1.2))
    # mountain: hollow half head = fold behind
    return (poly([tip, a, (bx, by)], HALO, HALO, 6) + poly([tip, a, (bx, by)], 'none', INK, 3.2))


def _bez(p0, c, p1, t):
    return ((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p1[0],
            (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p1[1])


def arrow(p0, c, p1, heads=('end',), kind='valley'):
    """Curved fold arrow (quadratic bezier) with arrowhead(s)."""
    # shorten the drawn curve slightly where heads sit
    t0 = 0.06 if 'start' in heads else 0.0
    t1 = 0.94 if 'end' in heads else 1.0
    a = _bez(p0, c, p1, t0)
    b = _bez(p0, c, p1, t1)
    # control for the sub-curve
    def sub(t0, t1):
        # blossom of quadratic on [t0,t1]
        def lerp(u, v, t): return (u[0] + (v[0] - u[0]) * t, u[1] + (v[1] - u[1]) * t)
        q0 = lerp(p0, c, t0); q1 = lerp(c, p1, t0)
        cc = lerp(q0, q1, t1)
        r0 = lerp(p0, c, t1); r1 = lerp(c, p1, t1)
        cc2 = lerp(r0, r1, t0)
        return ((cc[0] + cc2[0]) / 2, (cc[1] + cc2[1]) / 2)
    cc = sub(t0, t1)
    d = f'M{a[0]:.1f},{a[1]:.1f} Q{cc[0]:.1f},{cc[1]:.1f} {b[0]:.1f},{b[1]:.1f}'
    s = path(d, 'none', HALO, 10, 'opacity="0.8"') + path(d, 'none', INK, 4.4)
    if 'end' in heads:
        ang = math.atan2(p1[1] - c[1], p1[0] - c[0])
        s += _head(p1, ang, kind)
    if 'start' in heads:
        ang = math.atan2(p0[1] - c[1], p0[0] - c[0])
        s += _head(p0, ang, kind)
    return s


def turn_over(cx, cy, r=34):
    """Turn-over symbol: looping arrow."""
    d = (f'M{cx - r * 1.5:.1f},{cy + r * 0.55:.1f} '
         f'C{cx - r * 1.2:.1f},{cy - r * 1.25:.1f} {cx + r * 0.9:.1f},{cy - r * 1.25:.1f} {cx + r * 0.55:.1f},{cy + r * 0.2:.1f} '
         f'C{cx + r * 0.3:.1f},{cy + r * 1.25:.1f} {cx - r * 0.75:.1f},{cy + r * 1.1:.1f} {cx - r * 0.45:.1f},{cy - r * 0.05:.1f} '
         f'C{cx - r * 0.2:.1f},{cy - r * 0.9:.1f} {cx + r * 1.2:.1f},{cy - r * 0.95:.1f} {cx + r * 1.55:.1f},{cy - r * 0.05:.1f}')
    tip = (cx + r * 1.75, cy + r * 0.42)
    s = path(d, 'none', HALO, 10, 'opacity="0.8"') + path(d, 'none', INK, 4.4)
    s += _head(tip, math.atan2(r * 0.47, r * 0.2), 'valley', 22)
    return s
