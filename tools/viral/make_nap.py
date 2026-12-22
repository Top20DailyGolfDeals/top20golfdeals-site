"""Winter skit: Hi-Vis naps on the couch while it snows, and dreams of warm golf where every ball he hits turns into a top deal.

Usage: python3 tools/viral/make_nap.py deals.json OUT_DIR [POST_DATE]     then: node tools/viral/film.js OUT_DIR/page.html OUT_DIR/out.mp4 DURATION
Deals: the No. 1 deal in Bags, Clubs, Shoes and Clothing, smallest discount first. Also writes OUT_DIR/deals.json for check_prices.py.
"""
import datetime, html, json, math, pathlib, sys
import kit
from make_gimme import inner
bh, rig, INK, np = kit.bh, kit.rig, kit.INK, kit.np
LISTS = {"bags": "Bags", "clubs": "Clubs", "shoes": "Shoes", "apparel": "Clothing"}
T_PUFF, T_ZOOM, HITS, T_OUT, T_POP, T_END, DUR = 2.9, 4.9, [6.4, 8.9, 11.4, 13.9], 17.0, 17.9, 20.3, 23.0
off = lambda d: 1 - d["now"] / d["was"]
money = lambda v: f"${v:,.2f}".replace(".00", "")


def cloud(w=1080, h=1920, m=112, r=86):
    """Scalloped outline just inside a w by h frame."""
    pts = []
    for (x0, y0), (x1, y1) in zip(((m, m), (w - m, m), (w - m, h - m), (m, h - m)), ((w - m, m), (w - m, h - m), (m, h - m), (m, m))):
        n = round(math.hypot(x1 - x0, y1 - y0) / 185)
        pts += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
    d = f"M{pts[0][0]:.0f},{pts[0][1]:.0f}"
    for i in range(len(pts)):
        x, y = pts[(i + 1) % len(pts)]
        rr = r + (0, 14, 6)[i % 3]
        d += f" A{rr + 12},{rr} 0 0 1 {x:.0f},{y:.0f}"
    return d + "Z"


