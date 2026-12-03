"""Flat-colour redraw of illustrated / photographed steps (hands, scissors, paper).

The image is reduced to a few colour clusters (k-means in Lab-ish space), each cluster is
vectorised (smoothed contours) and recoloured into the house palette: the paper takes the
model's colour ramp, skin / metal / ink take fixed muted tones.  The background cluster
(the one that covers the image border) is dropped so the cream page shows through.
Result cached in data/<name>_il.json.  Needs numpy / scikit-image / pillow.
"""
import colorsys, json, math, os
from core import shade, mix, ground

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'images', 'kirigami')
DATA = os.path.join(HERE, 'data')


def _hex(c):
    return '#%02X%02X%02X' % tuple(int(max(0, min(255, v))) for v in c)


def analyze(name, k=7, size=560, alpha_bg=True):
    fn = os.path.join(DATA, name + '_il.json')
    if os.path.exists(fn):
        return json.load(open(fn))
    import numpy as np
    from PIL import Image, ImageFilter
    from skimage import measure, filters, morphology, color
    im = Image.open(os.path.join(SRC, name + '.webp')).convert('RGBA')
    s = size / max(im.size)
    im = im.resize((round(im.size[0] * s), round(im.size[1] * s)), Image.LANCZOS)
    a = np.asarray(im)[..., 3] > 128
    rgb = np.asarray(im.convert('RGB').filter(ImageFilter.MedianFilter(5))).astype(float) / 255
    lab = color.rgb2lab(rgb)
    H, W = a.shape
    X = lab[a] if alpha_bg else lab.reshape(-1, 3)
    rng = np.random.default_rng(3)
    sample = X[rng.choice(len(X), min(20000, len(X)), replace=False)]
    C = sample[rng.choice(len(sample), k, replace=False)]
    for _ in range(25):                                      # plain k-means
        d = ((sample[:, None, :] - C[None]) ** 2).sum(2)
        lb = d.argmin(1)
        C = np.array([sample[lb == j].mean(0) if (lb == j).any() else C[j] for j in range(k)])
    d = ((lab.reshape(-1, 3)[:, None, :] - C[None]) ** 2).sum(2)
    L = d.argmin(1).reshape(H, W)
    L = filters.rank.modal(L.astype(np.uint8), morphology.disk(3))
    valid = a.copy()
    if not alpha_bg:                                         # photo: drop clusters touching the border
        border = np.concatenate([L[0], L[-1], L[:, 0], L[:, -1]])
        cnt = np.bincount(border, minlength=k) / len(border)
        for j in range(k):
            if cnt[j] > 0.12:
                valid &= L != j
        valid = morphology.remove_small_objects(morphology.binary_opening(valid, morphology.disk(2)), max_size=300)
    layers = []
    for j in range(k):
        m = (L == j) & valid
        if m.sum() < 60:
            continue
        m = morphology.binary_dilation(m, morphology.disk(1))
        f = filters.gaussian(np.pad(m.astype(float), 2), 1.3)
        polys = []
        for c in measure.find_contours(f, 0.5):
            c = measure.approximate_polygon(c, tolerance=0.8)
            if len(c) < 4:
                continue
            x, y = c[:, 1] - 2, c[:, 0] - 2
            if 0.5 * abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1))) < 25:
                continue
            polys.append([(round(float(p) / s, 1), round(float(q) / s, 1)) for p, q in zip(x, y)])
        rgbc = color.lab2rgb(C[j][None, None, :])[0, 0] * 255
        layers.append(dict(rgb=[float(v) for v in rgbc], area=int(m.sum()), polys=polys))
    d = dict(size=list(Image.open(os.path.join(SRC, name + '.webp')).size), layers=layers)
    json.dump(d, open(fn, 'w'))
    return d


SKIN = ['#B97E62', '#D49A7B', '#E7B697', '#F3D2BA']      # muted skin ramp (dark -> light)
METAL = ['#5F6672', '#8C93A0', '#B9BFC9', '#E4E7EC']
INKC = '#23252D'


