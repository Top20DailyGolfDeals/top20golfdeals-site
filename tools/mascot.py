"""Top 20's mascot, "Tee-Twenty": a golf ball whose ball is his whole body, with rubber-hose arms and legs,
white cartoon gloves, green-and-white golf shoes and the green T20 cap. Original artwork drawn here.

mascot_svg(pose) returns an SVG string (viewBox 0 0 760 780). Poses: "thumbs", "wave" (site). mood: happy, excited, wink, surprised, flat (unimpressed).
Usage: python3 tools/mascot.py  -> writes img/mascot.png (transparent, for the website)
"""
import math, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
INK = 'stroke="#121212" stroke-width="8" stroke-linejoin="round" stroke-linecap="round"'
CAP, CAP_DK = "#1b7a4a", "#14593a"
CX, CY, R = 380, 380, 190   # ball body


def limb(x0, y0, x1, y1, bend):
    """A rubber-hose limb: thick black curve from (x0,y0) to (x1,y1), bowed sideways by `bend`."""
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy) or 1
    qx, qy = mx - dy / L * bend, my + dx / L * bend
    return f'<path d="M{x0},{y0} Q{qx:.0f},{qy:.0f} {x1},{y1}" fill="none" stroke="#121212" stroke-width="20" stroke-linecap="round"/>'


def glove_fist(x, y, ang=0):
    """Gloved hand, closed, with a cuff. (x,y) = wrist."""
    return (f'<g transform="translate({x},{y}) rotate({ang})">'
            f'<rect x="-26" y="-14" width="52" height="26" rx="10" fill="#fff" {INK}/>'
            f'<path d="M-34,10 C-44,40 -30,76 2,78 C36,80 50,48 40,16 Z" fill="#fff" {INK}/>'
            f'<path d="M-14,40 C-6,48 10,48 20,40 M-18,58 C-6,66 10,66 22,58" stroke="#121212" stroke-width="5" fill="none" stroke-linecap="round"/></g>')


def glove_thumb(x, y, ang=0):
    """Gloved thumbs-up, knuckles to the viewer. (x,y) = wrist (bottom of the cuff)."""
    return (f'<g transform="translate({x},{y}) rotate({ang})">'
            f'<rect x="-24" y="-30" width="48" height="30" rx="10" fill="#fff" {INK}/>'
            f'<rect x="-36" y="-96" width="80" height="72" rx="26" fill="#fff" {INK}/>'
            f'<rect x="-30" y="-150" width="30" height="74" rx="15" fill="#fff" {INK}/>'
            f'<path d="M-2,-76 L38,-76 M-2,-56 L38,-56 M2,-38 L36,-38" stroke="#121212" stroke-width="5" stroke-linecap="round"/></g>')


def glove_wave(x, y, ang=0):
    """Open gloved hand, three fingers and thumb. (x,y) = wrist."""
    fingers = ''.join(f'<rect x="{fx}" y="-96" width="24" height="64" rx="12" fill="#fff" {INK} transform="rotate({fr} {fx + 12} -36)"/>'
                      for fx, fr in ((-38, -10), (-12, 0), (14, 10)))
    return (f'<g transform="translate({x},{y}) rotate({ang})">{fingers}'
            f'<path d="M-40,-44 C-46,-10 -30,14 0,14 C30,14 46,-10 40,-44 Z" fill="#fff" {INK}/>'
            f'<rect x="34" y="-60" width="22" height="48" rx="11" fill="#fff" {INK} transform="rotate(40 45 -36)"/>'
            f'<rect x="-26" y="6" width="52" height="24" rx="10" fill="#fff" {INK}/></g>')


