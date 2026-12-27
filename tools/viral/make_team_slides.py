"""Carousel for a product that comes in many versions: cover, two versions per slide, end, then one card for X.
Usage: python3 tools/viral/make_team_slides.py SET_DIR OUT_DIR   (then node tools/viral/shoot_slides.js OUT_DIR)
set.json has 8 "teams" (photo on white, name, look, color). Photos: the maker's own, never drawings.
"""
import json, pathlib, sys
from make_tour_slides import CSS, LOGO, foot, photo


def build(d):
    s = json.loads((d / "set.json").read_text()); T = s["teams"]
    im = [photo(d / t["photo"]) for t in T]
    # The head fills 15-82% across and 36-83% down each square photo: scale it to fit the box, never cropped.
    def ph(i, x, y, w, h):
        z = min(h * 0.9 / 0.47, w * 0.9 / 0.67)
        return (f'<div class="ph" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:#fff url({im[i]}) '
                f'{w / 2 - z * 0.485:.0f}px {h / 2 - z * 0.595:.0f}px/{z:.0f}px no-repeat"></div>')
    grid = lambda y, h: "".join(ph(i, (i % 4) * 272, y + (i // 4) * (h + 8), 264, h) for i in range(8))
    head = "<br>".join(s["cover"])
    out = [f'<div class="s" style="background:#0f3b2a">{ph(0, 0, 0, 536, 400)}{ph(1, 544, 0, 536, 400)}{ph(2, 0, 408, 536, 400)}{ph(3, 544, 408, 536, 400)}'
           f'<div class="t" style="top:850px"><h1>{head}</h1><p style="font:600 42px/1.25 A;color:#ffd84a;margin-top:28px">{s["cover_sub"]}</p></div>{foot(s["swipe"])}</div>']
    for i in range(0, 8, 2):
        half = "".join(f'{ph(j, 0, k * 620, 1080, 440)}<div style="position:absolute;left:0;right:0;top:{k * 620 + 440}px;height:172px;background:{T[j]["color"]};padding:24px 70px">'
                       f'<div style="font:900 72px/1 A;letter-spacing:-1px">{T[j]["name"]}</div><div style="font:600 40px/1.2 A;margin-top:12px;white-space:nowrap">{T[j]["look"]}</div></div>'
                       for k, j in enumerate((i, i + 1)))
        out.append(f'<div class="s">{half}<div class="foot" style="bottom:12px"><span><b style="font-weight:800;font-size:42px;color:#fff">top20dailygolfdeals.com</b><br>{s["foot"]}</span>{LOGO}</div></div>')
    out.append(f'<div class="s" style="background:#0f3b2a">{grid(0, 230)}<div class="t" style="top:520px"><h2 style="white-space:normal">{s["end_q"]}</h2>'
               f'<p style="font:600 46px/1.3 A;color:#ffd84a;margin-top:30px">{s["end_sub"]}</p>'
               '<div style="display:inline-block;margin-top:34px;background:#fff;color:#0f3b2a;border-radius:20px;padding:22px 34px;font:900 60px A;white-space:nowrap">top20dailygolfdeals.com</div></div>'
               f'{foot("Link in Bio for All Today's Deals &nbsp; #ad", 0)}</div>')
    cells = "".join(f'{ph(i, (i % 2) * 544, 270 + (i // 2) * 250, 536, 176)}<div style="position:absolute;left:{(i % 2) * 544}px;top:{446 + (i // 2) * 250}px;width:536px;height:66px;'
                    f'background:{t["color"]};font:900 44px/66px A;padding-left:28px">{t["name"]}</div>' for i, t in enumerate(T))
    out.append(f'<div class="s" style="background:#0f3b2a"><div class="t" style="top:42px"><h1 style="font-size:100px">{head}</h1></div>{cells}'
               f'<div style="position:absolute;right:40px;top:60px">{LOGO.replace("<img", "<img width=120")}</div><div class="foot" style="bottom:30px;font-size:24px"><span><b style="font-size:34px;color:#fff">top20dailygolfdeals.com</b> &nbsp; {s["x_foot"]}</span></div></div>')
    return "".join(out)


if __name__ == "__main__":
    d, o = map(pathlib.Path, sys.argv[1:3]); o.mkdir(parents=True, exist_ok=True)
    (o / "slides.html").write_text(f"<!DOCTYPE html><meta charset=utf-8><style>{CSS}</style>{build(d)}")
