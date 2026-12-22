#!/usr/bin/env python3
"""Render the daily vertical short (1080x1920, 30 fps) from deals.json.

The #1 deal from each list flies in from the right; the previous one fades out.
Music is generated here (original, royalty-free), so it is safe to use anywhere.

Usage: python3 tools/make_short.py [deals.json] [out_dir]
Writes out_dir/short.mp4 (and short-music.wav).
"""
import base64, html, json, math, pathlib, subprocess, sys, wave
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import daily_theme  # noqa: E402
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
    date = list_date(data)
    t = daily_theme.theme_for(data)
    dk, pop, ac = t["dark"], t["pop"], t["accent"]
    logo = "data:image/png;base64," + b64(ROOT / "img/top20-logo.png")
    items = []
    for key, title in LISTS:
        l = data.get("lists", {}).get(key, [])
        if l:
            items.append((title, l[0]))
    pages = {}
    pages["bg_text"] = f"""<div style="position:absolute;left:0;right:0;top:70px;display:flex;justify-content:center;align-items:center;gap:22px">
<img src="{logo}" style="width:120px;height:120px"><div style="color:#fff;font:800 44px A;line-height:1.05">Top 20 Daily<br>Golf Deals</div></div>
<div style="position:absolute;left:0;right:0;bottom:150px;text-align:center;color:#fff;font:700 38px A">Link in Bio for All Today's Deals</div>
<div style="position:absolute;left:0;right:0;bottom:100px;text-align:center;color:#d5e5da;font:500 30px I">top20dailygolfdeals.com · {html.escape(date)} · #ad</div>"""
    pages["intro"] = f"""<div style="position:absolute;left:0;right:0;top:560px;text-align:center;color:#fff">
<img src="{logo}" style="width:520px;height:520px;filter:drop-shadow(0 24px 60px rgba(0,0,0,.6))">
<div style="font:800 96px/1.02 A;margin-top:50px">Today's No. 1<br>Golf Deals</div>
<div style="font:600 40px I;margin-top:26px;color:{ac}">{html.escape(date)} · One from Each List</div></div>"""
    pages["outro"] = f"""<div style="position:absolute;left:0;right:0;top:520px;text-align:center;color:#fff">
<img src="{logo}" style="width:440px;height:440px;filter:drop-shadow(0 24px 60px rgba(0,0,0,.6))">
<div style="display:table;margin:46px auto 0;background:{pop};border-radius:22px;padding:22px 44px;font:800 72px A">Link in Bio</div>
<div style="font:800 70px/1.05 A;margin-top:30px;color:{ac}">for All Today's Deals</div>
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
<div style="background:{dk};color:#fff;border-radius:999px;padding:12px 28px;font:800 30px A">No. 1 in {html.escape(tc(title))}</div>
<div style="font:800 62px/1.05 A;color:#13201a;margin-top:30px">{html.escape(d['name'])}</div>
<div style="font:500 32px/1.3 I;color:#4d5e55;margin-top:18px">{html.escape(blurb(d))}</div>
<div style="display:flex;align-items:baseline;gap:20px;margin-top:26px">
<div style="font:800 92px A;color:{dk}">{money(d['now'])}</div>
<div style="font:500 42px I;color:#7a8a81;text-decoration:line-through">{money(d['was'])}</div></div>
<div style="font:600 30px I;color:#4d5e55;margin-top:6px">at {html.escape(d['store'])}</div></div>"""
        off = round((1 - d["now"] / d["was"]) * 100)
        pages[f"badge{i}"] = f"""<div style="position:absolute;left:{BADGE_C[0]-140}px;top:{BADGE_C[1]-140}px;width:280px;height:280px;border-radius:50%;
background:radial-gradient(circle at 35% 30%,rgba(255,255,255,.35),rgba(255,255,255,0) 60%),{pop};border:10px solid #fff;box-shadow:0 18px 40px rgba(0,0,0,.35);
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


def background(theme=None):
    """Blurred, tinted backdrop: the day's golf scene (daily_theme) or, with no theme, the original photo."""
    path = daily_theme.scene_jpeg(theme) if theme else ROOT / "img/top20-background.jpg"
    img = cv2.imread(str(path))
    h, w = img.shape[:2]
    s = max(W * 1.15 / w, H * 1.15 / h)
    img = cv2.resize(img, (int(w * s), int(h * s)), interpolation=cv2.INTER_CUBIC)
    img = cv2.GaussianBlur(img, (0, 0), 6)
    grad = np.linspace(0.45, 0.92, img.shape[0])[:, None, None]
    hexc = (theme or {}).get("dark", "#142d27")
    tint = np.array([int(hexc[5:7], 16), int(hexc[3:5], 16), int(hexc[1:3], 16)], np.float32) * 0.8  # BGR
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


