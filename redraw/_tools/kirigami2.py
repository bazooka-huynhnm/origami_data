"""Kirigami models, batch 2 (everything except double_sakura / directions).

Most models share their folding steps with another model, so the folding diagrams are
drawn once (series A = double sakura steps 1-7, series B = directions steps 1-3,
series C = five steps drawn here).  The cutting template and the finished cut-out are
vectorised from each model's own original image and redrawn in the house style:
  * template: wedge outline (fitted triangle) + kept regions (white) on grey (= cut away)
  * result:   alpha outline of the photo, recoloured as matte paper with fold creases
Needs numpy / scikit-image / pillow (run generate.py with the venv python).
"""
import json, math, os
from diagram import Fig
from core import shade, ground, INK
import kirigami as K

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'images', 'kirigami')
DATA = os.path.join(HERE, 'data')
DIAG, CUT = K.DIAG, K.CUT


def _img(name):
    import numpy as np
    from PIL import Image
    im = Image.open(os.path.join(SRC, name + '.webp')).convert('RGBA')
    bg = Image.new('RGBA', im.size, (255, 255, 255, 255))
    rgba = np.asarray(im).astype(float)
    rgb = np.asarray(Image.alpha_composite(bg, im).convert('RGB')).astype(float)
    return rgb, rgba[..., 3]


def _contours(mask, sigma=0.7, tol=0.7, min_area=14):
    import numpy as np
    from skimage import measure, filters
    m = filters.gaussian(mask.astype(float), sigma) if sigma else mask.astype(float)
    m = np.pad(m, 2)
    out = []
    for c in measure.find_contours(m, 0.5):
        c = measure.approximate_polygon(c, tolerance=tol)
        if len(c) < 4:
            continue
        x, y = c[:, 1] - 2, c[:, 0] - 2
        area = 0.5 * abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1)))
        if area < min_area:
            continue
        out.append([(round(float(a), 1), round(float(b), 1)) for a, b in zip(x, y)])
    return out


def centerlines(mask, min_len=10, tol=0.9, smooth=2):
    """thin strokes -> smooth open/closed polylines along their middle (skeleton walk)"""
    import numpy as np
    from skimage.morphology import skeletonize
    from skimage import measure
    sk = skeletonize(mask)
    on = set(zip(*np.nonzero(sk)))
    def nbrs(p):
        y, x = p
        return [(y + dy, x + dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dy or dx) and (y + dy, x + dx) in on]
    deg = {p: len(nbrs(p)) for p in on}
    seen, paths = set(), []
    def walk(a, b):
        path = [a, b]; seen.add(frozenset((a, b)))
        while deg[path[-1]] == 2:
            nx = [q for q in nbrs(path[-1]) if frozenset((path[-1], q)) not in seen]
            if not nx:
                break
            seen.add(frozenset((path[-1], nx[0]))); path.append(nx[0])
        return path
    for p in [q for q in on if deg[q] != 2]:
        for q in nbrs(p):
            if frozenset((p, q)) not in seen:
                paths.append(walk(p, q))
    for p in on:                                   # closed loops
        for q in nbrs(p):
            if frozenset((p, q)) not in seen:
                paths.append(walk(p, q))
    out = []
    for pth in paths:
        if len(pth) < min_len:
            continue
        c = measure.approximate_polygon(np.array([(x, y) for y, x in pth], float), tolerance=tol).tolist()
        for _ in range(smooth):
            if len(c) < 3:
                break
            c = [c[0]] + [q for i in range(len(c) - 1) for q in (
                (0.75 * c[i][0] + 0.25 * c[i + 1][0], 0.75 * c[i][1] + 0.25 * c[i + 1][1]),
                (0.25 * c[i][0] + 0.75 * c[i + 1][0], 0.25 * c[i][1] + 0.75 * c[i + 1][1]))] + [c[-1]]
        out.append([(round(x, 2), round(y, 2)) for x, y in c])
    return out


def _max_triangle(poly):
    best, tri = -1, None
    n = len(poly)
    for i in range(n):
        for j in range(i + 1, n):
            for k in range(j + 1, n):
                (ax, ay), (bx, by), (cx, cy) = poly[i], poly[j], poly[k]
                a = abs((bx - ax) * (cy - ay) - (cx - ax) * (by - ay))
                if a > best:
                    best, tri = a, [poly[i], poly[j], poly[k]]
    return tri


