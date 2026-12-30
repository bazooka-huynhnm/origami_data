"""python sheet.py DIR OUT.png COLS CELL [model ...] : contact sheet"""
import sys, models
from PIL import Image
d, o, c, z = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); N = sys.argv[5:] or [f.__name__ for f in models.ALL]
W = Image.new('RGB', (c*z, -(-len(N)//c)*z), 'white')
for i, n in enumerate(N):
    im = Image.open(f'{d}/{n}_final.webp').convert('RGBA').resize((z-8, z-8), 3); W.paste(im, (i % c*z+4, i//c*z+4), im)
W.save(o)
