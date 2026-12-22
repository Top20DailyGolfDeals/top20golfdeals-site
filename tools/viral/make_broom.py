"""Christmas skit Short: the ball-head golfer gets a suspiciously driver-shaped present. It's a broom.

Everything is drawn here and all sound is synthesized (the tune is Jingle Bells, public domain).
Usage: python3 tools/viral/make_broom.py OUT_DIR   -> OUT_DIR/page.html and OUT_DIR/audio.wav
       node tools/viral/film.js OUT_DIR/page.html OUT_DIR/out.mp4 DURATION [--stills t1,t2,...]
"""
import base64, pathlib, random, sys, types, wave
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE.parent))
try:
    import playwright.sync_api  # noqa: F401
except ImportError:             # only the artwork is needed from these modules, not their renderer
    sys.modules["playwright"] = types.ModuleType("playwright")
    m = types.ModuleType("playwright.sync_api"); m.sync_playwright = None
    sys.modules["playwright.sync_api"] = m
import make_short_ballhead as bh  # noqa: E402

DUR = 17.0
T_OPEN, T_FACE, T_GARAGE, T_SETUP, T_HIT, T_DARK, T_END = 6.5, 7.5, 8.9, 10.5, 12.3, 12.75, 14.7
INK = bh.INK
SR = 44100


# ---------------------------------------------------------------- artwork
def heads():
    """Happy head from the daily Short, plus a flat 'it's a broom' version of it."""
    s = bh.head_svg(0, 0)
    a = s.rindex("<path", 0, s.index("#7a1f1f"))
    b = s.index("/>", s.index("#ff8b8b")) + 2
    happy = s
    flat_mouth = f'<path d="M-20,-56 C0,-60 40,-60 58,-54" stroke="#121212" stroke-width="9" fill="none" stroke-linecap="round"/>'
    lids = ''.join(f'<path d="M{x - 31},-130 A31,41 0 0 1 {x + 31},-130 Z" fill="#dfe6e8" {INK}/>' for x in (-16, 54))
    flat = s[:a] + flat_mouth + s[b:]
    flat = flat.replace("<g transform=\"rotate(8", lids + "<g transform=\"rotate(8", 1).replace('id="hc"', 'id="hc2"').replace("url(#hc)", "url(#hc2)")
    return happy, flat


def arm(item):
    """Right arm hanging from its shoulder at (0,0); the item sits along the arm, below the hand at (48,168)."""
    return (f'<g transform="translate(48,168) rotate(-16)">{item}</g>'
            f'<path d="M-26,-14 C6,-26 40,10 44,60 L6,70 C-4,40 -20,14 -26,-14Z" fill="{bh.SHIRT}" {INK}/>'
            f'<path d="M14,64 L40,58 L60,148 L34,154Z" fill="#fbfcfc" {INK}/>'
            f'<path d="M22,142 C26,124 70,122 76,142 L78,182 C74,202 26,202 22,182Z" fill="#fff" {INK}/>'
            f'<path d="M24,154 L76,152" stroke="#1b7a4a" stroke-width="9"/>'
            f'<path d="M34,174 L66,174 M34,186 L64,186" stroke="#121212" stroke-width="3"/>')


def gift():
    p = "M-15,-60 L15,-60 L20,220 C70,214 118,236 120,282 C120,324 70,336 20,332 C-16,330 -30,300 -24,262 Z"
    dots = ''.join(f'<circle cx="{x}" cy="{y}" r="7" fill="#fff"/>' for x, y in
                   ((0, -20), (-4, 60), (6, 110), (-6, 160), (4, 205), (20, 262), (58, 250), (92, 282), (52, 304), (6, 296)))
    return (f'<path d="{p}" fill="#c8242b" {INK}/>{dots}'
            f'<path d="M-20,20 L20,20" stroke="#ffd84a" stroke-width="16"/>'
            f'<path d="M0,20 C-60,-30 -70,50 0,20 C60,-30 70,50 0,20Z" fill="#ffd84a" {INK}/><circle cx="0" cy="20" r="11" fill="#f2b705" {INK}/>')


