"""Golf-cart short: an animated golfer steps out of a cart and the camera zooms to each piece of gear,
showing the No. 1 deal for it (shoes, shirt, bag, glove, club), then fades to the usual end screen.

All artwork is drawn here (SVG), and the music and hit sound come from make_short.py, so nothing is licensed.

Usage: python3 tools/make_short_cart.py deals.json OUT_DIR [preview_times]
Writes OUT_DIR/short-cart.mp4 (1080x1920, 30 fps).
"""
import html, math, pathlib, subprocess, sys
import numpy as np, cv2
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import make_short as ms  # noqa: E402

ROOT = ms.ROOT
W, H, FPS = ms.W, ms.H, ms.FPS
S = 3                      # scene is drawn at 3x so close-ups stay sharp
SW, SH = W * S, H * S
INTRO, ITEM, OUTRO = 3.6, 3.6, 3.6   # 2 bars each at the beat's 133 BPM, so every zoom lands on a hit
MOVE, CARD_IN, CARD_OUT = 0.6, 0.45, 0.3
GROUND = 1520              # feet / wheel line, in 1080x1920 scene units
GX = 790                   # where the golfer stands
CART_X = 0                 # cart offset once parked
FOCUS_Y = 640              # where the zoomed item sits on screen
CARD_TOP = 1170

# cartoon look: bold black outlines, big round head, big nose, googly eyes
INK = 'stroke="#121212" stroke-width="6" stroke-linejoin="round" stroke-linecap="round" vector-effect="non-scaling-stroke"'
SKIN, SHIRT, PANTS, CAP, HAIR = "#f6c79c", "#e2452f", "#d8c79c", "#ffffff", "#8a5a2b"
# where things are on the standing golfer (relative to his feet)
# short and round: stubby legs, wide round torso, full-size head
LEGS_T = "translate(0,-23) scale(1.4,0.5)"
BODY_SX, BODY_SY, BODY_TY = 1.5, 0.85, 85
HEAD_DY = 160                   # head drops onto the shorter body
GLOVE = (round(123 * BODY_SX), round(BODY_TY - 335 * BODY_SY))
CLUBHEAD = (296, -26)


