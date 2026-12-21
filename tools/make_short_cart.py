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
S = 2                      # scene is drawn at 2x so close-ups stay sharp
SW, SH = W * S, H * S
INTRO, ITEM, OUTRO = 3.6, 3.6, 3.6   # 2 bars each at the beat's 133 BPM, so every zoom lands on a hit
MOVE, CARD_IN, CARD_OUT = 0.6, 0.45, 0.3
GROUND = 1520              # feet / wheel line, in 1080x1920 scene units
GX = 720                   # where the golfer stands
CART_X = 0                 # cart offset once parked
FOCUS_Y = 640              # where the zoomed item sits on screen
CARD_TOP = 1170

# golfer anatomy (relative to feet centre, y up negative)
SKIN, SHIRT, PANTS, CAP = "#d9a57b", "#2f7fcf", "#d7c7a0", "#1b3a27"


def golfer_svg(gx):
    g = f'<g transform="translate({gx},{GROUND})">'
    # club (behind the gloved hand)
    g += ('<line x1="118" y1="-392" x2="196" y2="-34" stroke="#9aa3a8" stroke-width="7" stroke-linecap="round"/>'
          '<line x1="114" y1="-410" x2="128" y2="-340" stroke="#222" stroke-width="13" stroke-linecap="round"/>'
          '<path d="M170,-46 C196,-62 246,-58 262,-34 C270,-18 258,-2 230,0 L178,0 C164,-6 160,-30 170,-46Z" fill="#1d1f22"/>'
          '<path d="M184,-40 C204,-50 236,-48 248,-34" stroke="#5b6168" stroke-width="5" fill="none"/>')
    # legs
    g += (f'<path d="M-58,-345 L-8,-345 L-14,-28 L-50,-28 Z" fill="{PANTS}"/>'
          f'<path d="M8,-345 L58,-345 L50,-28 L14,-28 Z" fill="{PANTS}"/>'
          '<path d="M-2,-340 L2,-340 L2,-200 L-2,-200Z" fill="#b9a87f"/>')
    # shoes
    for sx, flip in ((-32, -1), (32, 1)):
        g += (f'<g transform="translate({sx},0) scale({flip},1)">'
              '<path d="M-26,-34 L22,-34 C40,-30 62,-20 66,-6 L66,0 L-30,0 L-30,-24Z" fill="#ffffff" stroke="#c9d3cc" stroke-width="2"/>'
              '<path d="M-30,-6 L66,-6 L66,2 L-30,2Z" fill="#20302a"/>'
              '<path d="M0,-30 L30,-12" stroke="#1b7a4a" stroke-width="6" stroke-linecap="round"/>'
              '<path d="M-4,-33 L18,-33" stroke="#9aa59f" stroke-width="3"/></g>')
    # belt + torso
    g += ('<rect x="-64" y="-360" width="128" height="18" rx="4" fill="#1d1f22"/><rect x="-12" y="-358" width="22" height="14" rx="2" fill="#c9b37a"/>'
          f'<path d="M-66,-360 L-72,-560 C-70,-585 -50,-594 -30,-598 L30,-598 C50,-594 70,-585 72,-560 L66,-360 Z" fill="{SHIRT}"/>'
          '<path d="M-22,-598 L0,-560 L22,-598 L12,-606 L0,-590 L-12,-606Z" fill="#ffffff"/>'
          '<path d="M0,-560 L0,-500" stroke="#2669ad" stroke-width="4"/><circle cx="0" cy="-542" r="4" fill="#fff"/><circle cx="0" cy="-516" r="4" fill="#fff"/>'
          '<path d="M38,-540 L58,-540" stroke="#ffffff" stroke-width="5" stroke-linecap="round" opacity=".7"/>')
    # arms: right arm hangs, left arm bent holding the club
    g += (f'<path d="M-66,-585 C-90,-575 -100,-545 -100,-505 L-74,-498 C-72,-530 -70,-560 -66,-585Z" fill="{SHIRT}"/>'
          f'<path d="M-98,-506 L-76,-500 L-82,-388 L-104,-392Z" fill="{SKIN}"/>'
          f'<ellipse cx="-94" cy="-376" rx="17" ry="21" fill="{SKIN}"/>'
          f'<path d="M66,-585 C90,-575 102,-545 104,-505 L78,-498 C76,-530 72,-560 66,-585Z" fill="{SHIRT}"/>'
          f'<path d="M78,-504 L102,-506 L128,-400 L104,-392Z" fill="{SKIN}"/>'
          '<rect x="98" y="-412" width="40" height="50" rx="16" fill="#ffffff" stroke="#c9d3cc" stroke-width="2"/>'
          '<path d="M104,-396 L132,-396" stroke="#1b7a4a" stroke-width="5"/>')
    # neck + head + cap
    g += (f'<rect x="-15" y="-632" width="30" height="36" fill="{SKIN}"/>'
          f'<circle cx="0" cy="-682" r="52" fill="{SKIN}"/>'
          f'<ellipse cx="-51" cy="-676" rx="9" ry="14" fill="{SKIN}"/><ellipse cx="51" cy="-676" rx="9" ry="14" fill="{SKIN}"/>'
          '<circle cx="-18" cy="-680" r="5" fill="#2a2a2a"/><circle cx="18" cy="-680" r="5" fill="#2a2a2a"/>'
          '<path d="M-16,-654 Q0,-642 16,-654" stroke="#7a3d2a" stroke-width="4" fill="none" stroke-linecap="round"/>'
          f'<path d="M-54,-700 C-54,-748 54,-748 54,-700 Z" fill="{CAP}"/>'
          f'<ellipse cx="0" cy="-700" rx="66" ry="13" fill="#14301f"/>'
          '<circle cx="0" cy="-722" r="9" fill="#db5538"/>')
    return g + "</g>"


