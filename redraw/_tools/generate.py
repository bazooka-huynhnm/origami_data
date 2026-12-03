"""Generate SVG for every step, then render WebP 1600x1600.

usage: python3 generate.py [model ...] [--steps 1,2,3] [--png-only]
needs: node + @resvg/resvg-js (npm install in this folder), cwebp
"""
import json, os, subprocess, sys, tempfile
from core import svg_doc
import flat
import models

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.dirname(os.path.abspath(__file__))

MODELS = models.MODELS


def build(name, steps_filter=None, png_only=False):
    spec = MODELS[name]
    if 'figs' in spec:
        bodies = {i + 1: fg.svg() for i, fg in enumerate(spec['figs']())}
        desc = dict(spec['desc'])
    else:
        bodies = dict(flat.unit_steps(spec['unit_color'], spec.get('unit_lite', 1.07)))
        bodies.update(spec['assembly']())
        desc = dict(flat.DESC); desc.update(spec['desc'])
    out = os.path.join(ROOT, name); svgd = os.path.join(out, 'svg')
    os.makedirs(svgd, exist_ok=True)
    files = []
    for n in sorted(bodies):
        if steps_filter and n not in steps_filter:
            continue
        fn = os.path.join(svgd, f'{name}_step_{n:02d}.svg')
        with open(fn, 'w') as f:
            f.write(svg_doc(bodies[n], n, spec['accent'], plain=spec.get('plain', False)))
        files.append(fn)
    tmp = tempfile.mkdtemp()
    subprocess.run(['node', os.path.join(HERE, 'render.js'), tmp, '1600', *files], check=True)
    for fn in files:
        base = os.path.basename(fn)[:-4]
        png = os.path.join(tmp, base + '.png')
        if png_only:
            os.replace(png, os.path.join(out, base + '.png'))
        else:
            subprocess.run(['cwebp', '-quiet', '-q', '88', '-m', '6', png, '-o', os.path.join(out, base + '.webp')], check=True)
    import shutil
    shutil.rmtree(tmp, ignore_errors=True)
    with open(os.path.join(out, 'steps.json'), 'w') as f:
        json.dump({str(k): v for k, v in sorted(desc.items())}, f, ensure_ascii=False, indent=1)


if __name__ == '__main__':
    args = sys.argv[1:]
    steps = None
    if '--steps' in args:
        i = args.index('--steps'); steps = {int(x) for x in args[i + 1].split(',')}; del args[i:i + 2]
    png_only = '--png-only' in args
    args = [a for a in args if a != '--png-only']
    for m in (args or MODELS):
        build(m, steps, png_only)
        print('built', m)
