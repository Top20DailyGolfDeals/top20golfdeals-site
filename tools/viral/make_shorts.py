"""Hi-Vis comedy Shorts. "gifts" shows real deals: list them in OUT_DIR/deals.json first (name, now, was, store, date) and check each at its store.  Usage: python3 tools/viral/make_shorts.py excuses|math|gifts|christmas OUT_DIR [POST_DATE]
Writes OUT_DIR/page.html ("Link in Bio" ending) and OUT_DIR/page-yt.html (site address ending), plus audio.wav. Prints the length for film.js.
"""
import json, pathlib, sys
import kit
from make_gimme import inner
bh, rig, INK, np = kit.bh, kit.rig, kit.INK, kit.np
SL, SR_ = rig.SHOULDER_L, rig.SHOULDER_R
svg = lambda s, a="": f'<svg class="full" {a} viewBox="0 0 1080 1920" width="1080" height="1920">{s}</svg>'
hang = f'<g transform="translate({SR_[0]},{SR_[1]})">{rig.right_arm()}</g>'
faces = lambda: f'<g id="head"><g id="happy">{rig.body()}</g><g id="flat">{rig.body("flat")}</g></g>'
CSS = """.cap{position:absolute;left:50px;right:50px;text-align:center;font:900 120px/1.03 A;opacity:0}
.say{position:absolute;left:70px;right:70px;text-align:center;opacity:0;transform-origin:35% 130%}.say span{display:inline-block;background:#fff;color:#121212;border:9px solid #121212;border-radius:44px;padding:28px 46px;font:900 88px/1.05 A}
.say:after{content:"";position:absolute;left:330px;bottom:-58px;border:32px solid transparent;border-top-color:#121212}
.tag{position:absolute;left:0;right:0;text-align:center;opacity:0}.tag b{display:inline-block;background:#0f3b2a;color:#fff;font:800 54px A;padding:16px 38px;border-radius:24px}
#flash{position:absolute;inset:0;background:#fff;opacity:0}#end{position:absolute;inset:0;background:#0f3b2a;text-align:center;opacity:0}"""
CARD = """.card{position:absolute;left:80px;width:920px;top:230px;background:#ffd84a;border:10px solid #121212;border-radius:44px;color:#121212;text-align:center;padding:0 44px 34px;opacity:0;height:730px;display:flex;flex-direction:column;align-items:center;justify-content:space-between}
.lab{background:#0f3b2a;color:#fff;font:800 46px A;white-space:nowrap;padding:16px 36px;border-radius:0 0 26px 26px}.off{font:900 150px/1 A;color:#c8372d;white-space:nowrap}.nm{font:800 54px/1.1 A}
.pr b{font:900 100px/1 A}.pr s{font:600 56px A;color:#5b4a00;margin-left:26px}.st{font:700 42px A;color:#33423a}.no b{background:#c8372d}.foot{position:absolute;left:0;right:0;bottom:146px;text-align:center;font:700 32px A;color:#fff;text-shadow:0 0 6px #121212,0 0 6px #121212}"""
JS = f"""const tr=(e,v)=>e.setAttribute('transform',v),NS='http://www.w3.org/2000/svg';let rs=7;const rnd=()=>(rs=(rs*16807)%2147483647)/2147483647;
const add=(p,n,a)=>{{const e=document.createElementNS(NS,n);for(const k in a)e.setAttribute(k,a[k]);$(p).append(e);return e}};
const mood=f=>{{op('happy',f?0:1);op('flat',f?1:0)}};
const ending=(t,E)=>{{tf('wave',`translate({SL[0]},{SL[1]}) rotate(${{14*Math.sin(t*12)}})`);$('end').style.opacity=t>=E?1:0;$('end').style.transform=`scale(${{.92+.08*back((t-E)/.3)}})`}};
"""


def end_card(line, yt):
    low = ('<div style="background:#ffd84a;color:#121212;font:900 82px/1 A;letter-spacing:-2px;white-space:nowrap;padding:34px 0;margin-top:34px">top20dailygolfdeals.com</div><div style="font:800 58px A;margin-top:28px">Tap our name for the link</div>' if yt else
           '<div style="display:inline-block;margin-top:38px;background:#db5538;border-radius:22px;padding:22px 34px;font:800 48px A">Link in Bio for All Today\'s Deals</div>')
    man = f'<g transform="translate(540,1800) scale({.72 if yt else .86})">{rig.legs()}<g id="wave">{rig.left_arm()}</g>{hang}{rig.body()}</g>'
    return (f'<div id="end"><img src="{kit.LOGO()}" style="width:300px;margin-top:180px"><div style="font:800 60px/1.1 A;margin-top:26px;color:#cfe3d6">{line}</div>'
            f'<div style="font:900 {96 if yt else 112}px/1.02 A;margin-top:18px">Check out<br>our Top 20.</div>{low}{svg(man)}</div>')


