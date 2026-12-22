"""Hi-Vis, the mascot, hits golf balls that turn into today's deals; the best one comes last.
Usage: python3 tools/viral/make_hivis.py deals.json OUT_DIR [THEME] [POST_DATE]     then: node tools/viral/film.js OUT_DIR/page.html OUT_DIR/out.mp4 DURATION
THEME: top (No. 1 in each category), under30, dollars, new, clubs. Without one, or with -, it follows the date. POST_DATE (YYYY-MM-DD) is when it
runs if that isn't the list's date; the wording never says "today", so it holds up a day later. Prints the duration and the deals.
"""
import datetime, html, json, pathlib, sys
import kit
from make_gimme import inner
bh, rig, INK, np = kit.bh, kit.rig, kit.INK, kit.np
INTRO, EACH, LAST, OUTRO = 2.7, 2.8, 4.0, 2.8
LISTS = {"clubs": "Clubs", "apparel": "Clothing", "shoes": "Shoes", "accessories": "Accessories", "bags": "Bags", "carts": "Carts"}
ROTATION = ["under30", "dollars", "clubs", "new", "top"]
USED = pathlib.Path(__file__).with_name("hivis_used.json")      # deals already shown, by date, so mornings don't repeat
QUIPS = ["Striped it!", "Fore!", "That's good!", "Pure.", "Center cut."]
off = lambda d: 1 - d["now"] / d["was"]
saved = lambda d: d["was"] - d["now"]
money = lambda v: f"${v:,.2f}".replace(".00", "")


def best(deals, key, n, per, group=lambda d: d["list"]):
    """The n best deals by key, at most `per` from one group, best one last."""
    out, used = [], {}
    for d in sorted(deals, key=key, reverse=True):
        if used.get(group(d), 0) < per and len(out) < n and d["name"] not in [o["name"] for o in out]:
            out.append(d); used[group(d)] = used.get(group(d), 0) + 1
    return out[::-1]


def pick(data, theme):
    """Returns the opening line, the label on the last deal, and the deals with their labels."""
    all_ = [dict(d, list=k) for k in LISTS for d in data["lists"].get(k, []) if d.get("was") and d["was"] > d["now"]]
    if theme == "top":
        ds = sorted((max((d for d in all_ if d["list"] == k), key=off) for k in LISTS if any(d["list"] == k for d in all_)), key=off)
        return f"This golf deal is {round(100 * off(ds[-1]))}% off", f"No. 1 Overall &amp; in {LISTS[ds[-1]["list"]]}", [(f"Top Deal in {LISTS[d['list']]}", d) for d in ds]
    if theme == "under30":
        ds = best([d for d in all_ if d["now"] <= 30], off, 5, 2)
        head, last = f"{len(ds)} golf deals under $30", "Best Under $30"
    elif theme == "dollars":
        ds = best(all_, saved, 5, 2)
        head, last = f"This golf deal saves you {money(saved(ds[-1]))}", "Biggest Savings"
    elif theme == "new":
        ds = best([d for d in all_ if d.get("first_seen") == data["date"]], off, 5, 1)
        head, last = f"{len(ds)} new golf deals we just found", "Best New Deal"
    else:
        ds = best([d for d in all_ if d["list"] == "clubs"], off, 5, 1, lambda d: d.get("type"))
        head, last = f"Golf clubs up to {round(100 * off(ds[-1]))}% off", "Top Club Deal"
    label = (lambda d: d.get("type") or "Clubs") if theme == "clubs" else (lambda d: LISTS[d["list"]])
    return head, last, [(label(d), d) for d in ds]