def cart_svgs():
    back = ('<g>'
            # roof and posts
            '<path d="M336,1310 L326,770" stroke="#c9d1cc" stroke-width="14"/><path d="M650,1300 L630,780" stroke="#c9d1cc" stroke-width="14"/>'
            '<rect x="290" y="738" width="420" height="52" rx="20" fill="#1b3a27"/><rect x="300" y="784" width="400" height="10" fill="#14301f"/>'
            # seat
            '<rect x="322" y="1110" width="56" height="230" rx="18" fill="#c6a979"/>'
            '<rect x="330" y="1296" width="240" height="48" rx="18" fill="#b8996a"/>'
            # golf bag on the back of the cart
            '<g transform="rotate(-7 210 1130)">'
            '<path d="M150,940 L270,940 L262,1370 L158,1370Z" fill="#20335c"/>'
            '<rect x="146" y="924" width="128" height="34" rx="12" fill="#db5538"/>'
            '<rect x="150" y="1060" width="120" height="16" fill="#db5538"/><rect x="152" y="1300" width="112" height="44" rx="8" fill="#15264a"/>'
            '<path d="M268,980 C310,1060 306,1210 262,1300" stroke="#e8e8e8" stroke-width="12" fill="none"/>'
            '<rect x="176" y="1120" width="70" height="120" rx="14" fill="#2b4677"/>'
            '<text x="210" y="1190" font-family="Arial Black,Arial" font-weight="900" font-size="26" fill="#fff" text-anchor="middle">T20</text>'
            '<circle cx="178" cy="898" r="30" fill="#1b3a27"/><circle cx="214" cy="886" r="30" fill="#f2f2f2"/><circle cx="250" cy="900" r="30" fill="#db5538"/>'
            '<path d="M196,924 L196,900 M232,924 L232,900" stroke="#888" stroke-width="5"/>'
            '</g>'
            # strap holding the bag on the cart
            '<rect x="120" y="1240" width="220" height="18" rx="6" fill="#222"/>'
            '</g>')
    front = ('<g>'
             '<path d="M130,1350 L680,1340 C730,1340 740,1380 732,1420 L716,1462 L140,1466 C116,1440 116,1370 130,1350Z" fill="#eef2ee"/>'
             '<path d="M128,1408 L732,1400 L724,1424 L132,1430Z" fill="#1b7a4a"/>'
             '<path d="M560,1345 C600,1250 650,1236 700,1256 L736,1350 Z" fill="#eef2ee"/>'
             '<path d="M612,1196 L590,1300" stroke="#333" stroke-width="10"/>'
             '<ellipse cx="616" cy="1192" rx="46" ry="14" fill="none" stroke="#222" stroke-width="10" transform="rotate(-20 616 1192)"/>'
             '<circle cx="726" cy="1384" r="12" fill="#ffe9a8"/>'
             '</g>')
    wheels = ''.join(f'<circle cx="{x}" cy="{GROUND - 52}" r="54" fill="#1e2124"/><circle cx="{x}" cy="{GROUND - 52}" r="24" fill="#aab2b6"/>'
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
        ("Golf Shoe", first("shoes"), (GX, GROUND - 18), 2.6),
        ("Golf Shirt", first("apparel", lambda d: (d.get("type") or "").lower() == "polo") or first("apparel"), (GX, GROUND - 470), 1.9),
        ("Golf Bag", first("bags"), (205, 1110), 1.9),
        ("Golf Glove", first("accessories", lambda d: "glove" in ((d.get("type") or "") + " " + d["name"]).lower()), (GX + 118, GROUND - 386), 2.8),
        ("Golf Club", first("clubs"), (GX + 200, GROUND - 60), 2.2),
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
        "golfer": (svg(golfer_svg(0)).replace(f'translate(0,{GROUND})', f'translate(540,{GROUND})'), W, H, S),
        "title": (f"""<div style="position:absolute;left:0;right:0;top:150px;text-align:center;color:#fff;text-shadow:0 6px 24px rgba(0,0,0,.45)">
<img src="{logo}" style="width:190px;height:190px;filter:drop-shadow(0 10px 24px rgba(0,0,0,.4))">
<div style="font:800 92px/1.02 A;margin-top:18px">Today's #1<br>Golf Gear Deals</div>
<div style="display:inline-block;margin-top:22px;background:rgba(27,58,39,.85);border-radius:16px;padding:8px 26px;font:800 48px A">{html.escape(date)}</div></div>""", W, H, 1),
        "foot": (f"""<div style="position:absolute;left:0;right:0;bottom:40px;text-align:center;color:#fff;font:600 32px I;text-shadow:0 3px 12px rgba(0,0,0,.7)">
top20dailygolfdeals.com · {html.escape(date)} · #ad</div>""", W, H, 1),
        "outro": (f"""<div style="position:absolute;left:0;right:0;top:520px;text-align:center;color:#fff">
<img src="{logo}" style="width:440px;height:440px;filter:drop-shadow(0 24px 60px rgba(0,0,0,.6))">
<div style="font:800 92px/1.02 A;margin-top:46px">All 120 Deals</div>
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

    def scene_frame(tt):
        """Full 2x scene for time tt (uint8 BGR) — only the moving parts are re-composited."""
        base = cv2.cvtColor(L["scene"], cv2.COLOR_BGRA2BGR).astype(np.float32)
        cx = int(-((tt * 22 * S) % (W * 0.6 * S)))
        comp(base, L["clouds"], cx, 0)
        # flag on the green, waving
        fx, fy = int(930 * S), int(1004 * S)
        cv2.line(base, (fx, fy), (fx, fy - 150 * S), (235, 235, 235), 3 * S, cv2.LINE_AA)
        pts = []
        for j in range(21):
            u = j / 20
            pts.append((fx + u * 70 * S, fy - 150 * S + 8 * S * math.sin(tt * 7 - u * 5) * u))
        for j in range(20, -1, -1):
            u = j / 20
            pts.append((fx + u * 70 * S, fy - 108 * S + 8 * S * math.sin(tt * 7 - u * 5) * u))
        cv2.fillPoly(base, [np.int32(pts)], (56, 85, 219), cv2.LINE_AA)
        # a golf ball flying across the sky every few seconds
        bt = (tt % 6.0) / 2.2
        if bt < 1:
            bx = (1180 - 1300 * bt) * S
            by = (560 - 420 * math.sin(bt * math.pi)) * S
            for tr in range(1, 9):
                tb = max(0, bt - tr * 0.012)
                tx, ty = (1180 - 1300 * tb) * S, (560 - 420 * math.sin(tb * math.pi)) * S
                cv2.circle(base, (int(tx), int(ty)), int((7 - tr * 0.6) * S), (255, 255, 255), -1, cv2.LINE_AA)
            cv2.circle(base, (int(bx), int(by)), 8 * S, (255, 255, 255), -1, cv2.LINE_AA)
        # cart rolls in, then the golfer steps out
        cart_dx = int((-900 * (1 - ease(tt / 1.4))) * S) if tt < 1.4 else 0
        bounce = int(4 * S * math.sin(tt * 30)) if tt < 1.4 else 0
        comp(base, L["cart_back"], cart_dx, bounce)
        sp = ease((tt - 1.8) / 1.4)
        seat_x, seat_y = 470 * S + cart_dx, (GROUND + 150) * S + bounce
        stand_x, stand_y = GX * S, GROUND * S
        gxp = seat_x + (stand_x - seat_x) * sp
        hop = -60 * S * math.sin(sp * math.pi)
        gyp = seat_y + (stand_y - seat_y) * sp + hop
        spr = sprite
        clip = 1466 * S
        if sp < 0.6:  # hide the legs below the cart floor while still seated
            top = int(gyp - foot_dy)
            keep = max(0, min(spr.shape[0], clip - top))
            spr = spr.copy(); spr[keep:, :, 3] = 0
        comp(base, spr, int(gxp - foot_dx), int(gyp - foot_dy))
        comp(base, L["cart_front"], cart_dx, bounce)
        return base

    def frame(tt):
        (fx, fy), z = camera(tt)
        sc = scene_frame(tt)
        cw, ch = W / z * S, H / z * S
        ox = fx * S - cw / 2
        oy = fy * S - ch * (FOCUS_Y / H) if z > 1.001 else fy * S - ch / 2
        blend = min(1, (z - 1) / 0.3)
        oy = (fy * S - ch / 2) * (1 - blend) + oy * blend
        ox = min(max(0, ox), SW - cw); oy = min(max(0, oy), SH - ch)
        crop = sc[int(oy):int(oy + ch), int(ox):int(ox + cw)]
        base = cv2.resize(crop, (W, H), interpolation=cv2.INTER_AREA if z < 2 else cv2.INTER_LINEAR)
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
                ms.sparkles(base, W / 2, FOCUS_Y, q, i)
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