def confetti(n=70):
    return f"""const bits=[...Array({n})].map((_,i)=>({{e:add('bits','path',{{d:'M-20,-12 L18,-18 L24,10 L-14,18Z',fill:['#ffd84a','#fff','#db5538','#3f97e8'][i%4],stroke:'#121212','stroke-width':4}}),x:rnd()*1080,d:rnd()*.8,v:600+rnd()*600,r:rnd()*600-300}}));
const rain=c=>bits.forEach(b=>{{const q=c-b.d;b.e.setAttribute('opacity',q>0?1:0);tr(b.e,`translate(${{b.x}},${{-30+b.v*q}}) rotate(${{b.r*q}})`)}});
"""


def fx(s):                                                                      # small sound effects
    x = s.x
    def swing(t):
        y = x(.3); s.put(s.noise(.3, 500, 3500) * np.sin(np.pi * y / .3) ** 2, t - .28, .6)
    def hit(t, g=.6):
        y = x(.18); s.put((np.sin(2 * np.pi * 1900 * y) + .6 * np.sin(2 * np.pi * 3170 * y)) * np.exp(-y / .03) + s.noise(.18, 900, 9000) * np.exp(-y / .01), t, g)
    def thud(t, g=.7):
        y = x(.25); s.put(np.sin(2 * np.pi * np.cumsum(60 + 160 * np.exp(-y / .02)) / kit.SR) * np.exp(-y / .07) + .5 * s.noise(.25, 100, 900) * np.exp(-y / .04), t, g)
    def splash(t):
        y = x(.7); s.put(s.noise(.7, 700, 7000) * np.exp(-y / .16) * np.minimum(1, y / .02), t, .5)
    def sad(t):
        for i, m in enumerate((55, 53)):
            L = .2 if i == 0 else .42; y = x(L); ph = np.cumsum(kit.Synth.f(m) * (1 + .015 * np.sin(2 * np.pi * 6 * y))) / kit.SR
            s.put((2 * (ph % 1) - 1) * np.minimum(1, y / .03) * np.minimum(1, (L - y) / .06), t + i * .22, .13)
    def ding(t):
        for j, m in enumerate((84, 91)): s.bell(m, t + j * .07, .32, 1.1)
        s.put(s.noise(.08, 3000, 12000) * np.exp(-x(.08) / .02), t, .3)
    def chalk(t, L):
        y = x(L); s.put(s.noise(L, 2500, 6500) * (np.sin(2 * np.pi * 9 * y) ** 2) * np.minimum(1, (L - y) / .05), t, .14)
    def fanfare(t):
        for j, m in enumerate((72, 76, 79, 84, 88)): s.bell(m, t + j * .08, .3, 1.2)
    return locals()


