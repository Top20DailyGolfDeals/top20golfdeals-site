"""Vertical video (Reel, TikTok, Short) of a club set, on the makers' real press photos.
Usage: python3 tools/viral/make_club_video.py SET_DIR OUT_DIR   (reads SET_DIR/video.json, prints the length)
Then:  node tools/viral/film.js OUT_DIR/page.html OUT.mp4 LENGTH   (page.html: Instagram ending; page-tt.html: TikTok, which has no working link; page-yt.html: YouTube; page-fb.html: Facebook)
The website address stays on screen the whole time. Text stays clear of the apps' buttons (right edge, bottom fifth).
"""
import base64, io, json, pathlib, sys
from PIL import Image, ImageEnhance, ImageFilter, ImageOps
import kit

HOOK, EACH, H = 2.8, 3.6, 820   # seconds, seconds, photo band height (video.json can set hook_secs, each_secs and end_secs, else 2.8, 3.6 and 4.6)


def uri(im, q=92):
    b = io.BytesIO(); im.save(b, "JPEG", quality=q)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


def pictures(p, plain=None):   # plain: a color behind studio shots, in place of the blurred photo
    im = ImageOps.exif_transpose(Image.open(p)).convert("RGB"); z = max(1240 / im.width, H * 1.12 / im.height)
    big = im.resize((round(im.width * z), round(im.height * z)), Image.LANCZOS)
    back = ImageEnhance.Brightness(ImageOps.fit(im, (270, 480)).filter(ImageFilter.GaussianBlur(14))).enhance(.32)
    if plain: back = Image.new("RGB", (270, 480), plain)
    return uri(big), uri(back, 80), big.size


CSS = f""".bk{{position:absolute;inset:0;width:1080px;height:1920px}}.sc{{position:absolute;inset:0;opacity:0;overflow:hidden}}
.band{{position:absolute;left:0;top:300px;width:1080px;height:{H}px;overflow:hidden}}.band img{{position:absolute;left:0;top:0;transform-origin:0 0}}
#bar{{position:absolute;left:60px;top:150px;display:flex;align-items:center;gap:24px;font:800 50px A;z-index:5}}#bar img{{width:104px}}
.big{{position:absolute;left:60px;top:1010px;font:900 250px/1 A;letter-spacing:-10px;color:#ffd84a;text-shadow:0 6px 30px rgba(0,0,0,.75)}}
.nm{{position:absolute;left:66px;top:1268px;font:900 82px/1 A;letter-spacing:-2px;white-space:nowrap}}.ln{{position:absolute;left:66px;top:1370px;font:700 52px/1.18 A}}
.nt{{position:absolute;left:66px;top:1504px;font:600 36px/1.2 A;color:#d6dfda}}.cr{{position:absolute;right:20px;top:316px;padding:8px 14px;border-radius:8px;background:rgba(0,0,0,.6);font:600 26px A;color:#fff}}
.hk{{position:absolute;left:60px;top:960px;font:900 136px/1 A;letter-spacing:-5px;white-space:nowrap}}.hs{{position:absolute;left:66px;top:1400px;font:800 58px A;color:#ffd84a}}
#pg{{position:absolute;left:60px;top:272px;width:960px;display:flex;gap:10px;z-index:5}}#pg i{{flex:1;height:10px;border-radius:5px;background:rgba(255,255,255,.28);overflow:hidden}}#pg b{{display:block;height:100%;width:0;background:#ffd84a}}
#en{{background:#0f3b2a}}.q{{position:absolute;left:62px;top:876px;font:900 64px/1 A;letter-spacing:-3px;white-space:nowrap}}.es{{position:absolute;left:64px;top:1228px;font:700 46px/1.25 A;color:#ffd84a}}
.pill{{position:absolute;left:50px;top:966px;width:900px;text-align:center;background:#fff;color:#0f3b2a;border-radius:28px;padding:36px 0;font:900 66px/1 A;letter-spacing:-3px;white-space:nowrap;transform-origin:50% 50%}}.tap{{position:absolute;left:64px;top:1138px;font:800 52px A}}
.ad{{position:absolute;left:64px;top:1372px;font:600 34px A;color:#c3cfc8}}.fo{{position:absolute;left:64px;top:1366px;font:800 46px/1.22 A}}.fo+.ad{{top:1494px}}
.ep{{position:absolute;left:60px;top:850px;background:#ffd84a;color:#0f3b2a;border-radius:18px;padding:18px 28px;font:900 44px/1 A;white-space:nowrap}}.th{{position:absolute;overflow:hidden;background-size:cover}}"""

