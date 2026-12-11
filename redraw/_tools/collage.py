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
TAGS = set()                # Before/After labels found and redrawn as clean vector tags with real text
GHOST_ERASE = set()         # faded (mid-animation) labels / numbers on the white page: dropped, not traced
MANUAL_ERASE = {}           # step name -> [[x0, y0, x1, y1]] (analysis px): faded marks there become page (paper colour kept)
MANUAL_TAGS = {}            # step name -> [[x0, y0, x1, y1, kind]] (analysis px) for tags too faded to find
STYLE_LIGHT = set()
STYLE_MID = set()           # (with STYLE_LIGHT) further from the source: fewer flat tones, own framing, bold outline, light band
STYLE_EXCLUDE = {}          # model -> steps drawn close to the source (no illustration mode)         # milder illustration: more tones so creases read, finer shapes, closer to the source
ADAPT_TABLE = set()         # table found by its own measured grey (white paper in shade stays paper)
TABLE_HI = {}               # model -> lightest grey that is still table (default 0.72)
SHADE_REACH = {}            # px the table reaches across thin white outlines (hand icons) to grey inside
PILL_L = {}                 # label pills are darker than this (white outline icons on the table are not pills)
NO_AUTO_TAGS = set()        # steps whose tags are only the MANUAL_TAGS ones
CLOSE_ANY = set()
MANUAL_FACES = {}           # step -> [[[x, y], ...], 'lt'|'dk']: flap layers lighter / darker (analysis px)
FACE_PAPER = '#E8C7AE'      # flap layer base: a paper tone the model's recolour maps to its paper
LINE_W = {}                 # step -> px radius of the manual fold lines
MANUAL_LINES = {}           # step -> [[x0, y0, x1, y1]] (analysis px): fold edges drawn as straight lines
EDGE_LINES = {}             # step -> (low, high) canny thresholds: faint flap edges drawn as soft lines
ICON_HOLES = set()          # white outline icons on the table: the grey inside is table, not a printed mark
HULL_SHEETS = set()         # steps: near-rectangular sheets get their convex outline (torn-looking edges)
OBJ_CLOSE = {}              # px: close notches / slits in the sheets' outline (torn-looking edges, crease gaps)
SHADE_LO = {}               # darkest grey still taken as table shadow (default 0.18; black sticks stay)
SHADE_GROUND = set()        # darker table (shadows, vignetting) touching the table: ground too (colourless mid greys)
TABLE_GROW = {}             # px the table reaches into cast shadows (default 5)
NEUTRAL_INK = set()         # dark coloured paper (deep green shade): only colourless marks are ink, grain specks are not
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


_TPL = []
DEBUG_TAGS = False


def _tag_templates():
    """clean Before / After tags cut from hummingbird_14 (large, sharp), as grey images"""
    import numpy as np
    from PIL import Image
    if not _TPL:
        im0 = Image.open(os.path.join(SRC, 'hummingbird_14.webp')).convert('RGBA')
        W0, H0 = im0.size; sc = 1200 / max(W0, H0)
        im = np.asarray(im0.resize((round(W0 * sc), round(H0 * sc)), Image.LANCZOS)).astype(float) / 255
        al = im[..., 3]; L = (im[..., :3] * al[..., None] + (1 - al[..., None])).mean(2)
        for x0, y0, x1, y1, k in _find_tags_shape(L, al):
            _TPL.append((k.rstrip('*'), L[y0:y1, x0:x1]))
    return _TPL