# ---------------------------------------------------------------------------- template
def analyze_template(name, outline=None, ignore=(), lines=False, white_t=236, sat_t=45, lines_lmax=120, grey_any=False, thin_white=False, smooth=0, strokes=False):
    """-> dict(outline=[...], kept=[[...]], ink=[[...]])  (cached in data/<name>.json)"""
    fn = os.path.join(DATA, name + '.json')
    if os.path.exists(fn):
        return json.load(open(fn))
    import numpy as np
    from scipy import ndimage
    from skimage import measure, morphology, draw
    rgb, _ = _img(name)
    H, W = rgb.shape[:2]
    R, G, B = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    L = 0.3 * R + 0.59 * G + 0.11 * B
    sat = rgb.max(2) - rgb.min(2)
    col = sat > sat_t
    for poly in ignore:                       # e.g. scissors drawn over the paper
        rr, cc = draw.polygon([p[1] for p in poly], [p[0] for p in poly], (H, W))
        col[rr, cc] = True
    dark = (L < 120) & ~col
    cand = (L >= 120) & (L < white_t) & ~col
    hist = np.bincount(L[cand & (sat < 25)].astype(int), minlength=256)
    g0 = int(hist.argmax())                   # tone of the grey (cut-away) fill
    grey = cand & (np.abs(L - g0) < 14)        # anti-aliased ink edges stay 'unknown'
    if grey_any:                               # several grey tones in the template
        grey = (L > 150) & (L < white_t) & (sat < 25) & ~col
    white = (L >= white_t) & ~col
    if outline is None:
        m = morphology.binary_closing(cand | dark, morphology.disk(4))
        lab = measure.label(m)
        sizes = np.bincount(lab.ravel()); sizes[0] = 0
        big = lab == sizes.argmax()
        hull = morphology.convex_hull_image(big)
        c = max(measure.find_contours(np.pad(hull.astype(float), 1), 0.5), key=len)
        c = measure.approximate_polygon(c, tolerance=2.5)
        poly = [(float(x) - 1, float(y) - 1) for y, x in c[:-1]]
        outline = _max_triangle(poly)
    if len(outline) == 3:                      # pull the fitted triangle in onto the ink line
        cx = sum(p[0] for p in outline) / 3; cy = sum(p[1] for p in outline) / 3
        outline = [(x + (cx - x) * 2.0 / math.dist((x, y), (cx, cy)), y + (cy - y) * 2.0 / math.dist((x, y), (cx, cy)))
                   for x, y in outline]
    rr, cc = draw.polygon([p[1] for p in outline], [p[0] for p in outline], (H, W))
    inside = np.zeros((H, W), bool); inside[rr, cc] = True
    # unknown pixels (outline ink, pencil, anti-aliasing) take the label of the nearest grey / white pixel
    # signed field: >0 nearer to white than to grey -> zero level runs along the middle of the ink line
    from skimage import filters
    white = morphology.remove_small_objects(white & inside, max_size=6)
    field = ndimage.distance_transform_edt(~grey) - ndimage.distance_transform_edt(~white)
    field = np.clip(field, -6, 6)
    field[~inside] = -1.5
    field = filters.gaussian(np.pad(field, 3, constant_values=-6), 1.4)
    kept = []
    for c in measure.find_contours(field, 0.0):
        c = measure.approximate_polygon(c, tolerance=0.45)
        if len(c) < 4:
            continue
        x, y = c[:, 1] - 3, c[:, 0] - 3
        area = 0.5 * abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1)))
        per = np.hypot(np.diff(x), np.diff(y)).sum() + 1e-6
        if area < 14 or area / per < 0.7:      # specks and hair-thin slivers along the edge
            continue
        kept.append([(round(float(a), 2), round(float(b), 2)) for a, b in zip(x, y)])
    kept = [K.clip_convex(p, outline) if len(outline) == 3 else p for p in kept]
    kept = [p for p in kept if len(p) > 2]
    ink = []
    er = ndimage.binary_erosion(inside, iterations=5)
    near_white = ndimage.binary_dilation(white, iterations=4)
    lines_in_grey = _contours(dark & er & ~near_white, sigma=0.7, tol=0.5, min_area=10)
    if lines:   # drawn cut lines (templates that show the cut path as a line, not as white)
        kept = []
        er = ndimage.binary_erosion(inside, iterations=5)
        ink = _contours((L < lines_lmax) & ~col & er, sigma=0.8, tol=0.5, min_area=6)
    if thin_white:   # hair-thin white cut bands: trace the bright strokes directly
        kept = _contours((L > g0 + 12) & ~col & er, sigma=0.6, tol=0.5, min_area=6)
        lines_in_grey = []
    if smooth:       # clean, hand-drawn-looking curves: simplify, then Chaikin corner cutting
        sm = []
        for pl in kept:
            c = measure.approximate_polygon(np.array(pl + [pl[0]]), tolerance=1.1)[:-1].tolist()
            for _ in range(smooth):
                c = [q for i in range(len(c)) for q in (
                    (0.75 * c[i][0] + 0.25 * c[(i + 1) % len(c)][0], 0.75 * c[i][1] + 0.25 * c[(i + 1) % len(c)][1]),
                    (0.25 * c[i][0] + 0.75 * c[(i + 1) % len(c)][0], 0.25 * c[i][1] + 0.75 * c[(i + 1) % len(c)][1]))]
            sm.append([(round(x, 2), round(y, 2)) for x, y in c])
        kept = [K.clip_convex(p, outline) if len(outline) == 3 else p for p in sm]
    sdark, swhite = [], []
    if strokes:      # draw drawn lines as clean centre strokes instead of traced blobs
        from skimage import morphology as mo
        er8 = ndimage.binary_erosion(inside, iterations=6)
        if lines:
            dk = (L < lines_lmax) & ~col & er8
            sdark = centerlines(mo.binary_closing(dk, mo.disk(2)), min_len=12)
            ink = []
        else:
            sdark = centerlines(dark & er8 & ~near_white, min_len=12)
            lines_in_grey = []
        if thin_white:
            swhite = centerlines(mo.binary_closing((L > g0 + 12) & ~col & er8, mo.disk(2)), min_len=12)
            kept = []
    d = dict(size=[W, H], outline=[list(p) for p in outline], kept=kept, ink=ink, sdark=sdark, swhite=swhite,
             lines=[] if lines else lines_in_grey)
    json.dump(d, open(fn, 'w'))
    return d


def _plum_pre(f):
    f.paper([(155, 140), (190, 103), (228, 133)], 'f', k=0.9, sh=True)
    f.paper([(110, 115), (195, 158), (277, 120), (192, 362)], 'f', sh=True)
    f.edge((133, 183), (277, 120)); f.edge((133, 183), (262, 165))
    f.dcut((132, 190), (160, 186), (190, 191), (212, 205), (228, 222), (234, 234), (200, 340))
    f.dcut((140, 201), (166, 198), (192, 204), (210, 218), (220, 236), (197, 322))
    f.dcut((190, 330), (190, 292), (183, 288), (183, 278), (190, 273), (197, 278), (197, 288), (190, 292))
    f.dcut((172, 330), (172, 292), (166, 286), (168, 277), (176, 276))


PRE = {'plum': _plum_pre}


def template_fig(name, scissors=None, dots=(0, 1, 2), pre=None, paper=CUT, kept_w=1.9, stroke_col='#2A2620', **kw):
    d = analyze_template(name, **kw)
    pre = PRE.get(pre, pre)
    o = [tuple(p) for p in d['outline']]
    f = Fig(DIAG)
    if pre:
        pre(f)
    else:
        f.paper(o, col=paper, sh=True)
    if d['kept']:
        f.epath([[tuple(q) for q in p] for p in d['kept']], '#FFFFFF', '#2A2620', kept_w)
    sc = max(d['size']) / 480
    if d.get('swhite'):
        f.polyl([[tuple(q) for q in p] for p in d['swhite']], '#FFFFFF', 3.2 * sc)
    if d.get('sdark'):
        f.polyl([[tuple(q) for q in p] for p in d['sdark']], stroke_col, 1.9 * sc)
    if d.get('lines'):
        f.epath([[tuple(q) for q in p] for p in d['lines']], '#2A2620', None, 0)
    if d['ink']:
        f.inkpath([[tuple(q) for q in p] for p in d['ink']], col='#0F7F82')
    for i in dots:
        if len(o) == 3:
            f.dotline(o[i], o[(i + 1) % 3])
    if scissors is None:        # outside the wedge, beside the middle of its longest edge
        i = max(range(len(o)), key=lambda i: math.dist(o[i], o[(i + 1) % len(o)]))
        a, b = o[i], o[(i + 1) % len(o)]
        cx = sum(p[0] for p in o) / len(o); cy = sum(p[1] for p in o) / len(o)
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        nx, ny = mx - cx, my - cy; ln = math.hypot(nx, ny)
        scale = max(d['size']) / 480
        p = (mx + nx / ln * 34 * scale, my + ny / ln * 34 * scale)
        scissors = (p, math.degrees(math.atan2(-ny, -nx)))
    f.scissors(*scissors[:2], size=scissors[2] if len(scissors) > 2 else 1.9)
    return f


# ---------------------------------------------------------------------------- result
HOLE_SAT = {'four_petal_flower_5': 95}