def room():
    paper = "".join(f'<path d="M{x},0 V1500" stroke="#2c4a70" stroke-width="34" opacity=".4"/>' for x in range(30, 1100, 108))
    planks = "".join(f'<path d="M0,{y} H1080" stroke="#7a4e2e" stroke-width="5"/>' for y in (1660, 1740, 1840))
    pines = "".join(f'<g transform="translate({x},{y}) scale({s})"><g class="pine"><path d="M-12,0 V-40 H12 V0Z" fill="#5b3a22"/><path d="M0,-250 L62,-130 H34 L86,-30 H-86 L-34,-130 H-62Z" fill="#2f6650" {INK}/>'
                    f'<path d="M0,-250 L30,-192 C10,-180 -12,-200 -30,-192Z M-34,-130 C-10,-112 14,-140 34,-130 L48,-104 C16,-90 -20,-112 -48,-104Z" fill="#fff"/></g></g>' for x, y, s in ((215, 945, .95), (860, 950, 1.1), (690, 930, .6)))
    window = (f'<rect x="90" y="430" width="900" height="590" rx="12" fill="#f4ead6" {INK}/><clipPath id="win"><rect x="124" y="464" width="832" height="522"/></clipPath>'
              f'<g clip-path="url(#win)"><rect x="124" y="464" width="832" height="522" fill="#8ea3b8"/><g id="clouds" fill="#6f8399"><ellipse cx="260" cy="500" rx="220" ry="70"/><ellipse cx="620" cy="480" rx="260" ry="80"/><ellipse cx="930" cy="510" rx="200" ry="66"/></g>'
              f'<path d="M100,900 C300,850 480,930 700,880 C840,850 920,890 980,870 V1000 H100Z" fill="#dfe8f0" {INK}/>{pines}'
              f'<g transform="translate(470,905)"><path d="M0,60 V-190" stroke="#121212" stroke-width="13"/><path d="M0,60 V-190" stroke="#fff" stroke-width="6"/><path id="wflag" d="" fill="#e2452f" {INK}/></g>'
              '<path d="M100,950 C340,910 560,975 980,930 V1000 H100Z" fill="#fff"/><g id="snow"></g></g>'
              f'<rect x="124" y="464" width="832" height="522" fill="none" {INK}/><path d="M540,464 V986" stroke="#121212" stroke-width="30"/><path d="M540,464 V986" stroke="#f4ead6" stroke-width="18"/>'
              '<path d="M124,986 C200,950 300,980 380,962 C450,948 500,976 526,986Z M554,986 C620,956 720,984 800,960 C880,944 930,968 956,986Z" fill="#fff"/>'
              f'<rect x="66" y="1006" width="948" height="34" rx="10" fill="#fff8ea" {INK}/>')
    couch = (f'<path d="M60,1160 C60,1100 110,1080 170,1080 H910 C970,1080 1020,1100 1020,1160 V1500 H60Z" fill="#b8503a" {INK}/><path d="M540,1086 V1420" stroke="#8d3a29" stroke-width="7"/>'
             f'<path d="M120,1690 V1750 M960,1690 V1750" stroke="#121212" stroke-width="40"/><path d="M120,1690 V1744 M960,1690 V1744" stroke="#7a4a2a" stroke-width="26"/>'
             f'<rect x="60" y="1470" width="960" height="225" rx="36" fill="#a34431" {INK}/><path d="M112,1480 H536 V1580 H112Z M544,1480 H968 V1580 H544Z" fill="#c95e46" {INK}/>')
    arms = (f'<path d="M-14,1330 C-14,1270 116,1270 116,1330 V1690 H-14Z" fill="#c95e46" {INK}/><path d="M964,1330 C964,1270 1094,1270 1094,1330 V1690 H964Z" fill="#c95e46" {INK}/>')
    pillow = f'<path d="M108,1300 C120,1262 180,1270 206,1280 C260,1262 290,1290 286,1330 C300,1390 296,1440 280,1478 C230,1492 160,1492 116,1478 C96,1420 96,1350 108,1300Z" fill="#fff8ea" {INK}/>'
    return (f'<rect width="1080" height="1600" fill="#35577f"/>{paper}<rect y="1590" width="1080" height="330" fill="#a87043"/>{planks}<rect y="1572" width="1080" height="28" fill="#f4ead6" {INK}/>{window}'
            f'<ellipse cx="540" cy="1790" rx="560" ry="70" fill="#1f6f55" stroke="#121212" stroke-width="7"/><ellipse cx="540" cy="1790" rx="490" ry="48" fill="none" stroke="#ffe9c4" stroke-width="7"/>'
            f'{couch}{pillow}'), arms


def palm(x, y, s, i):
    leaf = "".join(f'<path d="M0,0 C{70 * k},{-90 + a} {170 * k},{-60 + a} {215 * k},{40 + a} C{150 * k},{-6 + a} {80 * k},{-10 + a} 0,0Z" fill="{c}" {INK}/>' for k, a, c in ((1, 40, "#2f8a4a"), (-1, 40, "#2f8a4a"), (1, -30, "#3aa55a"), (-1, -30, "#3aa55a"), (.45, -90, "#46b768")))
    return (f'<g transform="translate({x},{y}) scale({s})"><path d="M-20,0 C-14,-160 0,-300 40,-430 L66,-424 C34,-290 24,-150 26,0Z" fill="#b5763a" {INK}/>'
            f'<g transform="translate(52,-428)"><g id="palm{i}">{leaf}<circle cx="-12" cy="16" r="17" fill="#7a4a2a" {INK}/><circle cx="18" cy="20" r="17" fill="#7a4a2a" {INK}/></g></g></g>')


def sun():
    rays = "".join(f'<path d="M0,-128 L16,-168 L-16,-168Z" fill="#ffd84a" {INK} transform="rotate({a})"/>' for a in range(0, 360, 30))
    return f'<g transform="translate(905,215)"><g id="rays">{rays}</g><circle r="104" fill="#ffd84a" {INK}/></g>'


