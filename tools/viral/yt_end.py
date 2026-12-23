"""Makes the YouTube copy of a video page. YouTube has no bio link, so its end card leads with the site address (test seo-09).
Usage: python3 tools/viral/yt_end.py PAGE_DIR [deals.json SHOWN.json]     (PAGE_DIR holds page.html; writes page-yt.html beside it)
With the two files it also names the best deal the video doesn't show, and prints it so the morning price check can include it.
"""
import datetime, html, json, pathlib, re, sys

HEAD = re.compile(r"font:900 1(?:04|18)px/1(?:\.04)? A")                       # the end card's headline
PILL = re.compile(r'<div style="display:inline-block;[^"]*">[^<]*Link in Bio[^<]*</div>')


def names(shown):
    """Product names in either shape of the saved deals file."""
    ds = shown["deals"] if isinstance(shown, dict) else shown
    return {d["name"] if isinstance(d, dict) else d[1] for d in ds}


def teaser(data, shown):
    left = [d for v in data["lists"].values() for d in v if d["name"] not in shown]
    return max(left, key=lambda d: 1 - d["now"] / d["was"])


def main(folder, deals=None, shown=None):
    page = (folder / "page.html").read_text(); start = page.index('<div id="end">'); more = ""
    if deals:
        data = json.loads(pathlib.Path(deals).read_text()); d = teaser(data, names(json.loads(pathlib.Path(shown).read_text())))
        date = datetime.date.fromisoformat(data["date"]).strftime("%m/%d/%Y")
        more = (f'<div style="font:700 40px/1.25 A;margin:34px 70px 0">Not in this video, on the {date} list:<br>'
                f'<span style="color:#ffd84a">{html.escape(d["name"])}, {round(100 * (1 - d["now"] / d["was"]))}% off</span> &nbsp;#ad</div>')
        print(json.dumps({k: d[k] for k in ("name", "now", "was", "store")}))
    card = ('<div style="background:#ffd84a;color:#121212;font:900 82px/1 A;letter-spacing:-2px;white-space:nowrap;padding:34px 0;margin-top:36px">top20dailygolfdeals.com</div>'
            '<div style="font:800 58px A;margin-top:30px">Tap our name for the link</div>' + more)
    end, a = HEAD.subn("font:900 66px/1.1 A", page[start:], count=1); end, b = PILL.subn(lambda _: card, end, count=1)
    end = end.replace("translate(540,1800) scale(.92)", "translate(540,1800) scale(.68)")   # room for the text above Hi-Vis
    if not (a and b):
        sys.exit("this page's end card has a different layout; update yt_end.py")
    (folder / "page-yt.html").write_text(page[:start] + end)


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]), *sys.argv[2:4])