def broom():
    bristles = ''.join(f'<path d="M{x * .55:.0f},236 L{x},326" stroke="#b98a2f" stroke-width="4"/>' for x in range(-60, 61, 15))
    return (f'<path d="M0,-70 L0,210" stroke="#121212" stroke-width="24" stroke-linecap="round"/><path d="M0,-70 L0,210" stroke="#b5763a" stroke-width="13" stroke-linecap="round"/>'
            f'<path d="M-24,200 L24,200 C34,230 62,280 74,330 L-74,330 C-62,280 -34,230 -24,200Z" fill="#edc35a" {INK}/>{bristles}'
            f'<path d="M-32,224 L32,224" stroke="#c8242b" stroke-width="13"/>')


def room():
    r = random.Random(4)
    paper = ''.join(f'<path d="M{x},0 L{x},1330" stroke="#1d5a41" stroke-width="34" opacity=".45"/>' for x in range(30, 1100, 108))
    planks = ''.join(f'<path d="M0,{y} L1080,{y}" stroke="#8a5a34" stroke-width="5"/>' for y in (1420, 1520, 1640, 1780))
    tree = ''
    for y, w in ((1330, 250), (1160, 205), (1000, 155)):
        tree += f'<path d="M880,{y - 270} L{880 + w},{y} C{880 + w * .4:.0f},{y + 26} {880 - w * .4:.0f},{y + 26} {880 - w},{y}Z" fill="#2f7a45" {INK}/>'
    balls = ''.join(f'<g><circle cx="{x}" cy="{y}" r="21" fill="{c}" {INK}/><circle cx="{x - 6}" cy="{y - 7}" r="5" fill="#fff" opacity=".8"/></g>'
                    for x, y, c in ((800, 1290, "#e2452f"), (900, 1310, "#ffd84a"), (1000, 1290, "#3f97e8"), (840, 1130, "#3f97e8"),
                                    (945, 1140, "#e2452f"), (880, 970, "#ffd84a"), (850, 860, "#e2452f")))
    lights = ''.join(f'<circle class="bulb" cx="{x}" cy="{y}" r="9" fill="{r.choice(["#fff36b", "#ff8b8b", "#8fd3ff"])}"/>'
                     for x, y in ((720, 1318), (860, 1250), (960, 1235), (1060, 1310), (770, 1140), (890, 1085), (1000, 1120), (830, 985), (930, 990), (880, 800)))
    gifts = (f'<rect x="700" y="1420" width="150" height="110" fill="#3f97e8" {INK}/><path d="M775,1420 V1530" stroke="#fff" stroke-width="18"/>'
             f'<rect x="900" y="1440" width="130" height="90" fill="#ffd84a" {INK}/><path d="M900,1485 H1030" stroke="#c8242b" stroke-width="16"/>')
    return (f'<rect width="1080" height="1340" fill="#246b4d"/>{paper}<rect y="1330" width="1080" height="590" fill="#a87043"/>{planks}'
            f'<rect y="1312" width="1080" height="30" fill="#f4ead6" {INK}/>'
            # window
            f'<rect x="70" y="600" width="330" height="360" rx="10" fill="#f4ead6" {INK}/><rect x="98" y="628" width="274" height="304" fill="#14264f" {INK}/>'
            '<g id="snow" clip-path="url(#win)"></g>'
            '<path d="M235,628 V932 M98,780 H372" stroke="#f4ead6" stroke-width="16"/>'
            f'<rect x="850" y="1335" width="60" height="90" fill="#7a4a2a" {INK}/>{tree}{balls}{lights}'
            f'<path d="M880,672 L896,712 L938,714 L905,740 L917,780 L880,757 L843,780 L855,740 L822,714 L864,712Z" fill="#ffd84a" {INK}/>{gifts}'
            '<ellipse cx="430" cy="1640" rx="400" ry="74" fill="#c8242b" stroke="#121212" stroke-width="7"/><ellipse cx="430" cy="1640" rx="340" ry="54" fill="none" stroke="#ffe9c4" stroke-width="8"/>')


