#!/usr/bin/env python3
"""Render the daily carousel (cover + one slide per list, top 5 each) from deals.json.

Usage: python3 tools/make_slides.py [deals.json] [output_dir]
Writes 01-cover.png ... 07-carts.png at 1080x1350 (4:5, fits Instagram, Facebook and TikTok).
"""
import base64, html, json, pathlib, sys
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import daily_theme  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
LISTS = [("clubs", "Golf Clubs"), ("apparel", "Clothing & Accessories"), ("shoes", "Golf Shoes"),
         ("accessories", "Golf Accessories"), ("bags", "Golf Bags"), ("carts", "Golf Carts")]
SITE = "top20dailygolfdeals.com"


def b64(p):
    return base64.b64encode(pathlib.Path(p).read_bytes()).decode()


SMALL = {"a", "an", "the", "of", "and", "or", "but", "by", "on", "in", "to", "for", "at", "with", "as", "nor"}


def list_date(data):
    """The list's date as MM/DD/YYYY (e.g. 12/21/2026), from deals.json "date" or "updated"."""
    import datetime
    raw = str(data.get("date") or data.get("updated", "")).split(" (")[0].strip()
    for fmt in ("%Y-%m-%d", "%b %d, %Y", "%B %d, %Y", "%m/%d/%Y", "%b %d %Y"):
        try:
            return datetime.datetime.strptime(raw, fmt).strftime("%m/%d/%Y")
        except ValueError:
            pass
    return raw


def tc(t):
    ws = str(t).split(" ")
    return " ".join(w.lower() if i and w.lower() in SMALL else w[:1].upper() + w[1:] for i, w in enumerate(ws))


def money(n):
    return f"${n:,.2f}" if isinstance(n, (int, float)) else html.escape(str(n))