def golfer_svg(gx):
    g = f'<g transform="translate({gx},{GROUND})">'
    gx_, gy_ = GLOVE
    hx, hy = CLUBHEAD
    g += (f'<path d="M{gx_},{gy_ - 18} L{hx - 12},{hy - 14}" stroke="#121212" stroke-width="14" stroke-linecap="round"/>'
          f'<path d="M{gx_},{gy_ - 18} L{hx - 12},{hy - 14}" stroke="#b8c0c4" stroke-width="7" stroke-linecap="round"/>'
          f'<g transform="translate({hx - 212},{hy + 26})">'
          f'<path d="M168,-58 C192,-84 262,-80 272,-44 C278,-16 258,0 222,2 L176,2 C158,-8 154,-40 168,-58Z" fill="#26282b" {INK}/>'
          '<path d="M186,-52 C206,-66 246,-64 258,-46" stroke="#6b7278" stroke-width="5" fill="none" stroke-linecap="round"/></g>')
    # chunky saddle golf shoes with spikes (toes pointing out)
    for sx, flip in ((-46, -1), (46, 1)):
        g += (f'<g transform="translate({sx},0) scale({flip * (0.8 if flip < 0 else 1.05)},1)">'
              + ''.join(f'<path d="M{x},2 L{x+5},14 L{x+10},2Z" fill="#121212"/>' for x in (-22, 0, 22, 44)) +
              f'<path d="M-34,-48 C-30,-60 10,-62 30,-50 C58,-44 80,-30 80,-10 C80,2 70,6 58,6 L-30,6 C-42,6 -44,-30 -34,-48Z" fill="#ffffff" {INK}/>'
              f'<path d="M-6,-58 C12,-60 28,-54 34,-44 C26,-30 4,-28 -10,-34Z" fill="#121212"/>'
              '<path d="M-34,-6 L80,-6" stroke="#121212" stroke-width="5"/>'
              '<path d="M44,-38 C56,-34 66,-26 70,-16" stroke="#1b7a4a" stroke-width="7" fill="none" stroke-linecap="round"/></g>')
    g += f'<g transform="{LEGS_T}">'
    # baggy pants with creases
    g += (f'<path d="M-74,-305 L-6,-305 L-10,-46 C-26,-40 -50,-40 -66,-46 Z" fill="{PANTS}" {INK}/>'
          f'<path d="M6,-305 L74,-305 L66,-46 C50,-40 26,-40 10,-46 Z" fill="{PANTS}" {INK}/>'
          '<path d="M-40,-280 L-38,-70 M40,-280 L38,-70" stroke="#b5a479" stroke-width="4"/>')
    g += '</g>'
    g += f'<g transform="translate(0,{BODY_TY}) scale({BODY_SX},{BODY_SY})">'
    # belt
    g += (f'<rect x="-80" y="-322" width="160" height="22" rx="6" fill="#2a2a2a" {INK}/>'
          f'<rect x="-14" y="-322" width="28" height="22" rx="3" fill="#e6c35c" {INK}/>')
    # polo with a bit of a belly, collar, buttons, pocket
    g += (f'<path d="M-82,-470 C-150,-440 -170,-340 -104,-304 C-50,-282 50,-282 104,-304 C170,-340 150,-440 82,-470 C50,-486 -50,-486 -82,-470Z" fill="{SHIRT}" {INK}/>'
          '<path d="M16,-470 L16,-420" stroke="#121212" stroke-width="5"/>'
          '<circle cx="16" cy="-450" r="5" fill="#fff" stroke="#121212" stroke-width="3"/><circle cx="16" cy="-428" r="5" fill="#fff" stroke="#121212" stroke-width="3"/>'
          f'<path d="M-36,-482 L0,-466 L-12,-436 L-46,-462Z" fill="{SHIRT}" {INK}/>'
          f'<path d="M36,-482 L0,-466 L12,-436 L46,-462Z" fill="{SHIRT}" {INK}/>'
          '<path d="M34,-412 L70,-412 L68,-378 L36,-378Z" fill="none" stroke="#121212" stroke-width="5" stroke-linejoin="round"/>'
          '<path d="M-110,-372 C-60,-352 40,-350 120,-376" stroke="#b8341f" stroke-width="5" fill="none"/>')
    # right arm (screen left) hanging, fist
    g += (f'<path d="M-80,-468 C-112,-458 -126,-430 -128,-398 L-92,-386 C-90,-414 -86,-440 -80,-468Z" fill="{SHIRT}" {INK}/>'
          f'<path d="M-124,-398 L-94,-390 L-98,-318 L-126,-322Z" fill="{SKIN}" {INK}/>'
          f'<circle cx="-112" cy="-304" r="25" fill="{SKIN}" {INK}/>'
          '<path d="M-124,-310 C-118,-300 -106,-298 -98,-304" stroke="#121212" stroke-width="4" fill="none"/>')
    # left arm (screen right) holding the club, white glove
    g += (f'<path d="M80,-468 C112,-458 126,-430 128,-398 L92,-386 C90,-414 86,-440 80,-468Z" fill="{SHIRT}" {INK}/>'
          f'<path d="M94,-392 L126,-398 L132,-352 L104,-346Z" fill="{SKIN}" {INK}/>'
          f'<path d="M98,-356 C100,-370 140,-372 146,-356 L148,-318 C146,-300 104,-298 100,-316Z" fill="#ffffff" {INK}/>'
          '<path d="M104,-344 L144,-346" stroke="#1b7a4a" stroke-width="7"/>'
          '<path d="M112,-324 L138,-324 M112,-312 L136,-312" stroke="#121212" stroke-width="3"/>')
    g += '</g>'
    # big cartoon head, turned a little toward the hole (screen right)
    g += f'<g transform="translate(0,{HEAD_DY})">'
    g += (f'<rect x="-22" y="-500" width="44" height="34" fill="{SKIN}" {INK}/>'
          f'<ellipse cx="-104" cy="-560" rx="20" ry="28" fill="{SKIN}" {INK}/><ellipse cx="104" cy="-560" rx="20" ry="28" fill="{SKIN}" {INK}/>'
          f'<path d="M-100,-600 C-112,-580 -110,-560 -100,-548 M100,-600 C112,-580 110,-560 100,-548" stroke="{HAIR}" stroke-width="18" stroke-linecap="round" fill="none"/>'
          f'<ellipse cx="0" cy="-566" rx="100" ry="96" fill="{SKIN}" {INK}/>'
          f'<path d="M-104,-590 C-118,-574 -112,-552 -98,-544 L-92,-600Z M104,-590 C118,-574 112,-552 98,-544 L92,-600Z" fill="{HAIR}" {INK}/>'
          # cap: dome + bill + button
          f'<path d="M-98,-608 C-96,-690 96,-690 98,-608 Z" fill="{CAP}" {INK}/>'
          '<path d="M-30,-676 C-36,-650 -36,-626 -30,-610 M30,-676 C36,-650 36,-626 30,-610" stroke="#c9cfd2" stroke-width="4" fill="none"/>'
          f'<path d="M-104,-608 C-60,-622 60,-622 150,-596 C160,-590 156,-578 140,-578 C60,-590 -60,-592 -104,-592Z" fill="{CAP}" {INK}/>'
          '<circle cx="0" cy="-680" r="9" fill="#e2452f" stroke="#121212" stroke-width="4"/>'
          '<g transform="translate(16,0)">'
          # eyes, brows
          '<ellipse cx="-30" cy="-560" rx="27" ry="34" fill="#fff" stroke="#121212" stroke-width="5"/>'
          '<ellipse cx="28" cy="-560" rx="27" ry="34" fill="#fff" stroke="#121212" stroke-width="5"/>'
          '<ellipse cx="-16" cy="-558" rx="9" ry="13" fill="#121212"/><ellipse cx="42" cy="-558" rx="9" ry="13" fill="#121212"/>'
          '<circle cx="-13" cy="-563" r="3" fill="#fff"/><circle cx="45" cy="-563" r="3" fill="#fff"/>'
          '<path d="M-56,-602 C-44,-610 -22,-610 -10,-600 M10,-600 C22,-610 44,-610 56,-602" stroke="#121212" stroke-width="6" fill="none" stroke-linecap="round"/>'
          # big nose
          f'<ellipse cx="10" cy="-520" rx="36" ry="26" fill="{SKIN}" {INK}/>'
          '<ellipse cx="18" cy="-528" rx="10" ry="6" fill="#fff" opacity=".6"/>'
          # cheeks + big open smile
          '<circle cx="-62" cy="-508" r="14" fill="#f29a8a" opacity=".7"/><circle cx="66" cy="-508" r="14" fill="#f29a8a" opacity=".7"/>'
          '<path d="M-56,-494 C-30,-488 30,-488 56,-494 C46,-452 -46,-452 -56,-494Z" fill="#7a1f1f" stroke="#121212" stroke-width="5" stroke-linejoin="round"/>'
          '<path d="M-48,-492 C-20,-487 20,-487 48,-492 L44,-480 C20,-476 -20,-476 -44,-480Z" fill="#fff"/>'
          '<path d="M-22,-462 C-10,-476 14,-476 24,-462 C10,-456 -10,-456 -22,-462Z" fill="#e86a6a"/>'
          '</g></g>')
    return g + "</g>"


