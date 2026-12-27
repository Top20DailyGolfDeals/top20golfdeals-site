#!/usr/bin/env python3
"""Build the search pages from deals.json. Run after every deals.json update, then commit everything it changed.

  python3 tools/build_pages.py

Writes: six category pages (/golf-club-deals/ ...), the driver guide, sitemap.xml, feed.xml,
data/price-log.json (every price we have listed, by date), and the static list inside index.html
(so search engines and AI tools can read the deals without running JavaScript).
Standard library only. Safe to run twice in a day.
"""
import datetime, html, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://top20dailygolfdeals.com'
E = html.escape

CATS = {
 'clubs': dict(slug='golf-club-deals', label='Golf Clubs', short='Golf Club', noun='golf club', h1="Today's Best Golf Club Deals",
  tips=[('Last-generation drivers are usually the best value.', 'When a brand launches a new driver, the outgoing model is marked down while it is still current technology. Check the model year before you compare percentages: a bigger discount on a much older club is not always the better buy.'),
        ('Check loft, shaft flex and hand before you click.', 'Clearance stock is often down to a few configurations. A half-price driver in the wrong flex is not a deal.'),
        ('Compare iron sets by the number of clubs.', 'One store may price a 5-PW set and another a 4-AW set. Divide the price by the number of clubs to compare fairly.')]),
 'apparel': dict(slug='golf-clothing-deals', label='Golf Clothing', short='Golf Clothing', noun='golf clothing', h1="Today's Best Golf Clothing Deals",
  tips=[('Look at the size run first.', 'Deep apparel discounts often mean only a few sizes are left. Open the deal and check your size before anything else.'),
        ('Buy rain gear and layers out of season.', 'Outerwear is easiest to find on sale once the coldest weeks have passed in most of the country.'),
        ('Check the return policy on clearance.', 'Some stores treat clearance clothing as final sale, and brands do not all fit the same.')]),
 'shoes': dict(slug='golf-shoe-deals', label='Golf Shoes', short='Golf Shoe', noun='golf shoe', h1="Today's Best Golf Shoe Deals",
  tips=[('Spiked or spikeless?', 'Spiked shoes hold better on wet turf and slopes. Spikeless shoes are easier to wear off the course and on hard, dry fairways.'),
        ('Waterproofing matters more than looks.', 'If you play early mornings or in winter, look for a stated waterproof warranty on the store page.'),
        ('Check width as well as length.', 'Discounted pairs are often left in medium width only. If you wear wide, filter for it on the store page first.')]),
 'accessories': dict(slug='golf-accessory-deals', label='Golf Accessories', short='Golf Accessory', noun='golf accessory', h1="Today's Best Golf Accessory Deals",
  tips=[('Gloves are worth buying in twos.', 'Rotating gloves lets each one dry between rounds, so a glove sale is a good time to stock up.'),
        ('Rangefinders: check for slope and a tournament switch.', 'Slope helps in practice but must be turned off where the rules of the competition do not allow it.'),
        ('Measure your space before buying a net or mat.', 'Check the listed dimensions and your ceiling height, and leave room for a full swing.')]),
 'bags': dict(slug='golf-bag-deals', label='Golf Bags', short='Golf Bag', noun='golf bag', h1="Today's Best Golf Bag Deals",
  tips=[('Match the bag to how you play.', 'Stand bags suit walkers. Cart bags carry more, weigh more and have pockets that face forward when strapped in.'),
        ('Check the weight, not just the photo.', 'Two stand bags that look alike can be pounds apart, and you will notice on the back nine.'),
        ('Team, logo and old-color bags drop first.', 'Last season\'s colors are usually the same bag for less money.')]),
 'carts': dict(slug='golf-push-cart-deals', label='Golf Push Carts', short='Golf Push Cart', noun='golf cart', h1="Today's Best Golf Push Cart and Electric Caddy Deals",
  tips=[('Push cart or electric caddy?', 'A push cart is lighter, cheaper and has nothing to charge. An electric caddy costs several times more and does the climbing for you.'),
        ('Check the folded size against your trunk.', 'Folded dimensions are on the store page and vary a lot between models.'),
        ('For electric models, compare battery warranty.', 'The battery is the part most likely to need replacing, so its warranty is worth as much as a small discount.')]),
}
GUIDE = 'guides/2027-golf-drivers-buy-now-or-wait'
SALES = 'guides/after-christmas-golf-sales'
JAN = 'guides/january-golf-sales'
SALES_OVER = '2027-01-02'  # from this list date the after-Christmas guide points readers to the January one
BUDGET = {'clubs': 200, 'apparel': 50, 'shoes': 70, 'accessories': 25, 'bags': 150, 'carts': 300}  # the "under $X" line on each category page