def shoe(x, y, flip=1):
    """Green-and-white golf shoe; (x,y) = ankle, toe points in `flip` direction."""
    spikes = ''.join(f'<path d="M{sx},44 l6,12 l6,-12Z" fill="#121212"/>' for sx in (-30, -2, 26, 54))
    return (f'<g transform="translate({x},{y}) scale({flip},1)">{spikes}'
            f'<path d="M-40,4 C-40,-14 -10,-20 8,-10 C40,-6 92,6 96,30 C98,44 88,48 76,48 L-34,48 C-48,48 -50,20 -40,4Z" fill="#fff" {INK}/>'
            f'<path d="M-6,-10 C14,-8 40,0 54,12 C40,30 8,30 -10,20 Z" fill="{CAP}" stroke="#121212" stroke-width="5" stroke-linejoin="round"/>'
            f'<path d="M-40,36 L94,36" stroke="#121212" stroke-width="6"/>'
            f'<path d="M64,8 C76,12 86,20 90,30" stroke="{CAP}" stroke-width="8" fill="none" stroke-linecap="round"/>'
            f'<circle cx="14" cy="4" r="4" fill="#121212"/><circle cx="28" cy="8" r="4" fill="#121212"/></g>')


def ball_body():
    dimples = ''.join(
        f'<ellipse cx="{CX + x}" cy="{CY + y}" rx="{11 * (1 - (x * x + y * y) / (R * R) * .45):.1f}" ry="{9 * (1 - (x * x + y * y) / (R * R) * .55):.1f}" fill="#d9dfe2"/>'
        for x in range(-180, 190, 34) for y in range(-180, 190, 30)
        if (x + (y // 30 % 2) * 17) ** 2 + y ** 2 < (R - 18) ** 2)
    return (f'<defs><radialGradient id="bb" cx="38%" cy="32%" r="75%"><stop offset="0" stop-color="#ffffff"/><stop offset=".62" stop-color="#f1f4f5"/><stop offset="1" stop-color="#c6ced2"/></radialGradient>'
            f'<clipPath id="bc"><circle cx="{CX}" cy="{CY}" r="{R}"/></clipPath></defs>'
            f'<circle cx="{CX}" cy="{CY}" r="{R}" fill="url(#bb)"/>'
            f'<g clip-path="url(#bc)">{dimples}</g>'
            f'<circle cx="{CX}" cy="{CY}" r="{R}" fill="none" stroke="#121212" stroke-width="9"/>'
            f'<path d="M{CX - 120},{CY - 120} C{CX - 90},{CY - 150} {CX - 40},{CY - 166} {CX},{CY - 168}" stroke="#fff" stroke-width="14" fill="none" stroke-linecap="round" opacity=".9"/>')


FACE_DEFS = ('<radialGradient id="iris" cx="45%" cy="38%" r="60%"><stop offset="0" stop-color="#7cc4ff"/><stop offset=".55" stop-color="#2f8be0"/><stop offset="1" stop-color="#16508f"/></radialGradient>'
             '<radialGradient id="eyew" cx="50%" cy="35%" r="70%"><stop offset=".6" stop-color="#ffffff"/><stop offset="1" stop-color="#d7dde0"/></radialGradient>'
             '<radialGradient id="blush"><stop offset="0" stop-color="#ff7d8a" stop-opacity=".75"/><stop offset="1" stop-color="#ff7d8a" stop-opacity="0"/></radialGradient>'
             '<radialGradient id="sock"><stop offset=".55" stop-color="#9aa6ad" stop-opacity=".35"/><stop offset="1" stop-color="#9aa6ad" stop-opacity="0"/></radialGradient>'
             '<linearGradient id="mouthg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a0f14"/><stop offset="1" stop-color="#8a2230"/></linearGradient>'
             '<radialGradient id="tongue" cx="50%" cy="30%" r="70%"><stop offset="0" stop-color="#ff9aa0"/><stop offset="1" stop-color="#e2556a"/></radialGradient>')


def _eye(ex, ey, rx=36, ry=48, look=(10, 8), lid=0.0, lower=True):
    """One eye with socket shadow, shaded white, gradient iris, two highlights and an upper lid (0 = open, 1 = shut)."""
    px, py = ex + look[0], ey + look[1]
    g = (f'<ellipse cx="{ex}" cy="{ey + 4}" rx="{rx + 16}" ry="{ry + 16}" fill="url(#sock)"/>'
         f'<ellipse cx="{ex}" cy="{ey}" rx="{rx}" ry="{ry}" fill="url(#eyew)" {INK}/>'
         f'<clipPath id="ec{ex}"><ellipse cx="{ex}" cy="{ey}" rx="{rx - 3}" ry="{ry - 3}"/></clipPath><g clip-path="url(#ec{ex})">'
         f'<ellipse cx="{px}" cy="{py}" rx="{rx * .56:.0f}" ry="{ry * .56:.0f}" fill="url(#iris)" stroke="#0e2f55" stroke-width="3"/>'
         f'<ellipse cx="{px + 1}" cy="{py + 2}" rx="{rx * .27:.0f}" ry="{ry * .29:.0f}" fill="#0b0b0b"/>'
         f'<circle cx="{px + rx * .2:.0f}" cy="{py - ry * .22:.0f}" r="{rx * .16:.0f}" fill="#fff"/>'
         f'<circle cx="{px - rx * .18:.0f}" cy="{py + ry * .22:.0f}" r="{rx * .07:.0f}" fill="#fff" opacity=".85"/>')
    if lid > 0:
        top = ey - ry - 4; edge = ey - ry + 2 * ry * lid
        g += f'<path d="M{ex - rx - 4},{top} L{ex + rx + 4},{top} L{ex + rx + 4},{edge:.0f} Q{ex},{edge + 10:.0f} {ex - rx - 4},{edge:.0f}Z" fill="#e4e9eb" stroke="#121212" stroke-width="6"/>'
    g += '</g>'
    if lower:
        g += f'<path d="M{ex - rx * .6:.0f},{ey + ry + 10} Q{ex},{ey + ry + 18} {ex + rx * .6:.0f},{ey + ry + 10}" stroke="#8d989e" stroke-width="4" fill="none" stroke-linecap="round" opacity=".7"/>'
    return g


def _brow(x0, y0, x1, y1, lift):
    """Tapered brow from (x0,y0) to (x1,y1), arched up by `lift`."""
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2 - lift
    return (f'<path d="M{x0},{y0} Q{mx:.0f},{my - 8:.0f} {x1},{y1} Q{mx:.0f},{my + 6:.0f} {x0},{y0 + 6}Z" fill="#121212" stroke="#121212" stroke-width="7" stroke-linejoin="round"/>')


def face(mood="happy", look=18):
    """Expressions: happy (default), excited, wink, surprised, flat (unimpressed)."""
    f, cx, cy = look, CX, CY
    L, Rr = cx - 52 + f, cx + 52 + f
    g = [f'<ellipse cx="{cx - 104 + f}" cy="{cy + 38}" rx="34" ry="22" fill="url(#blush)"/><ellipse cx="{cx + 110 + f}" cy="{cy + 34}" rx="34" ry="22" fill="url(#blush)"/>']
    if mood == "flat":
        g += [_brow(L - 40, cy - 76, L + 34, cy - 72, 0), _brow(Rr - 34, cy - 72, Rr + 40, cy - 76, 0),
              _eye(L, cy - 20, 36, 40, (10, 10), .48), _eye(Rr, cy - 20, 36, 40, (12, 10), .48),
              f'<path d="M{cx - 54 + f},{cy + 74} Q{cx + 2 + f},{cy + 68} {cx + 58 + f},{cy + 70}" stroke="#121212" stroke-width="10" fill="none" stroke-linecap="round"/>',
              f'<path d="M{cx + 50 + f},{cy + 62} q12,6 10,18" stroke="#121212" stroke-width="6" fill="none" stroke-linecap="round"/>']
        return ''.join(g)
    big = mood in ("excited", "surprised")
    lift = {"happy": 14, "excited": 26, "wink": 14, "surprised": 30}.get(mood, 14)
    ey = cy - 26 - (6 if big else 0)
    ry = 54 if big else 48
    g += [_brow(L - 42, cy - 88 - lift // 2, L + 34, cy - 92 - lift // 2, lift), _brow(Rr - 34, cy - 94 - lift // 2, Rr + 42, cy - 90 - lift // 2, lift)]
    if mood == "wink":
        g += [_eye(L, ey, 36, ry, (12, 8)),
              f'<path d="M{Rr - 36},{ey + 4} Q{Rr},{ey - 26} {Rr + 36},{ey + 4}" stroke="#121212" stroke-width="10" fill="none" stroke-linecap="round"/>'
              f'<path d="M{Rr - 30},{ey + 16} Q{Rr},{ey + 6} {Rr + 30},{ey + 16}" stroke="#8d989e" stroke-width="4" fill="none" stroke-linecap="round"/>']
    else:
        g += [_eye(L, ey, 36, ry, (12, 8) if mood != "surprised" else (0, 0)), _eye(Rr, ey, 36, ry, (12, 8) if mood != "surprised" else (0, 0))]
    if mood == "surprised":
        g += [f'<ellipse cx="{cx + 4 + f}" cy="{cy + 82}" rx="30" ry="38" fill="url(#mouthg)" {INK}/>'
              f'<ellipse cx="{cx + 4 + f}" cy="{cy + 100}" rx="18" ry="12" fill="url(#tongue)"/>']
        return ''.join(g)
    drop = 28 if mood == "excited" else 0
    m0, m1 = cx - 86 + f, cx + 92 + f
    mouth = f'M{m0},{cy + 40} C{cx - 40 + f},{cy + 60} {cx + 50 + f},{cy + 60} {m1},{cy + 34} C{cx + 80 + f},{cy + 132 + drop} {cx - 76 + f},{cy + 136 + drop} {m0},{cy + 40}Z'
    g += [f'<clipPath id="mc"><path d="{mouth}"/></clipPath>',
          f'<path d="{mouth}" fill="url(#mouthg)"/>',
          f'<g clip-path="url(#mc)">'
          f'<path d="M{m0},{cy + 30} C{cx - 30 + f},{cy + 58} {cx + 44 + f},{cy + 58} {m1},{cy + 26} L{m1},{cy + 58} C{cx + 40 + f},{cy + 82} {cx - 30 + f},{cy + 82} {m0},{cy + 62}Z" fill="#fff"/>'
          f'<path d="M{m0},{cy + 62} C{cx - 30 + f},{cy + 82} {cx + 40 + f},{cy + 82} {m1},{cy + 58}" stroke="#c9d0d4" stroke-width="5" fill="none"/>'
          + ''.join(f'<path d="M{cx + x + f},{cy + 54} L{cx + x + f},{cy + 76}" stroke="#d5dadd" stroke-width="3"/>' for x in (-40, -10, 22, 52)) +
          f'<ellipse cx="{cx + 6 + f}" cy="{cy + 124 + drop}" rx="58" ry="{30 + drop // 3}" fill="url(#tongue)"/>'
          f'<path d="M{cx + 6 + f},{cy + 104 + drop} L{cx + 6 + f},{cy + 128 + drop}" stroke="#c23f55" stroke-width="4" stroke-linecap="round"/></g>',
          f'<path d="{mouth}" fill="none" {INK}/>',
          f'<path d="M{m0 - 10},{cy + 30} q8,10 4,22 M{m1 + 10},{cy + 24} q-8,10 -4,22" stroke="#121212" stroke-width="6" fill="none" stroke-linecap="round"/>']
    return ''.join(g)


def face_flat(look=18):
    return face("flat", look)


def cap():
    cx, cy = CX, CY - R + 40
    return (f'<g transform="rotate(10 {cx} {cy})">'
            f'<path d="M{cx - 150},{cy + 14} C{cx - 140},{cy - 120} {cx + 140},{cy - 120} {cx + 150},{cy + 14}Z" fill="{CAP}" {INK}/>'
            f'<path d="M{cx - 44},{cy - 84} C{cx - 52},{cy - 50} {cx - 52},{cy - 16} {cx - 44},{cy + 10} M{cx + 44},{cy - 84} C{cx + 52},{cy - 50} {cx + 52},{cy - 16} {cx + 44},{cy + 10}" stroke="{CAP_DK}" stroke-width="6" fill="none"/>'
            f'<path d="M{cx - 154},{cy + 12} C{cx - 60},{cy - 14} {cx + 110},{cy - 14} {cx + 250},{cy + 30} C{cx + 262},{cy + 40} {cx + 254},{cy + 58} {cx + 232},{cy + 56} C{cx + 110},{cy + 26} {cx - 60},{cy + 26} {cx - 154},{cy + 36}Z" fill="{CAP_DK}" {INK}/>'
            f'<rect x="{cx - 46}" y="{cy - 62}" width="92" height="40" rx="10" fill="#fff" {INK}/>'
            f'<text x="{cx}" y="{cy - 32}" font-family="Arial Black,Arial" font-weight="900" font-size="28" fill="#1b3a27" text-anchor="middle">T20</text>'
            f'<circle cx="{cx}" cy="{cy - 104}" r="12" fill="#fff" stroke="#121212" stroke-width="5"/></g>')


def driver(hx, hy, ang, length=200):
    """Driver held at (hx,hy), shaft pointing `ang` degrees (0 = straight down)."""
    a = math.radians(ang)
    kx, ky = hx + math.sin(a) * length, hy + math.cos(a) * length
    return (f'<path d="M{hx},{hy} L{kx:.0f},{ky:.0f}" stroke="#121212" stroke-width="16" stroke-linecap="round"/>'
            f'<path d="M{hx},{hy} L{kx:.0f},{ky:.0f}" stroke="#c7cdd1" stroke-width="7" stroke-linecap="round"/>'
            f'<path d="M{hx},{hy} L{hx + math.sin(a) * 60:.0f},{hy + math.cos(a) * 60:.0f}" stroke="#121212" stroke-width="18" stroke-linecap="round"/>'
            f'<g transform="translate({kx:.0f},{ky:.0f})"><path d="M-40,-16 C-18,-44 54,-42 66,-6 C72,22 50,38 14,40 L-34,40 C-54,30 -58,-2 -40,-16Z" fill="#26282b" {INK}/>'
            f'<path d="M-20,-14 C2,-30 40,-28 52,-8" stroke="#6b7278" stroke-width="5" fill="none" stroke-linecap="round"/></g>')


def mascot_svg(pose="thumbs", mood="happy"):
    g = []
    # legs + shoes (behind the ball)
    g += [limb(CX - 70, CY + 160, CX - 110, 700, -18), limb(CX + 70, CY + 160, CX + 96, 700, 18),
          shoe(CX - 110, 700, -1), shoe(CX + 96, 700, 1)]
    if pose == "thumbs":
        g += [limb(CX - 178, CY + 10, CX - 250, CY - 110, -40), limb(CX + 180, CY + 40, CX + 236, CY + 150, 26),
              driver(CX + 256, CY + 196, 14, 125)]
    elif pose == "wave":
        g += [limb(CX - 178, CY + 10, CX - 256, CY - 120, -40), limb(CX + 180, CY + 40, CX + 236, CY + 150, 26),
              driver(CX + 256, CY + 196, 14, 125)]
    g += [f"<defs>{FACE_DEFS}</defs>", ball_body(), face(mood), cap()]
    if pose == "thumbs":
        g += [glove_thumb(CX - 250, CY - 96, -12), glove_fist(CX + 236, CY + 150, -30)]
    elif pose == "wave":
        g += [glove_wave(CX - 256, CY - 120, -18), glove_fist(CX + 236, CY + 150, -30)]
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 780" width="760" height="780">{"".join(g)}</svg>'


def render_png(svg, path, w=760, h=780):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": w, "height": h})
        pg.set_content(f'<html><body style="margin:0;background:transparent">{svg}</body></html>')
        pg.screenshot(path=str(path), omit_background=True); b.close()


if __name__ == "__main__":
    import sys
    out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "img/mascot.png"
    render_png(mascot_svg(sys.argv[2] if len(sys.argv) > 2 else "wave", sys.argv[3] if len(sys.argv) > 3 else "happy"), out)
    print(out)