def _find_tags(L, al, sat=None):
    """shape test plus multi-scale template match; overlapping finds merged"""
    import numpy as np
    from PIL import Image
    from skimage.feature import match_template, peak_local_max
    from skimage import measure
    H, W = L.shape
    found = [t + [1.0] for t in _find_tags_shape(L, al)]
    for k, T in _tag_templates():
        th, tw = T.shape
        for h in np.geomspace(20, 130, 14):
            sc = h / th
            Ts = np.asarray(Image.fromarray((T * 255).astype(np.uint8)).resize((max(8, round(tw * sc)), max(6, round(h))), Image.LANCZOS)) / 255.0
            if Ts.shape[0] >= H or Ts.shape[1] >= W:
                continue
            m = match_template(L, Ts)
            for y, x in peak_local_max(m, min_distance=int(h), threshold_abs=0.85 if k == 'before' else 0.8):
                found.append([int(x), int(y), int(x + Ts.shape[1]), int(y + Ts.shape[0]), k, float(m[y, x])])
    found.sort(key=lambda t: -t[5])
    keep = []
    for t in found:
        ok = True
        for u in keep:
            ix = max(0, min(t[2], u[2]) - max(t[0], u[0])); iy = max(0, min(t[3], u[3]) - max(t[1], u[1]))
            if ix * iy > 0.25 * min((t[2] - t[0]) * (t[3] - t[1]), (u[2] - u[0]) * (u[3] - u[1])):
                ok = False; break
        if ok:
            keep.append(t)
    for t in list(keep):                               # faded Before tag right against the left of an After tag
        if t[4].rstrip('*') != 'after':
            continue
        x0, y0, x1, y1 = t[:4]; h = y1 - y0
        if any(u[4].rstrip('*') == 'before' and abs(u[2] - x0) < 0.6 * h and abs(u[1] - y0) < 0.5 * h for u in keep):
            continue
        bx0 = max(0, int(x0 - 1.25 * (x1 - x0)))
        reg = L[y0:y1, bx0:x0]; ra = al[y0:y1, bx0:x0]
        if reg.size and ra.mean() > 0.45 and reg.mean() < 0.72 and (sat is None or sat[y0:y1, bx0:x0].mean() < 0.12):
            cols = np.where(ra.mean(0) > 0.4)[0]
            nb = [bx0 + int(cols[0]), y0, bx0 + int(cols[-1]) + 1, y1] if len(cols) else None
            if nb and any(min(nb[2], u[2]) - max(nb[0], u[0]) > 0.3 * (nb[2] - nb[0]) and abs(u[1] - y0) < h for u in keep):
                continue                               # a real tag already sits there
            if len(cols) > 1.5 * h:
                keep.append([bx0 + int(cols[0]), y0, bx0 + int(cols[-1]) + 1, y1, 'before*', 0.9])
    out = []
    for t in keep:                                     # dark pill: 'Then' has 4 letters, 'Before' 6
        if t[4].rstrip('*') == 'before':
            x0, y0, x1, y1 = t[:4]; h = y1 - y0
            box = L[y0:y1, x0:x1]
            w = x1 - x0                                # word length right of the icon (pill rim left out)
            qs = [q.bbox for q in measure.regionprops(measure.label(box > 0.6))
                  if q.bbox[1] > 1.05 * h and q.bbox[3] < w - 0.4 * h and 0.2 * h < q.bbox[2] - q.bbox[0] < 0.85 * h]
            if qs and (max(q[3] for q in qs) - min(q[1] for q in qs)) < 1.35 * h:
                t[4] = 'then' + ('*' if t[4].endswith('*') else '')
    for t in keep:                                     # a tag is black and white: no coloured paper, right dark / light share
        x0, y0, x1, y1, k = t[:5]
        box = L[y0:y1, x0:x1]
        if box.size == 0:
            continue
        if k.endswith('*'):                            # whole pill island: shape already proves it
            if sat is None or sat[y0:y1, x0:x1].mean() < 0.12:
                out.append([x0, y0, x1, y1, k[:-1]] + ([t[5]] if DEBUG_TAGS else []))
            continue
        if sat is not None and sat[y0:y1, x0:x1].mean() > 0.12:
            continue
        if k in ('before', 'then') and not ((box < 0.25).mean() > 0.4 and 0.04 < (box > 0.6).mean() < 0.5):
            continue
        if k == 'after' and not ((box > 0.8).mean() > 0.45 and 0.03 < (box < 0.45).mean() < 0.4):
            continue
        out.append(t[:5] + ([t[5]] if DEBUG_TAGS else []))
    return out


