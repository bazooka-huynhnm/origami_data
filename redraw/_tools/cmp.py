"""python3 cmp.py model step x y w h out.png  -> original crop | redraw crop (same source region)"""
import sys, os, subprocess, json
import models
SP = os.environ['SP']
m, n, x, y, w, h, out = sys.argv[1], int(sys.argv[2]), *map(float, sys.argv[3:7]), sys.argv[7]
fig = models.MODELS[m]['figs']()[n - 1]
s, tx, ty = fig.fit()
k = 2  # webp is 1600 for 800 canvas
nx, ny, nw, nh = (s * x + tx) * k, (s * y + ty) * k, s * w * k, s * h * k
new = f'/Users/huynhminh/origami_data/redraw/{m}/{m}_step_{n:02d}.webp'
subprocess.run(['dwebp', '-quiet', new, '-o', f'{SP}/_n.png'], check=True)
r = f'{SP}/render'
subprocess.run(['node', f'{r}/crop.js', f'{SP}/orig/{m}_{n}.png', f'{SP}/_a.png', str(x), str(y), str(w), str(h), '640'], check=True)
subprocess.run(['node', f'{r}/crop.js', f'{SP}/_n.png', f'{SP}/_b.png', str(nx), str(ny), str(nw), str(nh), '640'], check=True)
subprocess.run(['node', f'{r}/sheet.js', out, '2', '640', f'{SP}/_a.png', f'{SP}/_b.png'], check=True)