def analyze_result(name):
    fn = os.path.join(DATA, name + '.json')
    if os.path.exists(fn):
        return json.load(open(fn))
    import numpy as np
    from skimage import morphology
    rgb, a = _img(name)
    m = a > 128
    if not name.startswith('angels'):          # white backdrop showing through the cut holes
        L = rgb.mean(2); sat = rgb.max(2) - rgb.min(2)
        m &= ~((L > 243) & (sat < 14))
        if name in HOLE_SAT:                   # light tint showing through the holes in the photo
            m &= sat > HOLE_SAT[name]
    m = morphology.remove_small_objects(m, max_size=60)
    polys = _contours(m, sigma=0.6, tol=0.9, min_area=30)
    d = dict(size=[int(m.shape[1]), int(m.shape[0])], polys=polys, fold0=_fold_axis(m))
    json.dump(d, open(fn, 'w'))
    return d


def _fold_axis(m, n_try=180):
    """angle (deg) of the strongest mirror axis through the centroid -> creases line up with the folds"""
    import numpy as np
    ys, xs = np.nonzero(m)
    cy, cx = ys.mean(), xs.mean()
    sel = np.random.default_rng(1).choice(len(xs), min(6000, len(xs)), replace=False)
    px, py = xs[sel] - cx, ys[sel] - cy
    H, W = m.shape
    best, ang = -1, 0.0
    for k in range(n_try):
        t = math.pi * k / n_try
        c, s = math.cos(2 * t), math.sin(2 * t)
        rx, ry = c * px + s * py + cx, s * px - c * py + cy
        ix, iy = np.clip(rx.round().astype(int), 0, W - 1), np.clip(ry.round().astype(int), 0, H - 1)
        score = m[iy, ix].mean()
        if score > best:
            best, ang = score, math.degrees(t)
    return ang


def result_body(name, col, n_folds):
    d = analyze_result(name)
    step = 180.0 / n_folds
    folds = [d['fold0'] + i * step for i in range(2 * n_folds)]
    return _traced(d, col, folds)


def _traced(d, col, folds, box=(70, 120, 730, 760)):
    xs = [x for p in d['polys'] for x, y in p]; ys = [y for p in d['polys'] for x, y in p]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    s = min((box[2] - box[0]) / (x1 - x0), (box[3] - box[1]) / (y1 - y0))
    tx = (box[0] + box[2]) / 2 - s * (x0 + x1) / 2
    ty = (box[1] + box[3]) / 2 - s * (y0 + y1) / 2
    dd = ' '.join('M' + ' L'.join('%.1f,%.1f' % (s * x + tx, s * y + ty) for x, y in p) + ' Z' for p in d['polys'])
    cx, cy = s * (x0 + x1) / 2 + tx, s * (y0 + y1) / 2 + ty
    R = max(x1 - x0, y1 - y0) * s * 0.75
    cr = ''.join(f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{cx + R * math.cos(math.radians(a)):.1f}" '
                 f'y2="{cy + R * math.sin(math.radians(a)):.1f}" stroke="#000" stroke-opacity="0.13" stroke-width="1.4"/>'
                 for a in folds)
    edge = shade(col, 0.6) if sum(int(col[i:i + 2], 16) for i in (1, 3, 5)) > 200 else '#11131A'
    return (f'<defs><clipPath id="cut"><path d="{dd}" clip-rule="evenodd"/></clipPath></defs>'
            + ground(cx, box[3] + 4, (box[2] - box[0]) * 0.36, 18, 0.14)
            + f'<g filter="url(#sh)"><g filter="url(#tex)"><path d="{dd}" fill="{col}" fill-rule="evenodd" '
              f'stroke="{edge}" stroke-width="1.2"/><g clip-path="url(#cut)">{cr}</g></g></g>')


# ---------------------------------------------------------------------------- series C folds (486px originals)
C_DESC = {
    1: "Giấy vuông một màu. Gấp đôi theo đường chéo: nửa dưới lên trên → tam giác.",
    2: "Gấp đôi tam giác: nửa phải sang trái.",
    3: "Chia góc dưới làm 3 phần: gấp phần bên phải sang trái.",
    4: "Gấp phần bên trái sang phải, chồng lên → hình nón hẹp nhiều lớp.",
    5: "Cắt ngang theo đường cắt, bỏ phần chóp phía trên.",
}


def series_c():
    """folds of the 486px series, built from the real crease lines: the right angle at V is split
    into three 30-degree parts, each flap is the mirror image of the paper across its crease."""
    from math import radians, cos, sin
    V, Lt, R = (232, 378), (0, 148), (462, 148)
    r = math.dist(V, R)

    def ray(deg, dist):
        return (V[0] + dist * cos(radians(deg)), V[1] - dist * sin(radians(deg)))

    def on_top(deg):                      # where the crease at angle deg meets the top edge
        return (V[0] + (V[1] - 148) / math.tan(radians(deg)), 148)
    P, X = on_top(75), on_top(105)
    R1 = K._refl(R, V, P)                 # right corner after step 3 (lies on the 105-degree line)
    L1 = K._refl(Lt, V, X)                # left corner after step 4 (lies on the 75-degree line)
    F = []
    f = Fig(DIAG)
    f.ghost([(14, 245), (238, 468), (465, 245)])
    f.paper([(14, 245), (238, 18), (465, 245)], 'f', sh=True)
    f.edge((18, 240), (234, 22))
    f.arrow((252, 284), (226, 256), (250, 224))
    F.append(f)

    f = Fig(DIAG)
    f.ghost([(242, 90), (467, 315), (242, 315)])
    f.paper([(15, 315), (242, 90), (242, 315)], 'f', sh=True)
    f.arrow((285, 236), (262, 205), (220, 226))
    F.append(f)

    # step 3: right third over to the left along V-P
    f = Fig(DIAG)
    f.ghost([P, R, V])
    f.paper([Lt, P, V], 'f', sh=True)
    f.paper([V, P, R1], 'f', k=0.94, sh=True)
    f.arrow((322, 230), (300, 202), (258, 224))
    F.append(f)

    # step 4: left third over to the right along V-X (on top)
    f = Fig(DIAG)
    f.ghost([Lt, X, V])
    f.paper([X, P, V], 'f', k=0.9, sh=True)
    f.paper([V, P, R1], 'f', k=0.9, sh=True)
    f.paper([V, X, L1], 'f', sh=True)
    f.arrow((157, 222), (179, 196), (211, 212))
    F.append(f)

    # step 5: the cone, seen from the other side (mirrored), cut straight across at the level of X
    m = lambda p: (2 * V[0] - p[0], p[1])
    f = Fig(DIAG)
    f.paper([m(V), m(P), m(R1)], 'f', k=0.9, sh=True)
    f.paper([m(V), m(X), m(L1)], 'f', sh=True)
    f.cut((110, X[1]), (360, X[1]), dashed=True)
    f.scissors((88, X[1] - 12), 10, size=1.9)
    F.append(f)
    return F


# ---------------------------------------------------------------------------- model table
# key: (english name, vietnamese name, series, colour, template kwargs)
TPL_DESC = "Vẽ mẫu lên giấy đã gấp, cắt bỏ phần xám, giữ lại phần trắng."