def cart_svgs():
    back = ('<g>'
            # canopy posts and white roof
            f'<path d="M336,1310 L326,770" stroke="#121212" stroke-width="20"/><path d="M336,1310 L326,770" stroke="#e9ecee" stroke-width="10"/>'
            f'<path d="M650,1300 L630,780" stroke="#121212" stroke-width="20"/><path d="M650,1300 L630,780" stroke="#e9ecee" stroke-width="10"/>'
            f'<path d="M280,770 C300,728 700,724 722,770 C724,790 710,796 690,794 L310,796 C290,796 276,788 280,770Z" fill="#ffffff" {INK}/>'
            # seat
            f'<rect x="318" y="1106" width="62" height="236" rx="22" fill="#3f8f3a" {INK}/>'
            f'<rect x="330" y="1294" width="246" height="52" rx="20" fill="#357a31" {INK}/>'
            # golf bag strapped on the back
            '<g transform="rotate(-8 210 1130)">'
            + ''.join(f'<path d="M{x},960 L{x+d},{y}" stroke="#121212" stroke-width="12" stroke-linecap="round"/><path d="M{x},960 L{x+d},{y}" stroke="#c7cdd1" stroke-width="5" stroke-linecap="round"/>'
                      f'<path d="M{x+d-14},{y-6} C{x+d-4},{y-22} {x+d+26},{y-22} {x+d+30},{y-4} L{x+d+18},{y+8} L{x+d-10},{y+6}Z" fill="#d9dde0" {INK}/>'
                      for x, d, y in ((176, -20, 846), (206, 0, 826), (236, 22, 840), (256, 40, 870))) +
            f'<path d="M150,950 L270,950 L262,1372 C230,1384 190,1384 158,1372Z" fill="#5b9bd5" {INK}/>'
            f'<rect x="142" y="930" width="136" height="38" rx="14" fill="#2f5d8a" {INK}/>'
            f'<rect x="176" y="1110" width="72" height="130" rx="16" fill="#3b6ea0" {INK}/>'
            '<rect x="200" y="1150" width="24" height="18" rx="4" fill="#121212"/>'
            f'<path d="M268,990 C316,1070 312,1220 262,1306" stroke="#121212" stroke-width="18" fill="none"/><path d="M268,990 C316,1070 312,1220 262,1306" stroke="#2f5d8a" stroke-width="8" fill="none"/>'
            '</g>'
            f'<rect x="116" y="1236" width="230" height="22" rx="8" fill="#2a2a2a" {INK}/>'
            '</g>')
    front = ('<g>'
             f'<path d="M126,1346 L682,1336 C736,1336 748,1380 738,1420 L720,1466 L138,1470 C110,1440 110,1372 126,1346Z" fill="#8cc63f" {INK}/>'
             f'<path d="M556,1344 C598,1244 652,1228 704,1250 C730,1290 744,1320 742,1352 Z" fill="#8cc63f" {INK}/>'
             '<path d="M150,1430 L716,1424" stroke="#5f9a22" stroke-width="10"/>'
             f'<path d="M614,1196 L590,1300" stroke="#121212" stroke-width="12"/>'
             '<ellipse cx="618" cy="1190" rx="48" ry="15" fill="none" stroke="#121212" stroke-width="12" transform="rotate(-20 618 1190)"/>'
             f'<circle cx="730" cy="1384" r="14" fill="#ffe9a8" {INK}/>'
             '</g>')
    wheels = ''.join(f'<circle cx="{x}" cy="{GROUND - 52}" r="56" fill="#26282b" {INK}/><circle cx="{x}" cy="{GROUND - 52}" r="26" fill="#e9ecee" {INK}/>'
                     f'<circle cx="{x}" cy="{GROUND - 52}" r="8" fill="#555"/>' for x in (240, 610))
    return back, front + wheels