JS = """const N=C.length,T=i=>HOOK+i*EACH,E=T(N),show=(e,on)=>e.style.opacity=on?1:0,q=(s,i)=>document.querySelector(s+i);
function pan(im,c,p){const s=1+.07*p,w=c.w*s,h=c.h*s,x=Math.min(0,Math.max(1080-w,540-w*c.f[0]-26*(p-.5))),y=Math.min(0,Math.max(BH-h,BH/2-h*c.f[1]));im.style.transform=`translate(${x}px,${y}px) scale(${s})`}
const slide=(e,u,d)=>{const p=ez((u-d)/.28);e.style.opacity=p;e.style.transform=`translateX(${-70*(1-p)}px)`};
function draw(t){const k=t<HOOK?-1:Math.min(N,Math.floor((t-HOOK)/EACH+1e-6));
 show($('hk'),k<0);if(k<0){const j=Math.min(N-1,Math.floor(t/(HOOK/N)));C.forEach((c,i)=>{show(q('#hb',i),i==j);pan(q('#hi',i),c,(t%(HOOK/N))/(HOOK/N))});$('ht').style.transform=`scale(${1+.035*Math.exp(-(t%(HOOK/N))*9)})`;}
 C.forEach((c,i)=>{const u=t-T(i),on=k==i;show(q('#s',i),on);q('#pb',i).style.width=100*cl(u/EACH)+'%';if(!on)return;pan(q('#im',i),c,u/EACH);
  q('#bd',i).style.transform=`translateX(${1080*Math.pow(1-cl(u/.26),3)}px)`;const from=i?+C[i-1].b:+C[0].b+2,y=Math.round(mix(from,+c.b,ez(u/.42)));q('#bg',i).textContent=isNaN(y)?c.b:y;
  q('#bg',i).style.transform=`scale(${1+.12*Math.max(0,1-Math.abs(u-.45)/.14)})`;q('#bg',i).style.transformOrigin='0 60%';slide(q('#nm',i),u,.3);slide(q('#ln',i),u,Math.min(.55,EACH*.17));slide(q('#nt',i),u,Math.min(1.3,EACH*.3))});
 show($('en'),k==N);show($('bar'),k<N);show($('pg'),k<N);if(k==N){const u=t-E;slide($('q'),u,-.1);slide($('es'),u,1.7);const p=back((u-.35)/.3);$('pl').style.opacity=u>.35?1:0;$('pl').style.transform=`scale(${(.7+.3*p)*(1+.025*Math.max(0,Math.sin((u-.9)*6)))})`;slide($('tp'),u,.9);C.forEach((c,i)=>{const e=q('#th',i),p=back((u+.05-i*.06)/.3);e.style.transform=`scale(${.6+.4*p})`})}}
"""