def sleeper():
    """Him asleep, drawn upright; the page lays him on his back, head on the pillow. His driver is tucked in beside him."""
    lids = "".join(f'<g clip-path="url(#dj-e{i})"><rect x="{x - 80}" y="{y - 90}" width="160" height="180" fill="#fbd21c"/></g><ellipse cx="{x}" cy="{y}" rx="51" ry="65" transform="rotate(5 {x} {y})" fill="none" {rig.OUT} stroke-width="7"/>'
                   f'<path d="M{x - 48},{y + 14} C{x - 24},{y + 44} {x + 24},{y + 48} {x + 48},{y + 20}" fill="none" {rig.OUT} stroke-width="11"/>' for i, x, y in ((1, 583, 378), (2, 703, 398)))
    face = (f'<g transform="scale({rig.K}) translate({-rig.X0},{-rig.Y0})"><use href="#dj-body_blank"/>{lids}<path d="M590,546 C610,530 660,534 676,556 C670,592 604,588 590,546Z" fill="#7c1d1d" {rig.OUT} stroke-width="10"/></g>')
    rig_hat = ""
    if rig.HAT == "santa":
        rig_hat = f'<g transform="scale({rig.K}) translate({-rig.X0},{-rig.Y0})">{rig.santa()}</g>'
    sl, sr = rig.SHOULDER_L, rig.SHOULDER_R
    return (f'{rig.legs()}<g transform="translate({sl[0]},{sl[1]}) rotate({rig.L_DOWN})">{rig.left_arm()}</g><g id="nhead"><g id="asleep">{face}{rig_hat}</g><g id="awake">{rig.body("flat")}</g></g>'
            f'<g transform="translate({sr[0]},{sr[1]}) rotate(42)">{rig.right_arm()}</g>')


