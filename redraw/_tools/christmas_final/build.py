"""python build.py OUT_DIR [model ...]  -> OUT_DIR/<model>_final.webp, transparent/, svg/   (needs pillow, resvg-py)"""
import sys, os, io
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
import resvg_py, models
def one(a):
    i, out = a; f = models.ALL[i]; n = f.__name__
    for sub, scene in (('', True), ('transparent', False)):
        s = f().svg(scene, i+3)
        if scene: open(f'{out}/svg/{n}_final.svg', 'w').write(s)
        im = Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=s, width=1600, height=1600)))).convert('RGB' if scene else 'RGBA')
        im.save(f'{out}/{sub}/{n}_final.webp', quality=92, method=4)
    return n
if __name__ == '__main__':
    out = sys.argv[1]
    for d in ('svg', 'transparent'): os.makedirs(f'{out}/{d}', exist_ok=True)
    I = [i for i, f in enumerate(models.ALL) if len(sys.argv) < 3 or f.__name__ in sys.argv[2:]]
    with ProcessPoolExecutor(4) as ex: print(*ex.map(one, [(i, out) for i in I]))
