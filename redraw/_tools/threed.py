"""3D (golden-venture) models: steps 1-8 are the shared unit-folding diagrams (flat.unit_steps),
steps 9+ are flat multi-colour redraws of the photos.

Each photo is split into colour clusters (k-means in Lab); every cluster becomes one flat vector
layer in its own measured colour (lightly lifted in saturation), stacked dark -> light over the
silhouette so the gaps between pieces read as crease lines.  Step numbers printed in the photos
(red digits at the left) and frame rules are left out: the step number lives in the badge.
Cached in data/<name>_mc.json.  Needs numpy / scikit-image / pillow.
"""
import colorsys, json, math, os
from core import shade, ground

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.environ.get('ORIG_IMAGES', os.path.join(os.path.dirname(os.path.dirname(HERE)), 'images')), '3d')   # ORIG_IMAGES: untouched source images (images/ may hold redraws)
DATA = os.path.join(HERE, 'data')


def analyze(name, k=9, size=720):
    fn = os.path.join(DATA, name + '_mc.json')
    if os.path.exists(fn):
        return json.load(open(fn))
    import numpy as np
    from PIL import Image, ImageFilter
    from scipy import ndimage
    from skimage import measure, filters, morphology, color
    im0 = Image.open(os.path.join(SRC, name + '.webp')).convert('RGBA')
    W0, H0 = im0.size
    s = size / max(W0, H0)
    im = im0.resize((round(W0 * s), round(H0 * s)), Image.LANCZOS)
    A = np.asarray(im)[..., 3] > 128
    rgb8 = np.asarray(Image.alpha_composite(Image.new('RGBA', im.size, (255, 255, 255, 255)), im).convert('RGB')
                      .filter(ImageFilter.MedianFilter(3)))
    rgb = rgb8.astype(float) / 255
    H, W = A.shape
    L = rgb.mean(2); sat = rgb.max(2) - rgb.min(2)
    # background: near-white connected to the border
    nw = ((L > 0.93) & (sat < 0.06)) | ((L > 0.72) & (sat < 0.035))      # white ground and its soft shadows
    lab_bg = measure.label(nw | ~A)
    edge_labels = set(np.unique(np.concatenate([lab_bg[0], lab_bg[-1], lab_bg[:, 0], lab_bg[:, -1]]))) - {0}
    bg = np.isin(lab_bg, list(edge_labels)) | ~A
    if name.startswith('goose'):               # warm grey ground shadows in these photos
        step = int(name.rsplit('_', 1)[1])
        sh = (L > 0.55) & (sat < 0.09)
        if 13 <= step <= 22 or step == 28:     # orange / yellow work: tinted shadows are still far from the paper
            sh |= (L > 0.76) & (sat < 0.16)
        lab_s = measure.label(sh | bg)
        el = set(np.unique(np.concatenate([lab_s[0], lab_s[-1], lab_s[:, 0], lab_s[:, -1]]))) - {0}
        bg |= np.isin(lab_s, list(el))
    hole = (L > 0.96) & (sat < 0.025)            # white ground seen through a ring
    for r in measure.regionprops(measure.label(hole)):
        if r.area > 0.004 * H * W:
            bg[tuple(r.coords.T)] = True
    obj = ~bg
    zone = np.zeros((H, W), bool); zone[:int(0.6 * H), :int(0.24 * W)] = True
    digits = zone & (rgb[..., 0] - np.maximum(rgb[..., 1], rgb[..., 2]) > 0.3)
    obj &= ~morphology.binary_dilation(digits, morphology.disk(3))
    # printed step number: red digits at the top left, apart from the model
    red = obj & (rgb[..., 0] - np.maximum(rgb[..., 1], rgb[..., 2]) > 0.3)
    comp = measure.label(morphology.binary_dilation(obj, morphology.disk(3)))
    for r in measure.regionprops(comp):
        y0, x0, y1, x1 = r.bbox
        if x1 < 0.32 * W and y1 < 0.6 * H and r.area < 0.03 * H * W and red[comp == r.label].mean() > 0.3:
            obj[comp == r.label] = False
    obj = morphology.binary_opening(obj, morphology.disk(2))          # thin frame rules / specks
    obj = morphology.remove_small_objects(obj, max_size=int(0.002 * H * W))
    # colour clusters
    lab = color.rgb2lab(rgb)
    X = lab[obj] * np.array([0.8, 1.6, 1.6])
    rng = np.random.default_rng(5)
    smp = X[rng.choice(len(X), min(30000, len(X)), replace=False)]
    C = smp[rng.choice(len(smp), k, replace=False)]
    for _ in range(30):
        lb = ((smp[:, None] - C[None]) ** 2).sum(2).argmin(1)
        C = np.array([smp[lb == j].mean(0) if (lb == j).any() else C[j] for j in range(k)])
    lbl = np.full((H, W), -1)
    lbl[obj] = ((X[:, None] - C[None]) ** 2).sum(2).argmin(1)
    lbl8 = np.where(obj, lbl, k).astype(np.uint8)
    lbl8 = filters.rank.modal(lbl8, morphology.disk(2))
    lbl8[~obj] = k

    def trace(m, sig=1.1, tol=0.8, amin=12):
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
    layers = []
    for j in range(k):
        m = lbl8 == j
        if m.sum() < 30:
            continue
        col = np.median(rgb8[m], 0)
        layers.append(dict(rgb=[float(v) for v in col], L=float(lab[m][:, 0].mean()), area=int(m.sum()),
                           polys=trace(morphology.binary_dilation(m, morphology.disk(1)))))
    d = dict(size=[W0, H0], silhouette=trace(obj, 1.3, 1.0, 40), layers=layers)
    json.dump(d, open(fn, 'w'))
    return d


