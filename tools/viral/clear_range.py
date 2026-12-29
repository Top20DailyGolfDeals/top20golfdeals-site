"""Takes the other golfers out of DJ's driver clip (dj-range-driver-face-on.mp4, second swing), where the camera stands still.

Fills their part of the picture with the grass and trees from either side; DJ and the moving club stay on top.
"""
import cv2, numpy as np
X0, X1, Y0, Y1, BASKET = 180, 505, 536, 754, (402, 716)   # the part to rebuild; the ball basket under DJ stays
RIDGE = lambda x: np.interp(x, [0, 185, 510, 640], [599, 597, 591, 587])     # where the trees meet the grass
TIER = lambda x: np.interp(x, [0, 185, 510, 640], [663, 662, 655, 653.5])    # the edge half way down the grass


def _mirror(x, a, b): w = b - a; m = np.mod(x, 2 * w); return a + np.where(m < w, m, 2 * w - m)


def plate(frames):
    med = np.median(np.stack(frames[::7]), 0).astype(np.uint8); X, Y = np.meshgrid(np.arange(X0, X1, dtype=np.float32), np.arange(Y0, Y1, dtype=np.float32))
    gx = _mirror(X1 - X, 508, 640); r, t, gr, gt = RIDGE(X), TIER(X), RIDGE(gx), TIER(gx)
    gy = np.where(Y < t, gr + (Y - r) * (gt - gr) / (t - r), gt + Y - t)
    grass = cv2.remap(med, gx.astype(np.float32), gy.astype(np.float32), cv2.INTER_LINEAR).astype(np.float32)
    tx = _mirror(X0 - X + 400, 10, 178); trees = cv2.remap(med, tx.astype(np.float32), (Y - r + RIDGE(tx)).astype(np.float32), cv2.INTER_LINEAR).astype(np.float32)
    row = lambda a, b: cv2.GaussianBlur(med[Y0:Y1, a:b].astype(np.float32).mean(1, keepdims=True), (1, 31), 0)   # match the light on each side
    left = row(172, 186) - row(508, 520); u = np.clip((X1 - X) / (X1 - X0), 0, 1)[..., None]
    grass += left * u * (Y >= t)[..., None] + np.clip(left, -14, 14) * u * ((Y >= r) & (Y < t))[..., None]
    w = np.clip((Y - r + 1.5) / 3, 0, 1)[..., None]
    return trees * (1 - w) + grass * w


def edge():
    X, Y = np.meshgrid(np.arange(X0, X1), np.arange(Y0, Y1))
    a = np.clip((X - X0) / 8, 0, 1) * np.clip((Y - Y0) / 10, 0, 1) * np.clip((Y1 - Y) / 8, 0, 1) * np.clip((X1 - X) / 8, 0, 1)
    return np.where((X >= BASKET[0]) & (Y >= BASKET[1]), 0, a).astype(np.float32)


# The club as it crosses that part, read off the frames (60 a second from 66.7 s): frame, grip x, y, club head x, y
CLUB = np.array([(14, 378, 710, 335, 777), (16, 370, 708, 310, 777), (19, 353, 705, 264, 777), (22, 336, 698, 192, 777), (25, 315, 691, 77, 773), (28, 298, 679, 43, 722), (31, 274, 663, 5, 665), (34, 254, 639, 29, 602),
                 (37, 235, 615, 34, 540), (40, 230, 585, 104, 504), (43, 226, 550, 139, 449), (45, 234, 530, 190, 430), (80, 276, 564, 221, 478), (81, 283, 588, 139, 497), (82, 312, 626, 110, 582), (83, 341, 648, 96, 700), (84, 384, 670, 240, 770),
                 (104, 335, 430, 171, 485), (105, 340, 436, 190, 525), (106, 343, 443, 213, 565), (107, 346, 449, 240, 598), (109, 370, 449, 312, 631), (110, 372, 449, 341, 638), (111, 379, 449, 374, 646), (112, 381, 449, 385, 648)], float)


