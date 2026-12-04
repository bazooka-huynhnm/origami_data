"""Redraw a photo-style step (photo collages, 3D-rendered diagrams with Before/After labels) as flat
vector art while keeping the original layout: every panel, label and symbol stays where it is.

  * ground   - transparent / white page, or a mid-grey table (GREY_TABLE models), is left out
  * ink      - dark lines, dashes, arrows and label text, traced thin and crisp, drawn on top
  * red      - red symbols (arrows, dotted cut lines) traced like ink, kept red
  * paper    - the rest, k-means colour clusters in Lab, smoothed, one flat tone per cluster
Cached in data/col_<name>.json.  Needs numpy / scikit-image / pillow / scipy.
"""
import json, os
from core import INK

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, 'data')
SRC = os.path.join(os.environ.get('ORIG_IMAGES', os.path.join(os.path.dirname(os.path.dirname(HERE)), 'images')), 'product')   # ORIG_IMAGES: untouched source images (images/ may hold redraws)

GREY_TABLE = set()
WHITE_PAGE = set()          # white paper photographed on white: only pure white is the page
SKIN_FLAT = {}              # model -> how much skin shading is kept (default 0.25)
SKIN = set()                # photos with hands: skin shading is flattened so it does not break into brown blotches
K_COL = {}
WHITE_SIDE_C = {}           # model -> (chroma, (hue lo, hue hi)): tinted light tones that are the white side of the sheet
THIN_RED = set()            # thin anti-aliased red lines (flat diagrams): looser red test, lines kept solid
OPAQUE_PAGE = set()         # drawn on an opaque white page with compression noise: near-white is page
PHOTO_SMOOTH = set()        # real photos: smoother colour areas, no light rim along the cut-out edge
DARK_PAPER = set()          # black paper: only lines darker than the paper around them are ink
STYLIZE = set()             # illustration mode (prompt section 3): few flat tones, simplified shapes, ink outline,
                            # soft drop shadow, model set smaller in the frame - a redraw, not a trace of the photo
STYLE_LIGHT = set()
STYLE_EXCLUDE = {}          # model -> steps drawn close to the source (no illustration mode)         # milder illustration: more tones so creases read, finer shapes, closer to the source
ADAPT_TABLE = set()         # table found by its own measured grey (white paper in shade stays paper)
TABLE_HI = {}               # model -> lightest grey that is still table (default 0.72)
TABLE_GROW = {}             # px the table reaches into cast shadows (default 5)
NO_THIN_RED = set()         # drawn hands whose reddish outlines are not symbols
SRC_NAME = {}               # model key -> file prefix (when names clash)                  # colour clusters per model (default 14)


def _trace(m, sig, tol, amin, s):
    import numpy as np
    from skimage import measure, filters
    f = filters.gaussian(np.pad(m.astype(float), 3), sig) if sig else np.pad(m.astype(float), 3)
    out = []
    for c in measure.find_contours(f, 0.5):
        c = measure.approximate_polygon(c, tolerance=tol)
        if len(c) < 4:
            continue
        x, y = c[:, 1] - 3, c[:, 0] - 3
        if 0.5 * abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1))) < amin:
            continue
        out.append([(round(float(a) / s, 2), round(float(b) / s, 2)) for a, b in zip(x, y)])
    return out


