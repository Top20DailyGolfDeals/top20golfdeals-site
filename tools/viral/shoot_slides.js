// Saves each .s block in OUT_DIR/slides.html as OUT_DIR/slide-N.jpg
const { chromium } = require('playwright'), path = require('path'), d = path.resolve(process.argv[2]);
(async () => { const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1350 } });
  await p.goto('file://' + d + '/slides.html'); await p.evaluate(() => document.fonts.ready);
  const s = await p.$$('.s'); for (let i = 0; i < s.length; i++) await s[i].screenshot({ path: `${d}/slide-${i + 1}.jpg`, type: 'jpeg', quality: 94 });
  await b.close(); })();