def _house(rgb, sat_boost=1.08):
    r, g, b = [v / 255 for v in rgb]
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    s = min(1.0, s * sat_boost) if s > 0.12 else s
    return '#%02X%02X%02X' % tuple(int(round(v * 255)) for v in colorsys.hls_to_rgb(h, l, s))


def body(name, k=9, rot=0.0, box=(60, 110, 740, 760)):
    d = analyze(name, k)
    xs = [x for p in d['silhouette'] for x, y in p]; ys = [y for p in d['silhouette'] for x, y in p]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    s = min((box[2] - box[0]) / (x1 - x0), (box[3] - box[1]) / (y1 - y0))
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))

    def P(x, y):
        X, Y = (x - (x0 + x1) / 2) * s, (y - (y0 + y1) / 2) * s
        return cx + X * ca - Y * sa, cy + X * sa + Y * ca

    def dd(polys):
        return ' '.join('M' + ' L'.join('%.1f,%.1f' % P(x, y) for x, y in p) + ' Z' for p in polys)
    lay = sorted(d['layers'], key=lambda l: l['L'])
    darkest = shade(_house(lay[0]['rgb']), 0.8)
    out = f'<path d="{dd(d["silhouette"])}" fill="{darkest}" fill-rule="evenodd"/>'
    for l in lay:
        out += f'<path d="{dd(l["polys"])}" fill="{_house(l["rgb"])}" fill-rule="evenodd"/>'
    out += f'<path d="{dd(d["silhouette"])}" fill="none" stroke="{darkest}" stroke-width="1.4" stroke-linejoin="round"/>'
    return (ground(cx, cy + (y1 - y0) * s / 2 + 4, (x1 - x0) * s * 0.38, 16, 0.16) +
            f'<g filter="url(#sh)"><g filter="url(#tex)">{out}</g></g>')


MODELS = {
    # key: (unit colour for steps 1-8, number of steps, clusters)
    'dragon_3d': ('#3A3F4D', 22, 7),
    'goose_3d': ('#EE8A4E', 30, 10),
    'kimono_3d': ('#6B52C8', 23, 9),
    'naruto_3d': ('#EE7A2E', 20, 10),
    'peacock_3d': ('#1E8C74', 29, 7),
}