def page(body, logo, bg, t):
    dk, pop, ac = t["dark"], t["pop"], t["accent"]
    fa, fi = b64(ROOT / "tools/fonts/Archivo.ttf"), b64(ROOT / "tools/fonts/Inter.ttf")
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:A;src:url(data:font/ttf;base64,{fa});font-weight:100 900}}
@font-face{{font-family:I;src:url(data:font/ttf;base64,{fi});font-weight:100 900}}
*{{box-sizing:border-box;margin:0}}
body{{width:1080px;height:1350px;font-family:I,sans-serif;color:#13201a;background:#f3f7f2;overflow:hidden}}
.top{{background:{dk};color:#fff;padding:44px 56px 36px;display:flex;align-items:center;gap:26px}}
.top img{{width:118px;height:118px}}
.top small{{display:block;font:600 26px I;opacity:.8;margin-bottom:6px}}
.top h1{{font:800 60px/1.02 A}}
.rows{{padding:26px 44px 0;display:grid;gap:16px}}
.row{{background:#fff;border:2px solid #dbe6dd;border-radius:22px;padding:20px 26px;display:grid;grid-template-columns:78px 1fr auto;gap:4px 22px;align-items:center;height:178px}}
.rk{{grid-row:span 2;font:800 64px A;color:{dk};text-align:center}}
.nm{{font:700 33px/1.15 A;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}}
.st{{font:500 24px I;color:#4d5e55}}
.pr{{grid-row:span 2;text-align:right}}
.pr b{{display:block;font:800 40px A}}
.pr s{{display:block;font:500 24px I;color:#4d5e55;margin:2px 0 8px}}
.off{{display:inline-block;background:{pop};color:#fff;font:800 26px A;border-radius:10px;padding:5px 14px}}
.foot{{position:absolute;left:0;right:0;bottom:0;background:{dk};color:#fff;padding:22px 56px;display:flex;justify-content:space-between;font:600 25px I}}
.cover{{height:1350px;background:linear-gradient(180deg,{dk}40,{dk}ee 58%),url(data:image/jpeg;base64,{bg}) center/cover;color:#fff;padding:90px 70px;display:flex;flex-direction:column;align-items:center;text-align:center}}
.cover img{{width:400px;height:400px;filter:drop-shadow(0 18px 40px rgba(0,0,0,.5))}}
.hero{{position:relative;width:640px;height:400px}}
.hero img.lg{{position:absolute;left:0;top:0;width:400px;height:400px}}
.hero img.hv{{position:absolute;right:-10px;bottom:-14px;width:250px;height:auto}}
.hero .bub{{position:absolute;right:-30px;top:40px;background:#fff;color:{dk};font:800 30px A;border-radius:22px;padding:12px 20px;box-shadow:0 8px 22px rgba(0,0,0,.35)}}
.hero .bub:after{{content:'';position:absolute;left:46px;bottom:-16px;border:10px solid transparent;border-top:16px solid #fff}}
.top .hv{{width:auto;height:150px;margin:-20px -16px -30px auto;filter:drop-shadow(0 6px 12px rgba(0,0,0,.4))}}
.cover h1{{font:800 86px/1.02 A;margin:46px 0 18px;color:{ac};text-shadow:0 4px 18px rgba(0,0,0,.45)}}
.cover .date{{font:800 64px A;letter-spacing:1px;color:{ac};background:rgba(0,0,0,.28);border:3px solid rgba(255,255,255,.7);border-radius:18px;padding:8px 30px;margin:0 0 22px}}
.cover p{{font:500 36px/1.35 I;max-width:880px;opacity:.95}}
.cover ul{{list-style:none;padding:0;margin:34px 0 0;display:flex;flex-wrap:wrap;justify-content:center;gap:12px;max-width:900px}}
.cover li{{border:2px solid {ac};border-radius:999px;padding:10px 22px;font:700 28px A}}
.cover .cta{{margin-top:auto;background:{pop};border-radius:16px;padding:18px 30px;font:800 34px A}}
</style></head><body>{body}</body></html>"""


SHOW_HIVIS = False

def render(deals_path, out_dir):
    data = json.loads(pathlib.Path(deals_path).read_text())
    lists = data.get("lists", {})
    date = list_date(data)
    total = sum(len(v) for v in data.get("lists", {}).values())
    logo = "data:image/png;base64," + b64(ROOT / "img/top20-logo.png")
    # Hi-Vis, DJ's mascot. DJ (12/22/2026): Santa cap on lists dated 12/23-12/25 each year.
    santa = ROOT / "img/mascot-santa.png"
    md = str(data.get("date", ""))[5:10]
    hv = santa if ("12-22" <= md <= "12-25" and santa.exists()) else ROOT / "img/mascot.png"
    hivis = "data:image/png;base64," + b64(hv)
    # DJ (12/24/2026, slower schedule card): Hi-Vis comes off the 8:00 AM deals post; he stays on the website.
    # Set SHOW_HIVIS = True to bring him back.
    hv_cover = f'<img class="hv" src="{hivis}" alt=""><div class="bub">Hi-Vis here!</div>' if SHOW_HIVIS else ""
    hv_top = f'<img class="hv" src="{hivis}" alt="">' if SHOW_HIVIS else ""
    theme = daily_theme.theme_for(data)
    bg = b64(daily_theme.scene_jpeg(theme))
    out = pathlib.Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    slides = []
    chips = "".join(f"<li>{html.escape(t)}</li>" for _, t in LISTS)
    slides.append(("01-cover.png", f"""<div class="cover"><div class="hero"{'' if SHOW_HIVIS else ' style="width:400px"'}><img class="lg" src="{logo}" alt="">{hv_cover}</div>
<h1>Today's Top Golf Deals</h1><div class="date">{html.escape(date)}</div><p>The top 5 from each of our six lists. Swipe through.</p>
<ul>{chips}</ul><div class="cta">{SITE}</div><p style="font-size:28px;margin-top:14px">All Today's Deals on Our Website</p><p style="font-size:24px;margin-top:18px;opacity:.8">#ad · We may earn a commission from links.</p></div>"""))
    for i, (key, title) in enumerate(LISTS, start=2):
        rows = ""
        for r, d in enumerate(lists.get(key, [])[:5], start=1):
            off = round((1 - d["now"] / d["was"]) * 100) if d.get("was") else 0
            rows += (f'<div class="row"><div class="rk">{r}</div><div class="nm">{html.escape(d["name"])}</div>'
                     f'<div class="pr"><b>{money(d["now"])}</b>' + (f'<s>{money(d["was"])}</s>' if d.get("was") else "") +
                     (f'<span class="off">{off}% Off</span>' if off > 0 else "") +
                     f'</div><div class="st">{html.escape(d["store"])}' + (f' · {html.escape(tc(d["type"]))}' if d.get("type") else "") + '</div></div>')
        body = (f'<div class="top"><img src="{logo}" alt=""><div><small>Top 5 of Today\'s Top 20</small><h1>{html.escape(title)}</h1></div>{hv_top}</div>'
                f'<div class="rows">{rows}</div><div class="foot"><span>All Today&#39;s Deals: {SITE}</span><span>#ad · {html.escape(date)}</span></div>')
        if i == len(LISTS) + 1:  # last slide: follow line (follower plan, 12/28/2026)
            body += (f'<div style="position:absolute;left:44px;right:44px;bottom:92px;background:{theme["pop"]};color:#fff;border-radius:18px;'
                     f'padding:12px 20px;text-align:center;font:800 32px A">Follow for Tomorrow&#39;s Top 20 at 8 AM Eastern</div>')
        slides.append((f"{i:02d}-{key}.png", body))
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1080, "height": 1350})
        for name, body in slides:
            pg.set_content(page(body, logo, bg, theme))
            pg.wait_for_timeout(150)
            pg.screenshot(path=str(out / name))
        # cover for the animated video (tools/make_reel.py): no "Swipe through" in a video
        pg.set_content(page(slides[0][1].replace("The top 5 from each of our six lists. Swipe through.", "The top 5 from each of our six lists, one by one."), logo, bg, theme))
        pg.wait_for_timeout(150)
        pg.screenshot(path=str(out / "01-cover-video.png"))
        b.close()
    # SEO checklist (/mnt/project-files/growth/post-seo-checklist.md, DJ 12/22/2026): lead with the
    # search phrase, name real products, platform hashtag limits, specific alt text, no engagement bait.
    def off_of(d):
        return round((1 - d["now"] / d["was"]) * 100) if d.get("was") else 0
    tops = [(key, title, lists[key][0]) for key, title in LISTS if lists.get(key)]
    best = max((t for t in tops), key=lambda t: off_of(t[2]), default=None)
    lead = f"Golf deals for {date}: the biggest markdowns on golf clubs, clothing, shoes, accessories, bags and carts."
    body = ["", "The No. 1 deal in each list (swipe for the top 5):"]
    for key, title, d in tops:
        off = off_of(d)
        body.append(f"\u2022 {title}: {d['name']}, {money(d['now'])}" + (f" ({off}% Off)" if off > 0 else "") + f" at {d['store']}")
    body += ["", "Shopping for a golfer this week? Which of these would you grab first?", "",
             f"Today's Top 20 golf deals: https://{SITE} (or tap the link in our bio), updated every morning",
             "Follow for tomorrow's Top 20 at 8 AM Eastern.",  # follower plan (DJ chose "Start all three", 12/28/2026)
             "Prices change fast; check the store before you buy.", "",
             "#ad We may earn a commission from links, at no cost to you."]
    # Instagram/TikTok: 5 hashtags max (#ad counts). Facebook: 1-3.
    # DJ (12/29/2026): the first caption line of every post is the way to the link. Instagram auto-replies
    # to a DEALS comment with the site link, so its first line says so; elsewhere the address comes first.
    DEALS = "Comment DEALS and we'll message you the link."
    (out / "caption.txt").write_text("\n".join([DEALS, lead] + body + ["", "#golfdeals #golf #golfgear #golfgifts"]))
    # TikTok: our account has no working link anywhere (DJ, 12/27/2026), so tell people to type the address
    ttbody = [l for l in body if not l.startswith("Today's Top 20 golf deals: https://")]
    (out / "caption-tiktok.txt").write_text("\n".join([f"Today's Top 20 golf deals: type {SITE} into your browser", lead] + ttbody + ["", "#golfdeals #golf #golfgear #golfgifts"]))
    # DJ (12/25/2026): a link to the website in every post that can carry one. Meta limits link posts
    # on some unpaid Pages, so Facebook gets the clickable link as the first comment (fb-first-comment.txt).
    fburl = f"https://{SITE}/?utm_source=facebook&utm_medium=daily&utm_campaign=base-daily"
    fbbody = [l for l in body if not l.startswith("Today's Top 20 golf deals: https://")]
    (out / "caption-fb.txt").write_text("\n".join([f"Today's Top 20 golf deals: {SITE}, link in the first comment", lead] + fbbody + ["", "#golfdeals"]))
    (out / "fb-first-comment.txt").write_text(f"All of today's Top 20 golf deals: {fburl}")
    # Alt text per slide, naming the top deals
    alts = {"01-cover.png": (f"Hi-Vis, our yellow golf ball mascot, next to the Top 20 Daily Golf Deals logo: golf deals for {date}"
            if SHOW_HIVIS else f"Top 20 Daily Golf Deals logo: golf deals for {date}")
            + (f", led by {best[2]['name']} at {off_of(best[2])}% off" if best else "") + "."}
    for i, (key, title) in enumerate(LISTS, start=2):
        rows = lists.get(key, [])[:5]
        if rows:
            d = rows[0]
            more = len(rows) - 1
            alts[f"{i:02d}-{key}.png"] = (f"{title} deals for {date}: {d['name']} at {d['store']}, {money(d['now'])}"
                                         + (f", {off_of(d)}% off" if off_of(d) > 0 else "") + (f", and {more} more." if more else "."))
    (out / "alt.json").write_text(json.dumps(alts, indent=1))
    # X: phrase inside the sentence, 2 hashtags max (#ad + #golfdeals), tracked link (counted as 23 characters; cap 280)
    url = f"https://{SITE}/?utm_source=x&utm_medium=daily&utm_campaign=base-daily"
    xs = [f"All Today's Deals: {url}", f"Golf deals for {date}:", ""]
    for key, title, d in tops:
        if off_of(d) > 0:
            xs.append(f"{title}: {off_of(d)}% off")
    tail = ["", "Follow for tomorrow's Top 20 at 8 AM Eastern.", "#ad #golfdeals"]

    def xlen(lines):
        t = "\n".join(lines)
        return len(t) - len(url) + 23  # X counts any link as 23
    while len(xs) > 3 and xlen(xs + tail) > 280:
        xs.pop()
    (out / "caption-x.txt").write_text("\n".join(xs + tail))
    # Deals Short text for each platform, plus the video title (Buffer shows "Untitled Video" otherwise)
    hook = (f"{best[2]['name']}, {off_of(best[2])}% off" if best else "today's best golf markdowns")
    yurl = f"https://{SITE}/?utm_source=youtube&utm_medium=daily&utm_campaign=base-daily"
    xurl = url
    short = {
        "video_title": f"Golf deals for {date}: No. 1 deal in each list",
        "instagram": f"Golf deals for {date}: the No. 1 deal in every list, starting with {hook}.\nShopping for a golfer this week?\nAll Today's Deals: https://{SITE}\n#ad #golfdeals #golf #golfgifts #golfgear",
        "tiktok": f"Golf deals for {date}: the No. 1 deal in every list, starting with {hook}.\nWhich one would you grab?\nAll Today's Deals: https://{SITE}\n#ad #golfdeals #golftok #golf #golfgifts",
        "tiktok_title": f"Golf deals for {date}",
        "facebook": f"Golf deals for {date}: the No. 1 deal in every list, starting with {hook}.\nShopping for a golfer this week?\nAll Today's Deals: https://{SITE} #ad #golfdeals",
        "x": f"Golf deals for {date}: No. 1 deal in each list, led by {hook}. All Today's Deals: {xurl} #ad #golfdeals",
        "youtube_title": f"Golf Deals {date}: No. 1 Deal in Every List #shorts",
        "youtube_description": f"Golf deals for {date}: the No. 1 deal in each of our six lists (golf clubs, clothing, shoes, accessories, bags and carts), starting with {hook}. All Today's Deals: {yurl} (or the link on our channel page). #ad #golfdeals #golf",
    }
    if len(short["x"]) - len(xurl) + 23 > 280:
        short["x"] = f"Golf deals for {date}: No. 1 deal in each list. All Today's Deals: {xurl} #ad #golfdeals"
    (out / "short-captions.json").write_text(json.dumps(short, indent=1, ensure_ascii=False))
    return [str(out / n) for n, _ in slides] + [str(out / f) for f in ("caption.txt", "caption-tiktok.txt", "caption-fb.txt", "fb-first-comment.txt", "caption-x.txt", "alt.json", "short-captions.json")]


if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "deals.json")
    dst = sys.argv[2] if len(sys.argv) > 2 else str(ROOT / "slides")
    print("\n".join(render(src, dst)))
