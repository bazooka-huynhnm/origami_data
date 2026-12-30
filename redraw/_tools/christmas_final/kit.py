"""Matte paper SVG kit (flat tones, fibre grain, no gloss) for the finished Christmas pictures. Light comes from the top left."""
import math, random, itertools

def _rgb(h): return [int(h[i:i+2], 16) for i in (1, 3, 5)]
def mix(a, b, t):
    a, b = _rgb(a), _rgb(b)
    return '#%02X%02X%02X' % tuple(round(x+(y-x)*t) for x, y in zip(a, b))
def shade(c, v):
    """v>0 lighter (warm white), v<0 darker (deep violet, keeps colours lively)."""
    return mix(c, '#FFFDF4', min(v, 1)) if v >= 0 else mix(c, '#35103F', min(-v, 1))
def lerp(a, b, t): return (a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t)
def mid(a, b): return lerp(a, b, .5)
def pol(c, r, deg): return (c[0]+r*math.sin(math.radians(deg)), c[1]-r*math.cos(math.radians(deg)))
def mir(pts, cx): return [(2*cx-x, y) for x, y in pts]
def quad(q, u, v): return lerp(lerp(q[0], q[1], u), lerp(q[3], q[2], u), v)

GOLD = '#E9B23C'
TONE = .55       # facet contrast
SPOTS = False   # scattered stars / dots / snowflakes printed on the paper

def snowflake(x, y, r, col, w=1.6, op=1):
    s = ''
    for k in range(6):
        t = pol((x, y), r, 60*k); s += f'M{x:.1f},{y:.1f}L{t[0]:.1f},{t[1]:.1f}'
        for f, l in ((.5, .3), (.75, .22)):
            b = pol((x, y), r*f, 60*k)
            for a in (-55, 55):
                e = pol(b, r*l, 60*k+a); s += f'M{b[0]:.1f},{b[1]:.1f}L{e[0]:.1f},{e[1]:.1f}'
    return f'<path d="{s}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" opacity="{op}"/>'
def star(x, y, r, col, n=5, k=.45, op=1, rot=0):
    p = [pol((x, y), r if i % 2 == 0 else r*k, rot+180*i/n) for i in range(2*n)]
    return f'<path d="M{"L".join(f"{a:.1f},{b:.1f}" for a, b in p)}Z" fill="{col}" opacity="{op}" stroke="{col}" stroke-width="{r*.12:.2f}" stroke-linejoin="round"/>'
def sparkle(x, y, r, col, op=1):
    k = r*.14
    return (f'<path d="M{x},{y-r}Q{x+k},{y-k} {x+r},{y}Q{x+k},{y+k} {x},{y+r}Q{x-k},{y+k} {x-r},{y}Q{x-k},{y-k} {x},{y-r}Z" fill="{col}" opacity="{op}"/>')