CSS = """.partner{border:2px dashed var(--line);border-radius:12px;padding:12px 16px;margin:18px 0;background:var(--card)}.partner .tag{font-size:.85em;color:var(--mute);margin:0 0 4px}:root{color-scheme:light dark;--bg:light-dark(#ffffff,#0c1a12);--ink:light-dark(#13201a,#eef3ee);--mute:light-dark(#4d5e55,#a9bcb0);--deep:#1b3a27;--green:light-dark(#254d33,#ffd23f);--red:#c2412a;--card:light-dark(#f3f7f2,#132519);--line:light-dark(#dbe6dd,#22392b)}
*{box-sizing:border-box;min-width:0}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 Inter,system-ui,sans-serif}
a{color:inherit}.w{max-width:980px;margin:0 auto}
header{background:var(--deep);color:#fff;padding:12px max(5vw,16px)}header a{color:#fff;text-decoration:none;display:flex;align-items:center;gap:10px;font:800 18px Archivo,sans-serif}header img{width:40px;height:40px}
main{padding:24px max(5vw,16px) 56px}h1{font:800 clamp(30px,5vw,44px)/1.1 Archivo,sans-serif;margin:8px 0}h2{font:800 24px/1.2 Archivo,sans-serif;margin:40px 0 12px}h3{font:700 18px/1.3 Archivo,sans-serif;margin:20px 0 4px}
.crumb,.mute{color:var(--mute);font-size:14px}.lead{font-size:18px;max-width:42em}main>.w>p{max-width:46em}
.cats{display:flex;flex-wrap:wrap;gap:8px;padding:0;margin:16px 0;list-style:none}.cats a{display:block;border:1px solid var(--line);border-radius:999px;padding:10px 16px;text-decoration:none;font-weight:600}.cats a[aria-current]{background:var(--deep);color:#fff}
ol.list{list-style:none;margin:16px 0 0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,290px),1fr));gap:14px}
.deal{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px;display:flex;flex-direction:column;gap:4px}.deal .rank{font:800 26px/1 Archivo,sans-serif;color:var(--green)}.deal .name{font-weight:600;font-size:17px;line-height:1.3;margin:0}
.price{display:flex;gap:10px;align-items:baseline;flex-wrap:wrap}.price b{font:800 22px Archivo,sans-serif}.price s{color:var(--mute)}.off{background:var(--red);color:#fff;border-radius:6px;padding:2px 8px;font-weight:600;font-size:14px}
.go{align-self:flex-start;margin-top:auto;background:var(--deep);color:#fff;text-decoration:none;font-weight:600;border-radius:10px;padding:10px 16px}
.tbl{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:15px}th,td{text-align:left;padding:10px 12px;border-bottom:1px solid var(--line);vertical-align:top}
@media(max-width:640px){.stack tr{display:block;border-bottom:1px solid var(--line);padding:10px 0}.stack td{display:block;border:0;padding:3px 0}.stack tr:first-child{display:none}.stack td:last-child::before{content:"Our take: ";font-weight:600}}
footer{border-top:1px solid var(--line);padding:24px max(5vw,16px);font-size:14px;color:var(--mute)}a:focus-visible{outline:3px solid #ffd23f;outline-offset:2px}"""

def money(n): return f'${n:,.2f}' if isinstance(n, (int, float)) else E(str(n))
def off(d): return round((1 - d['now'] / d['was']) * 100) if d.get('was') and d.get('now') else 0
def mdy(iso): y, m, d = iso.split('-'); return f'{m}/{d}/{y}'
def safe(u): return u if str(u).startswith('https://') else SITE + '/'
def jsonld(o): return '<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False).replace('</', '<\\/') + '</script>'

def owner():
    """Business name, taken from the homepage footer so it is only kept in one place."""
    m = re.search(r'<span id="yr">\d+</span> (.+?)\. All rights', (ROOT / 'index.html').read_text())
    return html.unescape(m[1]) if m else 'Top 20 Daily Golf Deals'

def page(path, title, desc, body, ld, og_type='website'):
    url = f'{SITE}/{path}/'
    links = ''.join(f'<a href="/{c["slug"]}/">{c["label"]}</a> · ' for c in CATS.values())
    doc = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="robots" content="max-image-preview:large">