def sweep_noise(sr, length, f0, f1, q=1.2, seed=0):
    """Noise through a band-pass whose centre glides from f0 to f1 (a whoosh)."""
    nz = np.random.default_rng(seed).normal(0, 1, int(sr * length))
    fc = f0 * (f1 / f0) ** (np.arange(len(nz)) / len(nz))
    out = np.zeros_like(nz); lo = bp = 0.0
    for i, v in enumerate(nz):  # state-variable filter
        F = 2 * np.sin(np.pi * fc[i] / sr)
        hi = v - lo - bp / q
        bp += F * hi
        lo += F * bp
        out[i] = bp
    return out / (np.max(np.abs(out)) + 1e-9)


def cinematic_hit(sr, seed=0):
    """Sound-effects-library style driver hit: swing whoosh in, a fat 'thwack' (body + crack + titanium ring),
    then the ball whistling away, with a short room tail. Returns (sound, seconds before impact)."""
    pre = 0.30
    rng = np.random.default_rng(seed + 11)
    L = pre + 0.9
    out = np.zeros(int(sr * L))
    i0 = int(sr * pre)
    # 1. club swing whoosh, rising in pitch and level up to impact
    w = sweep_noise(sr, pre, 350, 2600, 1.0, seed)
    x = np.arange(len(w)) / len(w)
    out[:len(w)] += w * x ** 2.2 * 0.45
    # 2. impact: thump body + crack + the measured titanium ring
    xi = np.arange(int(sr * 0.25)) / sr
    thump = np.sin(2 * np.pi * np.cumsum(90 + 140 * np.exp(-xi / 0.01)) / sr) * np.exp(-xi / 0.035)
    crack = scipy_lp(scipy_hp(rng.normal(0, 1, len(xi)), sr, 1200), sr, 7000) * np.exp(-xi / 0.012)
    ring = np.zeros_like(xi)
    d = driver_impact(sr, seed)
    ring[:len(d)] = d
    imp = 0.75 * thump + 0.9 * crack + 0.8 * ring
    imp = np.tanh(imp * 1.6)
    out[i0:i0 + len(imp)] += imp
    # 3. ball flying away: a high whistle-whoosh falling in pitch and fading
    fl = sweep_noise(sr, 0.7, 5200, 1800, 3.0, seed + 5)
    xf = np.arange(len(fl)) / sr
    out[i0 + int(0.01 * sr):i0 + int(0.01 * sr) + len(fl)] += fl * np.minimum(1, xf / 0.02) * np.exp(-xf / 0.18) * 0.35
    # 4. short room tail so it sounds 'produced', not dry
    ir_x = np.arange(int(sr * 0.35)) / sr
    ir = rng.normal(0, 1, len(ir_x)) * np.exp(-ir_x / 0.08)
    ir[0] = 0
    wet = np.convolve(out, ir)[:len(out)]
    out = out + 0.25 * wet / (np.max(np.abs(wet)) + 1e-9)
    return out / (np.max(np.abs(out)) + 1e-9), pre


