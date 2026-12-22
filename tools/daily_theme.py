"""Daily look for the posts: a different golf scene and color set each day (DJ, 12/22/2026).

theme_for(data) picks the day's theme from the list date, so every post made the same day matches and
the look changes each day in a fixed 9-day rotation. Scenes are drawn here (no licensed photos needed);
scene_jpeg(theme) renders one to img/scenes/<name>.jpg once and reuses it.

Usage: python3 tools/daily_theme.py   -> renders every scene into img/scenes/
"""
import datetime, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCENES = ROOT / "img/scenes"

# name, sky top/bottom, sun color, sun position (x,y), far hills, near hills, trees, fairway top/bottom, extras,
# accent (headline/date text), dark (bars), pop (badges / buttons)
THEMES = [
    dict(name="photo", photo=True, accent="#ffffff", dark="#1b3a27", pop="#db5538"),
    dict(name="sunrise", sky=("#ffb27a", "#ffe2b8"), sun="#fff1c4", sun_xy=(780, 520), far="#c99a8a", near="#9a8b6e",
         trees="#4c5e3d", fw=("#8fbf5a", "#3f7f39"), extra="mist", accent="#ffd27a", dark="#6b2f1f", pop="#e86a2c"),
    dict(name="midday", sky=("#2f8be0", "#bfe6fb"), sun="#fff6b0", sun_xy=(200, 360), far="#8fc29a", near="#6aa874",
         trees="#2d6236", fw=("#8fd35f", "#3a983a"), extra="clouds", accent="#fff36b", dark="#0f4a7a", pop="#ff7a1a"),
    dict(name="sunset", sky=("#6a2c7a", "#ff8a4c"), sun="#ffcf6b", sun_xy=(540, 760), far="#7a3d5c", near="#4f2e45",
         trees="#2a1d2c", fw=("#6f8f3a", "#2e4f25"), extra="", accent="#ffb36b", dark="#3b1640", pop="#ff5a5f"),
    dict(name="seaside", sky=("#5cb6e8", "#d9f1fb"), sun="#ffffff", sun_xy=(860, 300), far="#2c7fb8", near="#1f6aa0",
         trees="#c9b98a", fw=("#93c96a", "#4c8c3e"), extra="sea", accent="#7fe3ff", dark="#0b3d5c", pop="#ffb020"),
    dict(name="desert", sky=("#f29a5c", "#ffd9a0"), sun="#fff3d0", sun_xy=(260, 480), far="#c97a4a", near="#a85f38",
         trees="#5c7a3a", fw=("#9ccc5a", "#4f8f3a"), extra="cactus", accent="#ffe08a", dark="#6a2e14", pop="#2fa36b"),
    dict(name="autumn", sky=("#7fb2d9", "#f2e3c4"), sun="#fff0c0", sun_xy=(820, 420), far="#b3824e", near="#a35a2a",
         trees="#c2451c", fw=("#8cbf55", "#4a7f34"), extra="leaves", accent="#ffc04d", dark="#5a2410", pop="#d8342c"),
    dict(name="twilight", sky=("#0e1f4d", "#4f6fb3"), sun="#f4f1d0", sun_xy=(800, 330), far="#2b3f72", near="#1d2d56",
         trees="#0f1a33", fw=("#3f7a4a", "#1c3f2a"), extra="stars", accent="#9fd0ff", dark="#0e1f4d", pop="#ff7a59"),
    dict(name="mountain", sky=("#4aa0e0", "#e4f3fb"), sun="#ffffff", sun_xy=(220, 300), far="#8fa3b8", near="#5f7c8f",
         trees="#1f4f33", fw=("#86cc5c", "#2f8a3e"), extra="peaks", accent="#c8ff6b", dark="#173b52", pop="#ff5f3d"),
]


def theme_for(data):
    raw = str(data.get("date") or data.get("updated", ""))[:10]
    try:
        d = datetime.date.fromisoformat(raw)
    except ValueError:
        d = datetime.date.today()
    return THEMES[d.toordinal() % len(THEMES)]