# ------------------------------------------------------------------ 1. every golf excuse ever
def excuses():
    H, E, D = [2.0, 4.8, 7.6, 10.4, 13.2], 17.0, 19.6
    say = ["The sun was<br>in my eyes.", "The wind<br>took it.", "I was<br>laying up.", "Practice<br>swing.", "Never<br>in doubt."]
    limp = f'<path d="M0,0 V-300" stroke="#121212" stroke-width="15"/><path d="M0,0 V-300" stroke="#fff" stroke-width="7"/><path id="flagc" fill="#e2452f" {INK}/>'
    scene = (f'<g>{inner(bh.sky_svg())}<g transform="translate(-60,0)">{inner(bh.hills_svg())}</g><g transform="translate(-120,0)">{inner(bh.trees_svg())}</g>{inner(bh.fairway_svg())}</g>'
             f'<ellipse cx="850" cy="1190" rx="190" ry="44" fill="#9be08a" {INK}/><ellipse cx="850" cy="1190" rx="24" ry="9" fill="#121212"/><g transform="translate(850,1190)">{limp}</g>')
    storm = ('<rect width="1080" height="1920" fill="#26344a" opacity=".45"/><g fill="#5b6879" stroke="#121212" stroke-width="7">'
             + "".join(f'<path d="M{x},{y} c-70,0 -90,-90 -10,-110 c10,-80 150,-90 180,-20 c70,-40 150,20 120,80 c30,40 -10,60 -40,50Z"/>' for x, y in ((90, 330), (430, 270), (760, 350))) + '</g><g id="rain"></g>')
    body = svg(f'<defs>{rig.art()}</defs><g id="bg">{scene}</g><ellipse cx="350" cy="1642" rx="180" ry="24" fill="#000" opacity=".22"/><g id="leaves"></g>'
               f'<g id="man">{rig.legs()}{faces()}{rig.swing_parts()}</g><g id="drops"></g><path id="turf" d="M-34,8 C-30,-22 28,-26 36,4 C20,24 -18,26 -34,8Z" fill="#7a4a2a" {INK}/>'
               f'<g id="ball"><circle r="24" fill="#fff" {INK}/><circle cx="-6" cy="-6" r="3" fill="#c9d2cd"/><circle cx="7" cy="2" r="3" fill="#c9d2cd"/></g><g id="storm">{storm}</g><g id="bits"></g>')
    body += '<div class="cap ink" id="hook" style="top:300px">Every golf<br>excuse ever</div>' + "".join(
        f'<div class="tag" id="n{i}" style="top:262px"><b>{"The one good shot" if i == 4 else f"Excuse No. {i + 1}"}</b></div><div class="say" id="q{i}" style="top:400px"><span>{s}</span></div>' for i, s in enumerate(say)) + '<div id="flash"></div>'
    js = JS + confetti() + f"""const H={json.dumps(H)},E={E},FX=350,FY=1635,S=.8,OX=FX+65*S,OY=FY+45*S;
const drops=[...Array(26)].map(()=>({{e:add('drops','ellipse',{{rx:10,ry:15,fill:'#bfe6ff',stroke:'#121212','stroke-width':4}}),vx:-rnd()*520+60,vy:-500-rnd()*700}})),
 leaves=[...Array(18)].map(()=>({{e:add('leaves','path',{{d:'M-20,0 C-8,-18 12,-18 22,0 C12,16 -8,16 -20,0Z',fill:'#2f8a4a',stroke:'#121212','stroke-width':4}}),vx:rnd()*420-210,vy:-rnd()*380,r:rnd()*700-350}})),
 rn=[...Array(90)].map(()=>({{e:add('rain','path',{{d:'M0,0 L-14,52',stroke:'#cfe6ff','stroke-width':6,'stroke-linecap':'round'}}),x:rnd()*1150,y:rnd()*1950}}));
const arc=(x0,y0,x1,y1,h,p)=>[mix(x0,x1,p),mix(y0,y1,p)-h*4*p*(1-p)];
function draw(t){{let k=-1;while(k<4&&t>=H[k+1])k++;const u=k<0?-1:t-H[k],nx=k<4?H[k+1]-t:99,miss=k==3||nx<.7&&k==2;let q=0;
 if(nx<.13)q=-1+Math.pow(1-nx/.13,1.5);else if(nx<.65)q=-ez((.65-nx)/.42);else if(k>=0)q=u<.26?1-Math.pow(1-u/.26,2):(k==4?1:1-ez((u-1.45)/.4));
 const scn=nx<.85?k+1:k,cut=k<4&&nx<.85&&nx>.73;swing(q);const sad=k>=0&&k<4&&u>.55&&nx>.85;mood(sad);
 const win=k==4&&u>2.0,hop=win?Math.abs(Math.sin(u*8))*36:0;tf('man',`translate(${{FX}},${{FY-hop}}) scale(${{S}})`);tf('head',`rotate(${{sad?2.5:.8*Math.sin(t*5)}} 0 -180)`);
 op('storm',scn==0||t<.01&&0?1:0);rn.forEach(r=>tr(r.e,`translate(${{r.x-(t*260%60)}},${{(r.y+t*1900)%1980-40}})`));
 // the flag hangs dead still for the "wind" shot, and moves for the others
 const w=scn==1?0:1;$('flagc').setAttribute('d',w?`M6,-296 C50,${{-310+8*Math.sin(t*9)}} 90,${{-284+8*Math.sin(t*9-1.4)}} 132,-292 L128,-222 C90,${{-214+8*Math.sin(t*9-1.4)}} 50,${{-240+8*Math.sin(t*9)}} 6,-226Z`:'M6,-296 C26,-292 34,-280 36,-250 C38,-220 32,-190 24,-172 C18,-190 12,-206 6,-222Z');
 let b=[OX,OY],r=0,on=1,sc=1;
 if(k==0&&nx>.85){{const p=u/.75;b=arc(OX,OY,1120,1330,420,cl(p));on=p<1?1:0}}
 if(k==1&&nx>.85){{const p=u/.45;if(p<1){{b=arc(OX,OY,160,1060,60,p)}}else{{const v=(u-.45)/.75;b=arc(160,1060,205,1560,60,cl(v));if(v>1)b[1]-=30*Math.abs(Math.sin((v-1)*5))*Math.max(0,2-v)}}sc=.8}}
 if(k==2&&nx>.85){{const p=ez(u/1.1);b=[OX+150*p,OY];r=p*500}}
 if(k==4){{const a=u/.6,c=(u-.6)/.55,d=(u-1.15)/.35;b=a<1?arc(OX,OY,1090,1420,300,a):c<1?arc(1090,1420,858,960,120,c):[854,mix(960,1192,cl(d)*cl(d))];sc=mix(1,.75,cl(u/1.1));on=d<1?1:0}}
 tf('ball',`translate(${{b[0]}},${{b[1]}}) rotate(${{r}}) scale(${{sc}})`);op('ball',on);
 const s=k==0?u-.75:-1;drops.forEach(d=>{{d.e.setAttribute('opacity',s>0&&s<1?1:0);tr(d.e,`translate(${{1060+d.vx*s}},${{1330+d.vy*s+1500*s*s}})`)}});
 const l=k==1?u-.45:-1;leaves.forEach(d=>{{d.e.setAttribute('opacity',l>0&&l<1.4?1:0);tr(d.e,`translate(${{160+d.vx*l}},${{1060+d.vy*l+520*l*l}}) rotate(${{d.r*l}})`)}});
 const g=k==2?u:-1;op('turf',g>0&&g<1.9?1:0);{{const p=cl(g/.7),a=arc(OX,OY,960,1500,420,p);tf('turf',`translate(${{a[0]}},${{a[1]}}) rotate(${{p*620}}) scale(1.5)`)}}
 $('hook').style.opacity=t<H[0]-.1?1:0;$('hook').style.transform=`scale(${{1+.02*Math.sin(t*6)}})`;
 for(let i=0;i<5;i++){{const v=t-H[i],a=i==4?1.75:.6,e=i<4?H[i+1]-.85:E;pop('n'+i,v>(i==4?1.75:-.02)&&t<e,v-(i==4?1.75:-.02));pop('q'+i,v>a&&t<e,v-a)}}
 $('flash').style.opacity=cut?1-(.85-nx)/.12:0;rain(k==4?u-1.6:-1);
 const sh=u>=0&&u<.2&&k!=3?(1-u/.2)*12:0;tf('bg',`translate(540,960) scale(1.03) translate(${{-540+sh*Math.sin(t*90)}},${{-960+sh*Math.cos(t*80)}})`);ending(t,E)}}
""" + rig.SWING_JS
    s = kit.Synth(D); f = fx(s); s.groove(0, E, .2); s.groove(E, D - .6, .2, (48, 43))
    y = s.x(2.6 + 1.3); s.put(s.noise(3.9, 1500, 9000) * np.minimum(1, (3.9 - y) / .1), 0, .035)
    for i, t in enumerate(H):
        f["swing"](t)
        if i != 3: f["hit"](t, .35 if i == 2 else .6)
        if i < 4: f["sad"](t + .62)
    f["splash"](H[0] + .75); f["thud"](H[1] + .45); f["thud"](H[2] + .02, .5); f["hit"](H[4] + .6, .7); f["hit"](H[4] + 1.15, .5)
    f["thud"](H[4] + 1.5, .4); f["fanfare"](H[4] + 1.6); f["fanfare"](E)
    return body, js, "No excuses.", D, s