<link rel="canonical" href="{url}">
<link rel="alternate" type="application/rss+xml" title="Top 20 Daily Golf Deals" href="/feed.xml">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="Top 20 Daily Golf Deals">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/img/share.jpg">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
{jsonld(ld)}
<link rel="icon" type="image/png" href="/img/favicon.png">
<link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Archivo:wght@700;800&family=Inter:wght@400;600&display=swap" rel="stylesheet">
<style>{CSS}</style>
</head>
<body>
<header><div class="w"><a href="/"><img src="/img/top20-logo.png" alt="" width="40" height="40">Top 20 Daily Golf Deals</a></div></header>
<main><div class="w">
{body}
</div></main>
<footer><div class="w">
<p><strong>Affiliate Disclosure:</strong> Top 20 Daily Golf Deals earns a commission when you buy through some links on this site, at no extra cost to you. Prices change quickly; confirm the price on the store's site before you buy.</p>
<p>{links}<a href="/{GUIDE}/">2027 Driver Guide</a> · <a href="/{JAN}/">January Golf Sales</a> · <a href="/{SALES}/">After-Christmas Golf Sales</a></p>
<p><a href="https://www.google.com/preferences/favorites?q=top20dailygolfdeals.com" rel="noopener" target="_blank">Make us a favorite on Google</a> to see our deals more often in your searches.</p>
<p><a href="/disclosure.html">Affiliate Disclosure</a> · <a href="/privacy.html">Privacy Policy</a> · <a href="/contact.html">Contact</a></p>
<p>Follow: <a href="https://www.instagram.com/top20golfdeals/" rel="me">Instagram</a> · <a href="https://www.facebook.com/1507805582419521" rel="me">Facebook</a> · <a href="https://www.tiktok.com/@top_20_daily_golf_deals" rel="me">TikTok</a> · <a href="https://www.youtube.com/channel/UCne0QcZ0YoYdf2-5wS_TyYQ" rel="me">YouTube</a> · <a href="https://x.com/Top20GolfDeals" rel="me">X</a></p>
<p>© {datetime.date.today().year} {E(owner())}. All rights reserved.</p>
</div></footer>
<script data-goatcounter="https://top20golfdeals.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>
</body>
</html>
'''
    out = ROOT / path / 'index.html'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc)

def crumbs(*pairs):
    return {'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i, 'name': n, 'item': f'{SITE}/{p}'} for i, (n, p) in enumerate(pairs, 1)]}

def update_log(data):
    f = ROOT / 'data/price-log.json'
    log = json.loads(f.read_text()) if f.exists() else {}
    # Start today's prices over, so a deal pulled later in the day leaves no price behind.
    for prices in log.values():
        prices.pop(data['date'], None)
    log = {url: prices for url, prices in log.items() if prices}
    for deals in data['lists'].values():
        for d in deals:
            if isinstance(d.get('now'), (int, float)):
                log.setdefault(d['url'], {})[data['date']] = d['now']
    f.write_text(json.dumps(log, indent=0, sort_keys=True) + '\n')
    return log

def price_note(d, log, today):
    days = {k: v for k, v in log.get(d['url'], {}).items() if k <= today}
    if len(days) < 2: return 'New on our list today' if d.get('first_seen') == today else ''
    first = min(days)
    earlier = [v for k, v in days.items() if k < today]
    if d['now'] < min(earlier): return f'Lowest price we have listed since {mdy(first)}'
    if d['now'] > min(earlier): return f'We listed it at {money(min(earlier))} earlier; first listed {mdy(first)}'
    return f'Same low price since we first listed it on {mdy(first)}'

def card(i, d, note, h='h3'):
    kind = f' · {E(str(d["type"]))}' if d.get('type') else ''
    was = f'<s>{money(d["was"])}</s>' if d.get('was') else ''
    pct = f'<span class="off">{off(d)}% Off</span>' if off(d) > 0 else ''
    n = f'<div class="mute">{E(note)}</div>' if note else ''
    return (f'<li class="deal"><div class="rank">{i}</div><div class="mute">{E(d["store"])}{kind}</div><{h} class="name">{E(d["name"])}</{h}>'
            f'<div class="price"><b>{money(d["now"])}</b>{was}{pct}</div>{n}<a class="go" href="{E(safe(d["url"]))}" rel="sponsored noopener" target="_blank">See Deal</a></li>')

def numbers(deals, noun):
    s = []
    top = max(deals, key=off); save = max(deals, key=lambda d: d['was'] - d['now']); low = min(deals, key=lambda d: d['now'])
    s.append(f'<li><strong>Biggest discount:</strong> {E(top["name"])}, {off(top)}% off at {E(top["store"])}.</li>')
    s.append(f'<li><strong>Most dollars saved:</strong> {E(save["name"])}, {money(round(save["was"] - save["now"], 2))} below the regular price.</li>')
    s.append(f'<li><strong>Lowest price:</strong> {E(low["name"])} at {money(low["now"])}.</li>')
    mid = sorted(off(d) for d in deals)[len(deals) // 2]
    s.append(f'<li><strong>Typical discount on this list:</strong> about {mid}%.</li>')
    return '<ul>' + ''.join(s) + '</ul>'

def category(key, data, log):
    c = CATS[key]; deals = [d for d in data['lists'].get(key, [])[:20] if d.get('was') and d.get('now')]
    today = data['date']; day = mdy(today)
    nav = ''.join(f'<li><a href="/{x["slug"]}/"{" aria-current=page" if k == key else ""}>{x["label"]}</a></li>' for k, x in CATS.items())
    best = max(map(off, deals), default=0); low = min((d['now'] for d in deals), default=0)
    cheap = [d for d in deals if d['now'] < BUDGET[key]]
    title = f'{c["short"]} Deals Today: Up to {best}% Off, from {money(low)}' if deals else f'{c["short"]} Deals, Updated Every Morning'
    desc = (f'Today\'s biggest {c["noun"]} discounts, up to {best}% off, with sale and regular prices compared. Checked {day} and updated every morning.'
            if deals else f'The biggest {c["noun"]} discounts, updated every morning.')
    lst = '\n'.join(card(i, d, price_note(d, log, today)) for i, d in enumerate(deals, 1))
    tips = ''.join(f'<h3>{E(a)}</h3><p>{E(b)}</p>' for a, b in c['tips'])
    offers = [o for o in json.load(open(ROOT / 'data/partner-offers.json')).get('offers', [])
              if o.get('category') == key and o.get('start', '') <= today <= o.get('end', '')] if (ROOT / 'data/partner-offers.json').exists() else []
    partner = ''.join(f'''<aside class="partner"><p class="tag">#ad · Partner offer, not part of the ranked list</p>