DESC = {
    'dragon_3d': {
        9: "Lồng các mảnh ghép đen vào nhau thành chuỗi.", 10: "Ghép tiếp thành khối nhiều hàng.",
        11: "Làm phần đầu rồng, thêm mảnh vàng làm sừng và mắt.", 12: "Nối dài thân rồng có gai.",
        13: "Làm đuôi rồng, đầu đuôi gắn mảnh vàng.", 14: "Làm chùm vàng cho chóp đuôi.",
        15: "Đuôi rồng hoàn chỉnh.", 16: "Ghép cánh: hàng mảnh đen xếp chéo.", 17: "Mở rộng cánh.",
        18: "Viền cánh bằng hàng mảnh vàng.", 19: "Làm đôi cánh đối xứng, viền vàng.",
        20: "Gắn cánh vào thân.", 21: "Gắn đuôi, chỉnh dáng bay.", 22: "Hoàn thành con rồng."},
    'goose_3d': {
        9: "Lồng hai mũi của một mảnh vào túi của hai mảnh khác.", 10: "Chuẩn bị các mảnh cam.",
        11: "Ghép 3 mảnh thành một cụm.", 12: "Nối tiếp thành vòng.", 13: "Hàng thứ nhất và thứ hai thành vòng tròn.",
        14: "Thêm hàng thứ ba.", 15: "Thêm các hàng tiếp theo.", 16: "Ấn vòng lật lên thành hình bát.",
        17: "Thêm hàng cam bên ngoài.", 18: "Thêm các hàng vàng.", 19: "Tiếp tục với hàng vàng.",
        20: "Chia thành hai cánh, thêm hàng xanh lá.", 21: "Thêm hàng xanh dương.", 22: "Cánh nhỏ dần lên trên.",
        23: "Thêm hàng hồng tím cho đỉnh cánh.", 24: "Hai cánh hoàn chỉnh.", 25: "Làm mỏ: mảnh đỏ lồng vào mảnh hồng.",
        26: "Nối các mảnh thành cổ.", 27: "Cổ thiên nga uốn cong, đổi màu theo cánh.", 28: "Làm đế tròn bằng mảnh cam.",
        29: "Gắn cổ, đế và nơ.", 30: "Hoàn thành thiên nga cầu vồng."},
    'kimono_3d': {
        9: "Lồng các mảnh trắng vào nhau.", 10: "Ghép thành hàng.", 11: "Thêm hàng vàng.",
        12: "Hoàn thành cổ áo vàng – trắng.", 13: "Làm dải tím uốn vòng.", 14: "Ghép dải tím quanh cổ áo.",
        15: "Thân áo tím xòe tròn.", 16: "Dựng thân áo thành hình trứng, có đường viền vàng.",
        17: "Làm khuôn mặt bằng mảnh trắng.", 18: "Làm tóc bằng mảnh đen.", 19: "Gắn mặt vào tóc.",
        20: "Làm tay áo tím viền vàng.", 21: "Ghép tay áo vào thân.", 22: "Gắn đầu lên thân.",
        23: "Hoàn thành búp bê kimono."},
    'naruto_3d': {
        9: "Lồng mảnh xanh và mảnh cam.", 10: "Ghép thành hàng xanh – cam.", 11: "Uốn hàng thành vòng cung.",
        12: "Khép thành vòng tròn.", 13: "Thêm hàng màu da và cam.", 14: "Thêm các hàng tiếp theo.",
        15: "Làm chân: mảnh cam nối mảnh xanh.", 16: "Làm tay: mảnh cam nối mảnh màu da.",
        17: "Gắn tay chân, thêm tóc vàng.", 18: "Làm các mảnh tóc vàng.", 19: "Gắn băng trán, vẽ mắt.",
        20: "Hoàn thành Naruto."},
    'peacock_3d': {
        9: "Lồng hai mảnh xanh vào nhau.", 10: "Xếp chồng các mảnh xanh – trắng.", 11: "Ghép thành vòng tròn xen màu.",
        12: "Khép vòng hai hàng.", 13: "Thêm các hàng tiếp theo.", 14: "Lật lên thành thân hình bát.",
        15: "Bắt đầu hoa văn trắng ở mặt trước.", 16: "Tiếp tục hoa văn.", 17: "Hoa văn hình thoi.",
        18: "Hoàn thiện mặt sau.", 19: "Thêm gai trắng hai bên.", 20: "Mặt trước hoàn chỉnh.",
        21: "Ngực công với hoa văn xanh – trắng.", 22: "Làm đuôi xòe hai bên.", 23: "Làm cổ bằng mảnh xanh.",
        24: "Nối dài cổ.", 25: "Làm cổ trắng có đầu xanh.", 26: "Làm đầu công.", 27: "Ghép lông đuôi dài.",
        28: "Gắn đuôi vào thân.", 29: "Hoàn thành con công."},
}