def page():
    happy, flat = heads()
    logo = base64.b64encode((ROOT / "img/top20-logo.png").read_bytes()).decode()
    font = lambda f: base64.b64encode((ROOT / "tools/fonts" / f).read_bytes()).decode()
    body = bh.body_svg(0, 0)
    sl = bh.SHOULDER_L; sr = bh.SHOULDER_R
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:A;src:url(data:font/ttf;base64,{font("Archivo.ttf")});font-weight:100 900}}
*{{margin:0;padding:0}}body{{width:1080px;height:1920px;overflow:hidden;background:#000;position:relative}}
svg{{position:absolute;inset:0}}
.cap{{position:absolute;left:70px;right:70px;top:250px;text-align:center;font:900 92px/1.04 A;color:#fff;-webkit-text-stroke:16px #121212;paint-order:stroke fill;opacity:0}}
.cap.y{{color:#ffd84a}}
#end{{position:absolute;inset:0;opacity:0;text-align:center;color:#fff;background:#0f3b2a}}
</style></head><body>
<svg viewBox="0 0 1080 1920" width="1080" height="1920"><defs><clipPath id="win"><rect x="98" y="628" width="274" height="304"/></clipPath></defs>
<g id="cam">{room()}
 <ellipse id="shadow" cx="400" cy="1642" rx="170" ry="24" fill="#000" opacity=".28"/>
 <g id="orn"><circle r="26" fill="#ffd84a" {INK}/><circle cx="-7" cy="-9" r="6" fill="#fff"/><rect x="-8" y="-36" width="16" height="12" fill="#cfcfcf" {INK}/></g>
 <g id="man"><g id="larm" transform="translate({sl[0]},{sl[1]})">{bh.wave_arm_svg(0, 0)}</g>{body}
  <g id="head" ><g id="happy">{happy}</g><g id="flat">{flat}</g></g>
  <g id="armG">{arm(gift())}</g><g id="armB">{arm(broom())}</g></g>
 <g id="bits"></g>
</g>
<rect id="dark" width="1080" height="1920" fill="#05070d" opacity="0"/>
<g id="eyes" opacity="0"><ellipse cx="-36" cy="0" rx="36" ry="48" fill="#fff"/><ellipse cx="50" cy="0" rx="36" ry="48" fill="#fff"/><circle cx="-28" cy="4" r="15" fill="#121212"/><circle cx="58" cy="4" r="15" fill="#121212"/></g>
<rect id="flash" width="1080" height="1920" fill="#fff" opacity="0"/></svg>
<div class="cap" id="c0">They tried to hide my new driver.</div>
<div class="cap" id="c1">I have no idea what this could be.</div>
<div class="cap y" id="c2">Act surprised...</div>
<div class="cap" id="c3" style="top:1390px">It's a broom.</div>
<div class="cap" id="c4" style="top:1390px">"For the garage."</div>
<div class="cap" id="c5">Fine.</div>
<div class="cap y" id="c6" style="top:560px">Still striped it.</div>
<div id="end"><img src="data:image/png;base64,{logo}" style="width:400px;margin-top:430px">
<div style="font:900 104px/1.02 A;margin-top:50px">Don't get<br>the broom.</div>
<div style="display:inline-block;margin-top:46px;background:#db5538;border-radius:22px;padding:20px 40px;font:800 58px A">Golf deals: Link in Bio</div>
<div style="font:600 40px A;margin-top:34px;color:#d5e5da">top20dailygolfdeals.com</div></div>
<script>
const $=i=>document.getElementById(i),cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),ez=x=>{{x=cl(x);return x*x*(3-2*x)}},
back=x=>{{x=cl(x)-1;return 1+2.7*x*x*x+1.7*x*x}},mix=(a,b,p)=>a+(b-a)*p,op=(i,v)=>$(i).setAttribute('opacity',v),tf=(i,v)=>$(i).setAttribute('transform',v);
const S=1.08,FX=360,FY=1640,NS='http://www.w3.org/2000/svg';
let rs=7;const rnd=()=>(rs=(rs*16807)%2147483647)/2147483647;
const bits=[...Array(46)].map((_,i)=>{{const e=document.createElementNS(NS,'path');e.setAttribute('d','M-22,-14 L20,-20 L26,12 L-16,20Z');
 e.setAttribute('fill',['#c8242b','#fff','#ffd84a'][i%3]);e.setAttribute('stroke','#121212');e.setAttribute('stroke-width',4);$('bits').append(e);
 return{{e,a:rnd()*6.28,v:400+rnd()*900,r:rnd()*900-450}}}});
const snow=[...Array(40)].map(()=>{{const e=document.createElementNS(NS,'circle');e.setAttribute('fill','#fff');e.setAttribute('r',2+rnd()*4);$('snow').append(e);return{{e,x:98+rnd()*274,y:rnd()*304,v:40+rnd()*50}}}});
const T={{open:{T_OPEN},face:{T_FACE},gar:{T_GARAGE},set:{T_SETUP},hit:{T_HIT},dark:{T_DARK},end:{T_END}}};
const caps=[['c0',-1,2.6],['c1',2.6,4.9],['c2',4.9,T.open],['c3',T.open+.35,T.gar],['c4',T.gar,T.set],['c5',T.set+.3,T.hit],['c6',T.dark+.75,T.end]];
function draw(t){{
 // right arm angle: negative = raised out to his side
 let a;
 if(t<2.6)a=-152+5*Math.sin(t*7);
 else if(t<4.9)a=-152+(ez((t-2.6)/.35))*(60+34*Math.sin((t-2.95)*5.2)*cl((t-2.95)*3));
 else if(t<T.open)a=mix(-92,-150,ez((t-4.9)/.3))+Math.sin(t*62)*5*cl((t-5.1)/1.2);
 else if(t<T.set)a=-150;
 else if(t<T.hit-.55)a=mix(-150,-44,ez((t-T.set)/.5));
 else if(t<T.hit-.12)a=mix(-44,60,ez((t-T.hit+.55)/.4));
 else if(t<T.hit)a=mix(60,-44,Math.pow((t-T.hit+.12)/.12,1.5));
 else a=mix(-44,-168,ez((t-T.hit)/.22));
 const opened=t>=T.open;op('armG',opened?0:1);op('armB',opened?1:0);
 $('armG').setAttribute('transform',`translate({sr[0]},{sr[1]}) rotate(${{a}})`);$('armB').setAttribute('transform',`translate({sr[0]},{sr[1]}) rotate(${{a}})`);
 const sad=t>=T.face-.35;op('happy',sad?0:1);op('flat',sad?1:0);
 const hop=t<2.4?Math.abs(Math.sin(t*6))*26:0,shk=(t>5.1&&t<T.open)?Math.sin(t*75)*6*cl((t-5.1)/1.2):0;
 tf('man',`translate(${{FX+shk}},${{FY-hop}}) scale(${{S}})`);tf('shadow',`translate(${{FX-400}},0)`);
 tf('head',`translate(0,-330) rotate(${{sad?4*ez((t-T.face)/.6):4*Math.sin(t*6)}})`);
 tf('larm',`translate({sl[0]},{sl[1]}) rotate(${{t<2.4?100+18*Math.sin(t*12):sad?0:20}})`);
 // ornament used as a golf ball
 const ox=FX+(105+462*Math.sin(.768+.10))*S+72;
 op('orn',t>T.set+.1?1:0);
 if(t<T.hit){{const p=ez((t-T.set-.1)/.7);tf('orn',`translate(${{mix(1120,ox,p)}},${{FY-22}}) rotate(${{mix(500,0,p)}})`)}}
 else{{const u=(t-T.hit)/.32;tf('orn',`translate(${{ox+u*260}},${{FY-22-u*620}}) rotate(${{u*700}})`)}}
 // paper burst
 const bt=t-T.open,bx=FX+190*S,by=FY-760*S;
 bits.forEach(b=>{{b.e.setAttribute('opacity',bt>0&&bt<1.6?cl((1.6-bt)*3):0);if(bt>0)b.e.setAttribute('transform',`translate(${{bx+Math.cos(b.a)*b.v*bt}},${{by+Math.sin(b.a)*b.v*bt+900*bt*bt}}) rotate(${{b.r*bt}})`)}});
 snow.forEach(s=>{{s.e.setAttribute('cx',s.x+8*Math.sin(t+s.x));s.e.setAttribute('cy',628+(s.y+s.v*t)%304)}});
 document.querySelectorAll('.bulb').forEach((b,i)=>b.setAttribute('opacity',(Math.floor(t*2.2)+i)%2?1:.35));
 // camera
 const hx=FX+10,hy=FY-470*S;let z=1,cx=540,cy=960;
 if(t>4.9&&t<T.open){{const p=ez((t-4.9)/1.5);z=mix(1,1.22,p);cx=mix(540,470,p);cy=mix(960,1010,p)}}
 if(t>=T.open&&t<T.set){{const q=t<T.face?ez((t-T.open)/.12):1;z=mix(1.22,1,q);
  if(t>T.face){{const p=ez((t-T.face)/.18);z=mix(1,1.55,p)+.07*(t-T.face);cx=mix(540,hx+60,p);cy=mix(960,hy+30,p)}}}}
 if(t>=T.set){{const p=ez((t-T.set)/.35);z=mix(1.76,1,p);cx=mix(hx+60,540,p);cy=mix(hy+30,960,p)}}
 let sx=0,sy=0;for(const h of[T.open,T.hit,T.dark-.1]){{const d=t-h;if(d>=0&&d<.3){{const k=(1-d/.3)*22;sx+=k*Math.sin(t*97);sy+=k*Math.cos(t*83)}}}}
 const m=540/z,n=960/z;cx=cl(cx,m,1080-m);cy=cl(cy,n,1920-n);
 tf('cam',`translate(${{540+sx}},${{960+sy}}) scale(${{z}}) translate(${{-cx}},${{-cy}})`);
 // lights out, two eyes blinking
 const dk=t>=T.dark;op('dark',dk?((t-T.dark<.09||(t-T.dark>.16&&t-T.dark<.24))?.35:1):0);
 op('eyes',dk&&t-T.dark>.3?1:0);
 const bl=[.55,.85,1.6].some(q=>Math.abs(t-T.dark-q)<.055)?.08:1;tf('eyes',`translate(${{FX+20}},${{FY-(330+130)*S}}) scale(1.08,${{1.08*bl}})`);
 op('flash',Math.max(t>=T.open?1-(t-T.open)/.18:0,t>=T.hit?.6-(t-T.hit)/.15:0,0));
 for(const[i,s,e]of caps){{const on=t>=s&&t<e,p=s<0?1:back((t-s)/.22);$(i).style.opacity=on?1:0;$(i).style.transform=`scale(${{.6+.4*p}})`}}
 const ep=t-T.end;$('end').style.opacity=cl(ep/.12);$('end').style.transform=`scale(${{.92+.08*back(ep/.35)}})`;
}}
window.draw=draw;document.fonts.ready.then(()=>{{draw(0);window.ready=1}});
</script></body></html>"""


# ---------------------------------------------------------------- sound
def audio(path):
    n = int(SR * DUR); out = np.zeros(n); rng = np.random.default_rng(5)
    x_ = lambda L: np.arange(int(SR * L)) / SR
    f = lambda m: 440 * 2 ** ((m - 69) / 12)

    def put(sig, t, g=1.0):
        i = int(t * SR); j = min(n, i + len(sig))
        if j > i:
            out[i:j] += sig[:j - i] * g

    def filt(sig, lo, hi):
        F = np.fft.rfft(sig); q = np.fft.rfftfreq(len(sig), 1 / SR); F[(q < lo) | (q > hi)] = 0
        return np.fft.irfft(F, len(sig))

    def bell(m, L=0.6):
        x = x_(L)
        return (np.sin(2 * np.pi * f(m) * x) + .4 * np.sin(4 * np.pi * f(m) * x) * np.exp(-x / .08) + .2 * np.sin(2 * np.pi * f(m) * 5.4 * x) * np.exp(-x / .03)) * np.exp(-x / .2)

    noise = lambda L: rng.normal(0, 1, int(SR * L))
    kick = lambda: np.sin(2 * np.pi * np.cumsum(50 + 150 * np.exp(-x_(.2) / .02)) / SR) * np.exp(-x_(.2) / .07)
    jingle = lambda: filt(noise(.09), 7000, 15000) * np.exp(-x_(.09) / .02)

    def tune(t0, t1, g=1.0):
        b = 0.2826   # eighth note; the verse line fits the build-up to the reveal
        mel = [(76, 2), (76, 2), (76, 4), (76, 2), (76, 2), (76, 4), (76, 2), (79, 2), (72, 3), (74, 1), (76, 8)]
        t = t0
        for m, k in mel:
            if t >= t1: break
            put(bell(m), t, .20 * g); put(bell(m - 12), t, .10 * g); t += k * b / 2 * 1.6
        s = t0; i = 0
        while s < t1 - .02:
            put(jingle(), s, .10 * g)
            if i % 2 == 0: put(kick(), s, .45 * g)
            s += b * .8; i += 1

    tune(0, T_OPEN - .02)
    for k in range(22):  # paper rattle
        put(filt(noise(.05), 2500, 9000) * np.exp(-x_(.05) / .015), 5.1 + k * .062, .05 + k * .006)
    put(filt(noise(.5), 1500, 12000) * np.exp(-x_(.5) / .12), T_OPEN, .5)                                    # rip
    x = x_(.45); put(np.sin(2 * np.pi * np.cumsum(900 * np.exp(-x / .12) * (1 + .4 * np.sin(2 * np.pi * 23 * x)) + 120) / SR) * np.exp(-x / .25), T_FACE - .4, .35)  # record stop
    for m, t in ((55, T_FACE), (54, T_FACE + .3), (53, T_FACE + .6)):                                           # sad trombone
        L = .28 if m != 53 else .75; x = x_(L); v = f(m) * (1 + (.02 * np.sin(2 * np.pi * 6 * x) if m == 53 else 0))
        ph = np.cumsum(np.broadcast_to(v, x.shape)) / SR
        put(filt(2 * (ph % 1) - 1, 60, 1400) * np.minimum(1, x / .03) * np.minimum(1, (L - x) / .06), t, .3)
    for t in np.arange(9.15, 10.4, .42):                                                                      # crickets
        for j in range(3):
            x = x_(.04); put(np.sin(2 * np.pi * 4300 * x) * np.sin(np.pi * x / .04), t + j * .055, .12)
    x = x_(.6); put(filt(noise(.6), 200, 900) * np.abs(np.sin(2 * np.pi * 7 * x)), T_SETUP + .1, .3)         # rolling
    x = x_(.3); put(filt(noise(.3), 500, 3500) * np.sin(np.pi * x / .3) ** 2, T_HIT - .28, .6)               # swing
    x = x_(.18); put((np.sin(2 * np.pi * 1900 * x) + .6 * np.sin(2 * np.pi * 3170 * x)) * np.exp(-x / .03) + filt(noise(.18), 900, 9000) * np.exp(-x / .01), T_HIT, .6)
    crash = filt(noise(1.0), 2500, 15000) * np.exp(-x_(1.0) / .16)
    for k in range(14):                                                                                      # glass
        x = x_(.25); i = int(rng.uniform(0, .5) * SR); i = min(i, len(crash) - len(x)); crash[i:i + len(x)] += .5 * np.sin(2 * np.pi * rng.uniform(2500, 7000) * x) * np.exp(-x / .05)
    put(crash, T_DARK - .1, .5)
    x = x_(.7); put(np.sin(2 * np.pi * np.cumsum(420 * np.exp(-x / .22) + 40) / SR) * np.exp(-x / .35), T_DARK + .05, .35)  # power down
    for q in (.55, .85, 1.6):
        x = x_(.06); put(np.sin(2 * np.pi * 900 * x) * np.exp(-x / .015), T_DARK + q, .3)                    # blinks
    for i, m in enumerate((72, 76, 79, 84)): put(bell(m, 1.6), T_END + i * .09, .25)
    out[:] = np.tanh(out * 1.25)
    out *= .89 / np.abs(out).max(); out[-int(.05 * SR):] *= np.linspace(1, 0, int(.05 * SR))
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype("<i2").tobytes())


if __name__ == "__main__":
    o = pathlib.Path(sys.argv[1]); o.mkdir(parents=True, exist_ok=True)
    (o / "page.html").write_text(page()); audio(o / "audio.wav"); print(DUR)