<p><strong>{E(o["title"])}</strong> at {E(o["store"])}: {E(o["claim"])}. Check the store for the current price.</p>
<p><a href="{E(o["url"])}" rel="sponsored nofollow noopener" target="_blank">See the offer at {E(o["store"])}</a> · <a href="/disclosure.html">Affiliate Disclosure</a></p></aside>''' for o in offers)
    guide = f'<p>Thinking about a new driver? Read <a href="/{GUIDE}/">2027 golf drivers: buy now or wait?</a></p>' if key == 'clubs' else ''
    stores = ', '.join(sorted({d['store'] for d in deals}))
    under = (f'<p><strong>{len(cheap)} under ${BUDGET[key]}:</strong> ' + '; '.join(f'{E(d["name"])} ({money(d["now"])})' for d in sorted(cheap, key=lambda d: d['now'])[:6]) + '.</p>') if len(cheap) > 1 else ''
    body = f'''<p class="crumb"><a href="/">Home</a> › {c["label"]}</p>
<h1>{E(c["h1"])}</h1>
<p class="lead">{len(deals)} markdowns, ranked by savings against the regular price. Prices checked <time datetime="{today}">{day}</time>.</p>
<ul class="cats">{nav}</ul>
<h2>Today at a Glance</h2>
{under}{numbers(deals, c["noun"]) if deals else "<p>Today's list is on the way.</p>"}
<h2>The List for {day}</h2>
<ol class="list">
{lst}
</ol>
{partner}
<h2>Before You Buy</h2>
{tips}
{guide}
<h2>How We Pick These</h2>
<p>Each morning we compare sale prices with regular prices at the stores we follow and rank the biggest real markdowns. A deal comes off after seven days so the list stays fresh. We also keep a record of every price we list, which is why you will see notes such as "lowest price we have listed." Today's list includes {E(stores) if stores else "several stores"}.</p>
<p>See something out of date? <a href="/contact.html">Tell us</a> and we will fix it.</p>'''
    ld = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'CollectionPage', 'name': c['h1'], 'url': f'{SITE}/{c["slug"]}/', 'dateModified': today, 'description': desc,
         'mainEntity': {'@type': 'ItemList', 'numberOfItems': len(deals), 'itemListElement': [
             {'@type': 'ListItem', 'position': i, 'name': d['name']} for i, d in enumerate(deals, 1)]}},
        crumbs(('Home', ''), (c['label'], c['slug'] + '/'))]}
    page(c['slug'], title, desc, body, ld)

def guide(data, log):
    """Facts below were checked 12/21/2026 against the linked sources. Update CHECKED when they are re-checked."""
    CHECKED = '2026-12-21'
    today = data['date']; day = mdy(today)
    drivers = [d for d in data['lists'].get('clubs', []) if 'driver' in str(d.get('type', '')).lower() and d.get('was')]
    rows = ''.join(f'<tr><td><a href="{E(safe(d["url"]))}" rel="sponsored noopener" target="_blank">{E(d["name"])}</a></td><td>{E(d["store"])}</td><td>{money(d["now"])}</td><td>{money(d["was"])}</td><td>{off(d)}%</td></tr>' for d in drivers)
    live = f'''<h2>Drivers on Sale Today ({day})</h2>
<p>From this morning's <a href="/golf-club-deals/">golf club deals list</a>, prices checked {day}.</p>
<div class="tbl"><table><tr><th>Driver</th><th>Store</th><th>Sale</th><th>Regular</th><th>Off</th></tr>{rows}</table></div>''' if rows else ''
    a = lambda u, t: f'<a href="{u}" rel="noopener" target="_blank">{t}</a>'
    gd = a('https://www.golfdigest.com/story/3d-printed-drivers-callaway-quantum-2-cobra-svt-usga-conforming-list', 'Golf Digest, 11/30/2026')
    gm = a('https://www.golfmonthly.com/news/new-drivers-2027-what-we-know-and-who-is-using-them', 'Golf Monthly, 12/17/2026')
    ms = a('https://mygolfspy.com/news-opinion/ping-g450-drivers-hit-the-usga-list-and-one-of-them-is-a-mini/', 'MyGolfSpy, 11/02/2026')
    mp = a('https://mygolfspy.com/how-to/how-to-buy-last-years-clubs-and-when-prices-drop/', 'MyGolfSpy, 10/28/2026')
    me = a('https://mygolfspy.com/news-opinion/the-best-golf-deals-of-the-week-15-2/', 'MyGolfSpy, 12/18/2026')
    ag = a('https://www.australiangolfdigest.com.au/taylormade-wont-introduce-a-new-driver-in-2027-moving-to-two-year-product-cycle/', 'Australian Golf Digest, 05/16/2026')
    body = f'''<p class="crumb"><a href="/">Home</a> › Guides</p>