def register(models, flat_desc):
    for key, (unit, n, k) in MODELS.items():
        desc = dict(flat_desc); desc.update(DESC[key])
        models[key] = dict(unit_color=unit, accent=unit, unit_lite=1.10,   # lit side 10% lighter
                           assembly=(lambda key=key, n=n, k=k: {i: body3(f'{key}_{i}', 22 if key == 'goose_3d' else 16)
                                                                for i in range(9, n + 1)}),
                           desc=DESC[key])


# ---------------------------------------------------------------------------- v2: edge-bounded background, tones, crease lines
_DBG = {}


def _drop_shadows(obj, bg, rgb, L, sat, Ls, H, W, debug=None):
    """ground shadows left on the object: smooth, low-saturation patches that meet the background
    with a soft edge (paper meets the background with a crisp edge)"""
    import numpy as np
    from scipy import ndimage
    from skimage import measure, morphology, filters
    mean = ndimage.uniform_filter(Ls, 7); sq = ndimage.uniform_filter(Ls * Ls, 7)
    std = np.sqrt(np.maximum(sq - mean * mean, 0))
    grad = filters.sobel(Ls)
    cand = obj & (sat < 0.2) & (L > 0.45) & (std < 0.04)
    cand = morphology.binary_opening(cand, morphology.disk(2))
    bgn = morphology.binary_dilation(bg, morphology.disk(2))
    ys, xs = np.nonzero(obj)
    cy = ys.mean() if len(ys) else H / 2
    out = obj.copy()
    for r in measure.regionprops(measure.label(cand)):
        if r.area < 0.0015 * H * W:
            continue
        m = np.zeros((H, W), bool); m[tuple(r.coords.T)] = True
        edge = morphology.binary_dilation(m, morphology.disk(2)) & bgn & ~m
        if edge.sum() < 15:
            continue
        soft = grad[edge].mean()
        if debug is not None:
            debug.append((int(r.area), round(float(soft), 4), round(float(sat[m].mean()), 3), round(float(L[m].mean()), 2)))
        if soft < 0.0155:                      # paper edges measured 0.0176+, shadows 0.006-0.013
            out &= ~morphology.binary_dilation(m, morphology.disk(1))
    return morphology.binary_opening(out, morphology.disk(1))


MAIN_BASE = set()
SOFT_LINES = set()                         # textured-paper photos: edge lines stay faint (paper grain is not a fold)                          # under-layer in the main paper colour, not the darkest (no black gaps)
SRC_OF = {}
SRC_NAME = {}                               # model key -> file prefix (when names clash)


