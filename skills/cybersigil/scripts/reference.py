"""Work from a picture: read positions off it, then check the drawing against it.

    guide("photo.jpg", 1000, "grid.png")          # look at this and note where the joints are
    ...draw on a sheet of the size guide() returned...
    compare("photo.jpg", ink, "check.png")        # the drawing in red over the faded picture

Neither picture is part of the result. They are only for looking at.
"""
import cv2
import numpy as np


def _load(path, width):
    img = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError(f"can't open {path} as a picture")
    return cv2.resize(img, (width, round(img.shape[0] * width / img.shape[1])), interpolation=cv2.INTER_AREA)


def guide(path, width=1000, out="grid.png", step=100):
    """Save the picture with a numbered grid in drawing units. Returns the sheet size (w, h) to draw on."""
    img = _load(path, width)
    h, w = img.shape[:2]
    img = cv2.addWeighted(img, 0.65, np.full_like(img, 255), 0.35, 0)
    for v in range(0, max(w, h), step):
        thick = 2 if v % (step * 5) == 0 else 1
        cv2.line(img, (v, 0), (v, h), (60, 60, 220), thick, cv2.LINE_AA)
        cv2.line(img, (0, v), (w, v), (60, 60, 220), thick, cv2.LINE_AA)
        for at in ((v + 3, 14), (3, v + 14)):
            cv2.putText(img, str(v), at, cv2.FONT_HERSHEY_SIMPLEX, 0.42, (255, 255, 255), 3, cv2.LINE_AA)
            cv2.putText(img, str(v), at, cv2.FONT_HERSHEY_SIMPLEX, 0.42, (20, 20, 150), 1, cv2.LINE_AA)
    cv2.imwrite(str(out), img)
    return w, h


def compare(path, ink, out="check.png"):
    """Save the drawing in red over the faded picture, to see where the pose or proportions slipped."""
    img = _load(path, ink.w)
    base = np.full((ink.h, ink.w, 3), 255, np.uint8)
    h = min(ink.h, img.shape[0])
    base[:h] = cv2.addWeighted(img, 0.4, np.full_like(img, 255), 0.6, 0)[:h]
    a = cv2.resize(ink.mask, (ink.w, ink.h), interpolation=cv2.INTER_AREA)[..., None] / 255.0
    cv2.imwrite(str(out), np.round(base * (1 - a) + np.array([30, 20, 210]) * a).astype(np.uint8))