def recolour(rgb, paper_hue, paper_col):
    r, g, b = [v / 255 for v in rgb]
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    sat = max(r, g, b) - min(r, g, b)
    if l < 0.2:
        return INKC
    dh = min(abs(h - paper_hue), 1 - abs(h - paper_hue))
    if sat > 0.18 and dh < 0.09:                              # paper
        pr, pg, pb = [int(paper_col[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        ph, pl, ps = colorsys.rgb_to_hls(pr, pg, pb)
        t = l - 0.5 * (max(rgb) + min(rgb)) / 255 * 0 - pl
        nl = max(0.15, min(0.9, pl + (l - _paper_ref[0]) * 0.9))
        return _hex([v * 255 for v in colorsys.hls_to_rgb(ph, nl, ps)])
    if 0.0 <= h < 0.12 and 0.15 < sat < 0.62 and l > 0.45:   # skin
        return SKIN[min(3, int((l - 0.45) / 0.12))]
    if sat > 0.35 and (h < 0.05 or h > 0.93):                 # nail polish / red marks
        return '#B8403C'
    if sat < 0.12:
        return METAL[min(3, max(0, int((l - 0.25) / 0.17)))]
    return _hex([v * 0.92 for v in rgb])


_paper_ref = [0.5]


def body(name, paper_col, paper_rgb_ref, rot=3.0, alpha_bg=True, k=7, box=(60, 110, 740, 760)):
    d = analyze(name, k=k, alpha_bg=alpha_bg)
    r, g, b = [v / 255 for v in paper_rgb_ref]
    ph, pl, _ = colorsys.rgb_to_hls(r, g, b)
    _paper_ref[0] = pl
    xs = [x for L in d['layers'] for p in L['polys'] for x, y in p]
    ys = [y for L in d['layers'] for p in L['polys'] for x, y in p]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    s = min((box[2] - box[0]) / (x1 - x0), (box[3] - box[1]) / (y1 - y0))
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))

    def P(x, y):
        X, Y = (x - (x0 + x1) / 2) * s, (y - (y0 + y1) / 2) * s
        return cx + X * ca - Y * sa, cy + X * sa + Y * ca
    out = ''
    for L in sorted(d['layers'], key=lambda L: -L['area']):
        col = recolour(L['rgb'], ph, paper_col)
        dd = ' '.join('M' + ' L'.join('%.1f,%.1f' % P(x, y) for x, y in p) + ' Z' for p in L['polys'])
        out += f'<path d="{dd}" fill="{col}" fill-rule="evenodd"/>'
    gx = cx; gy = cy + (y1 - y0) * s / 2
    return (ground(gx, gy, (x1 - x0) * s * 0.38, 16, 0.14) +
            f'<g filter="url(#sh)"><g filter="url(#tex)">{out}</g></g>')


# ---------------------------------------------------------------------------- photos: class masks + tone layers
GREEN = None


def analyze_photo(name, size=560, tones=3):
    fn = os.path.join(DATA, name + '_ph.json')
    if os.path.exists(fn):
        return json.load(open(fn))
    import numpy as np
    from PIL import Image, ImageFilter
    from skimage import measure, filters, morphology
    im0 = Image.open(os.path.join(SRC, name + '.webp')).convert('RGB')
    s = size / max(im0.size)
    im = im0.resize((round(im0.size[0] * s), round(im0.size[1] * s)), Image.LANCZOS).filter(ImageFilter.MedianFilter(5))
    hsv = np.asarray(im.convert('HSV')).astype(float) / 255
    h, sa, v = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
    paper = (h > 55) & (h < 115) & (sa > 0.28) & (v > 0.3)
    skin = ((h < 40) | (h > 345)) & (sa > 0.15) & (sa < 0.7) & (v > 0.3) & ~paper
    metal = (sa < 0.18) & (v < 0.5)
    def clean(m, op=2, mn=250):
        m = morphology.binary_opening(m, morphology.disk(op))
        m = morphology.binary_closing(m, morphology.disk(2))
        return morphology.remove_small_objects(m, max_size=mn)
    paper, skin, metal = clean(paper), clean(skin, 3, 900), clean(metal, 1, 120)
    metal &= ~paper & ~skin
    # keep only metal pieces that touch the hands or the paper (scissors), not shadows elsewhere
    near = morphology.binary_dilation(paper | skin, morphology.disk(4))
    lab = measure.label(metal)
    keep = np.unique(lab[near & metal]); metal = np.isin(lab, keep[keep > 0])
    v0 = filters.gaussian(v, 1.2)
    v = filters.gaussian(v, 4)                 # tone bands follow folds, not paper grain / noise
    out = []
    for cls, m in (('skin', skin), ('metal', metal), ('paper', paper)):
        if m.sum() < 100:
            continue
        if cls == 'paper':                     # remove the photo's uneven lighting, keep fold shading
            w = filters.gaussian(m.astype(float), 30) + 1e-6
            loc = v0 - filters.gaussian(np.where(m, v0, 0), 30) / w
            masks = [m, m & (loc < -0.032), m & (loc > 0.024)]
        else:
            qs = np.percentile(v[m], [15, 72] if tones == 3 else [30])
            masks = [m] + [m & (v >= q) for q in qs]
        for j in range(tones):
            mj = masks[j]
            mj = morphology.remove_small_objects(morphology.binary_opening(mj, morphology.disk(1)), max_size=40)
            f = filters.gaussian(np.pad(mj.astype(float), 2), 1.4)
            polys = []
            for c in measure.find_contours(f, 0.5):
                c = measure.approximate_polygon(c, tolerance=0.8)
                if len(c) < 4:
                    continue
                x, y = c[:, 1] - 2, c[:, 0] - 2
                if 0.5 * abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1))) < 30:
                    continue
                polys.append([(round(float(p) / s, 1), round(float(q) / s, 1)) for p, q in zip(x, y)])
            out.append(dict(cls=cls, level=j, polys=polys))
    from skimage import feature
    from scipy import ndimage
    ed = feature.canny(v0, sigma=1.6, low_threshold=0.02, high_threshold=0.05)
    ed &= ndimage.binary_erosion(paper, iterations=5)
    ed = morphology.remove_small_objects(morphology.binary_dilation(ed, morphology.disk(1)), max_size=60)
    polys = []
    for c in measure.find_contours(np.pad(filters.gaussian(ed.astype(float), 0.7), 2), 0.5):
        c = measure.approximate_polygon(c, tolerance=0.6)
        if len(c) >= 4:
            polys.append([(round(float(p - 2) / s, 1), round(float(q - 2) / s, 1)) for q, p in c])
    out.append(dict(cls='crease', level=0, polys=polys))
    d = dict(size=list(im0.size), layers=out)
    json.dump(d, open(fn, 'w'))
    return d