def analyze2(name, k=16, size=760):
    src = SRC_OF.get(name.rsplit('_', 1)[0], SRC)
    fn = os.path.join(DATA, name + f'_mc2k{k}.json')
    if os.path.exists(fn):
        return json.load(open(fn))
    import numpy as np
    from PIL import Image, ImageFilter
    from scipy import ndimage
    from skimage import measure, filters, morphology, color, feature
    fname = SRC_NAME.get(name.rsplit('_', 1)[0], name.rsplit('_', 1)[0]) + '_' + name.rsplit('_', 1)[1]
    im0 = Image.open(os.path.join(src, fname + '.webp')).convert('RGBA')
    W0, H0 = im0.size
    s = size / max(W0, H0)
    im = im0.resize((round(W0 * s), round(H0 * s)), Image.LANCZOS)
    A = np.asarray(im)[..., 3] > 128
    rgb8 = np.asarray(Image.alpha_composite(Image.new('RGBA', im.size, (255, 255, 255, 255)), im).convert('RGB'))
    rgb = rgb8.astype(float) / 255
    H, W = A.shape
    L = rgb.mean(2); sat = rgb.max(2) - rgb.min(2)
    Ls = filters.gaussian(L, 1.0)
    # 1) background: flood from the border through near-white / soft neutral shadow, stopped by drawn edges
    edges = feature.canny(Ls, sigma=1.2, low_threshold=0.015, high_threshold=0.04)
    wall = morphology.binary_dilation(edges, morphology.disk(1))
    pure = rgb.min(2) > 0.975                  # the cut-out ground is pure white
    soft = np.zeros_like(pure)
    if name.startswith('goose'):               # only these photos keep their ground shadow (tinted by the paper)
        step = int(name.rsplit('_', 1)[1])
        if step in (10, 11, 12):               # orange units: anything clearly less saturated is shadow
            soft = (L > 0.62) & (sat < 0.28)
        elif 13 <= step <= 22 or step == 28:   # orange / yellow rings: grey or pale-warm shadow, smooth
            soft = ((L > 0.55) & (sat < 0.08)) | ((L > 0.8) & (sat < 0.13) & (filters.sobel(Ls) < 0.015))
        elif step in (29, 30):                 # pale lilac head / white neck: only true grey is shadow,
            yy = np.arange(H)[:, None] * np.ones((1, W))   # plus the pale shadow beside the stand
            soft = ((L > 0.5) & (L < 0.93) & (sat < 0.05)) | ((L > 0.78) & (sat < 0.16) & (yy > 0.78 * H))
        else:                                  # pastel pink / blue pieces: only neutral grey is shadow
            soft = (L > 0.55) & (sat < 0.09)
        if not A.all():                        # cut-out photo: no ground shadow at all
            soft[:] = False
    cand = pure | soft | ~A
    lab_c = measure.label(cand)
    border = set(np.unique(np.concatenate([lab_c[0], lab_c[-1], lab_c[:, 0], lab_c[:, -1]]))) - {0}
    bg = np.isin(lab_c, list(border)) | ~A
    for r in measure.regionprops(measure.label(pure & ~bg)):   # white ground seen through rings
        if r.area > 0.004 * H * W:
            bg[tuple(r.coords.T)] = True
    obj = ~bg
    if name.startswith('goose'):               # only these photos have a printed red step number
        reddish = rgb[..., 0] - np.maximum(rgb[..., 1], rgb[..., 2]) > 0.25
        comp = measure.label(morphology.binary_dilation(obj, morphology.disk(2)))
        sz = np.bincount(comp.ravel()); sz[0] = 0
        main = sz.argmax()
        for r in measure.regionprops(comp):    # printed step number = separate red pieces at the left
            if r.label == main or r.bbox[3] > 0.3 * W:
                continue
            m_ = comp == r.label
            if reddish[m_ & obj].mean() > 0.35:
                obj &= ~m_
    obj = morphology.binary_opening(obj, morphology.disk(2))
    if A.all() and name.startswith('goose'):   # only the swan photos keep a ground shadow; white is paper elsewhere
        obj = _drop_shadows(obj, bg, rgb, L, sat, Ls, H, W, _DBG.setdefault(name, []))
        step = int(name.rsplit('_', 1)[1])
        if 13 <= step <= 22 or step == 28:     # thin pale shadow strips along the base: grow the ground into them
            warm = (rgb[..., 0] >= rgb[..., 1] - 0.01) & (rgb[..., 0] >= rgb[..., 2])   # shadows are warm grey, not green/blue paper
            pale = obj & (L > 0.8) & (sat < 0.22) & warm
            seed = morphology.binary_dilation(bg, morphology.disk(1))
            lab_p = measure.label(pale | seed)
            touch = np.unique(lab_p[seed]); touch = touch[touch > 0]
            strip = np.isin(lab_p, touch) & pale
            obj &= ~morphology.binary_dilation(strip, morphology.disk(1))
            obj = morphology.binary_opening(obj, morphology.disk(2))
    lab_o = measure.label(obj)
    for r in measure.regionprops(lab_o):       # frame rules: long, a few px thick
        if r.minor_axis_length < 7 and r.major_axis_length > 40:
            obj[lab_o == r.label] = False
    obj = morphology.remove_small_objects(obj, max_size=int(0.002 * H * W))
    # 2) colour + tone clusters
    lab = color.rgb2lab(filters.gaussian(rgb, 0.8, channel_axis=2))
    X = lab[obj] * np.array([1.0, 1.4, 1.4])
    rng = np.random.default_rng(5)
    smp = X[rng.choice(len(X), min(40000, len(X)), replace=False)]
    C = smp[rng.choice(len(smp), k, replace=False)]
    for _ in range(30):
        lb = ((smp[:, None] - C[None]) ** 2).sum(2).argmin(1)
        C = np.array([smp[lb == j].mean(0) if (lb == j).any() else C[j] for j in range(k)])
    lbl8 = np.full((H, W), k, np.uint8)
    lbl8[obj] = ((X[:, None] - C[None]) ** 2).sum(2).argmin(1)
    lbl8 = filters.rank.modal(lbl8, morphology.disk(1)); lbl8[~obj] = k
    # edge pixels are blended with the white ground: give them the colour of the paper just inside
    inner = ndimage.binary_erosion(obj, iterations=3)
    if inner.any():
        band = obj & ~inner
        idx = ndimage.distance_transform_edt(~inner, return_distances=False, return_indices=True)
        lbl8[band] = lbl8[idx[0], idx[1]][band]

    def trace(m, sig=0.9, tol=0.7, amin=8):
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
    layers = []
    for j in range(k):
        m = lbl8 == j
        if m.sum() < 20:
            continue
        layers.append(dict(rgb=[float(v) for v in np.median(rgb8[m], 0)], L=float(lab[m][:, 0].mean()),
                           polys=trace(morphology.binary_dilation(m, morphology.disk(1)))))
    # 3) crease lines: dark edges inside the paper
    inner = ndimage.binary_erosion(obj, iterations=3)
    cr = feature.canny(Ls, sigma=1.0, low_threshold=0.03, high_threshold=0.08) & inner
    cr = morphology.remove_small_objects(morphology.binary_dilation(cr, morphology.disk(0)), max_size=10)
    import sys
    sys.path.insert(0, HERE)
    from kirigami2 import centerlines
    lines = [[(round(x / s, 1), round(y / s, 1)) for x, y in p] for p in centerlines(cr, min_len=6, tol=0.7, smooth=1)]
    d = dict(size=[W0, H0], silhouette=trace(obj, 1.1, 0.9, 40), layers=layers, lines=lines)
    json.dump(d, open(fn, 'w'))
    return d