SERIES = {
    'A': dict(steps=9, tpl=8, folds=5, desc=K.SAK_DESC),
    'B': dict(steps=5, tpl=4, folds=4, desc=K.DIR_DESC),
    'C': dict(steps=7, tpl=6, folds=6, desc=C_DESC),
}

MODELS = {
    # series A (fold like double sakura)
    'umbrellas': ('Umbrellas', 'hoa văn những chiếc ô', 'A', '#1F84CC', {}),
    'camellia': ('Camellia', 'bông hoa trà', 'A', '#E1444F', {}),
    'tulips': ('Tulips', 'vòng hoa tulip', 'A', '#E64B2C', dict(ignore=[[(235, 175), (330, 175), (330, 235), (235, 235)]])),
    'fancy_blossom': ('Fancy Blossom', 'bông hoa cách điệu', 'A', '#EFB6E6', {}),
    'butterfly': ('Butterfly', 'vòng bướm', 'A', '#6A60D6', {}),
    'star': ('Star', 'ngôi sao năm cánh', 'A', '#3B7EE3', {}),
    'sakura': ('Sakura', 'bông hoa anh đào', 'A', '#F2B5E8', {}),
    'plum_blossom': ('Plum Blossom', 'bông hoa mai', 'A', '#EC97D8', {}),
    'starburst': ('Starburst', 'hoa văn tia sao', 'A', '#5734B0', {}),
    # series B (fold like directions)
    'arrows': ('Arrows', 'hoa văn mũi tên', 'B', '#EC6B36', {}),
    'geometric': ('Geometric', 'hoa văn hình học', 'B', '#24BFD9', {}),
    'pineapples': ('Pineapples', 'vòng quả dứa', 'B', '#F3B552', {}),
    'pop_heart': ('Pop Heart', 'hoa văn trái tim', 'B', '#F1A3D3', {}),
    'heart_flower': ('Heart Flower', 'bông hoa trái tim', 'B', '#EADB55', dict(
        lines=True, lines_lmax=150, strokes=True, stroke_col='#3B3F48', paper=DIAG,
        ignore=[[(318, 228), (470, 330), (470, 430), (330, 430), (318, 330)]], scissors=((398, 338), -150, 2.0))),
    'four_petal_flower': ('Four Petal Flower', 'bông hoa bốn cánh', 'B', '#C9305F', {}),
    'heart_to_heart': ('Heart to Heart', 'vòng trái tim', 'B', '#DF3F2F', {}),
    'curves': ('Curves', 'hoa văn đường cong', 'B', '#2AA6EA', dict(smooth=2, strokes=True)),
    'tribal_sun': ('Tribal Sun', 'mặt trời hoa văn', 'B', '#93C41F', dict(grey_any=True, white_t=245)),
    # series C
    'angels': ('Angels', 'vòng thiên thần', 'C', '#E8EBEF', {}),
    'bat': ('Bat', 'vòng dơi', 'C', '#4A2C86', {}),
    'bird': ('Bird', 'vòng chim', 'C', '#55BDE3', dict(smooth=2, strokes=True, dots=())),
    'bubbles': ('Bubbles', 'hoa văn bong bóng', 'C', '#F2AED6', {}),
    'cats': ('Cats', 'vòng mèo', 'C', '#EFC433', {}),
    'circle_of_friends': ('Circle of Friends', 'vòng bạn bè nắm tay', 'C', '#98CDEE', dict(smooth=2, strokes=True, dots=())),
    'crystal': ('Crystal', 'bông tuyết pha lê', 'C', '#2089C6', {}),
    'easter_eggs': ('Easter Eggs', 'vòng trứng Phục Sinh', 'C', '#F3C487', dict(smooth=2, strokes=True, dots=(), outline=[(137, 64), (305, 152), (245, 421)],
        ignore=[[(287, 222), (362, 222), (362, 278), (287, 278)]])),
    'fiddleheads': ('Fiddleheads', 'hoa văn ngọn dương xỉ', 'C', '#B2DA78', {}),
    'heart': ('Heart', 'vòng trái tim', 'C', '#DF3D60', dict(
        lines=True, strokes=True, stroke_col='#3B3F48', paper=DIAG, ignore=[[(312, 95), (460, 150), (460, 265), (360, 265), (312, 190)]],
        scissors=((392, 172), -137, 2.0))),
    'lucky_horseshoes': ('Lucky Horseshoes', 'vòng móng ngựa may mắn', 'C', '#22B298', dict(thin_white=True, strokes=True, dots=())),
    'peacock_flower': ('Peacock Flower', 'bông hoa đuôi công', 'C', '#97D7C0', dict(thin_white=True)),
    'snowflower': ('Snowflower', 'bông hoa tuyết', 'C', '#DDAA45', {}),
    'stylized_lotus': ('Stylized Lotus', 'bông sen cách điệu', 'C', '#EEA02E', {}),
}


def plum_template():
    """step 8 drawn in the original's own pixel frame (all points measured on plum_blossom_8, zoomed 6x)"""
    TIP, RP, FL = (193, 363), (281, 121), (136, 185)
    xl = lambda y: FL[0] + (TIP[0] - FL[0]) * (y - FL[1]) / (TIP[1] - FL[1])   # left edge (front flap)
    xr = lambda y: RP[0] + (TIP[0] - RP[0]) * (y - RP[1]) / (TIP[1] - RP[1])   # right edge
    T = (xr(166), 166)
    f = Fig(DIAG)
    f.paper([(112, 117), (160, 140), (195, 103), (231, 140), RP, TIP, FL], 'f', k=0.95, sh=True)
    f.paper([(112, 117), (195, 158), FL], 'f', k=0.98, sh=True)
    f.paper([FL, RP, T], 'f', k=0.98, sh=True)
    f.paper([FL, T, TIP], 'f', sh=True)
    c, r = (191.5, 285.5), 7.5
    bulb = [(c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a))) for a in range(101, 440, 12)]
    white = ([(xl(189), 189), (160, 190), (180, 192), (200, 198), (215, 205), (228, 213), (xr(222), 222)]
             + [(xr(y), y) for y in (260, 300, 341)]                 # down the right edge
             + [(xl(341), 341)]                                       # strip across the bottom
             + [(xl(y), y) for y in (320, 300)] + [(xl(279), 279)]   # up the left edge
             + [(170, 279), (176, 283), (178.5, 288), (176, 292.5), (173.5, 295)]   # half keyhole on the fold
             + [(186, 331), (188.5, 334), (190, 332)]                # left strip down to the stem foot
             + bulb                                                   # stem up, round the keyhole, back down
             + [(195, 332), (196.5, 334), (199, 334)]                # right stem foot
             + [(229, 237), (225, 228), (216, 220), (200, 211), (180, 204), (160, 202), (150, 201), (xl(203), 203)])
    f.epath([white], '#FFFFFF', '#2A2620', 1.5)
    f.scissors((262, 250), -125, 1.6)
    return f