<h1>2027 Golf Drivers: Buy Now or Wait?</h1>
<p class="mute">Release news checked {mdy(CHECKED)}. Sale prices updated <time datetime="{today}">{day}</time>.</p>
<p class="lead"><strong>Short answer:</strong> it depends on the brand. Ping's current G440 is already marked down ahead of the new G450, so buying it now makes sense if you do not need the newest head. Cobra's new line is due in January. TaylorMade is not replacing its Qi4D in 2027, so there is no launch to wait for. Callaway has new models approved but has not given a date.</p>
<h2>What Each Brand Is Doing</h2>
<div class="tbl"><table class="stack">
<tr><th>Brand</th><th>What is known</th><th>Our take</th></tr>
<tr><td><strong>Ping</strong></td><td>Four G450 drivers are on the USGA conforming list. Ping has not announced a date or price; MyGolfSpy expects January, going by past launches. ({ms})</td><td>The G440 is the one to buy on sale. It has dropped from $619 to about $449. ({mp})</td></tr>
<tr><td><strong>Cobra</strong></td><td>The SVT line is on the conforming list, and Cobra says it reaches stores in January 2027. ({gm})</td><td>Want the newest? Wait a few weeks. Want value? Watch for DS-Adapt markdowns.</td></tr>
<tr><td><strong>Callaway</strong></td><td>Six Quantum 2 models were approved on 11/30, and a Mini was added later. No store date has been given. ({gd}; {gm})</td><td>The older Elyte has the deepest cuts: MyGolfSpy found it at $299.99, down from $619.99. ({me}) Some Quantum models are on sale too.</td></tr>
<tr><td><strong>TaylorMade</strong></td><td>No new flagship driver is planned for 2027 as the brand moves to a two-year cycle. ({ag}) A draw-biased Qi4D DRS has been approved, with no store date yet. ({gm})</td><td>Do not wait for a replacement. The Qi35 is the discounted choice.</td></tr>
<tr><td><strong>Titleist</strong></td><td>The GTS drivers came out in 2026, with no successor announced. ({gm})</td><td>The older GT models, at around $450, are the value buy.</td></tr>
</table></div>
{live}
<h2>How Far Do Driver Prices Fall?</h2>
<p>MyGolfSpy's look at past price cuts found that flagship drivers usually reach about 30% to 35% off, 17 to 19 months after launch. ({mp}) That gives you a simple test: if a current-generation driver is already 30% off, waiting is unlikely to save you much more, and your loft and flex may sell out first.</p>
<h2>When Waiting Makes Sense</h2>
<ul><li>You want the newest model and plan to be fitted for it.</li><li>The only sale stock left is in a loft, flex or hand that does not suit you.</li><li>Your current driver works, and you can hold out for deeper clearance once new models are in stores.</li></ul>
<h2>When Buying Now Makes Sense</h2>
<ul><li>The outgoing model is at least 25% to 30% off in your exact configuration.</li><li>You have hit it before, or the store accepts returns on played clubs.</li><li>The brand is not launching a replacement soon, so there is no price drop to wait for.</li></ul>
<p>We update the prices on this page every morning. See all of <a href="/golf-club-deals/">today's golf club deals</a>.</p>'''
    ttl = '2027 Golf Drivers: Buy Now or Wait? Prices and Release Dates'
    desc = 'Which 2027 drivers are coming from Ping, Cobra, Callaway, TaylorMade and Titleist, what is confirmed, and which current drivers are already marked down today.'
    org = {'@type': 'Organization', 'name': 'Top 20 Daily Golf Deals', 'url': SITE + '/'}
    ld = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'Article', 'headline': '2027 Golf Drivers: Buy Now or Wait?', 'description': desc, 'datePublished': '2026-12-22', 'dateModified': max(today, '2026-12-22'),
         'image': SITE + '/img/share.jpg', 'author': org, 'publisher': org, 'mainEntityOfPage': f'{SITE}/{GUIDE}/'},
        crumbs(('Home', ''), ('2027 Driver Guide', GUIDE + '/'))]}
    page(GUIDE, ttl, desc, body, ld, 'article')

def overall(data):
    """Biggest % off across all six lists, one entry per product page."""
    seen, pool = set(), []
    for k, c in CATS.items():
        for d in data['lists'].get(k, []):
            if off(d) > 0 and d['url'] not in seen:
                seen.add(d['url']); pool.append(dict(d, type=c['label']))
    return sorted(pool, key=lambda d: -(1 - d['now'] / d['was']))

JOIN = '<p><a class="go" style="display:inline-block" href="/#join">Get the Best Golf Deals by Email</a> <span class="mute">Free. Unsubscribe any time.</span></p>'
JOIN_AFTER = """<h3>Nothing Here in Your Size or Loft?</h3>
<p>These lists change every morning. Leave your email and we'll send you the biggest markdowns, so you don't have to keep checking back.</p>
""" + JOIN

