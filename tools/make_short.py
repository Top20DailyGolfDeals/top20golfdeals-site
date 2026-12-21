#!/usr/bin/env python3
"""Render the daily vertical short (1080x1920, 30 fps) from deals.json.

The #1 deal from each list flies in from the right; the previous one fades out.
Music is generated here (original, royalty-free), so it is safe to use anywhere.

Usage: python3 tools/make_short.py [deals.json] [out_dir]
Writes out_dir/short.mp4 (and short-music.wav).
"""
import base64, html, json, math, pathlib, subprocess, sys, wave
import numpy as np, cv2
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
W, H, FPS = 1080, 1920, 30
LISTS = [("clubs", "Golf Clubs"), ("apparel", "Clothing & Accessories"), ("shoes", "Golf Shoes"),
         ("accessories", "Golf Accessories"), ("bags", "Golf Bags"), ("carts", "Golf Carts")]
SMALL = {"a", "an", "the", "of", "and", "or", "but", "by", "on", "in", "to", "for", "at", "with", "as", "nor"}
BPM = 400 / 3  # 133.3 BPM: one bar = 1.8 s, each slide = 2 bars, so every club strike lands on a downbeat
INTRO, ITEM, OUTRO, ENTER, FADE = 1.8, 3.6, 3.6, 0.55, 0.5
CARD_Y, BALL_C, BALL_D, BADGE_C = 560, (540, 1030), 940, (880, 650)


def tc(t):
    ws = str(t).split(" ")
    return " ".join(w.lower() if i and w.lower() in SMALL else w[:1].upper() + w[1:] for i, w in enumerate(ws))


def b64(p):
    return base64.b64encode(pathlib.Path(p).read_bytes()).decode()


def money(n):
    return f"${n:,.2f}"


def blurb(d):
    """Short, factual line from the deal's own data (never invented specs)."""
    save = d["was"] - d["now"]
    off = round((1 - d["now"] / d["was"]) * 100)
    t = (d.get("type") or "").lower()
    if off >= 50:
        lead = "More than half off" if off > 50 else "Half off"
    elif save >= 100:
        lead = f"Save {money(save).replace('.00', '')}"
    else:
        lead = f"{off}% off"
    what = {"driver": "a new driver", "putter": "a new putter", "wedge": "a new wedge", "irons": "a new iron set",
            "polo": "a golf polo", "layer": "a golf layer", "outerwear": "rain gear", "spikeless": "spikeless golf shoes",
            "golf shoe": "golf shoes", "umbrella": "a golf umbrella", "glove": "a golf glove", "stand": "a stand bag",
            "cart": "a cart bag", "electric": "an electric caddy", "push": "a push cart"}.get(t, "this deal")
    return f"{lead} on {what} at {d['store']}."


def css():
    return f"""@font-face{{font-family:A;src:url(data:font/ttf;base64,{b64(ROOT/'tools/fonts/Archivo.ttf')});font-weight:100 900}}
@font-face{{font-family:I;src:url(data:font/ttf;base64,{b64(ROOT/'tools/fonts/Inter.ttf')});font-weight:100 900}}
*{{margin:0;box-sizing:border-box}}html,body{{background:transparent;width:{W}px;height:{H}px;overflow:hidden;font-family:I,sans-serif}}"""


