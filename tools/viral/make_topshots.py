"""Countdown Short: DJ's mascot acts out real golf shots. Drawings only, never tour or creator footage.

The shots come from a JSON file (see topshots/men-2026.json), listed from last place to No. 1.
kind is near (stops by the cup; "happy": true when that was the good part), drive, holeout, dunk (straight in) or putt; club is driver, iron or putter.
Optional: "sand": true hits from a bunker, "water": true puts a pond in front, "dry": true drops the water beside a drive,
"skip": true skips the ball across the pond (use it with water), "bank": true sends a holeout in off another ball. A putt with an iron and no feet is a chip from beside the green.
"fast": true at the top level starts the first shot behind the title, in slow motion, in place of the separate title swing (not for a putt or a skip).
The file can also hold "end", two lines for the end page in place of the question, "flip": true brings the ball in from the right.
Usage: python3 tools/viral/make_topshots.py SHOTS.json OUT_DIR POST_DATE [instagram]   (YYYY-MM-DD, which picks his hat;
       instagram makes the end page say Follow in place of Subscribe)
       node tools/viral/film.js OUT_DIR/page.html OUT_DIR/out.mp4 DURATION   (this script prints DURATION)
"""
import html, json, pathlib, re, sys
import kit
bh, rig, INK, np = kit.bh, kit.rig, kit.INK, kit.np
inner = lambda s: re.sub(r"^<svg[^>]*>|</svg>$", "", s)
INTRO, OUTRO, HIT = 4.0, 4.0, .75               # DJ: 4 seconds, so people can read the title
TEE = 1.8                                        # he waggles this long before the title swing
CUT = {"near": 1.7, "drive": 1.35, "holeout": 1.7, "dunk": 1.75, "putt": 2.9}       # when each shot moves to its second view
LEN = {"near": 5.0, "drive": 5.2, "holeout": 5.0, "dunk": 4.6, "putt": 6.4}
LAND = {"near": 2.75, "drive": 3.9, "holeout": 3.55, "dunk": 2.45, "putt": 4.75}    # when the result shows
PX = 13                                                                             # pixels per yard in the drive's view from above


def club(kind):
    """An iron or putter in place of the driver in rig.swing_parts(): grip at (0,-46), head on the ground near (0,262)."""
    shaft = "".join(f'<path d="M0,-46 L0,{y}" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>' for c, w, y in (("#121212", 16, 250), ("#c7cdd1", 7, 250), ("#121212", 18, 14)))
    head = "M-12,222 L14,230 C50,232 68,248 62,274 L-8,278 C-18,262 -18,242 -12,222Z" if kind == "iron" else "M-34,250 H60 V276 H-34Z"
    return shaft + f'<path d="{head}" fill="#dfe4e7" {INK}/>'


def swinger(i, kind):
    """rig's two-handed swing with ids of its own, since each scene has a golfer."""
    g = rig.swing_parts().replace('id="sw', f'id="{i}sw')
    if kind != "driver":
        g = re.sub(rf'(<g id="{i}swC">).*?(</g><path id="{i}swLo")', lambda m: m[1] + club(kind) + m[2], g, flags=re.S)
        assert g.count("#dfe4e7") == 1
    return g


# the same swing, for the golfer whose ids start with K
SWING_JS = rig.SWING_JS.replace("function swing(q)", "function swingAs(K,q)").replace("$(i)", "$(K+i)").replace("tf(i,", "tf(K+i,")


def golfer(i, kind, x, y, s):
    return (f'<ellipse cx="{x}" cy="{y + 4}" rx="{210 * s:.0f}" ry="{26 * s:.0f}" opacity=".22"/><g id="m{i}" transform="translate({x},{y}) scale({s})">{rig.legs()}'
            f'<g id="hd{i}">{rig.body()}</g>{swinger(i, kind)}</g>')


def fan(i, x, y, s):
    """The mascot watching from beside the green, with a happy and a flat face."""
    return (f'<ellipse cx="{x}" cy="{y + 3}" rx="{210 * s:.0f}" ry="{26 * s:.0f}" opacity=".22"/><g id="w{i}" data-x="{x}" data-y="{y}" data-s="{s}"><g id="wl{i}">{rig.left_arm()}</g>{rig.legs()}'
            f'<g transform="translate({rig.SHOULDER_R[0]},{rig.SHOULDER_R[1]})">{rig.right_arm()}</g><g id="wh{i}">{rig.body()}</g><g id="wf{i}">{rig.body("flat")}</g></g>')