def build(key):
    en, vi, ser, col, kw = MODELS[key]
    S = SERIES[ser]
    if ser == 'A':
        F = K.double_sakura()[:7]
    elif ser == 'B':
        F = K.directions()[:3]
    else:
        F = series_c()
    F = list(F)
    tn = f'{key}_{S["tpl"]}'
    if key == 'plum_blossom':
        F.append(plum_template())
    else:
        F.append(poster_fig(tn, POSTER[tn]) if tn in POSTER else template_fig(tn, **kw))
    F.append(K.Raw(result_body(f'{key}_{S["steps"]}', col, S['folds'])))
    return F


def desc(key):
    en, vi, ser, col, kw = MODELS[key]
    S = SERIES[ser]
    d = {i: S['desc'][i] for i in range(1, S['tpl'])}
    d[S['tpl']] = TPL_DESC
    d[S['steps']] = f"Mở giấy ra: được {vi}."
    return d


def register(models):
    for key, (en, vi, ser, col, kw) in MODELS.items():
        models[key] = dict(figs=(lambda k=key: build(k)), accent=col, desc=desc(key), name=en, plain=True)
    for key, (en, fn, col, d) in UNIQUE.items():
        models[key] = dict(figs=fn, accent=col, desc=d, name=en, plain=True)


# ---------------------------------------------------------------------------- shared helpers for the 900px series
def paper_polys(name, lmin=90, close=3, ignore=(), open_=0):
    """outline of the paper in a transparent-background diagram (dark ink / arrows left out)"""
    fn = os.path.join(DATA, name + '_paper.json')
    if os.path.exists(fn):
        return json.load(open(fn))
    import numpy as np
    from skimage import morphology, draw
    rgb, a = _img(name)
    L = 0.3 * rgb[..., 0] + 0.59 * rgb[..., 1] + 0.11 * rgb[..., 2]
    m = (a > 128) & (L > lmin)
    H, W = m.shape
    for poly in ignore:
        rr, cc = draw.polygon([p[1] for p in poly], [p[0] for p in poly], (H, W)); m[rr, cc] = False
    if open_:                                  # drop thin arrow strokes, keep the one paper piece
        from skimage import measure
        m = morphology.binary_opening(m, morphology.disk(open_))
        lab = measure.label(m); sz = np.bincount(lab.ravel()); sz[0] = 0
        m = lab == sz.argmax()
    m = morphology.binary_closing(m, morphology.disk(close))
    m = morphology.remove_small_objects(m, max_size=400)
    polys = _contours(m, sigma=1.2, tol=1.0, min_area=300)
    json.dump(polys, open(fn, 'w'))
    return polys


def ink_lines(name, region, lmax=90, erode=6, red=False):
    """dark strokes inside a polygon (drawn cut paths), traced as filled shapes"""
    fn = os.path.join(DATA, name + '_ink.json')
    if os.path.exists(fn):
        return json.load(open(fn))
    import numpy as np
    from scipy import ndimage
    from skimage import draw
    rgb, a = _img(name)
    L = 0.3 * rgb[..., 0] + 0.59 * rgb[..., 1] + 0.11 * rgb[..., 2]
    H, W = L.shape
    rr, cc = draw.polygon([p[1] for p in region], [p[0] for p in region], (H, W))
    ins = np.zeros((H, W), bool); ins[rr, cc] = True
    ins = ndimage.binary_erosion(ins, iterations=erode)
    if red:
        m = (rgb[..., 0] - rgb[..., 1] > 12) & (rgb[..., 0] + 10 >= rgb[..., 2]) & (L < 170) & (a > 128) & ins
    else:
        m = (L < lmax) & (a > 128) & ins
    polys = _contours(m, sigma=0.6, tol=0.6, min_area=8)
    json.dump(polys, open(fn, 'w'))
    return polys


# ---------------------------------------------------------------------------- classic ice crystal (900px)
CIC_DESC = {
    1: "Giấy vuông một màu. Gấp đôi theo đường chéo dọc rồi mở ra.",
    2: "Gấp đôi theo đường chéo ngang rồi mở ra.",
    3: "Gấp đôi thành tam giác. Chia góc dưới làm 3: gấp phần bên phải sang trái theo đường 1/3.",
    4: "Gấp phần bên trái ra phía sau theo mép vừa gấp.",
    5: "Gấp phần bên phải sang trái theo đường giữa.",
    6: "Gấp đôi ra phía sau theo đường giữa.",
    7: "Vẽ mẫu (đường nét đứt) rồi cắt theo đường vẽ.",
    8: "Phần giấy sau khi cắt; nhẹ nhàng mở các lớp ra.",
}


def ice_folds(col, mark13=False):
    F = []
    f = Fig(col)
    f.paper([(448, 12), (888, 455), (448, 885), (8, 455)], 'f', sh=True)
    f.valley((448, 30), (448, 868))
    f.arrow((105, 470), (448, 392), (792, 470), heads=('start', 'end'))
    F.append(f)

    f = Fig(col)
    f.paper([(448, 12), (888, 455), (448, 885), (8, 455)], 'f', sh=True)
    f.crease((448, 12), (448, 885))
    f.valley((26, 455), (870, 455))
    f.arrow((440, 118), (405, 455), (440, 792), heads=('start', 'end'))
    F.append(f)

    f = Fig(col)
    f.paper([(8, 610), (448, 150), (888, 610)], 'f', k=0.9, sh=True)
    f.paper([(30, 605), (448, 172), (866, 605)], 'f', sh=True)
    f.valley((448, 600), (292, 345)); f.valley((448, 600), (604, 345))
    if mark13:
        f.brace((420, 330), (448, 318), (476, 330))
    f.arrow((650, 545), (590, 425), (390, 418))
    F.append(f)

    f = Fig(col)
    f.paper([(60, 600), (500, 600), (655, 350), (430, 185)], 'f', k=0.9, sh=True)
    f.paper([(280, 245), (655, 350), (500, 600)], 'f', sh=True)
    f.mountain((470, 585), (300, 330))
    f.spline((535, 430), (610, 395), (700, 392), (750, 430), (755, 500), (720, 535), (685, 505),
             (690, 440), (740, 400), (810, 398), (862, 438))
    F.append(f)

    f = Fig(col)
    f.paper([(403, 277), (526, 240), (470, 342)], 'f', k=0.88, sh=True)        # back flap, attached to the edge
    f.paper([(150, 345), (304, 180), (746, 612), (304, 612)], 'f', sh=True)
    f.edge((165, 345), (304, 203), (478, 376))
    f.valley((316, 598), (472, 318))
    f.arrow((490, 560), (440, 400), (290, 352))
    F.append(f)

    f = Fig(col)
    f.paper([(350, 292), (468, 162), (670, 382)], 'f', k=0.86, sh=True)
    f.paper([(580, 292), (752, 238), (670, 382)], 'f', k=0.9, sh=True)
    f.paper([(171, 238), (670, 382), (468, 742)], 'f', sh=True)
    f.mountain((468, 205), (468, 730))
    f.spline((531, 423), (690, 455), (790, 505), (780, 560), (640, 575), (420, 572), (272, 567))
    F.append(f)
    return F