def layers(deals_path, tmp):
    data = json.loads(pathlib.Path(deals_path).read_text())
    date = data.get("date") or data.get("updated", "").split(" (")[0]
    logo = "data:image/png;base64," + b64(ROOT / "img/top20-logo.png")
    items = []
    for key, title in LISTS:
        l = data.get("lists", {}).get(key, [])
        if l:
            items.append((title, l[0]))
    pages = {}
    pages["bg_text"] = f"""<div style="position:absolute;left:0;right:0;top:70px;display:flex;justify-content:center;align-items:center;gap:22px">
<img src="{logo}" style="width:120px;height:120px"><div style="color:#fff;font:800 44px A;line-height:1.05">Top 20 Daily<br>Golf Deals</div></div>
<div style="position:absolute;left:0;right:0;bottom:150px;text-align:center;color:#fff;font:700 38px A">Full Lists: Link in Bio</div>
<div style="position:absolute;left:0;right:0;bottom:100px;text-align:center;color:#d5e5da;font:500 30px I">top20dailygolfdeals.com · #ad</div>"""
    pages["intro"] = f"""<div style="position:absolute;left:0;right:0;top:560px;text-align:center;color:#fff">
<img src="{logo}" style="width:520px;height:520px;filter:drop-shadow(0 24px 60px rgba(0,0,0,.6))">
<div style="font:800 96px/1.02 A;margin-top:50px">Today's #1<br>Golf Deals</div>
<div style="font:600 40px I;margin-top:26px;color:#ffd9cf">{html.escape(date)} · One from Each List</div></div>"""
    pages["outro"] = f"""<div style="position:absolute;left:0;right:0;top:520px;text-align:center;color:#fff">
<img src="{logo}" style="width:440px;height:440px;filter:drop-shadow(0 24px 60px rgba(0,0,0,.6))">
<div style="font:800 92px/1.02 A;margin-top:46px">All 120 Deals</div>
<div style="display:inline-block;margin-top:34px;background:#db5538;border-radius:22px;padding:22px 44px;font:800 58px A">Link in Bio</div>
<div style="font:500 32px I;margin-top:30px;color:#d5e5da">#ad · We may earn a commission from links.<br>Prices change fast; check the store before you buy.</div></div>"""
    for i, (title, d) in enumerate(items):
        bx, by = BALL_C[0] - BALL_D // 2, BALL_C[1] - BALL_D // 2
        pages[f"card{i}"] = f"""<div style="position:absolute;left:{bx}px;top:{by}px;width:{BALL_D}px;height:{BALL_D}px;border-radius:50%;
box-shadow:0 50px 90px rgba(0,0,0,.5),inset -40px -50px 90px rgba(80,95,85,.45),inset 30px 30px 60px rgba(255,255,255,.9);
background:radial-gradient(circle at 50% 46%,rgba(255,255,255,.96) 0 38%,rgba(255,255,255,0) 62%),
radial-gradient(circle at 12px 12px,rgba(70,85,75,.16) 0 9px,rgba(255,255,255,0) 11px) 0 0/34px 34px,
radial-gradient(circle at 12px 12px,rgba(70,85,75,.16) 0 9px,rgba(255,255,255,0) 11px) 17px 17px/34px 34px,
radial-gradient(circle at 32% 26%,#ffffff 0 18%,#eef1ee 48%,#d3d9d4 78%,#b7bfb9 100%);
display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:0 150px">
<div style="background:#1b3a27;color:#fff;border-radius:999px;padding:12px 28px;font:800 30px A">#1 in {html.escape(tc(title))}</div>
<div style="font:800 62px/1.05 A;color:#13201a;margin-top:30px">{html.escape(d['name'])}</div>
<div style="font:500 32px/1.3 I;color:#4d5e55;margin-top:18px">{html.escape(blurb(d))}</div>
<div style="display:flex;align-items:baseline;gap:20px;margin-top:26px">
<div style="font:800 92px A;color:#254d33">{money(d['now'])}</div>
<div style="font:500 42px I;color:#7a8a81;text-decoration:line-through">{money(d['was'])}</div></div>
<div style="font:600 30px I;color:#4d5e55;margin-top:6px">at {html.escape(d['store'])}</div></div>"""
        off = round((1 - d["now"] / d["was"]) * 100)
        pages[f"badge{i}"] = f"""<div style="position:absolute;left:{BADGE_C[0]-140}px;top:{BADGE_C[1]-140}px;width:280px;height:280px;border-radius:50%;
background:radial-gradient(circle at 35% 30%,#ff8a6b,#db5538 55%,#b83c22);border:10px solid #fff;box-shadow:0 18px 40px rgba(0,0,0,.35);
display:flex;flex-direction:column;align-items:center;justify-content:center;color:#fff;transform:rotate(-8deg)">
<div style="font:800 96px/0.9 A">{off}%</div><div style="font:800 46px A">Off</div></div>"""
    out = {}
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": W, "height": H})
        for k, body in pages.items():
            pg.set_content(f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{css()}</style></head><body>{body}</body></html>")
            pg.wait_for_timeout(120)
            f = tmp / f"{k}.png"
            pg.screenshot(path=str(f), omit_background=True)
            out[k] = cv2.imread(str(f), cv2.IMREAD_UNCHANGED)
        b.close()
    return out, len(items)


def ease_out_back(x, s=1.4):
    x -= 1
    return x * x * ((s + 1) * x + s) + 1


def over(base, rgba, alpha=1.0, dx=0, dy=0, scale=1.0, center=None, angle=0.0):
    """Alpha-composite rgba (H x W x 4) onto base (float32 BGR) with offset/scale/rotation."""
    if alpha <= 0.003:
        return
    lay = rgba
    if scale != 1.0 or angle:
        cx, cy = center if center else (W / 2, H / 2)
        M = cv2.getRotationMatrix2D((cx, cy), angle, scale)
        M[0, 2] += dx
        M[1, 2] += dy
        lay = cv2.warpAffine(rgba, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    elif dx or dy:
        M = np.float32([[1, 0, dx], [0, 1, dy]])
        lay = cv2.warpAffine(rgba, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    a = lay[:, :, 3:4].astype(np.float32) * (alpha / 255.0)
    base *= (1 - a)
    base += lay[:, :, :3].astype(np.float32) * a


def background():
    img = cv2.imread(str(ROOT / "img/top20-background.jpg"))
    h, w = img.shape[:2]
    s = max(W * 1.15 / w, H * 1.15 / h)
    img = cv2.resize(img, (int(w * s), int(h * s)), interpolation=cv2.INTER_CUBIC)
    img = cv2.GaussianBlur(img, (0, 0), 6)
    grad = np.linspace(0.45, 0.92, img.shape[0])[:, None, None]
    tint = np.array([39, 45, 20], np.float32)  # deep green (BGR)
    img = img.astype(np.float32) * (1 - grad) + tint * grad
    return img


def sparkles(frame, cx, cy, t, seed):
    """Bright twinkling star bursts around the badge (added light, never darkens)."""
    rng = np.random.default_rng(seed)
    glow = np.zeros_like(frame)
    for _ in range(16):
        ang = rng.uniform(0, 2 * np.pi)
        r = rng.uniform(160, 260) + t * 140
        x, y = int(cx + r * np.cos(ang)), int(cy + r * np.sin(ang))
        tw = max(0.0, 1 - t) * (0.65 + 0.35 * math.sin(t * 22 + rng.uniform(0, 6)))
        size = int(rng.uniform(12, 26) * (0.6 + tw))
        col = (255, 255, 255) if rng.random() < .6 else (120, 220, 255)
        col = tuple(c * tw for c in col)
        cv2.line(glow, (x - size, y), (x + size, y), col, 4, cv2.LINE_AA)
        cv2.line(glow, (x, y - size), (x, y + size), col, 4, cv2.LINE_AA)
        cv2.circle(glow, (x, y), max(2, size // 4), col, -1, cv2.LINE_AA)
    frame += cv2.GaussianBlur(glow, (0, 0), 3) * 1.4 + glow


def shimmer(card, prog):
    """Light band sweeping across the card, limited to the card's own pixels."""
    if not 0 < prog < 1:
        return card
    yy, xx = np.mgrid[0:H:4, 0:W:4]
    pos = -400 + prog * (W + 1200)
    band = np.exp(-(((xx + yy * 0.35) - pos) / 90.0) ** 2).astype(np.float32)
    band = cv2.resize(band, (W, H))
    out = card.copy()
    a = card[:, :, 3].astype(np.float32) / 255.0
    rgb = out[:, :, :3].astype(np.float32) + (band * a * 150)[:, :, None]
    out[:, :, :3] = np.clip(rgb, 0, 255).astype(np.uint8)
    return out


def driver_impact(sr, seed=0):
    """Modern titanium/carbon driver striking a ball, built from published measurements:
    energy centred near 4.5 kHz with face/crown modes around 4.0-6.5 kHz, a broadband contact
    click (ball-face contact lasts about half a millisecond) and an overall length near 120 ms."""
    rng = np.random.default_rng(seed)
    x = np.arange(int(sr * 0.16)) / sr
    contact = np.zeros_like(x)
    m = int(sr * 0.00045)
    contact[:m] = np.sin(np.pi * np.arange(m) / m)                     # ~0.45 ms half-sine force pulse
    click = np.convolve(contact, rng.normal(0, 1, 64), "same") * 0.6 + contact
    modes = [(4300, 1.00, 0.030), (4520, 0.55, 0.026), (4900, 0.55, 0.020), (5500, 0.40, 0.016),
             (5900, 0.25, 0.012), (6500, 0.22, 0.010), (3550, 0.18, 0.014)]  # last one: the ball itself
    ring = sum(a * np.sin(2 * np.pi * f * x + rng.uniform(0, 6)) * np.exp(-x / d) for f, a, d in modes)
    air = scipy_hp(rng.normal(0, 1, len(x)), sr, 2500) * np.exp(-x / 0.006) * 0.5
    snd = 1.4 * click + ring + air
    return snd / (np.max(np.abs(snd)) + 1e-9)


def scipy_hp(sig, sr, fc, order=2):
    from scipy.signal import butter, lfilter
    b, a = butter(order, fc / (sr / 2), "high")
    return lfilter(b, a, sig)


def scipy_lp(sig, sr, fc, order=2):
    from scipy.signal import butter, lfilter
    b, a = butter(order, fc / (sr / 2), "low")
    return lfilter(b, a, sig)


def music(path, dur, hits):
    """Original rock-n-roll backing: boogie rhythm guitar, bass, rock beat. 133 BPM so a slide = 2 bars."""
    sr = 44100
    n = int(sr * dur)
    mix = np.zeros(n)
    beat = 60 / BPM
    e8 = beat / 2
    f = lambda m: 440 * 2 ** ((m - 69) / 12)
    rng = np.random.default_rng(1)

    def place(sig, start, gain, buf=None):
        buf = mix if buf is None else buf
        i = int(start * sr)
        if i >= n or i < 0:
            return
        j = min(n, i + len(sig))
        buf[i:j] += sig[: j - i] * gain

    def saw(freq, length):
        x = np.arange(int(sr * length)) / sr
        return 2 * ((x * freq) % 1) - 1

    # 12-bar blues in A (A A A A D D A A E D A E), one chord per bar, after a 1-bar intro on A
    prog = [45, 45, 45, 45, 50, 50, 45, 45, 52, 50, 45, 52]
    bar = 4 * beat
    nbars = int(dur / bar) + 1
    gtr = np.zeros(n)
    for bi in range(nbars):
        root = 45 if bi == 0 else prog[(bi - 1) % 12]
        last = bi >= nbars - 2
        for k in range(8):
            st = bi * bar + k * e8
            if last and k > 0 and bi == nbars - 1:
                break
            # classic rock-n-roll boogie: root+5th, root+6th alternating on 8ths
            top = 7 if k % 4 in (0, 1) else 9
            ln = e8 * (0.92 if not last else 3.5)
            note = sum(saw(f(m) * dt, ln) for m in (root - 12, root - 12 + top) for dt in (1.0, 1.004))
            env = np.minimum(1, np.arange(len(note)) / (sr * 0.004)) * np.exp(-np.arange(len(note)) / (sr * (0.11 if not last else 0.9)))
            place(note * env, st, 1.0, gtr)
            # bass: walking roots on 8ths
            walk = [0, 0, 4, 4, 7, 7, 9, 7][k]
            x = np.arange(int(sr * e8 * 0.9)) / sr
            b = np.tanh(1.8 * (np.sin(2 * np.pi * f(root - 24 + walk) * x) + 0.3 * saw(f(root - 24 + walk), e8 * 0.9)[:len(x)]))
            place(b * np.exp(-x / 0.18), st, 0.30 if bi > 0 else 0.15)
    gtr = np.tanh(gtr * 3.5)                     # overdrive
    gtr = scipy_lp(gtr, sr, 3200)                # amp/cab rolloff, leaves room for the 4-6 kHz club strike
    mix += gtr * 0.16

    # drums: kick 1 & 3 (+ the "and" of 3), snare 2 & 4, 8th-note hats, crash on each slide change
    def kick():
        x = np.arange(int(sr * 0.3)) / sr
        return np.sin(2 * np.pi * (50 + 110 * np.exp(-x / 0.025)) * x) * np.exp(-x / 0.12)
    def snare(seed):
        x = np.arange(int(sr * 0.25)) / sr
        nz = scipy_hp(np.random.default_rng(seed).normal(0, 1, len(x)), sr, 1200) * np.exp(-x / 0.07)
        return nz * 0.8 + np.sin(2 * np.pi * 190 * x) * np.exp(-x / 0.05) * 0.6
    def hat(seed, open_=False):
        x = np.arange(int(sr * (0.25 if open_ else 0.05))) / sr
        return scipy_hp(np.random.default_rng(seed).normal(0, 1, len(x)), sr, 7000) * np.exp(-x / (0.08 if open_ else 0.012))
    def crash(seed):
        x = np.arange(int(sr * 1.6)) / sr
        return scipy_hp(np.random.default_rng(seed).normal(0, 1, len(x)), sr, 5000) * np.exp(-x / 0.55)
    nb = int(dur / beat) + 1
    for b in range(nb):
        st = b * beat
        if st < bar:  # intro bar: snare pickup build
            place(snare(b), st, 0.25 + 0.1 * b)
            place(snare(b + 50), st + e8, 0.3 + 0.1 * b)
            continue
        if st > dur - 0.6:
            break
        pos = b % 4
        if pos in (0, 2):
            place(kick(), st, 0.9)
        if pos == 2:
            place(kick(), st + e8, 0.6)
        if pos in (1, 3):
            place(snare(b), st, 0.55)
        place(hat(b), st, 0.18)
        place(hat(b + 999, open_=(pos == 3)), st + e8, 0.14)
    for h in hits + [dur - OUTRO]:
        place(crash(int(h * 7)), h, 0.22)
    # end: big final hit
    place(kick(), dur - OUTRO + 4 * bar if False else dur - 1.8, 0.9)
    place(crash(5), dur - 1.8, 0.3)

    # duck the music briefly under each club strike so the strike cuts through
    duck = np.ones(n)
    for h in hits:
        i = int((h - 0.02) * sr)
        L = int(0.35 * sr)
        seg = 1 - 0.55 * np.exp(-np.arange(L) / (0.12 * sr))
        duck[i:i + L] = np.minimum(duck[i:i + L], seg[: max(0, min(L, n - i))])
    mix *= duck
    t = np.arange(n) / sr
    mix *= np.minimum(1, (dur - t) / 1.0)
    mix = np.tanh(mix * 1.1)
    mix /= np.max(np.abs(mix)) + 1e-9
    mix *= 0.72
    # the club strike itself, on top of the mix
    for i, h in enumerate(hits):
        place(driver_impact(sr, i) * 0.95, h - 0.02, 1.0)
        x = np.arange(int(sr * 0.5)) / sr
        place((np.sin(2 * np.pi * 1318 * x) + 0.5 * np.sin(2 * np.pi * 1976 * x)) * np.exp(-x / 0.15), h + ENTER + 0.05, 0.06)
    mix = np.clip(mix, -1, 1)
    data = (mix * 0.95 * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr); wf.writeframes(data.tobytes())


def render(deals_path, out_dir, preview_times=None):
    out = pathlib.Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    tmp = out / "_layers"; tmp.mkdir(exist_ok=True)
    L, n = layers(deals_path, tmp)
    dur = INTRO + n * ITEM + OUTRO
    starts = [INTRO + i * ITEM for i in range(n)]
    bg = background()
    bh, bw = bg.shape[:2]

    def frame(tt):
        z = 1 + 0.06 * tt / dur
        ch, cw = int(H / z * 1.0), int(W / z * 1.0)
        oy, ox = (bh - ch) // 2, int((bw - cw) / 2 + 30 * math.sin(tt / dur * math.pi))
        base = cv2.resize(bg[oy:oy + ch, ox:ox + cw], (W, H), interpolation=cv2.INTER_LINEAR).copy()
        over(base, L["bg_text"])
        # intro
        if tt < INTRO + FADE:
            pop = min(1, tt / 0.6)
            sc = 0.6 + 0.4 * ease_out_back(pop) if tt < 0.6 else 1.0
            a = 1.0 if tt < INTRO else max(0, 1 - (tt - INTRO) / FADE)
            over(base, L["intro"], alpha=min(1, tt / 0.3) * a, scale=sc - (0 if tt < INTRO else 0.06 * (tt - INTRO) / FADE),
                 dx=0 if tt < INTRO else -120 * (tt - INTRO) / FADE, center=(W / 2, 900))
        for i, s in enumerate(starts):
            local = tt - s
            end = s + ITEM
            if local < 0 or tt > end + FADE:
                continue
            card = L[f"card{i}"]
            if local < ENTER:  # fly in from the right with overshoot and motion blur
                p = ease_out_back(local / ENTER, 1.2)
                dx = (1 - p) * (W + 120)
                speed = abs((1 - ease_out_back(min(1, (local + 1 / FPS) / ENTER), 1.2)) - (1 - p)) * W
                k = int(min(40, speed * 0.6))
                c = cv2.blur(card, (k, 1)) if k > 2 else card
                roll = (dx / (math.pi * BALL_D)) * 360  # rolls like a ball coming in from the right
                over(base, c, dx=dx, angle=roll, center=BALL_C)
            elif tt < end:
                c = shimmer(card, (local - ENTER - 0.15) / 0.7)
                over(base, c)
            else:  # fade out, shrink and drift left while the next card flies in
                q = (tt - end) / FADE
                over(base, card, alpha=1 - q, scale=1 - 0.08 * q, dx=-160 * q, center=BALL_C, angle=(160 * q / (math.pi * BALL_D)) * 360)
            # badge
            bl = local - ENTER
            if bl > 0:
                if bl < 0.3:
                    sc = 0.2 + 0.95 * ease_out_back(bl / 0.3, 2.2)
                else:
                    sc = 1 + 0.06 * math.sin((bl - 0.3) * 2 * math.pi * 1.0)
                if tt < end:
                    over(base, L[f"badge{i}"], scale=sc, center=BADGE_C)
                else:
                    q = (tt - end) / FADE
                    over(base, L[f"badge{i}"], alpha=1 - q, scale=sc * (1 - 0.08 * q), dx=-160 * q, center=BADGE_C)
                if bl < 1.2 and tt < end:
                    sparkles(base, *BADGE_C, bl / 1.2, i)
        # progress dots
        cur = int((tt - INTRO) // ITEM) if INTRO <= tt < INTRO + n * ITEM else -1
        for j in range(n):
            x = int(W / 2 + (j - (n - 1) / 2) * 44)
            on = j == cur
            cv2.circle(base, (x, H - 230), 12 if on else 8, (56, 85, 219) if on else (200, 220, 205), -1, cv2.LINE_AA)
        if tt > INTRO + n * ITEM - 0.1:
            lt = tt - (INTRO + n * ITEM - 0.1)
            sc = 0.7 + 0.3 * ease_out_back(min(1, lt / 0.6))
            over(base, L["outro"], alpha=min(1, lt / 0.4), scale=sc, center=(W / 2, 900))
        return np.clip(base, 0, 255).astype(np.uint8)

    if preview_times:
        paths = []
        for tt in preview_times:
            p = out / f"preview_{tt:05.2f}.jpg"
            cv2.imwrite(str(p), frame(tt), [cv2.IMWRITE_JPEG_QUALITY, 90])
            paths.append(str(p))
        return paths

    wav = out / "short-music.wav"
    music(wav, dur, starts)
    tmpmp4 = out / "short.tmp.mp4"
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                             "-r", str(FPS), "-i", "-", "-i", str(wav), "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                             "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                             "-shortest", "-movflags", "+faststart", str(tmpmp4)], stdin=subprocess.PIPE)
    for fi in range(int(dur * FPS)):
        proc.stdin.write(frame(fi / FPS).tobytes())
    proc.stdin.close()
    if proc.wait() == 0:
        tmpmp4.rename(out / "short.mp4")
    return [str(out / "short.mp4")]


if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "deals.json")
    dst = sys.argv[2] if len(sys.argv) > 2 else str(ROOT / "short")
    prev = [float(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else None
    print("\n".join(render(src, dst, prev)))