# ------------------------------------------------------------------ 2. golfer math
def golfer_math():
    E, D = 14.9, 17.6
    B = [3.5, 6.7] + [9.0 + .2 * i for i in range(7)] + [11.0]                    # when each driver box lands
    paper = "".join(f'<path d="M{x},0 V1500" stroke="#2c4a70" stroke-width="34" opacity=".4"/>' for x in range(30, 1100, 108))
    planks = "".join(f'<path d="M0,{y} H1080" stroke="#7a4e2e" stroke-width="5"/>' for y in (1660, 1740, 1840))
    room = (f'<rect width="1080" height="1600" fill="#35577f"/>{paper}<rect y="1560" width="1080" height="360" fill="#a87043"/>{planks}<rect y="1542" width="1080" height="28" fill="#f4ead6" {INK}/>'
            f'<rect x="60" y="210" width="960" height="700" rx="18" fill="#b5763a" {INK}/><rect x="92" y="242" width="896" height="636" rx="8" fill="#1f4a3a" {INK}/>'
            f'<path d="M150,800 C400,770 700,830 930,790 M180,330 C420,300 640,350 900,320" stroke="#2c5c49" stroke-width="40" stroke-linecap="round" fill="none"/><rect x="92" y="872" width="896" height="24" fill="#8d5a2c" {INK}/><rect x="760" y="856" width="80" height="18" rx="6" fill="#fff" {INK}/>')
    box = (f'<rect x="-215" y="-78" width="430" height="78" rx="8" fill="#0f3b2a" {INK}/><path d="M-215,-22 H215" stroke="#ffd84a" stroke-width="12"/><text x="-10" y="-34" text-anchor="middle" style="font:900 40px A" fill="#fff">NEW DRIVER</text>'
           f'<g transform="translate(168,-52) rotate(9)"><path d="M-34,-20 H34 V22 H-34Z" fill="#e2452f" {INK}/><text y="13" text-anchor="middle" style="font:900 32px A" fill="#fff">½</text></g>')
    boxes = "".join(f'<g id="b{i}">{box}</g>' for i in range(10))
    body = svg(f'<defs>{rig.art()}</defs><g id="bg">{room}</g><ellipse cx="300" cy="1722" rx="180" ry="24" fill="#000" opacity=".25"/>'
               f'<g id="man">{rig.legs()}<g id="larm">{rig.left_arm()}</g>{hang}{faces()}</g>{boxes}<g id="moth"><path d="M0,0 C-40,-44 -60,-10 -8,4 C-50,14 -36,44 0,10 C36,44 50,14 8,4 C60,-10 40,-44 0,0Z" fill="#c9b48a" {INK}/></g>')
    L = [("w0", 330, 104, "Golfer math", 0, 1.7, "#fff"), ("w1", 290, 82, "Driver: $400", 1.8, 5.0, "#fff"), ("w2", 430, 82, "On sale: $200", 2.55, 5.0, "#fff"), ("w3", 620, 104, "I made $200!", 3.5, 5.0, "#ffd84a"),
         ("w4", 330, 92, "So I buy 2...", 5.15, 7.6, "#fff"), ("w5", 560, 104, "I made $400!", 6.7, 7.6, "#ffd84a"), ("w6", 330, 92, "So I buy 10...", 7.75, 11.0, "#fff"), ("w7", 540, 104, "I made $2,000!", 9.0, 11.0, "#ffd84a"),
         ("w8", 330, 92, "Bank account:", 11.6, E, "#fff"), ("w9", 500, 190, "$0", 12.5, E, "#ff9b8a")]
    body += "".join(f'<div id="{i}" class="w" style="top:{y}px;font-size:{z}px;color:{c}">{s}</div>' for i, y, z, s, _, _, c in L)
    body += '<div class="w" id="w10" style="top:470px;font-size:58px;color:#cfe3d6;font-weight:700">how it works in our heads</div><div class="say" id="q0" style="top:735px"><span style="font-size:74px">Golf is hard.<br>Math is harder.</span></div>'
    js = JS + f"""const B={json.dumps(B)},E={E},FX=300,FY=1715,S=.8,W={json.dumps([[i, a, b] for i, _, _, _, a, b, _ in L] + [["w10", .5, 1.7]])};
const pos=B.map((_,i)=>i<9?[815+(i%2?14:-10),1790-i*82]:[FX+12,FY-742*S]);
function draw(t){{const L=B[9],bonk=t-L,sad=bonk>0;mood(sad);
 for(const[i,a,b]of W){{const e=$(i),p=cl((t-a)/.45);e.style.opacity=(a==0||t>a)&&t<b?1:0;e.style.clipPath=`inset(-20% ${{a==0?0:100*(1-p)}}% -20% 0)`}}
 let sq=0;B.forEach((h,i)=>{{const u=t-h,p=cl(1+u/.28),y=u<0?mix(-200,pos[i][1],p*p):pos[i][1]-(u<.3?26*Math.sin(u/.3*Math.PI)*(1-u/.3):0);
  let x=pos[i][0],r=(i%2?1.2:-1);if(i==9&&u>0)r=5*Math.exp(-u*3)*Math.sin(u*22)-4;op('b'+i,u>-.28?1:0);if(u>0&&u<.16)sq=1-u/.16;tf('b'+i,`translate(${{x}},${{y+(i==9&&u>0&&u<.25?30*Math.sin(u/.25*Math.PI):0)}}) rotate(${{r}})`)}});
 const j=bonk>0&&bonk<.3?1-.13*Math.sin(bonk/.3*Math.PI):1,cheer=[[3.5,4.9],[6.7,7.6],[9,10.7]].some(([a,b])=>t>a&&t<b),hop=cheer?Math.abs(Math.sin(t*9))*46:0;
 tf('man',`translate(${{FX}},${{FY-hop}}) scale(${{S*(2-j)}},${{S*j}})`);tf('head',`rotate(${{sad?0:2*Math.sin(t*5)}} 0 -180)`);
 tf('larm',`translate({SL[0]},{SL[1]}) rotate(${{sad?mix(0,{rig.L_DOWN},ez(bonk/.4)):cheer?16*Math.sin(t*15):6*Math.sin(t*8)}})`);
 const m=t-12.7;op('moth',m>0&&t<E?1:0);tf('moth',`translate(${{620+m*110+40*Math.sin(m*5)}},${{800-m*150+34*Math.sin(m*8)}}) scale(${{1.2*(.35+.65*Math.abs(Math.sin(m*16)))}},1.2)`);
 pop('q0',0,0);tf('bg',`translate(540,960) scale(1.02) translate(${{-540+sq*9*Math.sin(t*90)}},${{-960+sq*14}})`);ending(t,E)}}"""
    s = kit.Synth(D); f = fx(s); s.groove(0, B[9] - .02, .2); s.groove(E, D - .6, .2, (48, 43))
    for i, *_, a, b, c in L:
        if a: f["chalk"](a, .4)
    for i, t in enumerate(B): f["thud"](t, .6)
    for t in (3.5, 6.7, 9.0, 9.4, 9.8, 10.2): f["ding"](t + .05)
    f["hit"](B[9], .5); f["sad"](B[9] + .35); f["sad"](12.55); f["fanfare"](E)
    return body, js, "Real math: they're on sale.", D, s


