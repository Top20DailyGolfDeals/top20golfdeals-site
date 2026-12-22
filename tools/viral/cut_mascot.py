"""Cuts DJ's mascot picture into transparent layers the videos can move: legs, body (happy and flat face), both arms.
Usage: python3 tools/viral/cut_mascot.py DJ_PICTURE.png tools/viral/mascot     (picture is 1264 x 1264)
"""
import pathlib, sys
import cv2, numpy as np

CX, CY, R = 650, 428, 328                          # the ball, including its outline


def cutout(img):
    """Remove the white paper outside the black outline; the outline's soft edge becomes partly transparent black."""
    h, w = img.shape[:2]; g = img.min(axis=2)
    paper = (g > 175).astype(np.uint8)
    n, lab = cv2.connectedComponents(paper, connectivity=4)
    out = lab == lab[2, 2]
    edge = cv2.dilate(out.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=2).astype(bool) & ~out
    a = np.full((h, w), 255, np.uint8); a[out] = 0
    a[edge] = 255 - np.clip(img.max(axis=2)[edge].astype(int), 0, 255)
    rgb = img.copy(); rgb[edge] = 0
    return np.dstack([rgb, a])


def main(src, dst):
    dst.mkdir(parents=True, exist_ok=True)
    img = cv2.imread(str(src), cv2.IMREAD_COLOR); full = cutout(img)
    yy, xx = np.mgrid[:img.shape[0], :img.shape[1]]
    joint = ((xx < 380) & (yy > 455) & (yy < 600)) | ((xx > 920) & (yy > 505) & (yy < 660)) | (yy > 715)   # where limbs meet the ball
    ball = (xx - CX) ** 2 + (yy - CY) ** 2 <= np.where(joint, R, R + 15) ** 2
    masks = {"arm_l": ~ball & (xx < 352) & (yy < 575), "arm_r": ~ball & (xx > 925) & (yy > 500) & (yy < 945), }
    masks["legs"] = ~ball & (yy > 700) & ~masks["arm_r"]
    masks["body"] = ~(masks["arm_l"] | masks["arm_r"] | masks["legs"])

    def save(name, rgba):
        rgba[rgba[:, :, 3] == 0] = 0
        cv2.imwrite(str(dst / f"{name}.png"), rgba)

    for k, m in masks.items():
        lay = full.copy(); lay[~m, 3] = 0
        n, lab, st, _ = cv2.connectedComponentsWithStats((lay[:, :, 3] > 40).astype(np.uint8))      # drop slivers of the ball's outline
        small = [i for i in range(1, n) if st[i, 4] < 6000]; lay[np.isin(lab, small), 3] = 0
        if k != "body":                                                                            # and whiskers still attached to a limb
            solid = cv2.morphologyEx((lay[:, :, 3] > 40).astype(np.uint8), cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
            lay[cv2.dilate(solid, np.ones((5, 5), np.uint8)) == 0, 3] = 0
        else:                                                                                      # redraw the outline where limbs covered it
            d = np.hypot(xx - CX, yy - CY); ring = np.clip(np.minimum(d - (R - 9), R + 5 - d), 0, 1) * (joint & (yy > 455))
            lay[:, :, :3] = (lay[:, :, :3] * (1 - ring[:, :, None])).astype(np.uint8); lay[:, :, 3] = np.maximum(lay[:, :, 3], (ring * 255).astype(np.uint8)); full_body = lay.copy()
        save(k, lay)
    # flat face: take the grin and brows off the ball and lay dimples back over the gap; the new mouth is drawn in rig.py
    body = full_body; rgb = body[:, :, :3].copy()
    hole = np.zeros(img.shape[:2], np.uint8)
    cv2.fillPoly(hole, [np.int32([(440, 424), (500, 418), (600, 490), (690, 508), (784, 508), (784, 540), (760, 560), (736, 640), (684, 670), (606, 662), (530, 616), (484, 540), (468, 464), (440, 460)])], 255)
    cv2.rectangle(hole, (540, 256), (622, 306), 255, -1); cv2.rectangle(hole, (688, 276), (768, 336), 255, -1)
    eyes = np.zeros_like(hole)
    for e in (((583, 378), (118, 146), 5), ((703, 398), (118, 146), 5)): cv2.ellipse(eyes, e, 255, -1)
    hole |= cv2.dilate(eyes, np.ones((9, 9), np.uint8))
    rgb = cv2.inpaint(rgb, hole, 5, cv2.INPAINT_TELEA)
    soft = cv2.GaussianBlur(rgb, (0, 0), 9); m = cv2.GaussianBlur(hole, (0, 0), 3)[:, :, None] / 255.0
    rgb = (soft * m + rgb * (1 - m)).astype(np.uint8)
    dim = img[492:580, 794:884]; dm = np.zeros(dim.shape[:2], np.uint8); cv2.ellipse(dm, (45, 44), (42, 41), 0, 0, 360, 255, -1)
    for x, y, s in ((556, 520, 1.0), (668, 575, 1.05), (590, 616, .9), (738, 530, .8)):
        d = cv2.resize(dim, None, fx=s, fy=s); k = cv2.GaussianBlur(cv2.resize(dm, None, fx=s, fy=s), (0, 0), 4)[:, :, None] / 255.0
        y0, x0 = y - d.shape[0] // 2, x - d.shape[1] // 2; r = rgb[y0:y0 + d.shape[0], x0:x0 + d.shape[1]]
        r[:] = (d * k + r * (1 - k)).astype(np.uint8)
    k = cv2.GaussianBlur(eyes, (0, 0), 1)[:, :, None] / 255.0; rgb = (body[:, :, :3] * k + rgb * (1 - k)).astype(np.uint8)
    save("body_blank", np.dstack([rgb, body[:, :, 3]]))


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]))