def flag(x, y, s):
    return (f'<g transform="translate({x},{y}) scale({s})"><path d="M0,0 V-560" stroke="#121212" stroke-width="18"/><path d="M0,0 V-560" stroke="#fff" stroke-width="9"/>'
            f'<path d="M5,-556 L190,-496 L5,-430Z" fill="#e2452f" {INK}/></g>')


ball = lambda i, r=30: f'<g id="{i}"><circle r="{r}" fill="#fff" {INK}/><g fill="#c9d1d3"><circle cx="{-r * .3}" cy="{-r * .2}" r="{r * .11}"/><circle cx="{r * .25}" cy="{-r * .35}" r="{r * .11}"/><circle cx="{r * .1}" cy="{r * .25}" r="{r * .11}"/></g></g>'
trail = lambda i, w: f'<path id="{i}" fill="none" stroke="#ffd84a" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
CX, CY, RX, RY = 560, 1330, 82, 27                                                  # the cup in the close view


def tee_view(i, s):
    pond = f'<path d="M-20,1130 C200,1090 760,1100 1100,1120 L1100,1270 C760,1300 300,1310 -20,1280Z" fill="#4fb0e6" stroke="#2b7fb3" stroke-width="7"/><path d="M160,1190 h150 M560,1170 h190 M330,1240 h130 M820,1230 h120" stroke="#d6f1ff" stroke-width="9" stroke-linecap="round"/>' if s.get("water") else ""
    side = '<path d="M-10,1010 C140,1090 120,1400 -10,1920Z" fill="#4fb0e6" stroke="#2b7fb3" stroke-width="7"/>' if s["kind"] == "drive" and not s.get("dry") else ""
    pin = "" if s["kind"] == "drive" else flag(930, 1002, .24)
    sand = '<path d="M-40,1690 C120,1600 640,1600 820,1700 C880,1790 720,1850 400,1850 C80,1850 -80,1790 -40,1690Z" fill="#efe1b5" stroke="#c9b67c" stroke-width="10"/>' if s.get("sand") else ""
    return BG + pond + side + sand + pin + trail(f"tr{i}", 13) + golfer(i, s["club"], 360, 1700, .86) + ball(f"b{i}", 24)


def putt_view(i, s):
    return (f'{SKY}<g transform="translate(0,-160)">{HILLS}{TREES}</g><path d="M0,830 C300,800 760,800 1080,826 V1920 H0Z" fill="#4aa848"/>'
            '<path d="M-200,1920 C-80,1200 260,900 640,880 C960,870 1240,1100 1240,1920Z" fill="#8fdc6c" stroke="#5fb552" stroke-width="9"/>'
            '<path d="M120,1920 C200,1300 430,960 610,884 M620,1920 C640,1400 680,1000 690,880 M1010,1920 C960,1400 860,1020 770,884" stroke="#fff" stroke-width="30" opacity=".13" fill="none"/>'
            f'<ellipse cx="760" cy="960" rx="26" ry="9" fill="#17311d"/>{flag(760, 960, .3)}' + trail(f"tr{i}", 10) + golfer(i, s["club"], 300, 1720, .8) + ball(f"b{i}", 24))


def green_view(i, s):
    if s["kind"] == "putt":
        mark = trail(f"tl{i}", 1)
    else:
        mark = trail(f"tl{i}", 15)
    cup = f'<ellipse cx="{CX}" cy="{CY}" rx="{RX}" ry="{RY}" fill="#17311d" stroke="#f4f7f2" stroke-width="7"/>'
    clip = f'<clipPath id="cp{i}"><path d="M-900,-900 H2200 V{CY} H{CX + RX} A{RX},{RY} 0 0 1 {CX - RX},{CY} H-900Z"/></clipPath>'
    return (f'<clipPath id="none{i}"><rect x="-900" y="-900" width="3400" height="3400"/></clipPath>{clip}{SKY}<g transform="translate(-140,40)">{TREES}</g><path d="M0,1010 C300,985 760,985 1080,1005 V1920 H0Z" fill="#4aa848"/>'
            '<ellipse cx="560" cy="1420" rx="860" ry="350" fill="#8fdc6c" stroke="#5fb552" stroke-width="9"/><path d="M-160,1290 H1240 M-240,1450 H1300 M-160,1610 H1240" stroke="#fff" stroke-width="44" opacity=".12"/>'
            + fan(i, 285 if s.get("flip") else 835, 1400, .46) + cup + flag(CX, CY, .62) + mark + (ball(f"o{i}", 36) if s.get("bank") else "") + f'<g id="cg{i}">{ball(f"g{i}", 36)}</g><g id="bits{i}"></g>')