def _simplify(p, tol, closed=True):
    """redraw an outline in our own hand: fewer points, then rounded (Chaikin)"""
    import numpy as np
    from skimage import measure
    a = np.array(p + [p[0]] if closed else p, float)
    c = measure.approximate_polygon(a, tolerance=tol).tolist()
    if closed:
        c = c[:-1]
    if len(c) < 3:
        return [tuple(q) for q in p]
    n = len(c)
    out = []
    for i in range(n if closed else n - 1):
        q, r = c[i], c[(i + 1) % n]
        out += [(0.75 * q[0] + 0.25 * r[0], 0.75 * q[1] + 0.25 * r[1]), (0.25 * q[0] + 0.75 * r[0], 0.25 * q[1] + 0.75 * r[1])]
    return out if closed else [tuple(c[0])] + out + [tuple(c[-1])]


# own composition per step: tilt (8-12 degrees, alternating), size and place in the frame
def _layout(name):
    step = int(name.rsplit('_', 1)[1])
    rot = (8 + (step * 7) % 5) * (1 if step % 2 else -1)
    scale = 0.84 + 0.04 * (step % 3)
    dx = (-26, 18, 30, -12)[step % 4]
    dy = (14, -8, 6, -14)[step % 3]
    return rot, scale, dx, dy


