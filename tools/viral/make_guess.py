"""'Guess the price' video: three real deals from the day's list, three choices each, then the real price.
Usage: python3 tools/viral/make_guess.py deals.json OUT_DIR PHOTO_DIR [POST_DATE]   (then tools/viral/film.js; it prints the duration and the three deals)
PHOTO_DIR holds one real product photo per deal and photos.json; the deals named there are the rounds, in that order.
With fewer than three photos it suggests deals and stops, so you know which photos to look for.
"""
import base64, datetime, html, json, pathlib, sys
import kit
ROUND, REVEAL, OUTRO = 5.2, 3.5, 2.6
COLORS = ["#1f7ad1", "#c8372d", "#0f7a58"]


def photo(name, photos):
    """The real product picture, on a white card. DJ's rule: a photo from the maker or the store with the deal, never a drawing."""
    f = photos / photos_index(photos)[name]["file"]
    kind = {".jpg": "jpeg", ".jpeg": "jpeg", ".png": "png", ".webp": "webp"}[f.suffix.lower()]
    return f'<img src="data:image/{kind};base64,{base64.b64encode(f.read_bytes()).decode()}">'


def photos_index(photos):
    """photos.json: {deal name: {"file", "source" (page it came from), "permission" (whose terms allow it, or "none found")}}"""
    p = photos / "photos.json"
    return json.loads(p.read_text()) if p.exists() else {}


def pick(data, post=None):
    """The best real markdown of each type, changing with the date so repeats are rare."""
    day = datetime.date.fromisoformat(post or data["date"]).toordinal()
    want = [("clubs", "driver", lambda d: d.get("type") == "Driver"), ("shoes", "shoe", lambda d: True), ("bags", "bag", lambda d: True), ("apparel", "polo", lambda d: d.get("type") == "Polo")]
    skip = 1 + day % 3                       # the driver always leads; one of the others sits out
    out = []
    for i, (lst, kind, ok) in enumerate(want):
        c = [d for d in data["lists"].get(lst, []) if ok(d) and d.get("was") and d["now"] >= 25][:5]
        if i != skip and c:
            out.append((kind, c[day % len(c)]))
    return out, day