def store_sales(today):
    """Store sales, each with the date it was last checked on the linked page. TGW and Carl's give no end date,
    so their rows drop off on their own after the first date unless re-checked. Remove a row once its sale ends."""
    a = lambda u, s: f'<a href="{u}" rel="noopener" target="_blank">{s}</a>'
    stores = [('TGW', '2027-01-04', '2026-12-27', 'Extra 20% off clearance with code CLEAR20. Some exclusions apply, and no end date is given.', a('https://www.tgw.com/', 'TGW')),
              ("Carl's Golfland", '2027-01-07', '2026-12-27', 'Clearance up to 70% off, with shoes up to 60% and bags up to 50%. It also lists a Ping G440 sale.', a('https://www.carlsgolfland.com/', 'store page')),
              ('Golf Galaxy', '2027-01-04', '2026-12-25', 'Offers often last only one to three days, so check on the day. Recent ones ran up to 60% off.', a('https://shomp.com/golf-galaxy/sales-history', 'Shomp sale tracker'))]
    rows = ''.join(f'<tr><td><strong>{n}</strong></td><td>{x} <span class="mute">Checked {mdy(c)}.</span></td><td>{s}</td></tr>' for n, end, c, x, s in stores if today <= end)
    return f'''<h2>Store Sales to Watch</h2>
<p class="mute">Offers can change at any time.</p>
<div class="tbl"><table><tr><th>Store</th><th>What we know</th><th>Source</th></tr>{rows}</table></div>''' if rows else ''

def sales_guide(data, log):
    today = data['date']; day = mdy(today)
    a = lambda u, s: f'<a href="{u}" rel="noopener" target="_blank">{s}</a>'
    rb = a('https://site.rockbottomgolf.com/best-time-to-buy-golf-clubs/', "Rock Bottom Golf's discount calendar")
    ms = a('https://mygolfspy.com/how-to/how-to-buy-last-years-clubs-and-when-prices-drop/', 'MyGolfSpy')
    gm = a('https://www.golfmonthly.com/news/new-drivers-2027-what-we-know-and-who-is-using-them', 'Golf Monthly')
    stable = store_sales(today)
    # At most four per category, so clothing's bigger percentages don't crowd out clubs, shoes and bags.
    top, count = [], {}
    for d in overall(data):
        if count.get(d['type'], 0) < 4:
            top.append(d); count[d['type']] = count.get(d['type'], 0) + 1
    top = top[:12]
    lst = '\n'.join(card(i, d, price_note(d, log, today)) for i, d in enumerate(top, 1))
    cats = ''.join(f'<li><a href="/{c["slug"]}/">{c["label"]}</a></li>' for c in CATS.values())
    over = f'<p><strong>Christmas sales are winding down.</strong> See our <a href="/{JAN}/">January golf sales guide</a> for what is marked down now.</p>\n' if today >= SALES_OVER else ''
    body = f'''<p class="crumb"><a href="/">Home</a> › Guides</p>
<h1>After-Christmas Golf Sales: What to Buy Now and What Can Wait</h1>
<p class="mute">Deals updated <time datetime="{today}">{day}</time>.</p>
<p class="lead"><strong>Short answer:</strong> late December and January are a good time for last year's clubs, because stores clear them out as new models arrive. Buy early if you need a common size, loft or flex. Wait if you want the newest gear.</p>
{over}{JOIN}
<h2>The Biggest Golf Markdowns We Found ({day})</h2>
<p>Ranked by percent off, with no more than four from any one category.</p>
<ol class="list">
{lst}
</ol>
{JOIN_AFTER}
<p>See every list:</p><ul class="cats">{cats}</ul>
{stable}
<h2>Buy Now</h2>
<h3>Outgoing drivers and fairway woods</h3><p>{rb} gives January its top rating, for new launches and clearance on outgoing models, but warns that the selection is whatever is left. {ms} found flagship drivers usually reach about 30% to 35% off, 17 to 19 months after launch. If yours is already there in the right loft and flex, there is little reason to hold out.</p>
<h3>Shoes and cold-weather layers</h3><p>Stores tend to discount these at the end of a season, and sizes go quickly. Check your size before you compare prices.</p>
<h2>These Can Wait</h2>
<h3>The newest drivers</h3><p>Cobra says its SVT line reaches stores in January 2027, and new Ping and Callaway models are already approved for play. ({gm}) See our <a href="/{GUIDE}/">2027 driver guide</a> for each brand.</p>
<h3>Wedges you have not worn out</h3><p>Replace wedges when the grooves are worn, not because there is a sale.</p>
<h2>Using a Golf Gift Card</h2>
<ul><li>Spend it on something already marked down. Most stores treat a gift card like cash, but check whether it can be combined with a coupon code.</li><li>Compare the same item at a second store first. A sale price at one store can still be higher than the regular price at another.</li><li>Check the return window before you order. Holiday return dates are often different from the usual ones.</li></ul>
<h2>How to Tell a Real Markdown</h2>
<p>Look at the dollars, not just the percentage, and check the model year. We record every price we list each morning, so our <a href="/golf-club-deals/">category lists</a> can show when a price is the lowest we have listed.</p>'''
    ttl = 'After-Christmas Golf Sales 2026: Best Deals Today'
    desc = f'The biggest golf markdowns we found on {day}, plus which gear to buy in the year-end clearance, what can wait until January, and how to use a golf gift card.'
    org = {'@type': 'Organization', 'name': 'Top 20 Daily Golf Deals', 'url': SITE + '/'}
    ld = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'Article', 'headline': 'After-Christmas Golf Sales: What to Buy Now and What Can Wait', 'description': desc, 'datePublished': '2026-12-22', 'dateModified': max(today, '2026-12-22'),
         'image': SITE + '/img/share.jpg', 'author': org, 'publisher': org, 'mainEntityOfPage': f'{SITE}/{SALES}/'},
        crumbs(('Home', ''), ('After-Christmas Golf Sales', SALES + '/'))]}
    page(SALES, ttl, desc, body, ld, 'article')

