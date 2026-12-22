import os,re,html
d='instructions/origami'
out=['<!DOCTYPE html><html lang="vi"><meta charset="utf-8"><title>Origami review</title><style>body{font:15px system-ui;margin:0;background:#f5f5f7;color:#222}header{position:sticky;top:0;background:#fff;padding:8px 16px;border-bottom:1px solid #ddd;z-index:9;display:flex;gap:8px;flex-wrap:wrap}header a{font-size:12px;color:#06c;text-decoration:none}h2{margin:28px 16px 8px}.g{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:12px;padding:0 16px}.c{background:#fff;border-radius:8px;overflow:hidden;box-shadow:0 1px 3px #0002}.c img{width:100%;display:block;background:#fff}.c p{margin:0;padding:8px 10px}.c b{color:#999;margin-right:4px}</style><header>']
models=sorted(f[:-3] for f in os.listdir(d) if f.endswith('.md'))
for m in models: out.append(f'<a href="#{m}">{m}</a>')
out.append('</header>')
for m in models:
    src,name=m.split('__',1)
    lines=[l.strip() for l in open(f'{d}/{m}.md') if l.strip()]
    have=sorted(int(re.search(r'_(\d+)\.webp$',x).group(1)) for x in os.listdir(f'images/{src}') if re.match(re.escape(name)+r'_\d+\.webp$',x))
    nums=[int(re.match(r'(\d+)',l).group(1)) for l in lines]
    print(m,len(lines),'imgs',len(have),'OK' if nums==have else 'MISMATCH')
    out.append(f'<h2 id="{m}">{m} ({len(lines)})</h2><div class="g">')
    for l in lines:
        n,t=re.match(r'(\d+)\.\s*(.*)',l).groups()
        out.append(f'<div class="c"><img loading="lazy" src="images/{src}/{name}_{n}.webp"><p><b>{n}.</b>{html.escape(t)}</p></div>')
    out.append('</div>')
open('origami_review.html','w').write(''.join(out))
