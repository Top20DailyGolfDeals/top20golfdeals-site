"""Samples with Hi-Vis's head on DJ's real swings.   python3 tools/viral/make_dj_samples.py reveal|swing CLIP MODEL OUT.mp4 [--stills] [--yt]"""
import pathlib, subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import kit
from clear_range import clear
from head_swap import Swap, hide, track
W, H, FPS = 1080, 1920, 30; ROOT = pathlib.Path(__file__).resolve().parents[2]


def font(px, wt=900):
    f = ImageFont.truetype(str(ROOT / "tools/fonts/Archivo.ttf"), px)
    try: f.set_variation_by_axes([wt, 100])
    except Exception: f.set_variation_by_name("Black")
    return f


def text(lines, y, px=104):
    """Outlined caption as a full-size RGBA layer."""
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    for i, l in enumerate(lines): d.text((W / 2, y + i * px * 1.12), l, font=font(px), fill="#fff", stroke_width=round(px * .09), stroke_fill="#121212", anchor="mm")
    return over(im)


def over(im):
    a = np.asarray(im); return a[..., :3].astype(np.uint16), a[..., 3:].astype(np.uint16)


def put(f, layer): return ((f * (255 - layer[1]) + layer[0] * layer[1]) // 255).astype(np.uint8)


def view(f, cx, cy, zoom):
    """Crop round a point and scale to 1080 x 1920."""
    h, w = f.shape[:2]; cw, ch = w / zoom, h / zoom; x = min(max(cx - cw / 2, 0), w - cw); y = min(max(cy - ch / 2, 0), h - ch); s = W / cw
    return cv2.warpAffine(f, np.float32([[s, 0, -x * s], [0, s, -y * s]]), (W, H), flags=cv2.INTER_CUBIC)


def end_card(swap, yt=False):
    im = Image.new("RGB", (W, H), "#0f3b2a"); d = ImageDraw.Draw(im); logo = Image.open(ROOT / "img/top20-logo.png").convert("RGBA").resize((330, 330)); im.paste(logo, (375, 190), logo)
    for i, l in enumerate(("Check out", "our Top 20")): d.text((W / 2, 640 + i * 140), l, font=font(132), fill="#fff", anchor="mm")
    line, px = ("top20dailygolfdeals.com", 72) if yt else ("Link in Bio for All Today's Deals", 50)
    d.rounded_rectangle((50, 860, 1030, 980), 24, fill="#db5538"); d.text((W / 2, 920), line, font=font(px, 800), fill="#fff", anchor="mm")
    if yt: d.text((W / 2, 1035), "Tap our name for the link", font=font(50, 800), fill="#fff", anchor="mm")
    return swap.draw(np.array(im), 540, 1530 if yt else 1440, 0, 600 if yt else 660)


back = lambda x: 0 if x <= 0 else 1 if x >= 1 else 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2


def write(out, frames, audio, stills):
    if stills:
        for i, f in enumerate(frames):
            if i % 15 == 0: cv2.imwrite(f"{out}-{i / FPS:04.1f}.jpg", cv2.cvtColor(cv2.resize(f, (360, 640), interpolation=cv2.INTER_AREA), 4))
        return
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", audio, "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for f in frames: p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait()


def swoosh(s, t, g=.6): x = s.x(.35); s.put(s.noise(.35, 500, 3500) * np.sin(np.pi * x / .35) ** 2, t - .3, g)


def crack(s, t): x = s.x(.18); s.put((np.sin(2 * np.pi * 1900 * x) + .6 * np.sin(2 * np.pi * 3170 * x)) * np.exp(-x / .03) + s.noise(.18, 900, 9000) * np.exp(-x / .01), t, .7)


def reveal(clip, model, out, stills):
    """Seen from behind it is a normal golfer; he turns round and it is Hi-Vis."""
    swap = Swap(); A, B, TURN, OUT = 9.6, 36.55, 37.3, 41.25; IMPACT = 11.0
    fps, f1, t1, _ = track(clip, model, A, 13.6); _, f2, t2, _ = track(clip, model, B, OUT)
    n1, n2 = int((13.6 - A) * FPS), int((OUT - B) * FPS); cut, pop, end = n1 / FPS, n1 / FPS + TURN - B, (n1 + n2) / FPS; dur = end + .7 + 2.2
    hook, who, him = text(["Nice swing."], 330), text(["Wait.", "Who is that?"], 300), text(["Oh. It's Hi-Vis."], 250, 100); card = end_card(swap)

    def frames():
        for i in range(n1):
            f = f1[i].copy(); x, y, _, b = t1[i][:4]; t = i / FPS
            if A + t < 11.9: hide(f, [(int(x + .08 * b), int(y + .15 * b), int(.18 * b))])      # his face shows a little here
            yield put(view(f, 390, 600, 1.45), hook)
        for i in range(n2):
            f = f2[i].copy(); x, y, a, b = t2[i][:4]; t = i / FPS - (TURN - B)
            if t > 0: swap.draw(f, x, y, a, b, max(.62, back(t / .3)))        # big enough to hide his face from the first frame
            z = 1.45 - .45 * min(1, max(0, (i / FPS - 3.0) / 1.0)); last = view(f, 360, 560, z); yield put(last, who if t < .15 else him) if t < 2.0 else last
        for i in range(int(.7 * FPS)): yield last
        for i in range(int(2.2 * FPS)): yield card
    s = kit.Synth(dur); swoosh(s, IMPACT - A); crack(s, IMPACT - A)
    for j, m in enumerate((76, 81, 86, 93)): s.bell(m, pop + j * .07, .3, 1.)
    s.groove(pop + .4, end + .5, .2); s.groove(end + .7, dur - .3, .2, (48, 43)); a = str(out) + ".wav"; s.save(a); write(out, frames(), a, stills)


def swing(clip, model, out, stills, yt=False):
    """Hi-Vis's head on the whole swing, then the same swing in slow motion."""
    swap = Swap(); A, Z = 66.7, 70.2; R0, R1, SLOW = 67.46, 69.1, .28; IMPACT = 68.13
    fps, fr, tr, ms = track(clip, model, A, Z, True)
    fr = clear(fr, ms)
    hook, slow, card = text(["Testing the new driver", "the day after Christmas"], 235, 80), text(["Worth the wait."], 225, 100), end_card(swap, yt)
    n1, n2 = int((Z - A) * FPS), int((R1 - R0) / SLOW * FPS); c1, c2 = n1 / FPS, (n1 + n2) / FPS; dur = c2 + 2.2

    def shot(t, zoom, cy):
        k = (t - A) * fps; j = min(int(k), len(fr) - 1); g = k - j; j2 = min(j + 1, len(fr) - 1)
        f = fr[j].copy(); x, y, a, b = (tr[j] * (1 - g) + tr[j2] * g)[:4]
        return view(swap.draw(f, x, y, a, b), 415, cy, zoom)

    def frames():
        for i in range(n1): yield put(shot(A + i / FPS, 1.3, 620), hook)
        for i in range(n2): yield put(shot(R0 + i / FPS * SLOW, 1.6, 565), slow)
        for i in range(int(2.2 * FPS)): yield card
    s = kit.Synth(dur); swoosh(s, IMPACT - A); crack(s, IMPACT - A); m = c1 + (IMPACT - R0) / SLOW; swoosh(s, m, .4); crack(s, m)
    s.groove(0, IMPACT - A - .5, .2); s.groove(c1, m - .4, .32, g=.7); s.groove(m + .4, dur - .3, .2, (48, 43)); a = str(out) + ".wav"; s.save(a); write(out, frames(), a, stills)


if __name__ == "__main__":
    {"reveal": reveal, "swing": swing}[sys.argv[1]](sys.argv[2], sys.argv[3], sys.argv[4], "--stills" in sys.argv, *([True] if "--yt" in sys.argv else []))