def build(path, out, post=None):
    data = json.loads(pathlib.Path(path).read_text()); listed = datetime.date.fromisoformat(data["date"]); date = listed.strftime("%m/%d/%Y")
    rig.dress(post)
    ds = sorted(((n, max((d for d in data["lists"][k] if d.get("was")), key=off)) for k, n in LISTS.items()), key=lambda x: off(x[1])); N = len(ds)
    overall = max((d for v in data["lists"].values() for d in v if d.get("was")), key=off)
    cards = "".join(f'<div class="card{" top" if d is overall else ""}" id="k{i}"><div class="lab">{"No. 1 Overall" if d is overall else "Top Deal in " + n}</div><div class="off">{round(100 * off(d))}% Off</div><div class="nm">{html.escape(d["name"])}</div>'
                    f'<div class="pr"><b>{money(d["now"])}</b><s>{money(d["was"])}</s></div><div class="st">at {html.escape(d["store"])}</div></div>' for i, (n, d) in enumerate(ds))
    back, arms = room(); C = cloud()
    course = f'<g>{inner(bh.sky_svg())}{sun()}<g transform="translate(-60,0)">{inner(bh.hills_svg())}</g><g transform="translate(-120,0)">{inner(bh.trees_svg())}</g>{inner(bh.fairway_svg())}{palm(120, 1330, .95, 0)}{palm(905, 1350, 1.05, 1)}</g>'
    svg = lambda s: f'<svg class="full" viewBox="0 0 1080 1920" width="1080" height="1920">{s}</svg>'
    body = (svg(f'<defs>{rig.art()}</defs>{back}<g id="nap">{sleeper()}</g>{arms}<g id="zz" style="font:900 70px A;paint-order:stroke" fill="#fff" stroke="#121212" stroke-width="12" stroke-linejoin="round" text-anchor="middle"><text id="z0">Z</text><text id="z1">Z</text><text id="z2">Z</text></g>'
                f'<g fill="#fff" {INK}><ellipse id="p0" rx="26" ry="22"/><ellipse id="p1" rx="40" ry="33"/><ellipse id="p2" rx="58" ry="46"/></g>')
            + f'<div id="dream"><div id="clip" style="clip-path:path(\'{C}\')">{svg(course + f"""<ellipse cx="400" cy="1642" rx="170" ry="22" fill="#000" opacity=".22"/><g id="man">{rig.legs()}<g id="head">{rig.body()}</g>{rig.swing_parts()}</g><g id="ball"><circle r="26" fill="#fff" {INK}/></g>""")}'
              f'<div class="cap ink" id="warm">80 degrees.<br>No wind.</div>{cards}<div class="foot">Prices listed {date}; check the store. #ad</div></div>'
              + svg(f'<path d="{C}" fill="none" stroke="#121212" stroke-width="30"/><path d="{C}" fill="none" stroke="#fff" stroke-width="17"/>') + '</div>'
            + '<div class="cap ink" id="hook" style="top:225px;font-size:104px;white-space:nowrap">Winter golf season</div><div class="cap ink" id="still" style="top:200px">Still winter.</div><div id="flash"></div>'
            f'<div id="end"><img src="{kit.LOGO()}" style="width:330px;margin-top:200px"><div style="font:900 100px/1.04 A;margin-top:34px">The snow is real.<br>So are the deals.</div>'
            '<div style="display:inline-block;margin-top:40px;background:#db5538;border-radius:22px;padding:22px 34px;font:800 48px A">Link in Bio for All Today\'s Deals</div>'
            + svg(f'<g transform="translate(540,1800) scale(.92)">{rig.legs()}<g id="wave">{rig.left_arm()}</g><g transform="translate({rig.SHOULDER_R[0]},{rig.SHOULDER_R[1]})">{rig.right_arm()}</g>{rig.body()}</g>') + '</div>')
    css = """.cap{position:absolute;left:50px;right:50px;text-align:center;font:900 122px/1.03 A}#warm{top:560px}#flash{position:absolute;inset:0;background:#fff;opacity:0}
#dream{position:absolute;left:0;top:0;width:1080px;height:1920px;transform-origin:0 0;opacity:0}#clip{position:absolute;inset:0}
.card{position:absolute;left:130px;width:820px;top:270px;background:#fffdf2;border:10px solid #121212;border-radius:44px;color:#121212;text-align:center;padding:0 36px 30px;opacity:0;height:690px;display:flex;flex-direction:column;align-items:center;justify-content:space-between}
.card.top{background:#ffd84a}.lab{background:#0f3b2a;color:#fff;font:800 46px A;white-space:nowrap;padding:16px 36px;border-radius:0 0 26px 26px}.off{font:900 142px/1 A;color:#c8372d;white-space:nowrap}.nm{font:800 52px/1.1 A}
.pr b{font:900 96px/1 A}.pr s{font:600 54px A;color:#6a6a62;margin-left:26px}.card.top .pr s{color:#5b4a00}.st{font:700 42px A;color:#33423a}
.foot{position:absolute;left:0;right:0;bottom:146px;text-align:center;font:700 32px A;color:#fff;text-shadow:0 0 6px #0f3b2a,0 0 6px #0f3b2a}#end{position:absolute;inset:0;background:#0f3b2a;text-align:center;opacity:0}"""
    sl = rig.SHOULDER_L
    js = f"""const H={json.dumps(HITS)},N={N},PUFF={T_PUFF},ZOOM={T_ZOOM},OUT={T_OUT},POP={T_POP},END={T_END},FX=400,FY=1635,S=.8,OX=FX+65*S,OY=FY+45*S,NS='http://www.w3.org/2000/svg';
let rs=7;const rnd=()=>(rs=(rs*16807)%2147483647)/2147483647,tr=(e,v)=>e.setAttribute('transform',v);
const snow=[...Array(150)].map(()=>{{const e=document.createElementNS(NS,'ellipse');e.setAttribute('fill','#fff');const r=2.5+rnd()*5;e.setAttribute('rx',r*1.7);e.setAttribute('ry',r);$('snow').append(e);return{{e,x:rnd()*960,y:rnd()*560,v:330+r*70}}}});
const pines=[...document.querySelectorAll('.pine')];
function draw(t){{
 const gust=.6+.4*Math.sin(t*1.7)*Math.sin(t*.9+1);
 snow.forEach(f=>tr(f.e,`translate(${{60+((f.x+f.v*t)%960)}},${{440+((f.y+f.v*.42*t)%560)}}) rotate(22)`));
 pines.forEach((p,i)=>tr(p,`skewX(${{-(7+7*gust+1.5*Math.sin(t*9+i*2))}})`));tf('clouds',`translate(${{((t*26)%120)-60}},0)`);
 const w=k=>12*Math.sin(t*17-k);$('wflag').setAttribute('d',`M4,-188 C40,${{-200+w(0)}} 80,${{-176+w(1.4)}} 118,${{-186+w(2.6)}} L112,${{-126+w(2.8)}} C78,${{-118+w(1.6)}} 40,${{-140+w(.2)}} 4,-128Z`);
 // asleep on his back, breathing; jolted awake at the end
 const up=t>=POP+.12,j=up?Math.sin((t-POP)*40)*10*Math.max(0,1-(t-POP)/.5):0,br=up?0:Math.sin(t*2.1);
 tf('nap',`translate(915,${{1452+j}}) rotate(-90) scale(${{.9+.012*br}},.9)`);tf('nhead',`rotate(${{up?0:br*1.2}} 0 -180)`);op('asleep',up?0:1);op('awake',up?1:0);
 for(let i=0;i<3;i++){{const q=((t/2.4+i/3)%1),on=t<PUFF+.2||(t>OUT+.5&&!up);tf('z'+i,`translate(${{300+90*q+22*Math.sin(q*9)}},${{1240-250*q}}) scale(${{1.0+1.5*q}})`);op('z'+i,on?Math.min(1,q*6,(1-q)*4):0)}}
 // thought bubble: puffs, small bubble, then the camera goes in and comes back out
 const pf=(i,x,y)=>{{const q=t-PUFF-i*.16,s=q>0&&t<POP?back(q/.25):0;tf('p'+i,`translate(${{x}},${{y+5*Math.sin(t*3+i)}}) scale(${{Math.max(s,.001)}})`)}};pf(0,330,1262);pf(1,372,1190);pf(2,440,1105);
 const g=t-PUFF-.5,b=g>0?back(g/.35):0,z=ez((t-ZOOM)/.7)*(1-ez((t-OUT)/.6)),sc=.5*b+z*.5,D=$('dream');
 D.style.opacity=g>0&&t<POP?1:0;const cx=mix(560,540,z),cy=mix(590,960,z)+(1-z)*7*Math.sin(t*2.2);D.style.transform=`translate(${{cx-540*sc}}px,${{cy-960*sc}}px) scale(${{Math.max(sc,.001)}})`;
 const fl=t-POP;$('flash').style.opacity=fl>=0&&fl<.14?.75*(1-fl/.14):0;
 // inside the dream
 let k=-1;while(k<N-1&&t>=H[k+1])k++;const u=k<0?-1:t-H[k],nx=k<N-1?H[k+1]-t:99;let q=0;
 if(nx<.13)q=-1+Math.pow(1-nx/.13,1.5);else if(nx<.65)q=-ez((.65-nx)/.42);else if(k>=0)q=u<.26?1-Math.pow(1-u/.26,2):(k==N-1?1-.03*(1+Math.sin(t*9)):1-ez((u-1.15)/.5));
 swing(q);const hop=k==N-1&&u>.3?Math.abs(Math.sin(u*8))*34:0;tf('man',`translate(${{FX}},${{FY-hop}}) scale(${{S}})`);tf('head',`rotate(${{.7*Math.sin(t*5)}} 0 -180)`);
 tf('rays',`rotate(${{t*14}})`);for(const i of[0,1])tf('palm'+i,`rotate(${{4*Math.sin(t*1.6+i*2)}})`);
 const f=u/.24;if(k>=0&&f<1)tf('ball',`translate(${{mix(OX,540,f)}},${{mix(OY,620,f)}}) scale(${{1+.8*f}})`);else tf('ball',`translate(${{OX}},${{OY}}) scale(${{k<0?1:Math.max(.001,back((u-1)/.25))}})`);
 op('ball',(k>=0&&f<1)||k<0||(k<N-1&&u>1)?1:0);
 for(let i=0;i<N;i++){{const on=t-H[i]-.2,out=i<N-1?t-H[i+1]-.12:-1,e=$('k'+i),s=back(on/.28);e.style.opacity=on>0&&out<.18?1:0;
  e.style.transform=out>0?`translateY(${{-1200*Math.pow(out/.18,2)}}px)`:`scale(${{.3+.7*s}}) rotate(${{(1-cl(on/.28))*-8+(i==N-1?Math.sin(t*6)*.8:0)}}deg)`}}
 $('warm').style.opacity=t<H[0]+.12?1:0;
 $('hook').style.opacity=t<PUFF+.45?1:0;pop('still',t>POP+.5,t-POP-.5);
 tf('wave',`translate({sl[0]},{sl[1]}) rotate(${{14*Math.sin(t*12)}})`);$('end').style.opacity=t>=END?1:0;$('end').style.transform=`scale(${{.92+.08*back((t-END)/.3)}})`}}
""" + rig.SWING_JS
    out.mkdir(parents=True, exist_ok=True); (out / "page.html").write_text(kit.shell(css, body, js)); audio(out / "audio.wav")
    (out / "deals.json").write_text(json.dumps([{k: d[k] for k in ("name", "now", "was", "store")} for _, d in ds], indent=1) + "\n")
    print(json.dumps({"duration": DUR, "date": date, "deals": [[n, d["name"], d["now"], d["was"], d["store"]] for n, d in ds]}, indent=1))