# ------------------------------------------------------------------ 3. golf gifts: what people give, what golfers want
MUG = (f'<path d="M150,-90 C260,-110 260,90 140,80" fill="none" stroke="#121212" stroke-width="58"/><path d="M150,-90 C260,-110 260,90 140,80" fill="none" stroke="#fff" stroke-width="38"/><path d="M-170,-170 H170 V150 C170,190 140,200 110,200 H-110 C-140,200 -170,190 -170,150Z" fill="#fff" {INK}/>'
       '<g text-anchor="middle" fill="#c8372d"><text y="-60" style="font:900 62px A">World\'s</text><text y="10" style="font:900 62px A">Okayest</text><text y="80" style="font:900 62px A">Golfer</text></g>')
SOCK = lambda x: (f'<g transform="translate({x},0)"><path d="M-70,-220 H70 V60 C70,90 110,110 170,120 C220,130 220,200 170,205 H-10 C-60,205 -76,170 -74,120Z" fill="#6db84a" {INK}/><path d="M-76,-226 H76 V-170 H-76Z" fill="#fff" {INK}/>'
                  + "".join(f'<circle cx="{a}" cy="{b}" r="21" fill="#fff" {INK}/>' for a, b in ((-28, -120), (32, -70), (-30, -14), (26, 50), (-26, 116), (70, 160), (140, 166))) + '</g>')
