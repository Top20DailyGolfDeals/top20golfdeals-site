#!/usr/bin/env python3
"""Animated vertical version of the daily carousel (1080x1920, 30 fps). DJ approved it 12/28/2026; the morning job posts it.

Each of the 7 carousel slides (cover + six lists, made by make_slides.py) slides in over the day's golf scene.
The website address stays on screen the whole time, and the last card shows it big, so viewers
of Reels, TikTok and Shorts can find the site. Music comes from make_short.music (original).

Usage: python3 tools/make_reel.py deals.json social/YYYY-MM-DD [preview_times|-|story] [instagram,tiktok,facebook,youtube]
Writes social/YYYY-MM-DD/reel-<platform>.mp4 (the last screen says how to reach the link on that platform).
"""
import html, json, math, pathlib, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import cv2, numpy as np
import daily_theme, make_short  # noqa: E402
from make_short import W, H, FPS, b64, css, list_date, ease_out_back
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
SLIDES = ["01-cover", "02-clubs", "03-apparel", "04-shoes", "05-accessories", "06-bags", "07-carts"]
COVER, EACH, ENTER, OUTRO = 2.4, 3.0, 0.45, 3.4
SW, SH, SY = 880, 1100, 220  # slide size and top on the canvas


END = {"instagram": "Link in Bio", "tiktok": "Type It into Your Browser", "youtube": "Tap Our Name for the Link",
       "facebook": "Link in the Caption"}


