"""Shared pieces for the viral videos: the ball-head character, page shell and a small sound maker."""
import base64, wave
import numpy as np
import make_broom as mb   # also makes make_short_ballhead importable without the Python renderer

bh, ROOT, INK, SR = mb.bh, mb.ROOT, mb.INK, mb.SR
b64 = lambda p: base64.b64encode((ROOT / p).read_bytes()).decode()
HAPPY, FLAT = mb.heads()
LOGO = lambda: f'data:image/png;base64,{b64("img/top20-logo.png")}'

JS = """const $=i=>document.getElementById(i),cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),ez=x=>{x=cl(x);return x*x*(3-2*x)},
back=x=>{x=cl(x)-1;return 1+2.7*x*x*x+1.7*x*x},mix=(a,b,p)=>a+(b-a)*p,op=(i,v)=>$(i).setAttribute('opacity',v),tf=(i,v)=>$(i).setAttribute('transform',v),
pop=(i,on,t)=>{$(i).style.opacity=on?1:0;$(i).style.transform=`scale(${.5+.5*back(t/.25)})`};"""


def shell(css, body, script):
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:A;src:url(data:font/ttf;base64,{b64("tools/fonts/Archivo.ttf")});font-weight:100 900}}
*{{margin:0;padding:0;box-sizing:border-box}}body{{width:1080px;height:1920px;overflow:hidden;background:#000;position:relative;font-family:A;color:#fff}}
svg.full{{position:absolute;inset:0}}.ink{{-webkit-text-stroke:16px #121212;paint-order:stroke fill}}{css}</style></head><body>{body}
<script>{JS}{script}window.draw=draw;document.fonts.ready.then(()=>{{draw(0);window.ready=1}});</script></body></html>"""


class Synth:
    def __init__(self, dur, seed=5):
        self.dur, self.out, self.rng = dur, np.zeros(int(SR * dur)), np.random.default_rng(seed)

    x = staticmethod(lambda L: np.arange(int(SR * L)) / SR)
    f = staticmethod(lambda m: 440 * 2 ** ((m - 69) / 12))

    def put(self, sig, t, g=1.0):
        i = int(t * SR); j = min(len(self.out), i + len(sig))
        if j > i:
            self.out[i:j] += sig[:j - i] * g

    def noise(self, L, lo, hi):
        s = self.rng.normal(0, 1, int(SR * L)); F = np.fft.rfft(s); q = np.fft.rfftfreq(len(s), 1 / SR)
        F[(q < lo) | (q > hi)] = 0
        return np.fft.irfft(F, len(s))

    def bell(self, m, t, g=.2, L=.6):
        x = self.x(L); f = self.f(m)
        self.put((np.sin(2 * np.pi * f * x) + .4 * np.sin(4 * np.pi * f * x) * np.exp(-x / .08)) * np.exp(-x / .2), t, g)

    def kick(self, t, g=.5):
        x = self.x(.2); self.put(np.sin(2 * np.pi * np.cumsum(50 + 150 * np.exp(-x / .02)) / SR) * np.exp(-x / .07), t, g)

    def hat(self, t, g=.1):
        self.put(self.noise(.06, 7000, 15000) * np.exp(-self.x(.06) / .015), t, g)

    def bass(self, m, t, L=.22, g=.3):
        x = self.x(L); self.put(np.tanh(1.8 * np.sin(2 * np.pi * self.f(m) * x)) * np.minimum(1, (L - x) / .03) * np.minimum(1, x / .004), t, g)

    def groove(self, t0, t1, step=.21, roots=(45, 41, 48, 43), g=1.0):
        """Light original bounce: kick, hat, bass and a plucked chord note."""
        t, i = t0, 0
        while t < t1 - .02:
            r = roots[(i // 8) % len(roots)]
            if i % 4 == 0: self.kick(t, .5 * g)
            if i % 2: self.hat(t, .11 * g)
            if i % 4 in (0, 3): self.bass(r - 12, t, g=.28 * g)
            self.bell(r + 24 + (0, 7, 12, 4, 7, 12, 16, 7)[i % 8], t, .07 * g, .35)
            t += step; i += 1

    def save(self, path):
        o = np.tanh(self.out * 1.25); o *= .89 / np.abs(o).max(); k = int(.05 * SR); o[-k:] *= np.linspace(1, 0, k)
        with wave.open(str(path), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((o * 32767).astype("<i2").tobytes())