def classic():
    col = '#8FA2B4'
    F = ice_folds(col)
    f = Fig(col)
    f.paper([(432, 225), (585, 63), (585, 262)], 'f', k=0.88, sh=True)
    f.paper([(180, 153), (594, 270), (585, 842)], 'f', sh=True)
    f.inkpath([[tuple(q) for q in p] for p in ink_lines('classic_ice_crystal_7', [(180, 153), (594, 270), (585, 842)],
                                                         lmax=100, erode=7)], col='#0F7F82')
    f.scissors((640, 279), 180, 2.0)
    F.append(f)
    f = Fig(col)
    f.epath([[tuple(q) for q in p] for p in paper_polys('classic_ice_crystal_8', lmin=-1, close=2, ignore=[[(140, 430), (328, 430), (328, 610), (140, 610)], [(530, 430), (730, 430), (730, 610), (530, 610)]])], col, '#3C4048', 2)
    f.arrow((342, 522), (260, 480), (171, 549))
    f.arrow((486, 531), (590, 478), (693, 540))
    F.append(f)
    F.append(K.Raw(result_body('classic_ice_crystal_9', col, 6)))
    return F


def pink_quartz():
    col = '#EE86BC'
    F = ice_folds(col, mark13=True)
    f = Fig(col)
    f.paper([(690, 365), (1010, 35), (1010, 450)], 'f', k=0.86, sh=True)
    f.paper([(180, 215), (1000, 450), (1010, 1630)], 'f', sh=True)
    f.inkpath([[tuple(q) for q in p] for p in ink_lines('pink_quartz_snowflake_7', [(180, 215), (1000, 450), (1010, 1630)],
                                                         lmax=90, erode=8)], col='#0F7F82')
    f.scissors((1075, 455), 180, 2.0)
    F.append(f)
    f = Fig(col)
    pp = paper_polys('pink_quartz_snowflake_8', lmin=-1, close=2, open_=5)
    f.epath([[tuple(q) for q in p] for p in pp], col, '#5A2A44', 2)
    xs = [x for p in pp for x, y in p]; ys = [y for p in pp for x, y in p]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    ym = y0 + 0.62 * (y1 - y0); w = x1 - x0
    f.arrow((x0 + 0.25 * w, ym), (x0 - 0.05 * w, ym - 0.06 * w), (x0 - 0.35 * w, ym + 0.03 * w))
    f.arrow((x1 - 0.25 * w, ym + 0.04 * w), (x1 + 0.05 * w, ym - 0.02 * w), (x1 + 0.35 * w, ym + 0.06 * w))
    F.append(f)
    F.append(K.Raw(result_body('pink_quartz_snowflake_9', col, 6)))
    return F


SC_DESC = {
    1: "Giấy vuông một màu. Gấp đôi theo đường chéo: góc dưới trái lên góc trên phải.",
    2: "Gấp đôi tam giác: góc dưới lên, theo đường nét đứt.",
    3: "Gấp hai cạnh xiên vào trong theo các đường nét đứt (chia góc dưới thành 3 phần).",
    4: "Gấp đôi hình diều theo đường giữa.",
    5: "Cắt ngang theo mép trên, bỏ phần màu đậm phía trên.",
    6: "Vẽ mẫu (đường nét đứt) rồi cắt theo đường vẽ.",
    7: "Mở giấy ra: được bông tuyết pha lê xanh.",
}


def sapphire():
    col = '#86C6E8'
    F = []
    f = Fig(col)
    f.paper([(70, 72), (830, 72), (830, 830), (70, 830)], 'f', sh=True)
    f.valley((80, 82), (820, 820))
    f.arrow((66, 818), (28, 640), (185, 500))
    F.append(f)

    f = Fig(col)
    f.paper([(50, 72), (830, 72), (830, 830)], 'f', sh=True)
    f.valley((818, 84), (440, 462))
    f.arrow((830, 828), (640, 760), (612, 556))
    F.append(f)

    f = Fig(col)
    f.paper([(55, 280), (440, 665), (60, 292)], 'f', k=0.75, sh=True)
    f.paper([(55, 265), (860, 265), (440, 655)], 'f', sh=True)
    for x in (270, 440, 620):
        f.valley((440, 645), (x, 272))
    f.arrow((436, 655), (240, 620), (244, 366))
    f.arrow((444, 655), (640, 620), (664, 366))
    F.append(f)

    f = Fig(col)
    f.paper([(450, 50), (742, 302), (450, 860), (172, 302)], 'f', sh=True)
    f.edge((450, 52), (450, 858)); f.edge((174, 302), (740, 302))
    f.arrow((442, 855), (400, 565), (622, 382))
    F.append(f)

    f = Fig(col)
    f.paper([(372, 302), (735, 302), (372, 860)], 'f', sh=True)
    f.paper([(372, 40), (735, 302), (372, 302)], 'f', k=0.72, sh=True)
    f.cut((340, 302), (740, 302))
    f.scissors((815, 290), 180, 2.0)
    F.append(f)

    f = Fig(col)
    tri = [(340, 100), (810, 95), (350, 830)]
    f.paper(tri, 'f', sh=True)
    f.inkpath([[tuple(q) for q in p] for p in ink_lines('sapphire_crystal_6', tri, erode=3, red=True)], col='#0F7F82')
    f.scissors((880, 105), 185, 2.0)
    F.append(f)
    F.append(K.Raw(result_body('sapphire_crystal_7', col, 8)))
    return F


PINE_DESC = {
    1: "Chuẩn bị một tờ giấy vuông màu xanh lá.",
    2: "Gấp đôi theo đường chéo, gấp đôi tiếp rồi mở ra để lấy nếp chéo.",
    3: "Mở ra, gấp đôi theo chiều dọc thành hình chữ nhật.",
    4: "Mở ra, gấp đôi theo chiều ngang: giấy có đủ nếp chéo và nếp ngang, dọc.",
    5: "Gập theo các nếp thành đế vuông (hình thoi nhiều lớp).",
    6: "Gấp hai cạnh của lớp trên vào đường giữa và gấp góc trên xuống, rồi mở ra lấy nếp.",
    7: "Gấp hai cạnh của lớp trên vào đường giữa.",
    8: "Lật mặt sau, gấp hai cạnh vào giữa tương tự.",
    9: "Làm tương tự với các lớp còn lại cho đều hai bên.",
    10: "Gấp đôi lại thành hình diều hẹp nhiều lớp.",
    11: "Dùng kéo cắt các đường xẻ ngắn dọc theo mép (không cắt đứt).",
    12: "Hình tam giác hẹp nhiều lớp, sẵn sàng để cắt.",
    13: "Các đường xẻ cách đều nhau trên một mặt.",
    14: "Cắt các đường xẻ trên các mặt còn lại.",
    15: "Kiểm tra: tất cả các lớp đều đã được xẻ.",
    16: "Gấp chéo các dải giấy giữa các đường xẻ xuống để tạo tầng lá.",
    17: "Mở các lớp ra cho đều: cây thông tự đứng được.",
    18: "Cây thông giấy hoàn thành, nhỏ vừa lòng bàn tay.",
}

