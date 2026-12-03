"""Turn a product photo into flat illustration layers (vector), to be recoloured in house style.
python posterize.py in.webp out.json [levels]   (needs pillow, numpy, scikit-image)

Layers are cumulative: family base (darkest) first, then lighter tone masks on top.
Families: 'red' (strong red hue) and 'neutral' (everything else).
"""
import json, sys
import numpy as np
from PIL import Image
from skimage import measure, filters, morphology

src, out = sys.argv[1], sys.argv[2]
K = int(sys.argv[3]) if len(sys.argv) > 3 else 5
im = Image.open(src).convert('RGBA')
A = np.asarray(im).astype(float)
R, G, B, Al = A[..., 0], A[..., 1], A[..., 2], A[..., 3]
bg = (Al < 128) | ((R > 238) & (G > 238) & (B > 238))
obj = ~bg
obj = morphology.binary_opening(obj, morphology.disk(1))
obj = morphology.remove_small_objects(obj, 400)
red = obj & ((R - np.maximum(G, B)) > 45) & (R > 90)
red = morphology.remove_small_objects(red, 60)
neu = obj & ~red
L = 0.3 * R + 0.59 * G + 0.11 * B

def trace(mask, sigma=1.1, tol=0.9, min_area=25):
    m = filters.gaussian(mask.astype(float), sigma)
    m = np.pad(m, 2)
    polys = []
    for c in measure.find_contours(m, 0.5):
        c = measure.approximate_polygon(c, tolerance=tol)
        if len(c) < 4:
            continue
        x, y = c[:, 1] - 2, c[:, 0] - 2
        area = 0.5 * abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1)))
        if area < min_area:
            continue
        polys.append([(round(float(a), 1), round(float(b), 1)) for a, b in zip(x, y)])
    return polys

layers = []
for fam, mask in (('neutral', neu), ('red', red)):
    if mask.sum() < 200:
        continue
    vals = L[mask]
    qs = np.percentile(vals, np.linspace(0, 100, K + 1)[1:-1])
    layers.append(dict(family=fam, level=0, n=K, polys=trace(mask)))
    for j, t in enumerate(qs, start=1):
        layers.append(dict(family=fam, level=j, n=K, polys=trace(mask & (L >= t))))
json.dump(dict(size=im.size, layers=layers), open(out, 'w'))
print(src, im.size, [(l['family'], l['level'], len(l['polys'])) for l in layers])