def body2(name, k=16, box=(60, 110, 740, 760)):
    d = analyze2(name, k)
    rot, scale, dx, dy = _layout(name)
    W0 = max(d['size'])
    xs = [x for p in d['silhouette'] for x, y in p]; ys = [y for p in d['silhouette'] for x, y in p]
    s0 = min((box[2] - box[0]) / (max(xs) - min(xs)), (box[3] - box[1]) / (max(ys) - min(ys)))
    tol = 1.3 / s0                             # simplify ~1.3px of the 800 canvas, whatever the photo size
    sil = [_simplify(p, tol) for p in d['silhouette']]
    lays = [dict(l, polys=[_simplify(p, tol * 0.8) for p in l['polys'] if len(p) > 3]) for l in d['layers']]
    lines = [_simplify(p, tol * 0.8, closed=False) for p in d['lines'] if len(p) > 1]
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    pts = [q for p in sil for q in p]
    mx = sum(x for x, y in pts) / len(pts); my = sum(y for x, y in pts) / len(pts)
    R = [((x - mx) * ca - (y - my) * sa, (x - mx) * sa + (y - my) * ca) for x, y in pts]
    rx0, rx1 = min(x for x, y in R), max(x for x, y in R)
    ry0, ry1 = min(y for x, y in R), max(y for x, y in R)
    s = min((box[2] - box[0]) / (rx1 - rx0), (box[3] - box[1]) / (ry1 - ry0)) * scale
    cx = (box[0] + box[2]) / 2 + dx - s * (rx0 + rx1) / 2
    cy = (box[1] + box[3]) / 2 + dy - s * (ry0 + ry1) / 2

    def P(x, y):
        X, Y = x - mx, y - my
        return cx + s * (X * ca - Y * sa), cy + s * (X * sa + Y * ca)

    def dd(polys, close=True):
        return ' '.join('M' + ' L'.join('%.1f,%.1f' % P(x, y) for x, y in p) + (' Z' if close else '') for p in polys)
    lay = sorted(lays, key=lambda l: l['L'])
    darkest = shade(_house(lay[0]['rgb']), 0.85)
    out = f'<path d="{dd(sil)}" fill="{darkest}" fill-rule="evenodd"/>'
    for l in lay:
        out += f'<path d="{dd(l["polys"])}" fill="{_house(l["rgb"], 1.12)}" fill-rule="evenodd"/>'
    lw = 1.3
    out += (f'<path d="{dd(lines, False)}" fill="none" stroke="#1A1C24" stroke-opacity="0.36" '
            f'stroke-width="{lw:.2f}" stroke-linecap="round" stroke-linejoin="round"/>')
    out += f'<path d="{dd(sil)}" fill="none" stroke="{shade(darkest, 0.8)}" stroke-opacity="0.9" stroke-width="1.6" stroke-linejoin="round"/>'
    gy = cy + s * ry1 + 6
    return (ground(cx + s * (rx0 + rx1) / 2, min(gy, 770), s * (rx1 - rx0) * 0.36, 16, 0.16) +
            f'<g filter="url(#sh)"><g filter="url(#tex)">{out}</g></g>')


V2 = {
    'goose_3d': {9, 10, 11, 12},
    'kimono_3d': {9, 17, 20, 23},
    'naruto_3d': {17, 19, 20},
    'peacock_3d': {9, 10, 11, 14, 15, 16, 17, 18, 21, 25, 26, 27, 28},
}


# ---------------------------------------------------------------------------- v3: same paper as the diagrams (steps 1-8)
def _poly_area(p):
    n = len(p)
    return abs(sum(p[i][0] * p[(i + 1) % n][1] - p[(i + 1) % n][0] * p[i][1] for i in range(n))) / 2


def _families(layers):
    """group colour layers into papers. Shading keeps a paper's hue and its chroma/lightness ratio,
    so papers are told apart in (Lab hue angle, saturation) - peach skin and orange stay apart."""
    import numpy as np
    from skimage import color
    info = []
    for i, l in enumerate(layers):
        lab = color.rgb2lab(np.array([[l['rgb']]], float) / 255)[0, 0]
        C = math.hypot(lab[1], lab[2])
        info.append(dict(i=i, L=float(lab[0]), C=C, hue=math.degrees(math.atan2(lab[2], lab[1])) % 360,
                         sat=C / math.hypot(C, lab[0]) if (C or lab[0]) else 0,
                         a=sum(_poly_area(p) for p in l['polys']), rgb=l['rgb']))
    fam = {}
    for d in info:
        if d['sat'] < 0.16 or d['C'] < 9:
            fam[d['i']] = 'dark' if d['L'] < 45 else 'light'
    chroma = sorted([d for d in info if d['i'] not in fam], key=lambda d: -d['a'])
    seeds = []                                 # largest colour of each paper is its seed; no chaining

    def dist(d, e):
        dh = abs(d['hue'] - e['hue']); dh = min(dh, 360 - dh)
        return dh / 11 + abs(d['sat'] - e['sat']) / 0.12
    for d in chroma:
        best = min(seeds, key=lambda e: dist(d, e), default=None)
        if best is not None and dist(d, best) < 1:
            fam[d['i']] = f'c{best["i"]}'
        else:
            seeds.append(d); fam[d['i']] = f'c{d["i"]}'
    return info, fam