def scene_svg():
    """Static landscape behind everything: sky, hills, tree line, fairway, bunker, green."""
    trees = ''.join(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r*1.25:.0f}" fill="{c}"/>'
                    for x, y, r, c in [(-20, 900, 90, "#2e5e38"), (110, 880, 80, "#356a3f"), (230, 905, 95, "#2a5533"),
                                       (380, 890, 70, "#3a7243"), (520, 910, 85, "#2e5e38"), (860, 900, 90, "#2a5533"),
                                       (990, 885, 85, "#356a3f"), (1100, 905, 95, "#2e5e38")])
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            '<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5fa8e6"/><stop offset="1" stop-color="#cfe9f7"/></linearGradient>'
            '<linearGradient id="fw" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7cc35e"/><stop offset="1" stop-color="#3f8f3a"/></linearGradient></defs>'
            f'<rect width="{W}" height="{H}" fill="url(#sky)"/>'
            '<path d="M0,900 C200,820 420,860 600,830 C780,800 940,850 1080,820 L1080,1000 L0,1000Z" fill="#8fb98a"/>'
            + trees +
            f'<path d="M0,960 C300,930 700,950 1080,925 L1080,{H} L0,{H}Z" fill="url(#fw)"/>'
            # mowing stripes
            + ''.join(f'<path d="M{x},{H} L{540 + (x - 540) * 0.18:.0f},960 L{540 + (x + 120 - 540) * 0.18:.0f},960 L{x + 120},{H}Z" fill="#ffffff" opacity=".06"/>'
                      for x in range(-600, 1700, 240)) +
            '<ellipse cx="930" cy="1010" rx="150" ry="34" fill="#9be07a"/>'
            '<ellipse cx="170" cy="1060" rx="120" ry="26" fill="#efe1b5"/>'
            '<ellipse cx="540" cy="1545" rx="520" ry="34" fill="#000" opacity=".12"/>'
            '</svg>')


