"""Self-check: draw traced geometry over the original image.  python3 check.py model [steps]"""
import os, subprocess, sys, tempfile
import models
from diagram import overlay_svg
SP = sys.argv[3] if len(sys.argv) > 3 else '/tmp'
name = sys.argv[1]
figs = models.MODELS[name]['figs']()
steps = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 and sys.argv[2] else range(1, len(figs) + 1)
out = []
for n in steps:
    if not hasattr(figs[n - 1], 'ops'):
        continue
    png = os.path.join(SP, 'orig', f'{name}_{n}.png')
    buf = open(png, 'rb').read()
    w, h = int.from_bytes(buf[16:20], 'big'), int.from_bytes(buf[20:24], 'big')
    fn = os.path.join(SP, 'ov', f'{name}_{n}.svg')
    os.makedirs(os.path.dirname(fn), exist_ok=True)
    open(fn, 'w').write(overlay_svg(figs[n - 1], png, w, h))
    out.append(fn)
subprocess.run(['node', os.path.join(os.path.dirname(__file__), 'render.js'), os.path.join(SP, 'ov'), '700', *out], check=True)