class Pic:
    def __init__(s, bg, size=600):
        s.bg, s.size = bg, size
        s.defs, s.body, s.pts, s.layer = [], [], [], None
        s.n = itertools.count(); s.pats = {}
    def out(s, x): (s.layer if s.layer is not None else s.body).append(x)
    def raw(s, x, pts=()): s.pts += pts; s.out(x)
    # --- layers: each is one sheet that drops a soft shadow on what lies below
    def begin(s): s.layer = []
    def end(s, sh=1):
        g = ''.join(s.layer); s.layer = None
        s.body.append(f'<g filter="url(#sh{sh})">{g}</g>' if sh else g)
    def grad(s, p, q, stops, op=None):
        """matte paper: no gradients, take the middle tone."""
        return min(stops, key=lambda t: abs(t[0]-.5))[1]
    def rad(s, c, r, stops): return min(stops, key=lambda t: abs(t[0]-.5))[1]
    def pat(s, kind, col, sc=1, rot=0):
        k = (kind, col, sc, rot)
        if k not in s.pats:
            i = s.pats[k] = f'p{next(s.n)}'
            if kind == 'snow': w, m = 64, snowflake(16, 16, 12, col, 1.7)+snowflake(48, 48, 9, col, 1.5)+f'<circle cx="48" cy="14" r="2.2" fill="{col}"/><circle cx="16" cy="48" r="2.2" fill="{col}"/>'
            if kind == 'star': w, m = 52, star(13, 13, 7.5, col)+star(39, 39, 5.5, col, rot=20)+f'<circle cx="39" cy="12" r="1.8" fill="{col}"/><circle cx="13" cy="39" r="1.8" fill="{col}"/>'
            if kind == 'dot': w, m = 30, f'<circle cx="7.5" cy="7.5" r="3" fill="{col}"/><circle cx="22.5" cy="22.5" r="3" fill="{col}"/>'
            if kind == 'wave':
                w = 40; m = ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{col}" stroke-width="1.5"/>' for x, y in ((20, 20),) for r in (18, 12, 6))
            if kind == 'line': w, m = 14, f'<path d="M0,7H14" stroke="{col}" stroke-width="1.6"/>'
            if kind == 'grid': w, m = 26, f'<path d="M0,0L26,26M26,0L0,26" stroke="{col}" stroke-width="1.3"/><circle cx="13" cy="13" r="2.4" fill="{col}"/>'
            s.defs.append(f'<pattern id="{i}" width="{w}" height="{w}" patternUnits="userSpaceOnUse" patternTransform="rotate({rot}) scale({sc})">{m}</pattern>')
        return f'url(#{s.pats[k]})'
    # --- one facet of paper
    def face(s, pts, col, l=0, d=None, g=0, pat=None, pop=.5, line=1.5, fit=True, path=None):
        """One flat matte facet; l = lightness, halved so neighbouring facets differ by about 8-15%."""
        if fit: s.pts += pts
        P = path or 'M'+'L'.join(f'{x:.1f},{y:.1f}' for x, y in pts)+'Z'
        o = f'<path d="{P}" fill="{shade(col, l*TONE)}"/>'
        if pat and (pat[0] == 'line' or SPOTS): o += f'<path d="{P}" fill="{s.pat(*pat)}" opacity="{pop}"/>'
        o += f'<path d="{P}" fill="none" stroke="{shade(col, -.55)}" stroke-width="{max(line, .9)*1.15:.2f}" stroke-linejoin="round" opacity=".75"/>'
        s.out(o)
    def crease(s, *p, col='#35103F', op=.28, w=1.3):
        D = ''.join(f'{"L" if i else "M"}{x:.1f},{y:.1f}' for i, (x, y) in enumerate(p))
        s.out(f'<path d="{D}" fill="none" stroke="{col}" stroke-width="{w}" opacity="{op}" stroke-linecap="round"/>')
    def goldline(s, *p, w=3, close=False):
        s.pts += p
        D = 'M'+'L'.join(f'{x:.1f},{y:.1f}' for x, y in p)+('Z' if close else '')
        s.out(f'<path d="{D}" fill="none" stroke="#DDA63A" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>')
    def ball(s, x, y, r, col, cap=False, fit=False):
        """paper disc creased down the middle"""
        if fit: s.pts += [(x-r, y-r), (x+r, y+r)]
        o = f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{shade(col, .08)}"/><path d="M{x:.1f},{y-r:.1f}A{r},{r} 0 0 1 {x:.1f},{y+r:.1f}Z" fill="{shade(col, -.1)}"/><circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="none" stroke="{shade(col, -.5)}" stroke-width="1" opacity=".7"/>'
        if cap: o = f'<rect x="{x-r*.25:.1f}" y="{y-r*1.22:.1f}" width="{r*.5:.1f}" height="{r*.34:.1f}" rx="1" fill="#C98F2A"/>'+o
        s.out(f'<g filter="url(#sh1)">{o}</g>')
    def pompom(s, x, y, r, col='#FFFFFF'):
        """two scalloped paper discs"""
        s.pts += [(x-r, y-r), (x+r, y+r)]
        def disc(R, n, c):
            q = [pol((x, y), R*.9, 360*i/n) for i in range(n+1)]; a = R*.9*math.sin(math.pi/n)*1.05
            D = f'M{q[0][0]:.1f},{q[0][1]:.1f}'+''.join(f'A{a:.1f},{a:.1f} 0 0 1 {u:.1f},{v:.1f}' for u, v in q[1:])+'Z'
            return f'<path d="{D}" fill="{c}" stroke="#A9A4B8" stroke-width="1.2" stroke-linejoin="round"/>'
        s.out(f'<g filter="url(#sh2)">{disc(r, 14, "#F1EEF0")}{disc(r*.62, 10, "#FFFFFF")}</g>')
    def bow(s, x, y, k, col=GOLD, rot=0):
        d, m, h = shade(col, -.35), col, shade(col, .45)
        g1 = s.grad((-70, -40), (0, 10), [(0, h), (.5, m), (1, d)]); g2 = s.grad((70, -40), (0, 10), [(0, h), (.5, m), (1, d)])
        t = s.grad((0, 0), (0, 70), [(0, d), (.35, m), (1, h)]); st = f'stroke="{shade(col, -.55)}" stroke-width="1.2" stroke-linejoin="round"'
        s.out(f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot}) scale({k})" filter="url(#sh2)">'
              f'<path d="M-4,4C-16,26 -34,44 -52,58L-40,62L-36,74C-18,56 -4,34 4,8Z" fill="{t}" {st}/><path d="M4,4C16,26 34,44 52,58L40,62L36,74C18,56 4,34 -4,8Z" fill="{t}" {st}/>'
              f'<path d="M0,0C-22,-38 -62,-52 -74,-34C-84,-14 -52,14 0,4Z" fill="{g1}" {st}/><path d="M0,0C22,-38 62,-52 74,-34C84,-14 52,14 0,4Z" fill="{g2}" {st}/>'
              f'<path d="M-8,0C-28,-20 -50,-30 -62,-26C-56,-10 -30,2 -8,3Z" fill="{d}" opacity=".6"/><path d="M8,0C28,-20 50,-30 62,-26C56,-10 30,2 8,3Z" fill="{d}" opacity=".6"/>'
              f'<rect x="-12" y="-11" width="24" height="23" rx="8" fill="{m}" {st}/><path d="M-7,-6Q0,-10 7,-6" stroke="{h}" stroke-width="3" fill="none" stroke-linecap="round"/></g>')
    def holly(s, x, y, k=1, rot=0):
        leaf = 'M0,0Q6,-14 14,-10Q18,-24 28,-18Q34,-30 46,-24Q58,-22 66,-8Q56,2 46,4Q38,14 28,8Q18,14 14,6Q6,8 0,0Z'
        o = ''
        for a, c in ((-28, '#1F8A56'), (180+28, '#176F45')):
            o += f'<g transform="rotate({a})"><path d="{leaf}" fill="{c}" stroke="#0F5233" stroke-width="1"/><path d="M4,-2Q30,-12 60,-9" stroke="#8FD9A8" stroke-width="1.6" fill="none" opacity=".8"/></g>'
        for cx, cy in ((-8, 2), (8, 3), (0, -10)):
            o += f'<circle cx="{cx}" cy="{cy}" r="8.5" fill="#D3202F"/><circle cx="{cx-2.6}" cy="{cy-3}" r="2.6" fill="#fff" opacity=".85"/>'
        s.out(f'<g transform="translate({x},{y}) rotate({rot}) scale({k})" filter="url(#sh1)">{o}</g>')
    def ground(s, c, rx, ry, op=.3): pass
    def ribbon(s, q, axis, col, a=.43, b=.57):
        """band across quad q; axis 'u' runs along v, 'v' runs along u."""
        p = [quad(q, a, 0), quad(q, b, 0), quad(q, b, 1), quad(q, a, 1)] if axis == 'u' else [quad(q, 0, a), quad(q, 1, a), quad(q, 1, b), quad(q, 0, b)]
        s.face(p, col, 0, g=.2, line=1)
    def svg(s, scene=True, seed=1):
        xs, ys = [p[0] for p in s.pts], [p[1] for p in s.pts]
        w, h = max(xs)-min(xs), max(ys)-min(ys); k = min(s.size/w, s.size/h)
        cx, cy = (max(xs)+min(xs))/2, (max(ys)+min(ys))/2
        o = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 800" width="800" height="800"><defs>'
        for i, (dx, dy, b, a) in {1: (.8, 1.6, 2, .18), 2: (1.2, 2.4, 3, .22), 3: (1.6, 3.2, 4, .25)}.items():
            o += f'<filter id="sh{i}" x="-30%" y="-30%" width="160%" height="170%" color-interpolation-filters="sRGB"><feDropShadow dx="{dx}" dy="{dy}" stdDeviation="{b}" flood-color="#2B1B4A" flood-opacity="{a}"/></filter>'
        o += ('<filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="5"/></filter><filter id="blur" x="-60%" y="-150%" width="220%" height="400%"><feGaussianBlur stdDeviation="16"/></filter>'
              '<filter id="tex" filterUnits="userSpaceOnUse" x="-100" y="-100" width="1000" height="1000" color-interpolation-filters="sRGB">'
              '<feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves="3" seed="11" result="n"/><feColorMatrix in="n" type="matrix" values="0 0 0 0 .15  0 0 0 0 .1  0 0 0 0 .1  .3 0 0 0 -.135" result="dk"/>'
              '<feTurbulence type="fractalNoise" baseFrequency="0.05 0.9" numOctaves="2" seed="4" result="f"/><feColorMatrix in="f" type="matrix" values="0 0 0 0 .15  0 0 0 0 .1  0 0 0 0 .1  .32 0 0 0 -.135" result="fib"/><feColorMatrix in="f" type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 .3 0 0 -.125" result="lt"/>'
              '<feMerge result="g"><feMergeNode in="dk"/><feMergeNode in="fib"/><feMergeNode in="lt"/></feMerge><feComposite in="g" in2="SourceAlpha" operator="in" result="t"/><feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="t"/></feMerge></filter>')
        o += ''.join(s.defs)+'</defs>'
        if scene:
            o += '<rect width="800" height="800" fill="#FFFFFF"/>'
        return o+f'<g transform="translate(400,404) scale({k:.4f}) translate({-cx:.2f},{-cy:.2f})"><g filter="url(#tex)">{"".join(s.body)}</g></g></svg>'