def audio(path):
    s = kit.Synth(DUR); x = s.x(DUR)
    wind = s.noise(DUR, 180, 900) * (.55 + .45 * np.sin(2 * np.pi * .31 * x) * np.sin(2 * np.pi * .17 * x + 1)); wind /= np.abs(wind).max()
    room_ = np.interp(x, [0, T_ZOOM, T_ZOOM + .7, T_OUT, T_OUT + .7, T_END, T_END + .3], [1, .8, .05, .05, 1, 1, 0]); s.put(wind * room_, 0, .5)
    for t in (.5, 2.3, T_OUT + .1):                                      # snores, in and out
        y = s.x(.75); s.put(np.sign(np.sin(2 * np.pi * 62 * y)) * np.sin(np.pi * y / .75) ** 2 * (.6 + .4 * np.sin(2 * np.pi * 23 * y)), t, .16)
        y = s.x(.6); s.put(s.noise(.6, 500, 1700) * np.sin(np.pi * y / .6) ** 2, t + .85, .25)
    for i, m in enumerate((79, 83, 86, 91, 95)): s.bell(m, T_PUFF + i * .14, .2, 1.2)
    s.groove(T_ZOOM + .2, T_OUT, .2); s.groove(T_END, DUR - .6, .2, (48, 43))
    for i, t in enumerate(HITS):
        y = s.x(.3); s.put(s.noise(.3, 500, 3500) * np.sin(np.pi * y / .3) ** 2, t - .28, .6)
        y = s.x(.18); s.put((np.sin(2 * np.pi * 1900 * y) + .6 * np.sin(2 * np.pi * 3170 * y)) * np.exp(-y / .03) + s.noise(.18, 900, 9000) * np.exp(-y / .01), t, .6)
        for j, m in enumerate((72, 76, 79, 84, 88) if i == len(HITS) - 1 else (76, 83)): s.bell(m, t + .22 + j * .07, .3, 1.0)
    y = s.x(.09); s.put(np.sin(2 * np.pi * np.cumsum(900 - 6000 * y) / kit.SR) * np.exp(-y / .02) + s.noise(.09, 800, 9000) * np.exp(-y / .012), T_POP, .8)
    for j, m in enumerate((64, 63, 62, 61)): s.bell(m - 12, T_POP + .55 + j * .26, .3, .8)
    for j, m in enumerate((72, 76, 79, 84)): s.bell(m, T_END + j * .09, .28, 1.4)
    s.save(path)


if __name__ == "__main__":
    build(sys.argv[1], pathlib.Path(sys.argv[2]), *sys.argv[3:4])
