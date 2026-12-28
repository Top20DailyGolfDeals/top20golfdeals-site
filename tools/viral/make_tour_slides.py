"""Carousel: clubs tour pros won with, or new clubs, on real brand press photos. One set = one folder with set.json and its photos.
Usage: python3 tools/viral/make_tour_slides.py SET_DIR OUT_DIR   (then node tools/viral/shoot_slides.js OUT_DIR)
Slides: cover, one per club, end, then one single-image card for X, then the last slide for TikTok.
"""
import base64, io, json, pathlib, sys
from PIL import Image, ImageOps
ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
b64 = lambda p: base64.b64encode((ROOT / p).read_bytes()).decode()


def photo(p):
    im = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
    if im.width < 1080:
        im = im.resize((1080, round(im.height * 1080 / im.width)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, "JPEG", quality=93)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


CSS = f"""@font-face{{font-family:A;src:url(data:font/ttf;base64,{b64('tools/fonts/Archivo.ttf')});font-weight:100 900}}
*{{margin:0;box-sizing:border-box}}body{{width:1080px;font-family:A;color:#fff;background:#0c1310}}
.s{{width:1080px;height:1350px;position:relative;overflow:hidden}}.ph{{background-size:cover;position:absolute}}
.foot{{position:absolute;left:70px;right:70px;bottom:40px;display:flex;justify-content:space-between;align-items:center;font:600 30px A;color:#c3cfc8}}.foot img{{width:84px}}
.t{{position:absolute;left:70px;right:70px}}h1{{font:900 116px/.98 A;letter-spacing:-3px;white-space:nowrap}}h2{{font:900 92px/1 A;letter-spacing:-2px;white-space:nowrap}}"""
LOGO = f'<img src="data:image/png;base64,{b64("img/top20-logo.png")}">'
# The website address is on every slide (DJ, 12/27/2026).
foot = lambda s, site=1: f'<div class="foot"><span>{"<b style=font-weight:800;font-size:42px;color:#fff>top20dailygolfdeals.com</b><br>" if site else ""}{s}</span>{LOGO}</div>'


def build(d):
    s = json.loads((d / "set.json").read_text()); C = s["clubs"]
    im = [photo(d / c["photo"]) for c in C]
    ph = lambda i, x, y, w, h: f'<div class="ph" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background-image:url({im[i]});background-position:{C[i]["pos"]}"></div>'
    grid = lambda y, a, b: ph(0, 0, y, 536, a) + ph(1, 544, y, 536, a) + ph(2, 0, y + a + 8, 354, b) + ph(3, 362, y + a + 8, 356, b) + ph(4, 726, y + a + 8, 354, b)
    series = f'<div style="position:absolute;left:70px;top:738px;background:#ffd84a;color:#0f3b2a;border-radius:16px;padding:17px 26px;font:900 40px/1 A">{s["series"]}</div>' if "series" in s else ""
    out = [f'<div class="s" style="background:#0f3b2a">{grid(0, 440, 330)}<div class="t" style="top:828px"><h1>{"<br>".join(s["cover"])}</h1>'
           f'<p style="font:600 42px/1.25 A;color:#ffd84a;margin-top:28px">{s["cover_sub"]}</p></div>{series}{foot(s.get("swipe", "Swipe to see who used them"))}</div>']
    for i, c in enumerate(C):
        out.append(f'<div class="s">{ph(i, 0, 0, 1080, 720)}<div style="position:absolute;top:720px;left:0;right:0;height:14px;background:{c["color"]}"></div>'
                   f'<div style="position:absolute;left:70px;top:664px;background:{c["color"]};border-radius:18px;padding:18px 32px;font:900 52px/1 A">{c.get("chip") or f"{i + 1} &nbsp;{c['kind']}"}</div>'
                   f'<div class="t" style="top:790px"><h2 style="font-size:{c.get('size', 92)}px">{c["name"]}</h2><p style="font:500 50px/1.26 A;margin-top:24px"><b style="font-weight:800">{c["who"]}</b> {c["did"]}</p>'
                   f'<p style="font:500 38px/1.35 A;color:#c3cfc8;margin-top:22px">{c["fact"]}</p></div>{foot("Photo: " + c["credit"])}</div>')
    if "list" in s:  # clubs with no press photo: a plain list, never a drawing
        L = s["list"]
        rows = "".join(f'<div style="border-top:3px solid #2a4438;padding:15px 0"><div style="font:800 48px/1.1 A">{n}</div><div style="font:600 36px/1.25 A;color:#ffd84a;margin-top:6px">{w}</div></div>' for n, w in L["rows"])
        out.append(f'<div class="s"><div class="t" style="top:70px"><h1>{L["title"]}</h1><div style="margin-top:36px">{rows}</div></div>{foot(L["foot"])}</div>')
    out.append(f'<div class="s" style="background:#0f3b2a">{grid(0, 300, 220)}<div class="t" style="top:590px"><h2 style="white-space:normal">{s["end_q"]}</h2>'
               '<p style="font:600 46px/1.3 A;color:#ffd84a;margin-top:34px">' + s.get("end_sub", "Check out our Top 20 golf deals, new every morning.") + '</p>'
               '<div style="display:inline-block;margin-top:38px;background:#fff;color:#0f3b2a;border-radius:20px;padding:22px 34px;font:900 60px A;white-space:nowrap">top20dailygolfdeals.com</div>'
               + (f'<p style="font:800 40px/1.25 A;margin-top:30px">{s["follow"]}</p>' if "follow" in s else "") + '</div>'
               f'{foot("Link in Bio for All Today's Deals &nbsp; #ad", 0)}</div>')
    # TikTok has no working link anywhere, profile included (DJ, 12/27/2026): its last slide says to type the address.
    tiktok = out[-1].replace("Link in Bio for All Today's Deals", "Type it into your browser")
    rows = "".join(f'<div style="position:absolute;left:0;right:0;top:{250 + (len(C) - 1 - i if s.get("countdown") else i) * 194}px;height:186px;background:#16251e">{ph(i, 0, 0, 330, 186)}<div style="position:absolute;left:366px;top:36px"><div style="font:900 54px/1.05 A;white-space:nowrap">{"" if s.get("countdown") else f"{i + 1}. "}{c.get("short", c["name"])}</div>'
                   f'<div style="font:600 38px/1.25 A;color:#ffd84a;margin-top:8px">{c.get("x_line", c["who"])}</div></div></div>' for i, c in sorted(enumerate(C), reverse=bool(s.get("countdown"))))
    out.append(f'<div class="s" style="background:#0f3b2a"><div class="t" style="top:42px"><h2 style="font-size:84px">{"<br>".join(s["cover"])}</h2></div>{rows}'
               f'<div style="position:absolute;right:40px;top:60px" class="x">{LOGO.replace("<img", "<img width=120")}</div><div class="foot" style="bottom:36px;font-size:24px"><span><b style="font-size:34px;color:#fff">top20dailygolfdeals.com</b> &nbsp; {s.get("photo_credit") or "Photos: " + ", ".join(c["credit"] for c in C)}</span></div></div>')
    return "".join(out + [tiktok])


if __name__ == "__main__":
    d, o = map(pathlib.Path, sys.argv[1:3]); o.mkdir(parents=True, exist_ok=True)
    (o / "slides.html").write_text(f"<!DOCTYPE html><meta charset=utf-8><style>{CSS}</style>{build(d)}")