def january_guide(data, log):
    """Facts were checked 12/26/2026 (Golf Monthly's TaylorMade note 12/21) on the linked pages."""
    CHECKED = '2026-12-26'
    today = data['date']; day = mdy(today)
    a = lambda u, s: f'<a href="{u}" rel="noopener" target="_blank">{s}</a>'
    rb = a('https://site.rockbottomgolf.com/best-time-to-buy-golf-clubs/', 'Rock Bottom Golf')
    ms = a('https://mygolfspy.com/how-to/how-to-buy-last-years-clubs-and-when-prices-drop/', 'MyGolfSpy')
    gm = a('https://www.golfmonthly.com/news/new-drivers-2027-what-we-know-and-who-is-using-them', 'Golf Monthly')
    ag = a('https://www.australiangolfdigest.com.au/taylormade-wont-introduce-a-new-driver-in-2027-moving-to-two-year-product-cycle/', 'Australian Golf Digest')
    pg = a('https://www.pgashow.com/en-us/Media/Press-Releases/2027-pga-show-to-help-drive-golf-forward-with-new-event-enhancements-jan-26-29-in-orlando.html', 'PGA Show')
    rows, picks = '', []
    for k, c in CATS.items():
        ds = sorted((d for d in data['lists'].get(k, []) if off(d) > 0), key=lambda d: -(1 - d['now'] / d['was']))
        if not ds: continue
        mid = sorted(off(d) for d in ds)[len(ds) // 2]
        rows += f'<tr><td><a href="/{c["slug"]}/">{c["label"]}</a></td><td>{mid}%</td><td>{off(ds[0])}%</td></tr>'
        picks += [dict(d, type=c['label']) for d in ds[:2]]
    lst = '\n'.join(card(i, d, price_note(d, log, today)) for i, d in enumerate(picks, 1))
    body = f'''<p class="crumb"><a href="/">Home</a> › Guides</p>
<h1>January Golf Sales 2027: What's Marked Down and What to Skip</h1>
<p class="mute">Deals updated <time datetime="{today}">{day}</time>. Buying advice checked {mdy(CHECKED)}.</p>
<p class="lead"><strong>Short answer:</strong> January is one of the best months to buy last year's clubs, but the old rule that every driver drops in January no longer holds. Several big brands now replace their drivers every two years, so check the brand before you wait for a price cut.</p>
{JOIN}
<h2>How Big Are the Discounts Right Now?</h2>
<p>From the markdowns on our lists for {day}. "Typical" is the middle discount on each list.</p>
<div class="tbl"><table><tr><th>Gear</th><th>Typical</th><th>Biggest</th></tr>{rows}</table></div>
<h2>The Two Best Markdowns in Each Category</h2>
<ol class="list">
{lst}
</ol>
{JOIN_AFTER}
{store_sales(today)}
<h2>Which Drivers Drop in January?</h2>
<div class="tbl"><table class="stack">
<tr><th>Brand</th><th>What is known</th><th>Our take</th></tr>
<tr><td><strong>Callaway and Cobra</strong></td><td>Their best prices usually run from November through January, with deeper cuts by summer. ({ms}) Cobra's new SVT line is due in stores in January 2027. ({gm})</td><td>Good month to buy. Check the older models first.</td></tr>
<tr><td><strong>Ping, Titleist and Srixon</strong></td><td>Prices tend to fall in the last six months or so before a replacement. ({ms}) Ping's G450 is approved for play but has no announced store date. ({gm})</td><td>Ping's G440 is the one to watch.</td></tr>
<tr><td><strong>TaylorMade</strong></td><td>No new flagship driver is planned for 2027. ({ag})</td><td>Don't wait for a January launch to push prices down.</td></tr>
</table></div>
<p>Our <a href="/{GUIDE}/">2027 driver guide</a> covers each brand in more detail.</p>
<h2>What to Buy in January</h2>
<ul><li><strong>Last year's clubs.</strong> {rb} gives January and February its top rating for older models, but warns that the selection is thinner and your loft, shaft or flex may be gone.</li><li><strong>Fall and winter clothing.</strong> Stores clear it to make room for spring lines. ({rb})</li></ul>
<h2>What to Skip</h2>
<ul><li><strong>Wedges, if you only want a bargain.</strong> The older generation usually drops just $30 to $40. ({ms})</li><li><strong>Premium putters.</strong> Scotty Cameron prices rarely fall much. ({ms})</li><li><strong>Anything new you haven't seen reviewed.</strong> The {pg} runs January 26 to 29, 2027, so more new gear and reviews should follow.</li></ul>
<h2>Three Checks Before You Buy</h2>
<ul><li>Confirm the loft, flex and hand. Clearance stock is often down to a few.</li><li>Compare the same item at a second store.</li><li>Read the return policy. Some clearance items are final sale.</li></ul>'''
    ttl = 'January Golf Sales 2027: Best Deals Today'
    desc = f'The best January golf sales, checked {day}: the biggest markdowns on clubs, shoes, clothing, bags and carts, which drivers drop in January, and what to skip.'
    org = {'@type': 'Organization', 'name': 'Top 20 Daily Golf Deals', 'url': SITE + '/'}
    ld = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'Article', 'headline': "January Golf Sales 2027: What's Marked Down and What to Skip", 'description': desc, 'datePublished': '2026-12-27', 'dateModified': max(today, '2026-12-27'),
         'image': SITE + '/img/share.jpg', 'author': org, 'publisher': org, 'mainEntityOfPage': f'{SITE}/{JAN}/'},
        crumbs(('Home', ''), ('January Golf Sales', JAN + '/'))]}
    page(JAN, ttl, desc, body, ld, 'article')