BALL = (f'<circle r="190" fill="#e9e4d2" {INK}/>' + "".join(f'<circle cx="{x}" cy="{y}" r="11" fill="#c9c2a8"/>' for x, y in ((-90, -90), (-30, -110), (40, -100), (-120, -30), (110, -40), (-60, 100), (30, 120), (100, 70), (-110, 50)))
        + '<path d="M-180,40 C-120,10 -60,90 0,60 C60,30 110,120 178,60 C150,160 80,190 0,190 C-90,190 -160,130 -180,40Z" fill="#7a4a2a" opacity=".85"/><path d="M60,-150 C100,-130 90,-90 130,-80" stroke="#121212" stroke-width="9" fill="none"/><text y="0" text-anchor="middle" style="font:900 58px A" fill="#3a5bbf">RANGE</text>')
GIFTS = [(MUG, "A mug."), (SOCK(-120) + SOCK(120), "Novelty socks."), (BALL, "One used ball.")]


def gifts(deals):
    import html
    from make_nap import money
    date = deals[0]["date"]; T, G, W = [2.0, 6.6, 11.2], 1.7, 2.9; E, D = 15.8, 18.6
    body = svg(f'<defs>{rig.art()}<clipPath id="win"><rect x="98" y="628" width="274" height="304"/></clipPath></defs><g id="bg">{kit.mb.room()}</g><ellipse cx="330" cy="1642" rx="170" ry="24" fill="#000" opacity=".28"/>'
               f'<g id="man">{rig.legs()}<g id="larm">{rig.left_arm()}</g>{hang}{faces()}</g>' + "".join(f'<g id="g{i}">{a}</g>' for i, (a, _) in enumerate(GIFTS)) + '<g id="bits"></g>')
    body += '<div class="cap ink" id="hook" style="top:270px;font-size:116px">Golf gifts:<br>what you give<br>vs. what<br>golfers want</div>'
    for i, ((_, name), d) in enumerate(zip(GIFTS, deals)):
        body += (f'<div class="tag no" id="n{i}" style="top:236px"><b>What you give</b></div><div class="cap ink" id="q{i}" style="top:870px;font-size:96px">{name}</div>'
                 f'<div class="card" id="k{i}"><div class="lab">What golfers want</div><div class="off">{round(100 * (1 - d["now"] / d["was"]))}% Off</div><div class="nm">{html.escape(d["name"])}</div>'
                 f'<div class="pr"><b>{money(d["now"])}</b><s>{money(d["was"])}</s></div><div class="st">at {html.escape(d["store"])}</div></div>')
    body += f'<div id="flash"></div><div class="foot">Prices listed {date}; check the store. #ad</div>'
    js = JS + confetti(60) + f"""const T={json.dumps(T)},G={G},E={E},FX=330,FY=1635,S=.8;
const snow=[...Array(40)].map(()=>({{e:add('snow','circle',{{fill:'#fff',r:2+rnd()*4}}),x:98+rnd()*274,y:rnd()*304,v:40+rnd()*50}}));
function draw(t){{let k=-1;while(k<2&&t>=T[k+1])k++;const u=k<0?-1:t-T[k],w=u-G,sad=k>=0&&w<0&&u>.35;mood(sad);
 const hop=w>0?Math.abs(Math.sin(w*8))*34*cl(3-w):0;tf('man',`translate(${{FX}},${{FY-hop}}) scale(${{S}})`);tf('head',`rotate(${{sad?2.5:1.5*Math.sin(t*5)}} 0 -180)`);
 tf('larm',`translate({SL[0]},{SL[1]}) rotate(${{sad?mix(0,{rig.L_DOWN},ez((u-.35)/.3)):w>0||k<0||u<.35?13*Math.sin(t*13):0}})`);
 for(let i=0;i<3;i++){{const v=t-T[i],x=v-G,on=v>0&&x<.25;pop('n'+i,v>0&&x<0,v);pop('q'+i,v>.35&&x<0,v-.35);
  op('g'+i,on?1:0);const p=back(v/.3),f=cl(x/.25);tf('g'+i,`translate(${{540+f*900}},${{600-f*500}}) rotate(${{4*Math.sin(t*4)+f*260}}) scale(${{Math.max(.001,p*1.05)}})`);
  const e=$('k'+i),s=back(x/.28);e.style.opacity=x>0&&t<(i<2?T[i+1]:E)?1:0;e.style.transform=`scale(${{.3+.7*s}}) rotate(${{(1-cl(x/.28))*-8}}deg)`}}
 snow.forEach(s=>{{s.e.setAttribute('cx',s.x+8*Math.sin(t+s.x));s.e.setAttribute('cy',628+(s.y+s.v*t)%304)}});document.querySelectorAll('.bulb').forEach((b,i)=>b.setAttribute('opacity',(Math.floor(t*2.2)+i)%2?1:.35));
 $('hook').style.opacity=t<T[0]?1:0;$('hook').style.transform=`scale(${{1+.02*Math.sin(t*6)}})`;$('flash').style.opacity=w>0&&w<.12?.7*(1-w/.12):0;rain(k==2?w-.1:-1);ending(t,E)}}"""
    s = kit.Synth(D); f = fx(s); s.groove(0, E, .2); s.groove(E, D - .6, .2, (48, 43))
    for t in T:
        f["thud"](t + .02, .4); f["sad"](t + .4); f["swing"](t + G + .1); f["ding"](t + G + .05)
    f["fanfare"](T[2] + G + .1); f["fanfare"](E)
    return body, js, "Give them what they want.", D, s