def music(path, dur, hits):
    """Original modern hip-hop / pop beat (trap-style half-time feel): 808 bass with glides, punchy kick,
    clap on beat 3, rolling 16th hi-hats, warm pad and a bell pluck hook. 133 BPM so a slide = 2 bars."""
    sr = 44100
    n = int(sr * dur)
    beat = 60 / BPM
    s16 = beat / 4
    bar = 4 * beat
    f = lambda m: 440 * 2 ** ((m - 69) / 12)
    drums = np.zeros(n); bass = np.zeros(n); keys = np.zeros(n); fx = np.zeros(n)

    def place(buf, sig, start, gain):
        i = int(start * sr)
        if i >= n or i + len(sig) <= 0:
            return
        if i < 0:
            sig, i = sig[-i:], 0
        j = min(n, i + len(sig))
        buf[i:j] += sig[: j - i] * gain

    def noise(L, seed):
        return np.random.default_rng(seed).normal(0, 1, int(sr * L))

    def kick():
        x = np.arange(int(sr * 0.22)) / sr
        ph = 2 * np.pi * np.cumsum(55 + 180 * np.exp(-x / 0.018)) / sr
        return np.tanh(2.2 * np.sin(ph) * np.exp(-x / 0.09)) + scipy_hp(noise(0.22, 3), sr, 3000) * np.exp(-x / 0.002) * 0.4

    def clap(seed):
        x = np.arange(int(sr * 0.35)) / sr
        nz = scipy_hp(scipy_lp(noise(0.35, seed), sr, 6000), sr, 900)
        env = np.exp(-x / 0.09)
        for d in (0.0, 0.011, 0.022):  # three quick slaps make the clap
            env += (x >= d) * np.exp(-np.clip(x - d, 0, None) / 0.004) * 1.2
        snap = np.sin(2 * np.pi * 210 * x) * np.exp(-x / 0.03) * 0.5
        return nz * env * 0.6 + snap

    def hat(seed, open_=False):
        L = 0.22 if open_ else 0.045
        x = np.arange(int(sr * L)) / sr
        return scipy_hp(noise(L, seed), sr, 8000) * np.exp(-x / (0.07 if open_ else 0.01))

    def b808(midi, length, glide_from=None):
        x = np.arange(int(sr * length)) / sr
        fr = np.full_like(x, f(midi))
        if glide_from is not None:
            fr = f(midi) + (f(glide_from) - f(midi)) * np.exp(-x / 0.05)
        ph = 2 * np.pi * np.cumsum(fr) / sr
        env = np.minimum(1, x / 0.003) * np.exp(-x / 0.9) * np.minimum(1, (length - x) / 0.03)
        return np.tanh(1.6 * np.sin(ph)) * env

    def pad(midis, length):
        x = np.arange(int(sr * length)) / sr
        sig = sum(2 * ((x * f(m) * d) % 1) - 1 for m in midis for d in (0.996, 1.0, 1.004))
        env = np.minimum(1, x / 0.25) * np.minimum(1, (length - x) / 0.2)
        return scipy_lp(sig, sr, 1400) * env / len(midis)

    def bell(midi, length=0.5):
        x = np.arange(int(sr * length)) / sr
        return (np.sin(2 * np.pi * f(midi) * x) + 0.35 * np.sin(2 * np.pi * f(midi) * 2.0 * x) * np.exp(-x / 0.05)
                + 0.15 * np.sin(2 * np.pi * f(midi) * 3.01 * x) * np.exp(-x / 0.03)) * np.exp(-x / 0.22)

    # Am - F - C - G (vi-IV-I-V, the modern pop progression), one chord per bar
    chords = [(57, [57, 60, 64, 67]), (53, [53, 57, 60, 64]), (48, [55, 60, 64, 67]), (55, [55, 59, 62, 67])]
    hook = [76, 72, 69, 72, 74, 72, 69, 67]  # 8th-note bell hook, 2 bars
    nbars = int(np.ceil(dur / bar))
    end_t = dur - 1.0
    for bi in range(nbars):
        t0 = bi * bar
        root, voic = chords[bi % 4]
        place(keys, pad(voic, bar + 0.05), t0, 0.32 if bi else 0.22)
        for k in range(8):  # bell hook (quieter in the intro bar)
            if bi % 2 == 1 and k >= 6:
                continue
            m = hook[(bi % 2) * 4 + k // 2] if k % 2 == 0 else voic[(k // 2) % 4] + 12
            place(keys, bell(m), t0 + k * 2 * s16, 0.16 if bi else 0.10)
        if bi == 0 or t0 >= end_t:
            continue  # intro bar: no drums yet
        last_bar = t0 + bar > end_t
        # kick + 808 pattern (16th steps)
        steps = [0, 6, 10] if bi % 2 == 0 else [0, 3, 10, 13]
        for si, st in enumerate(steps):
            t = t0 + st * s16
            if t >= end_t:
                break
            place(drums, kick(), t, 0.95)
            nxt = steps[si + 1] if si + 1 < len(steps) else 16
            note = root - 24 + (12 if (bi % 2 == 1 and st == 13) else 0)
            glide = root - 24 + 12 if st == 10 else None
            place(bass, b808(note, (nxt - st) * s16 + (0.6 if last_bar and si == len(steps) - 1 else 0), glide), t, 0.55)
        # clap on beat 3 (half-time feel), extra ghost clap before the next bar every other bar
        place(drums, clap(bi), t0 + 8 * s16, 0.55)
        if bi % 2 == 1:
            place(drums, clap(bi + 70), t0 + 15 * s16, 0.18)
        # rolling hats: 16ths, with a triplet / 32nd roll leading into each slide change
        for st in range(16):
            t = t0 + st * s16
            if t >= end_t:
                break
            if bi % 2 == 1 and st >= 12:
                sub = 3 if st < 14 else 4
                for r in range(sub):
                    place(drums, hat(bi * 100 + st * 10 + r), t + r * s16 / sub, 0.10 + 0.03 * r)
            else:
                place(drums, hat(bi * 100 + st), t, 0.16 if st % 4 == 0 else (0.11 if st % 2 == 0 else 0.07))
        place(drums, hat(bi + 500, open_=True), t0 + 14 * s16, 0.08)

    # reverse-cymbal swell into every slide change, so each club strike feels like a drop
    for h in hits:
        L = 0.45
        x = np.arange(int(sr * L)) / sr
        sw = scipy_hp(noise(L, int(h * 10)), sr, 4000) * (x / L) ** 3
        place(fx, sw, h - L, 0.10)

    # sidechain: pad and bass pump under every kick (the modern pop "breathing" sound)
    side = np.ones(n)
    for bi in range(1, nbars):
        for st in range(0, 16, 4):
            i = int((bi * bar + st * s16) * sr)
            L = int(0.25 * sr)
            seg = 1 - 0.6 * np.exp(-np.arange(L) / (0.08 * sr))
            side[i:i + L] = np.minimum(side[i:i + L], seg[: max(0, min(L, n - i))])
    mix = drums * 0.9 + bass * 0.9 + keys * side + fx
    # duck the music briefly under each club strike so the strike cuts through
    duck = np.ones(n)
    for h in hits:
        i = int((h - 0.02) * sr)
        L = int(0.3 * sr)
        seg = 1 - 0.5 * np.exp(-np.arange(L) / (0.1 * sr))
        duck[i:i + L] = np.minimum(duck[i:i + L], seg[: max(0, min(L, n - i))])
    mix *= duck
    t = np.arange(n) / sr
    mix *= np.minimum(1, (dur - t) / 1.2) * np.minimum(1, t / 0.15)
    mix = np.tanh(mix * 1.2)
    mix /= np.max(np.abs(mix)) + 1e-9
    mix *= 0.72
    for i, h in enumerate(hits):
        snd, pre = cinematic_hit(sr, i)
        place(mix, snd * 0.95, h - 0.02 - pre, 1.0)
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
    bg = background(daily_theme.theme_for(json.loads(pathlib.Path(deals_path).read_text())))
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
