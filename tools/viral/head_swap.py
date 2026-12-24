"""Put Hi-Vis's head on the golfer in a real video, for DJ's own clips.

Used from an edit script (see make_dj_samples.py): track() finds the head, Swap.draw() covers it, frames are RGB arrays.
Needs mediapipe (plus the libegl1 and libgles2 system packages) and Google's pose_landmarker_heavy.task model:
https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_heavy/float16/latest/pose_landmarker_heavy.task
"""
import pathlib
import cv2, numpy as np
HERE = pathlib.Path(__file__).resolve().parent
BALL_X, BALL_Y, BALL_D = 650.5, 440, 655           # the ball inside mascot/body.png


def _smooth(a, sigma):
    r = int(sigma * 3) + 1; k = np.exp(-.5 * (np.arange(-r, r + 1) / sigma) ** 2); k /= k.sum()
    return np.stack([np.convolve(np.pad(c, r, mode="edge"), k, "valid") for c in a.T], 1)


def track(video, model, start, end, people_behind=False):
    """Per frame: ear midpoint x, y, tilt in degrees, body scale (shoulders to hips), wrists x, y. With people_behind, also a mask of the golfer."""
    import mediapipe as mp
    from mediapipe.tasks.python import vision, BaseOptions
    cap = cv2.VideoCapture(str(video)); fps = cap.get(cv2.CAP_PROP_FPS); n = int(round(start * fps)); cap.set(cv2.CAP_PROP_POS_FRAMES, n)
    opt = vision.PoseLandmarkerOptions(base_options=BaseOptions(model_asset_path=str(model)), running_mode=vision.RunningMode.VIDEO,
                                       output_segmentation_masks=people_behind, min_pose_detection_confidence=.3, min_tracking_confidence=.3)
    rows, frames, masks = [], [], []
    with vision.PoseLandmarker.create_from_options(opt) as pose:
        while n < end * fps:
            ok, im = cap.read()
            if not ok: break
            im = cv2.cvtColor(im, cv2.COLOR_BGR2RGB); h, w = im.shape[:2]
            res = pose.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=im), int(n * 1000 / fps))
            if res.pose_landmarks:
                p = np.array([[l.x * w, l.y * h] for l in res.pose_landmarks[0]])
                ears, sh, hip = p[[7, 8]].mean(0), p[[11, 12]].mean(0), p[[23, 24]].mean(0); up = ears - sh
                rows.append([*(ears + .12 * (p[0] - ears)), np.degrees(np.arctan2(up[0], -up[1])), np.hypot(*(sh - hip)), *p[[15, 16]].mean(0)])
                if people_behind: masks.append((res.segmentation_masks[0].numpy_view().reshape(h, w) * 255).astype(np.uint8))
            else:
                rows.append(rows[-1])
                if people_behind: masks.append(masks[-1])
            frames.append(im); n += 1
    a = np.array(rows, float); s = fps / 30
    return fps, frames, np.hstack([_smooth(a[:, :2], 1.1 * s), _smooth(a[:, 2:3], 4 * s), _smooth(a[:, 3:4], 6 * s), a[:, 4:]]), masks


class Swap:
    def __init__(self, size=.92):
        im = cv2.imread(str(HERE / "mascot" / "body.png"), cv2.IMREAD_UNCHANGED); im = cv2.cvtColor(im, cv2.COLOR_BGRA2RGBA)
        _, lab, st, _ = cv2.connectedComponentsWithStats((im[..., 3] > 0).astype(np.uint8))      # drop stray specks round the cut-out
        im[lab != 1 + st[1:, 4].argmax()] = 0
        self.im = im.astype(np.float32) / 255; self.im[..., :3] *= self.im[..., 3:]; self.half = cv2.resize(self.im, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA); self.size = size

    def draw(self, frame, x, y, tilt, body, pop=1.0, lift=.0):
        """Cover the head at x, y. pop scales it for an entrance; tilt is halved so his face stays readable."""
        d = body * self.size * pop
        if d < 2: return frame
        src, f = (self.half, .25) if d < 300 else (self.im, 1.)
        s = d / (BALL_D * f); M = cv2.getRotationMatrix2D((BALL_X * f, BALL_Y * f), -tilt * .5, s)
        M[0, 2] += x - BALL_X * f; M[1, 2] += y - lift * body - BALL_Y * f
        h, w = frame.shape[:2]; r = int(d * 1.2); x0, x1, y0, y1 = max(0, int(x) - r), min(w, int(x) + r), max(0, int(y) - r), min(h, int(y) + r)
        if x1 <= x0 or y1 <= y0: return frame
        M[0, 2] -= x0; M[1, 2] -= y0
        o = cv2.warpAffine(src, M, (x1 - x0, y1 - y0), flags=cv2.INTER_AREA if s < .6 else cv2.INTER_LINEAR)
        frame[y0:y1, x0:x1] = np.clip(frame[y0:y1, x0:x1] * (1 - o[..., 3:]) + o[..., :3] * 255, 0, 255).astype(np.uint8)
        return frame


def hide(frame, boxes, mask=None):
    """Blur other people's heads (x, y, radius), keeping the golfer sharp where the mask says he is in front."""
    for x, y, r in boxes:
        a, b, c, d = max(0, y - r), y + r, max(0, x - r), x + r; roi = frame[a:b, c:d]; k = r | 1
        soft = cv2.GaussianBlur(roi, (k * 2 + 1, k * 2 + 1), 0)
        yy, xx = np.mgrid[a:a + roi.shape[0], c:c + roi.shape[1]]; w = np.clip((r - np.hypot(xx - x, yy - y)) / (r * .25), 0, 1)
        if mask is not None: w = w * (1 - np.clip(mask[a:b, c:d] / 128., 0, 1))
        frame[a:b, c:d] = (roi * (1 - w[..., None]) + soft * w[..., None]).astype(np.uint8)
    return frame
