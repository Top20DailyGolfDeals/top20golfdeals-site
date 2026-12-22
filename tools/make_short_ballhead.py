"""Golf-cart short, ball-head edition: a cartoon golfer with a golf ball for a head races in on a green-and-white
cart, hops out, and the camera whips to each piece of gear for its No. 1 deal (shoes, shirt, bag, glove, club).
At the end he swings and the ball flies into the hole, then the usual end screen.

All artwork is drawn here and the music comes from make_short.py, so nothing is licensed.
Usage: python3 tools/make_short_ballhead.py deals.json OUT_DIR [preview_times]  ->  OUT_DIR/short-ballhead.mp4
"""
import html, json, math, pathlib, subprocess, sys
import numpy as np, cv2

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import make_short as ms          # noqa: E402  music, fonts, helpers
import make_short_cart as mc     # noqa: E402  deal cards, compositing, rasterizer

ROOT = ms.ROOT
W, H, FPS = ms.W, ms.H, ms.FPS
S = 2
GROUND = 1540
GX = 700                                   # golfer's feet once he's out of the cart
STAND_Y = GROUND + 140                     # he stands in front of the cart
INK = 'stroke="#121212" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"'
INTRO, ITEM, FINALE, OUTRO = 3.6, 3.6, 3.6, 3.6
WHIP, CARD_IN, CARD_OUT = 0.35, 0.38, 0.25
SHOULDER_R = (105, -318)                   # club arm pivot (relative to feet)
SHOULDER_L = (-105, -318)                  # waving arm pivot
HAND = (SHOULDER_R[0] + 48, SHOULDER_R[1] + 168)
CLUBHEAD = (SHOULDER_R[0] + 140, SHOULDER_R[1] + 300)
BALL0 = (CLUBHEAD[0] + 30, -14)            # ball on the ground beside the clubface
HOLE = (930, 1002)
SHIRT, PANTS, CAP = "#e2452f", "#d8c79c", "#1b7a4a"


# ---------------------------------------------------------------- artwork
def svg(body, w=W, h=H):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{body}</svg>'


def body_svg(ox, oy):
    """Golfer without head and arms; feet at (ox, oy)."""
    g = f'<g transform="translate({ox},{oy})">'
    for sx, flip in ((-44, -1), (44, 1)):
        g += (f'<g transform="translate({sx},0) scale({flip},1)">'
              + ''.join(f'<path d="M{x},2 L{x+5},13 L{x+10},2Z" fill="#121212"/>' for x in (-20, 2, 24, 46)) +
              f'<path d="M-32,-44 C-28,-58 12,-60 30,-48 C58,-42 80,-28 80,-10 C80,2 70,6 58,6 L-28,6 C-42,6 -44,-28 -32,-44Z" fill="#fff" {INK}/>'
              '<path d="M-4,-56 C14,-58 28,-52 34,-42 C26,-28 4,-26 -8,-32Z" fill="#121212"/>'
              '<path d="M-32,-6 L80,-6" stroke="#121212" stroke-width="5"/>'
              '<path d="M44,-36 C56,-32 66,-24 70,-14" stroke="#1b7a4a" stroke-width="7" fill="none" stroke-linecap="round"/></g>')
    g += (f'<path d="M-82,-160 L-10,-160 L-14,-40 C-30,-34 -56,-34 -72,-40 Z" fill="{PANTS}" {INK}/>'
          f'<path d="M10,-160 L82,-160 L72,-40 C56,-34 30,-34 14,-40 Z" fill="{PANTS}" {INK}/>'
          '<path d="M-44,-150 L-42,-50 M44,-150 L42,-50" stroke="#b5a479" stroke-width="4"/>'
          f'<rect x="-104" y="-176" width="208" height="24" rx="8" fill="#2a2a2a" {INK}/>'
          f'<rect x="-16" y="-176" width="32" height="24" rx="4" fill="#e6c35c" {INK}/>'
          # round belly polo
          f'<path d="M-96,-336 C-150,-310 -160,-200 -112,-160 C-60,-140 60,-140 112,-160 C160,-200 150,-310 96,-336 C60,-352 -60,-352 -96,-336Z" fill="{SHIRT}" {INK}/>'
          '<path d="M-96,-190 C-40,-168 50,-168 104,-192" stroke="#b8341f" stroke-width="6" fill="none"/>'
          f'<path d="M-44,-350 L4,-330 L-10,-296 L-56,-322Z" fill="{SHIRT}" {INK}/>'
          f'<path d="M52,-350 L4,-330 L18,-296 L64,-322Z" fill="{SHIRT}" {INK}/>'
          '<path d="M10,-330 L10,-280" stroke="#121212" stroke-width="5"/>'
          '<circle cx="10" cy="-312" r="5" fill="#fff" stroke="#121212" stroke-width="3"/><circle cx="10" cy="-292" r="5" fill="#fff" stroke="#121212" stroke-width="3"/>'
          '<path d="M44,-286 L84,-286 L82,-250 L46,-250Z" fill="none" stroke="#121212" stroke-width="5" stroke-linejoin="round"/>')
    return g + "</g>"