def body3(name, k=16, box=(60, 110, 740, 760), upright=False):
    d = analyze2(name, k)
    rot, scale, dx, dy = _layout(name)
    if upright:
        rot = 0
    xs = [x for p in d['silhouette'] for x, y in p]; ys = [y for p in d['silhouette'] for x, y in p]
    s0 = min((box[2] - box[0]) / (max(xs) - min(xs)), (box[3] - box[1]) / (max(ys) - min(ys)))
    tol = 1.8 / s0
    min_a = 14 / (s0 * s0)                     # drop specks smaller than ~14 px2 of the canvas
    sil = [_simplify(p, 1.3 / s0) for p in d['silhouette']]
    lays = [dict(l, polys=[q for q in (_simplify(p, tol) for p in l['polys'] if len(p) > 3) if _poly_area(q) > min_a])
            for l in d['layers']]
    lays = [l for l in lays if l['polys']]
    info, fam = _families(lays)
    # paper colour of each family = area-weighted median, saturation lifted a little (matte, not glossy)
    fam_base = {}
    for f in set(fam.values()):
        mem = sorted([x for x in info if fam[x['i']] == f], key=lambda x: x['L'])
        tot = sum(x['a'] for x in mem); acc = 0
        for x in mem:
            acc += x['a']
            if acc >= tot / 2:
                break
        fam_base[f] = (x, mem)
    colours = {}
    for x in info:
        base, mem = fam_base[fam[x['i']]]
        col = _house(base['rgb'], 1.06)        # one flat matte colour per paper
        dL = x['L'] - base['L']
        f_ = 0.70 if dL < -24 else 0.88 if dL < -8 else 1.10 if dL > 9 else 1.0     # the diagrams' tones (+ edge)
        colours[x['i']] = shade(col, f_)
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    pts = [q for p in sil for q in p]
    mx = sum(x for x, y in pts) / len(pts); my = sum(y for x, y in pts) / len(pts)
    R = [((x - mx) * ca - (y - my) * sa, (x - mx) * sa + (y - my) * ca) for x, y in pts]
    rx0, rx1 = min(x for x, y in R), max(x for x, y in R)
    ry0, ry1 = min(y for x, y in R), max(y for x, y in R)
    s = min((box[2] - box[0]) / (rx1 - rx0), (box[3] - box[1]) / (ry1 - ry0)) * scale
    cx = (box[0] + box[2]) / 2 + dx - s * (rx0 + rx1) / 2
    cy = (box[1] + box[3]) / 2 + dy - s * (ry0 + ry1) / 2

    def P(x, y):
        X, Y = x - mx, y - my
        return cx + s * (X * ca - Y * sa), cy + s * (X * sa + Y * ca)

    def dd(polys, close=True):
        return ' '.join('M' + ' L'.join('%.1f,%.1f' % P(x, y) for x, y in p) + (' Z' if close else '') for p in polys)
    order = sorted(range(len(lays)), key=lambda i: lays[i]['L'])
    big = max(info, key=lambda x: x['a'])
    edge = shade(colours[big['i']], 0.62)
    main_base = name.rsplit('_', 1)[0] in MAIN_BASE
    if main_base:
        # the silhouette also holds the photo's cast shadows: follow the paper layers instead.
        # outline ring around their union, then the main paper colour closing the small gaps between them
        allp = dd([q for l in lays for q in l['polys']])
        out = (f'<path d="{allp}" fill="none" stroke="{edge}" stroke-width="4.4" stroke-linejoin="round"/>'
               f'<path d="{allp}" fill="{colours[big["i"]]}" stroke="{colours[big["i"]]}" stroke-width="2.4" stroke-linejoin="round"/>')
    else:
        out = f'<path d="{dd(sil)}" fill="{shade(colours[order[0]], 0.9)}" fill-rule="evenodd"/>'
    for i in order:
        out += f'<path d="{dd(lays[i]["polys"])}" fill="{colours[i]}" fill-rule="evenodd"/>'
    lines = [_simplify(p, tol, closed=False) for p in d['lines'] if len(p) > 3]
    out += (f'<path d="{dd(lines, False)}" fill="none" stroke="#000000" stroke-opacity="{0.34 if main_base and name.rsplit('_', 1)[0] not in SOFT_LINES else 0.16}" '
            f'stroke-width="1.1" stroke-linecap="round" stroke-linejoin="round"/>')
    if not main_base:
        out += f'<path d="{dd(sil)}" fill="none" stroke="{edge}" stroke-width="1.6" stroke-linejoin="round"/>'
    gy = cy + s * ry1 + 6
    return (ground(cx + s * (rx0 + rx1) / 2, min(gy, 770), s * (rx1 - rx0) * 0.36, 16, 0.18) +
            f'<g filter="url(#tex)"><g filter="url(#sh)">{out}</g></g>')