def build(d, o):
    global HOOK, EACH
    v = json.loads((d / "video.json").read_text()); HOOK, EACH = v.get("hook_secs", HOOK), v.get("each_secs", EACH); C = v["clubs"]; END = v.get("end_secs", 4.6); pics = [pictures(d / c["photo"], c.get("back", v.get("back"))) for c in C]
    ep = f'<div class="ep">{v["series"]}</div>' if "series" in v else ""          # numbered series, shown on the first screen
    fo = f'<div class="fo">{v["follow"]}</div>' if "follow" in v else ""          # what a follower gets, on the last screen
    img = lambda i, id_: f'<img id="{id_}{i}" src="{pics[i][0]}">'
    body = f'<div id="bar"><img src="{kit.LOGO()}">top20dailygolfdeals.com</div><div id="pg">' + "".join(f'<i><b id="pb{i}"></b></i>' for i in range(len(C))) + '</div>'
    body += '<div class="sc" id="hk">' + "".join(f'<div class="sc" id="hb{i}"><img class="bk" src="{p[1]}"><div class="band" style="top:300px;height:{H}px">{img(i, "hi")}</div></div>' for i, p in enumerate(pics))
    body += '<div style="position:absolute;left:0;right:0;top:760px;height:640px;background:linear-gradient(transparent,rgba(5,10,8,.92) 38%,rgba(5,10,8,.92) 70%,transparent)"></div>'
    body += f'<div id="ht" class="hk" style="transform-origin:0 50%;font-size:{v.get("hook_px", 136)}px">{"<br>".join(v["hook"])}</div><div class="hs" style="top:{960 + v.get("hook_px", 136) * len(v["hook"]) + 32}px">{v["hook_sub"]}</div>{ep}</div>'
    for i, c in enumerate(C):
        body += (f'<div class="sc" id="s{i}"><img class="bk" src="{pics[i][1]}"><div class="band" id="bd{i}">{img(i, "im")}<div style="position:absolute;left:0;right:0;bottom:0;height:200px;background:linear-gradient(transparent,rgba(0,0,0,.7))"></div></div>'
                 f'{'<div class="cr">Photo: ' + c["credit"] + '</div>' if c.get("credit") else ''}<div class="big" id="bg{i}" style="font-size:{min(250, round(1500 / max(6, len(c["big"]))))}px;line-height:250px">{c["big"]}</div><div class="nm" id="nm{i}">{c["name"]}</div><div class="ln" id="ln{i}">{c["line"]}</div><div class="nt" id="nt{i}">{c["note"]}</div></div>')
    cell = [(0, 190, 536, 360), (544, 190, 536, 360), (0, 558, 354, 260), (362, 558, 356, 260), (726, 558, 354, 260)]
    th = "".join(f'<div class="th" id="th{i}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background-image:url({pics[i][0]});background-position:{C[i]["focus"][0] * 100}% {C[i]["focus"][1] * 100}%"></div>' for i, (x, y, w, h) in enumerate(cell[:len(C)]))
    dur = HOOK + EACH * len(C) + END; o.mkdir(parents=True, exist_ok=True)
    js = "const C=" + json.dumps([{"f": c["focus"], "b": c["big"], "w": p[2][0], "h": p[2][1]} for c, p in zip(C, pics)]) + f",HOOK={HOOK},EACH={EACH},BH={H};" + JS
    for f, tap in (("page.html", "Link in Bio for All Today's Deals"), ("page-yt.html", "Tap our name for the link"), ("page-fb.html", "Link in the caption"), ("page-tt.html", "Type it into your browser")):
        end = (f'<div class="sc" id="en">{th}<div class="q" id="q">{v["end_q"]}</div><div class="es" id="es">{v["end_sub"]}</div><div class="pill" id="pl">top20dailygolfdeals.com</div>'
               f'<div class="tap" id="tp">{tap}</div>{fo}<div class="ad">#ad</div></div>')
        (o / f).write_text(kit.shell(CSS, body + end, js))
    s = kit.Synth(dur); s.groove(0, dur - .5, .2)
    for i in range(len(C)):                                   # whoosh in, tick down through the years, ding on the year
        t = HOOK + i * EACH; x = s.x(.3); s.put(s.noise(.3, 500, 5000) * (x / .3) * (1 - x / .3) * 3, t - .12, .35)
        for k in range(5): s.hat(t + .05 + k * .075, .3)
        s.bell(84 + i, t + .44, .3, .7)
    for k, m in enumerate((72, 76, 79, 84)): s.bell(m, dur - END + .35 + k * .09, .25, .9)
    s.save(o / "audio.wav"); print(round(dur, 2))


if __name__ == "__main__":
    build(*map(pathlib.Path, sys.argv[1:3]))