PINE_SCIS = {11: [((870, 600), -110)], 14: [((840, 790), -97)]}


def pine_folds(col):
    """steps without hands, drawn as flat diagrams from points measured on the photos (1200px wide)"""
    F = {}
    f = Fig(col)
    f.paper([(113, 101), (1061, 113), (1053, 1061), (101, 1045)], 'f', sh=True)
    F[1] = f

    f = Fig(col)
    BL, TR, BR = (100, 1005), (1085, 95), (1065, 1045)
    M = ((BL[0] + TR[0]) / 2, (BL[1] + TR[1]) / 2)
    f.paper([BL, TR, BR], 'f', sh=True)
    f.paper([M, TR, BR], 'f', k=0.95, edge=False)
    f.crease(M, BR)
    F[2] = f

    f = Fig(col)                                  # half of the square, fold on the left: diagonals meet at its middle
    a, b, c, d = (210, 170), (970, 162), (978, 1680), (214, 1688)
    ml = ((a[0] + d[0]) / 2, (a[1] + d[1]) / 2)
    f.paper([a, b, c, d], 'f', sh=True)
    f.paper([ml, b, c], 'f', k=0.96, edge=False)
    f.crease(b, ml); f.crease(c, ml)
    F[3] = f

    f = Fig(col)                                  # fold on the bottom: diagonals meet at its middle
    a, b, c, d = (130, 150), (1085, 168), (1075, 640), (125, 612)
    mb = ((c[0] + d[0]) / 2, (c[1] + d[1]) / 2)
    f.paper([a, b, c, d], 'f', sh=True)
    f.paper([a, b, mb], 'f', k=0.95, edge=False)
    f.crease(a, mb); f.crease(b, mb)
    f.edge((136, 140), (1080, 158))
    F[4] = f

    f = Fig(col)                                  # square base, open edges at the top
    T, R, B, L = (590, 85), (1020, 535), (590, 920), (145, 540)
    for k, dx in ((0.8, 18), (0.86, 9)):
        f.paper([(T[0] + dx, T[1] - 4), (R[0] + dx * 0.6, R[1]), B], 'f', k=k, sh=True)
    f.paper([T, R, B, L], 'f', sh=True)
    f.paper([T, R, B], 'f', k=0.96, edge=False)
    f.crease(T, B)
    F[5] = f

    f = Fig(col)                                  # sides and top folded in, then opened: kite creases
    T, R, B, L = (600, 105), (1015, 540), (600, 945), (195, 540)
    pl, pr = (339, 385), (862, 385)
    f.paper([T, R, B, L], 'f', sh=True)
    f.paper([pl, pr, B], 'f', k=0.97, edge=False)
    f.paper([T, pr, pl], 'f', k=1.06, edge=False)
    f.crease(pl, B); f.crease(pr, B); f.crease(pl, pr)
    f.edge(T, (600, 385), w=2.4)
    F[6] = f

    f = Fig(col)                                  # left edge of the top layer folded to the centre line
    T, R, B, L = (607, 95), (1045, 545), (610, 978), (185, 542)
    q = (355, 368)
    f.paper([T, R, B, L], 'f', sh=True)
    f.paper([T, R, B], 'f', k=0.96, edge=False)
    f.paper([q, (T[0] - 4, T[1] + 10), (604, 960)], 'f', k=1.05, sh=True)
    f.crease(T, B)
    F[7] = f

    f = Fig(col)                                  # both edges in, top flap lifted: kite with the bottom flap
    T, R, B, L = (615, 85), (1035, 530), (595, 965), (175, 500)
    pl, pr, pm = (345, 685), (845, 672), (595, 680)
    f.paper([T, R, B, L], 'f', sh=True)
    f.paper([T, pr, pm, pl], 'f', k=1.06, sh=True)
    f.paper([pl, pm, B], 'f', k=1.0, sh=True)
    f.paper([pm, pr, B], 'f', k=0.88, sh=True)
    f.crease(T, pm)
    F[8] = f

    f = Fig(col)
    T, R, B, L = (605, 90), (1040, 520), (605, 950), (185, 515)
    f.paper([T, R, B, L], 'f', sh=True)
    f.paper([(372, 690), (395, 676), (612, 938), (598, 950)], 'f', k=0.78, edge=False)
    f.paper([T, (878, 660), (612, 938), (395, 676)], 'f', k=1.06, sh=True)
    f.crease((T[0], T[1] + 40), (612, 930))
    F[9] = f

    f = Fig(col)                                  # folded in half: narrow kite, pocket at the top
    f.paper([(270, 580), (510, 150), (875, 345), (835, 1120)], 'f', sh=True)
    f.paper([(430, 165), (575, 470), (270, 580)], 'f', k=0.8, sh=True)
    f.paper([(470, 160), (875, 345), (575, 470)], 'f', k=1.05, sh=True)
    f.paper([(575, 470), (875, 345), (835, 1120)], 'f', k=0.93, edge=False)
    f.crease((300, 575), (575, 470))
    F[10] = f

    f = Fig(col)                                  # the narrow triangle ready to cut
    T, R, B = (295, 165), (985, 535), (490, 905)
    E = (725, 731)
    f.paper([(T[0] + 6, T[1] + 6), (R[0] + 4, R[1] + 14), (B[0] + 6, B[1] + 6)], 'f', k=0.82, sh=True)
    f.paper([T, R, B], 'f', sh=True)
    f.paper([T, R, E], 'f', k=0.95, edge=False)
    f.crease(T, E)
    F[12] = f
    return F


def pine():
    import illus2
    col = '#9ACD45'
    folds = pine_folds(col)
    return [folds[i] if i in folds else K.Raw(illus2.photo_body2(f'handheld_origami_pine_{i}', col, rot=(-3 if i % 2 else 3),
                                     scis=PINE_SCIS.get(i, ()))) for i in range(1, 19)]



MPF_DESC = {
    1: "Chuẩn bị giấy vuông màu tím, kéo và bút chì. Gấp theo đường chéo (nét đứt).",
    2: "Gấp đôi theo đường chéo được hình tam giác.",
    3: "Xoay tam giác cho cạnh dài nằm dưới.",
    4: "Chia ba: dùng thước, gấp một bên ra trước, một bên ra sau.",
    5: "Gấp hai bên chồng lên nhau thành hình nón, miết chặt nếp.",
    6: "Được hình nón hẹp nhiều lớp.",
    7: "Cắt bỏ phần đuôi thừa theo đường nét đứt.",
    8: "Bỏ phần thừa, giữ lại hình tam giác.",
    9: "Vẽ hoa văn lên tam giác bằng bút chì.",
    10: "Cắt theo hình đã vẽ.",
    11: "Phần giấy sau khi cắt.",
    12: "Mở giấy ra: được bông tuyết tím huyền bí.",
}


