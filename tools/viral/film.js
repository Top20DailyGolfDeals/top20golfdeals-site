// Films a page that exposes window.draw(seconds), or saves a few stills from it.
// node film.js page.html out.mp4 DURATION            (uses audio.wav beside the page)
// node film.js page.html out_prefix DURATION --stills 0,1.5,3
const { chromium } = require('playwright'), path = require('path'), { spawn } = require('child_process');
const [page_, out, dur_, flag, list] = process.argv.slice(2), FPS = 30, N = Math.round(+dur_ * FPS), W = 4;
(async () => {
  const b = await chromium.launch(), url = 'file://' + path.resolve(page_);
  const open = async () => { const p = await b.newPage({ viewport: { width: 1080, height: 1920 } }); await p.goto(url); await p.waitForFunction('window.ready'); return p; };
  const shot = async (p, t, o = {}) => { await p.evaluate(t => window.draw(t), t); return p.screenshot({ type: 'jpeg', quality: 93, ...o }); };
  if (flag === '--stills') {
    const p = await open(); for (const t of list.split(',')) await shot(p, +t, { path: `${out}_${t}.jpg` });
    return b.close();
  }
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', FPS, '-c:v', 'mjpeg', '-i', '-', '-i', path.join(path.dirname(page_), 'audio.wav'),
    '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const done = new Promise((res, rej) => ff.on('close', c => c ? rej(new Error('ffmpeg ' + c)) : res()));
  const pages = await Promise.all(Array.from({ length: W }, open));
  for (let i = 0; i < N; i += W) {
    const bufs = await Promise.all(pages.map((p, k) => i + k < N ? shot(p, (i + k) / FPS) : null));
    for (const f of bufs) if (f && !ff.stdin.write(f)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end(); await done; await b.close();
})().catch(e => { console.error(e); process.exit(1); });