def text_layers(data, tmp, platform):
    date = list_date(data)
    t = daily_theme.theme_for(data)
    pop, ac = t["pop"], t["accent"]
    logo = "data:image/png;base64," + b64(ROOT / "img/top20-logo.png")
    pages = {
        "frame": f"""<div style="position:absolute;left:0;right:0;top:70px;display:flex;justify-content:center;align-items:center;gap:22px">
<img src="{logo}" style="width:110px;height:110px"><div style="color:#fff;font:800 44px A;line-height:1.05">Top 20 Daily<br>Golf Deals</div></div>
<div style="position:absolute;left:0;right:0;top:{SY + SH + 34}px;text-align:center">
<div style="display:inline-block;background:{pop};color:#fff;border-radius:999px;padding:18px 44px;font:800 52px A">top20dailygolfdeals.com</div>
<div style="color:#fff;font:700 34px I;margin-top:18px">Today's Top 20 Golf Deals · {html.escape(date)} · #ad</div></div>""",
        "story": f"""<div style="position:absolute;left:0;right:0;top:1560px;text-align:center;color:#fff;font:800 50px A">Tap the Link Below for<br>All of Today's Deals &#8595;</div>""",
        "outro": f"""<div style="position:absolute;left:40px;right:40px;top:250px;padding:44px 40px;border-radius:40px;background:rgba(10,25,20,.78);text-align:center;color:#fff">
<img src="{logo}" style="width:230px;height:230px">
<div style="font:800 60px/1.08 A;margin-top:26px">The Full Top 20 Lists<br>Are on Our Website</div>
<div style="display:inline-block;margin-top:40px;background:{pop};border-radius:26px;padding:26px 30px;font:800 70px A">top20dailygolfdeals.com</div>
<div style="font:800 54px A;margin-top:34px;color:{ac}">{html.escape(END[platform])}</div>
<div style="font:800 44px A;margin-top:24px">Follow for Tomorrow's Top 20<br>at 8 AM Eastern</div>
<div style="font:500 30px I;margin-top:30px;color:#d5e5da">Updated every morning at 8:00 AM ET<br>#ad · We may earn a commission from links.<br>Prices change fast; check the store before you buy.</div></div>""",
    }
    out = {}
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": W, "height": H})
        for k, body in pages.items():
            pg.set_content(f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{css()}</style></head><body>{body}</body></html>")
            pg.wait_for_timeout(150)
            f = tmp / f"reel-{k}.png"
            pg.screenshot(path=str(f), omit_background=True)
            out[k] = cv2.imread(str(f), cv2.IMREAD_UNCHANGED)
        b.close()
    return out


def paste(base, img, x, y):
    """Paste an opaque BGR image with its top-left at (x, y), clipped to the canvas."""
    h, w = img.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x0 < x1 and y0 < y1:
        base[y0:y1, x0:x1] = img[y0 - y:y1 - y, x0 - x:x1 - x]


def write_captions(out):
    """reel-caption-<platform>.txt from make_slides' captions: 'watch' instead of 'swipe', and Facebook Reels
    get the tracked link in the caption itself (Buffer can't add a first comment to a Reel)."""
    out = pathlib.Path(out)
    fix = lambda t: t.replace("(swipe for the top 5)", "(watch for the top 5)")
    # Instagram auto-replies to a DEALS comment with the site link (DJ set it up 12/29/2026); Instagram only.
    ig = fix((out / "caption.txt").read_text()).split("\n")
    ig.insert(1, "Comment DEALS and we'll message you the link.")
    (out / "reel-caption-instagram.txt").write_text("\n".join(ig))
    (out / "reel-caption-tiktok.txt").write_text(fix((out / "caption-tiktok.txt").read_text()))
    fb = fix((out / "caption-fb.txt").read_text())
    url = "https://top20dailygolfdeals.com/?utm_source=facebook&utm_medium=daily&utm_campaign=reel-daily"
    fb = "\n".join(f"Today's Top 20 golf deals: {url}" if l.startswith("Today's Top 20 golf deals:") else l for l in fb.split("\n"))
    (out / "reel-caption-facebook.txt").write_text(fb)


def render(deals_path, out_dir, preview_times=None, platform="instagram"):
    out = pathlib.Path(out_dir)
    data = json.loads(pathlib.Path(deals_path).read_text())
    tmp = out / "_reel"; tmp.mkdir(exist_ok=True)
    L = text_layers(data, tmp, platform)
    names = [("01-cover-video" if s == "01-cover" and (out / "01-cover-video.png").exists() else s) for s in SLIDES]
    slides = [cv2.resize(cv2.imread(str(out / f"{s}.png")), (SW, SH), interpolation=cv2.INTER_AREA) for s in names]
    starts = [0.0] + [COVER + i * EACH for i in range(len(SLIDES) - 1)]
    outro_at = COVER + (len(SLIDES) - 1) * EACH
    dur = outro_at + OUTRO

    bg = make_short.background(daily_theme.theme_for(data))
    bh, bw = bg.shape[:2]
    oy, ox = (bh - H) // 2, (bw - W) // 2
    base0 = bg[oy:oy + H, ox:ox + W].copy()
    sh = np.zeros((H, W), np.float32)  # soft shadow under the slide
    cv2.rectangle(sh, ((W - SW) // 2, SY + 24), ((W + SW) // 2, SY + SH + 24), 1.0, -1)
    sh = cv2.GaussianBlur(sh, (0, 0), 22)[:, :, None]
    base0 = base0 * (1 - 0.55 * sh)
    make_short.over(base0, L["frame"])
    base0 = np.clip(base0, 0, 255).astype(np.uint8)
    outro_f = base0.astype(np.float32)
    make_short.over(outro_f, L["outro"])
    outro_u8 = np.clip(outro_f, 0, 255).astype(np.uint8)
    sx = (W - SW) // 2

    def frame(tt):
        f = base0.copy()
        i = max(k for k, s in enumerate(starts) if s <= tt)
        local = tt - starts[i]
        if i > 0 and local < ENTER:  # next slide pushes the last one out to the left
            p = ease_out_back(local / ENTER, 0.9)
            shift = int((1 - p) * (W + 40))
            paste(f, slides[i - 1], sx + shift - (W + 40), SY)
            paste(f, slides[i], sx + shift, SY)
        else:
            z = 1 + 0.025 * min(1, local / EACH)  # slow push-in while it holds
            sw, shh = int(SW * z), int(SH * z)
            s = cv2.resize(slides[i], (sw, shh), interpolation=cv2.INTER_LINEAR)
            cut = s[(shh - SH) // 2:(shh - SH) // 2 + SH, (sw - SW) // 2:(sw - SW) // 2 + SW]
            if i == 0 and tt < 0.4:
                f = cv2.addWeighted(f, 1 - tt / 0.4, f, 0, 0)
                cut = cv2.addWeighted(cut, tt / 0.4, cut, 0, 0)
                region = f[SY:SY + SH, sx:sx + SW]
                f[SY:SY + SH, sx:sx + SW] = cv2.add(region, cut)
            else:
                paste(f, cut, sx, SY)
        if tt >= outro_at:
            a = min(1, (tt - outro_at) / 0.35)
            f = cv2.addWeighted(f, 1 - a, outro_u8, a, 0)
        return f

    if preview_times == "story":  # still 1080x1920 picture for the Instagram Story (cover + address)
        p = out / "story.jpg"
        f = frame(1.5).astype(np.float32)
        make_short.over(f, L["story"])
        cv2.imwrite(str(p), np.clip(f, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])
        return [str(p)]
    if preview_times:
        ps = []
        for tt in preview_times:
            p = tmp / f"reel_{tt:05.2f}.jpg"
            cv2.imwrite(str(p), frame(tt), [cv2.IMWRITE_JPEG_QUALITY, 88])
            ps.append(str(p))
        return ps

    wav = tmp / "reel-music.wav"
    make_short.music(wav, dur, starts[1:] + [outro_at])
    mp4 = out / f"reel-{platform}.mp4"
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                             "-r", str(FPS), "-i", "-", "-i", str(wav), "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                             "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                             "-shortest", "-movflags", "+faststart", str(mp4)], stdin=subprocess.PIPE)
    for fi in range(int(dur * FPS)):
        proc.stdin.write(frame(fi / FPS).tobytes())
    proc.stdin.close()
    proc.wait()
    return [str(mp4)]


if __name__ == "__main__":
    a3 = sys.argv[3] if len(sys.argv) > 3 else "-"
    prev = "story" if a3 == "story" else ([float(x) for x in a3.split(",")] if a3 != "-" else None)
    plats = sys.argv[4].split(",") if len(sys.argv) > 4 else ["instagram"]
    if not prev:
        write_captions(sys.argv[2])
    for plat in plats:
        print("\n".join(render(sys.argv[1], sys.argv[2], prev, plat)))