def analyze(name, size=1200):
    fn = os.path.join(DATA, f'col_{name}.json')
    if os.path.exists(fn):
        return json.load(open(fn))
    import numpy as np
    from PIL import Image
    from scipy import ndimage
    from skimage import measure, morphology, color, filters
    base = name.rsplit('_', 1)[0]
    EX = int(name.rsplit('_', 1)[1]) in STYLE_EXCLUDE.get(base, ())   # steps drawn close to the source
    S, SL = base in STYLIZE and not EX, base in STYLE_LIGHT and not EX
    im0 = Image.open(os.path.join(SRC, SRC_NAME.get(base, base) + '_' + name.rsplit('_', 1)[1] + '.webp')).convert('RGBA')
    W0, H0 = im0.size
    s = size / max(W0, H0)
    im = im0.resize((round(W0 * s), round(H0 * s)), Image.LANCZOS)
    arr = np.asarray(im).astype(float) / 255
    al = arr[..., 3]
    rgb = arr[..., :3] * al[..., None] + (1 - al[..., None])
    H, W = al.shape
    L = rgb.mean(2); sat = rgb.max(2) - rgb.min(2)
    # ground
    wt = 0.985 if base in WHITE_PAGE else 0.93 if base in OPAQUE_PAGE else 0.955
    ground = (al < 0.5) | ((rgb.min(2) > wt) & (sat < 0.035))
    on_table = base in GREY_TABLE and (al < 0.5).mean() < 0.3      # a cut-out photo (finished model) has no table
    if on_table:
        # grey label pills ("Before" in white on a see-through dark pill): white words on a darker-than-table patch
        Lm9 = ndimage.median_filter(L, size=21)
        wtext = (L > 0.78) & (sat < 0.08) & (Lm9 < 0.52)
        lab_w = measure.label(wtext)
        szw = np.bincount(lab_w.ravel()); szw[0] = 0
        wtext &= (szw[lab_w] >= 4) & (szw[lab_w] < 0.001 * H * W)
        pill = ndimage.binary_closing(ndimage.binary_dilation(wtext, iterations=7), iterations=4) & (L < 0.55) | wtext
        if base in ADAPT_TABLE:
            ring = np.zeros_like(L, bool); ring[:6] = ring[-6:] = True; ring[:, :6] = ring[:, -6:] = True
            Lt = float(np.median(L[ring & (sat < 0.1) & (L > 0.2) & (L < 0.8)]))
            table = ndimage.median_filter((sat < 0.12) & (np.abs(L - Lt) < 0.15), size=9) & ~pill
        else:
            table = ndimage.median_filter((sat < 0.12) & (L > 0.28) & (L < TABLE_HI.get(base, 0.72)), size=9) & ~pill   # dark label pills are not table
        lab_t = measure.label(table)
        sz = np.bincount(lab_t.ravel()); sz[0] = 0
        ground |= sz[lab_t] > 0.01 * H * W
        dark = L < 0.35                                                 # numbers / labels printed on the table
        lab_d = measure.label(dark)
        szd = np.bincount(lab_d.ravel()); szd[0] = 0
        dark &= szd[lab_d] < 0.0015 * H * W                             # small marks only, not cast shadows
        ground &= ~ndimage.binary_dilation(dark, iterations=2)
        # cast shadows and soft edges next to the table are table too (a few px, so tools and arrows stay)
        tl = (sat < 0.14) & (L > 0.24) & (L < (Lt + 0.15 if base in ADAPT_TABLE else TABLE_HI.get(base, 0.72) + 0.02)) & \
            ~ndimage.binary_dilation(dark, iterations=2)
        ground |= ndimage.binary_dilation(ground, iterations=TABLE_GROW.get(base, 5), mask=tl & ~pill)
        ground &= ~pill
    lab_g = measure.label(ground)
    keep = set(np.unique(np.concatenate([lab_g[0], lab_g[-1], lab_g[:, 0], lab_g[:, -1]]))) - {0}
    sz = np.bincount(lab_g.ravel()); sz[0] = 0
    ground = np.isin(lab_g, list(keep)) if on_table else (np.isin(lab_g, list(keep)) | (al < 0.5))
    if base in OPAQUE_PAGE:
        ground = lab_g > 0                       # white page shows through closed arrow loops too
    obj = ~ground
    if on_table and base in ADAPT_TABLE:          # lighter table at the photo's edge (vignetting): grey, touching the border
        lab_e = measure.label(obj)
        edge_ids = set(np.unique(np.concatenate([lab_e[0], lab_e[-1], lab_e[:, 0], lab_e[:, -1]]))) - {0}
        for k in edge_ids:
            m = lab_e == k
            if sat[m].mean() < 0.06 and (L[m] < 0.3).mean() < 0.02:
                obj &= ~m; ground |= m
    ghost = np.zeros_like(obj)
    Lm = ndimage.median_filter(L, size=15)
    if on_table:
        # white outline drawings over the table (hands): drawn as thin grey lines, not as paper
        light = (L > Lm + 0.08) & (sat < 0.12)
        thin = light & ~morphology.binary_opening(light, morphology.disk(3))
        ghost = thin & (ndimage.uniform_filter(ground.astype(float), 15) > 0.45)
        ghost = morphology.remove_small_objects(ghost, max_size=12)
        obj &= ~ghost
    # ink: dark and darker than its surroundings, not saturated
    if base in DARK_PAPER:
        ink = obj & (L < 0.3) & (L < Lm - 0.09) & (sat < 0.3)      # skin creases are lighter than this
    elif SL:
        ink = obj & (((L < 0.28) & (sat < 0.4)) | ((L < 0.58) & (L < Lm - 0.15) & (sat < 0.24)))
    elif S:                       # textured coloured paper: only clearly dark, colourless marks are lines
        ink = obj & (((L < 0.25) & (sat < 0.35)) | ((L < 0.55) & (L < Lm - 0.18) & (sat < 0.18)))
    else:
        ink = obj & (((L < 0.3) & (sat < 0.45)) | ((L < 0.6) & (L < Lm - 0.12) & (sat < 0.3)))
    lab_i = measure.label(ink)
    szi = np.bincount(lab_i.ravel()); szi[0] = 0
    ink &= szi[lab_i] >= (15 if base in DARK_PAPER or S else 3) if not SL else szi[lab_i] >= 18     # paper grain specks are not lines
    thick = morphology.binary_opening(ink, morphology.disk(3))      # filled dark areas (shadows, label pills) are paper
    if base in OPAQUE_PAGE:
        thick[:] = False                                            # printed page: bold words stay ink
    ink &= ~morphology.binary_dilation(thick, morphology.disk(1))
    # light grey label text on the white page (sizes, captions): kept as grey text
    lab_o = measure.label(obj)
    szo = np.bincount(lab_o.ravel()); szo[0] = 0
    text = obj & (L < 0.86) & (sat < 0.1) & (Lm > 0.9) & (szo[lab_o] < 0.0006 * H * W) & ~ink
    # faint dimension lines / captions on a white page (some are so light they read as page)
    cand = (al >= 0.5) & (L < 0.95) & (sat < 0.06) & (Lm > 0.97)
    lab_c = measure.label(cand)
    szc = np.bincount(lab_c.ravel()); szc[0] = 0
    text |= cand & (szc[lab_c] >= 6) & (szc[lab_c] < 0.0006 * H * W)
    # see-through dimension lines (drawn with partial alpha) away from the model
    semi = (al > 0.1) & (al < 0.5) & (L < 0.93) & ~ndimage.binary_dilation(obj, iterations=4)
    lab_c = measure.label(semi)
    szc = np.bincount(lab_c.ravel()); szc[0] = 0
    text |= semi & (szc[lab_c] >= 6) & (szc[lab_c] < 0.0006 * H * W)
    text &= ~ndimage.binary_dilation(ink, iterations=2)            # not the soft rim of black words
    if text.any() and base not in OPAQUE_PAGE:                     # dark cores of the same faint words: one tone
        lab_k = measure.label(ink)
        near = np.unique(lab_k[ndimage.binary_dilation(text, iterations=3) & ink])
        szk = np.bincount(lab_k.ravel())
        near = [k for k in near if k and szk[k] < 0.0006 * H * W]
        if near:
            mv = np.isin(lab_k, near)
            text |= mv; ink &= ~mv
        text = ndimage.binary_closing(text, iterations=1)
    obj |= text; ground &= ~text
    red = obj & (rgb[..., 0] - np.maximum(rgb[..., 1], rgb[..., 2]) > 0.22) & (rgb[..., 0] > 0.5) & (rgb[..., 1] < 0.45) & \
        (ndimage.uniform_filter((rgb[..., 0] - np.maximum(rgb[..., 1], rgb[..., 2]) > 0.22).astype(float), 9) < 0.5)
    if base in THIN_RED:
        red |= obj & (rgb[..., 0] - np.maximum(rgb[..., 1], rgb[..., 2]) > 0.1) & (rgb[..., 0] > 0.42)
        red = ndimage.binary_closing(red, iterations=1) & obj
    mx = rgb.max(2); hue = color.rgb2hsv(rgb)[..., 0] * 360
    thin_red = obj & ((hue > 335) | (hue < 12)) & ((mx - rgb.min(2)) / np.maximum(mx, 1e-3) > 0.25) & (rgb[..., 0] > 0.5)
    if base not in SKIN and base not in NO_THIN_RED:
        red |= thin_red & (ndimage.uniform_filter(thin_red.astype(float), 9) < 0.5)    # thin pale red arrows
    red = morphology.remove_small_objects(red, max_size=30 if base in SKIN else 4)
    # specks: tiny bits with no line in them (table grain, shadow crumbs)
    keep_o = np.zeros(szo.shape, bool)
    keep_o[np.unique(lab_o[ink | red | text])] = True
    speck = obj & (szo[lab_o] < 0.0002 * H * W) & ~keep_o[lab_o]
    if on_table:
        # loose dark crumbs on the table (glass rod / pencil edges): parts that are nearly all ink
        inkn = np.bincount(lab_o[ink].ravel(), minlength=len(szo))
        redn = np.bincount(lab_o[red].ravel(), minlength=len(szo))
        thk = np.bincount(lab_o[thick].ravel(), minlength=len(szo))
        satm = np.bincount(lab_o.ravel(), weights=sat.ravel(), minlength=len(szo)) / np.maximum(szo, 1)
        junk = (redn == 0) & (((inkn > 0.6 * szo) & (szo < 0.003 * H * W)) |
                              ((satm < 0.1) & (thk == 0) & (szo < 0.0025 * H * W)))    # grey glass / tool bits
        junk[0] = False
        speck |= obj & junk[lab_o]
    obj &= ~speck; ink &= obj; ground |= speck
    # printed words and symbols on the page: a part that is mostly ink is drawn as ink only (no grey halo, no outline)
    lab_o = measure.label(obj)
    szo = np.bincount(lab_o.ravel()); szo[0] = 0
    inkn = np.bincount(lab_o[ink | text].ravel(), minlength=len(szo))
    thk = np.bincount(lab_o[thick].ravel(), minlength=len(szo))
    glyph = (inkn > 0.3 * szo) & (thk < 0.2 * szo) & (szo < 0.004 * H * W)
    glyph[0] = False
    gm = obj & glyph[lab_o] & ~ink & ~red & ~text
    obj &= ~gm; ground |= gm
    # paper colours (ink pixels take their neighbour's colour so fills meet under the lines)
    fill = obj & ~ink & ~red & ~text
    rim = fill & ndimage.binary_dilation((ink | text) if base in OPAQUE_PAGE else text, iterations=3) & (L > 0.5) & (ndimage.uniform_filter((L > 0.93).astype(float), 15) > 0.5)
    fill &= ~rim; obj &= ~rim; ground |= rim
    lab = color.rgb2lab(filters.gaussian(rgb, 0.9 if EX else 1.6 if SL else 3.2 if S else 2.2 if base in PHOTO_SMOOTH else 1.2, channel_axis=-1))   # smooth paper grain before clustering
    X = lab[fill]
    k = K_COL.get(base, 14 if SL else 8 if S else 22 if EX else 16)
    rng = np.random.default_rng(7)
    smp = X[rng.choice(len(X), min(40000, len(X)), replace=False)]
    C = [smp[0]]
    for _ in range(k - 1):                                  # farthest-point init keeps small distinct colours
        dmin = np.min([((smp - c) ** 2).sum(1) for c in C], axis=0)
        C.append(smp[dmin.argmax()])
    C = np.array(C)
    for _ in range(20):
        lb = ((smp[:, None] - C[None]) ** 2).sum(2).argmin(1)
        C = np.array([smp[lb == j].mean(0) if (lb == j).any() else C[j] for j in range(len(C))])
    lbl = np.full((H, W), 255, np.uint8)
    lbl[fill] = ((X[:, None] - C[None]) ** 2).sum(2).argmin(1)
    lbl[fill & ndimage.binary_dilation(ink | red, iterations=2)] = 255   # soft rims of lines take the paper colour
    if base in PHOTO_SMOOTH:                       # the cut-out edge is blended with white: take colours from inside
        lbl[fill & (ndimage.distance_transform_edt(obj) <= 7)] = 255
    idx = ndimage.distance_transform_edt(lbl == 255, return_distances=False, return_indices=True)
    full = lbl[idx[0], idx[1]]
    full = filters.rank.modal(full, morphology.disk(3 if SL else 6 if S else 4 if base in PHOTO_SMOOTH else 2))
    full[ground] = 255
    papers = []
    for j in range(len(C)):
        m = full == j
        if m.sum() < 30:
            continue
        r_ = color.lab2rgb(C[j][None, None, :])[0, 0]
        papers.append(dict(rgb=[float(v) for v in r_], area=int(m.sum()),
                           polys=_trace(m, 0.9, 0.8, 14, s) if SL else _trace(m, 1.3, 1.3, 24, s) if S else _trace(m, 0.8, 0.7, 12, s)))
    papers.sort(key=lambda p: -p['area'])
    # dots of dotted lines are tiny: grow them so the smoothed trace keeps them
    lab_i = measure.label(ink)
    szi = np.bincount(lab_i.ravel()); szi[0] = 0
    small = (szi[lab_i] > 0) & (szi[lab_i] < 40)
    ink_g = ink | morphology.binary_dilation(small, morphology.disk(1))
    d = dict(size=[W0, H0], papers=papers,
             ink=_trace(ink_g, 0.5, 0.4, 2, s),
             red=_trace(red |
                        morphology.binary_dilation(red & (ndimage.distance_transform_edt(red) < 1.5),
                                                   morphology.disk(1)), 0.5, 0.4, 2, s),
             text=_trace(text | morphology.binary_dilation(text, morphology.disk(1)), 0.5, 0.4, 2, s),
             ghost=_trace(ghost, 0.6, 0.5, 4, s),
             silhouette=_trace(obj & ~text, 1.0, 0.8, 40, s))
    json.dump(d, open(fn, 'w'))
    return d


