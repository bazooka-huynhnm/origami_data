"""Build the comparison page: old models keep their per-step files (copied from the old artifact),
kirigami models get one sprite per column (orig / redraw), 800px cells stacked vertically."""
import sys, os, re, json, io
sys.path.insert(0, '/Users/huynhminh/origami_data/redraw/_tools')
from PIL import Image
import kirigami2 as k2, kirigami as K
SP = sys.argv[1]; SITE = f'{SP}/site'
OLD = '/Users/huynhminh/origami_data/redraw/compare.html'
html = open(OLD).read()
old_models = json.loads(re.search(r'const MODELS = (\[.*?\]);\n', html, re.S).group(1))
SRC = '/Users/huynhminh/origami_data/images/kirigami'; NEW = '/Users/huynhminh/origami_data/redraw'
C = 760
def cell(im, bg, C=760):
    im = im.convert('RGBA'); b = Image.new('RGBA', im.size, bg); im = Image.alpha_composite(b, im).convert('RGB')
    im.thumbnail((C, C), Image.LANCZOS); out = Image.new('RGB', (C, C), bg[:3]); out.paste(im, ((C - im.width) // 2, (C - im.height) // 2)); return out
kiri = []
order = list(k2.MODELS) + list(k2.UNIQUE)
names = {**{m: v[0] for m, v in k2.MODELS.items()}, **{m: v[0] for m, v in k2.UNIQUE.items()}}
names['double_sakura'] = 'Double Sakura'; names['directions'] = 'Directions'
order = ['double_sakura', 'directions'] + order
for m in order:
    if os.path.exists(f'{SITE}/k/{m}_n.webp') and os.path.getmtime(f'{SITE}/k/{m}_n.webp') > max(os.path.getmtime(os.path.join(NEW, m, x)) for x in os.listdir(os.path.join(NEW, m)) if x.endswith('.webp')) and m not in ('pink_quartz_snowflake','handheld_origami_pine'):
        st = json.load(open(f'{NEW}/{m}/steps.json')); n = len(st)
        kiri.append(dict(key=m, name=names[m], slug=m.replace('_', '-'), group='kirigami', sprite=True, steps=[dict(n=int(i), t=t) for i, t in sorted(st.items(), key=lambda x: int(x[0]))])); continue
    st = json.load(open(f'{NEW}/{m}/steps.json'))
    n = len(st)
    for col, path, bg in (('o', lambda i: f'{SRC}/{m}_{i}.webp', (255, 255, 255, 255)),
                          ('n', lambda i: f'{NEW}/{m}/{m}_step_{i:02d}.webp', (255, 255, 255, 255))):
        c = min(C, 16383 // n)                 # WebP height limit
        S = Image.new('RGB', (c, c * n))
        for i in range(1, n + 1):
            S.paste(cell(Image.open(path(i)), bg, c), (0, (i - 1) * c))
        S.save(f'{SITE}/k/{m}_{col}.webp', quality=80, method=6)
    kiri.append(dict(key=m, name=names[m], slug=m.replace('_', '-'), group='kirigami', sprite=True,
                     steps=[dict(n=int(i), t=t) for i, t in sorted(st.items(), key=lambda x: int(x[0]))]))
    print(m, n, flush=True)
old = []
IMG = os.environ.get('ORIG_IMAGES', '/Users/huynhminh/origami_data/images')   # originals for the left column
import threed
NAMES3D = {'dragon_3d': 'Dragon 3D', 'goose_3d': 'Goose 3D', 'kimono_3d': 'Kimono 3D', 'naruto_3d': 'Naruto 3D',
           'peacock_3d': 'Peacock 3D'}
for m3 in threed.MODELS:
    if os.path.isdir(f'{NEW}/{m3}') and not any(o['key'] == m3 for o in old_models):
        st = json.load(open(f'{NEW}/{m3}/steps.json'))
        old_models.append(dict(key=m3, name=NAMES3D[m3], slug=m3.replace('_', '-'),
                               steps=[dict(n=int(i), t=t) for i, t in sorted(st.items(), key=lambda x: int(x[0]))]))
for o in old_models:
    if o['key'] in ('double_sakura', 'directions'):
        continue
    m = o['key']; n = len(o['steps'])
    od = f'{IMG}/3d' if m.endswith('_3d') else f'{IMG}/product'
    sp = f'{SITE}/k/{m}_n.webp'
    if os.path.exists(sp) and os.path.getmtime(sp) > max(os.path.getmtime(os.path.join(NEW, m, x)) for x in os.listdir(os.path.join(NEW, m)) if x.endswith('.webp')):
        old.append(dict(o, group='origami', sprite=True)); continue
    for col, path, bg in (('o', lambda i: f'{od}/{m}_{i}.webp', (255, 255, 255, 255)),
                          ('n', lambda i: f'{NEW}/{m}/{m}_step_{i:02d}.webp', (255, 255, 255, 255))):
        c = min(C, 16383 // n)                 # WebP height limit
        S = Image.new('RGB', (c, c * n))
        for i in range(1, n + 1):
            S.paste(cell(Image.open(path(i)), bg, c), (0, (i - 1) * c))
        S.save(f'{SITE}/k/{m}_{col}.webp', quality=80, method=6)
    old.append(dict(o, group='origami', sprite=True)); print(m, n, flush=True)
import xmas, xmas_desc, product
xm = []
for m, grp, folder, nm in ([(m, 'christmas', 'christmas', xmas_desc.NAMES[m]) for m in xmas.MODELS] +
                           [(m, 'origami', 'product', product.NAMES[m]) for m in product.MODELS]):
    if not os.path.isdir(f'{NEW}/{m}'):
        continue
    st = json.load(open(f'{NEW}/{m}/steps.json')); n = len(st)
    sp = f'{SITE}/k/{m}_n.webp'
    fresh = os.path.exists(sp) and os.path.getmtime(sp) > max(
        os.path.getmtime(os.path.join(NEW, m, x)) for x in os.listdir(os.path.join(NEW, m)) if x.endswith('.webp'))
    if not fresh:
        srcm = product.SRC_NAME.get(m, m) if folder == 'product' else m
        for col, path, bg in (('o', lambda i: f'{IMG}/{folder}/{srcm}_{i}.webp', (255, 255, 255, 255)),
                              ('n', lambda i: f'{NEW}/{m}/{m}_step_{i:02d}.webp', (255, 255, 255, 255))):
            c = min(C, 16383 // n)
            S = Image.new('RGB', (c, c * n))
            for i in range(1, n + 1):
                S.paste(cell(Image.open(path(i)), bg, c), (0, (i - 1) * c))
            S.save(f'{SITE}/k/{m}_{col}.webp', quality=80, method=6)
        print(m, n, flush=True)
    xm.append(dict(key=m, name=nm, slug=m.replace('_', '-'), group=grp, sprite=True,
                   steps=[dict(n=int(i), t=t) for i, t in sorted(st.items(), key=lambda x: int(x[0]))]))
kiri += xm
for o in old + kiri:                           # cache-busting version from the sprite file time
    o['v'] = int(os.path.getmtime(f"{SITE}/k/{o['key']}_n.webp"))
json.dump(old + kiri, open(f'{SITE}/models.json', 'w'), ensure_ascii=False)