def clouds_svg():
    c = ''.join(f'<g opacity=".92"><ellipse cx="{x}" cy="{y}" rx="{70*s:.0f}" ry="{30*s:.0f}" fill="#fff"/>'
                f'<ellipse cx="{x+50*s:.0f}" cy="{y-18*s:.0f}" rx="{55*s:.0f}" ry="{36*s:.0f}" fill="#fff"/>'
                f'<ellipse cx="{x+100*s:.0f}" cy="{y}" rx="{60*s:.0f}" ry="{26*s:.0f}" fill="#fff"/></g>'
                for x, y, s in [(60, 330, 1.2), (520, 220, 1.0), (820, 470, 1.4), (300, 620, 0.9), (1180, 300, 1.1), (1500, 560, 1.0)])
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W*1.6:.0f} {H}" width="{W*1.6:.0f}" height="{H}">{c}</svg>'


def card_html(tag, d):
    off = round((1 - d["now"] / d["was"]) * 100)
    return f"""<div style="position:absolute;left:50px;top:{CARD_TOP}px;width:980px;background:#fff;border-radius:44px;
box-shadow:0 30px 70px rgba(0,0,0,.35);padding:40px 46px 38px;border-bottom:14px solid #1b3a27">
<div style="display:flex;justify-content:space-between;align-items:center">
<div style="background:#1b3a27;color:#fff;border-radius:999px;padding:12px 28px;font:800 34px A">#1 {html.escape(tag)} Deal</div>
<div style="background:#db5538;color:#fff;border-radius:22px;padding:10px 24px;font:800 46px A;transform:rotate(-4deg)">{off}% Off</div></div>
<div style="font:800 60px/1.08 A;color:#13201a;margin-top:26px">{html.escape(d['name'])}</div>
<div style="display:flex;align-items:baseline;gap:22px;margin-top:22px">
<div style="font:800 96px A;color:#254d33">{ms.money(d['now'])}</div>
<div style="font:500 46px I;color:#7a8a81;text-decoration:line-through">{ms.money(d['was'])}</div></div>
<div style="font:600 34px I;color:#4d5e55;margin-top:4px">at {html.escape(d['store'])}</div></div>"""


def pick(data):
    L = data.get("lists", {})
    first = lambda k, f=lambda d: True: next((d for d in L.get(k, []) if f(d) and d.get("was")), None)
    stops = [
        ("Golf Shoe", first("shoes"), (GX + 10, GROUND - 26), 3.4),
        ("Golf Shirt", first("apparel", lambda d: (d.get("type") or "").lower() == "polo") or first("apparel"), (GX + 10, GROUND - 250), 2.9),
        ("Golf Bag", first("bags"), (212, 1090), 2.6),
        ("Golf Glove", first("accessories", lambda d: "glove" in ((d.get("type") or "") + " " + d["name"]).lower()), (GX + GLOVE[0], GROUND + GLOVE[1]), 4.0),
        ("Golf Club", first("clubs"), (GX + CLUBHEAD[0], GROUND + CLUBHEAD[1]), 4.0),
    ]
    return [s for s in stops if s[1]]