def head_svg(ox, oy):
    """Golf-ball head; (ox, oy) = bottom of the head (where it sits on the collar)."""
    cx, cy, r = ox, oy - 112, 118
    dimples = ''.join(f'<circle cx="{cx + x}" cy="{cy + y}" r="9" fill="#dfe4e6"/>'
                      for x in range(-110, 120, 30) for y in range(-110, 120, 28)
                      if (x + (y // 28 % 2) * 15) ** 2 + y ** 2 < (r - 14) ** 2)
    f = 20  # features turned a little toward the hole
    return (f'<defs><clipPath id="hc"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath></defs>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#fbfcfc"/>'
            f'<g clip-path="url(#hc)">{dimples}<circle cx="{cx + 40}" cy="{cy + 50}" r="{r}" fill="#c9d1d4" opacity=".25"/></g>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" {INK}/>'
            # eyes
            f'<ellipse cx="{cx - 36 + f}" cy="{cy - 18}" rx="30" ry="40" fill="#fff" {INK}/>'
            f'<ellipse cx="{cx + 34 + f}" cy="{cy - 18}" rx="30" ry="40" fill="#fff" {INK}/>'
            f'<ellipse cx="{cx - 26 + f}" cy="{cy - 12}" rx="15" ry="20" fill="#2f8be0"/><ellipse cx="{cx + 44 + f}" cy="{cy - 12}" rx="15" ry="20" fill="#2f8be0"/>'
            f'<ellipse cx="{cx - 24 + f}" cy="{cy - 10}" rx="8" ry="11" fill="#121212"/><ellipse cx="{cx + 46 + f}" cy="{cy - 10}" rx="8" ry="11" fill="#121212"/>'
            f'<circle cx="{cx - 20 + f}" cy="{cy - 17}" r="4" fill="#fff"/><circle cx="{cx + 50 + f}" cy="{cy - 17}" r="4" fill="#fff"/>'
            f'<path d="M{cx - 66 + f},{cy - 70} C{cx - 52 + f},{cy - 80} {cx - 26 + f},{cy - 80} {cx - 12 + f},{cy - 68} '
            f'M{cx + 8 + f},{cy - 68} C{cx + 22 + f},{cy - 80} {cx + 48 + f},{cy - 80} {cx + 62 + f},{cy - 70}" stroke="#121212" stroke-width="7" fill="none" stroke-linecap="round"/>'
            # big open smile
            f'<path d="M{cx - 58 + f},{cy + 30} C{cx - 30 + f},{cy + 40} {cx + 34 + f},{cy + 40} {cx + 62 + f},{cy + 26} '
            f'C{cx + 52 + f},{cy + 92} {cx - 50 + f},{cy + 96} {cx - 58 + f},{cy + 30}Z" fill="#7a1f1f" {INK}/>'
            f'<path d="M{cx - 50 + f},{cy + 34} C{cx - 20 + f},{cy + 42} {cx + 30 + f},{cy + 42} {cx + 54 + f},{cy + 31} L{cx + 50 + f},{cy + 46} C{cx + 20 + f},{cy + 54} {cx - 24 + f},{cy + 54} {cx - 48 + f},{cy + 46}Z" fill="#fff"/>'
            f'<path d="M{cx - 20 + f},{cy + 80} C{cx - 6 + f},{cy + 62} {cx + 22 + f},{cy + 62} {cx + 32 + f},{cy + 78} C{cx + 14 + f},{cy + 86} {cx - 6 + f},{cy + 86} {cx - 20 + f},{cy + 80}Z" fill="#ff8b8b"/>'
            f'<circle cx="{cx - 74 + f}" cy="{cy + 30}" r="15" fill="#ff9a9a" opacity=".6"/><circle cx="{cx + 80 + f}" cy="{cy + 24}" r="15" fill="#ff9a9a" opacity=".6"/>'
            # cap, tilted, brim toward the hole
            f'<g transform="rotate(8 {cx} {cy - 90})">'
            f'<path d="M{cx - 104},{cy - 74} C{cx - 100},{cy - 170} {cx + 100},{cy - 170} {cx + 104},{cy - 74}Z" fill="{CAP}" {INK}/>'
            f'<path d="M{cx - 30},{cy - 150} C{cx - 36},{cy - 120} {cx - 36},{cy - 96} {cx - 30},{cy - 78} M{cx + 30},{cy - 150} C{cx + 36},{cy - 120} {cx + 36},{cy - 96} {cx + 30},{cy - 78}" stroke="#14593a" stroke-width="5" fill="none"/>'
            f'<path d="M{cx - 108},{cy - 76} C{cx - 40},{cy - 96} {cx + 80},{cy - 96} {cx + 176},{cy - 62} C{cx + 186},{cy - 54} {cx + 180},{cy - 40} {cx + 162},{cy - 42} C{cx + 80},{cy - 64} {cx - 40},{cy - 64} {cx - 108},{cy - 58}Z" fill="#14593a" {INK}/>'
            f'<rect x="{cx - 34}" y="{cy - 128}" width="68" height="30" rx="8" fill="#fff" {INK}/>'
            f'<text x="{cx}" y="{cy - 105}" font-family="Arial Black,Arial" font-weight="900" font-size="20" fill="#1b3a27" text-anchor="middle">T20</text>'
            f'<circle cx="{cx}" cy="{cy - 162}" r="9" fill="#fff" stroke="#121212" stroke-width="4"/></g>')


def club_arm_svg(px, py):
    """Right arm holding the driver; pivot (shoulder) at (px, py). Hand and clubhead offsets match HAND / CLUBHEAD."""
    hx, hy = px + 48, py + 168
    kx, ky = px + 140, py + 300
    return (f'<path d="M{hx},{hy - 6} L{kx - 8},{ky - 18}" stroke="#121212" stroke-width="15" stroke-linecap="round"/>'
            f'<path d="M{hx},{hy - 6} L{kx - 8},{ky - 18}" stroke="#c7cdd1" stroke-width="7" stroke-linecap="round"/>'
            f'<path d="M{kx - 40},{ky - 28} C{kx - 16},{ky - 54} {kx + 52},{ky - 50} {kx + 62},{ky - 14} C{kx + 68},{ky + 14} {kx + 48},{ky + 30} {kx + 12},{ky + 32} L{kx - 34},{ky + 32} C{kx - 52},{ky + 22} {kx - 56},{ky - 10} {kx - 40},{ky - 28}Z" fill="#26282b" {INK}/>'
            f'<path d="M{kx - 22},{ky - 22} C{kx - 2},{ky - 36} {kx + 36},{ky - 34} {kx + 48},{ky - 16}" stroke="#6b7278" stroke-width="5" fill="none" stroke-linecap="round"/>'
            # sleeve + white arm
            f'<path d="M{px - 26},{py - 14} C{px + 6},{py - 26} {px + 40},{py + 10} {px + 44},{py + 60} L{px + 6},{py + 70} C{px - 4},{py + 40} {px - 20},{py + 14} {px - 26},{py - 14}Z" fill="{SHIRT}" {INK}/>'
            f'<path d="M{px + 14},{py + 64} L{px + 40},{py + 58} L{px + 60},{hy - 20} L{px + 34},{hy - 14}Z" fill="#fbfcfc" {INK}/>'
            # golf glove hand
            f'<path d="M{hx - 26},{hy - 26} C{hx - 22},{hy - 44} {hx + 22},{hy - 46} {hx + 28},{hy - 26} L{hx + 30},{hy + 14} C{hx + 26},{hy + 34} {hx - 22},{hy + 34} {hx - 26},{hy + 14}Z" fill="#fff" {INK}/>'
            f'<path d="M{hx - 24},{hy - 14} L{hx + 28},{hy - 16}" stroke="#1b7a4a" stroke-width="9"/>'
            f'<path d="M{hx - 14},{hy + 6} L{hx + 18},{hy + 6} M{hx - 14},{hy + 18} L{hx + 16},{hy + 18}" stroke="#121212" stroke-width="3"/>')


def wave_arm_svg(px, py):
    """Left arm with a white cartoon glove, hanging; pivot at the shoulder (px, py)."""
    hx, hy = px - 40, py + 150
    return (f'<path d="M{px + 26},{py - 14} C{px - 6},{py - 26} {px - 40},{py + 10} {px - 44},{py + 60} L{px - 6},{py + 70} C{px + 4},{py + 40} {px + 20},{py + 14} {px + 26},{py - 14}Z" fill="{SHIRT}" {INK}/>'
            f'<path d="M{px - 14},{py + 64} L{px - 40},{py + 58} L{hx - 12},{hy - 16} L{hx + 14},{hy - 12}Z" fill="#fbfcfc" {INK}/>'
            f'<circle cx="{hx}" cy="{hy + 6}" r="30" fill="#fff" {INK}/>'
            f'<path d="M{hx - 26},{hy - 10} C{hx - 40},{hy - 24} {hx - 30},{hy - 40} {hx - 16},{hy - 26}" fill="#fff" {INK}/>'
            f'<path d="M{hx - 10},{hy + 18} L{hx + 14},{hy + 18}" stroke="#121212" stroke-width="3"/>')


def cart_svgs(dx=0):
    back = (f'<g transform="translate({dx},0)">'
            # roof + posts
            f'<path d="M318,1340 L300,800" stroke="#121212" stroke-width="22"/><path d="M318,1340 L300,800" stroke="#f4f6f5" stroke-width="12"/>'
            f'<path d="M620,1250 L560,800" stroke="#121212" stroke-width="22"/><path d="M620,1250 L560,800" stroke="#f4f6f5" stroke-width="12"/>'
            f'<path d="M250,800 C262,768 640,760 690,792 C700,812 690,826 660,826 L272,830 C250,830 244,816 250,800Z" fill="#3f9a52" {INK}/>'
            # seat back + cushion (tan)
            f'<path d="M300,1120 C300,1092 380,1088 384,1120 L384,1330 L300,1330Z" fill="#d9c29a" {INK}/>'
            f'<rect x="300" y="1300" width="250" height="52" rx="22" fill="#cdb58a" {INK}/>'
            # bag with clubs on the back
            '<g transform="rotate(-6 170 1140)">'
            + ''.join(f'<path d="M{x},980 L{x + d},{y}" stroke="#121212" stroke-width="12" stroke-linecap="round"/><path d="M{x},980 L{x + d},{y}" stroke="#c7cdd1" stroke-width="5" stroke-linecap="round"/>'
                      f'<path d="M{x + d - 14},{y - 6} C{x + d - 4},{y - 22} {x + d + 26},{y - 22} {x + d + 30},{y - 4} L{x + d + 18},{y + 8} L{x + d - 10},{y + 6}Z" fill="#e5e8ea" {INK}/>'
                      for x, d, y in ((130, -22, 868), (160, -2, 848), (190, 20, 862), (210, 38, 892))) +
            f'<path d="M104,970 L232,970 L222,1400 C190,1412 146,1412 114,1400Z" fill="#3f9a52" {INK}/>'
            f'<path d="M180,980 L190,1396" stroke="#fff" stroke-width="16"/>'
            f'<rect x="96" y="950" width="144" height="40" rx="14" fill="#2e7a3f" {INK}/>'
            f'<rect x="126" y="1150" width="74" height="132" rx="16" fill="#2e7a3f" {INK}/>'
            '<rect x="150" y="1190" width="26" height="18" rx="4" fill="#121212"/>'
            '</g>'
            f'<rect x="80" y="1250" width="230" height="22" rx="8" fill="#2a2a2a" {INK}/>'
            '</g>')
    front = (f'<g transform="translate({dx},0)">'
             f'<path d="M92,1360 L610,1352 C640,1300 690,1260 742,1262 C780,1270 792,1330 790,1400 L770,1470 L104,1478 C78,1450 76,1384 92,1360Z" fill="#f4f6f5" {INK}/>'
             f'<path d="M96,1400 L560,1396 C572,1440 600,1462 640,1468 L106,1474 C92,1452 90,1424 96,1400Z" fill="#3f9a52" {INK}/>'
             f'<path d="M640,1300 C680,1272 740,1276 770,1300 L780,1352 L630,1352Z" fill="#3f9a52" {INK}/>'
             f'<path d="M596,1226 L566,1330" stroke="#121212" stroke-width="13"/>'
             '<ellipse cx="600" cy="1218" rx="52" ry="16" fill="none" stroke="#121212" stroke-width="13" transform="rotate(-22 600 1218)"/>'
             f'<circle cx="782" cy="1380" r="14" fill="#ffe9a8" {INK}/>'
             + ''.join(f'<circle cx="{x}" cy="{GROUND - 58}" r="60" fill="#26282b" {INK}/><circle cx="{x}" cy="{GROUND - 58}" r="28" fill="#dfe3e5" {INK}/>'
                       f'<circle cx="{x}" cy="{GROUND - 58}" r="9" fill="#555"/>' for x in (210, 600)) +
             '</g>')
    return back, front


def hills_svg():
    w = int(W * 1.25)
    return svg('<path d="M0,960 C160,860 330,900 470,860 C640,812 800,880 960,840 C1100,808 1240,860 1350,840 L1350,1040 L0,1040Z" fill="#9cc79a"/>'
               '<path d="M0,990 C200,930 380,960 560,930 C760,900 960,950 1350,920 L1350,1040 L0,1040Z" fill="#86b984"/>', w, H)


def trees_svg():
    w = int(W * 1.3)
    t = ''.join(f'<rect x="{x - 8}" y="{y + 40}" width="16" height="60" fill="#5b4632"/>'
                f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r * 1.2:.0f}" fill="{c}" stroke="#1d3d24" stroke-width="5"/>'
                for x, y, r, c in [(20, 930, 80, "#2f6b3a"), (150, 905, 70, "#3a7a45"), (280, 935, 88, "#2b6235"), (440, 915, 62, "#3f8049"),
                                   (720, 925, 72, "#2f6b3a"), (860, 905, 80, "#3a7a45"), (1010, 930, 90, "#2b6235"), (1160, 912, 70, "#3f8049"),
                                   (1300, 930, 84, "#2f6b3a")])
    return svg(t, w, H)


def fairway_svg():
    stripes = ''.join(f'<path d="M{x},{H} L{540 + (x - 540) * 0.16:.0f},965 L{540 + (x + 130 - 540) * 0.16:.0f},965 L{x + 130},{H}Z" fill="#fff" opacity=".07"/>'
                      for x in range(-700, 1800, 260))
    return svg(f'<defs><linearGradient id="fw" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#86cf5f"/><stop offset="1" stop-color="#3d9a3d"/></linearGradient></defs>'
               f'<path d="M0,975 C300,950 700,965 1080,945 L1080,{H} L0,{H}Z" fill="url(#fw)"/>' + stripes +
               f'<ellipse cx="{HOLE[0] - 10}" cy="{HOLE[1] + 4}" rx="170" ry="38" fill="#a6ea82" stroke="#5aa64a" stroke-width="4"/>'
               f'<ellipse cx="{HOLE[0]}" cy="{HOLE[1]}" rx="15" ry="6" fill="#1c2a1c"/>'
               '<ellipse cx="160" cy="1080" rx="130" ry="28" fill="#efe1b5" stroke="#d6c590" stroke-width="4"/>'
               f'<ellipse cx="520" cy="{GROUND + 6}" rx="520" ry="34" fill="#000" opacity=".13"/>')


def sky_svg():
    return svg('<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3f97e8"/><stop offset="1" stop-color="#bfe6fb"/></linearGradient></defs>'
               f'<rect width="{W}" height="{H}" fill="url(#sky)"/>')


def clouds_svg():
    w = int(W * 2)
    c = ''.join(f'<g stroke="#9fc8e6" stroke-width="5"><ellipse cx="{x}" cy="{y}" rx="{75 * s:.0f}" ry="{32 * s:.0f}" fill="#fff"/>'
                f'<ellipse cx="{x + 55 * s:.0f}" cy="{y - 20 * s:.0f}" rx="{58 * s:.0f}" ry="{40 * s:.0f}" fill="#fff"/>'
                f'<ellipse cx="{x + 110 * s:.0f}" cy="{y}" rx="{62 * s:.0f}" ry="{28 * s:.0f}" fill="#fff"/></g>'
                for x, y, s in [(80, 420, 1.2), (560, 300, 1.0), (900, 560, 1.3), (1320, 380, 1.1), (1700, 600, 0.9), (1960, 330, 1.2)])
    return svg(c, w, H)


def ball_svg():
    return svg(f'<circle cx="40" cy="40" r="30" fill="#fff" {INK}/><circle cx="30" cy="32" r="5" fill="#dfe4e6"/><circle cx="46" cy="30" r="5" fill="#dfe4e6"/>'
               '<circle cx="38" cy="48" r="5" fill="#dfe4e6"/><circle cx="52" cy="46" r="5" fill="#dfe4e6"/>', 80, 80)


# ---------------------------------------------------------------- helpers
def ease(x):
    return mc.ease(x)


def ease_out_back(x, s=1.7):
    x = min(1, max(0, x))
    return ms.ease_out_back(x, s)


def sprite_of(img):
    ys, xs = np.where(img[:, :, 3] > 0)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    return img[y0:y1, x0:x1].copy(), x0, y0


def rot_sprite(spr, px, py, ang):
    """Rotate sprite around (px, py) in its own pixels; returns (rotated sprite, new offset of its origin)."""
    h, w = spr.shape[:2]
    d = int(math.hypot(w, h)) + 4
    px, py = float(px), float(py)
    M = cv2.getRotationMatrix2D((px, py), float(ang), 1.0)
    M[0, 2] += d - px; M[1, 2] += d - py
    out = cv2.warpAffine(spr, M, (2 * d, 2 * d), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    return out, d


def render(deals_path, out_dir, preview_times=None):
    data = json.loads(pathlib.Path(deals_path).read_text())
    date = ms.list_date(data)
    total = sum(len(v) for v in data.get("lists", {}).values())
    L_ = data.get("lists", {})
    first = lambda k, f=lambda d: True: next((d for d in L_.get(k, []) if f(d) and d.get("was")), None)
    hx, hy = GX + HAND[0], STAND_Y + HAND[1]
    kx, ky = GX + CLUBHEAD[0], STAND_Y + CLUBHEAD[1]
    stops = [s for s in [
        ("Golf Shoe", first("shoes"), [(GX + 10, STAND_Y - 40)], 2.1),
        ("Golf Shirt", first("apparel", lambda d: (d.get("type") or "").lower() == "polo") or first("apparel"), [(GX + 10, STAND_Y - 250)], 1.8),
        ("Golf Bag", first("bags"), [(170, 1150)], 1.8),
        ("Golf Glove", first("accessories", lambda d: "glove" in ((d.get("type") or "") + " " + d["name"]).lower()), [(hx, hy)], 2.3),
        ("Golf Club", first("clubs"), [(hx - 10, hy + 10), (kx + 10, ky - 10)], 2.1),   # pans from the glove down to the clubhead
    ] if s[1]]
    out = pathlib.Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    tmp = out / "_ballhead_layers"; tmp.mkdir(exist_ok=True)
    back, front = cart_svgs()
    logo = "data:image/png;base64," + ms.b64(ROOT / "img/top20-logo.png")
    pages = {
        "sky": (sky_svg(), W, H, S), "clouds": (clouds_svg(), W * 2, H, S), "hills": (hills_svg(), int(W * 1.25), H, S),
        "trees": (trees_svg(), int(W * 1.3), H, S), "fairway": (fairway_svg(), W, H, S),
        "cart_back": (svg(back), W, H, S), "cart_front": (svg(front), W, H, S),
        "body": (svg(body_svg(540, GROUND)), W, H, S), "head": (svg(head_svg(540, GROUND - 330)), W, H, S),
        "arm_r": (svg(club_arm_svg(540 + SHOULDER_R[0], GROUND + SHOULDER_R[1])), W, H, S),
        "arm_l": (svg(wave_arm_svg(540 + SHOULDER_L[0], GROUND + SHOULDER_L[1])), W, H, S),
        "ball": (ball_svg(), 80, 80, S),
        "title": (f"""<div style="position:absolute;left:0;right:0;top:130px;text-align:center;color:#fff;text-shadow:0 6px 0 #1b3a27,0 10px 30px rgba(0,0,0,.4)">
<img src="{logo}" style="width:180px;height:180px;filter:drop-shadow(0 10px 24px rgba(0,0,0,.4))">
<div style="font:800 100px/1.0 A;margin-top:14px">Today's #1<br>Golf Gear Deals</div>
<div style="display:inline-block;margin-top:22px;background:#db5538;border:6px solid #fff;border-radius:18px;padding:6px 26px;font:800 52px A;transform:rotate(-3deg)">{html.escape(date)}</div></div>""", W, H, 1),
        "foot": (f"""<div style="position:absolute;left:0;right:0;bottom:40px;text-align:center;color:#fff;font:600 32px I;text-shadow:0 3px 12px rgba(0,0,0,.8)">
top20dailygolfdeals.com · {html.escape(date)} · #ad</div>""", W, H, 1),
        "inhole": ("""<div style="position:absolute;left:0;right:0;top:420px;text-align:center">
<div style="display:inline-block;font:800 120px/1 A;color:#ffd84a;-webkit-text-stroke:8px #121212;transform:rotate(-6deg);text-shadow:0 10px 0 #121212">IN THE<br>HOLE!</div></div>""", W, H, 1),
        "outro": (f"""<div style="position:absolute;left:0;right:0;top:520px;text-align:center;color:#fff">
<img src="{logo}" style="width:440px;height:440px;filter:drop-shadow(0 24px 60px rgba(0,0,0,.6))">
<div style="font:800 92px/1.02 A;margin-top:46px">All {total} Deals</div>
<div style="display:inline-block;margin-top:34px;background:#db5538;border-radius:22px;padding:22px 44px;font:800 58px A">Link in Bio</div>
<div style="font:600 40px I;margin-top:26px;color:#ffd9cf">{html.escape(date)}</div>
<div style="font:500 32px I;margin-top:20px;color:#d5e5da">#ad · We may earn a commission from links.<br>Prices change fast; check the store before you buy.</div></div>""", W, H, 1),
    }
    for i, (tag, d, _, _) in enumerate(stops):
        pages[f"card{i}"] = (mc.card_html(tag, d), W, H, 1)
    L = mc.rasterize(pages, tmp, S)
    # 1x copies of the scene layers for wide shots (cheaper), 2x for close-ups
    scene_keys = ["sky", "clouds", "hills", "trees", "fairway", "cart_back", "cart_front", "body", "head", "arm_r", "arm_l", "ball"]
    LV = {2: {k: L[k] for k in scene_keys}, 1: {k: cv2.resize(L[k], (L[k].shape[1] // 2, L[k].shape[0] // 2), interpolation=cv2.INTER_AREA) for k in scene_keys}}
    SPR = {}
    for lv in (1, 2):
        sp = {}
        for k in ("body", "head", "arm_r", "arm_l"):
            spr, x0, y0 = sprite_of(LV[lv][k])
            sp[k] = (spr, x0 - 540 * lv, y0 - GROUND * lv)   # offset of sprite from the feet point
        sp["ball"] = (LV[lv]["ball"], -40 * lv, -40 * lv)
        SPR[lv] = sp
    end_bg = ms.background()
    eb_h, eb_w = end_bg.shape[:2]
    end_bg = cv2.resize(end_bg[(eb_h - H) // 2:(eb_h - H) // 2 + H, (eb_w - W) // 2:(eb_w - W) // 2 + W], (W, H))

    n = len(stops)
    starts = [INTRO + i * ITEM for i in range(n)]
    fin = INTRO + n * ITEM
    IMPACT = fin + 1.05
    LAND = IMPACT + 1.35
    SINK = LAND + 0.35
    dur = fin + FINALE + OUTRO
    wide = ((W / 2, H / 2), 1.0)

    # ------------------------------------------------ camera: whip pans with a zoom punch
    def cam_target(k, lt):
        pts, z = stops[k][2], stops[k][3]
        if len(pts) == 1:
            return pts[0], z
        p = ease((lt - WHIP - 0.2) / (ITEM - WHIP - 0.6))
        return (pts[0][0] + (pts[1][0] - pts[0][0]) * p, pts[0][1] + (pts[1][1] - pts[0][1]) * p), z

    def camera(tt):
        if tt < INTRO:
            return wide
        if tt < fin:
            k = int((tt - INTRO) // ITEM); lt = tt - starts[k]
            prev = wide if k == 0 else cam_target(k - 1, ITEM)
        else:
            k = n; lt = tt - fin
            prev = cam_target(n - 1, ITEM)
        tgt = cam_target(k, lt) if k < n else wide
        p = ease(lt / WHIP)
        (px, py), pz = prev
        (qx, qy), qz = tgt
        z = math.exp(math.log(pz) + (math.log(qz) - math.log(pz)) * p)
        if k < n and lt > WHIP:  # punch: overshoot then settle
            z *= 1 + 0.07 * math.exp(-(lt - WHIP) * 9) * math.cos((lt - WHIP) * 18)
        return (px + (qx - px) * p, py + (qy - py) * p), z

    def shake(tt):
        for s in starts + [IMPACT, SINK]:
            d = tt - (s + (WHIP if s in starts else 0))
            if 0 <= d < 0.22:
                a = (1 - d / 0.22) * 14
                return a * math.sin(tt * 97), a * math.cos(tt * 83)
        return 0.0, 0.0

    # ------------------------------------------------ golfer pose over time
    def pose(tt):
        """returns dict: feet (x,y), squash, seated clip, right-arm angle, left-arm angle, head bob, ball state."""
        cart_dx = 0.0
        if tt < 1.25:
            cart_dx = -1150 * (1 - ease_out_back(tt / 1.25, 1.1))
        rock = 3.0 * math.exp(-(tt - 1.25) * 6) * math.sin((tt - 1.25) * 20) if 1.25 <= tt < 2.2 else 0.0
        sp = ease((tt - 1.9) / 0.8)
        seat = (380 + cart_dx, GROUND - 40)
        fx = seat[0] + (GX - seat[0]) * sp
        fy = seat[1] + (STAND_Y - seat[1]) * sp - 220 * math.sin(min(1, max(0, (tt - 1.9) / 0.8)) * math.pi)
        land = tt - 2.7
        squash = 1 - 0.12 * math.exp(-land * 10) * math.cos(land * 22) if land > 0 else 1.0
        bob = 6 * math.sin(tt * 5) if tt > 3.0 else 0
        wave = 0.0
        if 0.5 < tt < 1.9:
            wave = 120 + 25 * math.sin((tt - 0.5) * 16)    # waving hello
        ang_r = 0.0
        if tt >= fin:  # swing
            u = tt - fin
            if u < 0.45: ang_r = 0
            elif u < 0.95: ang_r = -150 * ease((u - 0.45) / 0.5)
            elif u < 1.05: ang_r = -150 + 150 * ((u - 0.95) / 0.1) ** 2
            elif u < 1.3: ang_r = 85 * ease((u - 1.05) / 0.25)
            else: ang_r = 85
        if tt > SINK:
            wave = 150 + 15 * math.sin((tt - SINK) * 14)   # celebrates
        return dict(cart_dx=cart_dx, rock=rock, feet=(fx, fy), seated=sp < 0.55, squash=squash, bob=bob, wave=wave, ang_r=ang_r)

    def ball_pos(tt):
        if tt < IMPACT:
            return (GX + BALL0[0], STAND_Y + BALL0[1]), 1.0
        if tt < LAND:
            u = (tt - IMPACT) / (LAND - IMPACT)
            x0, y0 = GX + BALL0[0], STAND_Y + BALL0[1]
            x = x0 + (HOLE[0] + 26 - x0) * u
            y = y0 + (HOLE[1] - 8 - y0) * u - 1150 * math.sin(u * math.pi) * (1 - 0.25 * u)
            return (x, y), 1.0 - 0.62 * u
        if tt < SINK:
            u = (tt - LAND) / (SINK - LAND)
            return (HOLE[0] + 26 * (1 - u), HOLE[1] - 8 - 14 * math.sin(u * math.pi)), 0.38
        return None, 0

    # ------------------------------------------------ draw the scene inside a camera window
    def scene_region(tt, lv, x0, y0, x1, y1):
        Lr = LV[lv]
        sky = Lr["sky"]
        base = cv2.cvtColor(sky[y0:y1, x0:x1], cv2.COLOR_BGRA2BGR).astype(np.float32)
        # sun with turning rays
        sx, sy = 190 * lv - x0, 250 * lv - y0
        for j in range(12):
            a = tt * 0.6 + j * math.pi / 6
            pts = np.int32([(sx, sy), (sx + math.cos(a - 0.12) * 330 * lv, sy + math.sin(a - 0.12) * 330 * lv),
                            (sx + math.cos(a + 0.12) * 330 * lv, sy + math.sin(a + 0.12) * 330 * lv)])
            ov = base.copy(); cv2.fillPoly(ov, [pts], (200, 245, 255), cv2.LINE_AA)
            base = cv2.addWeighted(ov, 0.18, base, 0.82, 0)
        cv2.circle(base, (int(sx), int(sy)), int(78 * lv), (90, 220, 255), -1, cv2.LINE_AA)
        cv2.circle(base, (int(sx), int(sy)), int(78 * lv), (30, 150, 230), int(6 * lv), cv2.LINE_AA)
        mc.comp(base, Lr["clouds"], int(-((tt * 70 * lv) % (W * lv))) - x0, -y0)
        # birds
        for b in range(3):
            bx = ((tt * (90 + b * 25) + b * 400) % (W + 300) - 150) * lv - x0
            by = (300 + b * 90 + 20 * math.sin(tt * 2 + b)) * lv - y0
            fl = 14 * math.sin(tt * 12 + b) * lv
            cv2.polylines(base, [np.int32([(bx - 18 * lv, by - fl), (bx, by), (bx + 18 * lv, by - fl)])], False, (40, 40, 40), int(4 * lv), cv2.LINE_AA)
        mc.comp(base, Lr["hills"], int((-80 + 40 * math.sin(tt * 0.5)) * lv) - x0, -y0)
        mc.comp(base, Lr["trees"], int((-120 + 70 * math.sin(tt * 0.5)) * lv) - x0, -y0)
        mc.comp(base, Lr["fairway"], -x0, -y0)
        # flag (shakes when the ball drops in)
        fx_, fy_ = HOLE[0] * lv - x0, HOLE[1] * lv - y0
        jig = 10 * math.exp(-(tt - SINK) * 4) * math.sin((tt - SINK) * 30) if tt > SINK else 0
        cv2.line(base, (int(fx_), int(fy_)), (int(fx_ + jig * lv), int(fy_ - 170 * lv)), (240, 240, 240), int(5 * lv), cv2.LINE_AA)
        top = fy_ - 170 * lv
        pts = [(fx_ + jig * lv + u * 80 * lv, top + 10 * lv * math.sin(tt * 8 - u * 5) * u) for u in np.linspace(0, 1, 21)]
        pts += [(fx_ + jig * lv + u * 80 * lv, top + 46 * lv + 10 * lv * math.sin(tt * 8 - u * 5) * u) for u in np.linspace(1, 0, 21)]
        cv2.fillPoly(base, [np.int32(pts)], (47, 69, 226), cv2.LINE_AA)
        cv2.polylines(base, [np.int32(pts)], True, (18, 18, 18), int(3 * lv), cv2.LINE_AA)
        P = pose(tt)
        cdx = int(P["cart_dx"] * lv)
        rk = int(P["rock"] * lv)
        # speed lines behind the racing cart
        if tt < 1.3:
            for j in range(7):
                yy = (1150 + j * 50) * lv - y0
                xe = (60 + P["cart_dx"]) * lv - x0
                cv2.line(base, (int(xe - (260 + 60 * (j % 3)) * lv), int(yy)), (int(xe), int(yy)), (255, 255, 255), int(5 * lv), cv2.LINE_AA)
        mc.comp(base, Lr["cart_back"], cdx - x0, rk - y0)
        sp = SPR[lv]
        fxp, fyp = P["feet"][0] * lv, P["feet"][1] * lv + (rk if P["seated"] else 0) + (cdx * 0 if not P["seated"] else 0)
        if P["seated"]:
            fxp = P["feet"][0] * lv

        def put(key, dx, dy, spr=None, clip=None):
            s_, ox, oy = sp[key]
            s_ = s_ if spr is None else spr
            px, py = int(fxp + ox + dx), int(fyp + oy + dy)
            if clip is not None:
                keep = max(0, min(s_.shape[0], clip - py))
                s_ = s_.copy(); s_[keep:, :, 3] = 0
            mc.comp(base, s_, px - x0, py - y0)

        if not P["seated"]:
            mc.comp(base, Lr["cart_front"], cdx - x0, rk - y0)
            sw = int(150 * lv * (1 - min(1, max(0, STAND_Y - P["feet"][1]) / 400)))
            if sw > 4:
                ov = base.copy()
                cv2.ellipse(ov, (int(GX * lv) - x0, int((STAND_Y + 6) * lv) - y0), (sw, int(sw * 0.18)), 0, 0, 360, (20, 60, 20), -1, cv2.LINE_AA)
                base = cv2.addWeighted(ov, 0.35, base, 0.65, 0)
        clip = int(1468 * lv + rk) if P["seated"] else None
        sq = P["squash"]
        body, bx, by = sp["body"]
        if sq != 1.0:
            hb, wb = body.shape[:2]
            nb = cv2.resize(body, (int(wb * (2 - sq)), int(hb * sq)))
            mc.comp(base, nb, int(fxp + bx * (2 - sq)) - x0, int(fyp + by * sq) - y0)
        else:
            put("body", 0, 0, clip=clip)
        headdy = (1 - sq) * 330 * lv + P["bob"] * lv
        # left (waving) arm, behind the head
        arm, ax, ay = sp["arm_l"]
        pvx, pvy = SHOULDER_L[0] * lv - ax, SHOULDER_L[1] * lv - ay
        ra, d = rot_sprite(arm, pvx, pvy, -P["wave"])
        mc.comp(base, ra, int(fxp + SHOULDER_L[0] * lv - d) - x0, int(fyp + SHOULDER_L[1] * lv + (1 - sq) * 200 * lv - d) - y0)
        put("head", 0, headdy, clip=clip)
        # club arm
        arm, ax, ay = sp["arm_r"]
        pvx, pvy = SHOULDER_R[0] * lv - ax, SHOULDER_R[1] * lv - ay
        if P["ang_r"]:
            ra, d = rot_sprite(arm, pvx, pvy, P["ang_r"])
            mc.comp(base, ra, int(fxp + SHOULDER_R[0] * lv - d) - x0, int(fyp + SHOULDER_R[1] * lv - d) - y0)
        else:
            put("arm_r", 0, (1 - sq) * 200 * lv, clip=clip)
        if P["seated"]:
            mc.comp(base, Lr["cart_front"], cdx - x0, rk - y0)
        # the ball
        bp, bs = ball_pos(tt)
        if bp and tt > 3.0:
            b_, bo, _ = sp["ball"]
            if bs != 1.0:
                b_ = cv2.resize(b_, (max(2, int(b_.shape[1] * bs)), max(2, int(b_.shape[0] * bs))))
            mc.comp(base, b_, int(bp[0] * lv - b_.shape[1] / 2) - x0, int(bp[1] * lv - b_.shape[0] / 2) - y0)
            if IMPACT < tt < LAND:   # streak behind the flying ball
                for tr in range(1, 7):
                    (tx, ty), ts = ball_pos(tt - tr * 0.018)
                    cv2.circle(base, (int(tx * lv) - x0, int(ty * lv) - y0), max(1, int((13 - tr * 1.8) * ts * lv)), (255, 255, 255), -1, cv2.LINE_AA)
        return base

    def view(tt):
        (fx, fy), z = camera(tt)
        lv = 1 if z < 1.25 else 2
        cw, ch = W / z * lv, H / z * lv
        focus_y = 1230 / H
        blend = min(1, (z - 1) / 0.3)
        ox = fx * lv - cw / 2
        oy = (fy * lv - ch / 2) * (1 - blend) + (fy * lv - ch * focus_y) * blend
        shx, shy = shake(tt)
        ox += shx * lv / z; oy += shy * lv / z
        ox = min(max(0, ox), W * lv - cw); oy = min(max(0, oy), H * lv - ch)
        x0, y0 = int(ox), int(oy)
        x1, y1 = min(W * lv, x0 + int(round(cw))), min(H * lv, y0 + int(round(ch)))
        reg = scene_region(tt, lv, x0, y0, x1, y1)
        img = cv2.resize(reg, (W, H), interpolation=cv2.INTER_AREA if z * 1.0 < lv else cv2.INTER_LINEAR)
        return img, ((fx * lv - x0) * W / cw, (fy * lv - y0) * H / ch)

    def frame(tt):
        # motion blur during whip pans: average sub-frames
        moving = any(0 < tt - s < WHIP for s in starts + [fin])
        if moving:
            subs = [view(tt - k / (FPS * 3))[0] for k in range(3)]
            base = sum(subs) / 3
            _, (sfx, sfy) = view(tt)
        else:
            base, (sfx, sfy) = view(tt)
        if tt < INTRO:
            a = 1 if tt < INTRO - 0.4 else max(0, (INTRO - tt) / 0.4)
            pop = ease_out_back(min(1, max(0, (tt - 0.15) / 0.45)), 2.2)
            ms.over(base, L["title"], alpha=min(1, tt / 0.2) * a, scale=0.4 + 0.6 * pop, center=(W / 2, 380))
        for i, s in enumerate(starts):
            lt = tt - s
            if 0 <= lt - WHIP < 0.12:   # white flash on arrival
                base = base + (255 - base) * (0.35 * (1 - (lt - WHIP) / 0.12))
            if not (CARD_IN <= lt <= ITEM):
                continue
            q = lt - CARD_IN
            p = ease_out_back(min(1, q / 0.4), 1.6)
            dy = -1000 + (1 - p) * -800
            ang = (1 - p) * -10
            a = min(1, q / 0.12)
            if lt > ITEM - CARD_OUT:
                r = (lt - (ITEM - CARD_OUT)) / CARD_OUT
                a *= 1 - r; dy += -900 * r * r; ang += 8 * r
            ms.over(base, L[f"card{i}"], alpha=a, dy=dy, angle=ang, center=(W / 2, 1430))
            if q < 1.1:
                ms.sparkles(base, sfx, sfy, q / 1.1, i)
                ms.sparkles(base, 900, 560, q / 1.1, i + 7)
        if tt < fin + FINALE:
            ms.over(base, L["foot"])
        if SINK < tt < fin + FINALE:
            q = tt - SINK
            ms.over(base, L["inhole"], alpha=min(1, q / 0.1), scale=0.3 + 0.7 * ease_out_back(min(1, q / 0.35), 2.4), center=(W / 2, 540))
            ms.sparkles(base, HOLE[0], HOLE[1] - 40, min(1, q / 1.0), 3)
        if tt > fin + FINALE - 0.3:
            q = min(1, (tt - (fin + FINALE - 0.3)) / 0.5)
            base = base * (1 - q) + end_bg * q
            lt = tt - (fin + FINALE - 0.1)
            if lt > 0:
                ms.over(base, L["outro"], alpha=min(1, lt / 0.3), scale=0.6 + 0.4 * ease_out_back(min(1, lt / 0.5)), center=(W / 2, 900))
        return np.clip(base, 0, 255).astype(np.uint8)

    if preview_times:
        paths = []
        for tt in preview_times:
            p = out / f"bh_preview_{tt:05.2f}.jpg"
            cv2.imwrite(str(p), frame(tt), [cv2.IMWRITE_JPEG_QUALITY, 88])
            paths.append(str(p))
        return paths

    wav = out / "short-ballhead-music.wav"
    ms.music(wav, dur, starts + [IMPACT, SINK])
    tmpmp4 = out / "short-ballhead.tmp.mp4"
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                             "-r", str(FPS), "-i", "-", "-i", str(wav), "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                             "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                             "-shortest", "-movflags", "+faststart", str(tmpmp4)], stdin=subprocess.PIPE)
    for fi in range(int(dur * FPS)):
        proc.stdin.write(frame(fi / FPS).tobytes())
    proc.stdin.close()
    if proc.wait() == 0:
        tmpmp4.rename(out / "short-ballhead.mp4")
    wav.unlink(missing_ok=True)
    return [str(out / "short-ballhead.mp4")]


if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "deals.json")
    dst = sys.argv[2] if len(sys.argv) > 2 else str(ROOT / "short")
    prev = [float(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else None
    print("\n".join(render(src, dst, prev)))
