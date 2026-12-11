"""Christmas models: flat line diagrams redrawn in the house style.

Each source diagram is split into
  * ink      - black lines, dashes, dash-dots, arrows, rotation / turn-over symbols, text (45°, x5 ...)
  * creases  - thin grey lines (folded and unfolded)
  * marks    - small coloured reference circles / dots
  * paper    - flat colour regions (front colour, white back, extra colours)
and redrawn: paper as matte textured paper in the house palette, lit from the left (regions left of the
model's axis 7% lighter, right ones 8% darker), soft drop shadow; ink re-traced in the house ink colour
with a slightly heavier weight; creases as thin dark lines; marks in teal.  Every step gets its own
composition (tilt 4-7 degrees alternating, size and position in the frame).  Symbols and text keep the
exact shape of the original so the fold reads the same.
Cached in data/xmas_<name>.json.  Needs numpy / scikit-image / pillow / scipy.
"""
import colorsys, json, math, os
from core import shade, ground, INK, IVORY
from diagram import MARK

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'images', 'christmas')
DATA = os.path.join(HERE, 'data')


def _grow_dots(ink, lw):
    """dots / short dashes of dotted lines are 1-3 px: the smoothed contour trace drops them. Grow them a little."""
    import numpy as np
    from skimage import measure, morphology
    lab = measure.label(ink)
    sz = np.bincount(lab.ravel()); sz[0] = 0
    small = (sz[lab] > 0) & (sz[lab] < 40 * lw * lw)
    return ink | morphology.binary_dilation(small, morphology.disk(lw))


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


SRC_OF = {}
SRC_NAME = {}                               # model key -> file prefix (when names clash)                                 # model -> image folder (default: christmas)
SYMBOL_RED = {}
GRAINY = {'darts'}                            # textured paper scans: short grain dashes are not creases
FLAP_MIN = {'karambit': 0.93}                 # darker flap tone limit (amber must not turn brown)
NO_WHITE = {'kusudama_chrysanthemum'}
CLEAN = {'axe', 'elephant', 'karambit', 'modular_shuriken', 'jet', 'sunflower', 'tank', 'darts', 'lamp', 'medal'}
CLEAN |= {'pumkin', 'radish', 'rocket', 'strawberry', 'tie', 'tomato', 'mouse', 'mushroom', 'santa_claus', 'sword'}
CLEAN |= {'warplane', 'fog', 'hatchet', 'sea_lion', 'flying_shuriken', 'brontosaurus', 'hidden_blade', 't_rex',
          'toy_double_barrel_gun', 'ninja_star'}
CLEAN |= {'kunai', 'ninja_men', 'cute_cat', 'dinosaur', 'dragon', 'puppet_lips', 'camel', 'finger_trap', 'heavy_tank',
          'fighter_jet'}
GREY_GROUND = {'kunai'}
WHITE_SHEET = {'finger_trap'}                 # opaque photos of white paper on a white page                       # photos on a mid-grey table: the grey is ground, not paper
# CLEAN: ink = lines darker than the paper around them (dark paper is not ink, faint dotted lines are),
# red arrows grown into their anti-aliased edge, creases cleaned to thin even lines, light creases kept light
GRAINY.update({'heavy_tank', 'fighter_jet', 'axe', 'jet', 'tank', 'sword', 'warplane', 'hatchet', 'brontosaurus', 't_rex', 'hidden_blade',
               'toy_double_barrel_gun'})
INK_DARK = {'modular_shuriken': 0.27, 'pumkin': 0.2}       # pumkin: brown stem is paper, not ink
INK_COLOURED = {'mouse', 'mushroom'}
NO_RED = {'fog'}
PALE_OUTLINE = {'t_rex', 'dinosaur', 'dragon'}                       # sheet outlines drawn almost white
INK_ANY_SAT = {'ninja_star'}                    # cut-out photos: fold lines are dark shadows of the coloured paper
RED_ON_PINK = {'toy_double_barrel_gun'}        # red arrows on pink paper: only clearly red pixels are arrows
THIN_RED = {'brontosaurus', 't_rex', 'warplane', 'hatchet', 'dinosaur', 'dragon', 'heavy_tank', 'fighter_jet', 'camel'}   # white / green / grey paper, hairline red arrows
LIGHT_DASH = {'fog'}                           # white dashed creases on colour: draw them clearly white                               # red paper, black symbols: red pixels are paper           # line work printed in blue violet, not black
CLEAN |= {'torosaurus'}
GRAINY.add('torosaurus')
NO_SPECKS = {'modular_shuriken'}                # no dotted lines here: small loose ink bits are noise            # dark-skinned hands: brown shading is not ink
# steps with printed labels: white counters of letters / gaps between them are ground, not paper
TEXT_GAP = {'tank_1', 'toy_double_barrel_gun_1', 'toy_double_barrel_gun_2', 'toy_double_barrel_gun_7',
            'ninja_men_4', 'ninja_men_5', 'ninja_men_6', 'ninja_men_8', 'ninja_men_15', 'ninja_men_16',
            'fighter_jet_1', 'ak_rifle_1', 'ak_rifle_2', 'ak_rifle_25', 'ak_rifle_30',
            'shotgun_1', 'shotgun_2', 'shotgun_10', 'shotgun_22', 'shotgun_27', 'shotgun_36', 'shotgun_39',
            'handgun_1', 'handgun_2', 'handgun_6', 'handgun_11', 'handgun_27', 'handgun_35'}