def photo_body(name, paper_col, rot=-3.0, box=(60, 110, 740, 760), tones=3, scis=()):
    d = analyze_photo(name, tones=tones)
    ramps = {'paper': [shade(paper_col, 0.72), shade(paper_col, 0.88), paper_col, shade(paper_col, 1.18)][-tones - 1:-1]
             if tones == 3 else [shade(paper_col, 0.75), paper_col],
             'skin': SKIN[:tones] if tones == 3 else [SKIN[0], SKIN[2]],
             'metal': METAL[:tones] if tones == 3 else [METAL[0], METAL[2]]}
    ramps['paper'] = [paper_col, shade(paper_col, 0.84), shade(paper_col, 1.14)]
    ramps['crease'] = [shade(paper_col, 0.68)]
    xs = [x for L in d['layers'] for p in L['polys'] for x, y in p]
    ys = [y for L in d['layers'] for p in L['polys'] for x, y in p]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    s = min((box[2] - box[0]) / (x1 - x0), (box[3] - box[1]) / (y1 - y0))
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))

    def P(x, y):
        X, Y = (x - (x0 + x1) / 2) * s, (y - (y0 + y1) / 2) * s
        return cx + X * ca - Y * sa, cy + X * sa + Y * ca
    out = ''
    for L in d['layers']:
        col = ramps[L['cls']][L['level']]
        dd = ' '.join('M' + ' L'.join('%.1f,%.1f' % P(x, y) for x, y in p) + ' Z' for p in L['polys'])
        stroke = f' stroke="{shade(col, 0.7)}" stroke-width="1.3"' if L['level'] == 0 and L['cls'] != 'crease' else ''
        out += f'<path d="{dd}" fill="{col}" fill-rule="evenodd"{stroke}/>'
    from diagram import scissors
    sy = ''.join(scissors(P(*p), ang + rot, 2.6) for p, ang in scis)
    return (ground(cx, cy + (y1 - y0) * s / 2, (x1 - x0) * s * 0.38, 16, 0.14) +
            f'<g filter="url(#sh)"><g filter="url(#tex)">{out}</g></g>' + sy)