def build(path, out, theme=None, post=None):
    data = json.loads(pathlib.Path(path).read_text()); listed = datetime.date.fromisoformat(data["date"])
    day = datetime.date.fromisoformat(post) if post else listed
    theme = theme if theme not in (None, "-") else ROTATION[day.toordinal() % len(ROTATION)]
    used = json.loads(USED.read_text()) if USED.exists() else {}
    if theme != "top":                                       # that one must stay true to the list
        seen = {x for k, v in used.items() if 0 < (day - datetime.date.fromisoformat(k)).days <= 5 for x in v}
        data["lists"] = {k: [d for d in v if d["name"] not in seen] for k, v in data["lists"].items()}
    head, last, ds = pick(data, theme); n = len(ds); date = listed.strftime("%m/%d/%Y")
    if n < 3:
        sys.exit(f"only {n} deals fit the theme {theme}; choose another")
    hits = [INTRO + i * EACH for i in range(n)]; end = hits[-1] + LAST; dur = round(end + OUTRO, 2)
    cards = ""
    for i, (label, d) in enumerate(ds):
        top = i == n - 1
        big = f"Save {money(saved(d))}" if theme == "dollars" else f"{round(100 * off(d))}% Off"
        cards += (f'<div class="card{" top" if top else ""}" id="k{i}"><div class="lab">{last if top else html.escape(label)}</div><div class="off">{big}</div>'
                  f'<div class="nm">{html.escape(d["name"])}</div><div class="pr"><b>{money(d["now"])}</b><s>{money(d["was"])}</s></div><div class="st">at {html.escape(d["store"])}</div></div>')
    sl, sr = rig.SHOULDER_L, rig.SHOULDER_R
    club = rig.right_arm(rig.m.driver(0, -70, 0, 380))
    scene = f'<g>{inner(bh.sky_svg())}<g transform="translate(-60,0)">{inner(bh.hills_svg())}</g><g transform="translate(-120,0)">{inner(bh.trees_svg())}</g>{inner(bh.fairway_svg())}</g>'
    body = (f'<svg class="full" viewBox="0 0 1080 1920" width="1080" height="1920"><defs>{rig.art()}</defs><g id="bg">{scene}</g><g id="bits"></g>'
            f'<ellipse cx="345" cy="1742" rx="190" ry="24" fill="#000" opacity=".22"/>'
            f'<g id="man">{rig.legs()}<g id="larm">{rig.left_arm()}</g><g id="armB">{club}</g><g id="head">{rig.body()}</g><g id="armF">{club}</g></g>'
            f'<g id="ball"><circle r="26" fill="#fff" {INK}/><circle cx="-7" cy="-7" r="3" fill="#c9d2cd"/><circle cx="7" cy="-2" r="3" fill="#c9d2cd"/><circle cx="-1" cy="10" r="3" fill="#c9d2cd"/></g></svg>'
            f'<div class="cap ink" id="hook">{html.escape(head)}</div><div class="bub" id="hello">Hi, I\'m Hi-Vis.<br>Watch this.</div>{cards}'
            + "".join(f'<div class="bub q" id="q{i}">{"That one\'s<br>mine." if i == n - 1 else QUIPS[(i + day.toordinal()) % len(QUIPS)]}</div>' for i in range(n))
            + f'<div class="foot" id="foot">Prices listed {date}; check the store. top20dailygolfdeals.com &nbsp;#ad</div>'
            f'<div id="end"><img src="{kit.LOGO()}" style="width:330px;margin-top:200px"><div style="font:900 104px/1.04 A;margin-top:34px">Hi-Vis finds<br>them every day.</div>'
            '<div style="display:inline-block;margin-top:40px;background:#db5538;border-radius:22px;padding:22px 34px;font:800 48px A">Link in Bio for All Today\'s Deals</div>'
            f'<svg class="full" viewBox="0 0 1080 1920" width="1080" height="1920"><g transform="translate(540,1800) scale(.92)">{rig.legs()}<g id="wave">{rig.left_arm()}</g><g transform="translate({sr[0]},{sr[1]})">{rig.right_arm()}</g>{rig.body()}</g></svg></div>')
    css = """.cap{position:absolute;left:60px;right:60px;top:270px;text-align:center;font:900 124px/1.03 A}
.card{position:absolute;left:80px;width:920px;top:230px;background:#fffdf2;border:10px solid #121212;border-radius:44px;color:#121212;text-align:center;padding:0 44px 34px;opacity:0;height:730px;display:flex;flex-direction:column;align-items:center;justify-content:space-between}
.card.top{background:#ffd84a}.lab{background:#0f3b2a;color:#fff;font:800 46px A;white-space:nowrap;padding:16px 36px;border-radius:0 0 26px 26px}.off{font:900 150px/1 A;color:#c8372d;white-space:nowrap}.nm{font:800 54px/1.1 A}
.pr b{font:900 100px/1 A}.pr s{font:600 56px A;color:#6a6a62;margin-left:26px}.card.top .pr s{color:#5b4a00}.st{font:700 42px A;color:#33423a}
.bub{position:absolute;background:#fff;color:#121212;border:8px solid #121212;border-radius:34px;padding:22px 34px;font:900 58px/1.12 A;text-align:center;left:560px;top:1130px;opacity:0;transform-origin:0 80%}
.bub:after{content:"";position:absolute;left:-38px;bottom:34px;border:20px solid transparent;border-right-color:#121212}.bub.q{left:590px;top:1330px}
.foot{position:absolute;left:0;right:0;bottom:52px;text-align:center;font:700 30px A;color:#fff;text-shadow:0 0 6px #0f3b2a,0 0 6px #0f3b2a}#end{position:absolute;inset:0;background:#0f3b2a;text-align:center;opacity:0}"""
    js = f"""const H={json.dumps(hits)},E={end},N={n},FX=345,FY=1730,S=.85,OX=FX+620*S,NS='http://www.w3.org/2000/svg';
let rs=7;const rnd=()=>(rs=(rs*16807)%2147483647)/2147483647;
const bits=[...Array(70)].map((_,i)=>{{const e=document.createElementNS(NS,'path');e.setAttribute('d','M-20,-12 L18,-18 L24,10 L-14,18Z');e.setAttribute('fill',['#ffd84a','#fff','#db5538','#3f97e8'][i%4]);e.setAttribute('stroke','#121212');e.setAttribute('stroke-width',4);$('bits').append(e);return{{e,x:rnd()*1080,d:rnd()*1.2,v:500+rnd()*500,r:rnd()*600-300}}}});
function draw(t){{let k=-1;while(k<N-1&&t>=H[k+1])k++;const u=k<0?-1:t-H[k],nx=k<N-1?H[k+1]-t:99,big=k==N-1&&t>=H[N-1]+.3;
 let a=-28;                                              // arm: address, backswing, strike, follow-through
 if(nx<.12)a=mix(62,-28,Math.pow(1-nx/.12,1.5));else if(nx<.6)a=mix(-28,62,ez((.6-nx)/.42));
 else if(k>=0)a=u<.22?mix(-28,-132,ez(u/.22)):(k==N-1?-132+6*Math.sin(t*9):mix(-132,-28,ez((u-EACH_+1.35)/.5)));
 const F=a>-40;op('armF',F?1:0);op('armB',F?0:1);for(const i of['armB','armF'])tf(i,`translate({sr[0]},{sr[1]}) rotate(${{a}})`);
 const hop=big?Math.abs(Math.sin((t-H[N-1])*8))*36:0;
 tf('man',`translate(${{FX}},${{FY-hop}}) scale(${{S}})`);tf('head',`rotate(${{2*Math.sin(t*5)}} 0 -180)`);
 const hi=t<1.9||big;tf('larm',`translate({sl[0]},{sl[1]}) rotate(${{hi?13*Math.sin(t*13):mix(0,{rig.L_DOWN},t<H[0]?ez((t-1.9)/.3):1)}})`);
 // the ball flies from the club into the middle of the next card
 const f=u/.24;if(k>=0&&f<1)tf('ball',`translate(${{mix(OX,540,f)}},${{mix(FY-24,600,f)}}) scale(${{1+.8*f}})`);else tf('ball',`translate(${{OX}},${{FY-24}}) scale(${{k<0?1:back((u-EACH_+1.5)/.25)}})`);
 op('ball',(k>=0&&f<1)||k<0||(k<N-1&&u>EACH_-1.5)?1:0);
 for(let i=0;i<N;i++){{const on=t-H[i]-.2,out=i<N-1?t-H[i+1]-.12:-1,e=$('k'+i),s=back(on/.28);
  e.style.opacity=on>0&&out<.18?1:0;e.style.transform=out>0?`translateY(${{-1200*Math.pow(out/.18,2)}}px)`:`scale(${{.3+.7*s}}) rotate(${{(1-cl(on/.28))*-8+(i==N-1?Math.sin(t*6)*.8:0)}}deg)`;
  const q=on-.25,qe=i<N-1?EACH_-1.75:9;pop('q'+i,q>0&&q<qe,q)}}
 const p=back(t/.25);$('hook').style.opacity=t<H[0]+.12?1:0;$('hook').style.transform=`scale(${{t<.02?1:.96+.04*p}})`;pop('hello',t>.35&&t<H[0]-.65,t-.35);
 const c=t-H[N-1]-.2;bits.forEach(b=>{{const q=c-b.d;b.e.setAttribute('opacity',q>0?1:0);tf_(b.e,`translate(${{b.x}},${{-30+b.v*q}}) rotate(${{b.r*q}})`)}});
 const sh=u>=0&&u<.2?(1-u/.2)*12:0;tf('bg',`translate(540,960) scale(1.03) translate(${{-540+sh*Math.sin(t*90)}},${{-960+sh*Math.cos(t*80)}})`);
 tf('wave',`translate({sl[0]},{sl[1]}) rotate(${{14*Math.sin(t*12)}})`);$('end').style.opacity=t>=E?1:0;$('end').style.transform=`scale(${{.92+.08*back((t-E)/.3)}})`}}
const tf_=(e,v)=>e.setAttribute('transform',v);""".replace("EACH_", str(EACH))
    out.mkdir(parents=True, exist_ok=True); (out / "page.html").write_text(kit.shell(css, body, js))
    s = kit.Synth(dur); s.groove(0, end, .2); s.groove(end, dur - .6, .2, (48, 43))
    for i, t in enumerate(hits):
        x = s.x(.3); s.put(s.noise(.3, 500, 3500) * np.sin(np.pi * x / .3) ** 2, t - .28, .6)
        x = s.x(.18); s.put((np.sin(2 * np.pi * 1900 * x) + .6 * np.sin(2 * np.pi * 3170 * x)) * np.exp(-x / .03) + s.noise(.18, 900, 9000) * np.exp(-x / .01), t, .6)
        for j, m in enumerate((72, 76, 79, 84, 88) if i == n - 1 else (76, 83)): s.bell(m, t + .22 + j * .07, .3, 1.0)
    for j, m in enumerate((72, 76, 79, 84)): s.bell(m, end + j * .09, .28, 1.4)
    s.save(out / "audio.wav")
    used[day.isoformat()] = [d["name"] for _, d in ds]
    USED.write_text(json.dumps(dict(sorted(used.items())[-10:]), indent=1) + "\n")
    print(json.dumps({"theme": theme, "duration": dur, "date": date, "hook": head, "deals": [[l, d["name"], d["now"], d["was"], d["store"]] for l, d in ds]}, indent=1))


if __name__ == "__main__":
    build(sys.argv[1], pathlib.Path(sys.argv[2]), *sys.argv[3:5])