def rasterize(pages, tmp, scale):
    out = {}
    with sync_playwright() as p:
        b = p.chromium.launch()
        for k, (body, w, h, sc) in pages.items():
            pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=sc)
            pg.set_content(f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{ms.css()}"
                           f"html,body{{width:{w}px;height:{h}px}}</style></head><body>{body}</body></html>")
            pg.wait_for_timeout(120)
            f = tmp / f"{k}.png"
            pg.screenshot(path=str(f), omit_background=True)
            out[k] = cv2.imread(str(f), cv2.IMREAD_UNCHANGED)
            pg.close()
        b.close()
    return out


def comp(base, rgba, x=0, y=0):
    """Alpha-composite rgba onto float base at integer offset (clipped)."""
    h, w = rgba.shape[:2]
    bh, bw = base.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(bw, x + w), min(bh, y + h)
    if x0 >= x1 or y0 >= y1:
        return
    lay = rgba[y0 - y:y1 - y, x0 - x:x1 - x]
    a = lay[:, :, 3:4].astype(np.float32) / 255.0
    region = base[y0:y1, x0:x1]
    region *= 1 - a
    region += lay[:, :, :3].astype(np.float32) * a


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def render(deals_path, out_dir, preview_times=None):
    import json
    data = json.loads(pathlib.Path(deals_path).read_text())
    date = ms.list_date(data)
    total = sum(len(v) for v in data.get("lists", {}).values())
    stops = pick(data)
    out = pathlib.Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    tmp = out / "_cart_layers"; tmp.mkdir(exist_ok=True)
    back, front = cart_svgs()
    svg = lambda body: f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{body}</svg>'
    logo = "data:image/png;base64," + ms.b64(ROOT / "img/top20-logo.png")
    pages = {
        "scene": (scene_svg(), W, H, S),
        "clouds": (clouds_svg(), int(W * 1.6), H, S),
        "cart_back": (svg(back), W, H, S),
        "cart_front": (svg(front), W, H, S),
        "golfer": (svg(golfer_svg(540)), W, H, S),
        "fg": (svg(back + front + golfer_svg(GX)), W, H, S),
        "title": (f"""<div style="position:absolute;left:0;right:0;top:150px;text-align:center;color:#fff;text-shadow:0 6px 24px rgba(0,0,0,.45)">
<img src="{logo}" style="width:190px;height:190px;filter:drop-shadow(0 10px 24px rgba(0,0,0,.4))">
<div style="font:800 92px/1.02 A;margin-top:18px">Today's #1<br>Golf Gear Deals</div>
<div style="display:inline-block;margin-top:22px;background:rgba(27,58,39,.85);border-radius:16px;padding:8px 26px;font:800 48px A">{html.escape(date)}</div></div>""", W, H, 1),
        "foot": (f"""<div style="position:absolute;left:0;right:0;bottom:40px;text-align:center;color:#fff;font:600 32px I;text-shadow:0 3px 12px rgba(0,0,0,.7)">
top20dailygolfdeals.com · {html.escape(date)} · #ad</div>""", W, H, 1),
        "outro": (f"""<div style="position:absolute;left:0;right:0;top:520px;text-align:center;color:#fff">
<img src="{logo}" style="width:440px;height:440px;filter:drop-shadow(0 24px 60px rgba(0,0,0,.6))">
<div style="font:800 92px/1.02 A;margin-top:46px">All {total} Deals</div>
<div style="display:inline-block;margin-top:34px;background:#db5538;border-radius:22px;padding:22px 44px;font:800 58px A">Link in Bio</div>
<div style="font:600 40px I;margin-top:26px;color:#ffd9cf">{html.escape(date)}</div>
<div style="font:500 32px I;margin-top:20px;color:#d5e5da">#ad · We may earn a commission from links.<br>Prices change fast; check the store before you buy.</div></div>""", W, H, 1),
    }
    for i, (tag, d, _, _) in enumerate(stops):
        pages[f"card{i}"] = (card_html(tag, d), W, H, 1)
    L = rasterize(pages, tmp, S)
    # the golfer layer was drawn with feet at x=540; keep it as a cropped sprite
    gol = L["golfer"]
    ys, xs = np.where(gol[:, :, 3] > 0)
    gy0, gy1, gx0, gx1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    sprite = gol[gy0:gy1, gx0:gx1]
    foot_dx, foot_dy = 540 * S - gx0, GROUND * S - gy0          # feet position inside the sprite
    end_bg = ms.background()
    eb_h, eb_w = end_bg.shape[:2]
    end_bg = cv2.resize(end_bg[(eb_h - H) // 2:(eb_h - H) // 2 + H, (eb_w - W) // 2:(eb_w - W) // 2 + W], (W, H))

    n = len(stops)
    starts = [INTRO + i * ITEM for i in range(n)]
    zoom_out = INTRO + n * ITEM
    dur = zoom_out + OUTRO
    wide = ((W / 2, H / 2), 1.0)
    cams = [((x, y), z) for _, _, (x, y), z in stops]

    def camera(tt):
        if tt < INTRO:
            return wide
        k = min(n - 1, int((tt - INTRO) // ITEM)) if tt < zoom_out else n
        t0 = INTRO + k * ITEM
        prev = wide if k == 0 else cams[k - 1]
        target = cams[k] if k < n else wide
        p = ease((tt - t0) / (MOVE if k < n else 0.8))
        (px, py), pz = prev
        (qx, qy), qz = target
        z = math.exp(math.log(pz) + (math.log(qz) - math.log(pz)) * p)
        return ((px + (qx - px) * p, py + (qy - py) * p), z)

    scene_bgr = cv2.cvtColor(L["scene"], cv2.COLOR_BGRA2BGR)

    def scene_region(tt, x0, y0, x1, y1):
        """Scene pixels for the camera window [x0:x1, y0:y1] (S-scale units) at time tt, as float BGR."""
        base = scene_bgr[y0:y1, x0:x1].astype(np.float32)
        cx = int(-((tt * 22 * S) % (W * 0.6 * S)))
        comp(base, L["clouds"], cx - x0, -y0)
        # flag on the green, waving
        fx, fy = 930 * S - x0, 1004 * S - y0
        cv2.line(base, (fx, fy), (fx, fy - 150 * S), (235, 235, 235), 3 * S, cv2.LINE_AA)
        pts = [(fx + u * 70 * S, fy - 150 * S + 8 * S * math.sin(tt * 7 - u * 5) * u) for u in np.linspace(0, 1, 21)]
        pts += [(fx + u * 70 * S, fy - 108 * S + 8 * S * math.sin(tt * 7 - u * 5) * u) for u in np.linspace(1, 0, 21)]
        cv2.fillPoly(base, [np.int32(pts)], (47, 69, 226), cv2.LINE_AA)
        # a golf ball flying across the sky every few seconds
        bt = (tt % 6.0) / 2.2
        if bt < 1:
            for tr in range(8, -1, -1):
                tb = max(0, bt - tr * 0.012)
                tx, ty = (1180 - 1300 * tb) * S - x0, (560 - 420 * math.sin(tb * math.pi)) * S - y0
                cv2.circle(base, (int(tx), int(ty)), int((8 - tr * 0.7) * S), (255, 255, 255), -1, cv2.LINE_AA)
        if tt >= 3.3:  # golfer is standing: everything in front is static
            comp(base, L["fg"], -x0, -y0)
            return base
        # cart rolls in, then the golfer steps out
        cart_dx = int((-900 * (1 - ease(tt / 1.4))) * S) if tt < 1.4 else 0
        bounce = int(4 * S * math.sin(tt * 30)) if tt < 1.4 else 0
        comp(base, L["cart_back"], cart_dx - x0, bounce - y0)
        sp = ease((tt - 1.8) / 1.4)
        seat_x, seat_y = 470 * S + cart_dx, (GROUND - 25) * S + bounce
        stand_x, stand_y = GX * S, GROUND * S
        gxp = seat_x + (stand_x - seat_x) * sp
        gyp = seat_y + (stand_y - seat_y) * sp - 60 * S * math.sin(sp * math.pi)
        spr = sprite
        if sp < 0.6:  # hide the legs below the cart floor while still seated
            top = int(gyp - foot_dy)
            keep = max(0, min(spr.shape[0], 1466 * S - top))
            spr = spr.copy(); spr[keep:, :, 3] = 0
        comp(base, spr, int(gxp - foot_dx) - x0, int(gyp - foot_dy) - y0)
        comp(base, L["cart_front"], cart_dx - x0, bounce - y0)
        return base

    def frame(tt):
        (fx, fy), z = camera(tt)
        cw, ch = W / z * S, H / z * S
        ox = fx * S - cw / 2
        blend = min(1, (z - 1) / 0.3)
        oy = (fy * S - ch / 2) * (1 - blend) + (fy * S - ch * (FOCUS_Y / H)) * blend
        ox = min(max(0, ox), SW - cw); oy = min(max(0, oy), SH - ch)
        x0, y0 = int(ox), int(oy)
        x1, y1 = min(SW, x0 + int(round(cw))), min(SH, y0 + int(round(ch)))
        region = scene_region(tt, x0, y0, x1, y1)
        base = cv2.resize(region, (W, H), interpolation=cv2.INTER_AREA if z < S else cv2.INTER_LINEAR)
        sfx, sfy = (fx * S - x0) * W / cw, (fy * S - y0) * H / ch   # where the item is on screen
        if tt < INTRO:
            a = 1 if tt < INTRO - 0.5 else max(0, (INTRO - tt) / 0.5)
            ms.over(base, L["title"], alpha=min(1, tt / 0.4) * a)
        for i, s in enumerate(starts):
            lt = tt - s
            if not (CARD_IN <= lt <= ITEM):
                continue
            q = lt - CARD_IN
            sc_ = 0.7 + 0.3 * ms.ease_out_back(min(1, q / 0.35))
            a = min(1, q / 0.2)
            dy = 0
            if lt > ITEM - CARD_OUT:
                r = (lt - (ITEM - CARD_OUT)) / CARD_OUT
                a *= 1 - r; dy = 200 * r
            ms.over(base, L[f"card{i}"], alpha=a, scale=sc_, dy=dy, center=(W / 2, CARD_TOP + 260))
            if q < 1.0:  # sparkle around the item being shown
                ms.sparkles(base, sfx, sfy, q, i)
        if tt < zoom_out + 0.6:
            ms.over(base, L["foot"])
        if tt > zoom_out + 0.3:
            q = min(1, (tt - zoom_out - 0.3) / 0.6)
            base = base * (1 - q) + end_bg * q
            lt = tt - zoom_out - 0.5
            if lt > 0:
                sc_ = 0.7 + 0.3 * ms.ease_out_back(min(1, lt / 0.6))
                ms.over(base, L["outro"], alpha=min(1, lt / 0.4), scale=sc_, center=(W / 2, 900))
        return np.clip(base, 0, 255).astype(np.uint8)

    if preview_times:
        paths = []
        for tt in preview_times:
            p = out / f"cart_preview_{tt:05.2f}.jpg"
            cv2.imwrite(str(p), frame(tt), [cv2.IMWRITE_JPEG_QUALITY, 88])
            paths.append(str(p))
        return paths

    wav = out / "short-cart-music.wav"
    ms.music(wav, dur, starts)
    tmpmp4 = out / "short-cart.tmp.mp4"
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                             "-r", str(FPS), "-i", "-", "-i", str(wav), "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                             "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                             "-shortest", "-movflags", "+faststart", str(tmpmp4)], stdin=subprocess.PIPE)
    for fi in range(int(dur * FPS)):
        proc.stdin.write(frame(fi / FPS).tobytes())
    proc.stdin.close()
    if proc.wait() == 0:
        tmpmp4.rename(out / "short-cart.mp4")
    wav.unlink(missing_ok=True)
    return [str(out / "short-cart.mp4")]


if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "deals.json")
    dst = sys.argv[2] if len(sys.argv) > 2 else str(ROOT / "short")
    prev = [float(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else None
    print("\n".join(render(src, dst, prev)))