# ------------------------------------------------------------------ 4. Christmas morning: one little swing indoors
def christmas():
    A, HIT, T3, E, D = 4.3, 6.8, 10.6, 14.0, 16.8
    PTS = [(395, 1671, 0), (880, 728, .38), (235, 790, .8), (930, 1130, 1.2), (330, 1190, 1.6), (560, 1660, 2.0)]   # ball path and the time of each bounce
    r = kit.mb.room(); i = r.index('<rect x="850" y="1335"'); j = r.index('<path d="M880,672'); k = r.index('/>', j) + 2
    star = r[j:k]; r = r[:i] + '<g id="tree">' + r[i:j] + f'<g id="star">{star}</g></g>' + r[k:]
    crack = ('<g id="crack"><path d="M235,790 L150,650 M235,790 L330,640 M235,790 L372,820 M235,790 L300,932 M235,790 L160,930 M235,790 L98,800 M190,716 L278,722 L312,808 L262,858 L196,860 L166,794Z" fill="none" stroke="#dff1ff" stroke-width="8"/>'
             '<path d="M200,762 L240,748 L272,776 L264,822 L222,834 L196,806Z" fill="#0b1530" stroke="#dff1ff" stroke-width="6"/></g>')
    burst = lambda i: f'<path id="p{i}" d="M0,-120 L26,-46 L96,-84 L56,-16 L124,14 L48,34 L62,108 L0,58 L-62,108 L-48,34 L-124,14 L-56,-16 L-96,-84 L-26,-46Z" fill="#fff36b" {INK}/>'
    body = svg(f'<defs>{rig.art()}<clipPath id="win"><rect x="98" y="628" width="274" height="304"/></clipPath></defs><g id="bg">{r}{crack}</g><ellipse cx="330" cy="1642" rx="170" ry="24" fill="#000" opacity=".28"/>'
               f'<g id="man">{rig.legs()}{faces()}{rig.swing_parts()}</g><g id="bits"></g><g id="fs">{star}</g>{"".join(burst(i) for i in range(1, 5))}'
               f'<g id="ball"><circle r="24" fill="#fff" {INK}/><circle cx="-6" cy="-6" r="3" fill="#c9d2cd"/><circle cx="7" cy="2" r="3" fill="#c9d2cd"/></g>')
    body += '<div class="cap ink" id="hook" style="top:220px;font-size:116px">Golfers on<br>Christmas<br>morning</div>'
    body += "".join(f'<div class="tag" id="n{i}" style="top:236px"><b>{t}</b></div>' for i, t in enumerate(("7:01 AM", "7:02 AM", "7:03 AM")))
    body += "".join(f'<div class="say" id="q{i}" style="top:{y}px"><span>{t}</span></div>' for i, (t, y) in enumerate((("New golf<br>balls!", 660), ("One little<br>swing.", 660), ("Santa<br>did it.", 660))))
    js = JS + f"""const P={json.dumps(PTS)},A={A},HIT={HIT},T3={T3},E={E},FX=330,FY=1635,S=.8;
const snow=[...Array(40)].map(()=>({{e:add('snow','circle',{{fill:'#fff',r:2+rnd()*4}}),x:98+rnd()*274,y:rnd()*304,v:40+rnd()*50}})),
 gust=[...Array(60)].map(()=>({{e:add('bits','circle',{{fill:'#fff',r:5+rnd()*8,stroke:'#9db4c8','stroke-width':2}}),d:rnd()*1.6,vx:240+rnd()*420,vy:-60+rnd()*160,L:1.6}}));
function draw(t){{const u=t-HIT;let q=0;if(u<0&&u>-.13)q=-1+Math.pow(1+u/.13,1.5);else if(u<=-.13&&u>-.75)q=-ez((u+.75)/.45);else if(u>=0)q=u<.26?1-Math.pow(1-u/.26,2):1-ez((u-1.7)/.35);
 swing(q);const sad=u>1.55&&t<T3+.5;mood(sad);const cheer=t>2.2&&t<A-.3||t>T3+.6,hop=cheer?Math.abs(Math.sin(t*8))*30:0,b=u-1.6,sq=b>0&&b<.3?1-.13*Math.sin(b/.3*Math.PI):1;
 tf('man',`translate(${{FX}},${{FY-hop}}) scale(${{S*(2-sq)}},${{S*sq}})`);tf('head',`rotate(${{sad?2.5:1.2*Math.sin(t*5)}} 0 -180)`);
 let x=P[0][0],y=P[0][1];if(u>=0){{let i=0;while(i<P.length-2&&u>=P[i+1][2])i++;const a=P[i],c=P[i+1],v=(u-a[2])/(c[2]-a[2]),p=cl(v);x=mix(a[0],c[0],p);y=mix(a[1],c[1],p)-(i==4?180:30)*4*p*(1-p);if(v>1&&i==4){{x+=60*(1-Math.exp(-(v-1)*1.2))}}}}
 op('ball',t>2.2?1:0);tf('ball',`translate(${{x}},${{y}}) rotate(${{u>0?Math.min(u,2.2)*900:0}}) scale(${{t<2.6?back((t-2.2)/.3):1}})`);
 for(let i=1;i<5;i++){{const v=u-P[i][2];op('p'+i,v>=0&&v<.2?1:0);tf('p'+i,`translate(${{P[i][0]}},${{P[i][1]}}) scale(${{.6+v*3}}) rotate(${{i*20}})`)}}
 const f=u-P[1][2];op('star',f>0?0:1);op('fs',f>0?1:0);{{const p=cl(f/1.1),X=mix(880,690,p),Y=mix(728,1660,p*p)-260*p*(1-p);tf('fs',`translate(${{X}},${{Y}}) rotate(${{p*-380}}) translate(-880,-728)`)}}
 op('crack',u>P[2][2]?1:0);const g=u-P[2][2];gust.forEach(s=>{{const w=g-s.d,m=w%s.L;s.e.setAttribute('opacity',w>0&&t<E?1-m/s.L:0);tr(s.e,`translate(${{235+s.vx*m}},${{790+s.vy*m+170*m*m}})`)}});
 const h=u-P[3][2],fall=cl((h-.7)/.75),wob=h>0&&h<.7?5*Math.sin(h*16)*(1-h):0,land=h-1.45,bo=land>0?-5*Math.exp(-land*4)*Math.abs(Math.sin(land*10)):0;tf('tree',`rotate(${{wob-66*fall*fall-bo}} 880 1420)`);
 snow.forEach(s=>{{s.e.setAttribute('cx',s.x+8*Math.sin(t+s.x));s.e.setAttribute('cy',628+(s.y+s.v*t)%304)}});document.querySelectorAll('.bulb').forEach((b,i)=>b.setAttribute('opacity',land>0?(land<.5&&Math.floor(t*20+i)%2?1:.25):(Math.floor(t*2.2)+i)%2?1:.35));
 $('hook').style.opacity=t<2.1?1:0;$('hook').style.transform=`scale(${{1+.02*Math.sin(t*6)}})`;
 pop('n0',t>2.2&&t<A,t-2.2);pop('n1',t>A&&t<T3,t-A);pop('n2',t>T3&&t<E,t-T3);pop('q0',t>2.6&&t<A,t-2.6);pop('q1',t>A+.3&&t<HIT-.5,t-A-.3);pop('q2',t>T3+.6&&t<E,t-T3-.6);
 let sh=0;for(const v of[u,u-P[1][2],u-P[2][2],u-P[3][2],u-P[4][2],land])if(v>0&&v<.2)sh=(1-v/.2)*(v==land?26:14);tf('bg',`translate(540,960) scale(1.03) translate(${{-540+sh*Math.sin(t*90)}},${{-960+sh*Math.cos(t*80)}})`);ending(t,E)}}
""" + rig.SWING_JS
    s = kit.Synth(D); f = fx(s); x = s.x
    s.groove(0, HIT - .7, .2); s.groove(T3 + .6, E, .2); s.groove(E, D - .6, .2, (48, 43)); f["ding"](2.25); f["swing"](HIT); f["hit"](HIT)
    b = [HIT + p[2] for p in PTS]; f["ding"](b[1]); f["hit"](b[2], .5); f["thud"](b[3], .4); f["hit"](b[4], .6); f["sad"](b[4] + .15); f["thud"](b[5], .3)
    y = x(.8); s.put(s.noise(.8, 3500, 14000) * np.exp(-y / .16), b[2], .5)                                             # glass
    for i, m in enumerate((96, 101, 93, 98)): s.bell(m, b[2] + .05 + i * .06, .14, .5)
    land = b[3] + 1.45; f["thud"](land, .9); y = x(.9); s.put(s.noise(.9, 400, 6000) * np.exp(-y / .2), land, .4)          # tree
    f["fanfare"](T3 + .65); f["fanfare"](E)
    return body, js, "Merry Christmas, golfers.", D, s


def build(name, out, post=None):
    rig.dress(post); body, js, line, dur, s = {"excuses": excuses, "math": golfer_math, "christmas": christmas, "gifts": lambda: gifts(json.loads((out / "deals.json").read_text()))}[name]()
    css = CSS + '.w{position:absolute;left:130px;right:130px;text-align:center;font-family:A;font-weight:900;line-height:1.05;white-space:nowrap;opacity:0}' + CARD
    out.mkdir(parents=True, exist_ok=True); s.save(out / "audio.wav")
    for f, yt in (("page.html", 0), ("page-yt.html", 1)):
        (out / f).write_text(kit.shell(css, body + end_card(line, yt), js))
    print(dur)


if __name__ == "__main__":
    build(sys.argv[1], pathlib.Path(sys.argv[2]), *sys.argv[3:4])