def choices(d, seed):
    now, was = d["now"], d["was"]
    cents = round(now % 1, 2)             # decoys end like the real price, so the cents don't give it away
    r = lambda v: (int(v // 10 * 10) + 9 if now >= 100 else int(v)) + cents
    lo, hi = r(now * .68), r(now * 1.36 if now * 1.36 < was - 5 else (now + was) / 2)
    opts = [lo, hi]; opts.insert([1, 0, 2][seed % 3], now)
    return opts, [1, 0, 2][seed % 3]


def build(path, out, photos, post=None):
    data = json.loads(pathlib.Path(path).read_text()); picks, day = pick(data, post)
    have = photos_index(photos)
    if len(have) < 3:
        sys.exit("needs three product photos. Suggested deals:\n" + "\n".join(f'{d["name"]}  {d["url"]}' for _, d in picks))
    by_name = {d["name"]: d for v in data["lists"].values() for d in v}
    picks = [(None, by_name[n]) for n in have]           # a KeyError here means the deal has left the list
    date = datetime.date.fromisoformat(data["date"]).strftime("%m/%d/%Y")
    n = len(picks); dur = n * ROUND + OUTRO; money = lambda v: f"${v:,.2f}"
    rounds, meta = "", []
    for i, (kind, d) in enumerate(picks):
        opts, good = choices(d, day + i); off = round(100 * (1 - d["now"] / d["was"])); meta.append(good)
        rounds += (f'<div class="r" id="r{i}" style="background:{COLORS[i]}"><div class="n">{i + 1} of {n}</div><div class="ic" id="ic{i}">{photo(d["name"], photos)}</div>'
                   f'<div class="nm"{" style=font-size:46px" if len(d["name"]) > 44 else ""}>{html.escape(d["name"])}</div><div class="was">Was {money(d["was"])}. Now?</div>'
                   + "".join(f'<div class="o" id="o{i}{k}"><b>{"ABC"[k]}</b>{money(v)}</div>' for k, v in enumerate(opts))
                   + f'<div class="bar"><i id="b{i}"></i></div><div class="off" id="f{i}">{off}% Off<small>at {html.escape(d["store"])}</small></div></div>')
    css = """.r,#end{position:absolute;inset:0;opacity:0;text-align:center}.h{position:absolute;left:0;right:0;top:170px;text-align:center;font:900 100px/1 A;color:#ffd84a}
.n{position:absolute;left:0;right:0;top:272px;font:700 40px A}.ic{position:absolute;left:190px;top:350px;width:700px;height:440px;background:#fff;border:8px solid #121212;border-radius:36px;display:flex;align-items:center;justify-content:center;overflow:hidden}.ic img{width:100%;height:100%;object-fit:contain}
.nm{position:absolute;left:70px;right:70px;top:810px;height:130px;display:flex;align-items:center;justify-content:center;font:800 58px/1.08 A}.was{position:absolute;left:0;right:0;top:952px;font:600 50px A}
.o{position:absolute;left:150px;width:780px;height:130px;border-radius:26px;background:#fff;color:#121212;font:900 72px/130px A;border:8px solid #121212;line-height:114px}.o b{position:absolute;left:34px;color:#8b9590}
.bar{position:absolute;left:150px;width:780px;top:1512px;height:22px;border-radius:11px;background:rgba(0,0,0,.3);overflow:hidden}.bar i{display:block;height:100%;background:#ffd84a}
.off{position:absolute;left:0;right:0;top:1500px;font:900 84px/1 A;color:#ffd84a;opacity:0}.off small{display:block;font:600 38px A;color:#fff;margin-top:8px}
.foot{position:absolute;left:0;right:0;bottom:52px;text-align:center;font:600 30px A;color:rgba(255,255,255,.9)}#end{background:#0f3b2a}""" + "".join(f'.o:nth-of-type(n)#o{i}{k}{{top:{1040 + k * 152}px}}' for i in range(n) for k in range(3))
    end = (f'<div id="end"><img src="{kit.LOGO()}" style="width:360px;margin-top:390px"><div style="font:900 118px/1 A;margin-top:46px">How many<br>did you get?</div>'
           '<div style="font:700 52px A;margin-top:36px;color:#ffd84a">Which one fooled you?</div>'
           '<div style="display:inline-block;margin-top:44px;background:#db5538;border-radius:22px;padding:22px 34px;font:800 48px A">Link in Bio for All Today\'s Deals</div></div>')
    foot = f'<div class="foot" id="foot">Prices listed {date}; check the store. top20dailygolfdeals.com &nbsp;#ad</div>'
    js = f"""const N={n},R={ROUND},V={REVEAL},G={json.dumps(meta)};function draw(t){{const k=Math.min(N-1,Math.floor(t/R)),u=t-k*R,fin=t>=N*R;
 for(let i=0;i<N;i++){{$('r'+i).style.opacity=!fin&&i==k?1:0;if(i!=k)continue;const s=i==0&&t<.3?1:back(u/.3);
  $('ic'+i).style.transform=`scale(${{.4+.6*s}}) rotate(${{1.2*Math.sin(t*4)}}deg)`;$('b'+i).style.width=100*cl(1-(u-.4)/(V-.4))+'%';$('b'+i).parentNode.style.opacity=u<V?1:0;
  for(let j=0;j<3;j++){{const e=$('o'+i+j),q=(i==0&&t<.3)?1:back((u-.15-.1*j)/.25),good=j==G[i],rv=u>=V;e.style.opacity=q>0.02?(rv&&!good?.28:1):0;
   e.style.background=rv&&good?'#ffd84a':'#fff';e.style.transform=`scale(${{(.7+.3*q)*(rv&&good?1+.1*back((u-V)/.25):1)}})`}}
  $('f'+i).style.opacity=u>=V?1:0;$('f'+i).style.transform=`scale(${{.5+.5*back((u-V)/.3)}})`}}
 $('hd').style.opacity=fin?0:1;$('end').style.opacity=fin?1:0;$('end').style.transform=`scale(${{.92+.08*back((t-N*R)/.3)}})`}}"""
    out.mkdir(parents=True, exist_ok=True)
    (out / "page.html").write_text(kit.shell(css, rounds + '<div class="h" id="hd">Guess the price</div>' + end + foot, js))
    s = kit.Synth(dur); s.groove(0, n * ROUND)
    for i in range(n):
        t = i * ROUND
        for q in (REVEAL - 1.5, REVEAL - 1.0, REVEAL - .5):
            x = s.x(.05); s.put(kit.np.sin(2 * kit.np.pi * 1500 * x) * kit.np.exp(-x / .012), t + q, .35)
        for j, m in enumerate((79, 84, 88)): s.bell(m, t + REVEAL + j * .07, .32)
        if i: s.put(s.noise(.25, 800, 7000) * kit.np.sin(kit.np.pi * s.x(.25) / .25), t - .15, .25)
    for j, m in enumerate((72, 76, 79, 84)): s.bell(m, n * ROUND + j * .09, .28, 1.4)
    s.save(out / "audio.wav")
    print(json.dumps({"duration": dur, "date": date, "deals": [{k: d[k] for k in ("name", "now", "was", "store")} for _, d in picks]}, indent=1))


if __name__ == "__main__":
    build(sys.argv[1], pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3]), *sys.argv[4:5])