# ---------------------------------------------------------------------------- photos v2: crisp facets, straight creases, slits
def analyze_photo2(name, size=640):
    fn = os.path.join(DATA, name + '_ph2.json')
    if os.path.exists(fn):
        return json.load(open(fn))
    import numpy as np
    from PIL import Image, ImageFilter
    from scipy import ndimage
    from skimage import measure, filters, morphology, feature, transform
    im0 = Image.open(os.path.join(SRC, name + '.webp')).convert('RGB')
    s = size / max(im0.size)
    im = im0.resize((round(im0.size[0] * s), round(im0.size[1] * s)), Image.LANCZOS)
    hsv = np.asarray(im.filter(ImageFilter.MedianFilter(3)).convert('HSV')).astype(float) / 255
    h, sa, v = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
    green = (h > 50) & (h < 120) & (sa > 0.3) & (v > 0.3)
    skin = ((h < 40) | (h > 340)) & (sa > 0.12) & (sa < 0.75) & (v > 0.28) & ~green
    skin = morphology.remove_small_objects(morphology.binary_opening(skin, morphology.disk(3)), max_size=1500)
    skin = ndimage.binary_fill_holes(morphology.binary_closing(skin, morphology.disk(6)))
    green = morphology.remove_small_objects(morphology.binary_opening(green, morphology.disk(1)), max_size=800)
    full = ndimage.binary_fill_holes(morphology.binary_closing(green, morphology.disk(4))) & ~skin
    full = morphology.remove_small_objects(morphology.binary_opening(full, morphology.disk(2)), max_size=800)
    slits = full & ~morphology.binary_dilation(green, morphology.disk(0)) & ndimage.binary_erosion(full, iterations=3)
    slits = morphology.remove_small_objects(slits, max_size=12)

    def poly(m, sig, tol, amin):
        f = filters.gaussian(np.pad(m.astype(float), 3), sig)
        out = []
        for c in measure.find_contours(f, 0.5):
            c = measure.approximate_polygon(c, tolerance=tol)
            if len(c) < 4:
                continue
            x, y = c[:, 1] - 3, c[:, 0] - 3
            if 0.5 * abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1))) < amin:
                continue
            out.append([(round(float(a) / s, 1), round(float(b) / s, 1)) for a, b in zip(x, y)])
        return out
    # fold facets from lighting-corrected brightness
    v0 = filters.gaussian(v, 1.5)
    w = filters.gaussian(full.astype(float), 40) + 1e-6
    loc = v0 - filters.gaussian(np.where(full, v0, 0), 40) / w
    loc = filters.gaussian(np.where(full, loc, 0), 2.5)
    dark = morphology.remove_small_objects(morphology.binary_opening(full & (loc < -0.022), morphology.disk(3)), max_size=600)
    light = morphology.remove_small_objects(morphology.binary_opening(full & (loc > 0.024), morphology.disk(3)), max_size=600)
    # straight creases
    ed = feature.canny(v0, sigma=2.2, low_threshold=0.012, high_threshold=0.03) & ndimage.binary_erosion(full, iterations=7)
    segs = transform.probabilistic_hough_line(ed, threshold=10, line_length=int(40 * size / 640), line_gap=10,
                                              rng=np.random.default_rng(2))
    creases = [[(round(a[0] / s, 1), round(a[1] / s, 1)), (round(b[0] / s, 1), round(b[1] / s, 1))] for a, b in segs]
    # hands: base + shadow
    vs = filters.gaussian(v, 5)
    shadow = morphology.remove_small_objects(morphology.binary_opening(skin & (vs < np.percentile(vs[skin], 35) if skin.any() else skin),
                                                                      morphology.disk(4)), max_size=800) if skin.any() else skin
    from illus2 import _paths_from as _pf
    # scissors blade: grey/metal, thin, touching the paper or a hand
    metal = (sa < 0.16) & (v > 0.25) & (v < 0.75) & ~full & ~skin
    near = morphology.binary_dilation(full | skin, morphology.disk(6))
    metal = morphology.binary_opening(metal, morphology.disk(1))
    lab = measure.label(metal)
    nearp = morphology.binary_dilation(full, morphology.disk(8))
    Hh, Ww = lab.shape
    keep = [r.label for r in measure.regionprops(lab)
            if r.area > 80 and r.eccentricity > 0.9 and nearp[lab == r.label].any()
            and r.bbox[1] > 3 and r.bbox[0] > 3]                   # not the background at the left / top edge
    if keep:                                   # the blade = the largest long thin grey piece
        keep = [max(keep, key=lambda k: (lab == k).sum())]
    metal = np.isin(lab, keep)
    # finger outlines inside the hand
    fe = feature.canny(filters.gaussian(v, 2), sigma=1.5, low_threshold=0.03, high_threshold=0.08) & ndimage.binary_erosion(skin, iterations=5)
    fe = morphology.remove_small_objects(morphology.binary_dilation(fe, morphology.disk(1)), max_size=60)
    d = dict(size=list(im0.size), metal=poly(metal, 1.0, 1.0, 80), fingers=[[(round(x / s, 1), round(y / s, 1)) for x, y in p] for p in _pf(fe) if len(p) > 4], paper=poly(full, 1.2, 2.0, 400), dark=poly(dark, 1.5, 2.5, 300),
             light=poly(light, 1.5, 2.5, 300), creases=creases,
             slits=[[(round(x / s, 1), round(y / s, 1)) for x, y in p] for p in _pf(slits)],
             skin=poly(skin, 2.5, 1.5, 800), shadow=poly(shadow, 3, 1.5, 600))
    json.dump(d, open(fn, 'w'))
    return d