def club(frames, i, k=4):
    """Mask of the club in frame i: the key line, nudged to where the picture is moving."""
    if not any(a <= i <= b for a, b in ((14, 45), (80, 84), (104, 112))): return None
    x0, y0, x1, y1 = (np.interp(i, CLUB[:, 0], CLUB[:, j]) for j in (1, 2, 3, 4)); f, h, w = frames[i].astype(np.int16), *frames[i].shape[:2]
    a, b = (frames[np.clip(j, 0, len(frames) - 1)].astype(np.int16) for j in (i - k, i + k))
    m = cv2.GaussianBlur((np.minimum(np.abs(f - a).max(2), np.abs(f - b).max(2)) > 20).astype(np.float32), (3, 3), 0)
    n = np.array([y0 - y1, x1 - x0]) / np.hypot(x1 - x0, y1 - y0); u = np.linspace(.08, .92, 120); best = (-1, 0, 0)
    for d0 in range(-7, 8):
        for d1 in range(-10, 11):
            x = x0 + (x1 - x0) * u + n[0] * (d0 + (d1 - d0) * u); y = y0 + (y1 - y0) * u + n[1] * (d0 + (d1 - d0) * u)
            v = cv2.remap(m, x.astype(np.float32)[None], y.astype(np.float32)[None], cv2.INTER_LINEAR)[0].mean() - .004 * (abs(d0) + abs(d1))
            if v > best[0]: best = (v, d0, d1)
    p, q = (int(round(x0 + n[0] * best[1])), int(round(y0 + n[1] * best[1]))), (int(round(x1 + n[0] * best[2])), int(round(y1 + n[1] * best[2])))
    line, head = np.zeros((h, w), np.uint8), np.zeros((h, w), np.uint8); cv2.line(line, p, q, 1, 3); cv2.circle(head, q, 27, 1, -1)
    head = cv2.morphologyEx(head * (m > .35).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    return cv2.GaussianBlur(np.maximum(line, head).astype(np.float32), (3, 3), 0)


def clear(frames, masks):
    """Returns the frames without the people behind. masks: DJ, 0 to 255, one per frame (head_swap.track)."""
    bg, e, S, out = plate(frames), edge(), np.s_[Y0:Y1, X0:X1], []; X, Y = np.meshgrid(np.arange(X0, X1), np.arange(Y0, Y1))
    for i, f in enumerate(frames):
        fg = np.clip((masks[i][S].astype(np.float32) / 255 - .4) / .3, 0, 1); c = f[S].astype(np.int16)
        if 28 <= i <= 48:                                                              # the orange shirt behind his hands
            shirt = cv2.dilate(((c[..., 0] > 130) & (c[..., 0] - c[..., 1] > 80)).astype(np.uint8), np.ones((4, 4))) * ((X > 215) & (X < 290)) * (c.min(2) < 150)
            fg = cv2.morphologyEx(np.where(shirt > 0, 0, fg).astype(np.float32), cv2.MORPH_OPEN, np.ones((4, 4)))
            _, lab, st, _ = cv2.connectedComponentsWithStats((fg > .3).astype(np.uint8)); fg = np.where(lab == 1 + st[1:, 4].argmax(), fg, 0)
        if i <= 18 or 78 <= i <= 98:                                                   # the man close behind his side: trim thin bits and that edge
            if i > 78: fg = np.where(X > 330, np.minimum(fg, cv2.dilate(cv2.morphologyEx(fg.astype(np.float32), cv2.MORPH_OPEN, np.ones((13, 13))), np.ones((3, 3)))), fg)
            solid = (fg > .5) & (X > 330) & (fg[:, 330 - X0] < .5)[:, None]; first = np.where(solid.any(1), X0 + solid.argmax(1), 9999)[:, None]; fg = np.where((X > 330) & (X < first + (13 if 86 <= i <= 93 else 6)) & solid.any(1)[:, None], 0, fg)
        if i == 82: hand = np.zeros(f.shape[:2], np.uint8); cv2.line(hand, (322, 624), (392, 596), 1, 27); fg = np.maximum(fg, cv2.GaussianBlur(hand.astype(np.float32), (5, 5), 0)[S])   # too blurred for the mask
        m = club(frames, i); src = f[S].astype(np.float32)
        if m is not None:
            m = np.where((c[..., 0] - c[..., 2] > 90) & (np.hypot(X - np.interp(i, CLUB[:, 0], CLUB[:, 3]), Y - np.interp(i, CLUB[:, 0], CLUB[:, 4])) < 34), 0, m[S])     # orange shirt round the club head
            grey = np.minimum(src.mean(2, keepdims=True), 150 if i < 100 else 190); k = np.clip(m - fg, 0, 1)[..., None]; src = src * (1 - k) + grey * k; fg = np.maximum(fg, m)
        w = (e * (1 - fg))[..., None]; g = f.copy(); g[S] = np.clip(src * (1 - w) + bg * w, 0, 255).astype(np.uint8); out.append(g)
    return out
