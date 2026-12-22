"""Carousel: five 2027 drivers already spotted on tour. Facts from Golf Monthly, 12/17/2026. Drawings are generic, not product photos.
Usage: python3 tools/viral/make_drivers.py OUT_DIR  -> OUT_DIR/slides.html (then node tools/viral/shoot_slides.js OUT_DIR)
"""
import base64, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
b64 = lambda p: base64.b64encode((ROOT / p).read_bytes()).decode()
DATE = "12/23/2026"
D = [("Cobra SVT", "#2f8be0", "Rickie Fowler", "had the SVT X at the Hero World Challenge.", "Official: arrives January 2027",
      "The face is 3D-printed titanium, a first for Cobra."),
     ("Ping G450", "#e2452f", "Tyrrell Hatton", "won the DP World Tour Championship with it.", "No launch date announced",
      "Four heads are on golf's approved list, including a mini driver."),
     ("Callaway Quantum 2", "#8a5cf0", "Xander Schauffele", "played one at the Hero World Challenge.", "No launch date announced",
      "Seven versions are listed so far, including a mini driver."),
     ("TaylorMade Qi4D DRS", "#16a37b", "Nelly Korda", "used it at the Grant Thornton Invitational.", "Store release not confirmed",
      "TaylorMade hasn't said whether you'll be able to buy it."),
     ("PXG Raptor", "#cf8600", "Aldrich Potgieter", "had one at the Bank of Utah Championship.", "No launch date announced",
      "The first version was approved in September.")]


def driver(c, s=1.0):
    return (f'<svg viewBox="0 0 700 420" width="{700 * s:.0f}" height="{420 * s:.0f}"><g stroke="#0b0f0d" stroke-width="10" stroke-linejoin="round" stroke-linecap="round">'
            '<path d="M560,0 L470,190" stroke="#0b0f0d" stroke-width="40"/><path d="M560,0 L470,190" stroke="#cfd6da" stroke-width="22"/>'
            '<path d="M455,165 L505,188 L480,250 L425,225Z" fill="#3a4147"/>'
            '<path d="M70,300 C60,180 190,110 330,130 C430,144 520,190 530,270 C536,330 500,372 430,380 L160,384 C104,382 74,350 70,300Z" fill="#1b2024"/>'
            f'<path d="M110,290 C110,200 210,150 325,162 C410,172 478,206 490,262 C400,226 210,232 110,290Z" fill="{c}"/></g>'
            f'<path d="M100,330 C220,300 400,300 512,322" stroke="{c}" stroke-width="12" fill="none" stroke-linecap="round"/>'
            '<path d="M170,214 C230,178 300,174 350,182" stroke="#fff" stroke-width="12" opacity=".55" fill="none" stroke-linecap="round"/></svg>')


CSS = f"""@font-face{{font-family:A;src:url(data:font/ttf;base64,{b64('tools/fonts/Archivo.ttf')});font-weight:100 900}}
*{{margin:0;box-sizing:border-box}}body{{width:1080px;font-family:A;color:#fff;background:#0c1310}}
.s{{width:1080px;height:1350px;position:relative;overflow:hidden;padding:84px 80px}}
.foot{{position:absolute;left:80px;right:80px;bottom:52px;display:flex;justify-content:space-between;align-items:center;font:600 30px A;color:#b9c7bf}}.foot img{{width:84px}}
h1{{font:900 132px/.96 A;letter-spacing:-3px}}h2{{white-space:nowrap;font:900 84px/.98 A;letter-spacing:-2px}}"""
foot = lambda r: f'<div class="foot"><span>{r}</span><img src="data:image/png;base64,{b64("img/top20-logo.png")}"></div>'


def slides():
    out = [f'<div class="s" style="background:#0f3b2a"><h1>5 new drivers<br>the pros<br>already have</h1>'
           '<p style="font:600 50px/1.25 A;color:#ffd84a;margin-top:40px">And you can\'t buy yet.</p>'
           f'<div style="position:absolute;right:-90px;bottom:120px;transform:rotate(-8deg)">{driver("#ffd84a", 1.25)}</div>{foot(DATE + " &nbsp; Swipe")}</div>']
    for i, (n, c, who, did, when, fact) in enumerate(D, 1):
        out.append(f'<div class="s"><div style="position:absolute;inset:0 0 auto 0;height:560px;background:{c}"></div>'
                   f'<div style="position:relative;height:476px"><span style="font:900 260px/.8 A;color:rgba(0,0,0,.22)">{i}</span>'
                   f'<div style="position:absolute;right:-20px;top:40px">{driver("#f4f6f5", 1.0)}</div></div>'
                   f'<h2 style="position:relative;margin-top:60px">{n}</h2>'
                   f'<p style="font:500 50px/1.28 A;margin-top:34px"><b style="font-weight:800">{who}</b> {did}</p>'
                   f'<p style="font:500 40px/1.35 A;color:#b9c7bf;margin-top:28px">{fact}</p>'
                   f'<div style="display:inline-block;margin-top:36px;border:5px solid {c};border-radius:16px;padding:12px 26px;font:800 38px A">{when}</div>{foot("Source: Golf Monthly, 12/17/2026")}</div>')
    out.append(f'<div class="s" style="background:#db5538"><h1 style="font-size:118px">New drivers coming?<br>Watch the old ones.</h1>'
               '<p style="font:600 52px/1.3 A;margin-top:44px">We track markdowns on golf gear every day, drivers included.</p>'
               '<div style="display:inline-block;margin-top:56px;background:#fff;color:#0f3b2a;border-radius:20px;padding:22px 34px;font:900 44px A;white-space:nowrap">Link in Bio for All Today\'s Deals</div>'
               f'<p style="font:700 46px A;margin-top:60px">Which one are you waiting for, 1 to 5?</p>{foot("<span style=color:#fff>top20dailygolfdeals.com &nbsp; #ad</span>")}</div>')
    return out


def x_card():
    rows = ''.join(f'<div style="display:flex;align-items:center;gap:34px;background:{c};border-radius:22px;padding:16px 32px;margin-top:20px;height:178px"><div style="font:900 90px A;width:64px">{i}</div>'
                   f'<div><div style="font:900 56px/1.05 A">{n}</div><div style="font:600 36px/1.25 A;margin-top:6px">{who}</div></div></div>' for i, (n, c, who, *_ ) in enumerate(D, 1))
    return f'<div class="s" style="background:#0f3b2a;padding:58px 64px"><h2 style="font-size:76px;white-space:normal">5 new drivers already spotted on tour</h2>{rows}{foot("Source: Golf Monthly, 12/17/2026")}</div>'


if __name__ == "__main__":
    o = pathlib.Path(sys.argv[1]); o.mkdir(parents=True, exist_ok=True)
    (o / "slides.html").write_text(f"<!DOCTYPE html><meta charset=utf-8><style>{CSS}</style>" + "".join(slides()) + x_card())