def _find_tags_shape(L, al):
    """Before tags: dark rounded pill with light words. After tags: opaque light pill ending in a dark round icon.
    Returns [(x0, y0, x1, y1, kind)] in analysis pixels."""
    import numpy as np
    from scipy import ndimage
    from skimage import measure
    H, W = L.shape
    op = al > 0.5
    dk = ndimage.binary_fill_holes((L < 0.3) & op)
    lab = measure.label(dk)
    tags, circles = [], []
    for r in measure.regionprops(lab):
        y0, x0, y1, x1 = r.bbox
        h, w = y1 - y0, x1 - x0
        if h < 0.007 * H or h > 0.1 * H:
            continue
        box = L[y0:y1, x0:x1]
        ext = r.area / float(h * w)
        light = (box > 0.6).mean()
        if 2.3 < w / h < 9 and ext > 0.78 and 0.04 < light < 0.5:
            tags.append([x0, y0, x1, y1, 'before'])
        elif 0.75 < w / h < 1.33 and 0.5 < ext < 0.9 and 0.04 < light < 0.6:
            circles.append((x0, y0, x1, y1))
    # a tag cut out on its own: an opaque pill-shaped island on the transparent ground, words inside
    for r in measure.regionprops(measure.label(ndimage.binary_fill_holes(op))):
        y0, x0, y1, x1 = r.bbox
        h, w = y1 - y0, x1 - x0
        if not (0.012 * H < h < 0.1 * H and 2.0 < w / h < 10 and r.area / float(h * w) > 0.7):
            continue
        if any(t[0] - 4 <= x0 and x1 <= t[2] + 4 and t[1] - 4 <= y0 and y1 <= t[3] + 4 for t in tags):
            continue
        inner = [t for t in tags if t[4] == 'before' and x0 - 4 <= t[0] and t[2] <= x1 + 4 and y0 - 6 <= t[1] and t[3] <= y1 + 6]
        if inner:                                      # Before | After island: the dark pill is known, the rest is After
            t = inner[0]; t[0] = min(t[0], x0)
            if x1 - t[2] > 1.5 * h:
                tags.append([t[2], y0, x1, y1, 'after*'])     # trusted: its words may be faded
            continue
        box = L[y0:y1, x0:x1]
        kw = max(5, h)
        cm = np.convolve(np.pad(box.mean(0), kw, mode='edge'), np.ones(kw) / kw, 'same')[kw:-kw]   # column brightness, words blurred out
        if box.mean() < 0.45:
            tags.append([x0, y0, x1, y1, 'before*'])
        elif cm[: w // 2].min() < 0.35 and cm[-(w // 4):].mean() > 0.7:  # Before | After joined
            i0 = int(np.argmin(cm[: w // 2]))
            cut = x0 + i0 + int(np.argmax(cm[i0:] > 0.62))
            tags.append([x0, y0, cut, y1, 'before*']); tags.append([cut, y0, x1, y1, 'after*'])
        elif (box > 0.8).mean() > 0.5 and 0.03 < (box < 0.45).mean() < 0.4:
            tags.append([x0, y0, x1, y1, 'after'])
    for x0, y0, x1, y1 in circles:
        d = max(x1 - x0, y1 - y0); cy = (y0 + y1) / 2
        if any(t[0] - 2 <= x0 and x1 <= t[2] + 2 and t[1] - 2 <= y0 and y1 <= t[3] + 2 for t in tags):
            continue                                   # the white icon inside a Before tag
        hy0, hy1 = int(cy - 0.55 * d), int(cy + 0.55 * d)
        rx0, rx1 = max(0, int(x0 - 3.6 * d)), int(x0 - 0.2 * d)
        if rx1 - rx0 < 2 * d or hy0 < 0 or hy1 >= H:
            continue
        R = L[hy0:hy1, rx0:rx1]; Ro = op[hy0:hy1, rx0:rx1]
        above = op[max(0, int(cy - 1.05 * d)), rx0:rx1].mean(); below = op[min(H - 1, int(cy + 1.05 * d)), rx0:rx1].mean()
        letters = 0                                   # dark letters of the word, on the icon's line
        for q in measure.regionprops(measure.label(R < 0.45)):
            qy0, qx0, qy1, qx1 = q.bbox
            if 0.3 * d < qy1 - qy0 < 1.05 * d and abs((qy0 + qy1) / 2 - (cy - hy0)) < 0.35 * d and q.area > 4:
                letters += 1
        if Ro.mean() > 0.9 and (R > 0.8).mean() > 0.45 and 0.03 < (R < 0.45).mean() < 0.42 and \
                ((above < 0.5 and below < 0.5) or letters >= 3):
            nx0 = rx0
            for t in tags:                             # joined to a Before tag on the same row
                if t[4] == 'before' and abs((t[1] + t[3]) / 2 - cy) < 0.3 * d and x0 - 6 * d < t[2] < x0:
                    nx0 = t[2]
            tags.append([nx0, int(cy - 0.58 * d), x1, int(cy + 0.58 * d), 'after'])
    return tags


def _fold_lines(L, paper, avoid, lo, hi, H, W):
    """faint flap edges of a photographed sheet: tone-step segments merged per line and grown to the sheet's
    edge or the next fold, so each fold reads as one continuous straight line"""
    import numpy as np
    from scipy import ndimage
    from skimage import feature, measure
    e = feature.canny(L, sigma=2.0, low_threshold=lo, high_threshold=hi)
    e &= ndimage.binary_erosion(paper, iterations=6) & ~avoid
    lab = measure.label(e, connectivity=2)
    cand = []
    for r in measure.regionprops(lab):
        if r.area >= 25 and r.eccentricity > 0.95 and r.axis_major_length >= 45:
            c = r.coords.astype(float); cy, cx = c.mean(0)
            o = r.orientation; dy, dx = np.cos(o), np.sin(o)
            t = (c[:, 0] - cy) * dy + (c[:, 1] - cx) * dx
            cand.append([np.array([cx + t.min() * dx, cy + t.min() * dy]), np.array([cx + t.max() * dx, cy + t.max() * dy])])
    # merge segments on one line (same direction, close to the line), longest first
    cand.sort(key=lambda q: -np.linalg.norm(q[1] - q[0]))
    lines = []
    for p0, p1 in cand:
        d = (p1 - p0) / np.linalg.norm(p1 - p0); placed = False
        for ln in lines:
            q0, q1 = ln; u = (q1 - q0) / np.linalg.norm(q1 - q0)
            ang = np.degrees(np.arccos(min(1, abs(np.dot(d, u)))))
            nrm = np.array([-u[1], u[0]])
            if ang < 6 and abs(np.dot(p0 - q0, nrm)) < 13 and abs(np.dot(p1 - q0, nrm)) < 13:
                ts = [0, np.dot(q1 - q0, u), np.dot(p0 - q0, u), np.dot(p1 - q0, u)]
                ln[0], ln[1] = q0 + min(ts) * u, q0 + max(ts) * u; placed = True; break
        if not placed:
            lines.append([p0.copy(), p1.copy()])
    lines = [l for l in lines if np.linalg.norm(l[1] - l[0]) >= 60]
    lines.sort(key=lambda q: -np.linalg.norm(q[1] - q[0]))
    inside = ndimage.binary_erosion(paper, iterations=2)
    drawn = np.zeros((H, W), bool); out = []
    dist_in = ndimage.distance_transform_edt(paper)
    for p0, p1 in lines:                        # grow each end to the paper edge or the next fold
        u = (p1 - p0) / np.linalg.norm(p1 - p0); ends = []
        for p, sgn in ((p0, -1), (p1, 1)):
            q = p.copy(); n = 0
            while True:
                nq = q + sgn * u; x, y = int(round(nq[0])), int(round(nq[1]))
                if not (0 <= x < W and 0 <= y < H) or not inside[y, x]: break
                if n > 4 and drawn[max(0, y - 3):y + 4, max(0, x - 3):x + 4].any():
                    q = nq; break
                q = nq; n += 1
                if n > 600: break
            ends.append(q)
        a, b = ends
        tt = np.linspace(0, 1, 40); pts = a[None] + tt[:, None] * (b - a)[None]
        dd = dist_in[np.clip(pts[:, 1].round().astype(int), 0, H - 1), np.clip(pts[:, 0].round().astype(int), 0, W - 1)]
        if np.median(dd) < 14:                    # runs along the sheet's outline: an edge, not a fold
            continue
        out.append((a, b))
        from skimage.draw import line
        rr, cc = line(int(round(a[1])), int(round(a[0])), int(round(b[1])), int(round(b[0])))
        ok = (rr >= 0) & (rr < H) & (cc >= 0) & (cc < W); drawn[rr[ok], cc[ok]] = True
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
    SM = SL and base in STYLE_MID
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
    TH = TABLE_HI.get(name, TABLE_HI.get(base, 0.72))
    on_table = (base in GREY_TABLE or name in GREY_TABLE) and (al < 0.5).mean() < 0.3      # a cut-out photo (finished model) has no table
    if on_table:
        # grey label pills ("Before" in white on a see-through dark pill): white words on a darker-than-table patch
        Lm9 = ndimage.median_filter(L, size=21)
        wtext = (L > 0.78) & (sat < 0.08) & (Lm9 < 0.52)
        lab_w = measure.label(wtext)
        szw = np.bincount(lab_w.ravel()); szw[0] = 0
        wtext &= (szw[lab_w] >= 4) & (szw[lab_w] < 0.001 * H * W)
        pill = ndimage.binary_closing(ndimage.binary_dilation(wtext, iterations=7), iterations=4) & (L < PILL_L.get(name, PILL_L.get(base, 0.55))) | wtext
        if base in ADAPT_TABLE:
            ring = np.zeros_like(L, bool); ring[:6] = ring[-6:] = True; ring[:, :6] = ring[:, -6:] = True
            Lt = float(np.median(L[ring & (sat < 0.1) & (L > 0.2) & (L < 0.8)]))
            table = ndimage.median_filter((sat < 0.12) & (np.abs(L - Lt) < 0.15), size=9) & ~pill
        else:
            table = ndimage.median_filter((sat < 0.12) & (L > 0.28) & (L < TH), size=9) & ~pill   # dark label pills are not table
        lab_t = measure.label(table)
        sz = np.bincount(lab_t.ravel()); sz[0] = 0
        ground |= sz[lab_t] > 0.01 * H * W
        dark = L < 0.35                                                 # numbers / labels printed on the table
        lab_d = measure.label(dark)
        szd = np.bincount(lab_d.ravel()); szd[0] = 0
        dark &= szd[lab_d] < 0.0015 * H * W                             # small marks only, not cast shadows
        if base in ICON_HOLES or name in ICON_HOLES:                    # grey inside a white outline icon (hand) is not a printed mark
            brt = L > 0.75
            for r in measure.regionprops(measure.label(dark)):
                y0, x0, y1, x1 = r.bbox
                y0, x0, y1, x1 = max(0, y0 - 5), max(0, x0 - 5), min(H, y1 + 5), min(W, x1 + 5)
                m_ = np.zeros((y1 - y0, x1 - x0), bool); m_[r.coords[:, 0] - y0, r.coords[:, 1] - x0] = True
                ring = morphology.binary_dilation(m_, morphology.disk(3)) & ~m_
                if brt[y0:y1, x0:x1][ring].mean() > 0.35:
                    dark[y0:y1, x0:x1] &= ~m_
        ground &= ~ndimage.binary_dilation(dark, iterations=2)
        # cast shadows and soft edges next to the table are table too (a few px, so tools and arrows stay)
        tl = (sat < 0.14) & (L > 0.24) & (L < (Lt + 0.15 if base in ADAPT_TABLE else TH + 0.02)) & \
            ~ndimage.binary_dilation(dark, iterations=2)
        ground |= ndimage.binary_dilation(ground, iterations=TABLE_GROW.get(base, 5), mask=tl & ~pill)
        ground &= ~pill
        if base in SHADE_GROUND or name in SHADE_GROUND:
            sh_ = (sat < 0.1) & (L > SHADE_LO.get(base, 0.18)) & (L < 0.66) & ~pill & ~ndimage.binary_dilation(dark, iterations=1)
            sh_ = morphology.binary_opening(sh_ & ~ground, morphology.disk(2))     # only the grey not yet ground
            lab_s = measure.label(sh_)
            touch = np.unique(lab_s[ndimage.binary_dilation(ground, iterations=SHADE_REACH.get(base, 2)) & sh_])
            bright = L > 0.7
            for t in touch[touch > 0]:
                r_ = lab_s == t
                ys, xs = np.nonzero(r_)
                y0, y1, x0, x1 = max(0, ys.min() - 14), min(H, ys.max() + 15), max(0, xs.min() - 14), min(W, xs.max() + 15)
                m_ = r_[y0:y1, x0:x1]
                ring = morphology.binary_dilation(m_, morphology.disk(12)) & ~morphology.binary_dilation(m_, morphology.disk(4))
                if bright[y0:y1, x0:x1][ring].mean() > 0.65:
                    continue                      # shade of a crease inside a white sheet: paper
                ground |= r_
    lab_g = measure.label(ground)
    keep = set(np.unique(np.concatenate([lab_g[0], lab_g[-1], lab_g[:, 0], lab_g[:, -1]]))) - {0}
    sz = np.bincount(lab_g.ravel()); sz[0] = 0
    ground = np.isin(lab_g, list(keep)) if on_table else (np.isin(lab_g, list(keep)) | (al < 0.5))
    if base in OPAQUE_PAGE:
        ground = lab_g > 0                       # white page shows through closed arrow loops too
    erased_ng = np.zeros_like(ground)
    erased = np.zeros_like(ground)               # faded marks dropped on purpose: no faint-text pass brings them back
    if base in GHOST_ERASE:                      # small islands with no paper colour and almost no solid ink
        ng = ~ground
        lab_h = measure.label(ndimage.binary_dilation(ng, iterations=4))
        for r in measure.regionprops(lab_h):
            y0, x0, y1, x1 = r.bbox
            if y1 - y0 > 0.1 * H or x1 - x0 > 0.45 * W:
                continue
            m = (lab_h[y0:y1, x0:x1] == r.label) & ng[y0:y1, x0:x1]
            if m.sum() and (sat[y0:y1, x0:x1][m] > 0.15).mean() < 0.02 and (L[y0:y1, x0:x1][m] < 0.4).mean() < 0.03:
                ground[y0:y1, x0:x1] |= m; erased[y0:y1, x0:x1] |= m
    for bx in MANUAL_ERASE.get(name, []):        # 5th item 'all': coloured bits too (a faded stub)
        x0, y0, x1, y1 = bx[:4]
        m = np.ones_like(sat[y0:y1, x0:x1], bool) if bx[4:] == ['all'] else sat[y0:y1, x0:x1] < 0.15
        ground[y0:y1, x0:x1] |= m; erased[y0:y1, x0:x1] |= m
        if bx[4:] != ['keepghost']:               # 'keepghost': white outline icons there stay as light lines
            erased_ng[y0:y1, x0:x1] |= m
    tags = _find_tags(L, al, sat) if (base in TAGS or name in TAGS) and name not in NO_AUTO_TAGS else []
    tags += [list(t) for t in MANUAL_TAGS.get(name, [])]
    tagm = np.zeros_like(ground)
    for x0, y0, x1, y1, kd in tags:                  # a little wider on the icon side: torn icon bits go too
        e = int(0.6 * (y1 - y0))
        tagm[max(0, y0 - 3):y1 + 3, max(0, x0 - (e if kd == 'before' else 3)):x1 + (e if kd == 'after' else 3)] = True
    ground |= tagm
    obj = ~ground
    if OBJ_CLOSE.get(name, OBJ_CLOSE.get(base)):    # each big sheet on its own: nothing gets bridged to its neighbours
        rc = OBJ_CLOSE.get(name, OBJ_CLOSE.get(base))
        lab_c = measure.label(obj & ~tagm)
        szc = np.bincount(lab_c.ravel()); szc[0] = 0
        big = szc[lab_c] > 0.01 * H * W
        add = morphology.binary_closing(big, morphology.disk(rc)) & ~obj & ~tagm & ((L > 0.7) | (name in CLOSE_ANY))   # bright slits only, not the table (CLOSE_ANY: shaded slits too)
        add &= ~ndimage.binary_dilation(obj & ~big, iterations=8)     # no bridge to tags, numbers, small parts
        obj |= add
        ground &= ~obj
    hull_add = np.zeros_like(obj)
    if name in HULL_SHEETS:
        lab_c = measure.label(obj & ~tagm)
        for r in measure.regionprops(lab_c):
            if r.area > 0.03 * H * W and r.solidity > 0.9:
                y0, x0, y1, x1 = r.bbox
                hull_add[y0:y1, x0:x1] |= r.convex_image & ~obj[y0:y1, x0:x1] & ~tagm[y0:y1, x0:x1]
        obj |= hull_add; ground &= ~obj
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
        ghost &= ~erased_ng & ~tagm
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
    if base in NEUTRAL_INK:
        ink &= sat < 0.12
    lab_i = measure.label(ink)
    szi = np.bincount(lab_i.ravel()); szi[0] = 0
    if base in NEUTRAL_INK:
        ink &= szi[lab_i] >= 15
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
    text &= ~erased
    obj |= text; ground &= ~text
    red = obj & (rgb[..., 0] - np.maximum(rgb[..., 1], rgb[..., 2]) > 0.22) & (rgb[..., 0] > 0.5) & (rgb[..., 1] < 0.45) & \
        (ndimage.uniform_filter((rgb[..., 0] - np.maximum(rgb[..., 1], rgb[..., 2]) > 0.22).astype(float), 9) < 0.5)
    if base in THIN_RED:
        red |= obj & (rgb[..., 0] - np.maximum(rgb[..., 1], rgb[..., 2]) > 0.1) & (rgb[..., 0] > 0.42)
        red = ndimage.binary_closing(red, iterations=1) & obj
    mx = rgb.max(2); hue = color.rgb2hsv(rgb)[..., 0] * 360
    thin_red = obj & ((hue > 335) | (hue < 12)) & ((mx - rgb.min(2)) / np.maximum(mx, 1e-3) > 0.25) & (rgb[..., 0] > 0.5)
    if base not in SKIN and base not in NO_THIN_RED and name not in NO_THIN_RED:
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
    lab = color.rgb2lab(filters.gaussian(rgb, 0.9 if EX else 2.8 if SM else 1.6 if SL else 3.2 if S else 2.2 if base in PHOTO_SMOOTH else 1.2, channel_axis=-1))   # smooth paper grain before clustering
    X = lab[fill]
    k = K_COL.get(name) or K_COL.get(base, 8 if SM else 14 if SL else 8 if S else 22 if EX else 16)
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
    lbl[hull_add & fill] = 255                     # filled-in edge: colour of the sheet next to it
    if base in PHOTO_SMOOTH:                       # the cut-out edge is blended with white: take colours from inside
        lbl[fill & (ndimage.distance_transform_edt(obj) <= 7)] = 255
    idx = ndimage.distance_transform_edt(lbl == 255, return_distances=False, return_indices=True)
    full = lbl[idx[0], idx[1]]
    full = filters.rank.modal(full, morphology.disk(5 if SM else 3 if SL else 6 if S else 4 if base in PHOTO_SMOOTH else 2))
    full[ground] = 255
    papers = []
    for j in range(len(C)):
        m = full == j
        if m.sum() < 30:
            continue
        r_ = color.lab2rgb(C[j][None, None, :])[0, 0]
        papers.append(dict(rgb=[float(v) for v in r_], area=int(m.sum()),
                           polys=_trace(m, 1.4, 1.3, 22, s) if SM else _trace(m, 0.9, 0.8, 14, s) if SL else _trace(m, 1.3, 1.3, 24, s) if S else _trace(m, 0.8, 0.7, 12, s)))
    papers.sort(key=lambda p: -p['area'])
    # dots of dotted lines are tiny: grow them so the smoothed trace keeps them
    lab_i = measure.label(ink)
    szi = np.bincount(lab_i.ravel()); szi[0] = 0
    small = (szi[lab_i] > 0) & (szi[lab_i] < 40)
    ink_g = ink | morphology.binary_dilation(small, morphology.disk(1))
    soft = np.zeros_like(obj)
    if name in MANUAL_LINES:                       # fold edges read off the source photo: straight, continuous
        from skimage.draw import line as _line
        segs = np.zeros_like(obj)
        for x0_, y0_, x1_, y1_ in MANUAL_LINES[name]:
            rr, cc = _line(int(round(y0_)), int(round(x0_)), int(round(y1_)), int(round(x1_)))
            ok = (rr >= 0) & (rr < H) & (cc >= 0) & (cc < W)
            segs[rr[ok], cc[ok]] = True
        soft = morphology.binary_dilation(segs, morphology.disk(LINE_W.get(name, 2)))   # not clipped: flap tips may stick out
    elif name in EDGE_LINES:                       # faint flap edges as continuous straight lines
        from skimage.draw import line as _line
        dark_ = L < 0.35
        avoid = ndimage.binary_dilation(ink | red | text | dark_, iterations=5)
        paper_ = ndimage.binary_fill_holes(obj & ~tagm & ~ndimage.binary_dilation(dark_, iterations=2))
        paper_ &= ~ndimage.binary_dilation(ink | red, iterations=1)    # folds end at the centre line / ink, they do not cross it
        segs = np.zeros_like(obj)
        for a_, b_ in _fold_lines(L, paper_, avoid, EDGE_LINES[name][0], EDGE_LINES[name][1], H, W):
            rr, cc = _line(int(round(a_[1])), int(round(a_[0])), int(round(b_[1])), int(round(b_[0])))
            ok = (rr >= 0) & (rr < H) & (cc >= 0) & (cc < W)
            segs[rr[ok], cc[ok]] = True
        soft = morphology.binary_dilation(segs, morphology.disk(2)) & ndimage.binary_erosion(obj, iterations=2)
    d = dict(faces=[dict(pts=[(x_ / s, y_ / s) for x_, y_ in f_[0]], tone=f_[1]) for f_ in MANUAL_FACES.get(name, [])],
             soft=_trace(soft, 0.6, 0.5, 4, s), size=[W0, H0], papers=papers, tags=[[x0 / s, y0 / s, x1 / s, y1 / s, k] for x0, y0, x1, y1, k in tags],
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


def _tags_svg(tags, ox, oy, s):
    """clean vector Before / After tags: pill, round icon with a down arrow, real text"""
    out = []
    for x0, y0, x1, y1, k in tags:
        X0, Y0, X1, Y1 = ox + x0 * s, oy + y0 * s, ox + x1 * s, oy + y1 * s
        h = Y1 - Y0; r = h / 2; cy = (Y0 + Y1) / 2; ir = h * 0.36; fs = h * 0.56
        dark = k in ('before', 'then')
        bg, fg = (INK, '#FFFFFF') if dark else ('#FFFFFF', INK)
        icx = X0 + r if dark else X1 - r
        tx = (X0 + 2 * r + X1) / 2 if dark else (X0 + X1 - 2 * r) / 2
        a = ir * 0.55
        arrow = (f'<path d="M{icx:.1f},{cy - a:.1f} L{icx:.1f},{cy + a:.1f} M{icx - a * 0.6:.1f},{cy + a * 0.35:.1f} '
                 f'L{icx:.1f},{cy + a:.1f} L{icx + a * 0.6:.1f},{cy + a * 0.35:.1f}" fill="none" stroke="{bg}" '
                 f'stroke-width="{max(1.2, h * 0.08):.1f}" stroke-linecap="round" stroke-linejoin="round"/>')
        out.append(f'<rect x="{X0:.1f}" y="{Y0:.1f}" width="{X1 - X0:.1f}" height="{h:.1f}" rx="{r:.1f}" fill="{bg}" '
                   f'stroke="{INK}" stroke-width="{max(0.8, h * 0.04):.1f}"/>'
                   f'<circle cx="{icx:.1f}" cy="{cy:.1f}" r="{ir:.1f}" fill="{fg}"/>{arrow}'
                   f'<text x="{tx:.1f}" y="{cy + fs * 0.36:.1f}" text-anchor="middle" font-family="Helvetica, Arial, sans-serif" '
                   f'font-weight="600" font-size="{fs:.1f}" fill="{fg}">{ {"before": "Before", "then": "Then"}.get(k, "After") }</text>')
    return ''.join(out)


def body(name, box=(24, 24, 776, 776)):
    d = analyze(name)
    bse = name.rsplit('_', 1)[0]
    sty = bse in STYLIZE and int(name.rsplit('_', 1)[1]) not in STYLE_EXCLUDE.get(bse, ())
    if sty:
        box = (48, 48, 752, 752) if name.rsplit('_', 1)[0] in STYLE_LIGHT else (70, 70, 730, 730)   # own framing
    ex = int(name.rsplit('_', 1)[1]) in STYLE_EXCLUDE.get(bse, ())
    tones = [p['rgb'] for p in d['papers']] if ex else _tone(d['papers'], bse, bse in STYLE_LIGHT)   # close-to-source: true tones
    W0, H0 = d['size']
    bx0, by0, bx1, by1 = 0, 0, W0, H0
    mid = sty and bse in STYLE_MID
    if mid:                                      # own framing: the drawing fills the frame, centred
        box = (60, 60, 740, 740)
        pts = [pt for p in d['papers'] for poly in p['polys'] for pt in poly] + \
              [pt for key in ('ink', 'red', 'text', 'silhouette') for poly in d.get(key, []) for pt in poly] + \
              [(t[0], t[1]) for t in d.get('tags', [])] + [(t[2], t[3]) for t in d.get('tags', [])]
        if pts:
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            bx0, by0, bx1, by1 = min(xs), min(ys), max(xs), max(ys)
    s = min((box[2] - box[0]) / max(1, bx1 - bx0), (box[3] - box[1]) / max(1, by1 - by0))
    ox = (box[0] + box[2] - (bx1 - bx0) * s) / 2 - bx0 * s
    oy = (box[1] + box[3] - (by1 - by0) * s) / 2 - by0 * s

    def dd(polys):
        return ' '.join('M' + ' L'.join('%.1f,%.1f' % (ox + x * s, oy + y * s) for x, y in p) + ' Z' for p in polys)
    def dk(t):                                   # facet edge: the fill a shade darker (vector illustration look)
        return _hex([max(0.0, c * 0.8) for c in t]) if mid else _hex(t)
    fills = ''.join(f'<path d="{dd(p["polys"])}" fill="{_hex(t)}" stroke="{dk(t)}" stroke-width="{1.3 if mid else 1.6}" '
                    f'stroke-linejoin="round" fill-rule="evenodd"/>' for p, t in zip(d['papers'], tones) if p['polys'])
    tg = _tags_svg(d.get('tags', []), ox, oy, s)
    if sty:
        lw = 2.3 if mid else 1.5 if name.rsplit('_', 1)[0] in STYLE_LIGHT else 2.4
        edge = f'<path d="{dd(d["silhouette"])}" fill="none" stroke="{INK}" stroke-opacity="0.85" stroke-width="{lw}" stroke-linejoin="round"/>'
        band = ''
        if mid:                                  # soft light from the top left, a little shade bottom right
            gid = 'hl_' + name
            allp = ' '.join(dd(p['polys']) for p, t in zip(d['papers'], tones) if p['polys'] and sum(t) / 3 > 0.33)   # not label pills / deep shade
            band = (f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="1">'
                    f'<stop offset="0" stop-color="#FFFFFF" stop-opacity="0.26"/><stop offset="0.5" stop-color="#FFFFFF" stop-opacity="0"/>'
                    f'<stop offset="1" stop-color="#000000" stop-opacity="0.10"/></linearGradient></defs>'
                    f'<path d="{allp}" fill="url(#{gid})" fill-rule="nonzero"/>')
        return (f'<g filter="url(#sh)"><g filter="url(#tex)">{fills}</g></g>{band}{edge}'
                f'<path d="{dd(d["red"])}" fill="#D9342B" fill-rule="evenodd"/><path d="{dd(d["ink"])}" fill="{INK}" fill-rule="evenodd"/>'
                + (f'<path d="{dd(d.get("text", []))}" fill="{INK}" fill-rule="evenodd"/>' if d.get('text') else '')
                + (f'<path d="{dd(d.get("ghost", []))}" fill="#A9A6A0" fill-rule="evenodd"/>' if d.get('ghost') else '') + tg)
    edge = '' if name.rsplit('_', 1)[0] in PHOTO_SMOOTH else \
        f'<path d="{dd(d["silhouette"])}" fill="none" stroke="#000000" stroke-opacity="0.35" stroke-width="1.1"/>'
    ink = f'<path d="{dd(d["ink"])}" fill="{INK}" fill-rule="evenodd"/>'
    red = f'<path d="{dd(d["red"])}" fill="#D9342B" fill-rule="evenodd"/>'
    text = f'<path d="{dd(d.get("text", []))}" fill="{INK}" fill-opacity="0.85" fill-rule="evenodd"/>' if d.get('text') else ''
    ghost = f'<path d="{dd(d.get("ghost", []))}" fill="#A9A6A0" fill-rule="evenodd"/>' if d.get('ghost') else ''
    soft = f'<path d="{dd(d.get("soft", []))}" fill="{INK}" fill-opacity="0.9" fill-rule="evenodd"/>' if d.get('soft') else ''
    faces = ''
    for f_ in d.get('faces', []):                 # flap layers: paper colour (recoloured), then a light / dark veil
        pd = dd([f_['pts']])
        faces += (f'<path d="{pd}" fill="{FACE_PAPER}"/>' +
                  (f'<path d="{pd}" fill="#FFFFFF" fill-opacity="0.38"/>' if f_['tone'] == 'lt' else f'<path d="{pd}" fill="#000000" fill-opacity="0.12"/>'))
    return f'<g filter="url(#tex)">{fills}{faces}</g>{soft}{ghost}{edge}{text}{red}{ink}{tg}'