def scene_svg(t, w=1080, h=1920):
    s0, s1 = t["sky"]
    sx, sy = t["sun_xy"]
    hz = 1080  # horizon
    g = [f'<defs><linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{s0}"/><stop offset="1" stop-color="{s1}"/></linearGradient>'
         f'<linearGradient id="f" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["fw"][0]}"/><stop offset="1" stop-color="{t["fw"][1]}"/></linearGradient>'
         f'<radialGradient id="g"><stop offset="0" stop-color="{t["sun"]}" stop-opacity=".9"/><stop offset="1" stop-color="{t["sun"]}" stop-opacity="0"/></radialGradient></defs>'
         f'<rect width="{w}" height="{h}" fill="url(#s)"/>']
    ex = t.get("extra", "")
    if ex == "stars":
        import random
        r = random.Random(7)
        g += [f'<circle cx="{r.randint(0, w)}" cy="{r.randint(0, hz - 200)}" r="{r.choice([1.5, 2, 3])}" fill="#fff" opacity="{r.uniform(.4, 1):.2f}"/>' for _ in range(120)]
    g.append(f'<circle cx="{sx}" cy="{sy}" r="300" fill="url(#g)"/><circle cx="{sx}" cy="{sy}" r="{70 if ex != "stars" else 55}" fill="{t["sun"]}"/>')
    if ex == "clouds":
        for cx, cy, k in ((250, 560, 1.2), (760, 430, 1), (560, 720, .8)):
            g.append(f'<g fill="#fff" opacity=".92"><ellipse cx="{cx}" cy="{cy}" rx="{110 * k}" ry="{40 * k}"/><ellipse cx="{cx + 70 * k}" cy="{cy - 30 * k}" rx="{80 * k}" ry="{55 * k}"/><ellipse cx="{cx - 60 * k}" cy="{cy - 15 * k}" rx="{60 * k}" ry="{40 * k}"/></g>')
    if ex == "peaks":
        g.append(f'<path d="M-40,{hz - 60} L180,{hz - 420} L330,{hz - 250} L520,{hz - 560} L720,{hz - 300} L880,{hz - 460} L1120,{hz - 120} L1120,{hz} L-40,{hz}Z" fill="{t["far"]}"/>'
                 f'<path d="M180,{hz - 420} L240,{hz - 340} L200,{hz - 330} L160,{hz - 370}Z M520,{hz - 560} L600,{hz - 450} L540,{hz - 440} L470,{hz - 480}Z M880,{hz - 460} L940,{hz - 380} L860,{hz - 390}Z" fill="#fff"/>')
    else:
        g.append(f'<path d="M0,{hz - 150} C200,{hz - 260} 360,{hz - 190} 520,{hz - 230} C700,{hz - 280} 860,{hz - 180} 1080,{hz - 240} L1080,{hz} L0,{hz}Z" fill="{t["far"]}"/>')
    if ex == "sea":
        g.append(f'<rect x="0" y="{hz - 120}" width="{w}" height="160" fill="{t["near"]}"/>'
                 + "".join(f'<path d="M{x},{hz - 80 + (x % 3) * 30} q20,-10 40,0" stroke="#fff" stroke-width="4" fill="none" opacity=".6"/>' for x in range(30, w, 110)))
    else:
        g.append(f'<path d="M0,{hz - 60} C240,{hz - 140} 420,{hz - 80} 640,{hz - 120} C820,{hz - 150} 960,{hz - 90} 1080,{hz - 110} L1080,{hz + 40} L0,{hz + 40}Z" fill="{t["near"]}"/>')
    if ex == "cactus":
        for x, k in ((140, 1.2), (900, 1), (980, .7)):
            g.append(f'<g fill="{t["trees"]}"><rect x="{x - 14 * k}" y="{hz - 170 * k}" width="{28 * k}" height="{180 * k}" rx="{14 * k}"/>'
                     f'<rect x="{x - 60 * k}" y="{hz - 120 * k}" width="{22 * k}" height="{70 * k}" rx="{11 * k}"/><rect x="{x - 60 * k}" y="{hz - 62 * k}" width="{60 * k}" height="{20 * k}" rx="10"/>'
                     f'<rect x="{x + 38 * k}" y="{hz - 140 * k}" width="{22 * k}" height="{70 * k}" rx="{11 * k}"/><rect x="{x}" y="{hz - 82 * k}" width="{60 * k}" height="{20 * k}" rx="10"/></g>')
    elif ex == "sea":
        g.append(f'<path d="M0,{hz + 20} C300,{hz - 20} 700,{hz - 10} 1080,{hz + 10} L1080,{hz + 60} L0,{hz + 60}Z" fill="{t["trees"]}"/>')
    else:
        tr = [(40, 1.2), (150, .9), (260, 1.1), (820, 1), (930, 1.3), (1040, .9)]
        for x, k in tr:
            if ex == "leaves":
                g.append(f'<rect x="{x - 8}" y="{hz - 40}" width="16" height="60" fill="#4a2d1a"/><circle cx="{x}" cy="{hz - 90 * k}" r="{70 * k}" fill="{t["trees"]}"/><circle cx="{x + 30 * k}" cy="{hz - 60 * k}" r="{45 * k}" fill="#e0861f"/>')
            else:
                g.append(f'<path d="M{x},{hz - 220 * k} L{x + 60 * k},{hz} L{x - 60 * k},{hz}Z" fill="{t["trees"]}"/>')
    g.append(f'<path d="M0,{hz} C300,{hz - 30} 700,{hz - 20} 1080,{hz - 30} L1080,{h} L0,{h}Z" fill="url(#f)"/>')
    for x in range(-700, 1900, 260):
        g.append(f'<path d="M{x},{h} L{540 + (x - 540) * .15:.0f},{hz} L{540 + (x + 130 - 540) * .15:.0f},{hz} L{x + 130},{h}Z" fill="#fff" opacity=".06"/>')
    g.append(f'<ellipse cx="700" cy="{hz + 50}" rx="200" ry="40" fill="#ffffff" opacity=".18"/><ellipse cx="740" cy="{hz + 48}" rx="12" ry="5" fill="#111"/>'
             f'<path d="M740,{hz + 48} L740,{hz - 130}" stroke="#f4f4f4" stroke-width="6"/><path d="M740,{hz - 130} L820,{hz - 110} L740,{hz - 88}Z" fill="{t["pop"]}"/>'
             f'<ellipse cx="260" cy="{hz + 150}" rx="150" ry="34" fill="#f1e2b2" opacity=".85"/>')
    if ex == "mist":
        g.append(f'<rect x="0" y="{hz - 140}" width="{w}" height="160" fill="#fff" opacity=".22"/>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{"".join(g)}</svg>'


def scene_jpeg(t):
    """Path of the day's background JPEG (1080x1920), rendering it once if needed."""
    if t.get("photo"):
        return ROOT / "img/top20-background.jpg"
    p = SCENES / f"{t['name']}.jpg"
    if not p.exists():
        from playwright.sync_api import sync_playwright
        SCENES.mkdir(parents=True, exist_ok=True)
        with sync_playwright() as pw:
            b = pw.chromium.launch()
            pg = b.new_page(viewport={"width": 1080, "height": 1920})
            pg.set_content(f'<html><body style="margin:0">{scene_svg(t)}</body></html>')
            pg.screenshot(path=str(p), type="jpeg", quality=90)
            b.close()
    return p


if __name__ == "__main__":
    for t in THEMES:
        print(scene_jpeg(t))