def drive_view(i, s):
    far = s["yards"] + 60
    top = -PX * far - 900
    yard = lambda v: 1300 - PX * v
    wavy = lambda x, a, step=400: " ".join(f"{x + a * np.sin(y / 620):.0f},{y}" for y in range(2000, int(top), -step // 4))
    marks = "".join(f'<path d="M330,{yard(v)} H660" stroke="#fff" stroke-width="7" stroke-dasharray="26 20" opacity=".75"/><text x="676" y="{yard(v) + 18}" font-family="A" font-weight="900" font-size="58" fill="#fff">{v}</text>' for v in range(50, far, 50))
    trees = "".join(f'<circle cx="{980 + 50 * ((k * 7) % 3 - 1)}" cy="{y}" r="{84 + 14 * (k % 3)}" fill="{("#2f6b3a", "#3a7a45", "#2b6235")[k % 3]}" stroke="#1d3d24" stroke-width="6"/>' for k, y in enumerate(range(1900, int(top), -190)))
    water = "".join(f'<path d="M{40 + 60 * (k % 2)},{y} h80" stroke="#d6f1ff" stroke-width="9" stroke-linecap="round"/>' for k, y in enumerate(range(1900, int(top), -130)))
    lake = "" if s.get("dry") else f'<polyline points="{wavy(60, 26)}" stroke="#e9dcae" stroke-width="370" fill="none"/><polyline points="{wavy(50, 26)}" stroke="#4fb0e6" stroke-width="350" fill="none"/>{water}'
    return (f'<rect width="1080" height="1920" fill="#4aa848"/><g id="sc{i}"><polyline points="{wavy(560, 26)}" stroke="#86cf5f" stroke-width="470" fill="none"/>'
            f'{lake}{marks}{trees}'
            f'<path id="dl{i}" stroke="#ffd84a" stroke-width="13" stroke-linecap="round" fill="none"/></g><ellipse id="ds{i}" rx="26" ry="20" opacity=".3"/>' + ball(f"d{i}", 28))


def build(src, out, post_date, site="youtube"):
    follow, link = ("Follow" if site == "instagram" else "Subscribe"), "Type it in, or tap our name"
    why = "for tomorrow's Top 20 at 8 AM Eastern" if site == "instagram" else "for more golf countdowns"     # the 8 AM list isn't posted on YouTube
    rig.dress(post_date)
    global SKY, HILLS, TREES, BG
    data = json.loads(pathlib.Path(src).read_text()); shots = data["shots"]; n = len(shots); e = html.escape
    ask, ask2 = data.get("end", ("What's your No. 1?", "Tell us in the comments"))
    SKY = '<rect width="1080" height="1920" fill="url(#sky)"/>'
    HILLS, TREES = f'<g transform="translate(-60,0)">{inner(bh.hills_svg())}</g>', f'<g transform="translate(-120,0)">{inner(bh.trees_svg())}</g>'
    BG = '<use href="#bg"/>'
    fair = re.sub(r'<ellipse[^>]*fill="(#1c2a1c|#000)"[^>]*/>', "", inner(bh.fairway_svg()))
    defs = f'<defs>{rig.art()}{inner(bh.sky_svg()).split("<rect")[0]}<g id="bg">{SKY}{HILLS}{TREES}{fair}</g></defs>'
    scenes, heads, T0 = "", "", []
    fast = bool(data.get("fast")); assert not (fast and (shots[0]["kind"] == "putt" or shots[0].get("skip")))
    late = [INTRO - CUT[shots[0]["kind"]] if fast and i == 0 else 0 for i in range(n)]       # the first shot flies until the title goes
    t = 0 if fast else INTRO
    for i, s in enumerate(shots):
        T0.append(round(t, 3)); t += LEN[s["kind"]] + late[i]
        a = putt_view(i, s) if s["kind"] == "putt" else tee_view(i, s)
        b = drive_view(i, s) if s["kind"] == "drive" else green_view(i, s)
        scenes += f'<g id="A{i}"><g id="za{i}">{a}</g></g><g id="B{i}"><g id="zb{i}">{b}</g></g>'
        heads += (f'<div class="h" id="h{i}"><div class="no ink">No. {n - i}</div><div class="pl ink"{' style="font-size:66px;margin-top:12px"' if len(s["player"]) > 20 else ""}>{e(s["player"])}</div><div class="wh">{e(s["where"])}</div><div class="ln">{e(s["line"])}</div><div class="fn">Animated recreation. Not affiliated with any tour or player.</div></div>'
                  f'<div class="res ink" id="r{i}"{' style="font-size:118px"' if len(s["result"]) > 12 else ""}>{e(s["result"])}</div><div class="ct ink" id="k{i}"></div>')
    dur = t + OUTRO
    chips = "".join(f'<i id="p{i}">{n - i}</i>' for i in range(n))
    mascot = f'data:image/png;base64,{kit.b64("tools/viral/mascot/santa-full.png" if rig.HAT == "santa" else "img/mascot-full.png")}'
    body = (f'<svg class="full" viewBox="0 0 1080 1920" width="1080" height="1920">{defs}<g id="T"><g id="zt">{BG}{flag(930, 1002, .24)}{trail("tt", 15)}{golfer("t", "driver", 380, 1700, .92)}{ball("bt", 26)}</g></g>{scenes}</svg>'
            f'<div id="bug"><img src="{kit.LOGO()}" class="lg"><img src="{mascot}" class="ms"></div><div id="chips">{chips}<b>top20dailygolfdeals.com</b></div>{heads}'
            f'<div id="ti">{'<div class="t0 ink">top20dailygolfdeals.com</div>' if fast else ""}<div class="t1 ink">{"<br>".join(e(x) for x in data["title"])}</div><div class="t2">{e(data["tag"])}</div><div class="t3 ink">Would you pick the same No. 1?</div></div>'
            f'<div id="end"><img src="{kit.LOGO()}" class="el"><div class="e1">{e(ask)}</div><div class="e2">{e(ask2)}</div><div class="sub" id="sub">{follow}</div>'
            f'<div class="e6">{e(why)}</div><div class="e5">See today&#39;s Top 20 golf deals:</div><div class="e4">top20daily<br>golfdeals.com</div><div class="e3">{html.escape(link)}</div><img src="{mascot}" id="em"></div>'
            '<div id="fl"></div>')
    css = """body{background:#0f3b2a!important}#bug{position:absolute;left:36px;top:120px}#bug .lg{width:170px;display:block;float:left}#bug .ms{height:155px;margin:14px 0 0 4px;transform:scale(HATSCALE);transform-origin:50% 100%}
#chips{position:absolute;right:40px;top:132px;width:600px;text-align:right}#chips i{display:inline-block;width:84px;height:84px;border-radius:50%;margin-left:12px;font:900 50px/84px A;text-align:center;background:rgba(10,30,20,.45);color:#fff}
#chips b{display:block;font:800 46px A;margin-top:14px;text-shadow:0 2px 6px rgba(0,0,0,.55)}
.h{position:absolute;left:40px;right:40px;top:312px;text-align:center;opacity:0}.no{font:900 128px/1 A;color:#ffd84a}.pl{font:900 86px/1.05 A;margin-top:4px}
.wh,.ln{display:table;margin:14px auto 0;padding:9px 24px;border-radius:14px;font:700 40px/1.15 A;background:rgba(12,38,26,.82)}.ln{background:#fff;color:#121212;margin-top:10px}
.res{position:absolute;left:20px;right:20px;top:760px;text-align:center;font:900 134px/1 A;color:#ffd84a;opacity:0}.ct{position:absolute;left:0;right:0;top:760px;text-align:center;font:900 134px/1 A;opacity:0}
#ti{position:absolute;left:30px;right:30px;top:270px;text-align:center}.t1{font:900 150px/.98 A}.t0{position:absolute;left:0;right:0;top:-116px;font:900 66px/1 A;color:#ffd84a}.t2{display:table;margin:26px auto 0;background:#db5538;border-radius:18px;padding:12px 32px;font:800 56px A}.t3{font:900 58px A;color:#ffd84a;margin-top:26px}
#end{position:absolute;inset:0;background:#0f3b2a;text-align:center;opacity:0}.el{width:260px;margin-top:150px}.e1{font:900 88px/1 A;margin-top:24px}.e2{font:700 52px A;color:#fff;margin-top:22px}
.sub{display:table;margin:38px auto 0;background:#e02020;border-radius:60px;padding:24px 66px;font:900 66px A}.e3{font:800 52px A;margin-top:22px}.e6{font:800 50px A;margin-top:18px}.e5{font:800 54px A;margin-top:44px}.e4{font:900 124px/1 A;margin-top:14px;color:#ffd84a}#em{width:460px;margin-top:20px}
.fn{margin-top:12px;font:600 28px A;color:rgba(255,255,255,.92);text-shadow:0 1px 5px rgba(0,0,0,.7)}#fl{position:absolute;inset:0;background:#fff;opacity:0}"""
    css = css.replace("HATSCALE", "1.1" if rig.HAT == "santa" else "1")          # the Santa cap makes the picture taller
    cfg = [{**{k: s.get(k) for k in ("kind", "yards", "carry", "feet", "flip", "happy", "skip", "bank")}, "t0": T0[i], "len": LEN[s["kind"]] + late[i], "cut": CUT[s["kind"]] + late[i], "land": LAND[s["kind"]] + late[i], "slow": late[i] > 0} for i, s in enumerate(shots)]
    js = f"""const FAST={int(fast)},TEE={TEE},BT=492,BX=474,BP=410,N={n},INTRO={INTRO},HIT={HIT},END={t},PX={PX},CX={CX},CY={CY},RX={RX},S={json.dumps(cfg)},SL='translate({rig.SHOULDER_L[0]},{rig.SHOULDER_L[1]})',LD={rig.L_DOWN};
""" + r"""
const show=(i,v)=>$(i).style.display=v?'':'none',css=(i,k,v)=>$(i).style[k]=v,lerp=mix;
const bez=(p,a,b,c)=>[0,1].map(k=>(1-p)*(1-p)*a[k]+2*p*(1-p)*b[k]+p*p*c[k]);
const bits={};S.forEach((s,i)=>{if(!$('bits'+i))return;let r=11+i;const rnd=()=>(r=r*16807%2147483647)/2147483647;bits[i]=[...Array(44)].map((_,k)=>{const e=document.createElementNS('http://www.w3.org/2000/svg','path');
 e.setAttribute('d','M-13,-9 L13,-11 L15,9 L-11,11Z');e.setAttribute('fill',['#ffd84a','#fff','#e2452f','#3f97e8'][k%4]);e.setAttribute('stroke','#121212');e.setAttribute('stroke-width',3);$('bits'+i).append(e);return{e,a:-Math.PI*rnd(),v:350+rnd()*950,r:rnd()*900-450}})});
function path(id,f,p,from=0){let d='';for(let q=Math.max(0,from);q<=p+1e-6;q+=.025){const c=f(q);d+=(d?'L':'M')+c[0].toFixed(1)+','+c[1].toFixed(1)}$(id).setAttribute('d',d||'M0,0')}
function swing(i,u,small){// u = seconds; contact at HIT
 const B=small?.17:1,F=small?.2:1,back_=small?.45:.5;let q;
 if(u<HIT-.16)q=-B*ez((u-(HIT-.16-back_))/(back_-.06));else if(u<HIT)q=-B*(1-Math.pow((u-HIT+.16)/.16,1.6));else q=F*ez((u-HIT)/(small?.3:.28));
 swingAs(i,q);tf('hd'+i,`rotate(${-2.5*ez((u-HIT)/.3)} 0 -180)`)}
function flight(i,ti,u,a,b,c,L,s1){const p=cl((u-HIT)/L),e=1-Math.pow(1-p,1.7),f=q=>bez(q,a,b,c);const P=f(e);
 tf('b'+i,`translate(${P[0]},${P[1]}) scale(${lerp(1,s1,Math.pow(e,.6))})`);path(ti,f,u>HIT?e:-1)}
function cheer(i,u,on,sad){const w=$('w'+i),h=on?Math.abs(Math.sin(u*9))*60:0;tf('w'+i,`translate(${w.dataset.x},${w.dataset.y-h}) scale(${w.dataset.s})`);tf('wl'+i,`${SL} rotate(${on?16*Math.sin(u*17):LD+(sad?0:8*Math.sin(u*5))})`);show('wh'+i,!sad);show('wf'+i,sad)}
function sink(i,x,y,inCup){$('cg'+i).setAttribute('clip-path',`url(#${inCup?'cp':'none'}${i})`);tf('g'+i,`translate(${x},${y})`)}
const G=CY-30; // a ball resting on the green at the cup's depth
function greenBall(i,s,u){let x,y,inC=false,f=null,q=0;const L=s.land;
 if(s.kind=='dunk'){const t0=s.cut+.12;q=cl((u-t0)/(L-t0));f=p=>bez(p,[-60,420],[430,560],[CX-6,CY-20]);[x,y]=f(q);if(u>L){inC=true;y=CY-20+(u-L)*900}}
 else if(s.kind=='putt'){const t0=s.cut,p=cl((u-t0)/(L-t0)),e=1-Math.pow(1-p,1.55);x=lerp(-40,CX-6,e);y=lerp(G+120,G+6,Math.pow(e,.8));
  if(u>L){inC=true;y=G+6+Math.pow(u-L,2)*2600;x=CX-6+cl((u-L)*5)*10}}
 else{const td=s.cut+.55,stop=s.kind=='near'?CX-RX-(s.happy?150:46):CX-6,xl=170,lo=s.skip?[[-80,G-90],[40,G-130]]:[[-80,480],[60,700]];
  if(u<td){q=cl((u-s.cut)/(td-s.cut));f=p=>bez(p,...lo,[xl,G]);[x,y]=f(q)}
  else{const p=cl((u-td)/(L-td)),e=1-Math.pow(1-p,2.1);x=lerp(xl,stop,e);y=G-Math.abs(Math.sin(cl(p/.62)*Math.PI*2))*(p<.31?150:52)*(p<.62?1:0);f=k=>bez(k,...lo,[xl,G]);q=1}
  if(s.bank){const ox=CX-RX-44,k=cl((x-ox+62)/90);tf('o'+i,`translate(${ox-70*ez(k)},${G-24-46*ez(k)})`);if(x>ox-62)y+=16*Math.sin(Math.PI*cl((x-ox+62)/(CX-ox+56)))}
  if(s.kind=='holeout'&&u>L){inC=true;y=G+Math.pow(u-L,2)*2600}}
 if(s.flip){x=2*CX-x;const g=f;f=p=>{const c=g(p);return[2*CX-c[0],c[1]]}}
 sink(i,x,y,inC);if(s.kind!='putt'){path('tl'+i,f,q);$('tl'+i).setAttribute('opacity',cl(1-(u-L)/.4))}else $('tl'+i).setAttribute('opacity',0);return x}
function draw(t){
 const end=t>=END,ti=t<INTRO;let k=-1;for(let i=0;i<N;i++)if(t>=S[i].t0&&!end)k=i;
 show('T',ti&&!FAST);css('ti','display',ti?'':'none');css('bug','display',end||ti?'none':'');css('chips','display',end||ti?'none':'');let fl=0,shake=0;
 if(ti&&!FAST){const u=t-TEE;if(u<HIT-.66){const w=cl((HIT-.66-u)*4);swingAs('t',-.1*w*Math.abs(Math.sin(t*4)));tf('hdt',`rotate(${1.5*Math.sin(t*4)} 0 -180)`)}else swing('t',u);const f=q=>bez(q,[BT,1742],[830,560],[925,985]),p=cl((u-HIT)/1.0),e=1-Math.pow(1-p,1.6),P=f(e);path('tt',f,u>HIT?e:-1);tf('bt',`translate(${P[0]},${P[1]}) scale(${mix(1,.22,Math.pow(e,.6))})`);
  tf('zt',`translate(540,1100) scale(${1+.015*t}) translate(-540,-1100)`)}
 for(let i=0;i<N;i++){const s=S[i],on=i==k,u=t-s.t0,B=on&&u>=s.cut;show('A'+i,on&&!B);show('B'+i,B);css('h'+i,'opacity',on&&!ti?1:0);css('r'+i,'opacity',0);css('k'+i,'opacity',0);
  const c=$('p'+i);c.style.background=on?'#ffd84a':i<k?'#2f8f52':'rgba(10,30,20,.45)';c.style.color=on?'#121212':'#fff';c.style.transform=`scale(${on?1.12:1})`;if(!on)continue;
  css('h'+i,'transform',`scale(${.7+.3*back((s.slow?t-INTRO:u)/.25)})`);
  const won=u>=s.land,q=u-s.land,putt=s.kind=='putt';
  if(!B){swing(i,u,putt);
   if(putt){const f=p=>bez(p,[BP,1740],[1010,1250],[752,960]),L=s.cut-HIT+.5,p=cl((u-HIT)/L),P=f(p);path('tr'+i,f,u>HIT?p:-1);tf('b'+i,`translate(${P[0]},${P[1]-8}) scale(${mix(1,.36,p)})`);const z=1+.35*ez((u-HIT)/L);tf('za'+i,`translate(540,1000) scale(${z}) translate(${-mix(540,680,(z-1)/.35)},-1000)`)}
   else if(s.skip){const p=cl((u-HIT)/1.15),f=q=>[mix(BX,925,q),mix(1742,985,Math.pow(q,.8))-(q<.45?150*Math.sin(Math.PI*q/.45):q<.85?55*Math.abs(Math.sin(Math.PI*(q-.45)/.1333)):40*Math.sin(Math.PI*(q-.85)/.15))],P=f(p);tf('b'+i,`translate(${P[0]},${P[1]}) scale(${mix(1,.2,Math.pow(p,.6))})`);path('tr'+i,f,u>HIT?p:-1);tf('za'+i,`translate(540,1100) scale(${1+.03*u}) translate(-540,-1100)`)}
   else{const dr=s.kind=='drive';flight(i,'tr'+i,u,[BX,1742],dr?[760,420]:[800,560],dr?[640,960]:[925,985],s.slow?INTRO-HIT+.1:dr?1.0:1.15,.2);tf('za'+i,`translate(540,1100) scale(${1+.03*u}) translate(-540,-1100)`)}}
  else if(s.kind=='drive'){const p=cl((u-s.cut)/(s.land-s.cut)),cf=s.carry/s.yards,air=.68,yd=p<air?s.carry*(.1+.9*p/air):s.carry+(s.yards-s.carry)*(1-Math.pow(1-(p-air)/(1-air),2.2)),hh=p<air?Math.sin(Math.PI*(.12+.88*p/air)):Math.abs(Math.sin((p-air)/(1-air)*Math.PI*3))*.1*(1-p);
   const bx=mix(470,690,Math.pow(p,.7)),by=1290;tf('sc'+i,`translate(0,${yd*PX-10})`);$('dl'+i).setAttribute('d',`M470,1300 L${bx},${1300-yd*PX}`);tf('ds'+i,`translate(${bx+14+hh*90},${by+18+hh*120}) scale(${1+hh*.4})`);tf('d'+i,`translate(${bx},${by}) scale(${1+hh*1.7})`);
   $('k'+i).textContent=Math.round(yd)+' yds';css('k'+i,'opacity',won?0:1)}
  else{const x=greenBall(i,s,u);const near=s.kind=='near'&&!s.happy,sad=near&&won,soft=s.kind=='near';cheer(i,u,won&&!near,sad);
   const zoom=soft||putt?1+.32*ez((u-s.cut)/(s.land-s.cut)):1+.1*ez((u-s.cut)/2);if(won&&s.kind=='dunk')shake=q<.35?(1-q/.35)*26:0;
   tf('zb'+i,`translate(${540+shake*Math.sin(t*97)},${1330+shake*Math.cos(t*83)}) scale(${zoom}) translate(${-mix(540,s.flip?510:610,(zoom-1)/.32)},-1330)`);
   bits[i].forEach(b=>{const v=won&&!soft&&q<1.8;b.e.setAttribute('opacity',v?cl((1.8-q)*3):0);if(v)b.e.setAttribute('transform',`translate(${CX+Math.cos(b.a)*b.v*q},${CY-20+Math.sin(b.a)*b.v*q*1.3+900*q*q}) rotate(${b.r*q})`)})}
  if(putt&&s.feet&&!won){const near=s.feet*.1,ft=Math.round(B?near*Math.pow(1-cl((u-s.cut)/(s.land-s.cut)),1.55):mix(s.feet,near,cl((u-HIT)/(s.cut-HIT))));$('k'+i).textContent=ft+' ft';css('k'+i,'opacity',u>HIT?1:0)}
  if(won){css('r'+i,'opacity',1);css('r'+i,'transform',`scale(${.5+.5*back(q/.22)}) rotate(${-3*back(q/.3)}deg)`);if(s.kind!='near')fl=Math.max(fl,.7-q/.16)}
  if(u>=HIT&&u<HIT+.1)fl=Math.max(fl,.35-(u-HIT)*3.5);
 }
 const ep=t-END;css('end','opacity',end?1:0);if(end){css('end','transform',`scale(${.94+.06*back(ep/.3)})`);const p=1+.07*Math.max(0,Math.sin(ep*6));css('sub','transform',`scale(${p})`);css('em','transform',`translateY(${-Math.abs(Math.sin(ep*5))*24}px) rotate(${3*Math.sin(ep*5)}deg)`)}
 css('fl','opacity',Math.max(0,fl))}
"""
    js += SWING_JS
    out.mkdir(parents=True, exist_ok=True); (out / "page.html").write_text(kit.shell(css, body, js))
    sound(shots, T0, t, dur, out / "audio.wav", late); print(round(dur, 2))


def sound(shots, T0, end, dur, path, late):
    s = kit.Synth(dur); s.groove(0, T0[-1] + HIT, .2)
    s.groove(end, dur - .4, .2, (48, 45, 41, 43), .8)

    def crack(t, g=1.0):
        x = s.x(.3); s.put(s.noise(.3, 500, 3500) * np.sin(np.pi * x / .3) ** 2, t - .28, .4 * g)
        x = s.x(.16); s.put((np.sin(2 * np.pi * 1900 * x) + .6 * np.sin(2 * np.pi * 3170 * x)) * np.exp(-x / .03) + s.noise(.16, 900, 9000) * np.exp(-x / .01), t, .6 * g)

    def crowd(t, L=1.6, g=.35, lo=350, hi=2600):
        x = s.x(L); s.put(s.noise(L, lo, hi) * np.minimum(1, x / .12) * np.minimum(1, (L - x) / .7), t, g)

    def cup(t):
        for j in range(3):
            x = s.x(.09); s.put(np.sin(2 * np.pi * (520 - 60 * j) * x) * np.exp(-x / .025), t + j * .085, .5 / (j + 1))
    if not late[0]: crack(TEE + HIT)
    for t0, sh, more in zip(T0, shots, late):
        k = sh["kind"]; land = t0 + LAND[k] + more
        if t0: s.put(s.noise(.25, 800, 7000) * np.sin(np.pi * s.x(.25) / .25), t0 - .14, .25)
        if k == "putt":
            x = s.x(.08); s.put(np.sin(2 * np.pi * 1100 * x) * np.exp(-x / .015), t0 + HIT, .5)
            for b in np.arange(t0 + HIT + .3, land - .05, .42):                       # heartbeat while it rolls
                s.kick(b, .5); s.kick(b + .14, .3)
            crowd(t0 + CUT[k], land - t0 - CUT[k], .1)
        else:
            crack(t0 + HIT)
        if k == "drive":
            L = LAND[k] + more - HIT; x = s.x(L); s.put(np.sin(2 * np.pi * np.cumsum(500 + 500 * np.sin(np.pi * x / L)) / kit.SR) * np.sin(np.pi * x / L), t0 + HIT, .06)
        if k == "near" and not sh.get("happy"):
            x = s.x(.8); s.put(s.noise(.8, 200, 900) * np.sin(np.pi * x / .8), land, .4)
            for j, m in enumerate((60, 57, 53)): s.bell(m, land + j * .17, .3)
        else:
            if k in ("holeout", "dunk", "putt"): cup(land)
            if k == "dunk": s.kick(land, .9)
            crowd(land + .05, min(1.9, LEN[k] - LAND[k]), .5 if k == "putt" else .35)
            for j, m in enumerate((72, 76, 79, 84)): s.bell(m, land + .05 + j * .07, .28)
    for j, m in enumerate((72, 76, 79, 84)): s.bell(m, end + j * .09, .28, 1.4)
    s.save(path)


if __name__ == "__main__":
    build(sys.argv[1], pathlib.Path(sys.argv[2]), *sys.argv[3:5])