def _paths_from(mask):
    import sys
    sys.path.insert(0, HERE)
    from kirigami2 import centerlines
    return centerlines(mask, min_len=6, tol=0.8, smooth=0)


BLADES = {'handheld_origami_pine_11': [((800, 410), (965, 875), 16)],
          'handheld_origami_pine_14': [((806, 512), (882, 1070), 16)]}


def photo_body2(name, paper_col, rot=-3.0, box=(60, 110, 740, 760), scis=()):
    d = analyze_photo2(name)
    W, H = d['size']
    framed = bool(d['skin'])                     # photos with hands: keep the photo frame, hands run off its edge
    if framed:
        x0, y0, x1, y1 = 0, 0, W, H
    else:
        allp = d['paper']
        xs = [x for p in allp for x, y in p]; ys = [y for p in allp for x, y in p]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    s = min((box[2] - box[0]) / (x1 - x0), (box[3] - box[1]) / (y1 - y0))
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    rot = 0 if framed else rot
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))

    def P(x, y):
        X, Y = (x - (x0 + x1) / 2) * s, (y - (y0 + y1) / 2) * s
        return cx + X * ca - Y * sa, cy + X * sa + Y * ca

    def dd(polys, close=True):
        return ' '.join('M' + ' L'.join('%.1f,%.1f' % P(x, y) for x, y in p) + (' Z' if close else '') for p in polys)
    edge = shade(paper_col, 0.55)
    out = (f'<path d="{dd(d["paper"])}" fill="{paper_col}" fill-rule="evenodd"/>'
           f'<path d="{dd(d["dark"])}" fill="{shade(paper_col, 0.86)}" fill-rule="evenodd"/>'
           f'<path d="{dd(d["light"])}" fill="{shade(paper_col, 1.12)}" fill-rule="evenodd"/>'
           f'<path d="{dd(d["creases"], False)}" fill="none" stroke="{shade(paper_col, 0.72)}" stroke-width="1.4" stroke-linecap="round"/>'
           f'<path d="{dd(d["slits"], False)}" fill="none" stroke="#2F3A1C" stroke-width="2.4" stroke-linecap="round"/>'
           f'<path d="{dd(d["paper"])}" fill="none" stroke="{edge}" stroke-width="1.8" stroke-linejoin="round"/>')
    hand = ''
    if d['skin']:
        hand = (f'<path d="{dd(d["skin"])}" fill="{SKIN[2]}" fill-rule="evenodd" stroke="{SKIN[0]}" stroke-width="1.8" stroke-linejoin="round"/>'
                f'<path d="{dd(d["shadow"])}" fill="{SKIN[1]}" fill-rule="evenodd"/>'
                f'<path d="{dd(d.get("fingers", []), False)}" fill="none" stroke="{SKIN[0]}" stroke-width="1.6" stroke-linecap="round"/>')
    metal = ''
    for tip, base, w in BLADES.get(name, ()):     # scissors blade, measured on the photo
        ux, uy = base[0] - tip[0], base[1] - tip[1]; ln = math.hypot(ux, uy); nx, ny = -uy / ln, ux / ln
        poly_ = [tip, (base[0] + nx * w, base[1] + ny * w), (base[0] - nx * w * 0.3, base[1] - ny * w * 0.3)]
        metal += (f'<path d="{dd([poly_])}" fill="{METAL[2]}" stroke="{METAL[0]}" stroke-width="1.6" stroke-linejoin="round"/>'
                  f'<path d="{dd([[tip, base]], False)}" stroke="{METAL[3]}" stroke-width="1.2"/>')
    if framed:
        (fx0, fy0), (fx1, fy1) = P(0, 0), P(W, H)
        clip = f'<clipPath id="ph"><rect x="{fx0:.1f}" y="{fy0:.1f}" width="{fx1 - fx0:.1f}" height="{fy1 - fy0:.1f}" rx="22"/></clipPath>'
        return (f'<defs>{clip}</defs>'
                f'<rect x="{fx0:.1f}" y="{fy0:.1f}" width="{fx1 - fx0:.1f}" height="{fy1 - fy0:.1f}" rx="22" fill="#ECE8DE" filter="url(#shs)"/>'
                f'<g clip-path="url(#ph)"><g filter="url(#tex)">{out}{metal}{hand}</g></g>')
    return (ground(cx, cy + (y1 - y0) * s / 2, (x1 - x0) * s * 0.38, 16, 0.14) +
            f'<g filter="url(#sh)"><g filter="url(#tex)">{out}{metal}{hand}</g></g>')