def home(data):
    f = ROOT / 'index.html'; t = f.read_text(); today = data['date']
    # Homepage's main list = Top 20 overall (same rule as index.html's script)
    pool = overall(data)
    items = ''.join(card(i, d, '', 'div') for i, d in enumerate(pool[:20], 1))
    t, n = re.subn(r'(<ol class="list" id="list">).*?(</ol>)', lambda m: m[1] + items + m[2], t, count=1, flags=re.S)
    assert n == 1, 'index.html: list container not found'
    links = ''.join(f'<li><a href="/{c["slug"]}/">{c["short"]} Deals</a></li>' for c in CATS.values()) + f'<li><a href="/{GUIDE}/">2027 Drivers: Buy Now or Wait?</a></li><li><a href="/{JAN}/">January Golf Sales</a></li><li><a href="/{SALES}/">After-Christmas Golf Sales</a></li>'
    block = f'<!--PAGES--><nav aria-label="All deal pages" style="background:none;color:inherit;padding:0"><h3 style="margin:28px 0 0;font-size:20px">Browse Every List</h3><ul class="stores">{links}</ul></nav><!--/PAGES-->'
    if '<!--PAGES-->' in t: t = re.sub(r'<!--PAGES-->.*?<!--/PAGES-->', lambda m: block, t, flags=re.S)
    else:
        anchor = '  <div class="empty" id="empty" hidden>'
        assert t.count(anchor) == 1, 'index.html: anchor for page links not found'
        t = t.replace(anchor, '  ' + block + '\n' + anchor)
    if 'max-image-preview' not in t:
        t = t.replace('<link rel="canonical"', '<meta name="robots" content="max-image-preview:large">\n<link rel="alternate" type="application/rss+xml" title="Top 20 Daily Golf Deals" href="/feed.xml">\n<link rel="canonical"', 1)
    f.write_text(t)

def sitemap(data):
    today = data['date']
    fresh = [''] + [c['slug'] + '/' for c in CATS.values()] + [GUIDE + '/', JAN + '/', SALES + '/']
    rows = [f'  <url><loc>{SITE}/{p}</loc><lastmod>{today}</lastmod></url>' for p in fresh]
    rows += [f'  <url><loc>{SITE}/{p}</loc></url>' for p in ('widget.html', 'disclosure.html', 'privacy.html', 'contact.html')]
    (ROOT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + '\n'.join(rows) + '\n</urlset>\n')

def feed(data):
    today = data['date']; day = mdy(today)
    pub = datetime.datetime.fromisoformat(today).strftime('%a, %d %b %Y 13:00:00 +0000')
    it = []
    for k, c in CATS.items():
        ds = data['lists'].get(k, [])[:5]
        if not ds: continue
        txt = '; '.join(f'{d["name"]} {money(d["now"])} ({off(d)}% off at {d["store"]})' for d in ds)
        it.append(f'<item><title>{E(c["short"])} Deals for {day}</title><link>{SITE}/{c["slug"]}/</link><guid isPermaLink="false">{c["slug"]}-{today}</guid><pubDate>{pub}</pubDate><description>{E(txt)}</description></item>')
    (ROOT / 'feed.xml').write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>Top 20 Daily Golf Deals</title><link>{SITE}/</link><description>The biggest golf markdowns, updated every morning.</description><language>en-us</language>\n' + '\n'.join(it) + '\n</channel></rss>\n')

def main():
    data = json.loads((ROOT / 'deals.json').read_text())
    log = update_log(data)
    for k in CATS: category(k, data, log)
    guide(data, log); sales_guide(data, log); january_guide(data, log); home(data); sitemap(data); feed(data)
    print('Built', len(CATS), 'category pages, 3 guides, home list, sitemap, feed for', data['date'])

if __name__ == '__main__': main()