PAPER_SPECKS = {'toy_double_barrel_gun_1'}
NO_SIDE_SHADE = {'pencil'}                      # symmetric flaps (both sides of the hair) keep one tone
DEBUG = None                                  # dict: analyze() stores its masks here (no cache read/write)    # both sides coloured: any white is the ground


def analyze(name, size=1000):
    base = name.rsplit('_', 1)[0]
    CL = base in CLEAN or name in CLEAN       # CLEAN holds model keys or single steps ('van_1')
    src = SRC_OF.get(base, SRC)
    fn = os.path.join(DATA, f'xmas_{"p_" if src != SRC else ""}{name}.json')
    if os.path.exists(fn) and DEBUG is None:
        return json.load(open(fn))
    import numpy as np
    from PIL import Image
    from scipy import ndimage
    from skimage import measure, morphology, color
    fname = SRC_NAME.get(name.rsplit('_', 1)[0], name.rsplit('_', 1)[0]) + '_' + name.rsplit('_', 1)[1]
    im0 = Image.open(os.path.join(src, fname + '.webp')).convert('RGBA')
    W0, H0 = im0.size
    s = size / max(W0, H0)
    im = im0.resize((round(W0 * s), round(H0 * s)), Image.LANCZOS)
    arr = np.asarray(im).astype(float) / 255
    A = arr[..., 3] > 0.5
    rgb = arr[..., :3] * arr[..., 3:4] + (1 - arr[..., 3:4])
    H, W = A.shape
    L = rgb.mean(2); sat = rgb.max(2) - rgb.min(2)
    lw = max(1, round(size / 500))
    cutout = A.mean() <= 0.99                  # diagram already cut out: pale paper is paper, not ground
    if A.mean() > 0.99:                        # opaque page: the light ground (and page rules) become transparent
        light = (rgb.min(2) > 0.8) & (sat < 0.08)
        if base in WHITE_SHEET:                # white paper on a white page: only the brightest white is the page
            light = (rgb.min(2) > 0.985) & (sat < 0.03)
        if base in GREY_GROUND:                # white paper on a grey table: grey = ground, white = paper
            table = ndimage.median_filter((sat < 0.12) & (L > 0.12) & (L < 0.72), size=9)
            lab_t = measure.label(table)
            sz_t = np.bincount(lab_t.ravel()); sz_t[0] = 0
            table = sz_t[lab_t] > 0.01 * H * W          # big grey areas only (small shadows on the paper stay)
            gutter = light & ~ndimage.binary_opening(light, iterations=4)   # thin white panel separators
            light = table | gutter
        darkish = ~light
        lab_d = measure.label(darkish)
        for r in measure.regionprops(lab_d):   # long thin page rules / separators
            if r.minor_axis_length < 8 and (r.bbox[2] - r.bbox[0] > 0.45 * H or r.bbox[3] - r.bbox[1] > 0.45 * W):
                light[lab_d == r.label] = True
        band = np.zeros((H, W), bool)          # bits of page rules along the page edges
        b_ = max(3, int(0.035 * min(H, W)))
        band[:b_] = band[-b_:] = True; band[:, :b_] = band[:, -b_:] = True
        for r in measure.regionprops(lab_d):
            m_ = lab_d == r.label
            if (m_ & ~band).sum() == 0:
                light[m_] = True
        seal = np.zeros_like(light)
        if CL:                      # small gaps in a sheet's outline must not let the ground flood the sheet
            seal = morphology.binary_dilation(~light & (L < 0.75), morphology.disk(2 * lw))
        lab_l = measure.label(light & ~seal)
        bl = set(np.unique(np.concatenate([lab_l[0], lab_l[-1], lab_l[:, 0], lab_l[:, -1]]))) - {0}
        bgm = np.isin(lab_l, list(bl))
        if CL:                      # give the sealed rim back to the ground it touches
            bgm = morphology.binary_dilation(bgm, morphology.disk(2 * lw + 1)) & light
        A = A & ~bgm
    text_m = np.zeros((H, W), bool)
    if name in TEXT_GAP:
        lt = A & (rgb.min(2) > 0.78) & (sat < 0.1)
        colp = A & ~lt & (L > 0.45) & (sat > 0.12)          # coloured paper
        lab_g = measure.label(lt)
        pad = 2 * lw + 2
        for r in measure.regionprops(lab_g):
            if r.area > 0.003 * H * W:
                continue                       # a white sheet, not a letter gap
            y0, x0, y1, x1 = r.bbox
            y0, x0, y1, x1 = max(0, y0 - pad), max(0, x0 - pad), min(H, y1 + pad), min(W, x1 + pad)
            m_ = lab_g[y0:y1, x0:x1] == r.label
            ring = morphology.binary_dilation(m_, morphology.disk(2 * lw + 1)) & ~m_
            if (ring & colp[y0:y1, x0:x1]).sum() < 0.08 * max(1, ring.sum()):   # only ink / ground around it
                A[y0:y1, x0:x1] &= ~m_
        lab_g = measure.label(A & (L < 0.55) & (sat < 0.25))     # the letters: no paper under them
        for r in measure.regionprops(lab_g):
            if r.area > 0.003 * H * W or r.bbox[2] - r.bbox[0] > 0.08 * H:
                continue
            y0, x0, y1, x1 = r.bbox
            y0, x0, y1, x1 = max(0, y0 - pad), max(0, x0 - pad), min(H, y1 + pad), min(W, x1 + pad)
            m_ = lab_g[y0:y1, x0:x1] == r.label
            ring = morphology.binary_dilation(m_, morphology.disk(2 * lw + 1)) & ~m_
            if (ring & colp[y0:y1, x0:x1]).sum() < 0.08 * max(1, ring.sum()):
                text_m[y0:y1, x0:x1] |= morphology.binary_dilation(m_, morphology.disk(lw))
        rgb[bgm] = 1.0
    ink = A & (L < 0.45) & (sat < 0.3)
    Lm = None
    if CL:
        Lm = ndimage.median_filter(L, size=6 * lw + 9)        # the paper around each pixel
        ink = A & (((L < INK_DARK.get(base, 0.3)) & (sat < 0.5)) | ((sat < 0.3) & (L < 0.55) & (L < Lm - 0.08)))
        # grey lines / dots on coloured paper: anti-aliasing mixes in the paper colour, but they stay
        # darker AND less saturated than the paper around them (paper shading keeps its saturation)
        Sm = ndimage.median_filter(sat, size=6 * lw + 9)
        ink |= A & (L < 0.62) & (L < Lm - 0.12) & (sat < Sm - 0.08)
        # pale grey outlines of a white sheet on the white page (the sheet would merge with the ground)
        pale_ = (L < 0.88) & (L < Lm - 0.1) if base in PALE_OUTLINE else (L < 0.82) & (L < Lm - 0.15)
        ink |= A & (sat < 0.12) & (Lm > 0.93) & pale_
        if base in INK_COLOURED:
            # thick lines (~14 px here): the local median is the line itself, so judge by absolute tone
            ink |= A & (L < 0.56) & (sat < 0.5)
            ink |= A & (L < 0.64) & (sat < 0.55) & (L < Lm - 0.15)
        ink = morphology.remove_small_holes(ink, area_threshold=6 * lw * lw)
        if base in NO_SPECKS:
            ink = morphology.remove_small_objects(ink, max_size=16 * lw * lw)
    if SYMBOL_RED.get(base, False):
        # dark paper (navy, purple...) is not ink: blobs much thicker than a line are paper
        dti = ndimage.distance_transform_edt(ink)
        lab_i = measure.label(ink)
        for r in measure.regionprops(lab_i):
            m_ = lab_i == r.label
            if dti[m_].max() > 6 * lw and r.area > 0.01 * H * W and base not in INK_COLOURED:   # INK_COLOURED: thick line network, not paper
                core = m_ & (ndimage.distance_transform_edt(m_) > 2 * lw)
                ink &= ~morphology.binary_dilation(core, morphology.disk(2 * lw - 1))
        tinted = ink & (sat > 0.12)
        lab_t = measure.label(tinted)
        sz = np.bincount(lab_t.ravel()); sz[0] = 0
        if not CL:                              # CLEAN: faint specks are already out; small dots are dotted lines
            ink &= ~(tinted & (sz[lab_t] < 40))            # speckle of a textured coloured paper
    # coloured arrows, push triangles, scissors (red in these diagrams) are symbols: draw them in ink
    red = A & (rgb[..., 0] - np.maximum(rgb[..., 1], rgb[..., 2]) > 0.25) & (rgb[..., 0] > 0.55) & \
        (rgb[..., 1] < 0.4) & (rgb[..., 2] < 0.45)                    # pure red only, not salmon / pink paper
    if base in NO_RED:                         # coral / red paper with black arrows: no red symbols at all
        red = np.zeros_like(A)
    if base in RED_ON_PINK:
        rp_ = rgb[..., 0] - np.maximum(rgb[..., 1], rgb[..., 2])
        red = morphology.binary_dilation(A & (rp_ > 0.45) & (rgb[..., 0] > 0.6), morphology.disk(lw)) & A & (rp_ > 0.4)
    if CL and base not in RED_ON_PINK:  # anti-aliased edge of thin red arrows / circles
        weak = A & (rgb[..., 0] - np.maximum(rgb[..., 1], rgb[..., 2]) > 0.18) & (rgb[..., 0] > 0.5)
        if base in THIN_RED:                   # hairline red arrows: the pure-red core is broken, seed from paler red too
            red |= A & (rgb[..., 0] - np.maximum(rgb[..., 1], rgb[..., 2]) > 0.25) & (rgb[..., 0] > 0.6) & (rgb[..., 1] < 0.6)
        red = weak & morphology.binary_dilation(red, morphology.disk((4 if base in THIN_RED else 2) * lw))
        red = morphology.remove_small_holes(red, area_threshold=6 * lw * lw)
    lab_r = measure.label(red)
    if SYMBOL_RED.get(base, False):
        dtr = ndimage.distance_transform_edt(red)
        for r in measure.regionprops(lab_r):
            m_ = lab_r == r.label
            if r.area < 0.003 * H * W or dtr[m_].max() <= 4 * lw or (dtr[m_] > 2.5 * lw).mean() < 0.06:   # small, or a thin stroke (arrows, even with a bold head)
                ink[m_] = True
    # saturated small blobs = reference marks (blue circles, coloured dots)
    col = A & (sat > 0.3) & ~ink
    marks = np.zeros_like(A)
    lab_c = measure.label(col)
    labA = color.rgb2lab(rgb)
    big = [r for r in measure.regionprops(lab_c) if r.area >= 0.0012 * H * W]
    big_cols = [labA[lab_c == r.label].mean(0) for r in big]
    for r in measure.regionprops(lab_c):
        if r.area < 0.0012 * H * W and (r.major_axis_length < 0.07 * max(H, W)) and not SYMBOL_RED.get(base, False):
            c = labA[lab_c == r.label].mean(0)
            if all(np.linalg.norm(c - b) > 30 for b in big_cols):     # not a bit of the paper colour
                marks[lab_c == r.label] = True
    soft_crease = np.zeros_like(A)
    if SYMBOL_RED.get(base, False):
        from skimage import filters as _f
        Lm = ndimage.median_filter(L, size=4 * lw + 7)
        diff = L - Lm
        cand_c = A & ~ink & ~marks & (np.abs(diff) > 0.035) & (L < 0.985)
        cand_c &= ndimage.binary_erosion(A, iterations=3 * lw)      # not the outer edge of the paper
        lab_c2 = measure.label(cand_c)
        for r in measure.regionprops(lab_c2):
            if r.area < 6 * lw * lw:
                continue
            m_ = lab_c2 == r.label
            width = 2 * ndimage.distance_transform_edt(m_).max()
            if width <= 3 * lw + 2 and r.major_axis_length > (20 if base in GRAINY else 12) * lw:   # long and thin: a crease line
                soft_crease |= m_
    if CL:
        # pale grey creases on a white sheet (L 0.6-0.93): too faint for the cluster step, they merge into the white
        Lw = ndimage.median_filter(L, size=6 * lw + 9)
        soft_crease |= A & ~ink & (sat < 0.1) & (L > 0.6) & (L < 0.965) & (Lw > 0.975) & (L < Lw - 0.025)
    if base in INK_ANY_SAT:
        # photo diagrams: fold lines are thin dark shadows in the paper colour itself
        Lw = ndimage.median_filter(L, size=6 * lw + 9)
        thin_dark = A & (L < Lw - 0.055) & (L < 0.62)
        thin_dark &= ~ndimage.binary_opening(thin_dark, iterations=2 * lw)          # lines only, not dark areas
        lab_td = measure.label(thin_dark)
        for r in measure.regionprops(lab_td):  # keep long, straight shadow lines only (no paper mottling)
            if r.major_axis_length >= 12 * lw and r.minor_axis_length < 0.25 * r.major_axis_length:
                ink |= lab_td == r.label
    # paper colours
    fill = A & ~ink & ~marks
    lab = color.rgb2lab(rgb)
    X = lab[fill]
    rng = np.random.default_rng(3)
    smp = X[rng.choice(len(X), min(30000, len(X)), replace=False)]
    k = 13 if SYMBOL_RED.get(base, False) else 9
    C = [smp[0]]                               # farthest-point init: small, very different colours get a centre
    if SYMBOL_RED.get(base, False):            # plus every flat colour that covers a real area (modes)
        q = np.round(smp / 3).astype(int)
        uq, cnt = np.unique(q, axis=0, return_counts=True)
        for i_ in np.argsort(-cnt):
            if cnt[i_] < 0.004 * len(smp):
                break
            cand_ = uq[i_] * 3.0
            if all(np.linalg.norm(cand_ - c) > 5 for c in C):
                C.append(cand_)
    for _ in range(max(0, k - len(C))):
        dmin = np.min([((smp - c) ** 2).sum(1) for c in C], axis=0)
        C.append(smp[dmin.argmax()])
    C = np.array(C)
    for _ in range(25):
        lb = ((smp[:, None] - C[None]) ** 2).sum(2).argmin(1)
        C = np.array([smp[lb == j].mean(0) if (lb == j).any() else C[j] for j in range(k)])
    # merge near-identical clusters
    keep = []
    for j in range(k):
        if not any(np.linalg.norm(C[j] - C[q]) < (4 if SYMBOL_RED.get(base, False) else 9) for q in keep):
            keep.append(j)
    C = C[keep]
    lbl = np.full((H, W), -1)
    lbl[fill] = ((X[:, None] - C[None]) ** 2).sum(2).argmin(1)
    # thin grey clusters are crease lines
    crease = np.zeros_like(A)
    paper_ids = []
    for j in range(len(C)):
        m = lbl == j
        if m.sum() == 0:
            continue
        cl = C[j]
        chroma = math.hypot(cl[1], cl[2])
        thin = morphology.binary_erosion(m, morphology.disk(lw + 1)).sum() < 0.25 * m.sum()
        if thin and (chroma < 8 and 30 < cl[0] < 88 or m.sum() < 0.08 * H * W):
            crease |= m                        # thin lines: grey creases, or creases blurred into the paper colour
        elif m.sum() > 0.0005 * H * W:
            paper_ids.append(j)
        else:
            crease |= m if chroma < 8 else False
    if SYMBOL_RED.get(base, False):            # grain of a textured paper: specks and dashes, not crease lines
        lab_k = measure.label(crease)
        for r in measure.regionprops(lab_k):
            if r.major_axis_length < 18 * lw:
                crease[lab_k == r.label] = False
    # paper regions: give line pixels the label of the nearest paper pixel so fills meet under the ink
    pm = np.isin(lbl, paper_ids)
    idx = ndimage.distance_transform_edt(~pm, return_distances=False, return_indices=True)
    full = lbl[idx[0], idx[1]]
    inside = ndimage.binary_fill_holes(A) & A & ~text_m
    # paper edges are the heavy lines; thin ink lines are creases and must not split a flat sheet
    thick = ndimage.distance_transform_edt(ink) >= max(1.6, 1.25 * lw)
    edges = morphology.binary_dilation(thick, morphology.disk(max(1, lw))) & ink
    edges = morphology.remove_small_objects(edges, max_size=int(40 * lw))
    crease_like = ink & ~edges
    # white ground (also inside zoom circles / frames): reachable from the border without crossing
    # a heavy paper outline or a coloured sheet; thin lines (creases, arrows, frames) do not stop it
    whitepix = A & (rgb.min(2) > 0.9)
    sheets = morphology.binary_opening(A & ~whitepix & ~ink, morphology.disk(lw + 2))
    lab_s = measure.label(sheets)
    for r in measure.regionprops(lab_s):       # zoom frames are rings, not sheets: they do not block
        if r.filled_area > 3 * r.area or r.area < 4.5 * r.perimeter:   # rings / thin frame lines
            sheets[lab_s == r.label] = False
    block = edges | sheets
    open_ = ~block
    lab_o = measure.label(open_)
    bl = set(np.unique(np.concatenate([lab_o[0], lab_o[-1], lab_o[:, 0], lab_o[:, -1]]))) - {0}
    ground_ = np.isin(lab_o, list(bl))
    papers = []
    sym = []
    cx_all = np.nonzero(A)[1].mean()
    for j in paper_ids:
        m = (full == j) & inside
        m = morphology.binary_opening(m, morphology.disk(1))
        rgbc = color.lab2rgb(C[j][None, None, :])[0, 0]
        # regions are split by the ink lines: shade each one by its side of the model
        regions = measure.label(((lbl == j) | ((crease_like | crease) & (full == j))) & ~morphology.binary_dilation(edges, morphology.disk(1)))
        white = rgbc.min() > 0.75 and rgbc.max() - rgbc.min() < 0.08
        for r in measure.regionprops(regions):
            if r.area < 0.0004 * H * W:
                continue
            if white and not (SYMBOL_RED.get(base, False) and cutout and rgbc.min() < 0.95) and (ground_[regions == r.label].mean() > 0.6 or name.rsplit('_', 1)[0] in NO_WHITE):
                continue                       # background, not paper
            core_ = (regions == r.label) & (lbl == j)                  # without the thin ink merged in
            cp = max(measure.regionprops(measure.label(core_)), key=lambda q: q.area, default=None)
            roundish = cp is not None and cp.area < 0.04 * H * W and cp.eccentricity < 0.6 and cp.solidity > 0.9
            if white and (r.area < 0.004 * H * W or roundish):
                ring = morphology.binary_dilation(regions == r.label, morphology.disk(lw + 3)) & ~(regions == r.label)
                other = (full != j) & np.isin(full, paper_ids) & ~ink & A   # transparent ground does not count
                if (ring & other).sum() < 0.05 * ring.sum():          # only ink around it: inside of a symbol
                    sym.append(_trace(morphology.binary_dilation(core_, morphology.disk(lw)), 0.7, 0.6, 3, s))
                    continue
            rm = (regions == r.label)
            rm = morphology.binary_dilation(rm, morphology.disk(lw + 2)) & m
            side = (r.centroid[1] - cx_all) / W
            papers.append(dict(rgb=[float(v) for v in rgbc], side=float(side), area=int(r.area),
                               small=bool(r.area < 0.004 * H * W),
                               polys=_trace(rm, 0.9, 0.7, 6, s)))
        # anything of this colour not in a big region (slivers) at neutral shade
        rest = m & ~morphology.binary_dilation(np.isin(regions, [r.label for r in measure.regionprops(regions)
                                                                   if r.area >= 0.0004 * H * W]), morphology.disk(lw + 2))
        if rest.sum() > 20:
            papers.append(dict(rgb=[float(v) for v in rgbc], side=0.0, area=int(rest.sum()), small=True,
                               polys=_trace(rest, 0.7, 0.7, 400 if CL else 4, s)))   # CLEAN: no shadow blotches
    crease_lt = np.zeros_like(A)
    if CL:
        # creases: not the halo of an ink line, not paper grain; redrawn as thin even lines
        cr = (crease | soft_crease) & ~morphology.binary_dilation(ink, morphology.disk(lw + 2))
        cr &= ndimage.binary_erosion(A, iterations=2 * lw)        # not the outer edge of the paper
        dt_ = ndimage.distance_transform_edt(cr)
        lab_k = measure.label(cr)
        keep_ = np.zeros_like(A)
        lt_ = np.zeros_like(A)
        near_ink = morphology.binary_dilation(ink, morphology.disk(4 * lw))
        for r in measure.regionprops(lab_k):
            m_ = lab_k == r.label
            if (m_ & near_ink).sum() > 0.3 * r.area:       # leftovers between the dots of a dotted line
                continue
            skl = morphology.skeletonize(r.image).sum()            # length of the line (crossing creases: all arms)
            long_ = skl >= (25 if base in GRAINY else 9) * lw
            loops = r.euler_number < 1 and skl < 60 * lw and base not in LIGHT_DASH   # dashes drawn as hollow outlines                           # rings / squiggles: leftovers, not a fold
            if long_ and not loops and r.area <= skl * 5 * lw and 2 * dt_[m_].max() <= 10 * lw + 2:
                keep_ |= m_
                if (L[m_] > Lm[m_] + 0.015).mean() > 0.5:   # the whole line is lighter than its paper
                    lt_ |= m_
        sk = morphology.skeletonize(ndimage.binary_closing(morphology.remove_small_holes(keep_, area_threshold=40 * lw * lw), iterations=lw) & ~morphology.binary_dilation(ink, morphology.disk(lw + 2)) | keep_)
        for _ in range(lw if base in LIGHT_DASH else 3 * lw):   # prune short spurs left by a ragged band (dashes: barely)
            nb = ndimage.convolve(sk.astype(int), np.ones((3, 3), int), mode='constant') - sk
            sk &= ~(nb <= 1)
        line_ = morphology.binary_dilation(sk, morphology.disk(lw if base in LIGHT_DASH else max(1, lw // 2)))
        lab_s = measure.label(sk, connectivity=2)
        for r in measure.regionprops(lab_s):    # wide creases (bold white / coloured lines) keep their width
            rad = int(round(np.median(dt_[lab_s == r.label]))) - 1
            if rad > max(1, lw // 2):
                line_ |= morphology.binary_dilation(lab_s == r.label, morphology.disk(min(rad, 2 * lw)))
        # tiny ink bits sitting on a crease line are part of the crease
        lab_i = measure.label(ink)
        near_c = morphology.binary_dilation(keep_, morphology.disk(lw))
        for r in measure.regionprops(lab_i):
            if r.area < 30 * lw * lw:
                m_ = lab_i == r.label
                if (m_ & near_c).sum() > 0.6 * r.area:
                    ink &= ~m_
        light_ = ndimage.binary_dilation(lt_, iterations=lw) & line_
        crease, soft_crease, crease_lt = line_ & ~light_, np.zeros_like(A), light_
    if name in PAPER_SPECKS:                   # printed texture of the sheet read as ink dots: drop them
        sheet_ = inside & ~ink
        lab_i = measure.label(ink)
        for r in measure.regionprops(lab_i):
            if r.area > 40 * lw * lw:
                continue
            y0, x0, y1, x1 = r.bbox
            y0, x0, y1, x1 = max(0, y0 - 4), max(0, x0 - 4), min(H, y1 + 4), min(W, x1 + 4)
            m_ = lab_i[y0:y1, x0:x1] == r.label
            ring = morphology.binary_dilation(m_, morphology.disk(2)) & ~m_
            if (ring & sheet_[y0:y1, x0:x1]).sum() > 0.9 * ring.sum():
                ink[y0:y1, x0:x1] &= ~m_
    d = dict(size=[W0, H0],
             crease_lt=_trace(crease_lt, 0.5, 0.5, 2, s),
             papers=papers,
             ink=_trace(_grow_dots(ink, lw) if CL else ink, 0.55, 0.45, 2, s),
             crease=_trace(crease | soft_crease, 0.5, 0.5, 2, s),
             marks=_trace(marks, 0.6, 0.5, 2, s),
             sym=[p for q in sym for p in q],
             silhouette=_trace(inside, 1.0, 0.8, 50, s))
    if DEBUG is not None:
        DEBUG.update(lt=crease_lt, ink=ink, crease=crease, soft=soft_crease, rgb=rgb, marks=marks, d=d)
        return d
    json.dump(d, open(fn, 'w'))
    return d


def house(rgb, paper=None, paper_l=0.955):
    """house palette: whites -> ivory, neutral greys -> the model's paper colour, colours matte"""
    r, g, b = rgb
    h, l, sa = colorsys.rgb_to_hls(r, g, b)
    if (sa < 0.12 or max(rgb) - min(rgb) < 0.06) and not (l < 0.45 and max(rgb) - min(rgb) > 0.035):
        if paper and l < paper_l:
            return paper
        if l > 0.8:
            return IVORY
        return '#%02X%02X%02X' % tuple(int(v * 255) for v in colorsys.hls_to_rgb(h, l * 0.97, sa))
    l2 = min(0.86, max(0.3, l * 0.97))
    s2 = min(1.0, sa * 0.9)
    return '#%02X%02X%02X' % tuple(int(round(v * 255)) for v in colorsys.hls_to_rgb(h, l2, s2))


def _lab(rgb):
    import numpy as np
    from skimage import color
    return color.rgb2lab(np.array([[rgb]], float))[0, 0]


def canon(key, n):
    """one palette per model: the dominant paper colours over all its steps"""
    import numpy as np
    cols = []
    for i in range(1, n + 1):
        for p in analyze(f'{key}_{i}')['papers']:
            cols.append((p['area'] / max(analyze(f'{key}_{i}')['size']) ** 2, p['rgb']))
    out = []
    for a, rgb in sorted(cols, key=lambda c: -c[0]):
        lab = _lab(rgb)
        if not any(np.linalg.norm(lab - _lab(o)) < 14 for o in out):
            out.append(rgb)
    return out


def layout(step):
    rot = 0                                    # upright, as the user asked
    scale = 0.86 + 0.03 * (step % 3)
    dx = (-18, 14, 22, -10)[step % 4]
    dy = (10, -6, 4, -10)[step % 3]
    return rot, scale, dx, dy


def body(name, paper=None, final=False, box=(56, 116, 744, 764), palette=()):
    d = analyze(name)
    step = int(name.rsplit('_', 1)[1])
    rot, scale, dx, dy = layout(step)
    pts = [q for p in d['silhouette'] + d['ink'] for q in p]
    xs = [x for x, y in pts]; ys = [y for x, y in pts]
    mx, my = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    R = [((x - mx) * ca - (y - my) * sa, (x - mx) * sa + (y - my) * ca) for x, y in pts]
    rx0, rx1 = min(x for x, y in R), max(x for x, y in R)
    ry0, ry1 = min(y for x, y in R), max(y for x, y in R)
    s = min((box[2] - box[0]) / (rx1 - rx0), (box[3] - box[1]) / (ry1 - ry0)) * scale
    cx = (box[0] + box[2]) / 2 + dx - s * (rx0 + rx1) / 2
    cy = (box[1] + box[3]) / 2 + dy - s * (ry0 + ry1) / 2

    def P(x, y):
        X, Y = x - mx, y - my
        return cx + s * (X * ca - Y * sa), cy + s * (X * sa + Y * ca)

    def dd(polys):
        return ' '.join('M' + ' L'.join('%.1f,%.1f' % P(x, y) for x, y in p) + ' Z' for p in polys)
    fills = ''
    import numpy as np
    from collections import Counter
    nbig = Counter(tuple(round(v, 2) for v in p['rgb']) for p in d['papers'] if not p['small'])
    dom_paper = max(d['papers'], key=lambda q: q['area']) if d['papers'] else None
    biggest = {}
    for p in d['papers']:
        k_ = tuple(round(v, 2) for v in p['rgb'])
        if k_ not in biggest or p['area'] > biggest[k_]['area']:
            biggest[k_] = p
    under = ''
    clip_id = f'cl{abs(hash(name)) % 100000}'
    for p in sorted(d['papers'], key=lambda p: -p['area']):
        rgb = p['rgb']
        if palette:                            # snap to the model's palette so every step has the same papers
            lab = _lab(rgb)
            best = min(palette, key=lambda q: np.linalg.norm(lab - _lab(q)))
            if np.linalg.norm(lab - _lab(best)) < (3 if SYMBOL_RED.get(name.rsplit('_', 1)[0], False) else 20):
                rgb = best
        base = house(rgb, paper)
        if base == IVORY and name.rsplit('_', 1)[0] in INK_COLOURED:
            base = '#FFFFFF'                   # white sheet outlined in colour: keep it bright white, not ivory grey
        if SYMBOL_RED.get(name.rsplit('_', 1)[0], False) and p is not dom_paper:
            # flaps of the same paper in a lighter / darker tone: make the step between tones clearer
            la, ld = _lab(p['rgb']), _lab(dom_paper['rgb'])     # true tones, before any palette snap
            dh_ = abs(math.degrees(math.atan2(la[2], la[1]) - math.atan2(ld[2], ld[1]))) % 360
            same_paper = abs(math.hypot(la[1], la[2]) - math.hypot(ld[1], ld[2])) < 22   # cream vs amber: two papers
            if same_paper and min(dh_, 360 - dh_) < 25 and math.hypot(la[1], la[2]) > 10 and 3 < abs(la[0] - ld[0]) < 30:
                base = shade(base, max(FLAP_MIN.get(name.rsplit('_', 1)[0], 0.78), min(1.18, 1 + 0.024 * (la[0] - ld[0]))))
        key_ = tuple(round(v, 2) for v in p['rgb'])
        ref = biggest[key_]                    # the largest sheet of this paper keeps its true colour
        if p['small'] or nbig[key_] < 2 or p is ref or p['area'] < 0.25 * ref['area'] or name.rsplit('_', 1)[0] in NO_SIDE_SHADE:
            f = 1.0                            # one flat sheet: no fold, no shading
        else:                                  # across a fold: the left face is lit, the right one in shade
            f = 1.09 if p['side'] < ref['side'] - 0.04 else 0.89 if p['side'] > ref['side'] + 0.04 else 1.0
        if name.rsplit('_', 1)[0] in INK_ANY_SAT and p['area'] > 20000:   # flap edges: tones that recolour to one colour
            fills += (f'<path d="{dd(p["polys"])}" fill="{shade(base, f)}" fill-rule="evenodd" '
                      f'stroke="{shade(base, 0.55)}" stroke-width="1.6" stroke-linejoin="round"/>')
        else:
            fills += f'<path d="{dd(p["polys"])}" fill="{shade(base, f)}" fill-rule="evenodd"/>'
        if (name.rsplit('_', 1)[0] in CLEAN or name in CLEAN) and not p['small']:    # under-layer: small dropped slivers show paper, not ground
            under += f'<path d="{dd(p["polys"])}" fill="none" stroke="{shade(base, f)}" stroke-width="9" stroke-linejoin="round"/>'
    if under:                                  # keep the under-layer inside the model's outline
        fills = (f'<clipPath id="{clip_id}"><path d="{dd(d["silhouette"])}"/></clipPath>'
                 f'<g clip-path="url(#{clip_id})">{under}</g>' + fills)
    w_ink = max(0.5, 0.0016 * s * max(d['size']))       # thicken the traced ink a little
    ink = (f'<path d="{dd(d["ink"])}" fill="{INK}" stroke="{INK}" stroke-width="{w_ink:.2f}" '
           f'stroke-linejoin="round" fill-rule="evenodd"/>')
    clean = (name.rsplit('_', 1)[0] in CLEAN or name in CLEAN)
    crease = f'<path d="{dd(d["crease"])}" fill="#000000" fill-opacity="{0.42 if clean else 0.3}" fill-rule="evenodd"/>'
    if d.get('crease_lt'):                     # creases lighter than the paper stay light
        crease += f'<path d="{dd(d["crease_lt"])}" fill="#FFFFFF" fill-opacity="{0.92 if name.rsplit('_', 1)[0] in LIGHT_DASH else 0.6}" fill-rule="evenodd"/>'
    marks = f'<path d="{dd(d["marks"])}" fill="{MARK}" fill-rule="evenodd"/>'
    gr = ''
    if final:
        gr = ground(cx + s * (rx0 + rx1) / 2, min(cy + s * ry1 + 8, 772), s * (rx1 - rx0) * 0.36, 16, 0.16)
    from core import BG
    sym = f'<path d="{dd(d.get("sym", []))}" fill="{BG}" fill-rule="evenodd"/>'
    return (gr + f'<g filter="url(#sh)"><g filter="url(#tex)">{fills}{crease}</g></g>' + sym + ink + marks)


MODELS = {
    # key: (accent, colour for neutral grey paper)
    'christmas_tree': ('#7FA454', None),
    'heart_with_wings': ('#E0505F', None),
    'santa': ('#D8343B', None),
    'four_pointed_star': ('#E9B124', None),
    'five_pointed_star': ('#6CB6E3', None),
    'lucky_star': ('#E7B84A', '#EBC35C'),
    'snowflake': ('#8CCBEA', None),
    'kusudama_sonobe_star': ('#7DBA6A', None),
    'christmas_stocking': ('#2E9B67', None),
    'paper_envelope': ('#EDAF78', None),
    'santa_hat': ('#D8343B', None),
    'star_box': ('#9AA0AE', '#C9CDD6'),
    'crystal_ornament': ('#E9C64B', None),
    'box': ('#C68BE0', None),
    'envelope': ('#A9A3E3', None),
    'box_shallow_lid': ('#93AEE6', None),
    'six_pointed_star': ('#E8931B', None),
    'candy_box': ('#F2A9BC', None),
    'angel': ('#EAA6E8', None),
    'candle': ('#E8413F', '#F5F1E8'),        # white candle: shaded greys stay white paper
    'dove': ('#EBCF9B', None),
    'kusudama_chrysanthemum': ('#DB7DB8', None),
}


def register(models):
    from xmas_desc import DESC
    import kirigami as K
    for key, (accent, paper) in MODELS.items():
        n = len(DESC[key])
        models[key] = dict(figs=(lambda key=key, n=n, paper=paper:
                                 [K.Raw(body(f'{key}_{i}', paper, final=(i == n), palette=canon(key, n)))
                                  for i in range(1, n + 1)]),
                           accent=accent, desc=DESC[key])
