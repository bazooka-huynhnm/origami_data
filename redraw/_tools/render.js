// node render.js <out_dir> <width> a.svg b.svg ...   -> PNG files (needs @resvg/resvg-js)
const { Resvg } = require('@resvg/resvg-js');
const fs = require('fs');
const path = require('path');
const [outDir, width, ...files] = process.argv.slice(2);
for (const f of files) {
  const r = new Resvg(fs.readFileSync(f, 'utf8'), {
    fitTo: { mode: 'width', value: Number(width) },
    font: { loadSystemFonts: true, defaultFontFamily: 'Helvetica' },
  });
  fs.writeFileSync(path.join(outDir, path.basename(f).replace(/\.svg$/, '.png')), r.render().asPng());
}