def _hex(rgb):
    return '#%02X%02X%02X' % tuple(int(round(max(0, min(1, v)) * 255)) for v in rgb)


def _tone(papers, base, sl=None):
    """Photo whites look grey on a white page: lift the white sheet to near white and flatten its shading
    bands; for SKIN models also flatten the skin shading."""
    import numpy as np
    from skimage import color
    lab = [color.rgb2lab(np.array(p['rgb'])[None, None, :])[0, 0] for p in papers]
    C = [float(np.hypot(c[1], c[2])) for c in lab]
    cw, (hlo, hhi) = WHITE_SIDE_C.get(base, (14, (0, 0)))
    hue = [float(np.degrees(np.arctan2(c[2], c[1]))) % 360 for c in lab]
    isw = [C[i] < 14 or (C[i] < cw and hlo < hue[i] < hhi) for i in range(len(lab))]
    neutral = [(p['area'], i) for i, p in enumerate(papers) if isw[i] and lab[i][0] > 60]
    out = [p['rgb'] for p in papers]
    if neutral:
        Lw = lab[max(neutral)[1]][0]
        sl = (base in STYLE_LIGHT) if sl is None else sl
        a = min(1.0, (100 - (89 if sl else 93)) / max(1e-3, 100 - Lw))   # milder lift keeps crease shading
        for i, c in enumerate(lab):
            if isw[i]:
                w = float(np.clip((c[0] - 50) / 15, 0, 1))
                if cw > 14:                            # tinted whites: the white side, made neutral
                    w2 = float(np.clip((c[0] - 60) / 10, 0, 1))
                    c = np.array([c[0], c[1] * (1 - 0.85 * w2), c[2] * (1 - 0.85 * w2)])
                aa = a if (c[0] >= Lw or a > 0.98 or sl) else min(a, 0.4)   # only grey-lit photos       # shade bands of the sheet flattened
                L2 = c[0] * (1 - w) + w * (100 - (100 - c[0]) * aa)
                out[i] = color.lab2rgb(np.array([[[L2, c[1] * (1 - 0.4 * w), c[2] * (1 - 0.4 * w)]]]))[0, 0].tolist()
    if base in SKIN:
        sk = [(p['area'], i) for i, p in enumerate(papers) if 14 <= C[i] < 45 and -10 < hue[i] < 85 or 330 < hue[i] and 14 <= C[i] < 45]
        if sk:
            ms = lab[max(sk)[1]]
            for i, c in enumerate(lab):
                if C[i] < 10 and 48 < c[0] < 80:          # neutral shade next to skin (lit black card is darker)
                    lab[i] = np.array([c[0], ms[1] * 0.8, ms[2] * 0.8]); C[i] = float(np.hypot(lab[i][1], lab[i][2]))
        for i, c in enumerate(lab):
            h = np.degrees(np.arctan2(c[2], c[1]))
            if 10 <= C[i] < 45 and -10 < h < 85 and 5 < c[0] < 84:
                L2 = 72 + (c[0] - 72) * SKIN_FLAT.get(base, 0.25)
                k = min(1.0, 28 / C[i])
                out[i] = color.lab2rgb(np.array([[[L2, c[1] * k, c[2] * k]]]))[0, 0].tolist()
    return out