def mystic():
    import illus2
    col = '#9A78D6'
    F = [K.Raw(illus2.body(f'mystic_purple_frost_{i}', col, (144, 114, 201), rot=(3 if i % 2 else -3)))
         for i in range(1, 12)]
    F.append(K.Raw(result_body('mystic_purple_frost_12', col, 6)))
    return F


PQ_DESC = dict(CIC_DESC)
PQ_DESC[3] = "Gấp đôi thành tam giác. Chia góc dưới làm 3 (góc 1/3): gấp phần bên phải sang trái."
PQ_DESC[9] = "Mở giấy ra: được bông tuyết thạch anh hồng."

UNIQUE = {
    'mystic_purple_frost': ('Mystic Purple Frost', mystic, '#9A78D6', MPF_DESC),
    'handheld_origami_pine': ('Handheld Origami Pine', pine, '#9ACD45', PINE_DESC),
    'sapphire_crystal': ('Sapphire Crystal', sapphire, '#86C6E8', SC_DESC),
    'pink_quartz_snowflake': ('Pink Quartz Snowflake', pink_quartz, '#EE86BC', PQ_DESC),
    'classic_ice_crystal': ('Classic Ice Crystal', classic, '#8FA2B4',
                            {**CIC_DESC, 9: "Mở giấy ra: được bông tuyết băng cổ điển."}),
}


# ---------------------------------------------------------------------------- templates redrawn region by region
def poster_template(name, ignore=(), sat_t=45):
    """paper = everything enclosed by the drawn outline (so white parts touching the edge stay paper),
    then grey (cut away) / white (kept) regions and the dark lines inside, all as smooth vectors."""
    fn = os.path.join(DATA, name + '_poster.json')
    if os.path.exists(fn):
        return json.load(open(fn))
    import numpy as np
    from scipy import ndimage
    from skimage import measure, morphology, draw, filters
    rgb, _ = _img(name)
    H, W = rgb.shape[:2]
    L = 0.3 * rgb[..., 0] + 0.59 * rgb[..., 1] + 0.11 * rgb[..., 2]
    sat = rgb.max(2) - rgb.min(2)
    col = sat > sat_t
    for poly in ignore:
        rr, cc = draw.polygon([p[1] for p in poly], [p[0] for p in poly], (H, W)); col[rr, cc] = True
    col = morphology.binary_dilation(col, morphology.disk(2))
    hist = np.bincount(L[(L > 120) & (L < 236) & (sat < 25) & ~col].astype(int), minlength=256)
    g0 = int(hist.argmax())
    dark = (L < g0 - 40) & ~col
    grey = (np.abs(L - g0) < 16) & ~col
    white = (L > g0 + 22) & ~col
    # unknown (pencil, scissors) -> label of the nearest known pixel
    known = dark | grey | white
    idx = ndimage.distance_transform_edt(~known, return_distances=False, return_indices=True)
    lab = np.zeros((H, W), np.uint8); lab[white] = 1; lab[grey] = 2; lab[dark] = 3
    lab = lab[idx[0], idx[1]]
    ink = morphology.binary_closing(lab >= 2, morphology.disk(1))
    paper = ndimage.binary_fill_holes(morphology.binary_closing(ink, morphology.disk(3)))
    cl = measure.label(paper); sz = np.bincount(cl.ravel()); sz[0] = 0
    paper = cl == sz.argmax()
    paper = morphology.binary_opening(paper, morphology.disk(2))

    def trace(m, sigma=1.0, tol=0.6, amin=20):
        f = filters.gaussian(np.pad(m.astype(float), 3), sigma)
        out = []
        for c in measure.find_contours(f, 0.5):
            c = measure.approximate_polygon(c, tolerance=tol)
            if len(c) < 4:
                continue
            x, y = c[:, 1] - 3, c[:, 0] - 3
            if 0.5 * abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1))) < amin:
                continue
            out.append([(round(float(a), 2), round(float(b), 2)) for a, b in zip(x, y)])
        return out
    # grey / white split along the middle of the ink lines (signed distance), then smoothed
    mid = (g0 + 255) / 2 + 4
    gry = (L < mid) & ~dark & ~col
    wht = (L >= mid) & ~col
    field = ndimage.distance_transform_edt(~wht) - ndimage.distance_transform_edt(~gry)
    field = filters.gaussian(np.clip(field, -6, 6), 1.6)
    g = (field > 0) & paper
    g = morphology.remove_small_objects(morphology.binary_opening(g, morphology.disk(2)), max_size=40)
    border = ndimage.binary_dilation(g, iterations=5) & ~ndimage.binary_erosion(g, iterations=5)
    lines = (lab == 3) & ndimage.binary_erosion(paper, iterations=7) & ~border
    lines = morphology.remove_small_objects(lines, max_size=30)
    gp = []
    for pl in trace(g, 1.4, 0.9, 40):
        c = measure.approximate_polygon(np.array(pl + [pl[0]]), tolerance=1.0)[:-1].tolist()
        for _ in range(2):
            c = [q for i in range(len(c)) for q in (
                (0.75 * c[i][0] + 0.25 * c[(i + 1) % len(c)][0], 0.75 * c[i][1] + 0.25 * c[(i + 1) % len(c)][1]),
                (0.25 * c[i][0] + 0.75 * c[(i + 1) % len(c)][0], 0.25 * c[i][1] + 0.75 * c[(i + 1) % len(c)][1]))]
        gp.append([(round(x, 2), round(y, 2)) for x, y in c])
    d = dict(size=[W, H], paper=trace(paper, 1.6, 2.2, 200), grey=gp,
             lines=centerlines(lines, min_len=25, tol=1.2))
    json.dump(d, open(fn, 'w'))
    return d


def poster_fig(name, scissors, ignore=()):
    d = poster_template(name, ignore=ignore)
    f = Fig(DIAG)
    f.epath([[tuple(q) for q in p] for p in d['paper']], '#FFFFFF', '#2A2620', 2.2)
    f.epath([[tuple(q) for q in p] for p in d['grey']], CUT, '#2A2620', 1.9)
    sc = max(d['size']) / 480
    f.polyl([[tuple(q) for q in p] for p in d['lines']], '#2A2620', 1.9 * sc)
    f.epath([[tuple(q) for q in p] for p in d['paper']], 'none', '#2A2620', 2.2)
    f.scissors(*scissors[:2], size=scissors[2] if len(scissors) > 2 else 1.9)
    return f


POSTER = {
    'bird_6': ((150, 325), 20),
    'circle_of_friends_6': ((210, 300), 20),
    'easter_eggs_6': ((95, 290), 20),
    'curves_4': ((150, 420), 20),
}
