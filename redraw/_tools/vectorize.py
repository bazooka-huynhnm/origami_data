"""Trace the outline of a cut-paper photo (transparent background) into polygons.
python vectorize.py in.webp out.json  (needs pillow, numpy, scikit-image)"""
import json, sys
import numpy as np
from PIL import Image
from skimage import measure

src, out = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGBA')
a = np.asarray(im)[:, :, 3].astype(float) / 255.0
a = np.pad(a, 2)
polys = []
for c in measure.find_contours(a, 0.5):
    c = measure.approximate_polygon(c, tolerance=1.2)
    if len(c) < 4:
        continue
    pts = [(round(float(x) - 2, 1), round(float(y) - 2, 1)) for y, x in c]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    if (max(xs) - min(xs)) * (max(ys) - min(ys)) < 150:
        continue
    polys.append(pts)
json.dump({'size': im.size, 'polys': polys}, open(out, 'w'))
print(src, im.size, len(polys), sum(len(p) for p in polys))