def body(name, box=(24, 24, 776, 776)):
    d = analyze(name)
    bse = name.rsplit('_', 1)[0]
    sty = bse in STYLIZE and int(name.rsplit('_', 1)[1]) not in STYLE_EXCLUDE.get(bse, ())
    if sty:
        box = (48, 48, 752, 752) if name.rsplit('_', 1)[0] in STYLE_LIGHT else (70, 70, 730, 730)   # own framing
    ex = int(name.rsplit('_', 1)[1]) in STYLE_EXCLUDE.get(bse, ())
    tones = [p['rgb'] for p in d['papers']] if ex else _tone(d['papers'], bse, bse in STYLE_LIGHT)   # close-to-source: true tones
    W0, H0 = d['size']
    s = min((box[2] - box[0]) / W0, (box[3] - box[1]) / H0)
    ox = (box[0] + box[2] - W0 * s) / 2
    oy = (box[1] + box[3] - H0 * s) / 2

    def dd(polys):
        return ' '.join('M' + ' L'.join('%.1f,%.1f' % (ox + x * s, oy + y * s) for x, y in p) + ' Z' for p in polys)
    fills = ''.join(f'<path d="{dd(p["polys"])}" fill="{_hex(t)}" stroke="{_hex(t)}" stroke-width="1.6" '
                    f'stroke-linejoin="round" fill-rule="evenodd"/>' for p, t in zip(d['papers'], tones) if p['polys'])
    if sty:
        lw = 1.5 if name.rsplit('_', 1)[0] in STYLE_LIGHT else 2.4
        edge = f'<path d="{dd(d["silhouette"])}" fill="none" stroke="{INK}" stroke-opacity="0.85" stroke-width="{lw}" stroke-linejoin="round"/>'
        return (f'<g filter="url(#sh)"><g filter="url(#tex)">{fills}</g></g>{edge}'
                f'<path d="{dd(d["red"])}" fill="#D9342B" fill-rule="evenodd"/><path d="{dd(d["ink"])}" fill="{INK}" fill-rule="evenodd"/>'
                + (f'<path d="{dd(d.get("text", []))}" fill="{INK}" fill-rule="evenodd"/>' if d.get('text') else '')
                + (f'<path d="{dd(d.get("ghost", []))}" fill="#A9A6A0" fill-rule="evenodd"/>' if d.get('ghost') else ''))
    edge = '' if name.rsplit('_', 1)[0] in PHOTO_SMOOTH else \
        f'<path d="{dd(d["silhouette"])}" fill="none" stroke="#000000" stroke-opacity="0.35" stroke-width="1.1"/>'
    ink = f'<path d="{dd(d["ink"])}" fill="{INK}" fill-rule="evenodd"/>'
    red = f'<path d="{dd(d["red"])}" fill="#D9342B" fill-rule="evenodd"/>'
    text = f'<path d="{dd(d.get("text", []))}" fill="{INK}" fill-opacity="0.85" fill-rule="evenodd"/>' if d.get('text') else ''
    ghost = f'<path d="{dd(d.get("ghost", []))}" fill="#A9A6A0" fill-rule="evenodd"/>' if d.get('ghost') else ''
    return f'<g filter="url(#tex)">{fills}</g>{ghost}{edge}{text}{red}{ink}'
